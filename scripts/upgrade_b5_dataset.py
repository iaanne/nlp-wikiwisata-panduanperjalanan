"""Perkuat dataset SFT B5 tanpa membuat jawaban sintetis baru.

Dataset asli `b5_sft.jsonl` punya tiga kelemahan struktur: hanya satu passage per
prompt, `evidence_ids` selalu `[1]`, dan tidak ada contoh abstain. Skrip ini
menyusun ulang contoh yang sudah ada:

- menambah passage pengalih sehingga prompt berisi beberapa passage dan posisi
  passage bukti diacak, lalu `evidence_ids` mengikuti posisi itu;
- membuat contoh abstain dari pertanyaan yang sama dengan passage yang tidak
  memuat jawabannya;
- memisahkan sebagian dokumen sumber ke berkas validasi terpisah, karena
  `train_lora` melatih semua baris yang diberikan.

Teks jawaban tidak diubah. Jawaban pendek tetap kelemahan yang harus diperbaiki
dengan regenerasi, bukan skrip ini.
"""

from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PASSAGE_HEAD = "Passage:\n"
QUESTION_HEAD = "\n\nPertanyaan: "
BLOCK_RE = re.compile(r"^\[\d+\] passage_id=\d+ \| ")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def write_jsonl(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def split_prompt(prompt: str) -> tuple[str, list[str], str]:
    head, sep, rest = prompt.partition(PASSAGE_HEAD)
    if not sep:
        raise ValueError("prompt tanpa bagian Passage")
    body, sep2, tail = rest.partition(QUESTION_HEAD)
    if not sep2:
        raise ValueError("prompt tanpa bagian Pertanyaan")
    blocks = [block for block in body.split("\n\n") if block.strip()]
    if not blocks or not BLOCK_RE.match(blocks[0]):
        raise ValueError("blok passage tidak dikenali")
    return head, blocks, tail


def passage_body(block: str) -> str:
    return block.split("\n", 1)[1] if "\n" in block else ""


def make_block(index: int, block: str) -> str:
    _, _, rest = block.partition("] ")
    return f"[{index}] {rest}"


def question_from_tail(tail: str) -> str:
    return tail.split("\n", 1)[0].strip()


def load_pool(articles: Path, min_chars: int, max_chars: int) -> list[dict[str, str]]:
    pool: list[dict[str, str]] = []
    for article in load_jsonl(articles):
        lastedit = str(article.get("revision_timestamp", ""))[:10]
        for section in article.get("sections") or []:
            text = str(section.get("text") or "").strip()
            if not (min_chars <= len(text) <= max_chars):
                continue
            pool.append(
                {
                    "doc_id": str(article.get("doc_id", "")),
                    "block": (
                        "[1] passage_id=1 | "
                        f"title={article.get('title', '')} | "
                        f"section={section.get('title') or ''} | "
                        f"lastedit={lastedit}\n{text}"
                    ),
                }
            )
    return pool


def normalize_words(text: str) -> list[str]:
    return [word for word in re.findall(r"[a-z0-9]+", text.casefold()) if len(word) >= 4]


def contains_answer(block: str, answer: str, threshold: float = 0.7) -> bool:
    """True bila passage memuat sebagian besar kata isi jawaban."""
    words = normalize_words(answer)
    if not words:
        return False
    body = block.casefold()
    hits = sum(1 for word in words if word in body)
    return hits / len(words) >= threshold


def build_completion(answer: str, evidence_index: int) -> dict[str, Any]:
    return {
        "answer": answer,
        "claims": [
            {
                "claim_id": "c1",
                "text": answer,
                "status": "supported",
                "evidence_ids": [evidence_index],
            }
        ],
        "citations": [],
        "verdict": "answered",
        "abstain_reason": None,
        "tool_calls": [],
        "meta": {
            "config_id": "B5",
            "prompt_id": "b4_answer",
            "prompt_version": "1.3.0",
        },
    }


def build_abstain_completion() -> dict[str, Any]:
    return {
        "answer": "",
        "claims": [],
        "citations": [],
        "verdict": "abstain",
        "abstain_reason": "passage tidak memuat informasi yang ditanyakan",
        "tool_calls": [],
        "meta": {
            "config_id": "B5",
            "prompt_id": "b4_answer",
            "prompt_version": "1.3.0",
        },
    }


def example_id(prefix: str, source: str) -> str:
    import hashlib

    return prefix + hashlib.sha256(source.encode("utf-8")).hexdigest()[:12]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=ROOT / "data/training/b5_sft.jsonl")
    parser.add_argument("--articles", type=Path, default=ROOT / "data/articles.jsonl")
    parser.add_argument("--train-output", type=Path, default=ROOT / "data/training/b5_sft_v2.jsonl")
    parser.add_argument("--val-output", type=Path, default=ROOT / "data/training/b5_sft_v2_val.jsonl")
    parser.add_argument("--distractors", type=int, default=4)
    parser.add_argument("--val-doc-ratio", type=float, default=0.15)
    parser.add_argument("--min-chars", type=int, default=200)
    parser.add_argument("--max-chars", type=int, default=1200)
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()

    rows = load_jsonl(args.dataset)
    pool = load_pool(args.articles, args.min_chars, args.max_chars)
    if not pool:
        raise SystemExit("kolam passage pengalih kosong")

    rng = random.Random(args.seed)
    doc_ids = sorted({str(row.get("source_doc_id")) for row in rows})
    rng.shuffle(doc_ids)
    val_docs = set(doc_ids[: max(1, int(len(doc_ids) * args.val_doc_ratio))])

    train_rows: list[dict[str, Any]] = []
    val_rows: list[dict[str, Any]] = []
    skipped = 0

    for row in rows:
        try:
            head, blocks, tail = split_prompt(str(row["prompt"]))
        except ValueError:
            skipped += 1
            continue
        completion = json.loads(row["completion"])
        answer = str(completion.get("answer") or "").strip()
        gold = blocks[0]
        gold_body = passage_body(gold)
        doc_id = str(row.get("source_doc_id"))

        candidates = [
            item
            for item in pool
            if item["doc_id"] != doc_id
            and passage_body(item["block"]) != gold_body
            and not contains_answer(item["block"], answer)
        ]
        rng.shuffle(candidates)
        chosen = candidates[: args.distractors]
        if len(chosen) < args.distractors:
            skipped += 1
            continue

        sequence = [gold] + [item["block"] for item in chosen]
        rng.shuffle(sequence)
        gold_index = next(
            index for index, block in enumerate(sequence, 1) if passage_body(block) == gold_body
        )
        passages = "\n\n".join(make_block(i, block) for i, block in enumerate(sequence, 1))
        prompt = head + PASSAGE_HEAD + passages + QUESTION_HEAD + tail

        answered = {
            **row,
            "example_id": example_id("b5v2-", f"{row.get('example_id')}:answered"),
            "prompt": prompt,
            "completion": json.dumps(build_completion(answer, gold_index), ensure_ascii=False),
            "variant": "answered_multi_passage",
        }

        distractor_prompt_passages = "\n\n".join(
            make_block(i, block) for i, block in enumerate([item["block"] for item in chosen], 1)
        )
        abstain = {
            **row,
            "example_id": example_id("b5v2-", f"{row.get('example_id')}:abstain"),
            "prompt": head + PASSAGE_HEAD + distractor_prompt_passages + QUESTION_HEAD + tail,
            "completion": json.dumps(build_abstain_completion(), ensure_ascii=False),
            "variant": "abstain_no_evidence",
        }

        target = val_rows if doc_id in val_docs else train_rows
        target.extend([answered, abstain])

    if not train_rows:
        raise SystemExit("tidak ada contoh latih yang terbentuk")

    write_jsonl(train_rows, args.train_output)
    write_jsonl(val_rows, args.val_output)

    answered_count = sum(1 for row in train_rows if row["variant"] == "answered_multi_passage")
    abstain_count = len(train_rows) - answered_count
    print(f"Masukan: {len(rows)} | dilewati: {skipped}")
    print(f"Latih: {len(train_rows)} ({answered_count} dijawab, {abstain_count} abstain)")
    print(f"Validasi: {len(val_rows)} dari {len(val_docs)} dokumen")
    print(f"Tulis: {args.train_output} dan {args.val_output}")


if __name__ == "__main__":
    main()
