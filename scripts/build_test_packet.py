"""Bangun paket anotasi blind untuk set test dari pertanyaan dan chunk fixed.

Kandidat tiap pertanyaan terdiri dari chunk dokumen sumber dan chunk teratas
hasil hybrid retrieval. Label dan draft answer tidak ikut supaya anotasi tetap
blind.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def write_jsonl(rows: Iterable[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def sha256_text(path: Path) -> str:
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def chunk_order(chunk_id: str) -> tuple[int, str]:
    tail = chunk_id.rsplit(":", 1)[-1]
    return (int(tail) if tail.isdigit() else 10**9, chunk_id)


def build_candidates(
    source_ids: list[str],
    ranked_ids: list[str],
    per_question: int,
    source_limit: int,
) -> list[str]:
    """Ambil chunk sumber lebih dulu, lalu hasil retrieval tanpa duplikat."""
    chosen: list[str] = []
    seen: set[str] = set()
    for chunk_id in source_ids[:source_limit] + ranked_ids:
        if chunk_id in seen:
            continue
        chosen.append(chunk_id)
        seen.add(chunk_id)
        if len(chosen) >= per_question:
            break
    return chosen


def validate(rows: list[dict[str, Any]], test_ids: list[str], dev_ids: set[str]) -> None:
    seen_questions = {row["question_id"] for row in rows}
    missing = sorted(set(test_ids) - seen_questions)
    extra = sorted(seen_questions - set(test_ids))
    if missing or extra:
        raise ValueError(f"Pertanyaan tidak cocok: kurang {len(missing)}, lebih {len(extra)}")
    if set(test_ids) & dev_ids:
        raise ValueError("Ada id dev yang masuk ke test")
    keys = [(row["question_id"], row["chunk_id"]) for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("Ada pasangan pertanyaan dan chunk ganda")
    if any(row.get("relevance") is not None for row in rows):
        raise ValueError("Paket blind tidak boleh memuat label")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--questions", type=Path, default=ROOT / "data/benchmark/questions_150.draft.jsonl"
    )
    parser.add_argument("--test-ids", type=Path, default=ROOT / "data/benchmark/test_ids.txt")
    parser.add_argument("--answers", type=Path, help="Jawaban acuan draft untuk chunk bukti")
    parser.add_argument("--split", type=Path, default=ROOT / "data/benchmark/split.json")
    parser.add_argument("--chunks", type=Path, default=ROOT / "data/indexes/fixed_chunks.jsonl")
    parser.add_argument(
        "--dense-vectors", type=Path, default=ROOT / "data/indexes/fixed_dense.npy"
    )
    parser.add_argument("--per-question", type=int, default=4)
    parser.add_argument("--source-chunks", type=int, default=2)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "data/benchmark/annotation_packet_test.jsonl"
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=ROOT / "data/benchmark/annotation_packet_test.manifest.json",
    )
    parser.add_argument("--limit", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    questions = {str(row["id"]): row for row in load_jsonl(args.questions)}
    answers = {}
    if args.answers:
        answers = {str(row["id"]): row for row in load_jsonl(args.answers)}
    test_ids = [
        line.strip()
        for line in args.test_ids.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]
    if args.limit:
        test_ids = test_ids[: args.limit]

    split = json.loads(args.split.read_text(encoding="utf-8-sig"))
    dev_ids = {str(value) for value in split.get("dev_ids", [])}

    chunks = load_jsonl(args.chunks)
    by_chunk = {str(chunk["chunk_id"]): chunk for chunk in chunks}
    by_doc: dict[str, list[str]] = defaultdict(list)
    for chunk in chunks:
        by_doc[str(chunk.get("doc_id", ""))].append(str(chunk["chunk_id"]))
    for values in by_doc.values():
        values.sort(key=chunk_order)

    if not args.dry_run:
        import numpy as np

        from wikiwisata.retrieval.retriever import Retriever

        retriever = Retriever(
            chunks,
            dense_vectors=np.load(args.dense_vectors),
            cache_path=ROOT / "data/retrieval_cache.jsonl",
        )
    else:
        retriever = None

    rows: list[dict[str, Any]] = []
    missing_source: list[str] = []
    for question_id in test_ids:
        question = questions.get(question_id)
        if question is None:
            raise ValueError(f"Pertanyaan tidak ditemukan: {question_id}")
        source_doc = str(question.get("source_doc_id", ""))
        source_ids = by_doc.get(source_doc, [])
        if not source_ids:
            missing_source.append(question_id)
        if args.dry_run:
            ranked_ids: list[str] = []
        else:
            results = retriever.search(
                str(question["question"]), method="hybrid", k=args.per_question * 2
            )
            ranked_ids = [str(result["chunk_id"]) for result in results]
        evidence_ids = [
            str(value) for value in answers.get(question_id, {}).get("evidence_chunk_ids", [])
        ]
        priority = evidence_ids + source_ids
        chosen = build_candidates(
            priority,
            ranked_ids,
            args.per_question,
            len(evidence_ids) + args.source_chunks,
        )
        for chunk_id in chosen:
            chunk = by_chunk.get(chunk_id)
            if chunk is None:
                continue
            rows.append(
                {
                    "question_id": question_id,
                    "question": question["question"],
                    "chunk_id": chunk_id,
                    "text": chunk.get("text", ""),
                    "corpus_hash": question.get("corpus_hash"),
                    "relevance": None,
                    "reason": None,
                }
            )

    validate(rows, test_ids, dev_ids)

    counts = defaultdict(int)
    for row in rows:
        counts[row["question_id"]] += 1
    summary = {
        "questions": len(test_ids),
        "rows": len(rows),
        "per_question_min": min(counts.values()) if counts else 0,
        "per_question_max": max(counts.values()) if counts else 0,
        "source_doc_missing": missing_source,
    }
    print(json.dumps(summary, ensure_ascii=False))

    if args.dry_run:
        return 0

    write_jsonl(rows, args.output)
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "blind": True,
        "method": "hybrid fixed",
        "per_question": args.per_question,
        "source_chunks": args.source_chunks,
        "questions_file": str(args.questions),
        "question_sha256": sha256_text(args.questions),
        "test_ids_sha256": sha256_text(args.test_ids),
        "packet_sha256": sha256_text(args.output),
        "summary": summary,
    }
    args.manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Ditulis {len(rows)} baris ke {args.output}")
    print(f"Manifest: {args.manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
