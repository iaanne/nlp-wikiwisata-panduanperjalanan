"""Bangun indeks gabungan fixed, listing, dan section untuk split test.

Indeks `fixed` tetap dipakai dev. Indeks `combined` hanya untuk test agar
pertanyaan listing punya unit bukti yang sesuai.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from wikiwisata.retrieval.retriever import Retriever

ROOT = Path(__file__).resolve().parents[1]


def read_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def write_jsonl(rows: list[dict], path: Path) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-dir", type=Path, default=ROOT / "data/indexes")
    args = parser.parse_args()

    fixed_meta = json.loads((args.index_dir / "fixed_index.json").read_text())
    merged: list[dict] = []
    seen: set[str] = set()
    counts = {}
    for strategy in ("fixed", "listing", "section"):
        rows = read_jsonl(args.index_dir / f"{strategy}_chunks.jsonl")
        counts[strategy] = len(rows)
        for row in rows:
            chunk_id = str(row["chunk_id"])
            if chunk_id in seen:
                continue
            seen.add(chunk_id)
            merged.append(row)

    retriever = Retriever(
        merged,
        embedding_model=fixed_meta["embedding_model"],
        embedding_model_revision=fixed_meta.get("embedding_model_revision"),
    )
    vectors = retriever.encode_chunks()
    np.save(args.index_dir / "combined_dense.npy", vectors)
    write_jsonl(merged, args.index_dir / "combined_chunks.jsonl")

    metadata = {
        "index_hash": retriever.index_hash(),
        "embedding_model": fixed_meta["embedding_model"],
        "embedding_model_revision": fixed_meta.get("embedding_model_revision"),
        "chunk_strategy": "combined",
        "chunk_count": len(merged),
        "includes": counts,
    }
    (args.index_dir / "combined_index.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    manifest_path = args.index_dir / "index_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["index_hashes"]["combined"] = metadata["index_hash"]
    manifest["built_at"] = datetime.now(timezone.utc).isoformat()
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"chunk: {counts}, total gabungan {len(merged)}")
    print(f"index_hash {metadata['index_hash']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
