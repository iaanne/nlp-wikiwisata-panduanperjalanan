# Analisis kesalahan dan batasan metrik (dev)

Basis: B0-B4 dev, 25 soal, satu run per config. Semua angka dihitung dari
`answer_metrics.json` dan tidak menjalankan ulang model.

## 1. Akurasi jawaban belum terukur

`_verdict_outcome` hanya membedakan dijawab, menolak, dan salah jawab pada
soal yang tidak bisa dijawab. Kolom `correct_answer` karena itu berarti
**dijawab**, bukan **benar**. Contoh B2: 22/22 `correct_answer` berarti
22 soal dijawab, tanpa bukti bahwa isinya benar.

Dampak: klaim akurasi jawaban pada laporan mana pun belum sah sampai ada
jawaban acuan atau penilai. Ini alasan tambahan untuk memfinalkan
pertanyaan test beserta jawaban acuannya.

## 2. Cakupan dan penolakan

- **B0**: dijawab 6/22 soal berjawab, menolak 16 soal berjawab, menjawab 0/3 soal tanpa bukti, abstain benar 3/3.
- **B1**: dijawab 21/22 soal berjawab, menolak 1 soal berjawab, menjawab 0/3 soal tanpa bukti, abstain benar 3/3.
- **B2**: dijawab 22/22 soal berjawab, menolak 0 soal berjawab, menjawab 0/3 soal tanpa bukti, abstain benar 3/3.
- **B3**: dijawab 22/22 soal berjawab, menolak 0 soal berjawab, menjawab 0/3 soal tanpa bukti, abstain benar 3/3.
- **B4**: dijawab 22/22 soal berjawab, menolak 0 soal berjawab, menjawab 1/3 soal tanpa bukti, abstain benar 2/3.
- **B6**: dijawab 21/22 soal berjawab, menolak 1 soal berjawab, menjawab 0/3 soal tanpa bukti, abstain benar 3/3.
- **B6-NOTOOL**: dijawab 21/22 soal berjawab, menolak 1 soal berjawab, menjawab 0/3 soal tanpa bukti, abstain benar 3/3.

## 3. Claim support

B0 dan B1 tidak memakai retrieval; status klaim di sana tidak sebanding
dengan B2-B4 dan tidak dipakai untuk menyimpulkan kualitas.

- **B0**: 4 soal semua klaim `supported`, 0 soal tanpa klaim `supported`.
- **B1**: 0 soal semua klaim `supported`, 21 soal tanpa klaim `supported` (q024, q031, q037, q038, q044, q047, q048, q056, q059, q061, q064, q068, q070, q079, q081, q085, q088, q091, q098, q104, q108).
- **B2**: 10 soal semua klaim `supported`, 10 soal tanpa klaim `supported` (q024, q031, q044, q047, q048, q081, q091, q098, q104, q108).
- **B3**: 10 soal semua klaim `supported`, 10 soal tanpa klaim `supported` (q024, q031, q044, q048, q059, q061, q081, q091, q098, q108).
- **B4**: 22 soal semua klaim `supported`, 2 soal tanpa klaim `supported` (q092, q093).
- **B6**: 20 soal semua klaim `supported`, 4 soal tanpa klaim `supported` (q048, q092, q093, q097).
- **B6-NOTOOL**: 20 soal semua klaim `supported`, 4 soal tanpa klaim `supported` (q048, q092, q093, q097).

B2 dan B3 sama-sama 0,5: separuh jawaban punya klaim tanpa bukti.
B4 naik ke 0,83 karena verifier memaksa klaim punya sitasi, tetapi
cakupannya turun (2 soal berjawab malah ditolak).

## 4. Sitasi

Citation precision tinggi (0,90-0,91) tetapi citation recall rendah di B2
dan B3 (0,32): sitasi yang diberikan benar, hanya sedikit dari passage
relevan yang dikutip. B4 menaikkan recall ke 0,76 dengan mengorbankan
cakupan.

## 5. Kegagalan spesifik

- B4 menolak soal berjawab - padahal evidence recall 1,0; verifier terlalu ketat.
- B4 menjawab soal tanpa bukti q097; verifier lolos pada soal yang seharusnya abstain.

## 6. Uji bootstrap

Konvensi: selisih = baseline - treatment. Nilai negatif berarti treatment
lebih tinggi. Pasangan B0/B1 tidak diuji karena metrik klaimnya tidak
sebanding (tanpa retrieval), dan metrik evidence B0 tidak bermakna.

- B1 -> B2 pada `evidence_recall`: B2 lebih tinggi, selisih -0,928 (CI 95% [-1,000, -0,812], p<0,001, n=23).
- B1 -> B2 pada `citation_recall`: B2 lebih tinggi, selisih -0,319 (CI 95% [-0,493, -0,152], p<0,001, n=23).
- B3 -> B4 pada `citation_recall`: B4 lebih tinggi, selisih -0,442 (CI 95% [-0,623, -0,254], p<0,001, n=23).
- B3 -> B4 pada `claim_support_rate`: B4 lebih tinggi, selisih -0,500 (CI 95% [-0,700, -0,300], p<0,001, n=20).
- B2 -> B4 pada `citation_recall`: B4 lebih tinggi, selisih -0,442 (CI 95% [-0,638, -0,254], p<0,001, n=23).
- B2 -> B4 pada `claim_support_rate`: B4 lebih tinggi, selisih -0,483 (CI 95% [-0,683, -0,267], p<0,001, n=20).

B2 -> B3 tidak berbeda signifikan pada metrik mana pun: metadata filter
tidak menambah bukti yang terambil, hanya menaikkan recall sedikit
(0,93 ke 0,98, p=0,43). B3 -> B4 menaikkan citation recall dan claim
support secara signifikan, tetapi tidak menaikkan cakupan jawaban.

Dengan 25 soal, bootstrap sangat lebar; anggap hasil ini indikatif.
