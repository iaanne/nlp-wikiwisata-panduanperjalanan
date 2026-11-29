import json
from pathlib import Path

from scripts.seed_variance import load_runs, summarize


def _write_run(root: Path, name: str, answered: int) -> Path:
    path = root / name
    path.mkdir(parents=True)
    (path / "answer_metrics.json").write_text(
        json.dumps(
            {
                "overall": {
                    "answered": answered,
                    "abstain": 25 - answered,
                    "evidence_recall": 1.0,
                },
                "per_slice": {
                    "easy": {"answered": answered, "evidence_recall": 1.0}
                },
            }
        ),
        encoding="utf-8",
    )
    return path


def test_summarize_uses_latest_run_per_seed(tmp_path: Path) -> None:
    _write_run(tmp_path, "B0-dev-13-20260101T000000Z", 6)
    _write_run(tmp_path, "B0-dev-14-20260101T000000Z", 8)
    _write_run(tmp_path, "B0-dev-14-20260101T010000Z", 12)
    _write_run(tmp_path, "B0-dev-15-20260101T000000Z", 10)

    runs = load_runs(tmp_path)
    rows = {
        (row["config"], row["slice"], row["metric"]): row for row in summarize(runs)
    }

    answered = rows[("B0", "all", "answered")]
    assert answered["seeds"] == 3
    assert answered["mean"] == 9.3333
    assert answered["std"] == 3.0551
    assert answered["min"] == 6.0
    assert answered["max"] == 12.0
