"""Agent loop read-only untuk konfigurasi B6."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from wikiwisata.experiments.generate import Generation, generate
from wikiwisata.experiments.parse import extract_json
from wikiwisata.experiments.prompt_manager import read_prompt
from wikiwisata.experiments.stages.tools import call_tool, list_tools

REPO_ROOT = Path(__file__).resolve().parents[4]
PROMPTS_DIR = REPO_ROOT / "prompts"

TOOL_HINTS = {
    "convert_currency": (
        "amount (angka), from_currency (kode 3 huruf), "
        "to_currency (kode 3 huruf), date (YYYY-MM-DD)"
    ),
    "haversine_distance": "lat1, lon1, lat2, lon2 (derajat)",
    "check_freshness": (
        "lastedit (YYYY-MM-DD), travel_date (YYYY-MM-DD), max_age_days (angka)"
    ),
    "search_places": "city, category, keyword (opsional)",
}

TOOL_PATTERNS = {
    "convert_currency": r"\b(dolar|usd|euro|eur|rupiah|idr|kurs|konversi|convert)\b",
    "haversine_distance": r"\bkoordinat\b|\b-?\d{1,3}\.\d+\s*,\s*-?\d{1,3}\.\d+\b",
    "check_freshness": (
        r"\b(masih berlaku|jadwal|kedaluwarsa|terbaru|diperbarui|revisi|lastedit)\b"
    ),
    "search_places": (
        r"\b(hotel|penginapan|hostel|asrama|losmen|homestay|"
        r"restoran|kafe|tempat makan|pemandu)\b"
    ),
}

STATUS_BY_ERROR = {"invalid_args": "invalid_args", "timeout": "timeout"}


def allowed_tools(question: str) -> list[str]:
    """Tool yang relevan dengan maksud pertanyaan."""
    text = question.casefold()
    return [
        name
        for name in list_tools()
        if name in TOOL_PATTERNS and re.search(TOOL_PATTERNS[name], text)
    ]



def _fill(template: str, values: dict[str, Any]) -> str:
    result = template
    for key, value in values.items():
        result = result.replace("{" + key + "}", str(value))
    return result


def tool_catalog(names: list[str] | None = None) -> str:
    """Daftar tool beserta argumen wajibnya untuk prompt."""
    selected = names if names is not None else list_tools()
    return "\n".join(
        f"- {name}: {TOOL_HINTS.get(name, 'lihat schema')}" for name in selected
    )


def parse_tool_calls(text: str) -> list[dict[str, Any]]:
    """Ambil daftar tool call dari output model."""
    try:
        data = extract_json(text)
    except Exception:
        return []
    calls = data.get("tool_calls")
    if not isinstance(calls, list):
        return []
    parsed = []
    for call in calls:
        if not isinstance(call, dict):
            continue
        name = str(call.get("tool", "")).strip()
        arguments = call.get("arguments", {})
        if name and isinstance(arguments, dict):
            parsed.append({"tool": name, "arguments": arguments})
    return parsed


def run_tool_loop(
    question: str,
    travel_date: str,
    passages_text: str,
    config: dict[str, Any],
    seed: int,
) -> tuple[list[dict[str, Any]], str, list[Generation]]:
    """Jalankan siklus pilih tool, eksekusi, lalu ulangi sampai batas."""
    max_calls = int(config.get("tools", {}).get("max_calls", 4))
    available = allowed_tools(question)
    if not available:
        return [], "", []

    template = read_prompt(PROMPTS_DIR, "tool_plan")
    executed: list[dict[str, Any]] = []
    generations: list[Generation] = []
    results_text = ""

    for _ in range(max_calls):
        prompt = _fill(
            template,
            {
                "tools": tool_catalog(available),
                "max_calls": max_calls,
                "question": question,
                "travel_date": travel_date,
                "passages": passages_text,
                "tool_results": results_text or "(belum ada)",
            },
        )
        generation = generate(prompt, config, seed=seed)
        generations.append(generation)

        calls = [
            call
            for call in parse_tool_calls(generation.text)
            if call["tool"] in available
        ]
        if not calls:
            break

        added = 0
        for call in calls:
            if len(executed) >= max_calls:
                break
            outcome = call_tool(call["tool"], call["arguments"], config)
            error = str(outcome.get("error", ""))
            if outcome.get("ok"):
                status = "ok"
                result = outcome.get("result")
            else:
                status = STATUS_BY_ERROR.get(error, "error")
                result = {"error": error, "message": outcome.get("message", "")}
            executed.append(
                {
                    "tool": outcome.get("tool", call["tool"]),
                    "arguments": call["arguments"],
                    "status": status,
                    "result": result,
                }
            )
            added += 1

        if added == 0:
            break
        results_text = "\n".join(
            json.dumps(call, ensure_ascii=False) for call in executed
        )

    return executed, results_text, generations
