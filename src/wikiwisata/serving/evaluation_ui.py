"""Ringkasan evaluasi yang ditampilkan pada demo Wikiwisata."""

import json
from html import escape
from pathlib import Path
from statistics import mean

RAGAS_REPORT = Path(__file__).resolve().parents[3] / "artifacts/ian/eval/ragas_faithfulness.json"


def _render_ragas_section(path: Path) -> str:
    if path.is_file():
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            report = {}
    else:
        report = {}
    if not isinstance(report, dict) or report.get("metric") != "ragas_faithfulness":
        report = {}

    runs = report.get("runs", [])
    rows = [
        f'<tr><th scope="row">{config}</th><td>—</td>'
        '<td>N/A · tanpa retrieval</td><td>—</td></tr>'
        for config in ("B0", "B1")
    ]
    for config in ("B2", "B3", "B4", "B5", "B6"):
        matching = [run for run in runs if run["config"] == config]
        if not matching:
            rows.append(
                f'<tr><th scope="row">{config}</th><td>—</td>'
                '<td>Belum dinilai</td><td>—</td></tr>'
            )
            continue
        for split in sorted({run["split"] for run in matching}):
            group = [run for run in matching if run["split"] == split]
            values = [
                case["score"] for run in group for case in run["cases"] if case["score"] is not None
            ]
            score = f"{mean(values):.1%}".replace(".", ",") if values else "Belum ada skor"
            seeds = ", ".join(str(value) for value in sorted({int(run["seed"]) for run in group}))
            scope = f"{escape(split)} · seed {seeds}"
            chosen = sum(int(run["selected"]) for run in group)
            rows.append(
                f'<tr><th scope="row">{config}</th><td>{scope}</td>'
                f'<td>{score}</td><td>{len(values)} / {chosen}</td></tr>'
            )
    judge = ""
    if report:
        judge = (
            f'<p class="context">Penilai lokal {escape(str(report["judge"]))} '
            f'· RAGAS {escape(str(report["ragas_version"]))}.</p>'
        )
    sampling = ""
    if report.get("sampling") == "paired_by_split_and_seed":
        sampling = (
            '<p class="context">Hasil pilot dari subset soal. Dalam split dan seed yang sama, '
            'konfigurasi dinilai pada soal yang sama. Hasil B6 dev dibaca terpisah dari test.</p>'
        )
    return f"""<section aria-labelledby="ragas-faithfulness">
      <h2 id="ragas-faithfulness">RAGAS faithfulness per konfigurasi</h2>
      <p>Rata-rata dukungan klaim oleh passage yang diambil sistem, dihitung dari jawaban arsip
        yang berstatus menjawab dan memiliki konteks.</p>
      <div class="table-scroll">
        <table>
          <thead><tr><th scope="col">Konfigurasi</th><th scope="col">Cakupan</th>
            <th scope="col">Faithfulness</th><th scope="col">Dinilai / dipilih</th></tr></thead>
          <tbody>{''.join(rows)}</tbody>
        </table>
      </div>
      {sampling}
      {judge}
    </section>"""


def render_evaluation_html(ragas_report: Path = RAGAS_REPORT) -> str:
    """Tampilkan metrik evaluasi Wikiwisata dan ringkasan RAGAS yang tersedia."""
    page = """<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Evaluasi Wikiwisata</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; background: #f7f4eb; color: #25291e; font: 16px/1.6 system-ui, sans-serif; }
    header { background: #4d5b37; color: white; padding: 14px max(22px, calc((100% - 880px) / 2)); }
    header a { color: white; font-weight: 650; }
    main { max-width: 924px; margin: 0 auto; padding: 24px 22px 48px; }
    h1, h2, p { margin: 0 0 10px; }
    h1 { font-size: clamp(1.75rem, 5vw, 2.55rem); line-height: 1.2; }
    h2 { font-size: 1.2rem; }
    section { background: #fffefa; border: 1px solid #ddd9ca; border-radius: 14px; padding: 20px; margin: 18px 0; }
    a { color: #405124; }
    .context { color: #4e5346; font-size: 0.92rem; }
    .table-scroll { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; margin: 8px 0; font-variant-numeric: tabular-nums; }
    th, td { padding: 8px 12px; border-bottom: 1px solid #ece8dc; text-align: left; }
    thead { background: #eeeee4; }
    tbody tr:last-child > * { border-bottom: 0; }
    td { white-space: nowrap; }
    ul { margin: 0 0 10px; padding-left: 22px; }
  </style>
</head>
<body>
  <header><a href="/">← Kembali ke chat Wikiwisata</a></header>
  <main>
    <h1>Evaluasi Wikiwisata</h1>
    <p class="context">Ringkasan hasil per 21 Desember 2026</p>
    <section aria-labelledby="ranking">
      <h2 id="ranking">Retrieval dan reranking</h2>
      <p class="context">A2 · Test retrospektif, 119 soal dengan setidaknya satu sumber relevan.</p>
      <div class="table-scroll" tabindex="0" role="region" aria-label="Tabel metrik retrieval">
        <table>
          <thead><tr><th scope="col">Metode</th><th scope="col">Recall@5</th>
            <th scope="col">Recall@10</th><th scope="col">nDCG@10</th>
            <th scope="col">MRR@10</th></tr></thead>
          <tbody>
            <tr><th scope="row">Dense retrieval</th><td>0,2514</td><td>0,2689</td><td>0,2883</td><td>0,4651</td></tr>
            <tr><th scope="row">BM25</th><td>0,1863</td><td>0,2241</td><td>0,1797</td><td>0,2768</td></tr>
            <tr><th scope="row">Hybrid retrieval</th><td>0,2556</td><td>0,2689</td><td>0,2795</td><td>0,4471</td></tr>
            <tr><th scope="row">Hybrid + reranking</th><td>0,2654</td><td>0,2801</td><td>0,3042</td><td>0,4818</td></tr>
          </tbody>
        </table>
      </div>
      <p class="context">Recall mengukur bukti yang ditemukan. nDCG menilai urutan sumber sesuai tingkat relevansinya.
        MRR menilai posisi sumber relevan pertama. Skor ini berasal dari run A2 sebelum integrasi Qdrant.</p>
    </section>

    <section aria-labelledby="metadata">
      <h2 id="metadata">Metadata filtering</h2>
      <p>Filter B3 memakai metadata kota atau kategori yang tersedia. Tes fungsi pada indeks fixed
        mengembalikan <strong>5/5</strong> hasil sesuai untuk Yogyakarta dan <strong>5/5</strong> untuk Bandung.
        Kontrol dengan kategori tak tersedia mengembalikan <strong>0 hasil</strong>.</p>
      <p class="context">Field kota dan kategori tersedia pada 0 dari 125 soal test canonical.
        Indeks fixed berisi satu kategori, destination. Pengaruh filter terhadap Recall, nDCG, dan MRR
        belum diukur terpisah.</p>
    </section>

    <section aria-labelledby="annotation">
      <h2 id="annotation">Human annotation dan adjudication</h2>
      <ul>
        <li><strong>Human annotation.</strong> Empat penilai memberi label pada 120 pasangan soal dan passage di dev.
          Fleiss’ κ per jenis soal: easy <strong>0,4994</strong>, multi-hop <strong>0,2657</strong>,
          dan no-evidence <strong>0,2747</strong>.</li>
        <li><strong>Adjudication.</strong> Ada 330 catatan keputusan, terdiri dari 46 dev dan 284 test.
          Keputusan test terakhir untuk 253 pasangan cocok dengan acuan 625 label final.
          Arsip mentah penilai test kedua belum ditemukan, sehingga agreement test belum terverifikasi.</li>
        <li><strong>Faithfulness A3 dev.</strong> Dua set label mencakup semua 59 klaim.
          Keduanya sepakat pada 55/59 klaim (93,2%, Cohen’s κ 0,8451).
          Ian menilai 41 klaim didukung penuh dan Jim 43; adjudikasi 4 perbedaan telah selesai
          (hasil final: 42 didukung penuh, 4 didukung sebagian, 13 tidak didukung).</li>
      </ul>
      <p class="context"><a href="https://github.com/iaanne/nlp-wikiwisata-panduanperjalanan/tree/main/artifacts/nad">Artefak anotasi</a></p>
    </section>

    <!-- RAGAS_FAITHFULNESS -->

    <section aria-labelledby="repeatability">
      <h2 id="repeatability">Repeatability</h2>
      <p><strong>27/27 run</strong> terverifikasi. Sembilan konfigurasi × tiga seed (13, 14, 15) ×
        125 soal menghasilkan <strong>3.375 keluaran</strong>.</p>
      <p class="context">Recall bukti untuk B2 <strong>25,14% ± 0,00</strong>, B3 <strong>26,54% ± 0,00</strong>,
        B4 <strong>27,87% ± 0,36</strong>, dan B5 <strong>28,01% ± 0,24</strong>.
        Angka setelah ± adalah simpangan baku antarseed dalam poin persentase.</p>
      <p class="context"><a href="https://github.com/iaanne/nlp-wikiwisata-panduanperjalanan/blob/main/docs/CANONICAL_RESULTS.md">Skor sembilan konfigurasi dan 27 run</a></p>
    </section>
  </main>
</body>
</html>
"""
    return page.replace("<!-- RAGAS_FAITHFULNESS -->", _render_ragas_section(ragas_report))
