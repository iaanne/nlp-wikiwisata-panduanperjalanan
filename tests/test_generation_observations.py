import json

import pytest

from wikiwisata.evaluation.decision_provenance import decision_provenance, explicit_verdict
from wikiwisata.experiments.generate import Generation, termination_observation


@pytest.mark.parametrize('ids,eos,cap,reason', [
    ([1, 2], 2, 5, 'eos'), ([1, 3], [2, 4], 2, 'length_limit'),
    ([1, 2], [2], 2, 'eos_at_length_limit'), ([1], None, 5, 'unknown'),
    ([], 2, 5, 'unknown'),
])
def test_termination_evidence(ids, eos, cap, reason):
    result = termination_observation(ids, eos, cap)
    assert result['observed_stop'] == reason
    assert result['provider_finish_reason'] is None
    assert result['generated_tokens'] == len(ids)


def test_old_generation_constructor_remains_compatible():
    assert Generation('x', 1, 2, 3).termination is None


@pytest.mark.parametrize('raw', ['[{"verdict":"abstain"}]', '{"verdict":"abstain"', ''])
def test_no_model_abstain_inferred_from_incomplete_or_nested_json(raw):
    assert explicit_verdict(raw) is None


@pytest.mark.parametrize('row,origin', [
    ({'output': None, 'parse_error': 'broken'}, 'parse_failure'),
    ({'output': {'verdict': 'abstain'}, 'forced_abstain': True}, 'system_forced'),
    ({'output': {'verdict': 'abstain', 'meta': {'fallback': True}}}, 'system_fallback'),
    ({'output': {'verdict': 'abstain'}, 'normalized': ['verdict:None->abstain']}, 'normalization'),
    ({'output': {'verdict': 'abstain'}, 'raw_output': '{"verdict":"abstain"}'}, 'answer_model_explicit'),
    ({'output': {'verdict': 'abstain'}, 'raw_output': '{"verdict":"answered"}'}, 'system_postprocessing'),
    ({'output': {'verdict': 'abstain'}, 'format_repair': True,
      'repair_raw_output': '{"verdict":"abstain"}'}, 'repair_model_explicit'),
])
def test_provenance_distinguishes_model_normalization_and_system(row, origin):
    assert decision_provenance(row)['origin'] == origin
    assert decision_provenance(row)['content_correctness'] is None


@pytest.mark.parametrize("accept_retry", [False, True])
def test_retry_attempt_is_recorded_and_accounted(monkeypatch, accept_retry):
    from wikiwisata.experiments import adaptive
    gen = Generation('x', 10, 5, 2, {'observed_stop': 'length_limit'})
    monkeypatch.setattr(adaptive, 'search', lambda *a, **k: [{'passage_id': 'p1', 'text': 'x'}])
    monkeypatch.setattr(adaptive, 'format_passages', lambda p: 'passages')
    monkeypatch.setattr(adaptive, 'check_evidence', lambda *a: ({'sufficient': True}, gen))
    monkeypatch.setattr(adaptive, 'read_prompt', lambda *a: '{question}')
    calls = []
    def attempt(*a, **k):
        calls.append(1)
        parsed = {'verdict': 'abstain', 'claims': []}
        if accept_retry and len(calls) == 2:
            parsed = {'verdict': 'answered', 'claims': [{'status': 'supported'}]}
        return {'parsed': parsed, 'normalized': [],
                'parse_error': None, 'answer_generation': gen, 'repair_generation': None,
                'repair_error': None, 'verifier_generation': None,
                'verifier_repair': None, 'claim_verification': None,
                'citations_dropped': [], 'claims_downgraded': 0}
    monkeypatch.setattr(adaptive, '_answer_attempt', attempt)
    result = adaptive.run_item({'id': 'dev', 'question': 'q'}, {
        'planner': {'enabled': False}, 'verification': {'answer_retry': True}},
        None, 13, 'B4', 'b4_answer', '1', 'repair')
    assert len(calls) == 2
    assert result['answer_retry_attempted'] is True
    assert result['answer_retry'] is accept_retry
    assert [a['selected'] for a in result['answer_attempts']] == [not accept_retry, accept_retry]
    assert result['generation_totals_all_attempts']['output_tokens'] == 15
    assert result['output_tokens'] == 10  # Legacy totals preserved, not backfilled.
    assert result['answer_attempts'][1]['answer']['termination']['observed_stop'] == 'length_limit'
    assert json.loads(json.dumps(result)) == result
