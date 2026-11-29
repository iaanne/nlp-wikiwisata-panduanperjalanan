"""Bangun dataset SFT B5 dari artikel yang tidak dipakai benchmark.

Setiap contoh memuat prompt gaya B4 dan jawaban schema JSON, dengan satu klaim
supported yang buktinya passage nomor 1. Pertanyaan dan jawaban dibuat oleh
model generator, lalu diperiksa grounding-nya ke passage.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT / "prompts"

GENERATOR_PROMPT = """Bacalah passage berikut dari artikel "{title}" bagian "{section}".

Passage:
{text}

Buat satu pertanyaan dalam Bahasa Indonesia yang jawabannya ada di passage itu,
dan satu jawaban singkat yang hanya memakai isi passage. Jangan menambah fakta
dari luar passage.

Balas hanya JSON: {{"question": "...", "answer": "..."}}"""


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


def excluded_docs(questions_paths: list[Path]) -> set[str]:
    docs: set[str] = set()
    for path in questions_paths:
        for row in load_jsonl(path):
            doc = row.get("source_doc_id")
            if doc:
                docs.add(str(doc))
    return docs


def normalize(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.casefold()))


def grounded(answer: str, passage: str, threshold: float = 0.7) -> bool:
    words = [word for word in normalize(answer).split() if len(word) >= 4]
    if not words:
        return False
    passage_words = set(normalize(passage).split())
    hits = sum(1 for word in words if word in passage_words)
    return hits / len(words) >= threshold


def question_overlap(question: str, benchmark: list[str], threshold: float = 0.8) -> bool:
    tokens = set(normalize(question).split())
    if not tokens:
        return True
    for other in benchmark:
        other_tokens = set(normalize(other).split())
        if not other_tokens:
            continue
        union = tokens | other_tokens
        if len(tokens & other_tokens) / len(union) >= threshold:
            return True
    return False


def call_ollama(model: str, prompt: str, url: str, timeout: int = 120) -> str:
    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2, "num_predict": 220},
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    return str(data.get("response", ""))


def parse_qa(text: str) -> dict[str, str] | None:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        data = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None
    question = str(data.get("question", "")).strip()
    answer = str(data.get("answer", "")).strip()
    if not question or not answer:
        return None
    return {"question": question, "answer": answer}


def format_passage(row: dict[str, Any], section: dict[str, Any]) -> str:
    return (
        "[1] passage_id=1 | "
        f"title={row.get('title', '')} | "
        f"section={section.get('title', '')} | "
        f"lastedit={str(row.get('revision_timestamp', ''))[:10]}\n"
        f"{section.get('text', '')}"
    )


def build_completion(answer: str) -> dict[str, Any]:
    return {
        "answer": answer,
        "claims": [
            {
                "claim_id": "c1",
                "text": answer,
                "status": "supported",
                "evidence_ids": [1],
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--articles", type=Path, default=ROOT / "data/articles.jsonl")
    parser.add_argument(
        "--exclude-questions",
        type=Path,
        nargs="+",
        default=[
            ROOT / "data/benchmark/questions_150.draft.jsonl",
            ROOT / "data/benchmark/questions_dev.jsonl",
        ],
    )
    parser.add_argument("--template", default="b4_answer")
    parser.add_argument("--model", default="qwen2.5:7b-instruct-q4_K_M")
    parser.add_argument("--url", default="http://127.0.0.1:11434/api/generate")
    parser.add_argument("--per-article", type=int, default=2)
    parser.add_argument("--max-articles", type=int, default=200)
    parser.add_argument("--min-chars", type=int, default=200)
    parser.add_argument("--max-chars", type=int, default=1200)
    parser.add_argument("--limit", type=int, default=500)
    parser.add_argument("--output", type=Path, default=ROOT / "data/training/b5_sft.jsonl")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    articles = load_jsonl(args.articles)
    blocked = excluded_docs(args.exclude_questions)
    benchmark = [
        str(row.get("question", ""))
        for path in args.exclude_questions
        for row in load_jsonl(path)
    ]

    from wikiwisata.experiments.prompt_manager import read_prompt

    template = read_prompt(PROMPTS_DIR, args.template)

    rows: list[dict[str, Any]] = []
    used = 0
    for article in articles:
        doc_id = str(article.get("doc_id", ""))
        if doc_id in blocked:
            continue
        if used >= args.max_articles or len(rows) >= args.limit:
            break
        used += 1
        taken = 0
        for section in article.get("sections") or []:
            text = str(section.get("text") or "").strip()
            if not (args.min_chars <= len(text) <= args.max_chars):
                continue
            prompt = GENERATOR_PROMPT.format(
                title=article.get("title", ""),
                section=section.get("title", ""),
                text=text,
            )
            if args.dry_run:
                qa = {"question": "DRY", "answer": "DRY"}
            else:
                try:
                    qa = parse_qa(call_ollama(args.model, prompt, args.url))
                except Exception as exc:
                    print(f"gagal {doc_id}: {type(exc).__name__}: {exc}")
                    qa = None
            if not qa:
                continue
            if not args.dry_run:
                if not grounded(qa["answer"], text):
                    continue
                if question_overlap(qa["question"], benchmark):
                    continue

            answer_prompt = (
                template.replace("{question}", qa["question"])
                .replace("{travel_date}", str(article.get("revision_timestamp", ""))[:10])
                .replace("{passages}", format_passage(article, section))
            )
            example_id = "b5-" + hashlib.sha256(
                f"{doc_id}:{section.get('title')}:{qa['question']}".encode("utf-8")
            ).hexdigest()[:12]
            rows.append(
                {
                    "example_id": example_id,
                    "source_doc_id": doc_id,
                    "rev_id": str(article.get("revision_id", "")),
                    "split": "train",
                    "license": str(article.get("license", "")),
                    "generator": args.model,
                    "verified_by": "grounding_check",
                    "prompt": answer_prompt,
                    "completion": json.dumps(
                        build_completion(qa["answer"]), ensure_ascii=False
                    ),
                }
            )
            taken += 1
            if taken >= args.per_article or len(rows) >= args.limit:
                break
        print(f"{doc_id} {article.get('title', '')}: {taken} contoh, total {len(rows)}")

    if not args.dry_run:
        write_jsonl(rows, args.output)
        print(f"Ditulis {len(rows)} contoh ke {args.output}")
    else:
        print(f"Dry run: {len(rows)} contoh dari {used} artikel")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
