"""Tulis soal pengganti test yang jawabannya ada di chunk fixed.

Dipakai untuk pilihan C: pertanyaan yang buktinya hanya ada di listing diganti
dengan pertanyaan baru dari chunk fixed dokumen yang sama.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.build_b5_dataset import (
    call_ollama,
    grounded,
    load_jsonl,
    parse_qa,
    question_overlap,
)

PROMPT = """Bacalah passage berikut dari artikel "{title}".

Passage:
{text}

Tulis satu pertanyaan dalam Bahasa Indonesia yang jawabannya ada di passage itu.
Jawabannya harus singkat dan hanya memakai isi passage. Jangan menanyakan
alamat, jam buka, harga, tarif, atau nomor telepon.

Balas hanya JSON: {{"question": "...", "answer": "..."}}"""


def rank_chunks(chunks: list[dict], min_chars: int = 300) -> list[dict]:
    candidates = [c for c in chunks if len(str(c.get("text", ""))) >= min_chars]
    if not candidates:
        candidates = chunks
    return sorted(candidates, key=lambda c: len(str(c.get("text", ""))), reverse=True)[:3]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ids", required=True, help="File berisi id per baris")
    parser.add_argument("--test", type=Path, default=ROOT / "data/benchmark/test.jsonl")
    parser.add_argument("--dev", type=Path, default=ROOT / "data/benchmark/questions_dev.jsonl")
    parser.add_argument("--chunks", type=Path, default=ROOT / "data/indexes/fixed_chunks.jsonl")
    parser.add_argument("--model", default="qwen2.5:7b-instruct-q4_K_M")
    parser.add_argument("--url", default="http://127.0.0.1:11434/api/generate")
    parser.add_argument("--out", type=Path, default=ROOT / "data/benchmark/test_replacements.draft.jsonl")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()

    ids = [
        line.strip()
        for line in Path(args.ids).read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]
    if args.limit:
        ids = ids[: args.limit]

    test = {str(row["id"]): row for row in load_jsonl(args.test)}
    benchmark = [str(row["question"]) for row in load_jsonl(args.dev)]
    benchmark += [str(row["question"]) for row in load_jsonl(args.test)]

    by_doc: dict[str, list[dict]] = defaultdict(list)
    for chunk in load_jsonl(args.chunks):
        if ":fixed:" in str(chunk["chunk_id"]):
            by_doc[str(chunk["doc_id"])].append(chunk)

    rows = []
    skipped = []
    for question_id in ids:
        source = test.get(question_id)
        if source is None:
            skipped.append((question_id, "tidak ada di test.jsonl"))
            continue
        chunks = rank_chunks(by_doc.get(str(source["source_doc_id"]), []))
        if not chunks:
            skipped.append((question_id, "tidak ada chunk fixed"))
            continue
        chunk = None
        qa = None
        reason = "tidak ada kandidat valid"
        for candidate in chunks:
            prompt = PROMPT.format(
                title=candidate.get("title", ""), text=candidate["text"]
            )
            try:
                attempt = parse_qa(call_ollama(args.model, prompt, args.url))
            except Exception as exc:
                reason = f"gagal generate: {exc}"
                continue
            if not attempt or not grounded(attempt["answer"], candidate["text"]):
                reason = "jawaban tidak grounded"
                continue
            if question_overlap(attempt["question"], benchmark, threshold=0.7):
                reason = "pertanyaan terlalu mirip"
                continue
            chunk, qa = candidate, attempt
            break
        if chunk is None or qa is None:
            skipped.append((question_id, reason))
            continue
        rows.append(
            {
                "id": question_id,
                "old_question": source["question"],
                "new_question": qa["question"],
                "answer": qa["answer"],
                "chunk_id": chunk["chunk_id"],
                "source_doc_id": chunk["doc_id"],
                "slice": source.get("slice"),
            }
        )
        print(f"{question_id}: {qa['question']} -> {qa['answer']}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"\n{len(rows)} pengganti ditulis ke {args.out}")
    if skipped:
        print("Dilewati:")
        for question_id, reason in skipped:
            print(f"  {question_id}: {reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
