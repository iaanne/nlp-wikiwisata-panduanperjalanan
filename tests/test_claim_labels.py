import json

import pytest

from wikiwisata.evaluation.claim_labels import evaluate


def test_confusion_strict_and_lenient(tmp_path):
    meta = [
        {"claim_uid": "q1:c1", "verifier_status": "supported", "slice": "easy"},
        {"claim_uid": "q1:c2", "verifier_status": "unknown", "slice": "easy"},
        {"claim_uid": "q2:c1", "verifier_status": "supported", "slice": "no_evidence"},
        {"claim_uid": "q2:c2", "verifier_status": "unknown", "slice": "no_evidence"},
    ]
    labels = [
        {"claim_uid": "q1:c1", "label": 2},
        {"claim_uid": "q1:c2", "label": 2},
        {"claim_uid": "q2:c1", "label": 0},
        {"claim_uid": "q2:c2", "label": 1},
    ]

    meta_path = tmp_path / "meta.jsonl"
    meta_path.write_text("".join(json.dumps(row) + "\n" for row in meta), encoding="utf-8")

    result = evaluate(labels, meta)

    strict = result["strict"]
    assert (strict["tp"], strict["fp"], strict["fn"], strict["tn"]) == (1, 1, 1, 1)
    assert strict["precision"] == 0.5
    assert strict["recall"] == 0.5
    assert strict["f1"] == 0.5

    lenient = result["lenient"]
    assert lenient["recall"] == 0.3333
    assert lenient["precision"] == 0.5

    assert result["per_slice"]["easy"]["items"] == 2


def test_unknown_labels_are_rejected_instead_of_silently_dropped():
    meta = [{"claim_uid": "q1:c1", "verifier_status": "supported", "slice": "easy"}]
    labels = [
        {"claim_uid": "q1:c1", "label": 2},
        {"claim_uid": "q9:c9", "label": 0},
        {"claim_uid": "q1:c2", "label": None},
    ]

    with pytest.raises(ValueError, match="tidak ada di metadata"):
        evaluate(labels, meta)


def test_metadata_cannot_be_overridden_and_coverage_is_explicit():
    meta = [
        {"claim_uid": uid, "verifier_status": "unknown", "slice": "easy",
         "sampling_weight": 2.5}
        for uid in ["a", "b", "c"]
    ]
    result = evaluate([
        {"claim_uid": "a", "label": 2, "verifier_status": "supported",
         "slice": "fake", "sampling_weight": 99},
        {"claim_uid": "b", "label": None},
    ], meta)
    assert result["strict"]["fn"] == 1
    assert result["strict_weighted"]["fn"] == 2.5
    assert set(result["per_slice"]) == {"easy"}
    assert result["coverage"] == {
        "expected": 3, "submitted": 2, "labeled": 1, "unlabeled": 1,
        "missing": 1, "fraction": 0.3333,
    }


@pytest.mark.parametrize("label", [-1, 3, True, False, 1.0, "2", [], {}])
def test_invalid_labels_are_rejected(label):
    with pytest.raises(ValueError, match="label harus integer"):
        evaluate([{"claim_uid": "a", "label": label}],
                 [{"claim_uid": "a", "verifier_status": "supported"}])


@pytest.mark.parametrize("weight", [0, -1, float("nan"), float("inf"), True, None, "2"])
def test_invalid_sampling_weights_are_rejected(weight):
    with pytest.raises(ValueError, match="sampling_weight"):
        evaluate([{"claim_uid": "a", "label": 2}],
                 [{"claim_uid": "a", "verifier_status": "supported",
                   "sampling_weight": weight}])


def test_duplicate_metadata_or_independent_annotators_cannot_be_pooled():
    meta = [{"claim_uid": "a", "verifier_status": "supported"}]
    labels = [{"claim_uid": "a", "label": 2}]
    with pytest.raises(ValueError, match="metadata duplikat"):
        evaluate(labels, meta * 2)
    with pytest.raises(ValueError, match="label duplikat"):
        evaluate(labels + [{"claim_uid": "a", "label": 0}], meta)


@pytest.mark.parametrize("uid", [None, "", " ", 42])
def test_bad_identity_is_rejected(uid):
    with pytest.raises(ValueError, match="claim_uid metadata"):
        evaluate([], [{"claim_uid": uid, "verifier_status": "supported"}])
    with pytest.raises(ValueError, match="claim_uid label"):
        evaluate([{"claim_uid": uid, "label": 2}], [])


def test_missing_label_and_invalid_verifier_status_are_rejected():
    with pytest.raises(ValueError, match="field label wajib"):
        evaluate([{"claim_uid": "a"}],
                 [{"claim_uid": "a", "verifier_status": "supported"}])
    with pytest.raises(ValueError, match="verifier_status"):
        evaluate([], [{"claim_uid": "a", "verifier_status": "typo"}])


def test_all_unlabeled_does_not_produce_scores():
    with pytest.raises(SystemExit, match="tidak ada label"):
        evaluate([{"claim_uid": "a", "label": None}],
                 [{"claim_uid": "a", "verifier_status": "supported"}])


def test_zero_f1_with_defined_precision_and_recall():
    result = evaluate([{"claim_uid": "a", "label": 0}, {"claim_uid": "b", "label": 2}],
                      [{"claim_uid": "a", "verifier_status": "supported"},
                       {"claim_uid": "b", "verifier_status": "unknown"}])
    assert result["strict"]["precision"] == 0
    assert result["strict"]["recall"] == 0
    assert result["strict"]["f1"] == 0


def test_partial_support_and_verification_failure_have_separate_metrics():
    labels = [
        {"claim_uid": "c1", "label": 1},
        {"claim_uid": "c2", "label": 0},
        {"claim_uid": "c3", "label": 2},
    ]
    meta = [
        {"claim_uid": "c1", "verifier_status": "partially_supported"},
        {"claim_uid": "c2", "verifier_status": "unsupported"},
        {"claim_uid": "c3", "verifier_status": "verification_failed", "sampling_weight": 2},
    ]
    result = evaluate(labels, meta)
    assert result["strict"]["tn"] == 2
    assert result["lenient"]["tp"] == 1
    assert result["strict"]["fn"] == 0
    assert result["verifier_coverage"] == {
        "failed": 1, "scored": 2, "failure_rate": 0.3333, "weighted_failure_rate": 0.5,
    }
