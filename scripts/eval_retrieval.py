"""Evaluasi retrieval dev terhadap qrels.

Contoh:

    python scripts/eval_retrieval.py --method bm25 --chunks data/chunks_fixed.jsonl \
        --tag bm25-fixed

    python scripts/eval_retrieval.py --run artifacts/ian/runs/<run_id>/outputs.jsonl \
        --tag b2-dev
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wikiwisata.evaluation import retrieval_eval  # noqa: E402


def _read_chunks(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluasi retrieval terhadap qrels")
    parser.add_argument("--qrels", default="data/benchmark/qrels_dev.jsonl")
    parser.add_argument("--questions", default="data/benchmark/questions_dev.jsonl")
    parser.add_argument("--run", help="JSONL hasil run yang sudah ada")
    parser.add_argument("--method", default="bm25", choices=("bm25", "dense", "hybrid"))
    parser.add_argument("--chunks", default="data/chunks_fixed.jsonl")
    parser.add_argument("--dense-vectors", help="file .npy vektor dense")
    parser.add_argument("--top", type=int, default=10, help="kedalaman retrieval")
    parser.add_argument("--rerank", action="store_true", help="pakai cross-encoder")
    parser.add_argument("--reranker-model", default=None)
    parser.add_argument("--k", type=int, nargs="+", default=[5, 10])
    parser.add_argument("--cache", default="data/retrieval_cache.jsonl")
    parser.add_argument("--out-dir", default="artifacts/nad")
    parser.add_argument("--tag", default=None)
    args = parser.parse_args()

    ks = sorted(args.k)
    top = max(args.top, max(ks))
    tag = args.tag or (f"{args.method}-fixed" if not args.run else Path(args.run).parent.name)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    qrels = retrieval_eval.load_qrels(args.qrels)
    questions = retrieval_eval.load_questions(args.questions)

    if args.run:
        rankings = retrieval_eval.load_results(args.run)
        source = args.run
    else:
        chunks = _read_chunks(Path(args.chunks))
        vectors = None
        if args.dense_vectors:
            import numpy as np

            vectors = np.load(args.dense_vectors)
        try:
            reranker = args.reranker_model
            if args.rerank and reranker is None:
                from wikiwisata.experiments.retrieval import reranker_from_config

                reranker = reranker_from_config()
            rankings = retrieval_eval.retrieve_rankings(
                chunks,
                questions.values(),
                method=args.method,
                k=top,
                cache_path=args.cache,
                dense_vectors=vectors,
                rerank=args.rerank,
                reranker_model=reranker,
            )
        except RuntimeError as error:
            raise SystemExit(f"Retrieval gagal: {error}") from error
        source = f"{args.method} on {args.chunks}" + (" + rerank" if args.rerank else "")

    rows = retrieval_eval.evaluate_rankings(rankings, qrels, questions, ks)
    summary = retrieval_eval.summarize(rows, ks)

    retrieval_eval.write_csv(rows, out_dir / f"per_question_{tag}.csv")
    retrieval_eval.write_csv(summary, out_dir / f"metrics_{tag}.csv")
    k_recall = min(ks)
    retrieval_eval.write_error_analysis(
        rows, rankings, questions, qrels, out_dir / f"error_analysis_{tag}.md", ks
    )
    failures = sum(1 for row in rows if float(row[f"recall@{k_recall}"]) == 0.0)
    partial = sum(
        1 for row in rows if 0.0 < float(row[f"recall@{k_recall}"]) < 1.0
    )

    meta = {
        "tag": tag,
        "source": source,
        "method": args.method if not args.run else "precomputed",
        "top_k": top,
        "ks": ks,
        "qrels": args.qrels,
        "questions": args.questions,
        "evaluated_questions": len(rows),
        "questions_without_relevant_passage": len(questions) - len(rows),
        "failures_at_k": {str(k_recall): failures},
        "partial_misses_at_k": {str(k_recall): partial},
    }
    (out_dir / f"meta_{tag}.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    metric_names = retrieval_eval._metric_names(ks)
    header = "slice".ljust(12) + "n".rjust(4) + "".join(
        name.rjust(14) for name in metric_names
    )
    print(header)
    for row in summary:
        print(
            str(row["slice"]).ljust(12)
            + str(row["n_questions"]).rjust(4)
            + "".join(f"{row[name]:14.4f}" for name in metric_names)
        )
    print(
        f"\nPertanyaan tanpa passage relevan (tidak dinilai retrieval): "
        f"{len(questions) - len(rows)}"
    )
    print(f"Ditulis ke {out_dir} dengan tag '{tag}'.")


if __name__ == "__main__":
    main()
