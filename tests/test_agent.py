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
        "q", "2026-12-01", "passage", {"tools": {"max_calls": 4}}, 13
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
        "q", "2026-12-01", "passage", {"tools": {"max_calls": 2}}, 13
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
        "q", "2026-12-01", "passage", {"tools": {"max_calls": 4}}, 13
    )

    assert calls[0]["status"] == "invalid_args"
    assert calls[0]["result"]["error"] == "invalid_args"
