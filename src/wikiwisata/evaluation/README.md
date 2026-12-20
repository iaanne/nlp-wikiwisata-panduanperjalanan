# Evaluation

Pemilik: Nad.

## Status

- `metrics.py`: recall@k, precision@k, MRR, nDCG@k (gain 2^rel - 1).
- `retrieval_eval.py`: memuat qrels, peringkat hasil, qrels pooled, agregat per slice, tabel CSV, dan analisis kesalahan.
- `answer_metrics.py`: evidence recall, must-recall, citation precision dan recall, claim support, empat kotak verdict per slice, precision/recall abstain, serta kecocokan verdict temporal.
- `stats_tests.py`: rata-rata, simpangan baku, dan paired bootstrap untuk membandingkan dua run pada pertanyaan yang sama.
- `kappa.py`: Cohen's kappa per slice (dihitung di `artifacts/nad/kappa_per_slice.csv`).
- `claim_labels.py`: precision, recall, dan F1 status `supported` verifier terhadap label klaim manusia, mode ketat dan longgar.

Definisi tambahan:

- `abstain_precision` = benar abstain / (benar abstain + false refusal). Seberapa sering keputusan abstain tepat.
- `abstain_recall` v2 = abstain tepat / seluruh soal unanswerable, termasuk parse gagal.
- `temporal_verdict_accuracy` = proporsi keputusan jawab/abstain yang cocok pada slice temporal. Bukan akurasi fakta.
- Schema v2: `answerable_answered` menggantikan proxy `correct_answer`. `correct_answer`, `answer_correctness`, `temporal_accuracy`, `temporal_correctness` null tanpa penilaian isi independen. Parse gagal/invalid verdict dihitung terpisah dari FR/FA.
- `claim_support_rate` adalah status supported dari sistem; `citation_precision` hanya relevansi ID passage menurut pooled qrels. Keduanya bukan correctness atau groundedness independen.
- Ringkasan verdict memakai seluruh item sebagai penyebut untuk `verdict_accuracy`; nilai null bukan nol.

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
  --output artifacts/ian/runs/<run_id>/answer_metrics.v2.json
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


Koreksi artefak historis memakai `scripts/rescore_answer_metrics.py`, dengan pemeriksaan hash split, anggota/urutan output dan reproduksi metrik evidence. File lama dipertahankan. `scripts/report_dev_runs.py` dan `seed_variance.py` memilih sidecar v2 bila tersedia. Penilaian jawaban parsial, salah dan hallucination memerlukan protokol serta acuan independen; evaluator tidak mengarang label tersebut. Laporan dampak: `artifacts/ian/eval/qwen3_dev_metric_audit.md`.


`decision_provenance.py` memisahkan verdict eksplisit dalam JSON lengkap tahap jawaban/repair, normalisasi, forced/postprocessing dan fallback sistem. Kategori unknown dipertahankan bila bukti tidak cukup. Ini metadata asal keputusan, bukan anotasi correctness/attack success, dan tidak mengganti 123 sidecar v2 historis. Token/latensi legacy adaptive dapat tidak mencakup retry dibuang; field baru `generation_totals_all_attempts` berisi total semua generasi yang dicatat, bukan wall latency request.


Evaluator `claim_labels` kini menolak ID duplikat/asing, label dan metadata tidak valid. Label penilai tidak boleh mengganti status verifier, slice atau bobot metadata. Laporkan `coverage` bersama skor; jalankan tiap penilai terpisah, jangan pool klaim duplikat. Lihat `data/benchmark/a3_claim_guide.md`. Tidak ada label manusia yang dibuat otomatis dan dukungan klaim bukan factual correctness jawaban.
