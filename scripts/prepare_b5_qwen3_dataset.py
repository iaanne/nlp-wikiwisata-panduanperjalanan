"""Fit B5 v4 prompts to Qwen3 while retaining gold evidence and labels."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
PASSAGE_HEAD = "Passage:\n"
QUESTION_HEAD = "\n\nPertanyaan: "
PASSAGE_RE = re.compile(r"(?m)^\[(\d+)\]\s+passage_id=.*$")
TITLE_RE = re.compile(r"\btitle=(.*?)\s+\|\s+section=")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def split_prompt(prompt: str) -> tuple[str, list[tuple[int, str, str]], str]:
    head, sep, rest = prompt.partition(PASSAGE_HEAD)
    body, sep2, question = rest.partition(QUESTION_HEAD)
    matches = list(PASSAGE_RE.finditer(body))
    if not sep or not sep2 or not matches:
        raise ValueError("Format prompt B5 v4 tidak dikenali")
    blocks = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        block = body[match.start():end].rstrip()
        line_end = block.find("\n")
        if line_end < 0:
            raise ValueError("Passage tanpa teks")
        blocks.append((int(match.group(1)), block[:line_end], block[line_end + 1:].strip()))
    return head, blocks, question


def clip_tokens(text: str, count: int, tokenizer: Any) -> str:
    ids = tokenizer.encode(text, add_special_tokens=False)
    if len(ids) <= count:
        return text
    return tokenizer.decode(ids[:count], skip_special_tokens=True).rstrip() + " … [cuplikan dipersingkat]"


def chat_length(tokenizer: Any, prompt: str, completion: str) -> tuple[int, int]:
    prompt_ids = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], tokenize=True, add_generation_prompt=True
    )["input_ids"]
    full_ids = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}, {"role": "assistant", "content": completion}],
        tokenize=True,
    )["input_ids"]
    return len(prompt_ids), len(full_ids) - len(prompt_ids)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "data/training/b5_sft_v4.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / "data/training/b5_sft_qwen3_v4.jsonl")
    parser.add_argument("--meta", type=Path, default=ROOT / "data/training/b5_sft_qwen3_v4_meta.json")
    parser.add_argument("--model", default="Qwen/Qwen3-4B-Instruct-2507")
    parser.add_argument("--revision", required=True)
    parser.add_argument("--max-length", type=int, default=1536)
    parser.add_argument("--distractor-tokens", type=int, default=32)
    parser.add_argument("--compact", action="store_true", help="Keep concise core rules, complete evidence passages, question and date; omit distractor passages.")
    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.model, revision=args.revision)
    rows = read_jsonl(args.source)
    heldout: set[str] = set()
    for filename in ("test.jsonl", "questions_dev.jsonl"):
        for row in read_jsonl(ROOT / "data/benchmark" / filename):
            if row.get("source_doc_id"):
                heldout.add(str(row["source_doc_id"]).split(":", 1)[0])

    title_to_docs: dict[str, set[str]] = {}
    for article in read_jsonl(ROOT / "data/articles.jsonl"):
        title_to_docs.setdefault(str(article.get("title", "")).strip().casefold(), set()).add(
            str(article.get("doc_id", "")).split(":", 1)[0]
        )

    output: list[dict[str, Any]] = []
    lengths: list[int] = []
    distractor_budget_counts: Counter[str] = Counter()
    leakage: set[str] = set()
    skipped: list[str] = []

    for row in rows:
        source_doc = str(row.get("source_doc_id", "")).split(":", 1)[0]
        if source_doc in heldout:
            leakage.add(source_doc)
            continue
        try:
            head, blocks, question = split_prompt(str(row["prompt"]))
            completion = json.loads(row["completion"])
            evidence = {
                int(evidence_id)
                for claim in completion.get("claims", [])
                for evidence_id in claim.get("evidence_ids", [])
            }
        except (KeyError, ValueError, TypeError, json.JSONDecodeError):
            skipped.append(str(row.get("example_id", "unknown")))
            continue
        indices = {index for index, _, _ in blocks}
        if not evidence.issubset(indices):
            skipped.append(str(row.get("example_id", "unknown")))
            continue

        for _, header, _ in blocks:
            title_match = TITLE_RE.search(header)
            if title_match:
                title = title_match.group(1).strip().casefold()
                leakage.update(title_to_docs.get(title, set()) & heldout)

        if args.compact:
            # Keep the original instruction block and complete gold passage text.
            # Distractor passages are intentionally omitted to fit the short sequence.
            compact_head = (
                "Jawab hanya berdasarkan passage. Pecah menjadi klaim atomik. "
                "Klaim supported wajib menyertakan nomor passage sebagai evidence_ids. "
                "Jika bukti tidak cukup, verdict abstain dan jangan mengarang. "
                "Keluarkan hanya JSON sesuai bentuk yang diberikan.\n\n"
            )
            rendered = [f"{header}\n{text}" for index, header, text in blocks if index in evidence]
            candidate = compact_head + PASSAGE_HEAD + "\n\n".join(rendered) + QUESTION_HEAD + question
            prompt_tokens, answer_tokens = chat_length(tokenizer, candidate, row["completion"])
            if prompt_tokens + answer_tokens + 1 > args.max_length:
                skipped.append(str(row.get("example_id", "unknown")))
                continue
            chosen_prompt, used_budget = candidate, "gold_only"
        else:
            chosen_prompt = ""
            used_budget = None
            for token_budget in (args.distractor_tokens, 24, 16, 8, 0):
                rendered = []
                for index, header, text in blocks:
                    passage_text = text if index in evidence else clip_tokens(text, token_budget, tokenizer)
                    rendered.append(f"{header}\n{passage_text}".rstrip())
                candidate = head + PASSAGE_HEAD + "\n\n".join(rendered) + QUESTION_HEAD + question
                prompt_tokens, answer_tokens = chat_length(tokenizer, candidate, row["completion"])
                # train_lora.assemble_example reserves one extra terminal token.
                if prompt_tokens + answer_tokens + 1 <= args.max_length:
                    chosen_prompt = candidate
                    used_budget = token_budget
                    break
        if not chosen_prompt:
            skipped.append(str(row.get("example_id", "unknown")))
            continue
        final_prompt_tokens, final_answer_tokens = chat_length(
            tokenizer, chosen_prompt, row["completion"]
        )
        if final_answer_tokens <= 0 or final_prompt_tokens + final_answer_tokens + 1 > args.max_length:
            skipped.append(str(row.get("example_id", "unknown")))
            continue
        output.append({**row, "prompt": chosen_prompt})
        lengths.append(final_prompt_tokens + final_answer_tokens + 1)
        distractor_budget_counts[str(used_budget)] += 1

    if leakage:
        raise RuntimeError(f"Artikel dev/test bocor ke prompt latih: {sorted(leakage)}")
    if not output:
        raise RuntimeError("Tidak ada contoh yang muat dalam budget token")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    content = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in output)
    args.output.write_text(content, encoding="utf-8")
    metadata = {
        "source": str(args.source),
        "model": args.model,
        "revision": args.revision,
        "examples": len(output),
        "max_length": args.max_length,
        "extra_terminal_token_reserved": True,
        "distractor_token_budget_counts": dict(distractor_budget_counts),
        "skipped": len(skipped),
        "skipped_example_ids": skipped,
        "full_length_max": max(lengths),
        "full_length_p95": sorted(lengths)[int(0.95 * (len(lengths) - 1))],
        "heldout_article_overlap": 0,
        "passage_count_distribution": dict(
            Counter(str(row.get("passages")) for row in output)
        ),
        "dataset_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        "note": "Label/completion and all gold passage text retained; compact mode omits distractor passages.",
    }
    args.meta.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
