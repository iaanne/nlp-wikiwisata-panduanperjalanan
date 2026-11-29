"""Bentuk paket anotasi blind alternatif untuk 125 pertanyaan test.

Setiap pertanyaan mendapat chunk bukti (bila ada), tiga chunk lain dari dokumen
yang sama, dan satu chunk pengalih dari halaman lain. Label selalu null.
Paket tidak memuat jawaban acuan maupun label. Paket resmi 500 baris dibangun
oleh scripts/build_test_packet.py; paket ini dipakai bila indeks final
menggabungkan fixed, listing, dan section.
"""

from __future__ import annotations

import argparse
import json
import random
import re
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


def words(value: str) -> set[str]:
    return set(re.findall(r"\w+", value.casefold()))


def load_chunks() -> tuple[dict[str, dict[str, list[dict]]], dict[str, dict]]:
    by_doc: dict[str, dict[str, list[dict]]] = {}
    by_id: dict[str, dict] = {}
    for strategy in ("fixed", "listing", "section"):
        for line in (ROOT / "data" / f"chunks_{strategy}.jsonl").read_text(
            encoding="utf-8"
        ).splitlines():
            row = json.loads(line)
            by_doc.setdefault(str(row["doc_id"]), {}).setdefault(strategy, []).append(row)
            by_id[str(row["chunk_id"])] = row
    return by_doc, by_id


def choose(pool: list[dict], exclude: set[str], query: str, count: int) -> list[dict]:
    ranked = sorted(
        (row for row in pool if row["chunk_id"] not in exclude),
        key=lambda row: (
            -len(words(row["text"]) & words(query)),
            row["chunk_id"],
        ),
    )
    return ranked[:count]


def distractor(
    by_doc: dict[str, dict[str, list[dict]]],
    strategy: str,
    page_id: str,
    exclude: set[str],
    offset: int = 0,
) -> dict:
    candidates = []
    for doc_id in sorted(by_doc, key=lambda value: (value.split(":")[0], value)):
        if doc_id.split(":")[0] == page_id:
            continue
        pool = by_doc[doc_id].get(strategy) or by_doc[doc_id].get("fixed") or []
        candidates.extend(row for row in pool if row["chunk_id"] not in exclude)
    if not candidates:
        raise SystemExit("Tidak ada chunk pengalih")
    return candidates[offset % len(candidates)]


def build(questions_path: Path, answers_path: Path, seed: int) -> list[dict]:
    questions = load_jsonl(questions_path)
    answers = {row["id"]: row for row in load_jsonl(answers_path)}
    by_doc, by_id = load_chunks()

    rows: list[dict] = []
    for question in questions:
        qid = question["id"]
        answer = answers[qid]
        doc_id = str(question["source_doc_id"])
        page_id = doc_id.split(":")[0]
        gold_ids = [value for value in answer["evidence_chunk_ids"] if value in by_id]
        query = question["question"] + " " + " ".join(
            str(value) for value in ([answer["answer"]] if not isinstance(answer["answer"], dict) else answer["answer"].values())
        )
        chosen: list[dict] = [by_id[value] for value in gold_ids]

        if gold_ids:
            strategy = by_id[gold_ids[0]]["strategy"]
            pool = by_doc[doc_id].get(strategy, [])
            chosen += choose(pool, {row["chunk_id"] for row in chosen}, query, 3)
            if len(chosen) < 4:
                for other in ("fixed", "listing", "section"):
                    if other == strategy:
                        continue
                    chosen += choose(
                        by_doc[doc_id].get(other, []),
                        {row["chunk_id"] for row in chosen},
                        query,
                        4 - len(chosen),
                    )
        else:
            # no_evidence: tampilkan chunk yang menyebut entitas, lalu lead dokumen.
            entity = re.sub(r"^(Berapa harga masuk|Berapa harga tiket)\s+", "", question["question"])
            entity = entity.split(" di ")[0]
            entity_words = words(entity)
            mentions = [
                row
                for strategy in ("listing", "fixed", "section")
                for row in by_doc[doc_id].get(strategy, [])
                if entity_words and len(words(row["text"]) & entity_words) >= min(2, len(entity_words))
            ]
            chosen += mentions[:3]
            if len(chosen) < 4:
                chosen += choose(
                    by_doc[doc_id].get("fixed", []),
                    {row["chunk_id"] for row in chosen},
                    query,
                    4 - len(chosen),
                )

        if len(chosen) < 4:
            chosen += choose(
                [row for pool in by_doc[doc_id].values() for row in pool],
                {row["chunk_id"] for row in chosen},
                query,
                4 - len(chosen),
            )
        chosen = chosen[:4]
        used = {row["chunk_id"] for row in chosen}
        offset = int(qid[1:]) if qid[1:].isdigit() else 0
        while len(chosen) < 5:
            extra = distractor(
                by_doc,
                chosen[0]["strategy"] if chosen else "fixed",
                page_id,
                used,
                offset,
            )
            chosen.append(extra)
            used.add(extra["chunk_id"])
            offset += 1
        for chunk in chosen:
            rows.append(
                {
                    "question_id": qid,
                    "question": question["question"],
                    "slice": question["slice"],
                    "chunk_id": chunk["chunk_id"],
                    "doc_id": chunk["doc_id"],
                    "revision_id": chunk["revision_id"],
                    "chunking": chunk["strategy"],
                    "text": chunk["text"],
                    "relevance": None,
                    "reason": "",
                    "corpus_hash": question["corpus_hash"],
                    "annotation_status": "unlabeled",
                }
            )

    random.Random(seed).shuffle(rows)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=Path, default=BENCH / "test.jsonl")
    parser.add_argument(
        "--answers",
        type=Path,
        default=BENCH / "test_reference_answers.locked.jsonl",
    )
    parser.add_argument(
        "--out", type=Path, default=BENCH / "annotation_packet_test.evidence.jsonl"
    )
    parser.add_argument("--seed", type=int, default=20261130)
    args = parser.parse_args()

    rows = build(args.questions, args.answers, args.seed)
    with args.out.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    per_question: dict[str, int] = {}
    for row in rows:
        per_question[row["question_id"]] = per_question.get(row["question_id"], 0) + 1
    print(f"paket: {len(rows)} baris untuk {len(per_question)} pertanyaan -> {args.out}")
    print("baris per pertanyaan:", sorted(set(per_question.values())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
