"""Registry dan pemanggilan tool B6 yang deterministik."""

from __future__ import annotations

import csv
import json
import math
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from datetime import date
from pathlib import Path
from typing import Any

import jsonschema

REPO_ROOT = Path(__file__).resolve().parents[4]
FIXTURES_DIR = REPO_ROOT / "data/tool_fixtures"
SCHEMAS_DIR = REPO_ROOT / "schemas/tool_args"
LISTING_PATH = REPO_ROOT / "data/indexes/listing_chunks.jsonl"

TOOL_SCHEMAS = {
    "convert_currency": "currency.schema.json",
    "haversine_distance": "distance.schema.json",
    "check_freshness": "freshness.schema.json",
    "search_places": "search.schema.json",
}

# Wikivoyage listing templates in the local index. "unknown" is unclassified,
# so it cannot safely stand in for a requested listing category.
SEARCH_CATEGORIES = ("buy", "do", "drink", "eat", "go", "see", "sleep")
SEARCH_CATEGORY_ALIASES = {"accommodation": "sleep", "transportation": "go"}

TOOL_ALIASES = {
    "currency": "convert_currency",
    "distance": "haversine_distance",
    "freshness": "check_freshness",
    "search": "search_places",
}


def _parse_date(value: str) -> date:
    return date.fromisoformat(str(value))


def _load_rates() -> list[dict[str, str]]:
    path = FIXTURES_DIR / "currency_rates.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def convert_currency(arguments: dict[str, Any]) -> dict[str, Any]:
    amount = float(arguments["amount"])
    source = str(arguments["from_currency"]).upper()
    target = str(arguments["to_currency"]).upper()
    requested = _parse_date(arguments["date"])

    candidates = []
    for row in _load_rates():
        try:
            row_date = _parse_date(row["date"])
            row_source = str(row["from_currency"]).upper()
            row_target = str(row["to_currency"]).upper()
            rate = float(row["rate"])
        except (KeyError, ValueError):
            continue
        if row_source == source and row_target == target and row_date <= requested:
            candidates.append((row_date, rate, row.get("source", "")))

    if not candidates:
        return {
            "error": "rate_not_found",
            "message": f"Kurs {source}-{target} pada {requested} tidak ada.",
        }

    row_date, rate, source_name = max(candidates, key=lambda item: item[0])
    return {
        "amount": amount,
        "from_currency": source,
        "to_currency": target,
        "rate": rate,
        "converted": round(amount * rate, 2),
        "rate_date": row_date.isoformat(),
        "source": source_name,
    }


def haversine_distance(arguments: dict[str, Any]) -> dict[str, Any]:
    lat1 = math.radians(float(arguments["lat1"]))
    lon1 = math.radians(float(arguments["lon1"]))
    lat2 = math.radians(float(arguments["lat2"]))
    lon2 = math.radians(float(arguments["lon2"]))

    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    distance = 2 * 6371.0088 * math.asin(math.sqrt(a))
    return {"distance_km": round(distance, 3)}


def check_freshness(arguments: dict[str, Any]) -> dict[str, Any]:
    lastedit = _parse_date(arguments["lastedit"])
    travel = _parse_date(arguments["travel_date"])
    max_age = int(arguments["max_age_days"])
    age_days = (travel - lastedit).days
    fresh = 0 <= age_days <= max_age
    return {
        "fresh": fresh,
        "age_days": age_days,
        "max_age_days": max_age,
        "reason": (
            "masih segar"
            if fresh
            else "terlalu lama atau tanggal sunting melewati tanggal perjalanan"
        ),
    }


def _load_listings() -> list[dict[str, Any]]:
    if not LISTING_PATH.exists():
        return []
    rows = []
    for line in LISTING_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def search_places(arguments: dict[str, Any]) -> dict[str, Any]:
    city = str(arguments["city"]).strip().casefold()
    category = str(arguments["category"]).strip().casefold()
    keyword = str(arguments.get("keyword", "")).strip().casefold()

    matches = []
    for chunk in _load_listings():
        if str(chunk.get("city", "")).casefold() != city:
            continue
        if str(chunk.get("category", "")).casefold() != category:
            continue
        listing = chunk.get("listing") or {}
        haystack = " ".join(
            str(listing.get(key, "")) for key in ("name", "address", "price")
        ).casefold()
        if keyword and keyword not in haystack:
            continue
        matches.append(
            {
                "passage_id": chunk.get("passage_id") or chunk.get("chunk_id"),
                "name": listing.get("name"),
                "city": chunk.get("city"),
                "category": chunk.get("category"),
                "address": listing.get("address"),
                "hours": listing.get("hours"),
                "price": listing.get("price"),
                "lastedit": listing.get("lastedit"),
            }
        )
        if len(matches) >= 5:
            break

    return {"count": len(matches), "places": matches}


TOOL_FUNCTIONS: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "convert_currency": convert_currency,
    "haversine_distance": haversine_distance,
    "check_freshness": check_freshness,
    "search_places": search_places,
}


def list_tools() -> list[str]:
    return sorted(TOOL_FUNCTIONS)


def call_tool(
    name: str,
    arguments: dict[str, Any],
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    tool_name = TOOL_ALIASES.get(name, name)
    if tool_name not in TOOL_FUNCTIONS:
        return {
            "ok": False,
            "tool": name,
            "error": "unknown_tool",
            "message": f"Tool tidak dikenal: {name}",
        }

    schema_path = SCHEMAS_DIR / TOOL_SCHEMAS[tool_name]
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.validate(instance=arguments, schema=schema)
    except jsonschema.ValidationError as exc:
        return {
            "ok": False,
            "tool": tool_name,
            "error": "invalid_args",
            "message": exc.message,
        }
    except FileNotFoundError:
        return {
            "ok": False,
            "tool": tool_name,
            "error": "schema_missing",
            "message": str(schema_path),
        }

    # jsonschema.validate tidak mengaktifkan pemeriksaan format tanggal, dan
    # float non-finite Python dapat lolos perbandingan minimum/maximum.
    for key, value in arguments.items():
        if isinstance(value, (int, float)):
            try:
                finite = math.isfinite(value)
            except OverflowError:
                finite = False
            if not finite:
                return {"ok": False, "tool": tool_name, "error": "invalid_args",
                        "message": f"Argumen {key} harus berupa angka berhingga."}
        if schema.get("properties", {}).get(key, {}).get("format") == "date":
            try:
                if date.fromisoformat(value).isoformat() != value:
                    raise ValueError("Format tanggal bukan YYYY-MM-DD")
            except (TypeError, ValueError):
                return {"ok": False, "tool": tool_name, "error": "invalid_args",
                        "message": f"Argumen {key} harus berupa tanggal kalender yang sah."}

    settings = (config or {}).get("tools", {})
    effective_arguments = arguments
    trace_metadata = {}
    if tool_name == "search_places" and settings.get("search_category_policy") == "canonical":
        category = arguments["category"].strip().casefold()
        canonical = SEARCH_CATEGORY_ALIASES.get(category, category)
        if canonical not in SEARCH_CATEGORIES:
            return {
                "ok": False, "tool": tool_name, "error": "invalid_args",
                "message": f"Kategori pencarian harus salah satu dari: {', '.join(SEARCH_CATEGORIES)}.",
            }
        effective_arguments = {**arguments, "category": canonical}
        trace_metadata = {"effective_arguments": effective_arguments}

    timeout = float(settings.get("timeout_seconds", 5))
    pool = ThreadPoolExecutor(max_workers=1)
    future = pool.submit(TOOL_FUNCTIONS[tool_name], effective_arguments)
    try:
        result = future.result(timeout=timeout)
    except FutureTimeout:
        pool.shutdown(wait=False, cancel_futures=True)
        return {
            "ok": False,
            "tool": tool_name,
            **trace_metadata,
            "error": "timeout",
            "message": f"Tool melebihi {timeout} detik.",
        }
    except (KeyError, TypeError, ValueError) as exc:
        pool.shutdown(wait=False, cancel_futures=True)
        return {
            "ok": False,
            "tool": tool_name,
            **trace_metadata,
            "error": "tool_failed",
            "message": str(exc),
        }
    pool.shutdown(wait=False)

    if isinstance(result, dict) and result.get("error"):
        return {"ok": False, "tool": tool_name, **trace_metadata, **result}

    return {"ok": True, "tool": tool_name, "result": result, **trace_metadata}
