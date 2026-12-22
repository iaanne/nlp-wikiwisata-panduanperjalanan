import json

from wikiwisata.serving.evaluation_ui import render_evaluation_html


def test_faithfulness_distinguishes_missing_context_missing_scores_and_zero(tmp_path):
    report = tmp_path / "ragas.json"
    pending = render_evaluation_html(report)
    assert "N/A · tanpa retrieval" in pending
    assert "Belum dinilai" in pending

    report.write_text(
        json.dumps(
            {
                "metric": "ragas_faithfulness",
                "judge": "<judge>",
                "ragas_version": "0.4.4",
                "sampling": "paired_by_split_and_seed",
                "runs": [
                    {
                        "config": "B3",
                        "split": "test",
                        "seed": 13,
                        "selected": 2,
                        "cases": [{"score": 0.0}, {"score": None}],
                    },
                    {
                        "config": "B6",
                        "split": "dev",
                        "seed": 13,
                        "selected": 1,
                        "cases": [{"score": 1.0}],
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    page = render_evaluation_html(report)
    assert '<th scope="row">B3</th><td>test · seed 13</td><td>0,0%</td><td>1 / 2</td>' in page
    assert '<th scope="row">B6</th><td>dev · seed 13</td><td>100,0%</td><td>1 / 1</td>' in page
    assert "&lt;judge&gt;" in page
