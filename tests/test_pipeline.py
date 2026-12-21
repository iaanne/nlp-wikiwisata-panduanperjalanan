import json
import tempfile
import unittest
from pathlib import Path

from wikiwisata.cli import main as cli_main
from wikiwisata.corpus.chunking import chunk_article
from wikiwisata.corpus.parsing import parse_article, parse_listings
from wikiwisata.retrieval import Retriever


class ParsingTests(unittest.TestCase):
    def test_listing_template_fields_and_nested_links(self):
        wikitext = """
== Eat ==
{{listing
| name = Warung [[Gudeg|Gudeg Bu Tini]]
| address = Jalan Malioboro 1
| phone = +62 123
| hours = 09:00-21:00
| price = Rp 20.000
| lat = -7.8
| long = 110.3
}}
"""
        listings = parse_listings(wikitext, "2024-01-02T00:00:00Z")
        self.assertEqual(len(listings), 1)
        self.assertEqual(listings[0]["name"], "Warung Gudeg Bu Tini")
        self.assertEqual(listings[0]["category"], "eat")
        self.assertEqual(listings[0]["latitude"], "-7.8")
        self.assertEqual(listings[0]["lastedit"], "2024-01-02T00:00:00Z")


class ChunkingTests(unittest.TestCase):
    def test_listing_strategy_preserves_filterable_city_and_category(self):
        article = {
            "doc_id": "1:2",
            "title": "Kota",
            "page_id": 1,
            "revision_id": "2",
            "revision_timestamp": "2024-01-02T00:00:00Z",
            "sha256": "abc",
            "city": "Kota",
            "category": "destination",
            "sections": [],
            "listings": [
                {"name": "Museum", "category": "see", "address": "Jalan A"}
            ],
        }
        chunks = chunk_article(article, "listing")
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["city"], "Kota")
        self.assertEqual(chunks[0]["category"], "see")


class RetrievalTests(unittest.TestCase):
    def test_bm25_search_filters_metadata_and_writes_cache(self):
        chunks = [
            {
                "chunk_id": "a",
                "city": "Jakarta",
                "category": "eat",
                "text": "nasi goreng restoran",
            },
            {
                "chunk_id": "b",
                "city": "Bandung",
                "category": "see",
                "text": "museum sejarah",
            },
        ]
        with tempfile.TemporaryDirectory() as directory:
            cache_path = Path(directory) / "retrieval_cache.jsonl"
            retriever = Retriever(chunks, cache_path=cache_path)
            results = retriever.search(
                "restoran nasi",
                method="bm25",
                city="Jakarta",
                category="eat",
            )
            self.assertEqual([result["chunk_id"] for result in results], ["a"])
            self.assertTrue(cache_path.exists())
            self.assertEqual(len(json.loads(cache_path.read_text().splitlines()[0])["results"]), 1)
            self.assertEqual(len(retriever.index_hash()), 64)

    def test_empty_query_is_rejected(self):
        retriever = Retriever([{"text": "konten"}])
        with self.assertRaises(ValueError):
            retriever.search("  ", method="bm25")

    def test_search_supports_k_filters_and_passage_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            retriever = Retriever(
                [
                    {
                        "chunk_id": "doc:1:listing:0",
                        "city": "Yogyakarta",
                        "category": "eat",
                        "text": "Gudeg",
                        "listing": {
                            "lastedit": "2024-01-02",
                            "latitude": "-7.8",
                            "longitude": "110.3",
                        },
                    }
                ],
                cache_path=Path(directory) / "cache.jsonl",
            )
            results = retriever.search(
                "Gudeg",
                k=5,
                filters={"city": "Yogyakarta", "category": "eat"},
                method="bm25",
            )
        self.assertEqual(results[0]["passage_id"], "doc:1:listing:0")
        self.assertEqual(results[0]["lastedit"], "2024-01-02")
        self.assertEqual(results[0]["lat"], "-7.8")
        self.assertEqual(results[0]["lon"], "110.3")


class RepositoryMetadataTests(unittest.TestCase):
    def test_license_and_posix_snapshot_paths(self):
        root = Path(__file__).resolve().parents[1]
        for line in (root / "data" / "source_register.jsonl").read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            self.assertEqual(record["license"], "CC BY-SA 4.0")
            self.assertNotIn("\\", record["snapshot_path"])
        article = parse_article(
            {
                "page_id": 1,
                "revision_id": "2",
                "title": "Kota",
                "revision_timestamp": "2024-01-02T00:00:00Z",
                "sha256": "abc",
                "wikitext": "== Sejarah ==\nKota bersejarah.",
            }
        )
        self.assertEqual(article["license"], "CC BY-SA 4.0")

    def test_canonical_hash_is_deterministic(self):
        chunks = [{"chunk_id": "a", "text": "konten"}]
        first = Retriever(chunks)
        second = Retriever(chunks)
        self.assertEqual(first.index_hash(), second.index_hash())
        pinned = Retriever(chunks, embedding_model_revision="0123456789abcdef")
        self.assertNotEqual(first.index_hash(), pinned.index_hash())

    def test_cli_module_imports(self):
        self.assertTrue(callable(cli_main))

    def test_query_benchmark_has_expected_schema_and_distribution(self):
        root = Path(__file__).resolve().parents[1]
        queries = json.loads((root / "data" / "queries.json").read_text(encoding="utf-8"))
        counts = {
            category: sum(query["category"] == category for query in queries)
            for category in ("eat", "see", "do", "sleep", "buy")
        }
        self.assertEqual(len(queries), 100)
        self.assertEqual(
            [query["id"] for query in queries],
            [f"q{index:03}" for index in range(1, 101)],
        )
        self.assertEqual(counts, {"eat": 25, "see": 25, "do": 20, "sleep": 15, "buy": 15})
        self.assertEqual(sum(query["city"] is None for query in queries), 12)
        self.assertTrue(
            all(
                set(query) == {"id", "query", "city", "category"}
                and query["category"] in counts
                and query["query"].strip()
                for query in queries
            )
        )


if __name__ == "__main__":
    unittest.main()


def test_local_qdrant_preserves_dense_and_hybrid_retrieval(tmp_path, monkeypatch):
    import numpy as np

    chunks = [
        {"chunk_id": "a", "text": "rute bus", "city": "Bihoro", "category": "get in"},
        {"chunk_id": "b", "text": "terminal", "city": "Bihoro", "category": "do"},
        {"chunk_id": "c", "text": "bus cepat", "city": "Memanbetsu", "category": "get in"},
        {"chunk_id": "d", "text": "rute bus", "city": "Bihoro", "category": "get in"},
    ]
    vectors = np.array([[0.8, 0.6], [0.6, 0.8], [1, 0], [0.8, 0.6]], dtype="float32")
    options = {"chunks": chunks, "dense_vectors": vectors, "cache_path": tmp_path / "cache.jsonl"}
    original = Retriever(**options)
    qdrant = Retriever(**options, dense_store="qdrant")
    monkeypatch.setattr(
        Retriever, "_query_vector", lambda self, query: np.array([1, 0], dtype="float32")
    )

    for method in ("dense", "hybrid"):
        for filters in ({"city": "BIHORO"}, {"category": "get in"}, {}):
            params = {"method": method, "filters": filters, "candidate_k": 2, "k": 1}
            expected = original.search("bus", **params)
            actual = qdrant.search("bus", **params)
            assert actual == expected

    # Each store must have exercised its own search before writing cache entries.
    cache = options["cache_path"].read_text().splitlines()
    assert len(cache) == 12
    assert not qdrant.search("bus", city="Unknown")
    tied = qdrant.search("bus", method="dense", city="Bihoro", candidate_k=1, k=1, use_cache=False)
    assert [row["passage_id"] for row in tied] == ["a"]


def test_rerank_cache_does_not_cross_models(tmp_path, monkeypatch):
    class Ranker:
        def __init__(self, predictions):
            self.predictions = predictions

        def predict(self, _pairs):
            return self.predictions

    chunks = [{"chunk_id": "a", "text": "museum kota"}, {"chunk_id": "b", "text": "museum desa"}]
    cache = tmp_path / "ranked.jsonl"
    first = Retriever(chunks, reranker_model="ranker-a", cache_path=cache)
    second = Retriever(chunks, reranker_model="ranker-b", cache_path=cache)
    monkeypatch.setattr(first, "_model", lambda reranker: Ranker([2, 1]))
    monkeypatch.setattr(second, "_model", lambda reranker: Ranker([1, 2]))
    assert first.search("museum", method="bm25", k=1, rerank=True)[0]["chunk_id"] == "a"
    assert second.search("museum", method="bm25", k=1, rerank=True)[0]["chunk_id"] == "b"
    previous_cache = cache.read_bytes()
    monkeypatch.setattr(first, "_model", lambda reranker: Ranker([1, 2]))
    fresh = first.search("museum", method="bm25", k=1, rerank=True, use_cache=False)
    assert fresh[0]["chunk_id"] == "b"
    assert cache.read_bytes() == previous_cache


def test_reranker_offloads_after_success_and_failure(tmp_path, monkeypatch):
    import pytest
    import torch

    class Model:
        def __init__(self):
            self.device = "cpu"
            self.moves = []

        def to(self, device):
            self.device = device
            self.moves.append(device)

    class Ranker:
        def __init__(self):
            self.model = Model()
            self.fail = False

        def predict(self, pairs, **kwargs):
            assert self.model.device == "cuda"
            assert kwargs == {"batch_size": 2}
            if self.fail:
                raise RuntimeError("controlled prediction failure")
            return [1.0] * len(pairs)

    ranker = Ranker()
    retriever = Retriever(
        [{"chunk_id": "a", "text": "museum kota"}], reranker_model="fixture",
        reranker_device="cuda", reranker_batch_size=2, reranker_offload=True,
        cache_path=tmp_path / "cache.jsonl",
    )
    monkeypatch.setattr(retriever, "_model", lambda reranker: ranker)
    released = []
    monkeypatch.setattr(torch.cuda, "empty_cache", lambda: released.append(True))
    assert retriever.search("museum", method="bm25", rerank=True, use_cache=False)
    assert ranker.model.moves == ["cuda", "cpu"]
    assert retriever.reranker_calls == 1
    ranker.fail = True
    with pytest.raises(RuntimeError, match="controlled prediction"):
        retriever.search("museum", method="bm25", rerank=True, use_cache=False)
    assert ranker.model.moves == ["cuda", "cpu", "cuda", "cpu"]
    assert released == [True, True]
    assert retriever.reranker_calls == 1


def test_repeatability_config_bypasses_shared_retrieval_cache(monkeypatch):
    from wikiwisata.experiments.retrieval import search

    calls = []

    def record(self, *args, **kwargs):
        calls.append(kwargs["use_cache"])
        return []

    monkeypatch.setattr(Retriever, "search", record)
    retriever = Retriever([])
    for settings in ({}, {"use_cache": False}):
        assert search(retriever, {"retrieval": settings}, {"question": "museum"}) == []
    assert calls == [True, False]
