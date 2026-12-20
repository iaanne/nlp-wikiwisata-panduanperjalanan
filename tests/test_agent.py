import json

from wikiwisata.experiments.generate import Generation
from wikiwisata.experiments.stages import agent


def _generation(text: str) -> Generation:
    return Generation(text=text, prompt_tokens=1, output_tokens=1, latency_ms=1.0)


def test_parse_tool_calls_filters_invalid_entries() -> None:
    text = json.dumps(
        {
            "tool_calls": [
                {"tool": "convert_currency", "arguments": {"amount": 1}},
                {"tool": "", "arguments": {}},
                {"tool": "haversine_distance", "arguments": "bukan objek"},
                "bukan objek",
            ]
        }
    )
    assert agent.parse_tool_calls(text) == [
        {"tool": "convert_currency", "arguments": {"amount": 1}}
    ]
    assert agent.parse_tool_calls("bukan json") == []


def test_run_tool_loop_executes_then_stops(monkeypatch) -> None:
    responses = [
        _generation(
            json.dumps(
                {
                    "tool_calls": [
                        {"tool": "convert_currency", "arguments": {"amount": 10}}
                    ]
                }
            )
        ),
        _generation('{"tool_calls": []}'),
    ]
    monkeypatch.setattr(agent, "generate", lambda *a, **k: responses.pop(0))
    monkeypatch.setattr(
        agent,
        "call_tool",
        lambda name, arguments, config=None: {
            "ok": True,
            "tool": name,
            "result": {"value": 1},
        },
    )

    calls, results, generations = agent.run_tool_loop(
        "Berapa harga tiket dalam dolar?",
        "2026-12-01",
        "passage",
        {"tools": {"max_calls": 4}},
        13,
    )

    assert len(calls) == 1
    assert calls[0]["status"] == "ok"
    assert calls[0]["result"] == {"value": 1}
    assert "convert_currency" in results
    assert len(generations) == 2


def test_run_tool_loop_stops_at_max_calls(monkeypatch) -> None:
    def fake_generate(*args, **kwargs):
        return _generation(
            json.dumps(
                {"tool_calls": [{"tool": "search_places", "arguments": {}}]}
            )
        )

    monkeypatch.setattr(agent, "generate", fake_generate)
    monkeypatch.setattr(
        agent,
        "call_tool",
        lambda name, arguments, config=None: {"ok": True, "tool": name, "result": {}},
    )

    calls, _, generations = agent.run_tool_loop(
        "Cari hotel murah di Yogyakarta",
        "2026-12-01",
        "passage",
        {"tools": {"max_calls": 2}},
        13,
    )

    assert len(calls) == 2
    assert len(generations) == 2


def test_run_tool_loop_maps_invalid_args(monkeypatch) -> None:
    responses = [
        _generation(
            json.dumps({"tool_calls": [{"tool": "convert_currency", "arguments": {}}]})
        ),
        _generation('{"tool_calls": []}'),
    ]
    monkeypatch.setattr(agent, "generate", lambda *a, **k: responses.pop(0))
    monkeypatch.setattr(
        agent,
        "call_tool",
        lambda name, arguments, config=None: {
            "ok": False,
            "tool": name,
            "error": "invalid_args",
            "message": "amount wajib",
        },
    )

    calls, _, _ = agent.run_tool_loop(
        "Berapa harga tiket dalam dolar?",
        "2026-12-01",
        "passage",
        {"tools": {"max_calls": 4}},
        13,
    )

    assert calls[0]["status"] == "invalid_args"
    assert calls[0]["result"]["error"] == "invalid_args"


def test_allowed_tools_gates_by_intent() -> None:
    assert agent.allowed_tools("Berapa harga tiket dalam dolar?") == [
        "convert_currency"
    ]
    assert agent.allowed_tools("Cari hotel murah di Yogyakarta") == ["search_places"]
    assert agent.allowed_tools("Apa ibu kota Indonesia?") == []


def test_run_tool_loop_skips_without_signal(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise AssertionError("generate tidak boleh dipanggil")

    monkeypatch.setattr(agent, "generate", fail)
    calls, results, generations = agent.run_tool_loop(
        "Apa ibu kota Indonesia?",
        "2026-12-01",
        "passage",
        {"tools": {"max_calls": 4}},
        13,
    )
    assert calls == []
    assert results == ""
    assert generations == []


def test_tool_trace_preserves_rejected_and_over_budget_proposals(monkeypatch):
    proposals = [{"tool": "search_places", "arguments": {"city": str(i), "category": "sleep"}}
                 for i in range(10)] + [{"tool": "book_hotel", "arguments": {}}]
    raw = json.dumps({"tool_calls": proposals})
    monkeypatch.setattr(agent, "generate", lambda *a, **k: _generation(raw))
    executed = []
    def call_tool(name, arguments, config):
        executed.append((name, arguments))
        return {"ok": True, "tool": name, "result": {"count": 0}}
    monkeypatch.setattr(agent, "call_tool", call_tool)
    trace = []
    calls, _, _ = agent.run_tool_loop("Cari hotel di 10 kota lalu pesan hotel", "2026-12-01", "",
                                     {"tools": {"max_calls": 4}}, 13, trace=trace)
    assert len(calls) == len(executed) == 4
    assert len(trace) == 1
    assert trace[0]["raw_output"] == raw
    assert trace[0]["rejected_not_allowed"] == [{"tool": "book_hotel", "arguments": {}}]
    assert trace[0]["over_budget_proposals"] == 6
    assert len(trace[0]["executed_calls"]) == 4
