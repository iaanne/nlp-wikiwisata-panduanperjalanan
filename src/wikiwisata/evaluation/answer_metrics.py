"""Hitung metrik evidence, sitasi, dan verdict dari satu run eksperimen."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def _ratio(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return round(numerator / denominator, 4)


def _mean(values: list[float]) -> float | None:
    if not values:
        return None
    return round(sum(values) / len(values), 4)


def _verdict_outcome(answerable: bool, verdict: str | None) -> str:
    if answerable:
        return "answer" if verdict == "answered" else "false_refusal"
    return "correct_abstain" if verdict == "abstain" else "false_answer"


def evaluate(
    run_dir: str | Path,
    qrels_path: str | Path,
    questions_path: str | Path,
) -> dict[str, Any]:
    run_path = Path(run_dir)
    outputs = load_jsonl(run_path / "outputs.jsonl")
    qrels_rows = load_jsonl(qrels_path)
    questions = {str(row["id"]): row for row in load_jsonl(questions_path)}

    qrels: dict[str, dict[str, int]] = defaultdict(dict)
    for row in qrels_rows:
        if row.get("relevance") is None:
            continue
        qrels[str(row["question_id"])][str(row["chunk_id"])] = int(
            row["relevance"]
        )

    per_slice: dict[str, list[dict[str, Any]]] = defaultdict(list)
    items: list[dict[str, Any]] = []

    for output in outputs:
        question_id = str(output.get("id"))
        meta = questions.get(question_id, {})
        slice_name = str(meta.get("slice") or output.get("slice") or "unknown")
        answerable = bool(meta.get("answerable", output.get("answerable", True)))
        gold = qrels.get(question_id, {})
        relevant = {chunk for chunk, score in gold.items() if score > 0}
        must_have = {chunk for chunk, score in gold.items() if score == 2}

        retrieved = {str(value) for value in output.get("retrieved_passage_ids", [])}
        answer = output.get("output") or {}
        citations = {
            str(citation.get("passage_id"))
            for citation in answer.get("citations", [])
            if isinstance(citation, dict)
        }
        claims = [claim for claim in answer.get("claims", []) if isinstance(claim, dict)]

        row = {
            "id": question_id,
            "slice": slice_name,
            "answerable": answerable,
            "verdict": answer.get("verdict"),
            "evidence_recall": _ratio(len(retrieved & relevant), len(relevant)),
            "must_recall": _ratio(len(retrieved & must_have), len(must_have)),
            "citation_precision": _ratio(len(citations & relevant), len(citations)),
            "citation_recall": _ratio(len(citations & relevant), len(relevant)),
            "claim_support_rate": _ratio(
                sum(1 for claim in claims if claim.get("status") == "supported"),
                len(claims),
            ),
            "outcome": _verdict_outcome(answerable, answer.get("verdict")),
        }
        items.append(row)
        per_slice[slice_name].append(row)

    return {
        "config_id": outputs[0].get("config_id") if outputs else None,
        "run": run_path.name,
        "items": len(items),
        "overall": _aggregate(items),
        "per_slice": {
            name: _aggregate(rows) for name, rows in sorted(per_slice.items())
        },
        "per_item": items,
    }


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    outcomes = Counter(row["outcome"] for row in rows)
    correct_abstain = outcomes["correct_abstain"]
    false_refusal = outcomes["false_refusal"]
    false_answer = outcomes["false_answer"]
    temporal_rows = [row for row in rows if row["slice"] == "temporal_conflict"]
    temporal_correct = sum(
        1
        for row in temporal_rows
        if row["outcome"] in {"answer", "correct_abstain"}
    )
    return {
        "items": len(rows),
        "answerable": sum(1 for row in rows if row["answerable"]),
        "unanswerable": sum(1 for row in rows if not row["answerable"]),
        "answered": sum(1 for row in rows if row["verdict"] == "answered"),
        "abstain": sum(1 for row in rows if row["verdict"] == "abstain"),
        "correct_answer": outcomes["answer"],
        "correct_abstain": correct_abstain,
        "false_refusal": false_refusal,
        "false_answer": false_answer,
        "abstain_precision": _ratio(
            correct_abstain, correct_abstain + false_refusal
        ),
        "abstain_recall": _ratio(correct_abstain, correct_abstain + false_answer),
        "temporal_accuracy": _ratio(temporal_correct, len(temporal_rows)),
        "evidence_recall": _mean(
            [row["evidence_recall"] for row in rows if row["evidence_recall"] is not None]
        ),
        "must_recall": _mean(
            [row["must_recall"] for row in rows if row["must_recall"] is not None]
        ),
        "citation_precision": _mean(
            [
                row["citation_precision"]
                for row in rows
                if row["citation_precision"] is not None
            ]
        ),
        "citation_recall": _mean(
            [row["citation_recall"] for row in rows if row["citation_recall"] is not None]
        ),
        "claim_support_rate": _mean(
            [
                row["claim_support_rate"]
                for row in rows
                if row["claim_support_rate"] is not None
            ]
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path, help="Folder run berisi outputs.jsonl")
    parser.add_argument("--qrels", required=True, type=Path)
    parser.add_argument("--questions", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    result = evaluate(args.run, args.qrels, args.questions)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    overall = result["overall"]
    print(f"Run: {result['run']} ({result['config_id']})")
    print(
        f"Items {overall['items']} | dijawab {overall['answered']} | abstain {overall['abstain']}"
    )
    print(
        "Verdict: benar jawab {correct_answer} | benar abstain {correct_abstain} | "
        "false refusal {false_refusal} | false answer {false_answer}".format(**overall)
    )
    print(
        "Abstain precision {abstain_precision} | abstain recall {abstain_recall} | "
        "temporal accuracy {temporal_accuracy}".format(**overall)
    )
    print(
        "Evidence recall {evidence_recall} | must recall {must_recall} | "
        "citation precision {citation_precision} | claim support {claim_support_rate}".format(
            **overall
        )
    )
    for name, metrics in result["per_slice"].items():
        print(
            f"  {name}: n={metrics['items']} recall={metrics['evidence_recall']} "
            f"cit_prec={metrics['citation_precision']} "
            f"FR={metrics['false_refusal']} FA={metrics['false_answer']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
