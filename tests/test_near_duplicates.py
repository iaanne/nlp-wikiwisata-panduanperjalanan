from scripts.audit_near_duplicates import compare_pairs, jaccard, shingles, tokens


def test_normalization_and_lexical_similarity():
    assert tokens("ＡＣＥＨ, Kota!") == tokens("Aceh kota")
    assert jaccard(shingles("", 3), shingles("", 3)) == 0
    assert jaccard(shingles("a b c d", 3), shingles("a b c d", 3)) == 1
    assert jaccard(shingles("a b c d", 3), shingles("x y z", 3)) == 0


def test_cross_split_candidates_and_same_page_revision_are_not_removed():
    rows = [{"id": "1:1", "page_id": 1, "text": "a b c d e"},
            {"id": "1:2", "page_id": 1, "text": "a b c d e"},
            {"id": "2:1", "page_id": 2, "text": "v w x y z"}]
    count, matches = compare_pairs(rows, size=3, threshold=0.8)
    assert count == 3 and len(matches) == 1
    assert matches[0]["same_page"] is True
    count, matches = compare_pairs(rows[:1], rows[1:], size=3, threshold=0.5)
    assert count == 2 and matches[0]["exact_normalized"] is True
    assert len(rows) == 3
