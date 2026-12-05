# Bukti Nad

- `annotation_guidelines.md` — belum ditulis; sementara mengacu ke
  `data/benchmark/ANNOTATION_GUIDE.md`.
- `kappa_per_slice.csv` — Cohen's kappa enam pasangan penilai per slice.
- `multirater_agreement_per_slice.csv` — Fleiss' kappa empat penilai.
- `disagreements_for_adjudication.csv` — 46 perbedaan dan keputusan finalnya.
- `metrics_bm25-fixed.csv` — metrik retrieval per slice (baseline BM25).
- `per_question_bm25-fixed.csv` — metrik per pertanyaan dan peringkat relevan.
- `error_analysis_bm25-fixed.md` — kegagalan dan passage yang terlewat.
- `meta_bm25-fixed.json` — sumber, kedalaman retrieval, dan jumlah pertanyaan.
- `slice_results_table.md` — tabel B0-B4 per slice, dari `answer_metrics.json`.
- `metrics_dev_b0_b4.csv` — seluruh angka B0-B4 dalam format panjang.
- `stats_dev_bootstrap.csv` — paired bootstrap antar config per metrik.
- `review_partial_relevance.md` — keputusan suara terbanyak untuk enam
  pertanyaan dev tanpa label 2; tidak ada label yang berubah.
- `error_analysis_report.md` — kesalahan spesifik B0-B4 dan batasan metrik.
- `test_set_audit.md` — kelayakan test 125: 64 soal listing tidak cocok
  dengan indeks `fixed`, 14 multi_hop satu chunk, 17 temporal bukan konflik.
- `qrels_audit.md` — audit qrels test pasca-adjudikasi (239 beda label, 36
  penghalang segel, 13 bukti acuan, 25 gap belum terverifikasi).
- `qrels_review_13_25.md` — review 13 bukti acuan terverifikasi, keputusan
  per soal untuk 25 gap, dan catatan eksekusi/segelen 5 Desember 2026.
- `metrics_bm25-test-sealed.csv` — metrik retrieval test pertama terhadap
  qrels tersegel, per slice termasuk `temporal_conflict`.

Semua angka harus bisa dihitung ulang dari qrels dan output mentah.
Perintah retrieval: `PYTHONPATH=src python scripts/eval_retrieval.py --method bm25 --chunks data/chunks_fixed.jsonl`.
Perintah laporan jawaban: `PYTHONPATH=src python scripts/report_dev_runs.py --runs artifacts/ian/runs --out-dir artifacts/nad`.
