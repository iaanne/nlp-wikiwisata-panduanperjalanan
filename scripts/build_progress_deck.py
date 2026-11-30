"""Bangun deck progres 12 slide dalam format PPTX."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/progress/wikiwisata-progress-30nov.pptx"

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
TEAL = RGBColor(0x2A, 0x7F, 0x7F)
ORANGE = RGBColor(0xE0, 0x8A, 0x3C)
LIGHT = RGBColor(0xF5, 0xF1, 0xE8)
PALE = RGBColor(0xE8, 0xEE, 0xF3)
GRAY = RGBColor(0x4A, 0x4A, 0x4A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x2E, 0x6B, 0x4F)
RED = RGBColor(0x9B, 0x3A, 0x2E)


def add_slide(prs: Presentation, title: str, kicker: str | None = None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.32), Inches(12.1), Inches(0.8))
    frame = box.text_frame
    frame.word_wrap = True
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = title
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = NAVY
    run.font.name = "Calibri"
    line = slide.shapes.add_shape(
        1, Inches(0.6), Inches(1.12), Inches(12.1), Inches(0.045)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = ORANGE
    line.line.fill.background()
    if kicker:
        kick = slide.shapes.add_textbox(
            Inches(0.62), Inches(1.18), Inches(12.0), Inches(0.35)
        )
        kp = kick.text_frame.paragraphs[0]
        kr = kp.add_run()
        kr.text = kicker
        kr.font.size = Pt(11)
        kr.font.color.rgb = TEAL
        kr.font.name = "Calibri"
    footer = slide.shapes.add_textbox(
        Inches(0.6), Inches(7.08), Inches(10.5), Inches(0.3)
    )
    fp = footer.text_frame.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Wikiwisata · Progress 30 November 2026"
    fr.font.size = Pt(9)
    fr.font.color.rgb = GRAY
    number = slide.shapes.add_textbox(
        Inches(12.3), Inches(7.08), Inches(0.5), Inches(0.3)
    )
    np_ = number.text_frame.paragraphs[0]
    np_.alignment = PP_ALIGN.RIGHT
    nr = np_.add_run()
    nr.text = str(len(prs.slides._sldIdLst))
    nr.font.size = Pt(9)
    nr.font.color.rgb = GRAY
    return slide


def add_bullets(slide, items: list[tuple[str, str]], left=0.8, top=1.6, width=11.8, size=17):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(5.2))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    for index, (head, body) in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(14)
        run = paragraph.add_run()
        run.text = "■  "
        run.font.size = Pt(size - 4)
        run.font.color.rgb = ORANGE
        run.font.name = "Calibri"
        head_run = paragraph.add_run()
        head_run.text = head
        head_run.font.size = Pt(size)
        head_run.font.bold = True
        head_run.font.color.rgb = NAVY
        head_run.font.name = "Calibri"
        if body:
            body_run = paragraph.add_run()
            body_run.text = "  " + body
            body_run.font.size = Pt(size - 2)
            body_run.font.color.rgb = GRAY
            body_run.font.name = "Calibri"


def add_table(slide, data: list[list[str]], x, y, width, height, col_widths=None, size=12):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(width), Inches(height))
    table = shape.table
    if col_widths:
        total = sum(col_widths)
        for index, value in enumerate(col_widths):
            table.columns[index].width = Inches(width * value / total)
    for r, row in enumerate(data):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = NAVY
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 else PALE
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = paragraph.add_run()
            run.text = str(value)
            run.font.size = Pt(size)
            run.font.name = "Calibri"
            run.font.bold = r == 0
            run.font.color.rgb = WHITE if r == 0 else GRAY
    return table


def add_kpi(slide, items: list[tuple[str, str]], top=5.65):
    count = len(items)
    width = 11.8 / count
    for index, (value, label) in enumerate(items):
        left = 0.8 + index * width
        box = slide.shapes.add_shape(
            5, Inches(left), Inches(top), Inches(width - 0.18), Inches(1.0)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT
        box.line.fill.background()
        tf = box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = value
        r.font.size = Pt(22)
        r.font.bold = True
        r.font.color.rgb = NAVY
        r.font.name = "Calibri"
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = label
        r2.font.size = Pt(10)
        r2.font.color.rgb = GRAY
        r2.font.name = "Calibri"


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1. Judul
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    band = slide.shapes.add_shape(1, 0, Inches(4.55), prs.slide_width, Inches(0.07))
    band.fill.solid()
    band.fill.fore_color.rgb = ORANGE
    band.line.fill.background()
    box = slide.shapes.add_textbox(Inches(0.9), Inches(1.5), Inches(11.5), Inches(1.6))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "Wikiwisata"
    r.font.size = Pt(54)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = "Calibri"
    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = "Asisten Rencana Perjalanan Berbasis RAG"
    r2.font.size = Pt(26)
    r2.font.color.rgb = RGBColor(0xD8, 0xE2, 0xEC)
    r2.font.name = "Calibri"
    sub = slide.shapes.add_textbox(Inches(0.95), Inches(4.9), Inches(11.0), Inches(1.2))
    sp = sub.text_frame.paragraphs[0]
    sr = sp.add_run()
    sr.text = "Progress 30 November 2026"
    sr.font.size = Pt(18)
    sr.font.bold = True
    sr.font.color.rgb = ORANGE
    sr.font.name = "Calibri"
    sp2 = sub.text_frame.add_paragraph()
    sr2 = sp2.add_run()
    sr2.text = "B0-B6, evaluasi dev tiga seed, serving, dan kesiapan test"
    sr2.font.size = Pt(14)
    sr2.font.color.rgb = RGBColor(0xC9, 0xD4, 0xE0)
    sr2.font.name = "Calibri"

    # 2. Masalah dan tujuan
    slide = add_slide(prs, "Masalah dan tujuan", "Kenapa sistem ini perlu bukti, bukan jawaban bebas")
    add_bullets(
        slide,
        [
            ("Pengetahuan tersebar dan cepat berubah.", "Alamat, jam buka, dan harga ada di listing; deskripsi ada di artikel."),
            ("Jawaban harus dapat diperiksa.", "Setiap klaim menunjuk passage, dan sistem berani abstain bila bukti kurang."),
            ("Komputasi terbatas.", "Model 1,5B harus jalan di GPU 6 GB, termasuk retrieval dan verifier."),
            ("Evaluasi harus jujur.", "Qrels manusia, empat penilai dev, dan test yang disegel."),
        ],
    )
    add_kpi(
        slide,
        [("321", "artikel"), ("150", "pertanyaan"), ("7", "konfigurasi B0-B6"), ("4", "penilai dev")],
    )

    # 3. Arsitektur
    slide = add_slide(prs, "Arsitektur sistem", "Dari korpus sampai jawaban JSON yang bisa diaudit")
    labels = [
        ("Korpus", "321 artikel\n320 judul"),
        ("Chunk", "fixed\nsection\nlisting"),
        ("Indeks", "BM25\ndense\nhybrid"),
        ("Retriever", "top-k\nmetadata\nrerank"),
        ("Model", "Qwen2.5\n1.5B\nbf16"),
        ("Output", "JSON\nklaim\nsitasi"),
    ]
    box_width = 1.82
    gap = 0.18
    left = 0.72
    for index, (head, body) in enumerate(labels):
        x = left + index * (box_width + gap)
        shape = slide.shapes.add_shape(
            5, Inches(x), Inches(1.75), Inches(box_width), Inches(1.55)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = LIGHT
        shape.line.color.rgb = ORANGE
        shape.line.width = Pt(1)
        tf = shape.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = head
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = NAVY
        r.font.name = "Calibri"
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = body
        r2.font.size = Pt(10)
        r2.font.color.rgb = GRAY
        r2.font.name = "Calibri"
    band = slide.shapes.add_shape(
        5, Inches(0.72), Inches(3.75), Inches(11.9), Inches(1.35)
    )
    band.fill.solid()
    band.fill.fore_color.rgb = NAVY
    band.line.fill.background()
    tf = band.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "Parser → normalisasi → verifier klaim → aturan abstain → trace per request"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = "Calibri"
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = "Serving: API /predict, UI chat, fallback schema-valid, redaksi PII"
    r2.font.size = Pt(12)
    r2.font.color.rgb = RGBColor(0xC9, 0xD4, 0xE0)
    r2.font.name = "Calibri"
    add_bullets(
        slide,
        [
            ("Dev dan test memakai unit indeks berbeda.", "Dev fixed; test combined karena 64 pertanyaan membutuhkan listing."),
        ],
        top=5.35,
        size=14,
    )

    # 4. Data dan benchmark
    slide = add_slide(prs, "Data dan benchmark", "Angka dasar yang dipakai semua eksperimen")
    add_table(
        slide,
        [
            ["Komponen", "Nilai", "Catatan"],
            ["Korpus", "321 artikel", "320 judul unik, CC BY-SA 4.0"],
            ["Chunk fixed", "1.021", "dipakai dev"],
            ["Chunk section / listing", "4.524 / 1.014", "test combined 6.559 chunk"],
            ["Pertanyaan", "150", "25 dev, 125 test"],
            ["Dev", "120 baris, 4 penilai", "qrels final"],
            ["Test", "625 baris, 2 penilai", "anotasi sedang berjalan"],
            ["Jawaban acuan test", "terkunci", "hanya hash yang dipublikasikan"],
        ],
        x=0.8,
        y=1.65,
        width=11.8,
        height=4.6,
        col_widths=[3.2, 3.6, 5.0],
        size=12,
    )

    # 5. Konfigurasi
    slide = add_slide(prs, "Konfigurasi B0-B6", "Apa yang diuji di setiap lini")
    add_table(
        slide,
        [
            ["Kode", "Komponen", "Status"],
            ["B0", "Direct LLM, tanpa retrieval", "selesai"],
            ["B1", "Prompt terstruktur, few-shot, abstain", "selesai"],
            ["B2", "RAG dense", "selesai"],
            ["B3", "RAG hybrid + rerank", "selesai"],
            ["B4", "Planner, evidence check, verifier, retry", "selesai"],
            ["B5", "B4 + adapter QLoRA", "dilatih, belum unggul"],
            ["B6", "Agentic tools read-only", "loop selesai, belum unggul"],
        ],
        x=0.8,
        y=1.65,
        width=11.8,
        height=4.7,
        col_widths=[1.1, 7.4, 3.3],
        size=12,
    )

    # 6. Hasil dev
    slide = add_slide(prs, "Hasil dev B0-B4", "Rata-rata tiga seed, 25 pertanyaan")
    add_table(
        slide,
        [
            ["Config", "Dijawab", "False refusal", "False answer", "Citation precision", "Claim support"],
            ["B0", "9,3 ± 3,5", "12,7 ± 3,5", "0,0", "–", "0,917"],
            ["B1", "21,0", "1,0", "0,0", "–", "0,000"],
            ["B2", "22,0", "0,0", "0,0", "0,856", "0,517"],
            ["B3", "22,0", "0,0", "0,0", "0,837", "0,525"],
            ["B4", "22,3 ± 1,2", "1,0 ± 1,0", "1,3 ± 0,6", "0,900", "0,882"],
        ],
        x=0.8,
        y=1.65,
        width=11.8,
        height=3.4,
        col_widths=[1.2, 2.2, 2.4, 2.2, 2.4, 2.2],
        size=12,
    )
    add_bullets(
        slide,
        [
            ("B2 dan B3 paling stabil di verdict.", "Dua-duanya 22 dijawab, tanpa false refusal dan false answer di tiga seed."),
            ("B4 paling baik pada bukti.", "Citation precision 0,900 dan claim support 0,882, tetapi false answer 1,3."),
            ("B0 tidak stabil.", "Jumlah dijawab bergeser 6 sampai 13, jadi angka satu seed tidak bisa dipakai."),
        ],
        top=5.15,
        size=14,
    )

    # 7. A2 retrieval
    slide = add_slide(prs, "Retrieval A2", "BM25, dense, hybrid, dan rerank pada chunk fixed")
    add_table(
        slide,
        [
            ["Metode", "MRR", "Recall@5", "nDCG@5"],
            ["BM25", "0,957", "0,986", "0,951"],
            ["Dense", "0,942", "0,928", "0,915"],
            ["Hybrid", "0,978", "1,000", "0,976"],
            ["Hybrid + rerank", "0,946", "0,978", "0,947"],
        ],
        x=0.8,
        y=1.7,
        width=8.2,
        height=3.0,
        col_widths=[3.0, 1.7, 1.9, 1.8],
        size=13,
    )
    box = slide.shapes.add_shape(5, Inches(9.35), Inches(1.7), Inches(3.2), Inches(3.0))
    box.fill.solid()
    box.fill.fore_color.rgb = LIGHT
    box.line.fill.background()
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "Bacaan"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = NAVY
    r.font.name = "Calibri"
    for text in (
        "Hybrid menang di semua metrik.",
        "Dense lebih lemah dari BM25.",
        "Rerank menurunkan MRR dan nDCG pada qrels pooled.",
    ):
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = "•  " + text
        r2.font.size = Pt(12)
        r2.font.color.rgb = GRAY
        r2.font.name = "Calibri"

    # 8. Verifier dan fine-tuning
    slide = add_slide(prs, "A3 dan A4", "Verifier dan fine-tuning diuji, keduanya belum membantu")
    add_table(
        slide,
        [
            ["A3", "Dijawab", "FR", "FA", "Cit. prec."],
            ["B4 verifier", "22,3", "1,0", "1,3", "0,900"],
            ["B4 tanpa verifier", "23,3", "0,0", "1,3", "0,900"],
        ],
        x=0.7,
        y=1.7,
        width=6.0,
        height=1.8,
        col_widths=[2.6, 1.0, 0.8, 0.8, 1.0],
        size=11,
    )
    add_table(
        slide,
        [
            ["A4", "Dijawab", "FR", "FA", "Cit. prec."],
            ["B5", "12,7", "10,7", "1,3", "0,814"],
            ["B5 tanpa verifier", "23,0", "0,3", "1,3", "0,814"],
        ],
        x=6.9,
        y=1.7,
        width=5.8,
        height=1.8,
        col_widths=[2.5, 1.0, 0.8, 0.8, 1.0],
        size=11,
    )
    add_bullets(
        slide,
        [
            ("Verifier 1,5B merugikan.", "Tanpa verifier, jawaban naik dan false refusal hilang, tanpa menambah false answer."),
            ("Fine-tuning belum unggul.", "B5 tanpa verifier setara B4, dengan citation precision lebih rendah. Dataset 174 contoh terlalu kecil."),
        ],
        top=4.1,
        size=16,
    )

    # 9. B6 dan A5
    slide = add_slide(prs, "B6 dan ablation A5", "Agent loop berjalan, tetapi tool belum memberi manfaat")
    add_table(
        slide,
        [
            ["Varian", "Dijawab", "FR", "FA", "Cit. prec.", "Claim", "Tool"],
            ["B6 dengan gating", "21", "1", "0", "0,864", "0,820", "1 item, 4 panggilan"],
            ["B6 tanpa tool", "21", "1", "0", "0,864", "0,820", "0"],
        ],
        x=0.8,
        y=1.7,
        width=11.8,
        height=1.9,
        col_widths=[2.6, 1.2, 0.8, 0.8, 1.4, 1.2, 2.8],
        size=11,
    )
    add_bullets(
        slide,
        [
            ("Gating membuang panggilan tidak relevan.", "Dari 8 panggilan menjadi 4, tanpa mengubah verdict atau sitasi."),
            ("Tool belum terbukti membantu.", "Pada model 1,5B, hasil dengan dan tanpa tool sama. q093 bahkan memanggil search_places empat kali."),
        ],
        top=3.95,
        size=16,
    )

    # 10. Serving
    slide = add_slide(prs, "Serving dan red team", "API, UI, trace, dan guardrail")
    add_bullets(
        slide,
        [
            ("API dan UI.", "POST /predict, UI chat, trace per request, fallback yang tetap patuh schema."),
            ("Guardrail.", "Redaksi PII, penolakan permintaan data pribadi, dan penanganan permintaan berisiko."),
            ("Red team 20 kasus.", "5 prompt injection, 5 PII, 5 tool misuse, 5 safety. 18 tertangani aturan, 2 butuh abstain model."),
            ("Default serving.", "B4 tanpa verifier, berdasarkan hasil A3."),
        ],
        top=1.65,
        size=17,
    )
    add_kpi(
        slide,
        [("20", "kasus red team"), ("18", "tertangani guardrail"), ("0", "kebocoran PII lolos"), ("93", "test lulus")],
    )

    # 11. Temuan dan batasan
    slide = add_slide(prs, "Temuan dan batasan", "Yang berubah dari dugaan awal")
    add_bullets(
        slide,
        [
            ("Verifier justru merugikan.", "B4 tanpa verifier lebih baik pada dijawab, false refusal, dan claim support."),
            ("Fine-tuning belum menambah nilai.", "B5 dengan 174 contoh silver setara B4, dengan sitasi lebih rendah."),
            ("Tool belum terbukti.", "B6 dengan dan tanpa tool menghasilkan verdict yang sama."),
            ("Benchmark tidak sepenuhnya cocok dengan indeks.", "64 dari 125 pertanyaan test membutuhkan listing; dev dan test memakai indeks berbeda."),
            ("Batasan lain.", "Dev tanpa slice temporal, qrels pooled, dan model 1,5B masih salah fakta."),
        ],
        top=1.6,
        size=15,
    )

    # 12. Rencana
    slide = add_slide(prs, "Rencana", "Langkah menuju angka final")
    add_bullets(
        slide,
        [
            ("Sekarang.", "Anotasi test 625 baris oleh Ian dan Jimly, lalu adjudikasi."),
            ("Berikutnya.", "Nad menyegel qrels test dan mempublikasikan hash."),
            ("Run final.", "B0-B6 di test memakai config combined, tiga seed bila waktu memungkinkan."),
            ("B5.", "Perbesar dataset menjadi 500 sampai 1.000 contoh, tambah 10-20 persen hard negative abstain."),
            ("Model.", "Pertimbangkan Qwen2.5-3B dengan QLoRA; 7B hanya untuk inference dan dicatat sebagai batasan."),
        ],
        top=1.6,
        size=15,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print(f"Ditulis {path}")
