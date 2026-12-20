from pathlib import Path

from scripts.verify_benchmark_hashes import file_hash, matching_custody_alias


def test_only_exact_sealed_qrels_alias_is_accepted(tmp_path):
    alias = tmp_path / 'qrels_test.adjudicated.jsonl'
    alias.write_bytes(b'{"id":"q1"}\r\n')
    expected = file_hash(alias)
    assert matching_custody_alias(tmp_path, Path('qrels_test.locked.jsonl'), expected) == alias
    assert matching_custody_alias(tmp_path, Path('test_reference_answers.locked.jsonl'), expected) is None
    assert matching_custody_alias(tmp_path, Path('qrels_test.locked.jsonl'), 'wrong') is None
    assert not (tmp_path / 'qrels_test.locked.jsonl').exists()


def test_missing_alias_stays_missing(tmp_path):
    assert matching_custody_alias(tmp_path, Path('qrels_test.locked.jsonl'), 'x') is None
