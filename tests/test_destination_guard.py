import json
from pathlib import Path

from wikiwisata.experiments.destination_guard import (
    non_destination_subject,
    question_subject,
)


def _write_articles(path: Path) -> Path:
    rows = [
        {
            "title": "Alergi",
            "city": "Alergi",
            "sections": [
                {
                    "title": "Introduction",
                    "text": (
                        "Alergi dan berbagai jenis intoleransi zat lainnya "
                        "merupakan masalah bagi banyak orang saat bepergian."
                    ),
                }
            ],
        },
        {
            "title": "Astronomi",
            "city": "Astronomi",
            "sections": [
                {
                    "title": "Introduction",
                    "text": "Astronomi adalah ilmu alam yang mempelajari benda langit.",
                }
            ],
        },
        {
            "title": "Bamiyan",
            "city": "Bamiyan",
            "sections": [
                {
                    "title": "Introduction",
                    "text": "Bamiyan adalah kota utama di Provinsi Bamiyan.",
                }
            ],
        },
        {
            "title": "Anjou",
            "city": "Anjou",
            "sections": [
                {
                    "title": "Introduction",
                    "text": "Ada lebih dari satu tempat yang disebut Anjou.",
                }
            ],
        },
    ]
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n",
        encoding="utf-8",
    )
    return path


def test_question_subject_extracts_template() -> None:
    assert (
        question_subject(
            "Kalau mau ke Bamiyan, apa yang perlu saya tahu tentang tempat itu?"
        )
        == "Bamiyan"
    )
    assert question_subject("Di mana alamat balai kota?") is None


def test_non_destination_subject_flags_topics(tmp_path: Path) -> None:
    articles = _write_articles(tmp_path / "articles.jsonl")
    alergi = "Kalau mau ke Alergi, apa yang perlu saya tahu tentang tempat itu?"
    astronomi = "Kalau mau ke Astronomi, apa yang perlu saya tahu tentang tempat itu?"
    assert non_destination_subject(alergi, articles) == "Alergi"
    assert non_destination_subject(astronomi, articles) == "Astronomi"


def test_non_destination_subject_allows_places(tmp_path: Path) -> None:
    articles = _write_articles(tmp_path / "articles.jsonl")
    bamiyan = "Kalau mau ke Bamiyan, apa yang perlu saya tahu tentang tempat itu?"
    anjou = "Kalau mau ke Anjou, apa yang perlu saya tahu tentang tempat itu?"
    assert non_destination_subject(bamiyan, articles) is None
    assert non_destination_subject(anjou, articles) is None