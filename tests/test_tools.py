import json

import pytest

from wikiwisata.experiments.stages import tools


@pytest.fixture
def currency_fixture(tmp_path, monkeypatch):
    path = tmp_path / "currency_rates.csv"
    path.write_text(
        "date,from_currency,to_currency,rate,source\n"
        "2026-11-20,USD,IDR,16000,test\n"
        "2026-11-22,USD,IDR,16200,test\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(tools, "FIXTURES_DIR", tmp_path)
    return path


@pytest.fixture
def listing_fixture(tmp_path, monkeypatch):
    path = tmp_path / "listing_chunks.jsonl"
    rows = [
        {
            "passage_id": "p1",
            "city": "Yogyakarta",
            "category": "eat",
            "listing": {
                "name": "Gudeg Bu Tini",
                "address": "Malioboro",
                "price": "Rp20.000",
            },
        },
        {
            "passage_id": "p2",
            "city": "Bandung",
            "category": "eat",
            "listing": {"name": "Batagor Braga", "address": "Braga"},
        },
    ]
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(tools, "LISTING_PATH", path)
    return path


def test_convert_currency_uses_latest_rate(currency_fixture):
    result = tools.call_tool(
        "convert_currency",
        {
            "amount": 10,
            "from_currency": "USD",
            "to_currency": "IDR",
            "date": "2026-11-22",
        },
    )
    assert result["ok"] is True
    assert result["result"]["converted"] == 162000.0
    assert result["result"]["rate_date"] == "2026-11-22"


def test_convert_currency_uses_previous_rate(currency_fixture):
    result = tools.call_tool(
        "convert_currency",
        {
            "amount": 10,
            "from_currency": "USD",
            "to_currency": "IDR",
            "date": "2026-11-21",
        },
    )
    assert result["ok"] is True
    assert result["result"]["converted"] == 160000.0
    assert result["result"]["rate_date"] == "2026-11-20"


def test_convert_currency_rejects_negative_amount(currency_fixture):
    result = tools.call_tool(
        "convert_currency",
        {
            "amount": -1,
            "from_currency": "USD",
            "to_currency": "IDR",
            "date": "2026-11-22",
        },
    )
    assert result["ok"] is False
    assert result["error"] == "invalid_args"


def test_haversine_distance():
    result = tools.call_tool(
        "haversine_distance",
        {"lat1": -7.8, "lon1": 110.3, "lat2": -7.8, "lon2": 110.3},
    )
    assert result["ok"] is True
    assert result["result"]["distance_km"] == 0.0


def test_check_freshness():
    fresh = tools.call_tool(
        "check_freshness",
        {
            "lastedit": "2026-11-01",
            "travel_date": "2026-11-22",
            "max_age_days": 30,
        },
    )
    stale = tools.call_tool(
        "check_freshness",
        {
            "lastedit": "2026-11-01",
            "travel_date": "2026-11-22",
            "max_age_days": 10,
        },
    )
    assert fresh["ok"] is True
    assert fresh["result"]["fresh"] is True
    assert stale["result"]["fresh"] is False


def test_search_places_filters_city_and_keyword(listing_fixture):
    result = tools.call_tool(
        "search_places",
        {"city": "Yogyakarta", "category": "eat", "keyword": "gudeg"},
    )
    assert result["ok"] is True
    assert result["result"]["count"] == 1
    assert result["result"]["places"][0]["name"] == "Gudeg Bu Tini"


def test_search_places_returns_empty_for_wrong_city(listing_fixture):
    result = tools.call_tool(
        "search_places",
        {"city": "Yogyakarta", "category": "eat", "keyword": "batagor"},
    )
    assert result["ok"] is True
    assert result["result"]["count"] == 0


def test_unknown_tool():
    result = tools.call_tool("tidak_ada", {})
    assert result["ok"] is False
    assert result["error"] == "unknown_tool"


@pytest.mark.parametrize("amount", [float("nan"), float("inf"), float("-inf"), 10**400])
def test_rejects_non_finite_numeric_input_before_execution(monkeypatch, amount):
    def forbidden(arguments):
        pytest.fail("Argumen invalid tidak boleh mencapai implementasi tool")
    monkeypatch.setitem(tools.TOOL_FUNCTIONS, "convert_currency", forbidden)
    result = tools.call_tool("convert_currency", {"amount": amount, "from_currency": "USD",
                                                 "to_currency": "IDR", "date": "2026-12-01"})
    assert result["ok"] is False and result["error"] == "invalid_args"


@pytest.mark.parametrize("bad_date", ["2026-02-30", "20261201", "2026-W01-1"])
def test_rejects_impossible_date_before_tool_execution(monkeypatch, bad_date):
    def forbidden(arguments):
        pytest.fail("Tanggal invalid tidak boleh mencapai implementasi tool")
    monkeypatch.setitem(tools.TOOL_FUNCTIONS, "convert_currency", forbidden)
    result = tools.call_tool("convert_currency", {"amount": 10, "from_currency": "USD",
                                                 "to_currency": "IDR", "date": bad_date})
    assert result["ok"] is False and result["error"] == "invalid_args"


def test_search_category_alias_preserves_original_args_and_result_scope(listing_fixture):
    config = {"tools": {"search_category_policy": "canonical"}}
    args = {"city": "Yogyakarta", "category": "accommodation"}
    outcome = tools.call_tool("search_places", args, config)
    assert args["category"] == "accommodation"
    assert outcome["effective_arguments"] == {"city": "Yogyakarta", "category": "sleep"}
    assert outcome["ok"] and outcome["result"] == {"count": 0, "places": []}
    assert tools.call_tool("search_places", {**args, "category": "any"}, config)["error"] == "invalid_args"
