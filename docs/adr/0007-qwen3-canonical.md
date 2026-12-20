# ADR 0007 · Canonical Qwen3-4B-Instruct-2507 NF4

Status accepted. Core dan verifier technically FROZEN sejak 17 Desember 2026.
Tanggal 13 Desember 2026.
Pemilik proyek menyetujui migrasi secara eksplisit melalui instruksi WIKIWISATA — CANONICAL GENERATOR MIGRATION.

## Keputusan

ADR ini supersedes keputusan pemilihan model dalam ADR 0001. Canonical generator untuk B0–B5 dan parent B6 ialah Qwen/Qwen3-4B-Instruct-2507, revisi cdbee75f17c01a7cc42f958dc650907174af0554, dengan tokenizer pada revisi yang sama, NF4 4-bit, double quantization, komputasi BF16 dan mode non-thinking pada RTX 3050 6 GB.

Decoder 512 token, prompt jawaban canonical dan aturan repair dipakai pada snapshot teknis yang disebutkan di keputusan freeze bertahap. Riwayat validasi sebelumnya dipertahankan di bawah.

## Alasan dan bukti

Sepuluh file checkpoint telah cocok dengan revisi sumber dan hash lokal. Inferensi NF4 lokal, UI, dua request bertumpuk, pasangan B4/B5 dev dan diagnosis decoder selesai dalam VRAM 6 GB. Diagnosis B2 cap 512 mengurangi truncation pada subset, tetapi schema raw dan satu output panjang masih bermasalah. Kesesuaian format, keputusan menjawab dan kebenaran isi mempunyai evaluasi sendiri.

## Implementasi dan akibat

- configs/base.yaml serta configs/model_registry.json menetapkan identitas sumber, revisi, tokenizer, kuantisasi dan seluruh hash file. Jalur lokal dipakai untuk memuat file yang sudah diverifikasi.
- Delapan config core lama disimpan sebagai snapshot di configs/historical. Enam belas referensi parent historis diarahkan ke snapshot sehingga 53 konfigurasi varian di luar core tetap menghasilkan config resolved yang identik.
- Seluruh hasil 1.5B, Ollama 7B dan diagnosis Qwen3 lama dipertahankan dengan manifest aslinya. Perbandingan canonical baru membutuhkan model, prompt, indeks, budget dan snapshot runtime yang cocok antar arm. Migrasi tidak merelabel hasil historis.
- B5 menunjuk adapter Qwen3 compact yang telah dilatih pada base yang sama. Dataset 170 contoh, enam optimizer step dan retensi 145 contoh yang dikeluarkan tetap dicatat. Kompatibilitas, aktivasi adapter dan metrik dev diperiksa sebelum dipakai. Adapter 1.5B tetap historis.
- BGE reranker tetap BAAI/bge-reranker-v2-m3 revisi 953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e. Inferensi FP32 GPU batch 2 disertai offload CPU setelah setiap panggilan, berdasarkan probe sumber daya. Percobaan B3 CPU yang belum menghasilkan output dipertahankan. Jalur adaptive canonical mematuhi rerank_adaptive, sementara jalur historis mempertahankan perilaku lama.
- Unduhan 1.5B dihentikan. Cache, file parsial dan adapter lama dipertahankan. Pemulihan BGE dapat dilanjutkan dengan hash yang sama.
- A1/A2 retrieval independen yang valid tetap berlaku. A3/A4/A5/A6/A7 bergantung pada parent Qwen3 baru dan harus dilaporkan dengan kontrol eksplisit. Konfigurasi A6 menahan answer_retry tetap false. Parent B6 belum dipilih berdasarkan kebenaran isi karena penilaian itu BLOCKED_HUMAN.
- Paparan qrels test publik dan arsip custody yang belum lengkap tetap menjadi keterbatasan. Penggunaan locked test untuk tuning dilarang. Keputusan holdout privat/pengesahan manusia tetap tertunda.

## Risiko

Pemotongan training compact meningkatkan proporsi abstain. Cap panjang bisa menghabiskan token untuk sitasi berulang. Normalisasi schema dapat mengubah struktur hasil, sehingga raw compliance harus dilaporkan. Perbandingan delta B3→B4 harus mencatat semua komponen adaptive dan biaya reranking aktual. Fakta, groundedness dan keberhasilan red-team tetap membutuhkan penilaian independen.


## Validasi dev selesai 13 Desember 2026

Sebelas arm canonical seed 13, masing-masing 25 dev, selesai dan terverifikasi. Seluruh jawaban schema mentah/EOS valid tanpa repair. Ini menutup gate rendering jawaban, bukan freeze pipeline: verifier q085 gagal parse dan q088 mengandung prefix JSON yang dipakai parser meski generasi mencapai cap dan mencoba koreksi berikutnya. Keputusan model tetap accepted; decoder/prompt antar-stage tetap development_validation. B0–B2 juga mendahului perubahan runtime offload. Repeatability final tiga seed, parent B6 serta penilaian independen belum ditutup. Bukti: [laporan penutupan](../../artifacts/ian/eval/canonical_migration_20261213/COMPLETION_REPORT.md).

## Pembaruan kontrak verifier · 16 Desember 2026

Verifier 2.0.0 membutuhkan EOS dan satu objek lengkap dengan cakupan ID klaim tepat serta evidence dari konteks. Kegagalan akhir tampil terpisah dari status unsupported. Batas 512 dan satu repair verifier dicatat. Spot check dan 150 item replay dev menyelesaikan verifikasi teknis kontrak dengan sisa kegagalan 6/24 pada B4 dan 5/22 pada B5 setelah repair. ID evidence pendek hanya kandidat diagnosis. Configuration freeze dan final test masih tertahan oleh validasi dev, parent B6 serta keputusan protokol setelah paparan qrels. [Handover](../../artifacts/ian/eval/verifier_contract_20261216/HANDOVER.md)

## Freeze bertahap · 17 Desember 2026

Keputusan ini menggantikan gate gabungan pada catatan terdahulu. [Snapshot core dan verifier v2](../../configs/canonical/freeze-v2.json) serta [segel SHA-256](../../configs/canonical/freeze-v2.seal.json) adalah rujukan frozen. Perubahan memerlukan snapshot versi baru. Runner memakai konfigurasi resolved yang tercatat, memeriksa hash resource yang dipakai setiap arm, dan mencatat identitas plan secara terpisah.

- **Core FROZEN untuk B0–B5.** Qwen3-4B-Instruct-2507 NF4, revisi/config/tokenizer/chat template, prompt dan few-shot, decoder 512/top-p 0,95/top-k 20/temperature 0,2, indeks fixed, E5, BGE CUDA batch 2/offload CPU, serta adapter B5 dan dataset training 170 contoh dipin berdasarkan hash. Kontrol teknis A3-off, A6 fixed tanpa retry dan A7 2K/4K ikut dipin. A4 memakai pasangan B4/B5. Cache hasil retrieval dinonaktifkan untuk run final.
- **Verifier FROZEN untuk B4/B5 dan arm verifier-on terkait.** Alias deterministik, parser strict dengan EOS, satu repair dan kegagalan fail-closed tetap berlaku. Audit 150 soal-arm menemukan nol mismatch mapping. Pada subset tetap dijawab, penurunan precision B4/B5 berasal dari satu sitasi tambahan per arm. Yang satu dinilai tidak relevan dan yang lain belum dilabel qrels. Kegagalan akhir 30/136 → 4/136 dan abstain tepat tetap 3/3 per arm. Trade-off diterima untuk evaluasi teknis yang membandingkan varian pada dev yang sama. q085 B4 tetap gagal karena karakter sisa setelah objek JSON. Tidak ada perubahan kriteria faktual atau ambang sitasi baru.
- **B6/A5.** Pemilihan parent dari kebenaran isi dev masih BLOCKED_HUMAN. Fixture kurs untuk jalur currency B6 masih BLOCKED_TECH. Kedua dependensi berada di luar snapshot arm core. A5-off dapat dinilai secara mekanis, sementara kesimpulan eksperimen A5 memerlukan pasangan B6 final.
- **Protokol test.** Opsi A mendapat status BLOCKED_PROTOCOL sampai izin eksplisit pemilik untuk plan ber-hash. Runner dapat menyiapkan plan arm core tanpa parent B6 atau fixture kurs. Repeatability, factual correctness, A3 claim support, temporal, red-team dan adjudikasi tetap dinilai terpisah dari keputusan freeze.

[Audit sitasi dan handover](../../artifacts/ian/eval/staged_freeze_20261217/HANDOVER.md) · [Opsi protokol](../TEST_PROTOCOL_OPTIONS.md) · [Reproduksi](../CANONICAL_REPRODUCTION.md).
