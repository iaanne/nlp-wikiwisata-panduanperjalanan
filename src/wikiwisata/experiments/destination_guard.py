"""Penjaga sederhana: deteksi pertanyaan yang subjeknya bukan destinasi."""

from __future__ import annotations

import json
import re
from pathlib import Path

_ASK_TEMPLATE = re.compile(
    r"kalau mau ke\s+(.+?),\s*apa yang perlu saya tahu tentang tempat itu",
    re.IGNORECASE,
)
_TOPIC_DEFINITION = re.compile(
    r"\b(adalah|merupakan)\s+"
    r"(ilmu|kondisi|penyakit|istilah|kegiatan|aktivitas|alat|jenis|masalah|topik)\b",
    re.IGNORECASE,
)
_DISAMBIGUATION = re.compile(
    r"ada lebih dari satu|dapat merujuk|lebih dari satu tempat",
    re.IGNORECASE,
)

_CACHE: dict[str, set[str]] = {}


def _normalize(text: object) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", str(text).casefold()))


def _intro(article: dict) -> str:
    sections = article.get("sections") or []
    for section in sections:
        title = str(section.get("title") or "").strip().lower()
        if title in {"introduction", "pendahuluan", "pengantar"}:
            return str(section.get("text") or "")
    if sections:
        return str(sections[0].get("text") or "")
    return ""


def question_subject(question: str) -> str | None:
    """Ambil subjek dari templat 'Kalau mau ke X, apa yang perlu saya tahu'."""
    match = _ASK_TEMPLATE.search(question or "")
    return match.group(1).strip() if match else None


def load_topic_titles(articles_path: str | Path) -> set[str]:
    """Judul artikel yang didefinisikan sebagai topik, bukan tempat."""
    key = str(articles_path)
    if key in _CACHE:
        return _CACHE[key]
    titles: set[str] = set()
    try:
        lines = Path(articles_path).read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        _CACHE[key] = titles
        return titles
    for line in lines:
        if not line.strip():
            continue
        article = json.loads(line)
        intro = _intro(article)
        if not intro or _DISAMBIGUATION.search(intro):
            continue
        if _TOPIC_DEFINITION.search(intro):
            titles.add(_normalize(article.get("title", "")))
            if article.get("city"):
                titles.add(_normalize(article["city"]))
    _CACHE[key] = titles
    return titles


def non_destination_subject(
    question: str,
    articles_path: str | Path,
) -> str | None:
    """Kembalikan subjek bila pertanyaan menanyakan topik, bukan destinasi."""
    subject = question_subject(question)
    if not subject:
        return None
    if _normalize(subject) in load_topic_titles(articles_path):
        return subject
    return None