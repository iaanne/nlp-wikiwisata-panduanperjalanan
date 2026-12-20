"""Reuse saved dev planner queries to isolate their effect on retrieval."""

import argparse
import json
import statistics
from pathlib import Path

import yaml

from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.manifest import sha256_file
from wikiwisata.experiments.retrieval import dedupe_passages, load_retriever, search

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data/benchmark"
RUN = ROOT / "artifacts/ian/runs/B4-Q3-NF4-DEV-dev-13-20261212T095940Z"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output file.")
    question_path = BENCH / "questions_dev.jsonl"
    qrels_path = BENCH / "qrels_dev.jsonl"
    questions = load_jsonl(question_path)
    outputs_path = RUN / "outputs.jsonl"
    outputs = load_jsonl(outputs_path)
    if [q["id"] for q in questions] != [o["id"] for o in outputs]:
        raise ValueError("Recorded output IDs do not match the dev split")
    manifest_path = RUN / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if manifest["split"] != "dev" or manifest["split_hash"] != sha256_file(question_path):
        raise ValueError("Dev split hash differs from the recorded run")
    config_path = RUN / "config.resolved.yaml"
    config = yaml.safe_load(config_path.read_text())
    if config["budget"].get("truncate_context") or any(o["rerank_used"] for o in outputs):
        raise ValueError("This experiment assumes no recorded rerank or context truncation")
    strategy = config["retrieval"]["chunking"]
    retriever = load_retriever(strategy)
    if retriever.index_hash() != manifest["index_hash"]:
        raise ValueError("Retriever index differs from the recorded run")
    retriever.cache_path = args.out.with_suffix(".cache.jsonl")
    if retriever.cache_path.exists():
        parser.error("Choose an unused companion cache path.")

    gold = {q["id"]: set() for q in questions}
    for row in load_jsonl(qrels_path):
        if row["relevance"] > 0:
            gold[row["question_id"]].add(row["chunk_id"])
    rows = []
    for q, output in zip(questions, outputs, strict=True):
        queries = list(dict.fromkeys([q["question"], *output["sub_questions"]]))
        ranked = [search(retriever, config, {**q, "question": query}, force_rerank=False)
                  for query in queries]
        first = ranked[0]
        planned = dedupe_passages([p for ranking in ranked for p in ranking])
        row = {"id": q["id"], "slice": q["slice"], "queries": len(queries),
               "recorded_retry_count": output["retry_count"]}
        for name, passages in (("fixed", first), ("planned", planned)):
            ids = [p["passage_id"] for p in passages]
            expected = gold[q["id"]]
            row[name] = {
                "ids": ids,
                "pool_recall": len(expected.intersection(ids)) / len(expected) if expected else None,
                "context_words": sum(len(p["text"].split()) for p in passages),
            }
        row["historical_passages_match"] = (
            row["planned"]["ids"] == output["retrieved_passage_ids"]
        )
        rows.append(row)

    slices = {"all": rows}
    for name in ("easy", "multi_hop", "temporal_conflict", "no_evidence"):
        slices[name] = [row for row in rows if row["slice"] == name]
    summary = {}
    for name, group in slices.items():
        summary[name] = {"questions": len(group)}
        for arm in ("fixed", "planned"):
            recalls = [r[arm]["pool_recall"] for r in group if r[arm]["pool_recall"] is not None]
            summary[name][arm] = {
                "recall_questions": len(recalls),
                "pool_recall": statistics.mean(recalls) if recalls else None,
                "mean_context_words": statistics.mean(r[arm]["context_words"] for r in group)
                if group else None,
            }

    artifacts = [question_path, qrels_path, outputs_path, manifest_path, config_path]
    artifacts += [ROOT / f"data/indexes/{strategy}_{suffix}"
                  for suffix in ("index.json", "dense.npy", "chunks.jsonl")]
    artifacts.append(ROOT / "scripts/evaluate_a6_dev_retrieval.py")
    report = {
        "scope": "retrieval only, original query vs original plus saved planner queries",
        "source_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in artifacts},
        "summary": summary, "rows": rows,
    }
    with args.out.open("x") as handle:
        handle.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
