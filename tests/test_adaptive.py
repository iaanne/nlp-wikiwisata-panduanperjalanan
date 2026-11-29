import json

from wikiwisata.experiments import adaptive
from wikiwisata.experiments.generate import Generation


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
        adaptive,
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
    verified, _ = adaptive._verify_claims("q", parsed, "passage", {}, 13)

    # Kontradiksi tanpa bukti dari verifier diabaikan, status lama dipertahankan.
    assert verified["claims"][0]["status"] == "supported"
    assert verified["claims"][1]["status"] == "contradicted"
    assert verified["claims"][1]["evidence_ids"] == ["p1"]

