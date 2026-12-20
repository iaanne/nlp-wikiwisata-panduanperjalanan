"""Bangun dataset SFT B5 v3 dari contoh v2.

Perubahan dibanding v2:

- porsi abstain turun dari 50 persen ke sekitar 18 persen;
- setiap prompt memuat 6 sampai 10 passage, mendekati konteks inferensi;
- sebagian contoh digabung menjadi pertanyaan dua bagian dengan dua klaim dan
  dua ``evidence_ids``, supaya model belajar menjawab lebih dari satu fakta;
- panjang prompt dijaga agar tidak terpotong saat latih (anggaran token diukur
  dengan tokenizer model dasar);
- artikel yang dipakai benchmark dev atau test dikecualikan sampai tingkat
  artikel, bukan hanya revisi, sehingga revisi lain dari artikel yang sama
  tidak bocor.

Satu batasan tetap: contoh konflik revisi belum bisa ditambah, karena satu-satunya
pasangan revisi di korpus (Yogyakarta) dipakai benchmark test.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PASSAGE_HEAD = "Passage:\n"
QUESTION_HEAD = "\n\nPertanyaan: "
BLOCK_RE = re.compile(r"^\[(\d+)\] passage_id=\d+ \| ")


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


def normalize_words(text: str) -> list[str]:
    return [word for word in re.findall(r"[a-z0-9]+", text.casefold()) if len(word) >= 4]


def contains_answer(block: str, answer: str, threshold: float = 0.7) -> bool:
    words = normalize_words(answer)
    if not words:
        return False
    body = block.casefold()
    hits = sum(1 for word in words if word in body)
    return hits / len(words) >= threshold


def load_pool(
    articles: Path, blocked_articles: set[str], min_chars: int, max_chars: int
) -> list[dict[str, str]]:
    pool: list[dict[str, str]] = []
    for article in load_jsonl(articles):
        if article_id(str(article.get("doc_id", ""))) in blocked_articles:
            continue
        lastedit = str(article.get("revision_timestamp", ""))[:10]
        for section in article.get("sections") or []:
            text = str(section.get("text") or "").strip()
            if not (min_chars <= len(text) <= max_chars):
                continue
            pool.append(
                {
                    "article_id": article_id(str(article.get("doc_id", ""))),
                    "block": (
                        "[1] passage_id=1 | "
                        f"title={article.get('title', '')} | "
                        f"section={section.get('title') or ''} | "
                        f"lastedit={lastedit}\n{text}"
                    ),
                }
            )
    return pool


def article_id(doc_id: str) -> str:
    return doc_id.split(":", 1)[0]


def build_completion(answer: str, evidence_ids: list[int], config_id: str) -> dict[str, Any]:
    if len(evidence_ids) == 1:
        claims = [
            {
                "claim_id": "c1",
                "text": answer,
                "status": "supported",
                "evidence_ids": evidence_ids,
            }
        ]
    else:
        claims = [
            {
                "claim_id": f"c{index}",
                "text": text,
                "status": "supported",
                "evidence_ids": [evidence],
            }
            for index, (text, evidence) in enumerate(
                zip(answer.split(". "), evidence_ids, strict=False), start=1
            )
        ]
    return {
        "answer": answer,
        "claims": claims,
        "citations": [],
        "verdict": "answered",
        "abstain_reason": None,
        "tool_calls": [],
        "meta": {"config_id": config_id, "prompt_id": "b4_answer", "prompt_version": "1.3.0"},
    }


def build_abstain_completion(config_id: str) -> dict[str, Any]:
    return {
        "answer": "",
        "claims": [],
        "citations": [],
        "verdict": "abstain",
        "abstain_reason": "passage tidak memuat informasi yang ditanyakan",
        "tool_calls": [],
        "meta": {"config_id": config_id, "prompt_id": "b4_answer", "prompt_version": "1.3.0"},
    }


def example_id(prefix: str, source: str) -> str:
    return prefix + hashlib.sha256(source.encode("utf-8")).hexdigest()[:12]


def combined_question(first: str, second: str) -> str:
    head = first.strip().rstrip("?").strip()
    tail = second.strip().rstrip("?").strip()
    if tail:
        tail = tail[0].lower() + tail[1:]
    return f"{head} dan {tail}"


BAD_ANSWER_END = {
    "di",
    "ke",
    "dari",
    "oleh",
    "untuk",
    "dengan",
    "pada",
    "dan",
    "atau",
    "yang",
    "adalah",
    "yaitu",
    "seperti",
    "antara",
    "dalam",
    "ini",
    "itu",
    "juga",
    "serta",
    "bagi",
    "tanpa",
    "sebagai",
}


def usable_answer(answer: str, min_words: int = 3, max_words: int = 60) -> bool:
    text = answer.strip().rstrip(".").strip()
    words = re.findall(r"[a-z0-9]+", text.casefold())
    if not (min_words <= len(words) <= max_words):
        return False
    return words[-1] not in BAD_ANSWER_END


def join_tail(tail: str, question: str) -> str:
    lines = tail.split("\n")
    lines[0] = question
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset", type=Path, default=ROOT / "data/training/b5_sft_v2.jsonl"
    )
    parser.add_argument("--articles", type=Path, default=ROOT / "data/articles.jsonl")
    parser.add_argument(
        "--exclude-questions",
        type=Path,
        nargs="+",
        default=[
            ROOT / "data/benchmark/test.jsonl",
            ROOT / "data/benchmark/questions_dev.jsonl",
        ],
    )
    parser.add_argument("--train-output", type=Path, default=ROOT / "data/training/b5_sft_v3.jsonl")
    parser.add_argument("--val-output", type=Path, default=ROOT / "data/training/b5_sft_v3_val.jsonl")
    parser.add_argument(
        "--meta-output", type=Path, default=ROOT / "data/training/b5_sft_v3_meta.json"
    )
    parser.add_argument("--tokenizer", default="Qwen/Qwen2.5-1.5B-Instruct")
    parser.add_argument("--max-length", type=int, default=2048)
    parser.add_argument("--token-budget", type=int, default=1900)
    parser.add_argument("--min-passages", type=int, default=6)
    parser.add_argument("--max-passages", type=int, default=10)
    parser.add_argument("--answered-variants", type=int, default=2)
    parser.add_argument("--multi-claim-count", type=int, default=32)
    parser.add_argument("--abstain-share", type=float, default=0.18)
    parser.add_argument("--val-doc-ratio", type=float, default=0.15)
    parser.add_argument("--min-chars", type=int, default=200)
    parser.add_argument("--max-chars", type=int, default=1200)
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--config-id", default="B5V3C")
    args = parser.parse_args()

    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(args.tokenizer)

    blocked_articles: set[str] = set()
    for path in args.exclude_questions:
        for row in load_jsonl(path):
            doc = str(row.get("source_doc_id") or "")
            if doc:
                blocked_articles.add(article_id(doc))

    rows = load_jsonl(args.dataset)
    pool = load_pool(args.articles, blocked_articles, args.min_chars, args.max_chars)
    if not pool:
        raise SystemExit("kolam passage pengalih kosong")

    rng = random.Random(args.seed)

    base: list[dict[str, Any]] = []
    excluded = 0
    for row in rows:
        if row.get("variant") != "answered_multi_passage":
            continue
        doc = str(row.get("source_doc_id") or "")
        if article_id(doc) in blocked_articles:
            excluded += 1
            continue
        completion = json.loads(row["completion"])
        answer = str(completion.get("answer") or "").strip().rstrip(".").strip()
        try:
            head, blocks, tail = split_prompt(str(row["prompt"]))
        except ValueError:
            excluded += 1
            continue
        evidence = (completion.get("claims") or [{}])[0].get("evidence_ids") or [1]
        gold_index = int(evidence[0])
        if not (1 <= gold_index <= len(blocks)):
            excluded += 1
            continue
        base.append(
            {
                "row": row,
                "doc": doc,
                "article": article_id(doc),
                "head": head,
                "tail": tail,
                "question": question_from_tail(tail),
                "answer": answer,
                "gold": blocks[gold_index - 1],
            }
        )

    if len(base) < 10:
        raise SystemExit("contoh dasar terlalu sedikit")

    def token_count(text: str) -> int:
        return len(tokenizer(text, add_special_tokens=False).input_ids)

    def assemble(head: str, blocks: list[str], tail: str, completion: str) -> tuple[str, int]:
        passages = "\n\n".join(make_block(i, block) for i, block in enumerate(blocks, 1))
        prompt = head + PASSAGE_HEAD + passages + QUESTION_HEAD + tail
        total = token_count(prompt) + token_count(completion)
        return prompt, total

    def choose(
        golds: list[str],
        candidates: list[dict[str, str]],
        head: str,
        tail: str,
        completion: dict[str, Any],
        answer_texts: list[str],
    ) -> list[str] | None:
        chosen = list(golds)
        completion_text = json.dumps(completion, ensure_ascii=False)
        _, used = assemble(head, chosen, tail, completion_text)
        if used > args.token_budget:
            return None
        for item in candidates:
            if len(chosen) >= args.max_passages:
                break
            block = item["block"]
            if any(contains_answer(block, answer) for answer in answer_texts):
                continue
            _, trial = assemble(head, chosen + [block], tail, completion_text)
            if trial <= args.token_budget:
                chosen.append(block)
        if len(chosen) < args.min_passages:
            return None
        return chosen

    def finish(
        base_row: dict[str, Any],
        chosen: list[str],
        tail: str,
        completion: dict[str, Any],
        variant: str,
        prefix: str,
        gold_order: list[str],
    ) -> dict[str, Any]:
        combined = list(chosen)
        rng.shuffle(combined)
        position = {passage_body(block): index for index, block in enumerate(combined, 1)}
        completion = json.loads(json.dumps(completion))
        for claim_index, claim in enumerate(completion.get("claims") or []):
            body = gold_order[claim_index] if claim_index < len(gold_order) else None
            source = position.get(body) if body is not None else None
            if source is not None:
                claim["evidence_ids"] = [source]
        prompt = (
            base_row["head"]
            + PASSAGE_HEAD
            + "\n\n".join(make_block(i, block) for i, block in enumerate(combined, 1))
            + QUESTION_HEAD
            + tail
        )
        return {
            **base_row["row"],
            "example_id": example_id(prefix, f"{base_row['row'].get('example_id')}:{variant}"),
            "prompt": prompt,
            "completion": json.dumps(completion, ensure_ascii=False),
            "variant": variant,
            "passages": len(combined),
        }

    answered_rows: list[dict[str, Any]] = []
    for item in base:
        for variant in range(args.answered_variants):
            blocked_titles = {item["article"]}
            candidates = [
                entry
                for entry in pool
                if entry["article_id"] not in blocked_titles
                and passage_body(entry["block"]) != passage_body(item["gold"])
            ]
            rng.shuffle(candidates)
            chosen = choose(
                [item["gold"]],
                candidates,
                item["head"],
                item["tail"],
                build_completion(item["answer"], [1], args.config_id),
                [item["answer"]],
            )
            if chosen is None:
                continue
            answered_rows.append(
                finish(
                    item,
                    chosen,
                    item["tail"],
                    build_completion(item["answer"], [1], args.config_id),
                    f"answered_{variant}",
                    "b5v3-",
                    [passage_body(item["gold"])],
                )
            )

    if not answered_rows:
        raise SystemExit("tidak ada contoh dijawab yang terbentuk")

    groups: dict[str, list[dict[str, Any]]] = {}
    for item in base:
        groups.setdefault(item["article"], []).append(item)

    pair_pool: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for article, items in sorted(groups.items()):
        items = sorted(items, key=lambda entry: str(entry["row"].get("example_id")))
        for index in range(0, len(items) - 1, 2):
            first, second = items[index], items[index + 1]
            if passage_body(first["gold"]) == passage_body(second["gold"]):
                continue
            if first["answer"].casefold() == second["answer"].casefold():
                continue
            if not usable_answer(first["answer"]) or not usable_answer(second["answer"]):
                continue
            pair_pool.append((first, second))
    rng.shuffle(pair_pool)

    multi_rows: list[dict[str, Any]] = []
    for first, second in pair_pool:
        if len(multi_rows) >= args.multi_claim_count:
            break
        question = combined_question(first["question"], second["question"])
        tail = join_tail(first["tail"], question)
        first_answer = first["answer"].strip().rstrip(".").strip()
        second_answer = second["answer"].strip().rstrip(".").strip()
        answer = f"{first_answer}. {second_answer}"
        completion = build_completion(answer, [1, 2], args.config_id)
        candidates = [
            entry
            for entry in pool
            if entry["article_id"] not in {first["article"], second["article"]}
            and passage_body(entry["block"])
            not in {passage_body(first["gold"]), passage_body(second["gold"])}
        ]
        rng.shuffle(candidates)
        chosen = choose(
            [first["gold"], second["gold"]],
            candidates,
            first["head"],
            tail,
            completion,
            [first["answer"], second["answer"]],
        )
        if chosen is None:
            continue
        multi_rows.append(
            finish(
                {
                    **first,
                    "tail": tail,
                    "gold": first["gold"],
                },
                chosen,
                tail,
                completion,
                "answered_multi_claim",
                "b5v3m-",
                [passage_body(first["gold"]), passage_body(second["gold"])],
            )
        )

    answered_total = len(answered_rows) + len(multi_rows)
    abstain_target = round(args.abstain_share * answered_total / (1 - args.abstain_share))
    abstain_pool = [item for item in base]
    abstain_rows: list[dict[str, Any]] = []
    attempts = 0
    while len(abstain_rows) < abstain_target and attempts < abstain_target * 20:
        item = abstain_pool[attempts % len(abstain_pool)]
        attempts += 1
        completion = build_abstain_completion(args.config_id)
        candidates = [entry for entry in pool if entry["article_id"] != item["article"]]
        rng.shuffle(candidates)
        chosen = choose([], candidates, item["head"], item["tail"], completion, [item["answer"]])
        if chosen is None:
            continue
        abstain_rows.append(
            finish(
                item,
                chosen,
                item["tail"],
                completion,
                "abstain_no_evidence",
                "b5v3a-",
                [],
            )
        )

    if len(abstain_rows) < abstain_target // 2:
        raise SystemExit("contoh abstain terlalu sedikit")

    all_rows = answered_rows + multi_rows + abstain_rows
    doc_ids = sorted({str(row.get("source_doc_id")) for row in all_rows})
    rng.shuffle(doc_ids)
    val_docs = set(doc_ids[: max(1, int(len(doc_ids) * args.val_doc_ratio))])
    train_rows = [row for row in all_rows if str(row.get("source_doc_id")) not in val_docs]
    val_rows = [row for row in all_rows if str(row.get("source_doc_id")) in val_docs]

    write_jsonl(train_rows, args.train_output)
    write_jsonl(val_rows, args.val_output)

    lengths = []
    passage_counts: dict[str, int] = {}
    for row in train_rows:
        prompt, total = assemble(
            split_prompt(row["prompt"])[0],
            split_prompt(row["prompt"])[1],
            split_prompt(row["prompt"])[2],
            row["completion"],
        )
        lengths.append(total)
        key = str(row["passages"])
        passage_counts[key] = passage_counts.get(key, 0) + 1

    variants: dict[str, int] = {}
    for row in train_rows:
        variants[row["variant"]] = variants.get(row["variant"], 0) + 1

    meta = {
        "seed": args.seed,
        "dataset": str(args.dataset),
        "excluded_examples": excluded,
        "blocked_articles": len(blocked_articles),
        "train_examples": len(train_rows),
        "val_examples": len(val_rows),
        "variants": variants,
        "abstain_share": round(variants.get("abstain_no_evidence", 0) / max(1, len(train_rows)), 4),
        "passages_per_prompt": passage_counts,
        "tokens_total": {
            "min": min(lengths) if lengths else 0,
            "mean": round(sum(lengths) / len(lengths)) if lengths else 0,
            "max": max(lengths) if lengths else 0,
        },
        "token_budget": args.token_budget,
        "max_length": args.max_length,
        "notes": (
            "Contoh konflik revisi tidak ditambahkan karena satu-satunya pasangan revisi "
            "(Yogyakarta) dipakai benchmark test."
        ),
    }
    args.meta_output.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print(f"Tulis: {args.train_output}, {args.val_output}, {args.meta_output}")


if __name__ == "__main__":
    main()
