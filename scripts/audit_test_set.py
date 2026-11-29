"""Audit kelayakan test set terhadap indeks yang dipakai B2/B3.

Menghitung berapa pertanyaan test yang buktinya ada di chunk `fixed`, berapa
yang hanya ada di `listing`, serta memeriksa slice multi_hop dan temporal.
Jalankan setelah scripts/build_test_set.py.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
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


def template(question: str) -> str:
    text = question.casefold()
    if "di mana alamat" in text:
        return "alamat"
    if "jam berapa" in text:
        return "jam"
    if "berapa harga" in text or "berapa biaya" in text:
        return "harga"
    if "apa yang perlu saya tahu" in text:
        return "deskripsi"
    return "lain"


def build_report() -> dict[str, Any]:
    questions = load_jsonl(BENCH / "test.jsonl")
    answers = {row["id"]: row for row in load_jsonl(BENCH / "test_reference_answers.locked.jsonl")}
    draft = {row["id"]: row for row in load_jsonl(BENCH / "questions_150.draft.jsonl")}

    docs: dict[str, list[dict]] = {}
    for strategy in ("fixed", "listing", "section"):
        for line in (ROOT / "data" / f"chunks_{strategy}.jsonl").read_text(
            encoding="utf-8"
        ).splitlines():
            row = json.loads(line)
            docs.setdefault(str(row["doc_id"]), []).append(row)

    slices = Counter(row["slice"] for row in questions)
    statuses = Counter(row["answer_status"] for row in answers.values())
    types = Counter(row["answer_type"] for row in answers.values())
    evidence_strategy = Counter()
    fixed_answerable = 0
    listing_only = 0
    for question in questions:
        answer = answers[question["id"]]
        ids = answer["evidence_chunk_ids"]
        strategies = {value.split(":")[2] for value in ids if len(value.split(":")) > 2}
        if strategies:
            evidence_strategy.update(strategies)
        else:
            evidence_strategy["-"] += 1
        if "fixed" in strategies:
            fixed_answerable += 1
        elif "listing" in strategies:
            listing_only += 1

    multi_hop = [row for row in questions if row["slice"] == "multi_hop"]
    multi_single = 0
    for question in multi_hop:
        answer = draft[question["id"]].get("draft_answer")
        values = [str(value) for value in answer.values()] if isinstance(answer, dict) else [str(answer)]
        doc_chunks = docs.get(str(question["source_doc_id"]), [])
        if values and any(
            all(value.casefold() in row["text"].casefold() for value in values)
            for row in doc_chunks
        ):
            multi_single += 1

    temporal = [row for row in questions if row["slice"] == "temporal_conflict"]
    real_pair = [row["id"] for row in temporal if row["source_doc_id"] == "2728:38824"]

    return {
        "questions": len(questions),
        "slices": dict(slices),
        "answer_status": dict(statuses),
        "answer_type": dict(types),
        "evidence_strategy": dict(evidence_strategy),
        "fixed_index_answerable": fixed_answerable,
        "listing_only": listing_only,
        "templates": dict(Counter(template(row["question"]) for row in questions)),
        "multi_hop": len(multi_hop),
        "multi_hop_single_chunk": multi_single,
        "temporal": len(temporal),
        "temporal_real_revision_pair": real_pair,
        "needs_human_review": sum(1 for row in answers.values() if row["needs_human_review"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    report = build_report()
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text("```json\n" + text + "\n```\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
