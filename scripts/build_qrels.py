"""Bentuk qrels dari beberapa anotasi blind dengan voting mayoritas."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def key_of(row: dict[str, Any]) -> tuple[str, str]:
    return str(row["question_id"]), str(row["chunk_id"])


def majority(values: list[int]) -> tuple[int | None, str]:
    """Kembalikan label mayoritas dan status kesepakatan."""
    counts = Counter(values)
    top_label, top_count = counts.most_common(1)[0]
    if len(counts) == 1:
        return top_label, "unanimous"
    needed = len(values) // 2 + 1
    if top_count >= needed:
        return top_label, "majority"
    return None, "split"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", required=True, type=Path)
    parser.add_argument(
        "--annotations",
        required=True,
        nargs="+",
        type=Path,
        help="Satu atau lebih file anotasi blind.",
    )
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    packet = {key_of(row): row for row in load_jsonl(args.packet)}

    annotations: dict[str, dict[tuple[str, str], dict[str, Any]]] = {}
    for path in args.annotations:
        rows = load_jsonl(path)
        if not rows:
            parser.error(f"Anotasi kosong: {path}")
        name = str(rows[0].get("annotator") or path.stem)
        annotations[name] = {key_of(row): row for row in rows}

    for name, rows in annotations.items():
        missing = sorted(set(packet) - set(rows))
        extra = sorted(set(rows) - set(packet))
        if missing or extra:
            print(f"Anotasi {name} tidak cocok dengan paket: kurang {len(missing)}, lebih {len(extra)}")
            return 1
        empty = [key for key, row in rows.items() if row.get("relevance") is None]
        if empty:
            print(f"Anotasi {name} masih punya {len(empty)} label kosong")
            return 1

    counts = Counter()
    labels = Counter()
    per_question: dict[str, Counter] = defaultdict(Counter)
    output_rows = []
    for key, source in packet.items():
        question_id, chunk_id = key
        votes = {
            name: int(rows[key]["relevance"]) for name, rows in annotations.items()
        }
        relevance, agreement = majority(list(votes.values()))
        counts[agreement] += 1
        if relevance is not None:
            labels[relevance] += 1
            per_question[question_id][relevance] += 1
        output_rows.append(
            {
                "question_id": question_id,
                "chunk_id": chunk_id,
                "relevance": relevance,
                "agreement": agreement,
                "votes": votes,
                "source_doc_id": source.get("source_doc_id")
                or ":".join(chunk_id.split(":")[:2]),
                "status": "final" if relevance is not None else "needs_adjudication",
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as handle:
        for row in output_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Anotator: {', '.join(sorted(annotations))}")
    print(f"Qrels: {args.output} ({len(output_rows)} baris)")
    print(f"Bulat: {counts['unanimous']} | mayoritas: {counts['majority']} | belum sepakat: {counts['split']}")
    print(f"Label final: 0={labels[0]} 1={labels[1]} 2={labels[2]}")
    tanpa_dua = sorted(q for q in per_question if per_question[q][2] == 0)
    print(f"Pertanyaan tanpa label 2: {len(tanpa_dua)} {tanpa_dua}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
