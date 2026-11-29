"""Periksa satu file anotasi blind terhadap paket anotasi.

Dipakai sebelum merge, supaya paket yang berbeda, label kosong, atau baris
ganda ketahuan lebih awal.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def key_of(row: dict) -> tuple[str, str]:
    return str(row["question_id"]), str(row["chunk_id"])


def fingerprint(keys: list[tuple[str, str]]) -> str:
    blob = "\n".join(f"{question}|{chunk}" for question, chunk in sorted(keys))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]


def main() -> int:
    parser = argparse.ArgumentParser(description="Periksa kelengkapan anotasi blind.")
    parser.add_argument("--packet", required=True, type=Path)
    parser.add_argument("--annotations", required=True, type=Path)
    parser.add_argument("--questions", type=Path)
    parser.add_argument(
        "--annotator",
        help="Nama annotator yang diharapkan. Peringatkan kalau isinya berbeda.",
    )
    parser.add_argument("--show-missing", type=int, default=10)
    args = parser.parse_args()

    packet_rows = load_jsonl(args.packet)
    packet_keys = [key_of(row) for row in packet_rows]
    packet_set = set(packet_keys)
    packet_question = {key: str(row["question_id"]) for key, row in zip(packet_keys, packet_rows)}

    if not args.annotations.exists():
        print(f"File tidak ada: {args.annotations}")
        return 1

    annotation_rows = load_jsonl(args.annotations)
    counts = Counter(key_of(row) for row in annotation_rows)
    duplicates = {key: count for key, count in counts.items() if count > 1}
    labelled = {
        key_of(row): row.get("relevance")
        for row in annotation_rows
        if row.get("relevance") is not None
    }
    extra = sorted(set(counts) - packet_set)
    missing = [key for key in packet_keys if key not in labelled]

    print(f"Paket      : {len(packet_keys)} passage, {len(packet_set)} unik, fingerprint {fingerprint(packet_keys)}")
    print(f"Anotasi    : {len(annotation_rows)} baris, {len(labelled)} berlabel, fingerprint {fingerprint(list(counts))}")

    distribution = Counter(str(value) for value in labelled.values())
    if distribution:
        print("Sebaran    : " + ", ".join(f"{label}={distribution[label]}" for label in sorted(distribution)))

    annotators = Counter(str(row.get("annotator", "?")) for row in annotation_rows)
    print("Annotator  : " + ", ".join(f"{name}={count}" for name, count in annotators.most_common()))

    problems = 0
    if args.annotator:
        expected = args.annotator.lower()
        wrong = {name: count for name, count in annotators.items() if name.lower() != expected}
        if wrong:
            problems += 1
            detail = ", ".join(f"{name}={count}" for name, count in wrong.items())
            print(f"Bukan {args.annotator} : {detail}. Label ini bukan anotasi manusia yang diminta.")
    if duplicates:
        problems += 1
        print(f"Ganda      : {len(duplicates)} pasangan muncul lebih dari sekali")
        for key, count in list(duplicates.items())[:5]:
            print(f"  {key[0]} | {key[1]} x{count}")
    if extra:
        problems += 1
        print(f"Asing      : {len(extra)} baris tidak ada di paket, kemungkinan paket berbeda")
        for key in extra[:5]:
            print(f"  {key[0]} | {key[1]}")
    if missing:
        problems += 1
        print(f"Kurang     : {len(missing)}/{len(packet_keys)} passage belum berlabel")
        for key in missing[: args.show_missing]:
            print(f"  {key[0]} | {key[1]}")
        if len(missing) > args.show_missing:
            print(f"  ... {len(missing) - args.show_missing} lagi")

    if args.questions:
        question_rows = {str(row["id"]): row for row in load_jsonl(args.questions)}
        per_question = defaultdict(lambda: [0, 0])
        for key in packet_keys:
            question_id = packet_question[key]
            per_question[question_id][1] += 1
            if key in labelled:
                per_question[question_id][0] += 1
        partial = [
            (question_id, done, total)
            for question_id, (done, total) in per_question.items()
            if done < total
        ]
        if partial:
            print(f"Per tanya  : {len(partial)} pertanyaan belum lengkap")
            for question_id, done, total in sorted(partial)[: args.show_missing]:
                name = question_rows.get(question_id, {}).get("slice", "?")
                print(f"  {question_id} ({name}) {done}/{total}")
        else:
            print(f"Per tanya  : lengkap untuk {len(per_question)} pertanyaan")

    if problems:
        print("Status     : BELUM siap merge")
        return 1
    print("Status     : siap merge")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
