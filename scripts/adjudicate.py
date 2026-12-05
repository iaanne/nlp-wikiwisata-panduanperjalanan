"""Adjudikasi label dua penilai (Ian dan Jim) pada paket test.

Menampilkan passage yang labelnya berbeda, menanyakan label akhir, lalu
menyimpan keputusan ke data/annotations/adjudication_log.jsonl. Dengan
--build-qrels, skrip menyusun qrels final dari label yang disepakati dan
keputusan adjudikasi, siap disegel oleh seal_test_qrels.py.

Contoh:
    python scripts/adjudicate.py --status
    python scripts/adjudicate.py
    python scripts/adjudicate.py --build-qrels data/benchmark/qrels_test.adjudicated.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys
import textwrap
from collections import Counter, OrderedDict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "benchmark"
BLIND = ROOT / "data" / "annotations" / "blind"
DEFAULT_LOG = ROOT / "data" / "annotations" / "adjudication_log.jsonl"

IAN = BLIND / "ian_test.jsonl"
JIM = BLIND / "jim_test.jsonl"
PACKET = BENCH / "annotation_packet_test.evidence.jsonl"
QUESTIONS = BENCH / "test.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def key_of(row: dict) -> tuple[str, str]:
    return str(row["question_id"]), str(row["chunk_id"])


def load_decisions(path: Path) -> dict[tuple[str, str], dict]:
    """Baris terakhir untuk setiap pasangan yang menang; berkas hanya ditambah."""
    if not path.exists():
        return {}
    decisions: dict[tuple[str, str], dict] = {}
    for row in load_jsonl(path):
        decisions[key_of(row)] = row
    return decisions


def append_decision(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def snippet(text: str, width: int = 150) -> str:
    flat = " ".join(str(text).split())
    return flat if len(flat) <= width else flat[: width - 1] + "…"


def label_of(row: dict) -> int:
    return int(row["relevance"])


def final_label(
    key: tuple[str, str],
    ian: dict[tuple[str, str], dict],
    jim: dict[tuple[str, str], dict],
    decisions: dict[tuple[str, str], dict],
) -> int | None:
    if key in decisions:
        return int(decisions[key]["relevance"])
    if key in ian and key in jim and label_of(ian[key]) == label_of(jim[key]):
        return label_of(ian[key])
    return None


def dispute_keys(
    packet: list[dict],
    ian: dict[tuple[str, str], dict],
    jim: dict[tuple[str, str], dict],
    decisions: dict[tuple[str, str], dict],
) -> list[tuple[str, str]]:
    pending = []
    for row in packet:
        key = key_of(row)
        if key in decisions:
            continue
        if key not in ian or key not in jim:
            continue
        if label_of(ian[key]) != label_of(jim[key]):
            pending.append(key)
    return pending


def group_by_question(packet: list[dict]) -> "OrderedDict[str, list[dict]]":
    grouped: OrderedDict[str, list[dict]] = OrderedDict()
    for row in packet:
        grouped.setdefault(str(row["question_id"]), []).append(row)
    return grouped


def missing_must_have(
    rows: list[dict],
    ian: dict[tuple[str, str], dict],
    jim: dict[tuple[str, str], dict],
    decisions: dict[tuple[str, str], dict],
) -> bool:
    for row in rows:
        if final_label(key_of(row), ian, jim, decisions) == 2:
            return False
    return True


def has_two_any(
    rows: list[dict],
    ian: dict[tuple[str, str], dict],
    jim: dict[tuple[str, str], dict],
    decisions: dict[tuple[str, str], dict],
) -> bool:
    """Ada label 2, termasuk yang masih diperselisihkan."""
    for row in rows:
        key = key_of(row)
        if key in decisions and int(decisions[key]["relevance"]) == 2:
            return True
        if key in ian and label_of(ian[key]) == 2:
            return True
        if key in jim and label_of(jim[key]) == 2:
            return True
    return False


def ask_label(prompt: str) -> int | None:
    """Kembalikan 0/1/2, None untuk lewati atau keluar lewat pengecualian."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("0", "1", "2"):
            return int(answer)
        if answer == "s":
            return None
        if answer == "q":
            raise EOFError
        print("  Isi 0, 1, 2, s (lewati), atau q (keluar).")


def decide(
    row: dict,
    left: dict,
    right: dict,
    log: Path,
    method: str,
    note: str,
    value: int,
) -> dict:
    decision = {
        "question_id": str(row["question_id"]),
        "chunk_id": str(row["chunk_id"]),
        "slice": str(row.get("slice", "")),
        "relevance": int(value),
        "relevance_ian": label_of(left),
        "relevance_jim": label_of(right),
        "annotator": "adjudicated_two_raters",
        "reason": note,
        "corpus_hash": row.get("corpus_hash", ""),
        "decision_method": method,
        "decided_at": date.today().isoformat(),
    }
    append_decision(log, decision)
    return decision


def show_question(rows: list[dict], left_map, right_map, decisions) -> None:
    head = rows[0]
    print("\n" + "=" * 78)
    print(f"{head['question_id']} ({head.get('slice', '?')})")
    print(textwrap.fill(str(head["question"]), width=78))
    print("-" * 78)
    for pos, row in enumerate(rows, 1):
        key = key_of(row)
        left = left_map.get(key)
        right = right_map.get(key)
        if left is None or right is None:
            marks = "label penilai hilang"
        else:
            marks = f"ian={label_of(left)} jim={label_of(right)}"
            if key in decisions:
                marks += f" -> final={decisions[key]['relevance']}"
        print(f"  [{pos}] {marks} | {row.get('chunking', '')}")
        print("      " + snippet(row["text"]))


def run(args: argparse.Namespace) -> int:
    packet = load_jsonl(args.packet)
    left_map = {key_of(row): row for row in load_jsonl(args.ian)}
    right_map = {key_of(row): row for row in load_jsonl(args.jim)}
    decisions = load_decisions(args.log)
    questions = {str(row["id"]): row for row in load_jsonl(args.questions)}
    grouped = group_by_question(packet)

    pending = set(dispute_keys(packet, left_map, right_map, decisions))
    if args.status:
        by_slice = Counter(str(row.get("slice", "?")) for row in packet if key_of(row) in pending)
        print(f"Paket      : {len(packet)} passage, {len(grouped)} pertanyaan")
        print(f"Beda label : {len(pending)} passage belum diputuskan")
        if by_slice:
            print("Per slice  : " + ", ".join(f"{name}={count}" for name, count in sorted(by_slice.items())))
        gaps = [
            question_id
            for question_id, rows in grouped.items()
            if questions.get(question_id, {}).get("slice") != "no_evidence"
            and not has_two_any(rows, left_map, right_map, decisions)
        ]
        print(f"Tanpa label 2 sama sekali: {len(gaps)} soal berjawab" + (": " + ", ".join(gaps) if gaps else ""))
        disputed_two = [
            question_id
            for question_id, rows in grouped.items()
            if questions.get(question_id, {}).get("slice") != "no_evidence"
            and has_two_any(rows, left_map, right_map, decisions)
            and missing_must_have(rows, left_map, right_map, decisions)
        ]
        print(f"Label 2 masih diputuskan: {len(disputed_two)} soal berjawab")
        print(f"Total tanpa label 2 final: {len(gaps) + len(disputed_two)} soal berjawab")
        bad = []
        for question_id, rows in grouped.items():
            if questions.get(question_id, {}).get("slice") != "no_evidence":
                continue
            for row in rows:
                if final_label(key_of(row), left_map, right_map, decisions) == 2:
                    bad.append(question_id)
                    break
        print(f"No_evidence berlabel 2 final: {len(bad)}" + (": " + ", ".join(sorted(set(bad))) if bad else ""))
        return 0

    done = 0
    try:
        for question_id, rows in grouped.items():
            slice_name = str(questions.get(question_id, {}).get("slice", rows[0].get("slice", "")))
            local_pending = [row for row in rows if key_of(row) in pending]
            need_fix = slice_name != "no_evidence" and missing_must_have(rows, left_map, right_map, decisions)
            bad_two = [
                row
                for row in rows
                if slice_name == "no_evidence"
                and final_label(key_of(row), left_map, right_map, decisions) == 2
            ]
            if not local_pending and not need_fix and not bad_two:
                continue
            if args.limit is not None and done >= args.limit:
                break

            show_question(rows, left_map, right_map, decisions)
            for row in local_pending:
                key = key_of(row)
                left, right = left_map[key], right_map[key]
                print(f"\n  Passage {rows.index(row) + 1}: ian={label_of(left)} jim={label_of(right)}")
                print(f"  Alasan ian: {left.get('reason', '') or '-'}")
                print(f"  Alasan jim: {right.get('reason', '') or '-'}")
                value = ask_label(f"  Label akhir (0/1/2, s=lewati, q=keluar): ")
                if value is None:
                    continue
                note = input("  Catatan: ").strip()
                decisions[key] = decide(row, left, right, args.log, "human_adjudication", note, value)
                done += 1
                pending.discard(key)
                if args.limit is not None and done >= args.limit:
                    break

            if args.limit is not None and done >= args.limit:
                break

            bad_two = [
                row
                for row in rows
                if slice_name == "no_evidence"
                and final_label(key_of(row), left_map, right_map, decisions) == 2
            ]
            if bad_two:
                print("\n  Soal no_evidence tetapi ada label 2.")
                answer = input("  Turunkan label 2 itu menjadi 0? (y/n): ").strip().lower()
                if answer == "y":
                    for row in bad_two:
                        key = key_of(row)
                        left = left_map.get(key, {"relevance": 0})
                        right = right_map.get(key, {"relevance": 0})
                        decisions[key] = decide(
                            row,
                            left,
                            right,
                            args.log,
                            "no_evidence_fix",
                            "no_evidence wajib 0",
                            0,
                        )
                        done += 1

            if need_fix and missing_must_have(rows, left_map, right_map, decisions):
                print("\n  Belum ada passage berlabel 2 untuk soal ini.")
                choice = input("  Nomor passage yang wajib dijawab (0=tidak ada, s=lewati): ").strip().lower()
                if choice.isdigit() and 1 <= int(choice) <= len(rows):
                    row = rows[int(choice) - 1]
                    key = key_of(row)
                    left = left_map.get(key, {"relevance": 0})
                    right = right_map.get(key, {"relevance": 0})
                    note = input("  Catatan: ").strip()
                    decisions[key] = decide(row, left, right, args.log, "must_have", note, 2)
                    done += 1
                elif choice == "0":
                    print("  Dicatat sebagai tidak berjawab; segel akan menolak sampai soal ini diputuskan.")
    except (KeyboardInterrupt, EOFError):
        print("\nBerhenti. Keputusan yang sudah tersimpan bisa dilanjutkan.")

    print(f"\nKeputusan baru: {done}. Tersimpan di {args.log}")
    pending = set(dispute_keys(packet, left_map, right_map, decisions))
    print(f"Masih beda label: {len(pending)}")
    gaps = [
        question_id
        for question_id, rows in grouped.items()
        if questions.get(question_id, {}).get("slice") != "no_evidence"
        and missing_must_have(rows, left_map, right_map, decisions)
    ]
    disputed = [
        question_id
        for question_id, rows in grouped.items()
        if questions.get(question_id, {}).get("slice") != "no_evidence"
        and has_two_any(rows, left_map, right_map, decisions)
        and missing_must_have(rows, left_map, right_map, decisions)
    ]
    print(f"Soal berjawab tanpa label 2 final: {len(gaps)} (label 2 masih diputuskan: {len(disputed)})")
    print("Bentuk qrels: python scripts/adjudicate.py --build-qrels data/benchmark/qrels_test.adjudicated.jsonl")
    return 0


def build_qrels(args: argparse.Namespace) -> int:
    packet = load_jsonl(args.packet)
    left_map = {key_of(row): row for row in load_jsonl(args.ian)}
    right_map = {key_of(row): row for row in load_jsonl(args.jim)}
    decisions = load_decisions(args.log)

    rows = []
    undecided = []
    for row in packet:
        key = key_of(row)
        value = final_label(key, left_map, right_map, decisions)
        if value is None:
            undecided.append(key)
            continue
        rows.append({"question_id": key[0], "chunk_id": key[1], "relevance": int(value)})

    if undecided:
        print(f"Belum selesai: {len(undecided)} pasangan belum punya label akhir.")
        for question_id, chunk_id in undecided[:10]:
            print(f"  {question_id} | {chunk_id}")
        if len(undecided) > 10:
            print(f"  ... {len(undecided) - 10} lagi")
        return 1

    args.build_qrels.parent.mkdir(parents=True, exist_ok=True)
    with args.build_qrels.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    distribution = Counter(str(row["relevance"]) for row in rows)
    print(f"Qrels: {args.build_qrels} ({len(rows)} baris)")
    print("Sebaran: " + ", ".join(f"{label}={distribution[label]}" for label in sorted(distribution)))
    questions = {str(row["id"]): row for row in load_jsonl(args.questions)}
    grouped = group_by_question(packet)
    gaps = [
        question_id
        for question_id, group in grouped.items()
        if questions.get(question_id, {}).get("slice") != "no_evidence"
        and missing_must_have(group, left_map, right_map, decisions)
    ]
    if gaps:
        print(f"Peringatan: {len(gaps)} soal berjawab tanpa label 2 final, segel akan menolak:")
        print("  " + ", ".join(gaps))
    print(
        "Segel: python scripts/seal_test_qrels.py "
        f"--qrels {args.build_qrels} --packet {args.packet} --publish"
    )
    return 0


def main() -> int:
    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--packet", type=Path, default=PACKET)
    parser.add_argument("--ian", type=Path, default=IAN)
    parser.add_argument("--jim", type=Path, default=JIM)
    parser.add_argument("--questions", type=Path, default=QUESTIONS)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    parser.add_argument("--status", action="store_true", help="Tampilkan progres tanpa mengubah apa pun.")
    parser.add_argument("--limit", type=int, help="Berhenti setelah sekian keputusan.")
    parser.add_argument("--build-qrels", type=Path, help="Tulis qrels final dari label dan keputusan.")
    args = parser.parse_args()

    if args.build_qrels:
        return build_qrels(args)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
