"""Validasi lalu segel qrels test.

Skrip tidak membuat label. Ia memeriksa qrels hasil adjudikasi terhadap paket
anotasi dan berkas pertanyaan, menulis qrels_test.locked.jsonl, lalu (dengan
--publish) mencatat hash-nya di split.json tanpa membuka isi label.

Contoh:
    python scripts/seal_test_qrels.py --qrels data/benchmark/qrels_test.adjudicated.jsonl
    python scripts/seal_test_qrels.py --qrels ... --publish
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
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


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def key_of(row: dict[str, Any]) -> tuple[str, str]:
    return str(row["question_id"]), str(row["chunk_id"])


def validate(
    qrels: list[dict[str, Any]],
    questions: list[dict[str, Any]],
    packet: list[dict[str, Any]],
    warn_no_must_have: bool,
    require_full_coverage: bool,
    expected_count: int,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    question_ids = [str(row["id"]) for row in questions]
    if len(question_ids) != len(set(question_ids)):
        errors.append("id pertanyaan duplikat")
    if len(question_ids) != expected_count:
        errors.append(f"pertanyaan {len(question_ids)}/{expected_count}")

    qrels_keys = [key_of(row) for row in qrels]
    if len(qrels_keys) != len(set(qrels_keys)):
        errors.append("pasangan (question_id, chunk_id) duplikat di qrels")

    packet_keys = {key_of(row) for row in packet}
    packet_by_question: dict[str, set[str]] = {}
    for question_id, chunk_id in packet_keys:
        packet_by_question.setdefault(question_id, set()).add(chunk_id)

    if require_full_coverage:
        missing = packet_keys - set(qrels_keys)
        extra = set(qrels_keys) - packet_keys
        if missing:
            errors.append(f"{len(missing)} pasangan paket belum punya label")
        if extra:
            errors.append(f"{len(extra)} pasangan qrels tidak ada di paket")

    labels: dict[str, dict[str, int]] = {}
    for row in qrels:
        question_id, chunk_id = key_of(row)
        relevance = row.get("relevance")
        if relevance is None:
            errors.append(f"{question_id}/{chunk_id}: label kosong")
            continue
        try:
            value = int(relevance)
        except (TypeError, ValueError):
            errors.append(f"{question_id}/{chunk_id}: label bukan bilangan")
            continue
        if value not in (0, 1, 2):
            errors.append(f"{question_id}/{chunk_id}: label {value} di luar 0-2")
            continue
        labels.setdefault(question_id, {})[chunk_id] = value
        if question_id not in question_ids:
            errors.append(f"{question_id}: id tidak ada di berkas pertanyaan")
        elif chunk_id not in packet_by_question.get(question_id, set()):
            errors.append(f"{question_id}/{chunk_id}: chunk tidak ada di paket")

    answerable = {str(row["id"]): bool(row["answerable"]) for row in questions}
    for question_id in question_ids:
        values = labels.get(question_id, {})
        if not values:
            errors.append(f"{question_id}: tidak punya label")
            continue
        if answerable.get(question_id, True):
            if 2 not in values.values():
                message = f"{question_id}: answerable tetapi tidak punya label 2"
                if warn_no_must_have:
                    warnings.append(message)
                else:
                    errors.append(message)
        elif 2 in values.values():
            errors.append(f"{question_id}: no_evidence tetapi punya label 2")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qrels", required=True, type=Path)
    parser.add_argument("--questions", type=Path, default=BENCH / "test.jsonl")
    parser.add_argument(
        "--packet", type=Path, default=BENCH / "annotation_packet_test.jsonl"
    )
    parser.add_argument(
        "--out", type=Path, default=BENCH / "qrels_test.locked.jsonl"
    )
    parser.add_argument("--split", type=Path, default=BENCH / "split.json")
    parser.add_argument("--answers", type=Path, default=BENCH / "test_reference_answers.locked.jsonl")
    parser.add_argument(
        "--warn-no-must-have",
        action="store_true",
        help="Jadikan pertanyaan tanpa label 2 sebagai peringatan (untuk dev).",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Tidak mewajibkan qrels menutup semua pasangan paket.",
    )
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Tulis hash dan status segel ke split.json.",
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--expected-count", type=int, default=125)
    args = parser.parse_args()

    qrels = load_jsonl(args.qrels)
    questions = load_jsonl(args.questions)
    packet = load_jsonl(args.packet)

    errors, warnings = validate(
        qrels,
        questions,
        packet,
        args.warn_no_must_have,
        not args.allow_partial,
        args.expected_count,
    )
    for message in warnings:
        print("PERINGATAN", message)
    for message in errors:
        print("GAGAL", message)

    if errors:
        print(f"\n{len(errors)} masalah; qrels belum disegel.")
        return 1

    if args.dry_run:
        print(f"\nLolos validasi: {len(qrels)} baris, {len(questions)} pertanyaan. Tidak ditulis.")
        return 0

    with args.out.open("w", encoding="utf-8", newline="\n") as handle:
        for row in qrels:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    digest = file_hash(args.out)
    print(f"Qrels disegel: {args.out} ({len(qrels)} baris)")
    print(f"sha256: {digest}")

    if args.publish:
        split = json.loads(args.split.read_text(encoding="utf-8-sig"))
        split["test_lock_status"] = "sealed"
        split["test_status"] = "sealed"
        split["test_locked_at"] = date.today().isoformat()
        split["test_question_file"] = args.questions.name
        split["test_question_sha256"] = file_hash(args.questions)
        split["qrels_test_file"] = args.out.name
        split["qrels_test_sha256"] = digest
        packet_key = (
            "test_evidence_packet" if "evidence" in args.packet.stem else "test_packet"
        )
        split[f"{packet_key}_file"] = args.packet.name
        split[f"{packet_key}_sha256"] = file_hash(args.packet)
        split["qrels_test_packet"] = packet_key
        if args.answers.exists():
            split["test_reference_answers_file"] = args.answers.name
            split["test_reference_answers_sha256"] = file_hash(args.answers)
        args.split.write_text(
            json.dumps(split, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Hash dipublikasikan di {args.split}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
