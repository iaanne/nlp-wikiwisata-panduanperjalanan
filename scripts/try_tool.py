"""Coba tool B6 secara manual."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wikiwisata.experiments.stages.tools import call_tool


def main() -> int:
    parser = argparse.ArgumentParser(description="Jalankan satu tool B6.")
    parser.add_argument("tool")
    parser.add_argument("arguments", help="Argumen JSON, misalnya '{\"lat1\": -7.8}'")
    args = parser.parse_args()

    try:
        arguments = json.loads(args.arguments)
    except json.JSONDecodeError as exc:
        parser.error(f"Argumen bukan JSON: {exc}")

    result = call_tool(args.tool, arguments)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
