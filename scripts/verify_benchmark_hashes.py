"""Periksa hash dan konsistensi split benchmark.

Hash selalu dihitung dari isi yang dinormalisasi ke LF, sehingga hasilnya
sama di Windows (checkout CRLF) maupun Linux. Jalankan dari folder proyek:

    python scripts/verify_benchmark_hashes.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "benchmark"


def file_hash(path: Path) -> str:
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def matching_custody_alias(bench: Path, relative: Path, expected: str) -> Path | None:
    """Resolve only the documented qrels alias by exact sealed LF hash, not filename guess."""
    if relative.name != "qrels_test.locked.jsonl":
        return None
    candidate = bench / "qrels_test.adjudicated.jsonl"
    return candidate if candidate.exists() and file_hash(candidate) == expected else None


def read_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def _check(results: list[tuple[bool, str]], ok: bool, message: str) -> None:
    results.append((ok, message))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--custody",
        action="store_true",
        help="Ikut periksa qrels test dan jawaban acuan yang dipegang Nad.",
    )
    parser.add_argument("--resolve-custody-aliases", action="store_true",
                        help="Terima byte qrels adjudicated dengan hash tersegel identik; "
                             "tidak mengklaim path canonical/custody manusia tersedia.")
    args = parser.parse_args(argv)

    split_path = BENCH / "split.json"
    if not split_path.exists():
        print("split.json tidak ditemukan")
        return 2
    split = json.loads(split_path.read_text(encoding="utf-8-sig"))
    results: list[tuple[bool, str]] = []

    expected = {
        "question_sha256": Path(split.get("question_file", "questions_150.draft.jsonl")),
        "dev_sha256": Path(split.get("dev_question_file", "questions_dev.jsonl")),
        "packet_sha256": Path(split.get("packet_file", "annotation_packet_dev.jsonl")),
    }
    if split.get("test_question_sha256"):
        expected["test_question_sha256"] = Path(
            split.get("test_question_file", "test.jsonl")
        )
    if split.get("test_packet_sha256"):
        expected["test_packet_sha256"] = Path(
            split.get("test_packet_file", "annotation_packet_test.jsonl")
        )
    if split.get("test_evidence_packet_sha256"):
        expected["test_evidence_packet_sha256"] = Path(
            split.get(
                "test_evidence_packet_file",
                "annotation_packet_test.evidence.jsonl",
            )
        )
    if args.custody:
        if split.get("test_reference_answers_sha256"):
            expected["test_reference_answers_sha256"] = Path(
                split.get(
                    "test_reference_answers_file",
                    "test_reference_answers.locked.jsonl",
                )
            )
        if split.get("qrels_test_sha256"):
            expected["qrels_test_sha256"] = Path(
                split.get("qrels_test_file", "qrels_test.locked.jsonl")
            )
    for key, relative in expected.items():
        recorded = split.get(key)
        path = BENCH / relative
        if recorded is None:
            _check(results, False, f"{key}: tidak dicatat di split.json")
            continue
        if not path.exists() and args.resolve_custody_aliases:
            alias = matching_custody_alias(BENCH, relative, recorded)
            if alias is not None:
                _check(results, True, f"{key}: byte tersegel cocok pada alias {alias.name}; "
                       f"path {relative.name} tetap tidak ada, custody manusia belum terbukti")
                continue
        if not path.exists():
            _check(results, False, f"{key}: file {relative.name} tidak ada")
            continue
        actual = file_hash(path)
        _check(
            results,
            actual == recorded,
            f"{key}: {'cocok' if actual == recorded else 'BEDA'} "
            f"({actual[:12]} vs {recorded[:12]}) untuk {relative.name}",
        )

    question_ids = [row["id"] for row in read_jsonl(BENCH / "questions_150.draft.jsonl")]
    dev_ids = split.get("dev_ids", [])
    test_ids = split.get("test_ids", [])
    _check(results, len(question_ids) == 150, f"pertanyaan: {len(question_ids)}/150")
    _check(results, not (set(dev_ids) & set(test_ids)), "dev dan test tidak beririsan")
    _check(
        results,
        set(dev_ids) | set(test_ids) == set(question_ids),
        "dev + test menutup seluruh pertanyaan",
    )
    _check(results, len(test_ids) == 125, f"test: {len(test_ids)}/125")

    ids_path = BENCH / "test_ids.txt"
    if ids_path.exists():
        listed = [
            line.strip()
            for line in ids_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        _check(results, listed == list(test_ids), "test_ids.txt sama dengan split.json")
    else:
        _check(results, False, "test_ids.txt tidak ada")

    overlap = {row["source_doc_id"].split(":")[0] for row in read_jsonl(BENCH / "questions_150.draft.jsonl") if row["id"] in set(dev_ids)} & {
        row["source_doc_id"].split(":")[0] for row in read_jsonl(BENCH / "questions_150.draft.jsonl") if row["id"] in set(test_ids)
    }
    _check(results, not overlap, "tidak ada halaman yang bocor antara dev dan test")

    failed = 0
    for ok, message in results:
        print(("OK   " if ok else "GAGAL") + " " + message)
        failed += 0 if ok else 1
    print(f"\n{len(results) - failed}/{len(results)} pemeriksaan lulus")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
