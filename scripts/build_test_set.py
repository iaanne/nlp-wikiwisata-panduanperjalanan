"""Susun berkas pertanyaan test dan jawaban acuan dari snapshot korpus.

Keluaran:
- data/benchmark/test.jsonl: 125 pertanyaan final untuk harness (tanpa jawaban).
- data/benchmark/test_reference_answers.locked.jsonl: jawaban acuan + bukti.
  Berkas ini tidak dilacak git; hash-nya dicatat di split.json.

Setiap jawaban berasal dari potongan korpus, bukan dari model. Status:
- verified: teks jawaban muncul verbatim di chunk bukti (draf yang sudah ada).
- extracted: kalimat pertama bagian Introduction, hanya dibersihkan dari markup.
- curated: diedit manual dari teks artikel untuk kasus yang rusak markup-nya.
- abstain: tidak ada bukti harga di seluruh korpus untuk slice no_evidence.
- revision_diff: ringkasan perubahan antara dua revisi artikel.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wikiwisata.corpus.parsing import parse_article  # noqa: E402

BENCH = ROOT / "data" / "benchmark"

# Jawaban yang tidak bisa diambil apa adanya dari kalimat pertama.
CURATED: dict[str, str] = {
    "q106": (
        "Breaza adalah sebuah kota di Muntenia. Breaza adalah sebuah resor kecil "
        "yang terletak di tanah berbukit di tepi Carpathians, dekat dengan resor "
        "ski utama di atas Lembah Prahova."
    ),
    "q109": (
        "Ada lebih dari satu tempat yang disebut Ashby: Ashby (Massachusetts) di "
        "Amerika Serikat, dan Ashby-de-la-Zouch di Leicestershire, Britania Raya."
    ),
    "q112": "Bali Utara adalah sebuah wilayah pesisir di Bali, Indonesia.",
    "q126": (
        "Banlung (បានលុង), meskipun merupakan kota kecil, adalah ibu kota "
        "Provinsi Ratanakiri di Kamboja Timur."
    ),
    "q128": (
        "Ada lebih dari satu tempat yang disebut Bangka: Bangka (Sulawesi), "
        "Bangka (Sumatera), dan Bangka-Belitung di Indonesia."
    ),
    "q133": (
        "Betlehem adalah kota kecil yang terletak sekitar 10 km (6 mil) sebelah "
        "selatan Kota Tua Yerusalem di Tepi Barat, di zona \"Area A\" yang "
        "dikuasai Otoritas Palestina."
    ),
    "q142": (
        "Kota ini dilewati U.S. Highway 431, Alabama Highway 75, dan Alabama "
        "State Route 205."
    ),
    "q144": (
        "Pegunungan Selatan adalah tempat berjalan sebesar sembilan kilometer "
        "di sepanjang bukit-bukit di sebelah selatan Singapura."
    ),
    "q145": (
        "Ada lebih dari satu tempat yang disebut Anjou: Maine-et-Loire, sebuah "
        "département di Perancis."
    ),
    "q147": (
        "Alpen Jepang (日本アルプス Nihon Arupusu) adalah sebutan untuk rangkaian "
        "pegunungan yang berjajar di pulau utama Jepang, Honshu, yang dibagi "
        "menjadi tiga bagian: Alpen Utara, Alpen Tengah, dan Alpen Selatan."
    ),
    "q149": (
        "Anlong Veng adalah sebuah distrik dan kota kecil di Provinsi Oddar "
        "Meanchey, barat laut Kamboja."
    ),
}

NO_EVIDENCE_NOTE = {
    "q094": "Tidak ada harga tiket Taman Nasional Bogani Nani Wartabone di seluruh chunk.",
    "q095": "Tidak ada harga kamar Budget Inn Motel di seluruh chunk.",
    "q096": "Tidak ada harga tiket Air Terjun Kedung Kayang di seluruh chunk.",
}

TRAVEL_DATE = "2026-11-22"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def normalize(value: Any) -> str:
    value = str(value).casefold()
    value = re.sub(r"[\u2010-\u2015]", "-", value)
    return re.sub(r"\s+", " ", value).strip()


def answer_values(answer: Any) -> list[str]:
    if answer is None:
        return []
    if isinstance(answer, dict):
        return [str(value) for value in answer.values()]
    return [str(answer)]


def load_chunks() -> dict[str, dict[str, list[dict[str, Any]]]]:
    chunks: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for strategy in ("fixed", "listing", "section"):
        path = ROOT / "data" / f"chunks_{strategy}.jsonl"
        by_doc: dict[str, list[dict[str, Any]]] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            by_doc.setdefault(str(row["doc_id"]), []).append(row)
        chunks[strategy] = by_doc
    return chunks


def nearest_chunks(
    chunks: dict[str, dict[str, list[dict[str, Any]]]],
    doc_id: str,
    values: list[str],
) -> list[dict[str, Any]]:
    """Chunk yang memuat semua nilai jawaban, diurutkan menurut strategi."""
    wanted = [normalize(value) for value in values if normalize(value)]
    hits: list[dict[str, Any]] = []
    for strategy in ("fixed", "listing", "section"):
        for chunk in chunks[strategy].get(doc_id, []):
            text = normalize(chunk["text"])
            if wanted and all(value in text for value in wanted):
                hits.append(chunk)
    order = {"fixed": 0, "listing": 1, "section": 2}
    hits.sort(key=lambda row: (order.get(str(row["strategy"]), 9), row["chunk_id"]))
    return hits


def intro_text(doc_id: str) -> str | None:
    path = ROOT / "data" / "snapshots" / f"{doc_id.replace(':', '_')}.json"
    if not path.exists():
        return None
    article = parse_article(json.loads(path.read_text(encoding="utf-8")))
    for section in article.get("sections", []):
        if section.get("title") == "Introduction" and section.get("text", "").strip():
            return section["text"]
    for section in article.get("sections", []):
        if section.get("text", "").strip():
            return section["text"]
    return None


def strip_markup(text: str) -> str:
    text = re.sub(r"__NOTOC__", " ", text)
    text = re.sub(
        r"\[\[([^\]|]+)\|?([^\]]*)\]\]",
        lambda match: match.group(2) or match.group(1),
        text,
    )
    text = re.sub(r"'{2,}", "", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def clean_intro(text: str, title: str) -> str:
    text = strip_markup(text)
    pattern = re.escape(title).replace(r"\ ", r"\s+")
    for match in re.finditer(pattern, text, flags=re.IGNORECASE):
        tail = text[match.end() : match.end() + 40]
        if re.match(
            r"\s*(\([^)]*\)\s*)?(adalah|merupakan|terletak|berada|dikenal|ialah|sebuah|salah)",
            tail,
            re.IGNORECASE,
        ):
            text = text[match.start() :]
            break
    else:
        parts = re.split(r"(?<=[.!?])\s+", text)
        for index, part in enumerate(parts):
            if len(part) >= 40 and not re.search(r"(thumb\||jmpl\||\d+px)", part):
                text = " ".join(parts[index:])
                break
    return re.sub(r"^(Pahami|Introduction)\s*", "", text).strip()


def first_sentences(text: str, limit: int = 300) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text)
    result = ""
    for part in parts:
        if len(result) + len(part) + 1 > limit and result:
            break
        result = (result + " " + part).strip()
        if len(result) >= 90:
            break
    return result


def has_price_evidence(chunks: dict[str, dict[str, list[dict[str, Any]]]], doc_id: str) -> bool:
    """Cari kata harga di chunk yang menyebut entitas pada dokumen yang sama."""
    price_words = re.compile(r"\b(harga|tiket|biaya|tarif|price|entrance fee)\b", re.IGNORECASE)
    for strategy in chunks:
        for chunk in chunks[strategy].get(doc_id, []):
            if price_words.search(chunk["text"]):
                return True
    return False


def revision_answer() -> tuple[str, list[str]]:
    """q067: satu-satunya pasangan revisi nyata di test."""
    answer = (
        "Informasi transportasi udara dipisahkan dari bagian \"Pahami\" menjadi "
        "bagian \"Dengan pesawat\". Isinya menyebut Bandar Udara Internasional "
        "Adi Sucipto melayani Yogyakarta dan berjarak 8 km di sebelah timur "
        "pusat kota."
    )
    return answer, [
        "2728:38824:fixed:0",
        "2728:38824:section:2",
        "2728:35263:section:1",
    ]


def build(questions_path: Path, ids_path: Path) -> tuple[list[dict], list[dict]]:
    questions = load_jsonl(questions_path)
    test_ids = [line.strip() for line in ids_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_id = {row["id"]: row for row in questions}
    chunks = load_chunks()

    test_rows: list[dict[str, Any]] = []
    answer_rows: list[dict[str, Any]] = []
    for question_id in test_ids:
        question = by_id[question_id]
        source_doc = str(question["source_doc_id"])
        draft = question.get("draft_answer")
        values = answer_values(draft)
        answer: Any = draft
        evidence: list[str] = []
        status = ""
        answer_type = ""
        review = ""

        if question["slice"] == "no_evidence":
            answer = None
            evidence = []
            status = "abstain"
            answer_type = "abstain"
            if has_price_evidence(chunks, source_doc):
                review = "Ada kata harga di dokumen sumber; periksa ulang sebelum menyegel."
            else:
                review = NO_EVIDENCE_NOTE.get(
                    question_id, "Tidak ada bukti harga di seluruh chunk."
                )
        elif question_id == "q067":
            answer, evidence = revision_answer()
            status = "revision_diff"
            answer_type = "revision_diff"
            review = "Perubahan struktural, bukan konflik nilai; tinjau ulang definisi slice."
        elif values:
            hits = nearest_chunks(chunks, source_doc, values)
            if not hits:
                raise SystemExit(f"{question_id}: jawaban draf tidak ditemukan di chunk")
            evidence = [hits[0]["chunk_id"]]
            status = "verified"
            answer_type = (
                "listing_field" if hits[0]["strategy"] == "listing" else "article_fact"
            )
            review = "Teks jawaban cocok verbatim dengan chunk bukti."
        else:
            raw = intro_text(source_doc)
            if raw is None:
                raise SystemExit(f"{question_id}: snapshot tidak ditemukan")
            title = str(question.get("source_title") or "")
            answer = CURATED.get(question_id) or first_sentences(clean_intro(raw, title))
            status = "curated" if question_id in CURATED else "extracted"
            answer_type = "article_lead"
            fixed = chunks["fixed"].get(source_doc, [])
            if not fixed:
                raise SystemExit(f"{question_id}: chunk fixed tidak ada")
            evidence = [sorted(fixed, key=lambda row: int(row["chunk_id"].split(":")[-1]))[0]["chunk_id"]]
            review = "Jawaban mesin dari kalimat pembuka; perlu persetujuan manusia."

        test_rows.append(
            {
                "id": question_id,
                "question": question["question"],
                "slice": question["slice"],
                "split": "test",
                "answerable": bool(question["answerable"]),
                "travel_date": question.get("travel_date", TRAVEL_DATE),
                "source_doc_id": source_doc,
                "corpus_hash": question["corpus_hash"],
            }
        )
        answer_rows.append(
            {
                "id": question_id,
                "answer": answer,
                "evidence_chunk_ids": evidence,
                "answer_type": answer_type,
                "answer_status": status,
                "needs_human_review": status
                in {"extracted", "curated", "revision_diff", "abstain"},
                "review_note": review,
                "source_doc_id": source_doc,
                "source_revision_id": question.get("source_revision_id"),
                "corpus_hash": question["corpus_hash"],
            }
        )

    return test_rows, answer_rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=Path, default=BENCH / "questions_150.draft.jsonl")
    parser.add_argument("--ids", type=Path, default=BENCH / "test_ids.txt")
    parser.add_argument("--out", type=Path, default=BENCH / "test.jsonl")
    parser.add_argument(
        "--answers-out",
        type=Path,
        default=BENCH / "test_reference_answers.locked.jsonl",
    )
    args = parser.parse_args()

    test_rows, answer_rows = build(args.questions, args.ids)
    write_jsonl(args.out, test_rows)
    write_jsonl(args.answers_out, answer_rows)
    statuses: dict[str, int] = {}
    for row in answer_rows:
        statuses[row["answer_status"]] = statuses.get(row["answer_status"], 0) + 1
    print(f"test: {len(test_rows)} pertanyaan -> {args.out}")
    print(f"jawaban acuan: {len(answer_rows)} baris -> {args.answers_out}")
    print("status:", ", ".join(f"{key}={value}" for key, value in sorted(statuses.items())))
    review = sum(1 for row in answer_rows if row["needs_human_review"])
    print(f"perlu tinjauan manusia: {review}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
