"""Screening lexical near-duplicate; tidak mengubah corpus, split, qrels atau konfigurasi."""
from __future__ import annotations

import argparse
import itertools
import json
import re
import unicodedata
from pathlib import Path

from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.manifest import sha256_file, sha256_text

ROOT = Path(__file__).resolve().parents[1]


def tokens(text):
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold(), flags=re.UNICODE)


def shingles(text, size):
    words = tokens(text)
    if len(words) < size:
        return {tuple(words)} if words else set()
    return {tuple(words[i:i + size]) for i in range(len(words) - size + 1)}


def jaccard(left, right):
    if not left or not right:
        return 0.0
    common = len(left & right)
    return common / (len(left) + len(right) - common)


def compare_pairs(left, right=None, *, size, threshold):
    a = [(row, shingles(row["text"], size)) for row in left]
    b = [(row, shingles(row["text"], size)) for row in right] if right is not None else None
    pairs = itertools.product(a, b) if b is not None else itertools.combinations(a, 2)
    count, found = 0, []
    for (one, words1), (two, words2) in pairs:
        count += 1
        score = jaccard(words1, words2)
        exact = bool(words1 and words2) and tokens(one["text"]) == tokens(two["text"])
        if score >= threshold or exact:
            found.append({"left": one["id"], "right": two["id"], "jaccard": round(score, 6),
                          "exact_normalized": exact,
                          "same_page": one.get("page_id") == two.get("page_id") if "page_id" in one else None})
    return count, found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    register = ROOT / "data/source_register.jsonl"
    dev = ROOT / "data/benchmark/questions_dev.jsonl"
    test = ROOT / "data/benchmark/test.jsonl"
    docs = []
    sources = [register, dev, test]
    for row in load_jsonl(register):
        snapshot = ROOT / row["snapshot_path"]
        data = json.loads(snapshot.read_text())
        assert sha256_text(data["wikitext"]) == row["sha256"]
        docs.append({"id": f"{row['page_id']}:{row['revision_id']}", "page_id": row["page_id"],
                     "text": data["wikitext"]})
        sources.append(snapshot)
    dev_rows, test_rows = load_jsonl(dev), load_jsonl(test)
    query = lambda r: {"id": r["id"], "text": r["question"]}
    count_docs, doc_pairs = compare_pairs(docs, size=5, threshold=0.8)
    count_questions, question_pairs = compare_pairs([query(r) for r in dev_rows], [query(r) for r in test_rows],
                                                     size=3, threshold=0.5)
    pages = lambda rows: {str(r["source_doc_id"]).split(":")[0] for r in rows if r.get("source_doc_id")}
    result = {
        "scope": "screening lexical; bukan jaminan tidak ada paraphrase/semantic leakage",
        "method": {"normalization": "Unicode NFKC, casefold, Unicode word tokens",
                   "corpus": "5-token shingle Jaccard >= 0.8 pada wikitext mentah",
                   "cross_split_questions": "3-token shingle Jaccard >= 0.5",
                   "decision": "kandidat saja, tidak menghapus/mengubah data locked"},
        "documents": len(docs), "document_pairs_checked": count_docs,
        "document_candidates": doc_pairs,
        "dev_items": len(dev_rows), "test_items": len(test_rows),
        "cross_split_pairs_checked": count_questions,
        "cross_split_question_candidates": question_pairs,
        "source_page_overlap": sorted(pages(dev_rows) & pages(test_rows)),
        "source_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in sources},
    }
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out.exists() and args.out.read_text() != text:
        raise ValueError("Audit berbeda sudah ada; gunakan lokasi baru")
    if not args.out.exists():
        args.out.write_text(text)
    print(json.dumps({k: v for k, v in result.items() if k not in {"source_sha256", "method"}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
