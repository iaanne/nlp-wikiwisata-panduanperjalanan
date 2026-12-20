# ADR 0006: Tutup B5 sebagai hasil negatif

Status: accepted
Tanggal: 2026-12-10
Pemilik: Ian

## Konteks

B5 adalah B4 ditambah adapter LoRA/QLoRA pada Qwen2.5-1.5B. Tiga versi dataset
sudah diuji:

| Versi | Data latih | Hasil test 125, tiga seed |
|---|---|---|
| v1 | 174 contoh, satu passage per prompt | Hanya diuji di dev, setara B4 (21,7 lawan 22,0) |
| v2 | 300 contoh, 5 passage, 50 persen abstain | 77,0 jawaban benar, false refusal 40,0 |
| v3 | 339 contoh, 4-6 passage, 18 persen abstain, 30 contoh dua klaim | 71,7 jawaban benar, false refusal 45,3 |

Baseline B4 1,5B pada indeks yang sama (B4C) memberi 80,3 ± 3,8 jawaban benar.

Kriteria penutupan sudah ditetapkan sebelum v3 dijalankan: bila jawaban benar
tetap di bawah B4C, B5 ditutup sebagai hasil negatif. Hasil v3 memenuhi kriteria
itu. Penurunan konsisten di tiga seed (73, 74, 68 lawan 82, 83, 76), dan
false refusal naik signifikan (p = 0,019).

Yang membaik pada v3: citation precision 0,871 (B4C 0,668) dan false answer 1,0
dari 8 soal tanpa bukti (B4C 6,0). Yang tidak berubah: akurasi temporal 8 dari
17 soal, sama seperti v2, karena data latih tidak punya contoh konflik revisi.

## Keputusan

Tutup B5 sebagai hasil negatif. Tidak ada iterasi dataset berikutnya.

## Konsekuensi

- Pipeline utama tetap B3 untuk keseimbangan, dengan B4 dan B4L sebagai varian
  yang sudah diukur.
- Temuan yang tetap dipakai: contoh dua klaim dengan beberapa `evidence_ids`
  menaikkan citation precision dan menurunkan false answer. Ini bisa dipakai
  kalau nanti ada model yang lebih besar atau GPU dengan VRAM cukup.
- Hipotesis yang tidak teruji karena batas 6 GB VRAM: melatih dengan 8 sampai
  10 passage agar sama dengan inferensi. Tidak dikerjakan tanpa hardware lain.
- Hasil lengkap ada di `artifacts/ian/eval/a4_adapter_v2.md`,
  `artifacts/ian/eval/a4_v2_combined.md`, dan
  `artifacts/ian/eval/a4_adapter_v3.md`.
