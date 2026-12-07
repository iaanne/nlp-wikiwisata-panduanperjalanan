# Analisis prompt listing (B4L) pada test

Perbandingan B4 (prompt `b4_answer`) melawan B4L (prompt `b4_answer_listing` v1.4) pada test 125, seed 13, generator `qwen2.5:7b-instruct-q4_K_M`. Kedua config identik kecuali `id`, `name`, dan `prompt`, jadi ini ablation bersih.

Run: B4 `B4-test-13-20261206T105320Z`, B4L `B4L-test-13-20261206T225920Z`.

## Hasil

| Metrik | B4 | B4L | B4L + penjaga (terhitung) |
|---|---|---|---|
| Dijawab | 114 | 115 | 113 |
| Abstain | 11 | 10 | 12 |
| Correct abstain | 6 | 6 | 8 |
| False refusal | 5 | 4 | 4 |
| False answer | 2 | 2 | 0 |
| Abstain precision | 0,5455 | 0,6000 | 0,6667 |
| Abstain recall | 0,7500 | 0,7500 | 1,0000 |
| Akurasi temporal | 0,7647 | 0,8824 | 0,8824 |
| Citation precision | 0,6797 | 0,6912 | 0,7030 |
| Claim support | 0,8776 | 0,8824 | 0,8832 |

Kolom B4L + penjaga adalah B4L ditambah penjaga destinasi secara deterministik (q110 dan q146 menjadi abstain benar). Penjaga tidak dijalankan terpisah karena efeknya sudah pasti.

## Perubahan per soal

- q083 (jam buka Istano Basa Pagaruyung): false refusal menjadi jawaban benar. Prompt v1.4 membuat model membaca field `Jam: 8AM`.
- q087 (harga masuk Ogawa di Beppu): false refusal menjadi jawaban benar. Model membaca field `Harga:`.
- q021: jawaban menjadi false refusal. Pertanyaan "Di mana alamat Australia di Afrika Selatan?" punya chunk relevan berupa listing `Nama: Australia | Alamat: 292 Orient St, Arcadia, Pretoria`, yaitu sebuah tempat bernama Australia di Pretoria. Chunk itu tidak terambil oleh B4 maupun B4L. B4 menjawab "alamat Australia tidak ada" dan dihitung jawaban benar karena verdict answered; B4L abstain dan dihitung false refusal.

Catatan penting soal q021: metrik ini menilai outcome dari verdict, bukan kebenaran fakta. Jadi "correct answer" B4 pada q021 sebenarnya jawaban yang salah secara isi. B4L mengubahnya menjadi abstain. Secara metrik itu regresi, tetapi secara kejujuran tidak.

Sisa false refusal yang belum tersentuh: q074 (model memakai alamat restoran sebagai alamat balai kota), q084 (memilih feri mobil, bukan feri ekspres), dan q132 (model menandai klaim unknown padahal tahu Bamiyan kota di Afghanistan).

## Tafsiran

Perbaikan prompt listing bekerja sesuai sasaran: dua dari tiga false refusal di chunk listing (q083 dan q087) menjadi jawaban benar, dan akurasi temporal naik dari 0,765 ke 0,882. False answer tidak bertambah, citation precision dan claim support naik tipis.

Yang tidak tersentuh: q084, karena masalahnya salah memilih entitas di antara dua listing mirip, bukan gagal membaca field.

## Keterbatasan

- Baru satu seed. Perlu seed 14 dan 15 untuk memastikan arah efek.
- Metrik verdict tidak memeriksa kebenaran isi jawaban, sehingga satu false refusal baru (q021) sebenarnya menggantikan jawaban yang salah secara fakta.
- Penjaga dihitung deterministik, bukan dijalankan.

## Rekomendasi

B4L layak jadi kandidat B4 final, apalagi digabung dengan penjaga destinasi: pada seed 13, kombinasi itu menurunkan false refusal (5 ke 4), menutup semua false answer (2 ke 0), dan menaikkan akurasi temporal (0,765 ke 0,882) serta citation precision (0,680 ke 0,703). Sebelum dijadikan default, jalankan seed 14 dan 15 dan periksa apakah q021 muncul lagi.
