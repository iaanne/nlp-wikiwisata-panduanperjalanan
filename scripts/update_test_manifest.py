"""Catat hash berkas test yang sudah dibangun ke split.json.

Tidak menyegel qrels. Penyegelan tetap lewat scripts/seal_test_qrels.py.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "benchmark"


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", type=Path, default=BENCH / "split.json")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    split = json.loads(args.split.read_text(encoding="utf-8-sig"))
    files = {
        "test_question": BENCH / "test.jsonl",
        "test_reference_answers": BENCH / "test_reference_answers.locked.jsonl",
        "test_packet": BENCH / "annotation_packet_test.jsonl",
        "test_evidence_packet": BENCH / "annotation_packet_test.evidence.jsonl",
    }
    for key, path in files.items():
        if not path.exists():
            print(f"LEWATI {key}: {path.name} tidak ada")
            continue
        split[f"{key}_file"] = path.name
        split[f"{key}_sha256"] = file_hash(path)
        print(f"{key}: {path.name} {split[f'{key}_sha256'][:16]}")
    split["test_status"] = "questions_packet_ready_pending_annotation"

    if args.dry_run:
        print("dry-run: split.json tidak ditulis")
        return 0
    args.split.write_text(
        json.dumps(split, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Ditulis: {args.split}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
