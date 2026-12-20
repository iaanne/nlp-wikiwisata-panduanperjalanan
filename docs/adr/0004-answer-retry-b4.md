# ADR 0004: Retry jawaban adaptif di B4

**Catatan audit 13 Desember 2026:** angka/keputusan di bawah adalah catatan historis, bukan validasi correctness faktual atau controlled A6. Key config absen dan selection flag retry pada beberapa run seed 13 bertentangan; biaya retry dibuang tidak tercatat. Istilah “jawaban benar” dan “efek kausal” belum didukung penilaian isi/kontrol lengkap. Lihat `../../artifacts/ian/eval/critical_path_20261213.md` untuk bukti dan review Sol. Tidak mengubah hasil historis.

Status: accepted
Tanggal: 2026-12-07
Pemilik: Ian

## Konteks

B4 pada test 125 dengan model 7B masih menghasilkan false refusal, yaitu
abstain padahal passage relevan sudah terambil. Pada seed 13 ada dua pola:
model menulis jawaban lalu menandai klaimnya unknown, dan model menjawab tanpa
klaim supported. Pipeline lalu memaksa abstain. Rata-rata tiga seed, false
refusal 8,7 dari 125 soal.

## Keputusan

Tambahkan retry jawaban sekali di pipeline B4. Bila parse gagal, verdict
abstain, atau tidak ada klaim supported, pipeline mengulang sekali dengan
instruksi tegas agar menjawab dari passage dan mengisi `evidence_ids`. Hasil
retry dipakai hanya bila jumlah klaim supported lebih banyak daripada
percobaan pertama.

Fitur dikendalikan `verification.answer_retry`, default mati. Hanya config B4
yang menyalakannya.

## Konsekuensi

- False refusal turun rata-rata dari 8,7 menjadi 4,7 tanpa menambah false
  answer, yang tetap 2 di keenam run.
- Paired bootstrap atas indikator false refusal per soal: seed 14 p=0,0050 dan
  seed 15 p=0,0048 signifikan, seed 13 tidak berbeda. Gabungan 375 pasangan
  selisih 0,0320 dengan CI 95% [0,0133, 0,0533], p=0,0010.
- Retry diterima di 12 soal; delapan di antaranya tadinya false refusal lalu
  menjadi jawaban benar, jadi efeknya kausal.
- Biaya: satu panggilan model tambahan per soal yang abstain atau gagal parse,
  dan citation precision turun sekitar 0,02 (0,675 lawan 0,694).
- Default mati supaya varian lain tidak terpengaruh. `b4_ollama.yaml` dan
  `b4_combined_ollama.yaml` menyalakan retry. `b4_combined_noretry_ollama.yaml`
  dengan id B4N mematikannya sebagai pembanding.
- Baru tiga seed, dan selisih muncul di dua dari tiga seed.
