"""Anotasi blind satu per satu dari paket pertanyaan-passage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def save_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)


def key_of(row: dict) -> tuple[str, str]:
    return str(row["question_id"]), str(row["chunk_id"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Anotasi blind per passage.")
    parser.add_argument("--packet", required=True, type=Path)
    parser.add_argument("--annotator", required=True, choices=["nad", "elias", "ian"])
    parser.add_argument("--output", type=Path)
    parser.add_argument("--summary", action="store_true")
    parser.add_argument(
        "--redo",
        action="store_true",
        help="Izinkan mengubah label yang sudah diisi.",
    )
    args = parser.parse_args()

    output = args.output or (
        ROOT / "data/annotations/blind" / f"{args.annotator}_dev.jsonl"
    )
    packet = load_jsonl(args.packet)
    existing = {}
    if output.exists():
        existing = {key_of(row): row for row in load_jsonl(output)}

    if args.summary:
        labeled = sum(1 for row in packet if key_of(row) in existing)
        print(f"{labeled}/{len(packet)} sudah diberi label")
        return 0

    for index, row in enumerate(packet, 1):
        key = key_of(row)
        current = existing.get(key)
        if current and current.get("relevance") is not None and not args.redo:
            continue

        print(f"\n[{index}/{len(packet)}] {row['question_id']} | {row['chunk_id']}")
        print("Pertanyaan:", row.get("question", ""))
        print("Passage:", str(row.get("text", "")))
        print("Label: 0=tidak relevan, 1=mendukung sebagian, 2=wajib, s=lewati, q=keluar")

        while True:
            answer = input("relevance> ").strip().lower()
            if answer == "q":
                save_jsonl(output, list(existing.values()))
                print(f"Tersimpan di {output}")
                return 0
            if answer == "s":
                break
            if answer in {"0", "1", "2"}:
                reason = input("alasan singkat> ").strip()
                existing[key] = {
                    **row,
                    "relevance": int(answer),
                    "reason": reason,
                    "annotator": args.annotator,
                }
                save_jsonl(output, list(existing.values()))
                break
            print("Masukkan 0, 1, 2, s, atau q.")

    save_jsonl(output, list(existing.values()))
    print(f"Selesai. Label tersimpan di {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
