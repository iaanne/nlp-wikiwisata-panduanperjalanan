"""Tambahkan chunk listing ke indeks fixed tanpa mengubah chunk fixed lama.

Chunk id fixed dipertahankan supaya qrels dev yang sudah ada tetap berlaku.
Chunk listing memakai id `doc:listing:n` dan bisa dirujuk qrels baru.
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
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    args = parser.parse_args()

    fixed_meta = json.loads((args.index_dir / "fixed_index.json").read_text())
    fixed = read_jsonl(args.index_dir / "fixed_chunks.jsonl")
    listing = read_jsonl(args.index_dir / "listing_chunks.jsonl")

    existing = {row["chunk_id"] for row in fixed}
    added = [row for row in listing if row["chunk_id"] not in existing]
    merged = fixed + added

    retriever = Retriever(
        merged,
        embedding_model=fixed_meta["embedding_model"],
        embedding_model_revision=fixed_meta.get("embedding_model_revision"),
    )
    vectors = retriever.encode_chunks()
    np.save(args.index_dir / "fixed_dense.npy", vectors)
    write_jsonl(merged, args.index_dir / "fixed_chunks.jsonl")
    write_jsonl(merged, args.data_dir / "chunks_fixed.jsonl")

    metadata = {
        **fixed_meta,
        "index_hash": retriever.index_hash(),
        "chunk_count": len(merged),
        "includes_listing": True,
        "listing_chunks": len(added),
    }
    (args.index_dir / "fixed_index.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    manifest_path = args.index_dir / "index_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["index_hashes"]["fixed"] = metadata["index_hash"]
    manifest["built_at"] = datetime.now(timezone.utc).isoformat()
    manifest["fixed_includes_listing"] = True
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"fixed lama {len(fixed)}, listing ditambah {len(added)}, total {len(merged)}")
    print(f"index_hash baru {metadata['index_hash']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
