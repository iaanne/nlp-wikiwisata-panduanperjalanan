from scripts.evaluate_a1_spans import chunks_with_spans, covered
from wikiwisata.corpus.parsing import parse_article, section_tree


def test_child_keeps_parent_context_and_span_does_not_count_breadcrumb():
    raw = "==Kota==\nDi sini\n===Museum===\nBuka pagi sampai sore\n==Terminal==\nNaik bus"
    article = parse_article({
        "wikitext": raw, "page_id": 1, "revision_id": 2, "sha256": "test",
        "title": "Kota", "revision_timestamp": "2026-01-01",
    })
    chunks = chunks_with_spans(article, section_tree(raw), 4, 1)
    child = next(row for row in chunks["hierarchical"] if row["section"] == "Museum")
    assert child["heading_path"] == ["Kota", "Museum"]
    assert child["text"] == "Kota\nMuseum Buka pagi sampai"
    assert child["source_span"] == [3, 7]
    terminal = next(row for row in chunks["hierarchical"] if row["section"] == "Terminal")
    assert terminal["heading_path"] == ["Terminal"]


def test_full_span_coverage_requires_all_words_including_between_chunks():
    assert covered([(4, 8), (0, 5)], 2, 7)
    assert not covered([(0, 3), (4, 8)], 2, 7)
