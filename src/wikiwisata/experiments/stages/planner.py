"""Query planner untuk B4.

Tahap ini memecah pertanyaan menjadi sub-pertanyaan yang perlu retrieval.
Implementasi dipindahkan dari ``adaptive.py`` supaya tahap pipeline bisa diuji
dan dipakai terpisah, termasuk oleh server.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from wikiwisata.experiments.generate import Generation, generate
from wikiwisata.experiments.parse import extract_json
from wikiwisata.experiments.prompt_manager import read_prompt

REPO_ROOT = Path(__file__).resolve().parents[4]
PROMPTS_DIR = REPO_ROOT / "prompts"


def _json(text: str) -> dict[str, Any] | None:
    try:
        data = extract_json(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def plan(
    question: str,
    config: dict[str, Any],
    seed: int = 13,
) -> tuple[list[str], Generation]:
    """Kembalikan sub-pertanyaan yang perlu retrieval dan hasil generasinya."""
    prompt = read_prompt(PROMPTS_DIR, "query_planner")
    prompt = prompt + f"\n\nPertanyaan: {question}"
    generation = generate(prompt, config, seed=seed)
    data = _json(generation.text)
    if not data or not isinstance(data.get("sub_questions"), list):
        return [question], generation

    sub_questions = []
    for item in data["sub_questions"]:
        if not isinstance(item, dict):
            continue
        text = str(item.get("text", "")).strip()
        needs_retrieval = item.get("needs_retrieval", True)
        if text and needs_retrieval:
            sub_questions.append(text)
    return sub_questions or [question], generation
