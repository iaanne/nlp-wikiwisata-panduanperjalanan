"""Coba pipeline pada satu pertanyaan."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wikiwisata.experiments.pipeline import predict


def main() -> int:
    parser = argparse.ArgumentParser(description="Jalankan satu pertanyaan.")
    parser.add_argument("question")
    parser.add_argument("--date", default="2026-12-01")
    parser.add_argument(
        "--config",
        default="configs/experiments/b4_planner_verifier.yaml",
    )
    args = parser.parse_args()

    result = predict(args.question, args.date, config_path=args.config)
    output = result.get("output") or {}

    print("ANSWER:", output.get("answer"))
    print("VERDICT:", output.get("verdict"))
    print("ABSTAIN_REASON:", output.get("abstain_reason"))
    print("CITATIONS:")
    for citation in output.get("citations", []):
        print(" -", citation)
    if result.get("parse_error"):
        print("PARSE_ERROR:", result["parse_error"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
