"""Evaluasi retrieval terhadap qrels: muat data, hitung, dan tulis laporan."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from .metrics import evaluate_query, mean

DEFAULT_KS: tuple[int, ...] = (5, 10)
RESULT_KEYS = (
    "results",
    "passages",
    "retrieved",
    "context",
    "retrieved_passage_ids",
)


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    with Path(path).open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def load_qrels(path: str | Path) -> dict[str, dict[str, int]]:
    """qrels menjadi {question_id: {chunk_id: relevance}}."""
    qrels: dict[str, dict[str, int]] = {}
    for row in read_jsonl(path):
        question_id = str(row["question_id"])
        qrels.setdefault(question_id, {})[str(row["chunk_id"])] = int(
            row["relevance"]
        )
    return qrels


def load_questions(path: str | Path) -> dict[str, dict[str, Any]]:
    return {str(row["id"]): row for row in read_jsonl(path)}


def _item_id(item: Any) -> str | None:
    if isinstance(item, str):
        return item
    if isinstance(item, Mapping):
        for key in ("chunk_id", "passage_id", "id"):
            value = item.get(key)
            if value:
                return str(value)
    return None


def results_from_rows(rows: Iterable[dict[str, Any]]) -> dict[str, list[str]]:
    """Ambil peringkat chunk dari file hasil run (outputs/retrieval_runs)."""
    rankings: dict[str, list[str]] = {}
    for row in rows:
        question_id = row.get("question_id") or row.get("id")
        if not question_id:
            continue
        payload: Any = None
        for key in RESULT_KEYS:
            if row.get(key):
                payload = row[key]
                break
        if payload is None:
            payload = row.get("chunks") or row.get("cited_chunk_ids") or []
        ids = [item for item in (_item_id(entry) for entry in payload or []) if item]
        seen: set[str] = set()
        ordered: list[str] = []
        for chunk_id in ids:
            if chunk_id not in seen:
                seen.add(chunk_id)
                ordered.append(chunk_id)
        rankings[str(question_id)] = ordered
    return rankings


def load_results(path: str | Path) -> dict[str, list[str]]:
    return results_from_rows(read_jsonl(path))


def retrieve_rankings(
    chunks: Sequence[dict[str, Any]],
    questions: Iterable[dict[str, Any]],
    method: str = "bm25",
    k: int = 10,
    cache_path: str | Path = "data/retrieval_cache.jsonl",
    dense_vectors: Any = None,
    rerank: bool = False,
    reranker_model: str | None = None,
) -> dict[str, list[str]]:
    """Jalankan retriever in-process dan kembalikan peringkat chunk per soal."""
    from wikiwisata.retrieval.retriever import Retriever

    retriever = Retriever(
        list(chunks),
        dense_vectors=dense_vectors,
        cache_path=cache_path,
        reranker_model=reranker_model,
    )
    rankings: dict[str, list[str]] = {}
    for question in questions:
        results = retriever.search(
            str(question["question"]), method=method, k=k, rerank=rerank
        )
        rankings[str(question["id"])] = [
            str(passage["chunk_id"]) for passage in results
        ]
    return rankings


def evaluate_rankings(
    rankings: Mapping[str, Sequence[str]],
    qrels: Mapping[str, Mapping[str, int]],
    questions: Mapping[str, Mapping[str, Any]],
    ks: Sequence[int] = DEFAULT_KS,
) -> list[dict[str, Any]]:
    """Satu baris metrik per pertanyaan yang punya passage relevan."""
    rows: list[dict[str, Any]] = []
    for question_id in questions:
        if question_id not in rankings:
            continue
        graded = dict(qrels.get(question_id, {}))
        if not any(relevance > 0 for relevance in graded.values()):
            continue
        ranked = list(rankings[question_id])
        row: dict[str, Any] = {
            "question_id": question_id,
            "slice": questions[question_id].get("slice"),
            "answerable": questions[question_id].get("answerable"),
            "n_relevant": sum(1 for relevance in graded.values() if relevance > 0),
            "n_retrieved": len(ranked),
            "relevant_ranks": ",".join(
                str(rank)
                for rank, chunk_id in enumerate(ranked, start=1)
                if graded.get(chunk_id, 0) > 0
            ),
        }
        row.update(evaluate_query(ranked, graded, ks))
        rows.append(row)
    return rows


def _metric_names(ks: Sequence[int]) -> list[str]:
    names = ["mrr"]
    for k in ks:
        names.extend((f"precision@{k}", f"recall@{k}", f"ndcg@{k}"))
    return names


def summarize(
    rows: Sequence[Mapping[str, Any]], ks: Sequence[int] = DEFAULT_KS
) -> list[dict[str, Any]]:
    """Rata-rata metrik per slice plus baris 'all'."""
    groups: dict[str, list[Mapping[str, Any]]] = {}
    for row in rows:
        groups.setdefault(str(row.get("slice")), []).append(row)
    groups["all"] = list(rows)
    summary: list[dict[str, Any]] = []
    for slice_name in ("easy", "multi_hop", "temporal_conflict", "no_evidence", "all"):
        if slice_name not in groups:
            continue
        subset = groups[slice_name]
        record: dict[str, Any] = {
            "slice": slice_name,
            "n_questions": len(subset),
        }
        for name in _metric_names(ks):
            record[name] = round(mean(row[name] for row in subset), 4)
        summary.append(record)
    return summary


def write_csv(rows: Sequence[Mapping[str, Any]], path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        target.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with target.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_error_analysis(
    rows: Sequence[Mapping[str, Any]],
    rankings: Mapping[str, Sequence[str]],
    questions: Mapping[str, Mapping[str, Any]],
    qrels: Mapping[str, Mapping[str, int]],
    path: str | Path,
    ks: Sequence[int] = DEFAULT_KS,
    top_show: int = 5,
) -> int:
    """Tulis baris Markdown untuk pertanyaan tanpa hasil relevan di top-k."""
    k_recall = min(ks)
    failures = [row for row in rows if float(row[f"recall@{k_recall}"]) == 0.0]
    partial = [
        row
        for row in rows
        if 0.0 < float(row[f"recall@{k_recall}"]) < 1.0
    ]
    lines = [
        f"# Analisis kesalahan retrieval (menampilkan {top_show} hasil teratas)",
        "",
        "Kegagalan berarti tidak ada passage berlabel relevan di hasil teratas.",
        "ID yang tidak tercatat di qrels dianggap tidak relevan (pooled qrels),",
        "jadi kegagalan di sini bisa juga berarti passage relevan tidak pernah",
        "ikut dinilai anotator.",
        "",
        f"Total pertanyaan dinilai: {len(rows)}; gagal total di k={k_recall}: "
        f"{len(failures)}; sebagian passage relevan terlewat: {len(partial)}.",
        "",
    ]
    for title, group in (
        ("Kegagalan total", failures),
        ("Passage relevan terlewat sebagian", partial),
    ):
        if not group:
            continue
        lines.extend([f"## {title}", ""])
        for row in group:
            question_id = str(row["question_id"])
            question = questions.get(question_id, {})
            graded = qrels.get(question_id, {})
            gold = sorted(
                (chunk_id for chunk_id, relevance in graded.items() if relevance > 0),
                key=lambda chunk_id: -graded[chunk_id],
            )
            lines.append(f"### {question_id} ({row.get('slice')})")
            lines.append("")
            lines.append(f"- Pertanyaan: {question.get('question', '-')}")
            lines.append(
                f"- recall@{k_recall}: {float(row[f'recall@{k_recall}']):.4f}"
            )
            lines.append("- Passage relevan: " + (", ".join(gold) if gold else "-"))
            lines.append(
                "- Peringkat relevan yang terambil: "
                + (str(row.get("relevant_ranks")) or "-")
            )
            lines.append(
                "- Hasil teratas: "
                + (", ".join(list(rankings.get(question_id, []))[:top_show]) or "-")
            )
            lines.append("")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(failures)
