import json
import time

from wikiwisata.experiments import adaptive
from wikiwisata.experiments.generate import Generation
from wikiwisata.experiments.stages import agent, planner, tools, verifier

PASSAGE = {
    "passage_id": "1111:22222:fixed:0",
    "doc_id": "1111:22222",
    "revision_id": 22222,
    "title": "Yogyakarta",
    "section": "Pendahuluan",
    "lastedit": "2026-01-01",
    "revision_timestamp": "2026-01-01T00:00:00Z",
    "text": "Keraton Yogyakarta buka pukul 08.00.",
}


class FakeRetriever:
    def search(self, *args, **kwargs):
        return [dict(PASSAGE)]


def _generation(text: dict) -> Generation:
    return Generation(
        text=json.dumps(text), prompt_tokens=1, output_tokens=1, latency_ms=1.0
    )


def test_b6_run_item_executes_tool_and_records_it(monkeypatch) -> None:
    def fake_generate(prompt, config, seed=None):
        if "sub_questions" in prompt:
            return _generation({"sub_questions": []})
        if "Nilai apakah passage" in prompt:
            return _generation({"sufficient": True, "missing": [], "reason": ""})
        if "memilih tool" in prompt:
            return _generation(
                {
                    "tool_calls": [
                        {
                            "tool": "convert_currency",
                            "arguments": {
                                "amount": 10,
                                "from_currency": "USD",
                                "to_currency": "IDR",
                                "date": "2026-12-01",
                            },
                        }
                    ]
                }
            )
        if '"tool_calls": []' in prompt and "tool_plan" not in prompt:
            return _generation(
                {
                    "answer": "Keraton buka pukul 08.00.",
                    "claims": [
                        {
                            "claim_id": "c1",
                            "text": "Keraton buka pukul 08.00.",
                            "status": "supported",
                            "evidence_ids": ["1"],
                        }
                    ],
                    "citations": [],
                    "verdict": "answered",
                    "abstain_reason": None,
                    "tool_calls": [],
                    "meta": {
                        "config_id": "B6",
                        "prompt_id": "b6_tool_system",
                        "prompt_version": "1.1.0",
                    },
                }
            )
        return _generation({"tool_calls": []})

    monkeypatch.setattr(adaptive, "generate", fake_generate)
    monkeypatch.setattr(agent, "generate", fake_generate)
    monkeypatch.setattr(planner, "generate", fake_generate)
    monkeypatch.setattr(verifier, "generate", fake_generate)
    monkeypatch.setattr(
        agent,
        "call_tool",
        lambda name, arguments, config=None: {
            "ok": True,
            "tool": name,
            "result": {"converted": 160000},
        },
    )

    config = {
        "id": "B6",
        "prompt": "b6_tool_system",
        "retrieval": {"enabled": True, "top_k": 1, "chunking": "fixed"},
        "planner": {"enabled": True},
        "verification": {"enabled": False, "max_retries": 0},
        "tools": {"enabled": True, "max_calls": 1},
        "abstain": {"enabled": True},
    }
    result = adaptive.run_item(
        {
            "id": "q1",
            "question": "Berapa biaya hotel ini dalam dolar?",
            "travel_date": "2026-12-01",
        },
        config,
        FakeRetriever(),
        13,
        "B6",
        "b6_tool_system",
        "1.1.0",
        "Perbaiki JSON: {error}\n{raw_output}",
    )

    output = result["output"]
    assert output["verdict"] == "answered"
    assert output["tool_calls"][0]["tool"] == "convert_currency"
    assert output["tool_calls"][0]["status"] == "ok"
    assert output["tool_calls"][0]["result"] == {"converted": 160000}
    assert output["citations"][0]["passage_id"] == PASSAGE["passage_id"]


def test_call_tool_timeout(monkeypatch) -> None:
    def slow(arguments):
        time.sleep(0.4)
        return {"distance_km": 1.0}

    monkeypatch.setitem(tools.TOOL_FUNCTIONS, "haversine_distance", slow)

    outcome = tools.call_tool(
        "haversine_distance",
        {"lat1": 0.0, "lon1": 0.0, "lat2": 0.0, "lon2": 0.0},
        {"tools": {"timeout_seconds": 0.05}},
    )

    assert outcome["ok"] is False
    assert outcome["error"] == "timeout"
