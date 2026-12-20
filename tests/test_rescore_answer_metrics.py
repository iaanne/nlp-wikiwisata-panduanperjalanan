import json

from scripts import rescore_answer_metrics as rescore
from scripts.report_dev_runs import load_runs, write_metrics_csv
from wikiwisata.evaluation.answer_metrics import evaluate
from wikiwisata.experiments.manifest import sha256_file


def test_rescore_preserves_history_is_repeatable_and_rejects_changed_split(tmp_path, monkeypatch):
    monkeypatch.setattr(rescore, "ROOT", tmp_path)
    monkeypatch.setattr(rescore, "SPLITS", {"dev": ("questions.jsonl", "qrels.jsonl")})
    questions = tmp_path / "questions.jsonl"
    questions.write_text(json.dumps({"id": "q", "answerable": True}) + "\n")
    qrels = tmp_path / "qrels.jsonl"
    qrels.write_text("")
    run = tmp_path / "B4-dev-13-stamp"
    run.mkdir()
    (run / "outputs.jsonl").write_text(json.dumps({"id": "q", "config_id": "B4",
                                                 "output": None, "parse_error": "bad"}) + "\n")
    (run / "manifest.json").write_text(json.dumps({"split": "dev", "split_hash": sha256_file(questions)}))
    old = evaluate(run, qrels, questions)
    old.pop("metric_schema_version")
    (run / "answer_metrics.json").write_text(json.dumps(old))
    original = (run / "answer_metrics.json").read_bytes()
    assert rescore.rescore(run)["status"] == "rescored"
    assert rescore.rescore(run)["status"] == "rescored"
    assert (run / "answer_metrics.json").read_bytes() == original
    sidecar = json.loads((run / "answer_metrics.v2.json").read_text())
    assert sidecar["overall"]["parse_failures"] == 1
    assert sidecar["overall"]["false_refusal"] == 0
    loaded = load_runs(tmp_path)
    assert loaded["B4"]["metric_schema_version"] == 2
    write_metrics_csv(loaded, tmp_path / "report.csv")
    assert "answerable_answered" in (tmp_path / "report.csv").read_text()
    questions.write_text(questions.read_text() + "\n")
    assert rescore.rescore(run)["status"] == "skipped"
