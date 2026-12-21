# Hasil evaluasi canonical Wikiwisata

Seri selesai pada **21 Desember 2026 pukul 06.35 WIB** dengan **27/27 run terverifikasi**. B0–B5, A3 tanpa verifier, A6 fixed, dan A7 dengan konteks 2K masing-masing diuji pada 125 soal yang sama dengan seed 13, 14, dan 15. Totalnya **3.375 keluaran**. A4 memakai perbandingan B4 dan B5.

Benchmark dilaporkan sebagai evaluasi publik retrospektif karena qrels pernah tersedia di repositori publik. Akurasi keputusan mengukur apakah sistem menjawab soal yang bisa dijawab atau menahan jawaban saat bukti kurang. Recall bukti mengukur bagian dari bukti acuan yang ditemukan. Presisi ID sitasi mengukur kecocokan ID dengan daftar sumber relevan. Kebenaran isi dan dukungan setiap klaim memerlukan penilaian terpisah.

## Ringkasan tiga seed

Angka menunjukkan rata-rata ± simpangan baku antarseed. Untuk persentase, simpangan baku dinyatakan dalam poin persentase.

| Konfigurasi | Soal dijawab (dari 125) | Akurasi keputusan | Recall bukti | Presisi ID sitasi |
|---|---:|---:|---:|---:|
| B0 | 110,33 ± 1,53 | 88,27% ± 1,22 | 0,00% ± 0,00 | — |
| B1 | 81,00 ± 2,00 | 66,40% ± 1,60 | 0,00% ± 0,00 | — |
| B2 | 74,33 ± 1,15 | 61,07% ± 0,92 | 25,14% ± 0,00 | 73,93% ± 0,29 |
| B3 | 71,00 ± 0,00 | 58,40% ± 0,00 | 26,54% ± 0,00 | 71,37% ± 1,04 |
| B4 | 53,67 ± 1,53 | 44,53% ± 1,22 | 27,87% ± 0,36 | 52,39% ± 0,50 |
| B5 | 43,67 ± 4,93 | 37,60% ± 3,49 | 28,01% ± 0,24 | 62,68% ± 3,69 |
| A3 | 63,00 ± 1,73 | 52,00% ± 1,39 | 27,87% ± 0,36 | 68,86% ± 0,74 |
| A6 | 53,00 ± 1,00 | 44,00% ± 0,80 | 26,54% ± 0,00 | 60,32% ± 1,54 |
| A7 | 54,33 ± 1,53 | 45,60% ± 1,39 | 27,17% ± 0,12 | 55,04% ± 2,43 |

Pada perbandingan A4, presisi ID sitasi B5 naik dari **52,39%** pada B4 menjadi **62,68%**, sementara jumlah soal yang dijawab turun dari **53,67** menjadi **43,67** per 125 soal. Dampak QLoRA pada kebenaran isi belum dinilai secara independen.

## Skor per run

| Arm | Seed | Item | Status | Answered | False refusal | False answer | Recall bukti | Precision ID sitasi |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| B0 | 13 | 125/125 | SCORED | 109 | 8 | 4 | 0.0 | — |
| B0 | 14 | 125/125 | SCORED | 112 | 7 | 4 | 0.0 | — |
| B0 | 15 | 125/125 | SCORED | 110 | 11 | 4 | 0.0 | — |
| B1 | 13 | 125/125 | SCORED | 83 | 37 | 3 | 0.0 | — |
| B1 | 14 | 125/125 | SCORED | 81 | 39 | 3 | 0.0 | — |
| B1 | 15 | 125/125 | SCORED | 79 | 41 | 3 | 0.0 | — |
| B2 | 13 | 125/125 | SCORED | 75 | 45 | 3 | 0.2514 | 0.7359 |
| B2 | 14 | 125/125 | SCORED | 73 | 47 | 3 | 0.2514 | 0.741 |
| B2 | 15 | 125/125 | SCORED | 75 | 45 | 3 | 0.2514 | 0.741 |
| B3 | 13 | 125/125 | SCORED | 71 | 49 | 3 | 0.2654 | 0.7083 |
| B3 | 14 | 125/125 | SCORED | 71 | 49 | 3 | 0.2654 | 0.7256 |
| B3 | 15 | 125/125 | SCORED | 71 | 49 | 3 | 0.2654 | 0.7071 |
| B4 | 13 | 125/125 | SCORED | 55 | 64 | 3 | 0.2766 | 0.5251 |
| B4 | 14 | 125/125 | SCORED | 52 | 67 | 3 | 0.2829 | 0.5282 |
| B4 | 15 | 125/125 | SCORED | 54 | 65 | 3 | 0.2766 | 0.5185 |
| B5 | 13 | 125/125 | SCORED | 46 | 73 | 2 | 0.2829 | 0.6127 |
| B5 | 14 | 125/125 | SCORED | 47 | 73 | 3 | 0.2787 | 0.5991 |
| B5 | 15 | 125/125 | SCORED | 38 | 81 | 2 | 0.2787 | 0.6687 |
| A3 | 13 | 125/125 | SCORED | 64 | 56 | 3 | 0.2766 | 0.6803 |
| A3 | 14 | 125/125 | SCORED | 64 | 55 | 3 | 0.2829 | 0.6912 |
| A3 | 15 | 125/125 | SCORED | 61 | 58 | 3 | 0.2766 | 0.6944 |
| A6 | 13 | 125/125 | SCORED | 53 | 67 | 3 | 0.2654 | 0.5876 |
| A6 | 14 | 125/125 | SCORED | 54 | 66 | 3 | 0.2654 | 0.6183 |
| A6 | 15 | 125/125 | SCORED | 52 | 68 | 3 | 0.2654 | 0.6038 |
| A7 | 13 | 125/125 | SCORED | 56 | 64 | 3 | 0.2703 | 0.5588 |
| A7 | 14 | 125/125 | SCORED | 53 | 67 | 3 | 0.2724 | 0.5231 |
| A7 | 15 | 125/125 | SCORED | 54 | 65 | 2 | 0.2724 | 0.5694 |

## B6/A5 pada dev

Uji selesai pada **21 Desember 2026 pukul 07.09 WIB**. B6 mengaktifkan alat bantu dan A5 mematikannya. Keduanya memakai QLoRA B5 sebagai parent sementara, seed 13, dan 25 soal dev yang sama (22 dengan jawaban acuan dan tiga kontrol tanpa bukti). Uji ini berada di luar seri canonical tiga seed.

| Metrik | B6 · tools aktif | A5 · tools mati |
|---|---:|---:|
| Soal dengan keputusan menjawab | 20/22 | 20/22 |
| Jawaban inti benar dengan keputusan menjawab | 19/22 | 19/22 |
| Kontrol dengan keputusan menahan jawaban yang tepat | 3/3 | 3/3 |
| Panggilan tool | 4 | 0 |

Empat pencarian B6 untuk Atapuerca mengembalikan nol hasil. Audit awal oleh AI menemukan jumlah jawaban inti benar yang sama pada kedua konfigurasi. Penilaian manusia, pengesahan parent B6, dan uji tugas kurs masih terbuka.
