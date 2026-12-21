"""Muat retriever dan format passage untuk pipeline jawaban."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from wikiwisata.retrieval import Passage, Retriever

REPO_ROOT = Path(__file__).resolve().parents[3]
INDEX_DIR = REPO_ROOT / "data/indexes"
CACHE_PATH = REPO_ROOT / "data/retrieval_cache.jsonl"
PIPELINE_CONFIG = REPO_ROOT / "configs/pipeline.yaml"
_RETRIEVER_CACHE: dict[tuple, Retriever] = {}


def load_retriever(
    strategy: str,
    reranker_model: str | None = None,
    reranker_device: str | None = None,
    reranker_batch_size: int | None = None,
    reranker_offload: bool = False,
    dense_store: str = "numpy",
) -> Retriever:
    """Muat indeks dari disk dan periksa hash-nya."""
    cache_key = (
        strategy, reranker_model, reranker_device, reranker_batch_size, reranker_offload, dense_store,
    )
    if cache_key in _RETRIEVER_CACHE:
        return _RETRIEVER_CACHE[cache_key]

    metadata_path = INDEX_DIR / f"{strategy}_index.json"
    chunks_path = INDEX_DIR / f"{strategy}_chunks.jsonl"
    vectors_path = INDEX_DIR / f"{strategy}_dense.npy"
    for path in (metadata_path, chunks_path, vectors_path):
        if not path.exists():
            raise FileNotFoundError(f"Indeks belum dibangun: {path}")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    chunks = [
        json.loads(line)
        for line in chunks_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    vectors = np.load(vectors_path)
    retriever = Retriever(
        chunks,
        embedding_model=metadata["embedding_model"],
        embedding_model_revision=metadata.get("embedding_model_revision"),
        dense_vectors=vectors,
        reranker_model=reranker_model,
        reranker_device=reranker_device,
        reranker_batch_size=reranker_batch_size,
        reranker_offload=reranker_offload,
        cache_path=CACHE_PATH,
        dense_store=dense_store,
    )
    if retriever.index_hash() != metadata["index_hash"]:
        raise ValueError(f"Hash indeks tidak cocok untuk strategi {strategy}")
    _RETRIEVER_CACHE[cache_key] = retriever
    return retriever


def reranker_from_config() -> str | None:
    if not PIPELINE_CONFIG.exists():
        return None
    data = yaml.safe_load(PIPELINE_CONFIG.read_text(encoding="utf-8")) or {}
    return data.get("reranker_model")


def search(
    retriever: Retriever,
    config: dict[str, Any],
    item: dict[str, Any],
    force_rerank: bool | None = None,
) -> list[Passage]:
    retrieval = config.get("retrieval", {})
    backend = str(retrieval.get("backend", "dense"))
    top_k = int(retrieval.get("top_k", 5))
    method = backend if backend in {"dense", "bm25"} else "hybrid"
    rerank = (
        force_rerank
        if force_rerank is not None
        else backend == "hybrid_rerank"
    )

    filters = None
    if retrieval.get("metadata_filter"):
        filters = {
            "city": item.get("city"),
            "category": item.get("category"),
        }

    results = retriever.search(
        str(item.get("question", "")),
        method=method,
        k=top_k,
        filters=filters,
        rerank=rerank,
        # Final timings must not depend on retrieval results cached by a prior run.
        use_cache=bool(retrieval.get("use_cache", True))
        and not (rerank and retrieval.get("reranker_model")),
    )
    return dedupe_passages(results)


def dedupe_passages(passages: list[Passage]) -> list[Passage]:
    """Buang teks identik, pertahankan revisi terbaru."""
    best: dict[str, Passage] = {}
    order: list[str] = []
    for passage in passages:
        key = " ".join(str(passage.get("text", "")).split()).casefold()
        if key not in best:
            order.append(key)
            best[key] = passage
            continue
        current = best[key]
        if str(passage.get("revision_timestamp", "")) > str(
            current.get("revision_timestamp", "")
        ):
            best[key] = passage
    return [best[key] for key in order]


def format_passages(passages: list[Passage]) -> str:
    if not passages:
        return "(tidak ada passage)"
    blocks = []
    for index, passage in enumerate(passages, 1):
        blocks.append(
            f"[{index}] passage_id={passage['passage_id']} | "
            f"title={passage.get('title', '')} | "
            f"section={passage.get('section') or ''} | "
            f"lastedit={passage.get('lastedit') or ''}\n"
            f"{passage.get('text', '')}"
        )
    return "\n\n".join(blocks)


def truncate_passages(
    passages: list[Passage], max_tokens: int
) -> list[Passage]:
    """Pertahankan passage dari awal sampai perkiraan token <= max_tokens.

    Perkiraan token memakai 4 karakter per token. Selalu menyisakan minimal
    satu passage agar konteks tidak kosong.
    """
    if not passages or not max_tokens or max_tokens <= 0:
        return passages
    kept: list[Passage] = []
    total = 0
    for passage in passages:
        estimate = max(1, len(format_passages([passage])) // 4)
        if kept and total + estimate > max_tokens:
            break
        kept.append(passage)
        total += estimate
    return kept or passages[:1]


def passage_map(passages: list[Passage]) -> dict[str, Passage]:
    return {str(passage["passage_id"]): passage for passage in passages}


def _resolve_passage_id(
    value: Any,
    mapping: dict[str, Passage],
    passages: list[Passage],
) -> str | None:
    candidate = str(value).strip().strip("[]")
    for prefix in ("passage_id=", "passage:", "id="):
        if candidate.lower().startswith(prefix):
            candidate = candidate[len(prefix) :].strip()
    if candidate in mapping:
        return candidate
    if candidate.isdigit():
        index = int(candidate)
        if 1 <= index <= len(passages):
            return str(passages[index - 1]["passage_id"])

    match = re.fullmatch(r"(?:e|evidence|p|passage)[_-]?(\d+)", candidate, re.IGNORECASE)
    if match:
        index = int(match.group(1))
        if 1 <= index <= len(passages):
            return str(passages[index - 1]["passage_id"])
    return None


def normalize_citations(
    data: dict[str, Any],
    passages: list[Passage],
) -> tuple[dict[str, Any], list[str]]:
    """Buang sitasi yang tidak menunjuk passage hasil retrieval."""
    mapping = passage_map(passages)
    citations = data.get("citations")
    if not isinstance(citations, list):
        citations = []

    cleaned = []
    dropped = []
    for citation in citations:
        if not isinstance(citation, dict):
            continue
        passage_id = _resolve_passage_id(
            citation.get("passage_id", ""), mapping, passages
        )
        if passage_id is None:
            dropped.append(str(citation.get("passage_id", "")))
            continue
        passage = mapping[passage_id]
        cleaned.append(
            {
                "passage_id": passage_id,
                "doc_id": str(passage.get("doc_id", "")),
                "rev_id": int(passage.get("revision_id") or 0),
                "title": str(passage.get("title", "")),
                "section": str(passage.get("section") or ""),
            }
        )

    data["citations"] = cleaned
    return data, dropped


def normalize_evidence(
    data: dict[str, Any],
    passages: list[Passage],
) -> tuple[dict[str, Any], int]:
    """Ubah klaim supported tanpa bukti menjadi unknown."""
    mapping = passage_map(passages)
    claims = data.get("claims")
    if not isinstance(claims, list):
        claims = []

    downgraded = 0
    for claim in claims:
        if not isinstance(claim, dict):
            continue
        evidence = claim.get("evidence_ids")
        if not isinstance(evidence, list):
            evidence = []
        resolved = []
        for value in evidence:
            passage_id = _resolve_passage_id(value, mapping, passages)
            if passage_id is not None:
                resolved.append(passage_id)
        claim["evidence_ids"] = resolved
        if claim.get("status") == "supported" and not resolved:
            claim["status"] = "unknown"
            downgraded += 1

    data["claims"] = claims
    return data, downgraded


def ensure_citations(
    data: dict[str, Any],
    passages: list[Passage],
) -> dict[str, Any]:
    """Tambahkan sitasi dari evidence_ids yang sudah tervalidasi."""
    mapping = passage_map(passages)
    citations = data.get("citations")
    if not isinstance(citations, list):
        citations = []

    existing = {
        str(citation.get("passage_id"))
        for citation in citations
        if isinstance(citation, dict)
    }
    for claim in data.get("claims", []):
        if not isinstance(claim, dict):
            continue
        for passage_id in claim.get("evidence_ids", []):
            if passage_id not in mapping or passage_id in existing:
                continue
            passage = mapping[passage_id]
            citations.append(
                {
                    "passage_id": passage_id,
                    "doc_id": str(passage.get("doc_id", "")),
                    "rev_id": int(passage.get("revision_id") or 0),
                    "title": str(passage.get("title", "")),
                    "section": str(passage.get("section") or ""),
                }
            )
            existing.add(passage_id)

    data["citations"] = citations
    return data
