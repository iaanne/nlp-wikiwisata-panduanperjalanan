"""Registry dan pemanggilan tool B6 yang deterministik."""

from __future__ import annotations

import csv
import json
import math
import re
from datetime import date
from pathlib import Path
from typing import Any, Callable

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

    try:
        result = TOOL_FUNCTIONS[tool_name](arguments)
    except (KeyError, TypeError, ValueError) as exc:
        return {
            "ok": False,
            "tool": tool_name,
            "error": "tool_failed",
            "message": str(exc),
        }

    if isinstance(result, dict) and result.get("error"):
        return {"ok": False, "tool": tool_name, **result}

    return {"ok": True, "tool": tool_name, "result": result}
