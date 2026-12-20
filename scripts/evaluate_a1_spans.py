"""Compare chunking on dev using full coverage of the original positive qrels spans."""

import argparse
import hashlib
import json
import statistics
from pathlib import Path

import numpy as np
import yaml

from wikiwisata.corpus.chunking import chunk_article
from wikiwisata.corpus.parsing import section_tree
from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.manifest import sha256_file
from wikiwisata.retrieval import Retriever

ROOT = Path(__file__).resolve().parents[1]


def covered(spans, start, end):
    """A missing token anywhere inside the original passage prevents a hit."""
    for left, right in sorted(spans):
        if left > start:
            break
        start = max(start, right)
        if start >= end:
            return True
    return False


def chunks_with_spans(article, headings, words, overlap):
    fixed = chunk_article(article, "fixed", words, overlap)
    by_strategy = {"fixed": fixed, "section": [], "hierarchical": []}
    stream = []
    for i, (section, (heading, _raw, path)) in enumerate(
        zip(article["sections"], headings, strict=True)
    ):
        if heading != section["title"]:
            raise ValueError(f"Heading mismatch: {article['doc_id']} section {i}")
        if not section["text"]:
            continue
        start = len(stream)
        tokens = f"{heading}\n{section['text']}".split()
        stream.extend(tokens)
        metadata = {key: value for key, value in fixed[0].items()
                    if key not in {"text", "chunk_id", "strategy"}}
        by_strategy["section"].append({
            **metadata, "chunk_id": f"{article['doc_id']}:section:{i}",
            "strategy": "section", "section": heading, "text": " ".join(tokens),
            "source_span": [start, len(stream)],
        })
        for offset in range(0, len(tokens), words - overlap):
            text = " ".join(tokens[offset:offset + words])
            ancestors = " > ".join(filter(None, path[:-1]))
            by_strategy["hierarchical"].append({
                **metadata, "chunk_id": f"{article['doc_id']}:hierarchical:{i}:{offset}",
                "strategy": "hierarchical", "section": heading, "heading_path": path,
                "text": f"{ancestors}\n{text}" if ancestors else text,
                "source_span": [start + offset, min(start + offset + words, len(stream))],
            })
            if offset + words >= len(tokens):
                break
    for row in fixed:
        start = int(row["chunk_id"].rsplit(":", 1)[-1])
        words_in_row = row["text"].split()
        if stream[start:start + words] != words_in_row:
            raise ValueError(f"Cannot map fixed passage: {row['chunk_id']}")
        row["source_span"] = [start, start + len(words_in_row)]
    return by_strategy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    settings_path = ROOT / "configs/pipeline.yaml"
    config = yaml.safe_load(settings_path.read_text())
    settings = {
        "embedding_model": config["embedding_model"],
        "embedding_model_revision": config["embedding_model_revision"],
    }
    articles_path = ROOT / "data/articles.jsonl"
    dev_path = ROOT / "data/benchmark/questions_dev.jsonl"
    qrels_path = ROOT / "data/benchmark/qrels_dev.jsonl"
    canonical_path = ROOT / "data/chunks_fixed.jsonl"
    snapshot_dir = ROOT / "data/snapshots"
    snapshot_hashes = {}
    variants = {name: [] for name in ("fixed", "section", "hierarchical")}
    for article in load_jsonl(articles_path):
        path = snapshot_dir / f"{article['page_id']}_{article['revision_id']}.json"
        snapshot = json.loads(path.read_text())
        source_hash = hashlib.sha256(snapshot["wikitext"].encode()).hexdigest()
        if source_hash != article["sha256"]:
            raise ValueError(f"Snapshot hash differs: {path}")
        snapshot_hashes[path.name] = source_hash
        grouped = chunks_with_spans(
            article, section_tree(snapshot["wikitext"]),
            config["fixed_chunk_words"], config["fixed_overlap_words"],
        )
        for name, chunks in grouped.items():
            variants[name].extend(chunks)
    canonical = {row["chunk_id"]: row for row in load_jsonl(canonical_path)}
    fixed = {row["chunk_id"]: row for row in variants["fixed"]}
    if canonical.keys() != fixed.keys() or any(
        row != {key: value for key, value in fixed[pid].items() if key != "source_span"}
        for pid, row in canonical.items()
    ):
        raise ValueError("Rebuilt fixed corpus does not match canonical passages")

    questions = load_jsonl(dev_path)
    positive = {q["id"]: [] for q in questions}
    for row in load_jsonl(qrels_path):
        if row["relevance"] > 0:
            positive[row["question_id"]].append(fixed[row["chunk_id"]])
    report = {
        "scope": "dev, dense, fixed qrels full-span coverage by union of top-k passages",
        "groundedness": None, "settings": settings,
        "source_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in
                          [settings_path, articles_path, dev_path, qrels_path, canonical_path,
                           ROOT / "scripts/evaluate_a1_spans.py",
                           ROOT / "src/wikiwisata/corpus/parsing.py",
                           ROOT / "src/wikiwisata/corpus/chunking.py",
                           ROOT / "src/wikiwisata/retrieval/retriever.py"]},
        "snapshot_wikitext_sha256": snapshot_hashes,
        "variants": {},
    }
    for name, chunks in variants.items():
        print(f"Indexing {name}: {len(chunks)} passages", flush=True)
        index_path = args.out / f"{name}.jsonl"
        index_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in chunks))
        retriever = Retriever(chunks, **settings, cache_path=args.out / f"{name}.cache.jsonl")
        vectors = retriever.encode_chunks()
        retriever.dense_vectors = vectors
        vector_path = args.out / f"{name}.npy"
        np.save(vector_path, vectors)
        rows = []
        for q in questions:
            passages = retriever.search(q["question"], method="dense", k=10)
            row = {"id": q["id"], "slice": q["slice"], "hits": {}}
            for k in (5, 10):
                top = passages[:k]
                gold = positive[q["id"]]
                hits = [
                    g["chunk_id"] for g in gold if covered(
                        [p["source_span"] for p in top if p["doc_id"] == g["doc_id"]],
                        *g["source_span"],
                    )
                ]
                row["hits"][str(k)] = {
                    "recalled_original_ids": hits,
                    "recall": len(hits) / len(gold) if gold else None,
                    "context_words": sum(len(p["text"].split()) for p in top),
                }
            row["ranking"] = [p["chunk_id"] for p in passages]
            rows.append(row)
        report["variants"][name] = {
            "chunks": len(chunks),
            "index_bytes": index_path.stat().st_size + vector_path.stat().st_size,
            "index_sha256": {p.name: sha256_file(p) for p in (index_path, vector_path)},
            "mean": {str(k): {
                "recall": statistics.mean(r["hits"][str(k)]["recall"]
                                          for r in rows if positive[r["id"]]),
                "context_words": statistics.mean(r["hits"][str(k)]["context_words"] for r in rows),
            } for k in (5, 10)},
            "rows": rows,
        }
    (args.out / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
