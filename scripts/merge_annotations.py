"""Gabungkan dua anotasi blind, hitung kappa, dan buat antrean adjudikasi."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def key_of(row: dict) -> tuple[str, str]:
    return str(row["question_id"]), str(row["chunk_id"])


def cohen_kappa(pairs: list[tuple[int, int]]) -> float:
    if not pairs:
        return 0.0
    labels = sorted({label for pair in pairs for label in pair})
    total = len(pairs)
    observed = sum(1 for left, right in pairs if left == right) / total
    expected = 0.0
    for label in labels:
        left_rate = sum(1 for left, _ in pairs if left == label) / total
        right_rate = sum(1 for _, right in pairs if right == label) / total
        expected += left_rate * right_rate
    if expected >= 1.0:
        return 1.0
    return (observed - expected) / (1.0 - expected)


def main() -> int:
    parser = argparse.ArgumentParser(description="Hitung kappa anotasi blind.")
    parser.add_argument("--packet", required=True, type=Path)
    parser.add_argument("--nad", required=True, type=Path)
    parser.add_argument("--elias", required=True, type=Path)
    parser.add_argument("--questions", required=True, type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/annotations")
    args = parser.parse_args()

    packet = {key_of(row): row for row in load_jsonl(args.packet)}
    nad = {key_of(row): row for row in load_jsonl(args.nad)}
    elias = {key_of(row): row for row in load_jsonl(args.elias)}
    question_rows = {str(row["id"]): row for row in load_jsonl(args.questions)}

    missing_nad = sorted(set(packet) - set(nad))
    missing_elias = sorted(set(packet) - set(elias))
    if missing_nad or missing_elias:
        print(f"Anotasi belum lengkap. Nad kurang {len(missing_nad)}, Elias kurang {len(missing_elias)}.")
        for label, missing in (("nad", missing_nad), ("elias", missing_elias)):
            for question_id, chunk_id in missing[:5]:
                print(f"  {label}: {question_id} | {chunk_id}")
        return 1

    by_slice: dict[str, list[tuple[int, int]]] = defaultdict(list)
    disagreements = []
    for key, source in packet.items():
        question_id = key[0]
        slice_name = str(question_rows.get(question_id, {}).get("slice", "unknown"))
        left = nad[key].get("relevance")
        right = elias[key].get("relevance")
        if left is None or right is None:
            print(f"Label kosong: {question_id} | {key[1]}")
            return 1
        by_slice[slice_name].append((int(left), int(right)))
        if int(left) != int(right):
            disagreements.append(
                {
                    "question_id": question_id,
                    "slice": slice_name,
                    "chunk_id": key[1],
                    "question": source.get("question", ""),
                    "text": source.get("text", ""),
                    "relevance_nad": int(left),
                    "relevance_elias": int(right),
                    "reason_nad": nad[key].get("reason", ""),
                    "reason_elias": elias[key].get("reason", ""),
                }
            )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    kappa_path = args.output_dir / "kappa_per_slice.csv"
    with kappa_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["slice", "pairs", "kappa"])
        for slice_name, pairs in sorted(by_slice.items()):
            writer.writerow([slice_name, len(pairs), round(cohen_kappa(pairs), 4)])

    queue_path = args.output_dir / "adjudication_queue.jsonl"
    with queue_path.open("w", encoding="utf-8") as handle:
        for row in disagreements:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Kappa: {kappa_path}")
    print(f"Adjudikasi: {queue_path} ({len(disagreements)} perbedaan)")
    print("Qrels final belum dibuat. Selesaikan adjudikasi dulu.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
