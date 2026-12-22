import json

from wikiwisata.experiments.generate import Generation
from wikiwisata.experiments.stages import planner, verifier


def test_verifier_contradicted_requires_evidence(monkeypatch) -> None:
    payload = {
        "claims": [
            {
                "claim_id": "c1",
                "status": "contradicted",
                "evidence_ids": [],
                "reason": "passage tidak menyebut klaim",
            },
            {
                "claim_id": "c2",
                "status": "contradicted",
                "evidence_ids": ["p1"],
                "reason": "passage menyatakan sebaliknya",
            },
        ]
    }
    monkeypatch.setattr(
        verifier,
        "generate",
        lambda *args, **kwargs: Generation(
            text=json.dumps(payload),
            prompt_tokens=1,
            output_tokens=1,
            latency_ms=1.0,
        ),
    )

    parsed = {
        "claims": [
            {"claim_id": "c1", "text": "x", "status": "supported", "evidence_ids": []},
            {"claim_id": "c2", "text": "y", "status": "supported", "evidence_ids": []},
        ]
    }
    verified, _ = verifier.verify_claims("q", parsed, "passage", {}, 13)

    # Kontradiksi tanpa bukti dari verifier diabaikan, status lama dipertahankan.
    assert verified["claims"][0]["status"] == "supported"
    assert verified["claims"][1]["status"] == "contradicted"
    assert verified["claims"][1]["evidence_ids"] == ["p1"]



def test_planner_keeps_only_retrieval_subquestions(monkeypatch) -> None:
    payload = {
        "sub_questions": [
            {"text": "berapa harga tiket", "needs_retrieval": True},
            {"text": "sapaan", "needs_retrieval": False},
        ]
    }
    monkeypatch.setattr(
        planner,
        "generate",
        lambda *args, **kwargs: Generation(
            text=json.dumps(payload),
            prompt_tokens=1,
            output_tokens=1,
            latency_ms=1.0,
        ),
    )

    sub_questions, _ = planner.plan("q", {}, 13)

    assert sub_questions == ["berapa harga tiket"]


def test_planner_falls_back_to_question(monkeypatch) -> None:
    monkeypatch.setattr(
        planner,
        "generate",
        lambda *args, **kwargs: Generation(
            text="bukan json",
            prompt_tokens=1,
            output_tokens=1,
            latency_ms=1.0,
        ),
    )

    sub_questions, _ = planner.plan("q", {}, 13)

    assert sub_questions == ["q"]


def test_check_evidence_fallback_uses_passage_presence(monkeypatch) -> None:
    monkeypatch.setattr(
        verifier,
        "generate",
        lambda *args, **kwargs: Generation(
            text="tidak bisa diparse",
            prompt_tokens=1,
            output_tokens=1,
            latency_ms=1.0,
        ),
    )

    empty, _ = verifier.check_evidence("q", "(tidak ada passage)", {}, 13)
    filled, _ = verifier.check_evidence("q", "[1] passage", {}, 13)

    assert empty["sufficient"] is False
    assert filled["sufficient"] is True


def test_canonical_adaptive_honors_requested_reranking(monkeypatch):
    from wikiwisata.experiments import adaptive
    from wikiwisata.experiments.generate import Generation

    calls = []
    monkeypatch.setattr(adaptive, "search", lambda *args, **kwargs:
                        calls.append(kwargs["force_rerank"]) or [])
    monkeypatch.setattr(adaptive, "check_evidence", lambda *args:
                        ({"sufficient": False}, Generation("{}", 1, 1, 1)))
    cfg = {"planner": {"enabled": False},
           "retrieval": {"backend": "hybrid_rerank", "rerank_adaptive": True},
           "verification": {"enabled": True, "max_retries": 1, "answer_retry": False}}
    result = adaptive.run_item(
        {"id": "dev", "question": "q"}, cfg, None, 13, "B4", "b4_answer", "1", "repair",
    )
    assert calls == [None, None]
    assert result["rerank_requested"] is True
    assert result["rerank_calls"] == 0  # This test uses an empty mocked retriever.


def _verifier_generation(text, *, eos=True, cap=False):
    return Generation(text, 100, 24, 2.0, {
        "ended_with_eos": eos, "at_token_cap": cap,
    })


def test_strict_verifier_rejects_truncation_and_ambiguous_json() -> None:
    import pytest

    correct = '{"claims":[{"claim_id":"c1","status":"supported","evidence_ids":["p1"]}]}'
    cases = [
        (_verifier_generation(correct, eos=False, cap=True), "length_limit"),
        (_verifier_generation(correct[:-1]), "invalid_or_ambiguous_json"),
        (_verifier_generation(correct + "\nKoreksi: " + correct), "invalid_or_ambiguous_json"),
        (_verifier_generation(correct.replace('"c1"', '"c2"')), "invalid_claim_identity"),
        (_verifier_generation(correct.replace('"p1"', '"p2"')), "invalid_verifier_evidence"),
        (_verifier_generation('{"claims": []}'), "missing_claim"),
        (_verifier_generation('{"claims": [], ' + correct[1:]), "duplicate_json_key"),
        (_verifier_generation(correct.replace(']}', '],"extra":0}', 1)), "invalid_verifier_schema"),
        (_verifier_generation(correct.replace('"supported"', '"unknown"')), "invalid_support_status"),
    ]
    for raw, error in cases:
        with pytest.raises(ValueError, match=error):
            verifier.parse_verifier_output(raw, {"c1"}, {"p1"})
    duplicate_claim = '{"claims":[' + ",".join([correct[11:-2]] * 2) + ']}'
    with pytest.raises(ValueError, match="invalid_claim_identity"):
        verifier.parse_verifier_output(_verifier_generation(duplicate_claim), {"c1"}, {"p1"})
    fenced = _verifier_generation("```json\n" + correct + "\n```")
    assert verifier.parse_verifier_output(fenced, {"c1"}, {"p1"})[1] == "fenced_json"


def test_strict_verifier_bounded_repair_is_fail_closed(monkeypatch) -> None:
    claims = [{"claim_id": "c1", "text": "klaim", "status": "supported", "evidence_ids": ["p1"]}]
    failed = _verifier_generation("fragmen terpotong", eos=False, cap=True)
    prompts = []

    def generate(prompt, *args, **kwargs):
        prompts.append(prompt)
        return failed

    monkeypatch.setattr(verifier, "generate", generate)
    cfg = {"verification": {"claim_prompt": "claim_verifier_strict", "claim_max_repair": 1}}
    report, generations = verifier.verify_claims_strict("q", claims, "passage", {"p1"}, cfg, 13)
    answer = {"claims": claims, "meta": {}}
    verifier.apply_verification(answer, report)
    assert generations == [failed, failed]
    assert failed.text not in prompts[1]
    assert report["before"][0]["status"] == "supported"
    assert report["results"][0]["status"] == "verification_failed"
    assert report["attempts"] == [{"status": "verification_failed", "reason": "length_limit"}] * 2
    assert answer["claims"][0]["status"] == "unknown"
    assert answer["claims"][0]["evidence_ids"] == []


def test_strict_verifier_records_partial_and_unsupported_after_repair(monkeypatch) -> None:
    claims = [
        {"claim_id": "c1", "text": "x", "status": "supported", "evidence_ids": ["p1"]},
        {"claim_id": "c2", "text": "y", "status": "supported", "evidence_ids": ["p1"]},
    ]
    payload = {"claims": [
        {"claim_id": "c2", "status": "unsupported", "evidence_ids": []},
        {"claim_id": "c1", "status": "partially_supported", "evidence_ids": ["p1"]},
    ]}
    responses = iter([_verifier_generation("{}"), _verifier_generation(json.dumps(payload))])
    monkeypatch.setattr(verifier, "generate", lambda *args, **kwargs: next(responses))
    cfg = {"verification": {"claim_prompt": "claim_verifier_strict", "claim_max_repair": 1}}
    report, _ = verifier.verify_claims_strict("q", claims, "passage", {"p1"}, cfg, 13)
    answer = {"claims": claims, "meta": {}}
    verifier.apply_verification(answer, report)
    assert report["status"] == "valid"
    assert report["results"] == payload["claims"]
    assert [claim["evidence_ids"] for claim in claims] == [["p1"], []]
    assert all(claim["status"] == "unknown" for claim in claims)


def test_short_evidence_ids_resolve_within_the_current_context(monkeypatch) -> None:
    claims = [{"claim_id": "c1", "text": "klaim", "status": "supported", "evidence_ids": ["source:2"]}]
    passages = [
        {"passage_id": "source:2", "text": "isi asli", "lastedit": "2024-12-01"},
        {"passage_id": "source:1", "text": "isi lain"},
    ]
    responses = iter([
        _verifier_generation('{"claims":[{"claim_id":"c1","status":"supported","evidence_ids":["e3"]}]}'),
        _verifier_generation('{"claims":[{"claim_id":"c1","status":"supported","evidence_ids":["e2"]}]}'),
    ])
    prompts = []

    def generate(prompt, *args, **kwargs):
        prompts.append(prompt)
        return next(responses)

    monkeypatch.setattr(verifier, "generate", generate)
    cfg = {"verification": {"claim_prompt": "claim_verifier_strict", "claim_max_repair": 1,
                            "short_evidence_ids": True}}
    report, _ = verifier.verify_claims_in_context("q", claims, passages, cfg, 13)
    assert report["attempts"][0]["reason"] == "invalid_verifier_evidence"
    assert report["evidence_aliases"] == {"e1": "source:2", "e2": "source:1"}
    assert report["accepted_alias_results"][0]["evidence_ids"] == ["e2"]
    assert report["results"][0]["evidence_ids"] == ["source:1"]
    assert "passage_id=e1 | title= | section= | lastedit=2024-12-01\nisi asli" in prompts[0]
    assert passages[0]["passage_id"] == "source:2"
    bad, generations = verifier.verify_claims_in_context("q", claims, [passages[0]] * 2, cfg, 13)
    assert bad["status"] == "verification_failed" and not generations


def test_adaptive_fast_serving_flags_skip_evidence_check_and_llm_verifier(monkeypatch) -> None:
    from wikiwisata.experiments import adaptive
    from wikiwisata.experiments.generate import Generation

    answer_payload = {
        "answer": "Keraton berada di Yogyakarta.",
        "claims": [{"claim_id": "c1", "text": "Keraton di Yogyakarta", "status": "supported", "evidence_ids": ["1:1:fixed:0"]}],
        "citations": [{"passage_id": "1:1:fixed:0", "doc_id": "1", "rev_id": 1, "title": "Yogyakarta", "section": "Lihat"}],
        "verdict": "answered",
        "abstain_reason": None,
        "tool_calls": [],
        "meta": {"config_id": "B4", "prompt_id": "b4_answer", "prompt_version": "1.4"},
    }

    class DummyRetriever:
        reranker_calls = 0

        def search(self, *args, **kwargs):
            return [{"passage_id": "1:1:fixed:0", "doc_id": "1", "revision_id": 1, "title": "Yogyakarta", "section": "Lihat", "text": "Keraton di Yogyakarta"}]

    calls = []

    def fake_generate(prompt, config, seed=13):
        calls.append(prompt)
        return Generation(json.dumps(answer_payload), 20, 10, 1.0)

    monkeypatch.setattr(adaptive, "generate", fake_generate)
    monkeypatch.setattr(adaptive, "check_evidence", lambda *a, **k: (_ for _ in ()).throw(AssertionError("check_evidence should be skipped")))
    monkeypatch.setattr(adaptive, "verify_claims", lambda *a, **k: (_ for _ in ()).throw(AssertionError("verify_claims should be skipped")))

    cfg = {
        "id": "B4",
        "prompt": "b4_answer",
        "retrieval": {"enabled": True, "backend": "hybrid", "top_k": 2},
        "planner": {"enabled": False},
        "verification": {
            "enabled": True,
            "max_retries": 0,
            "skip_evidence_check": True,
            "fast_deterministic_only": True,
        },
        "budget": {"truncate_context": True, "max_context_tokens": 600},
    }
    res = adaptive.run_item(
        {"id": "q1", "question": "Di mana Keraton?", "travel_date": "2026-12-01", "slice": "serving", "answerable": None},
        cfg,
        DummyRetriever(),
        13,
        "B4",
        "b4_answer",
        "1.4",
        "repair: {error}",
    )
    assert len(calls) == 1
    assert res["output"]["verdict"] == "answered"
    assert res["evidence_raw"] == ""
