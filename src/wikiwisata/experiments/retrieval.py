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
_RETRIEVER_CACHE: dict[tuple[str, str | None], Retriever] = {}

LISTING_INTENT = re.compile(
    r"\b(alamat|jam buka|jam|harga|tarif|tiket|biaya|telepon|telpon|nomor|"
    r"kontak|reservasi|booking|kamar|menginap|hotel|penginapan|hostel|asrama|losmen)\b",
    re.IGNORECASE,
)


def listing_intent(question: str) -> bool:
    """Apakah pertanyaan menanyakan fakta listing."""
    return bool(LISTING_INTENT.search(question))


def _drop_listing(results: list[Passage]) -> list[Passage]:
    """Buang chunk listing untuk pertanyaan yang tidak menanyakan listing."""
    fixed = [
        passage for passage in results if ":fixed:" in str(passage.get("chunk_id"))
    ]
    return fixed or list(results)


def load_retriever(strategy: str, reranker_model: str | None = None) -> Retriever:
    """Muat indeks dari disk dan periksa hash-nya."""
    cache_key = (strategy, reranker_model)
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
        cache_path=CACHE_PATH,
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
    method = "dense" if backend == "dense" else "hybrid"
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

    question = str(item.get("question", ""))
    routing = bool(retrieval.get("intent_routing", False))
    fetch_k = top_k * 4 if routing else top_k
    results = retriever.search(
        question,
        method=method,
        k=fetch_k,
        filters=filters,
        rerank=rerank,
    )
    if routing and not listing_intent(question):
        results = _drop_listing(results)
    return dedupe_passages(results)[:top_k]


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

    match = re.fullmatch(r"(?:e|evidence|p|passage)[_-]?(\d+)", candidate, re.I)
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
