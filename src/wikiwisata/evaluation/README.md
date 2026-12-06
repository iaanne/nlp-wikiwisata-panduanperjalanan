# Evaluation

Pemilik: Nad.

## Status

- `metrics.py`: recall@k, precision@k, MRR, nDCG@k (gain 2^rel - 1).
- `retrieval_eval.py`: memuat qrels, peringkat hasil, qrels pooled, agregat per slice, tabel CSV, dan analisis kesalahan.
- `answer_metrics.py`: evidence recall, must-recall, citation precision dan recall, claim support, empat kotak verdict per slice, precision/recall abstain, serta akurasi temporal.
- `stats_tests.py`: rata-rata, simpangan baku, dan paired bootstrap untuk membandingkan dua run pada pertanyaan yang sama.
- `kappa.py`: Cohen's kappa per slice (dihitung di `artifacts/nad/kappa_per_slice.csv`).

Definisi tambahan:

- `abstain_precision` = benar abstain / (benar abstain + false refusal). Seberapa sering keputusan abstain tepat.
- `abstain_recall` = benar abstain / (benar abstain + false answer). Seberapa banyak soal tak terjawab yang berhasil ditolak.
- `temporal_accuracy` = proporsi hasil benar (jawaban benar atau abstain benar) pada slice `temporal_conflict`.

Semua metrik harus bisa dihitung ulang dari qrels dan output mentah
`artifacts/ian/runs/<run_id>/outputs.jsonl`.

## Menjalankan evaluasi retrieval

Dari folder proyek:

```bash
PYTHONPATH=src python scripts/eval_retrieval.py \
  --method bm25 --chunks data/chunks_fixed.jsonl --top 10 --k 5 10 \
  --tag bm25-fixed
```

Atau menilai run yang sudah ada:

```bash
PYTHONPATH=src python scripts/eval_retrieval.py \
  --run artifacts/ian/runs/<run_id>/outputs.jsonl --tag b2-dev
```

Keluaran di `artifacts/nad/`: `metrics_<tag>.csv`, `per_question_<tag>.csv`,
`error_analysis_<tag>.md`, dan `meta_<tag>.json`.

## Menjalankan evaluasi jawaban

```bash
PYTHONPATH=src python -m wikiwisata.evaluation.answer_metrics \
  --run artifacts/ian/runs/<run_id> \
  --qrels data/benchmark/qrels_dev.jsonl \
  --questions data/benchmark/questions_dev.jsonl \
  --output artifacts/ian/runs/<run_id>/answer_metrics.json
```

## Aturan penilaian

- Qrels bergradasi 0-2 dan bersifat *pooled*: hanya 120 pasangan yang dinilai
  anotator. Chunk di luar pool dianggap relevan 0, sehingga recall@k cenderung
  optimistis dan tidak boleh dibandingkan dengan benchmark yang qrels-nya lengkap.
- Pertanyaan tanpa passage relevan (`no_evidence`) tidak dihitung dalam metrik
  retrieval; perilakunya dinilai lewat metrik abstain.
- `precision@k` selalu dibagi `k`, sesuai definisi trec_eval.
- Perbandingan dua run memakai pertanyaan yang sama dan urutan yang sama;
  gunakan `stats_tests.compare_runs` lalu laporkan selisih, CI 95%, dan p-value.
