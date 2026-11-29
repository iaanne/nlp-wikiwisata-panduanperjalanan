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
- `slice_results_table.md` — tabel hasil per slice untuk laporan.
- `review_partial_relevance.md` — kutipan passage untuk enam pertanyaan dev
  tanpa label 2, bahan keputusan tim. Tidak mengubah qrels.
- `error_analysis_report.md` — belum ditulis; menunggu output B2/B3.

Semua angka harus bisa dihitung ulang dari qrels dan output mentah.
Perintah: `PYTHONPATH=src python scripts/eval_retrieval.py --method bm25 --chunks data/chunks_fixed.jsonl`.
