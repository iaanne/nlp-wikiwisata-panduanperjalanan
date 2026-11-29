from wikiwisata.experiments import retrieval


def _passage(chunk_id: str, text: str) -> dict:
    doc_id = chunk_id.rsplit(":", 2)[0]
    return {
        "chunk_id": chunk_id,
        "passage_id": chunk_id,
        "text": text,
        "title": "Judul",
        "section": "",
        "doc_id": doc_id,
        "revision_id": 1,
        "revision_timestamp": "2026-01-01T00:00:00Z",
    }


class FakeRetriever:
    def search(self, question, method="hybrid", k=5, filters=None, rerank=False):
        return [
            _passage("1:1:listing:0", "Nama: Hotel | Alamat: Jalan A | Harga: Rp 100"),
            _passage("2:2:fixed:0", "Introduction Kota ini terkenal dengan kuil."),
            _passage("3:3:listing:0", "Nama: Restoran | Jam: 9am-12am"),
        ]


def test_listing_intent_patterns() -> None:
    assert retrieval.listing_intent("Berapa harga tiket masuk?")
    assert retrieval.listing_intent("Di mana alamat Hotel Nirwana?")
    assert retrieval.listing_intent("Jam buka Keraton?")
    assert not retrieval.listing_intent("Atambua ada di pulau apa?")
    assert not retrieval.listing_intent("Mana yang lebih dekat ke Malioboro?")


def test_search_keeps_listing_for_listing_question() -> None:
    config = {"retrieval": {"top_k": 2, "intent_routing": True}}
    results = retrieval.search(
        FakeRetriever(), config, {"question": "Berapa harga tiket masuk?"}
    )
    assert ":listing:" in results[0]["chunk_id"]


def test_search_drops_listing_for_description_question() -> None:
    config = {"retrieval": {"top_k": 2, "intent_routing": True}}
    results = retrieval.search(
        FakeRetriever(), config, {"question": "Kota ini terkenal dengan apa?"}
    )
    assert all(":listing:" not in result["chunk_id"] for result in results)


def test_search_routing_disabled_keeps_order() -> None:
    config = {"retrieval": {"top_k": 1}}
    results = retrieval.search(
        FakeRetriever(), config, {"question": "Berapa harga tiket masuk?"}
    )
    assert results[0]["chunk_id"] == "1:1:listing:0"
