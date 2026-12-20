from copy import deepcopy

from scripts.audit_a6_controls import compare, differences


def pair():
    fixed = {"run": "fixed", "ids": ["q1"], "source_hashes": {},
             "config": {"id": "fixed", "planner": {"enabled": False},
                        "verification": {"answer_retry": True}},
             "manifest": {"split": "dev", "seed": 13, "model": {"id": "same"}}}
    adaptive = deepcopy(fixed)
    adaptive["run"] = "adaptive"
    adaptive["config"]["id"] = "adaptive"
    adaptive["config"]["planner"]["enabled"] = True
    return fixed, adaptive


def test_single_planner_intervention():
    fixed, adaptive = pair()
    assert compare(fixed, adaptive)["only_planner_enabled_differs"] is True


def test_missing_retry_key_is_preserved_as_confounder():
    fixed, adaptive = pair()
    del adaptive["config"]["verification"]["answer_retry"]
    result = compare(fixed, adaptive)
    assert result["only_planner_enabled_differs"] is False
    assert result["config_differences"]["verification.answer_retry"] == [True, "<missing>"]


def test_question_identity_mismatch_invalidates_control():
    fixed, adaptive = pair()
    adaptive["ids"] = ["q2"]
    assert compare(fixed, adaptive)["only_planner_enabled_differs"] is False
    assert differences({"a": {"b": 1}}, {"a": {"b": 2}}) == {"a.b": [1, 2]}
