# Uji statistik retry B4

Perbandingan B4 dengan retry jawaban (`answer_retry: true`) melawan B4 tanpa retry pada test 125, seed 13, 14, dan 15.

Metode: paired bootstrap 10.000 resampel atas indikator false refusal per soal, `stats_tests.paired_bootstrap`. Baseline adalah varian tanpa retry, treatment adalah retry. Selisih positif berarti tanpa retry punya lebih banyak false refusal, jadi retry lebih baik.

| Seed | FR tanpa retry | FR retry | Selisih (FR/soal) | CI 95% | p-value |
|---|---|---|---|---|---|
| 13 | 5 (4,00%) | 5 (4,00%) | 0,0000 | [-0,0320, 0,0320] | 1,0000 |
| 14 | 12 (9,60%) | 6 (4,80%) | 0,0480 | [0,0160, 0,0880] | 0,0050 |
| 15 | 9 (7,20%) | 3 (2,40%) | 0,0480 | [0,0160, 0,0880] | 0,0048 |
| Gabungan 375 pasangan soal-seed | 26 | 14 | 0,0320 | [0,0133, 0,0533] | 0,0010 |

Gabungan setara 4,00 false refusal lebih sedikit per 125 soal dengan retry.

Catatan:

- Seed 14 dan 15 masing-masing signifikan. Seed 13 tidak ada perbedaan.
- Angka gabungan adalah ringkasan indikatif, karena soal yang sama pada seed berbeda tidak sepenuhnya independen. Hasil per seed adalah bukti utama.
- Arah efek konsisten: retry tidak pernah menambah false refusal di ketiga seed.
- False answer tetap 2 pada semua run, jadi pengurangan false refusal tidak dibayar dengan jawaban salah baru.

Run yang dipakai:

- Seed 13: retry `B4-test-13-20261206T105320Z`, tanpa retry `B4-test-13-20261205T191330Z`.
- Seed 14: retry `B4-test-14-20261206T133425Z`, tanpa retry `B4N-test-14-20261206T193255Z`.
- Seed 15: retry `B4-test-15-20261206T151429Z`, tanpa retry `B4N-test-15-20261206T204756Z`.