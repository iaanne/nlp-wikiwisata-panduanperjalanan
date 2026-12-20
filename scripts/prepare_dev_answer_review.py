"""Siapkan kandidat penilaian isi dev tanpa label/model; bukan anotasi faktual."""
from __future__ import annotations

import json
import random
from pathlib import Path

from scripts.verify_qwen3_dev import RUN_NAMES
from wikiwisata.evaluation.answer_metrics import load_jsonl
from wikiwisata.experiments.manifest import sha256_file

ROOT = Path(__file__).resolve().parents[1]


def build_packet(questions, qrels, chunks, runs):
    candidates = [(run_name, output) for run_name, outputs in runs for output in outputs]
    random.Random(13).shuffle(candidates)
    questions = {q["id"]: q for q in questions}
    chunks = {c["chunk_id"]: c for c in chunks}
    packet, key = [], []
    for i, (run_name, output) in enumerate(candidates, 1):
        candidate_id = f"dev-review-{i:03d}"
        question = questions[output["id"]]
        labels = {r["chunk_id"]: r["relevance"] for r in qrels if r["question_id"] == question["id"]}
        ids = list(dict.fromkeys([*output["retrieved_passage_ids"], *labels]))
        parsed = output["output"] or {}
        valid = output["parse_error"] is None
        packet.append({
            "candidate_id": candidate_id,
            "question_id": question["id"], "question": question["question"],
            "travel_date": question["travel_date"],
            "response_state": "parsed" if valid else "parse_failure",
            "answer": parsed.get("answer") if valid else None,
            "verdict": parsed.get("verdict") if valid else None,
            "claims": [c["text"] for c in parsed.get("claims", [])] if valid else [],
            "citations": parsed.get("citations", []) if valid else [],
            "passages": [{**chunks[pid], "retrieved": pid in output["retrieved_passage_ids"],
                          "qrels_relevance": labels.get(pid)} for pid in ids],
            "human_assessment": {"content_correctness": None, "hallucination": None,
                                 "evidence_support": None, "temporal_correctness": None,
                                 "reason": None, "annotator": None},
        })
        key.append({"candidate_id": candidate_id, "run": run_name, "question_id": question["id"]})
    return packet, key


def write_once(path, text):
    if path.exists():
        if path.read_text() != text:
            raise ValueError(f"Berkas berbeda sudah ada; jangan timpa anotasi: {path}")
    else:
        path.write_text(text)


def main():
    questions = ROOT / "data/benchmark/questions_dev.jsonl"
    qrels = ROOT / "data/benchmark/qrels_dev.jsonl"
    chunks = ROOT / "data/chunks_fixed.jsonl"
    sources = [ROOT / "artifacts/ian/runs" / name / "outputs.jsonl" for name in RUN_NAMES]
    packet, key = build_packet(load_jsonl(questions), load_jsonl(qrels), load_jsonl(chunks),
                               [(name, load_jsonl(p)) for name, p in zip(RUN_NAMES, sources, strict=True)])
    destination = ROOT / "artifacts/ian/eval/qwen3_dev_content_review.jsonl"
    write_once(destination, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in packet))
    manifest = {"status": "unannotated_protocol_pending_review", "candidates": len(packet),
                "sources": {str(p.relative_to(ROOT)): sha256_file(p) for p in [questions, qrels, chunks, *sources]},
                "packet_sha256": sha256_file(destination), "coordinator_key": key}
    write_once(destination.with_suffix(".meta.json"), json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(packet)} kandidat dev, seluruh label manusia kosong; model disamarkan.")


if __name__ == "__main__":
    main()
