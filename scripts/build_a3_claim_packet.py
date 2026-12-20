"""Bentuk paket anotasi label klaim untuk ablation A3 (verifier vs no verifier).

Sampel diambil dari claims pada satu run B4 yang verifier-nya aktif. Setiap
klaim membawa teks passage yang disitasi, tanpa status verifier (blind). Status
verifier dan bobot sampling disimpan terpisah di berkas meta agar penilai tidak
terpengaruh dan metrik tetap bisa ditimbang.

Paket ini dipakai untuk mengukur apakah label `supported` dari verifier cocok
dengan penilaian manusia terhadap grounding klaim.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "benchmark"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def load_chunks(path: Path) -> dict[str, dict[str, Any]]:
    return {str(row["chunk_id"]): row for row in load_jsonl(path)}


def allocate(sizes: dict[str, int], total: int) -> dict[str, int]:
    """Bagi kuota sampel sebanding ukuran strata, minimal satu per strata."""
    keys = sorted(sizes)
    if total < len(keys):
        raise SystemExit(f"total {total} lebih kecil dari jumlah strata {len(keys)}")
    quota = {key: 1 for key in keys}
    remaining = total - len(keys)
    population = sum(sizes.values())
    exact = {key: remaining * sizes[key] / population for key in keys}
    for key in keys:
        quota[key] += int(exact[key])
    leftover = total - sum(quota.values())
    for key in sorted(keys, key=lambda k: exact[k] - int(exact[k]), reverse=True):
        if leftover <= 0:
            break
        quota[key] += 1
        leftover -= 1
    for key in keys:
        quota[key] = min(quota[key], sizes[key])
    return quota


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="direktori run B4 dengan verifier aktif")
    parser.add_argument("--chunks", default="data/indexes/combined_chunks.jsonl")
    parser.add_argument("--questions", default="data/benchmark/test.jsonl")
    parser.add_argument("--packet", default="data/benchmark/a3_claim_packet.jsonl")
    parser.add_argument("--meta", default="data/benchmark/a3_claim_packet.meta.jsonl")
    parser.add_argument("--size", type=int, default=50)
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()

    run_dir = Path(args.run)
    outputs = load_jsonl(run_dir / "outputs.jsonl")
    chunks = load_chunks(Path(args.chunks))
    questions = {str(row["id"]): row for row in load_jsonl(Path(args.questions))}

    records: list[dict[str, Any]] = []
    for output in outputs:
        question_id = str(output.get("id"))
        answer = output.get("output") or {}
        claims = [claim for claim in answer.get("claims") or [] if isinstance(claim, dict)]
        for claim in claims:
            evidence_ids = [str(value) for value in claim.get("evidence_ids") or []]
            if not evidence_ids:
                continue
            meta = questions.get(question_id, {})
            records.append(
                {
                    "claim_uid": f"{question_id}:{claim.get('claim_id') or 'c'}",
                    "question_id": question_id,
                    "question": output.get("question") or meta.get("question"),
                    "slice": str(meta.get("slice") or output.get("slice") or "unknown"),
                    "answer": answer.get("answer"),
                    "claim_text": claim.get("text"),
                    "evidence": [
                        {
                            "passage_id": passage_id,
                            "title": chunks.get(passage_id, {}).get("title"),
                            "section": chunks.get(passage_id, {}).get("section"),
                            "text": chunks.get(passage_id, {}).get("text"),
                        }
                        for passage_id in evidence_ids
                    ],
                    "verifier_status": claim.get("status"),
                }
            )

    if not records:
        raise SystemExit("tidak ada klaim dengan evidence_ids di run ini")

    strata: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        key = f"{record['slice']}|{record['verifier_status']}"
        strata.setdefault(key, []).append(record)

    quota = allocate({key: len(rows) for key, rows in strata.items()}, args.size)
    rng = random.Random(args.seed)

    config_id = outputs[0].get("config_id") if outputs else None
    packet: list[dict[str, Any]] = []
    meta_rows: list[dict[str, Any]] = []
    for key in sorted(strata):
        pool = sorted(strata[key], key=lambda row: row["claim_uid"])
        picked = sorted(rng.sample(pool, quota[key]), key=lambda row: row["claim_uid"])
        weight = round(len(pool) / len(picked), 4) if picked else None
        for record in picked:
            packet.append(
                {
                    "claim_uid": record["claim_uid"],
                    "question_id": record["question_id"],
                    "question": record["question"],
                    "slice": record["slice"],
                    "answer": record["answer"],
                    "claim_text": record["claim_text"],
                    "evidence": record["evidence"],
                    "label": None,
                    "label_note": "",
                }
            )
            meta_rows.append(
                {
                    "claim_uid": record["claim_uid"],
                    "verifier_status": record["verifier_status"],
                    "slice": record["slice"],
                    "stratum": key,
                    "sampling_weight": weight,
                    "config_id": config_id,
                    "run": run_dir.name,
                }
            )

    packet.sort(key=lambda row: row["claim_uid"])
    meta_rows.sort(key=lambda row: row["claim_uid"])

    packet_path = Path(args.packet)
    meta_path = Path(args.meta)
    packet_path.parent.mkdir(parents=True, exist_ok=True)
    packet_path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in packet),
        encoding="utf-8",
    )
    meta_path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in meta_rows),
        encoding="utf-8",
    )

    print(f"Klaim total: {len(records)} | sampel: {len(packet)}")
    for key in sorted(strata):
        print(f"  {key}: populasi {len(strata[key])} | sampel {quota[key]}")
    print(f"Paket  : {packet_path}")
    print(f"Meta   : {meta_path}")


if __name__ == "__main__":
    main()
