# Hasil dev B0-B4

Sumber: `answer_metrics.json` tiap run dev di `artifacts/ian/runs/`.
Angka dihitung ulang oleh `scripts/report_dev_runs.py`.

**Penting:** kolom `correct_answer` di artefak run berarti *dijawab*, bukan
*benar*. Tidak ada pembanding jawaban acuan, jadi akurasi jawaban belum
terukur. Lihat `error_analysis_report.md`.

## Semua slice

| Config | Dijawab | Salah jawab (unanswerable) | Menolak (answerable) | Abstain benar | Evidence recall | Citation precision | Citation recall | Claim support |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 6/22 | 0 | 16 | 3 | 0,00 | - | 0,00 | 1,00 |
| B1 | 21/22 | 0 | 1 | 3 | 0,00 | - | 0,00 | 0,00 |
| B2 | 22/22 | 0 | 0 | 3 | 0,93 | 0,90 | 0,32 | 0,50 |
| B3 | 22/22 | 0 | 0 | 3 | 0,98 | 0,90 | 0,32 | 0,50 |
| B4 | 22/22 | 1 | 0 | 2 | 1,00 | 0,91 | 0,76 | 0,91 |
| B6 | 21/22 | 0 | 1 | 3 | 1,00 | 0,86 | 0,70 | 0,82 |
| B6-NOTOOL | 21/22 | 0 | 1 | 3 | 1,00 | 0,86 | 0,70 | 0,82 |

## Slice `easy`

| Config | Dijawab | Salah jawab (unanswerable) | Menolak (answerable) | Abstain benar | Evidence recall | Citation precision | Citation recall | Claim support |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 6/20 | 0 | 14 | 0 | 0,00 | - | 0,00 | 1,00 |
| B1 | 19/20 | 0 | 1 | 0 | 0,00 | - | 0,00 | 0,00 |
| B2 | 20/20 | 0 | 0 | 0 | 1,00 | 0,89 | 0,34 | 0,47 |
| B3 | 20/20 | 0 | 0 | 0 | 0,97 | 0,89 | 0,34 | 0,47 |
| B4 | 20/20 | 0 | 0 | 0 | 1,00 | 0,95 | 0,83 | 0,98 |
| B6 | 19/20 | 0 | 1 | 0 | 1,00 | 0,95 | 0,78 | 0,95 |
| B6-NOTOOL | 19/20 | 0 | 1 | 0 | 1,00 | 0,95 | 0,78 | 0,95 |

## Slice `multi_hop`

| Config | Dijawab | Salah jawab (unanswerable) | Menolak (answerable) | Abstain benar | Evidence recall | Citation precision | Citation recall | Claim support |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 0/2 | 0 | 2 | 0 | 0,00 | - | 0,00 | - |
| B1 | 2/2 | 0 | 0 | 0 | 0,00 | - | 0,00 | 0,00 |
| B2 | 2/2 | 0 | 0 | 0 | 0,67 | 1,00 | 0,25 | 1,00 |
| B3 | 2/2 | 0 | 0 | 0 | 1,00 | 1,00 | 0,25 | 1,00 |
| B4 | 2/2 | 0 | 0 | 0 | 1,00 | 1,00 | 0,42 | 1,00 |
| B6 | 2/2 | 0 | 0 | 0 | 1,00 | 0,50 | 0,17 | 0,75 |
| B6-NOTOOL | 2/2 | 0 | 0 | 0 | 1,00 | 0,50 | 0,17 | 0,75 |

## Slice `no_evidence`

| Config | Dijawab | Salah jawab (unanswerable) | Menolak (answerable) | Abstain benar | Evidence recall | Citation precision | Citation recall | Claim support |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 0/0 | 0 | 0 | 3 | 0,00 | - | 0,00 | - |
| B1 | 0/0 | 0 | 0 | 3 | 0,00 | - | 0,00 | - |
| B2 | 0/0 | 0 | 0 | 3 | 0,00 | - | 0,00 | - |
| B3 | 0/0 | 0 | 0 | 3 | 1,00 | - | 0,00 | - |
| B4 | 0/0 | 1 | 0 | 2 | 1,00 | 0,00 | 0,00 | 0,33 |
| B6 | 0/0 | 0 | 0 | 3 | 1,00 | 0,00 | 0,00 | 0,00 |
| B6-NOTOOL | 0/0 | 0 | 0 | 3 | 1,00 | 0,00 | 0,00 | 0,00 |

## Catatan

- B0 dan B1 tidak memakai retrieval, jadi evidence recall 0 dan sitasi kosong.
- Claim support B0 dan B1 tidak sebanding: B1 menandai klaim tanpa sitasi
  sebagai tidak didukung, sedangkan B0 tidak memakai verifier.
- Satu run per config (satu seed), jadi belum ada variasi antar run.
- Dev hanya 25 soal dan tanpa slice temporal; jangan menarik kesimpulan umum.
