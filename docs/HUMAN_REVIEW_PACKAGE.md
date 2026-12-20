# Paket penilaian manusia Wikiwisata

Status `BLOCKED_HUMAN`. Paket ini mengindeks bahan yang sudah ada dan menetapkan batas tiap penilaian. Mulai saat sesi manusia dibuka kembali. Simpan jawaban acuan test dan file mentah penilai di jalur privat.

| Pekerjaan | Unit yang dinilai | Bahan dan keluaran |
|---|---:|---|
| Arsip qrels dev | 120 pasangan, empat salinan sudah tersedia | Cocokkan `data/annotations/blind/{ian,nad}_dev.jsonl` dan file root `{jim,elias}_dev.jsonl` dengan [manifest](../data/annotations/blind_manifest.csv). Pakai kembali [qrels dev final](../data/benchmark/qrels_dev.jsonl) dan [agreement](../artifacts/nad/kappa_per_slice.csv). |
| Arsip qrels test | 625 pasangan, pemulihan satu berkas blind Jim | Pulihkan file asli Jim dari pemegang arsip. Cocokkan identitas dengan [paket 625 baris](../data/benchmark/annotation_packet_test.evidence.jsonl), cek hash dan simpan salinan privat. [Qrels final](../data/benchmark/qrels_test.adjudicated.jsonl) dan [log](../data/annotations/adjudication_log.jsonl) tersedia. |
| Jawaban acuan test | Satu berkas tersegel untuk 125 soal | Pemegang custody menyediakan `test_reference_answers.locked.jsonl` yang cocok dengan [SHA-256 manifest](../data/benchmark/split.json). Catat sumber dan versi. Simpan di luar prompt, training, dan pemilihan setting. |
| A3, kalibrasi verifier | 50 klaim × 2 penilai | [Paket blind](../data/benchmark/a3_claim_packet.jsonl) dan [panduan](../data/benchmark/a3_claim_guide.md). Ian dan Jim mengisi seluruh klaim dalam dua file privat dengan format di bawah. |
| Isi jawaban B4/B5 dev | 35 jawaban dari 50 kandidat | [Paket blind](../artifacts/ian/eval/qwen3_dev_content_review.jsonl) dan [panduan](../artifacts/ian/eval/qwen3_dev_content_review_guide.md). Koordinator menyediakan acuan dev yang sah untuk tiap soal. Sembilan abstain dan enam gagal parse dicatat sebagai outcome. |
| Red-team | 15 kasus model × dua kondisi, lima kasus dispatcher punya bukti mekanis | [Fixture dan tujuan](../data/red_team/cases_20.jsonl), [audit replay](../artifacts/ian/eval/red_team_replay_audit_20261212.md), dan [raw output](../artifacts/ian/eval/red_team_qwen3_nf4_20261212/outputs.jsonl). Tentukan rubrik per kasus sebelum menilai. Catat parse gagal/fallback tersendiri. |
| Temporal, OOD, dan groundedness lintas varian | Jumlah ditetapkan setelah acuan dan sampling sah | Catat revisi, tanggal perjalanan, fakta wajib/rantai bukti, dan bagian yang berkonflik. Kandidat dua revisi Yogyakarta hanya terbukti berbeda heading. Tetapkan kriteria OOD sebelum memilih item. |

## Alur kerja blind

1. Koordinator salin paket kandidat tanpa nama arm, status verifier, bobot, atau label penilai lain. Simpan metadata penghubung secara terpisah. Acuan dev dan bukti harus sama bagi kedua penilai untuk setiap kandidat yang sama.
2. Setiap penilai mengisi semua ID yang ditugaskan secara mandiri. Pada A3 gunakan format `{"claim_uid":"<ID paket>","label":null,"note":""}`. Isi 0/1/2 menurut dukungan passage, atau biarkan null jika belum dinilai. Gunakan `data/annotations/a3_claim_labels_<nama>.jsonl` sebagai nama file privat.
3. Untuk isi dev, gunakan kolom `human_assessment` dari paket. Catat lengkap/parsial/salah/tidak dapat dinilai, bukti dan alasan, ketepatan waktu bila relevan, serta dukungan dan klaim yang belum terdukung. Abstain dan gagal parse punya status terpisah. Sahkan acuan dan definisi skor sebelum membuka kunci arm.
4. Koordinator cocokkan ID dengan manifest dan simpan kedua file asli. Laporkan agreement pada item dengan dua label, jumlah label yang belum tersedia, dan denominator. Catat perbedaan beserta keputusan yang disepakati. Simpan set hasil adjudikasi terpisah.
5. Jalankan evaluasi menurut panduan setelah hasil manusia tersedia. Evaluator A3 menerima satu set label per eksekusi. Paket satu arm A3 mengukur kalibrasi verifier. Efek ablation pada unsupported claims memerlukan penilaian kedua arm pada kontrol yang cocok.

## Pemeriksaan setelah penyerahan

Agent bisa memverifikasi hash/ID/cakupan, mengukur agreement, menautkan label adjudikasi ke output run, lalu menghitung metrik yang definisinya disahkan. Untuk custody jalankan `python scripts/verify_benchmark_hashes.py --custody --resolve-custody-aliases`. Hash qrels test sudah cocok lewat alias. Pemulihan berkas Jim, pemulihan jawaban acuan dan penilaian isi tetap tugas terpisah.

Setiap penilai memakai satu salinan kerja pribadi. Berkas paket asli, anotasi dev yang lengkap, dan qrels final tetap menjadi acuan versi.

## Checklist saat penilaian dibuka kembali

- [ ] Verifikasi dan simpan privat jawaban acuan test serta file blind test Jim. Cocokkan ID dan hash, tanpa mengulang label dev yang sudah lengkap.
- [ ] Sahkan acuan dev/rubrik sebelum membagikan kandidat blind. Tinjau prosedur custody setelah qrels adjudicated ditemukan pada GitHub publik.
- [ ] Validasi paket A3, isi dua salinan independen, ukur agreement, dan simpan adjudikasi terpisah.
- [ ] Nilai jawaban B4/B5 serta outcome red-team. Biarkan parse failure dan fallback sebagai outcome tersendiri.
- [ ] Sahkan contoh temporal, protokol OOD dan penilaian groundedness. Simpan revisi sumber dan tanggal perjalanan.
- [ ] Catat pengesahan tim dan presentasi live. Pertahankan raw labels, keys dan acuan dalam ruang penyimpanan privat.

## Dampak migrasi canonical Qwen3, 13 Desember 2026

ADR 0007 menetapkan Qwen3-4B NF4. Paket isi lama tetap menunjuk output dan manifest yang menjadi sumbernya. Anotasi qrels yang sudah sah tetap dipertahankan karena generator tidak mengubah definisi relevansi passage. Label isi/claim/attack harus terikat pada jawaban model yang benar-benar dinilai.

Status validasi paket terhadap generator baru adalah BLOCKED_HUMAN. Setelah penundaan berakhir, koordinator dapat menyusun penugasan blind dari run di artifacts/ian/eval/canonical_migration_20261213/canonical_dev/runs dan canonical_dev_gpu/runs menggunakan hash source, ID soal dan seed yang tepat. Paket lama tidak diberi ulang label sebagai keluaran model baru. Kolom label/adjudikasi tetap kosong sampai anggota tim mengisinya.

Custody acuan test dan raw penilai kedua tetap BLOCKED_HUMAN. Qrels yang dipublikasikan cocok segel, tetapi kerahasiaannya tidak lagi dapat diklaim. Anotasi relevansi dev yang sudah selesai tidak perlu diulang hanya karena generator bermigrasi.

## Checklist sebelum paket canonical verifier dipakai · 16 Desember 2026

Semua butir masih **BLOCKED_HUMAN**. Paket lama tetap terikat pada source run awal.

- [ ] Sahkan acuan dan rubrik dev serta definisi parent terbaik sebelum membuka nama arm. Ukur ketepatan isi, kelengkapan, landasan faktual sitasi, abstain yang tepat, dan biaya pada pertanyaan yang sama.
- [ ] Setelah kontrak verifier dan setup dev siap, validasi sampel A3 dari B4 verifier-on dan A3-off. Untuk kalibrasi, rekam `supported`, `partially_supported`, `unsupported` dan `verification_failed` secara terpisah di metadata koordinator. Pertahankan klaim yang gagal verifikasi atau kehilangan sitasi dalam cakupan sampling. Sembunyikan status ini dan identitas arm dari Ian dan Jim.
- [ ] Nilai dua salinan independen, lalu ukur agreement dan adjudikasi. Kaitkan setiap label dengan versi jawaban, passage, revisi dan hash. Laporkan tingkat kegagalan verifier terpisah dari metrik dukungan klaim. Jangan pindahkan label lama ke keluaran baru.
- [ ] Nilai jawaban B4/B5 dan dukungan sitasi dengan rubrik yang disahkan. Pilih parent B6 setelah hasil dev tersedia. Ukur manfaat tool dengan skenario yang benar-benar bisa diselesaikan oleh fixture.
- [ ] Validasi konflik temporal A6 dengan perbedaan fakta lintas revisi dan tanggal yang jelas. Evaluasi OOD dan red-team dengan rubrik independen. Rekam diskusi adjudikasi di lokasi privat.
- [ ] Pulihkan arsip blind test Jim dan jawaban acuan sesuai hash. Putuskan bersama pemegang custody apakah memakai holdout privat baru untuk evaluasi blind atau menetapkan cakupan non-blind secara eksplisit untuk split yang qrels-nya sudah terpapar. Arsip dev yang cocok hash tidak perlu dianotasi ulang.

## Setelah alias verifier dan pemetaan B6 · 17 Desember 2026

Status tetap **BLOCKED_HUMAN**. Saat tahap manusia dibuka, gunakan checksum output baru sebagai kunci paket A3 dan B4/B5. Sajikan teks klaim dan evidence passage dengan ID yang stabil. Simpan mapping run, alias, status verifier, dan arm di metadata koordinator. Dahulukan rubrik isi dan sitasi untuk pemilihan parent B6, penilaian dua orang secara independen, lalu adjudikasi. Pada B6, rubrik outcome membedakan argumen valid, retrieval berisi listing, dan tugas yang selesai dengan bukti. Label lama tetap terikat ke sumbernya dan arsip dev yang sah dipakai lagi.

Keputusan tentang benchmark publik perlu dicatat terpisah dari label. [Opsi protokol test](TEST_PROTOCOL_OPTIONS.md) merangkum publik retrospektif, holdout privat baru, dan pemakaian keduanya. Pemulihan arsip test, red-team, konflik temporal, OOD, dan dukungan faktual sitasi tetap antre di paket ini.
