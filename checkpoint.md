## Freeze bertahap · 17 Desember 2026

**Core B0–B5 dan verifier FROZEN.** Snapshot resolved dan segel di `configs/canonical/freeze-v2.json` serta `freeze-v2.seal.json` mencatat revisi model, tokenizer/chat template, prompt dan decoder, E5, BGE, indeks fixed, adapter dan dataset. A3-off, A6 fixed tanpa retry, A7 serta pasangan A4 ikut tersedia. Runner membaca snapshot tersebut per arm.

Audit akhir pada 150 soal-arm menemukan nol kesalahan mapping. Precision sitasi turun pada soal yang tetap dijawab karena B4 menambah satu sitasi berlabel 0, B5 menambah satu sitasi yang belum dinilai. Alias tetap dibekukan berdasarkan perbaikan kegagalan verifier 30/136 → 4/136, EOS 144/144 dan 3/3 abstain tepat pada tiap arm. Residual q085 B4 tetap fail-closed karena karakter tambahan setelah JSON.

B6/A5 tertahan terpisah oleh pemilihan parent (BLOCKED_HUMAN) dan fixture kurs (BLOCKED_TECH untuk jalur currency). Seri test arm beku dan repeatability baru tetap BLOCKED_PROTOCOL untuk opsi A. Snapshot sembilan arm dengan seed 13/14/15 siap. Estimasi sekitar 22,4 jam GPU dari dev. Penilaian fakta, A3, temporal, red-team, adjudikasi dan pemulihan custody tetap BLOCKED_HUMAN.

225 tes lulus, 123 sidecar, 251 sumber historis dan 68 berkas bukti dev cocok. Penyiapan plan diverifikasi tanpa inferensi test. Tidak ada staging, commit, push atau automation.

[Handover staged](artifacts/ian/eval/staged_freeze_20261217/HANDOVER.md)

---

## Optimasi verifier dan kesiapan riset · 17 Desember 2026

Alias bukti deterministik memetakan ID verifier ke ID passage asli dan mempertahankan kontrak strict. Enam arm × 25 soal dev seed 13 diuji dengan input beku. Kegagalan akhir turun 30/136 → 4/136 dan seluruh 144 panggilan alias mencapai EOS. Pada B4 dan B5, kegagalan akhir turun 6/24 → 2/24 dan 5/22 → 1/22. Answerable dijawab naik 15 → 19/22 dan 17 → 20/22. Abstain tepat tetap 3/3 per arm. Precision ID sitasi turun 0,8824 → 0,8333 dan 0,9804 → 0,9167. Kebenaran isi tetap belum dinilai. q085 B4 tetap abstain teknis akibat karakter ekstra setelah JSON lengkap.

B6 menormalkan kategori ke kosakata indeks. Empat panggilan live valid pada q038 tetap kosong karena cakupan indeks dan filter; q093 menghasilkan nol panggilan. Kontrol dengan kategori canonical dan alias yang sama menghasilkan listing identik pada kota yang tercakup. Parent B4 masih provisional. A6 tanpa planner dan retry memproses ulang empat item yang dahulu memicu retry, menjaga verdict dan ID passage sambil mengurangi biaya generasi. Cakupan temporal dev tetap nol.

B0–B3, A3-off, A1/A2 dan artefak training adapter dipertahankan. Freeze lengkap ditahan oleh parent/penilaian manusia dan cakupan fixture kurs. Kandidat rencana repeatability memuat seed 13/14/15, hash model/index/adapter dan cache hasil retrieval nonaktif. Estimasi 31,3 jam untuk 11 konfigurasi × 125 soal × tiga seed. Protokol A disiapkan sebagai evaluasi publik retrospektif dan masih menunggu persetujuan. Test canonical dan repeatability baru **NOT_STARTED**.

225 tes lulus. Hash 123 sidecar, 251 sumber historis dan 68 berkas audit canonical lama cocok. Peak spot check 5.292 MiB reserved, GPU kembali idle. Patch source-only tetap diarahkan ke tip publik yang tercatat lokal. Raw output test tambahan tetap di luar patch. Seluruh penilaian manusia masih **BLOCKED_HUMAN**.

[Handover dan bukti](artifacts/ian/eval/verifier_optimization_20261217/HANDOVER.md)

---

## Kontrak verifier dan status freeze · 16 Desember 2026

Kontrak verifier canonical kini mewajibkan EOS, satu objek lengkap, schema dan cakupan ID klaim yang tepat. Satu repair mengulang penilaian dari evidence yang sama. Status generator sebelum verifier disimpan terpisah dari hasil verifier. q088 lolos pada B4 dan B5. q085 B5 lolos, sementara q085 B4 abstain karena kutip ekstra pada dua percobaan.

B4/B5 masing-masing menghasilkan 6/24 dan 5/22 kegagalan verifier setelah repair. Jawaban untuk soal answerable turun dari 20/22 per arm menjadi 15/22 dan 17/22. Abstain tepat tetap 3/3 dan 3/3. Verdict dan precision ID sitasi tidak mengukur kebenaran isi.

Enam arm terdampak divalidasi ulang pada tahap verifier dengan input dev yang dibekukan, 150 soal-run dengan seed 13. Enam spot check pipeline utuh mereproduksi input dan keluaran verifier. BGE aktif pada spot check dan B5 memakai adapter terverifikasi. Hasil historis B0–B3 dan kontrol A3-off dipakai kembali.

| Cakupan | Status | Bukti atau pekerjaan terbuka |
|---|---|---|
| Parser, provenance dan kegagalan eksplisit | VERIFIED | Tolak prefix JSON, truncation, ID asing, duplikat dan evidence di luar konteks. |
| Verifier canonical dan A3/A4 | PARTIAL | Format jawaban terpisah dari hasil verifikasi. Kegagalan verifier dev masih menahan freeze. |
| B6 dan A5 | PARTIAL | Tiga dispatch berhasil dan semuanya mengembalikan nol listing. B4 provisional. |
| A6/A7 | PARTIAL | A6 mengisolasi planner; A7 menahan cap generator dan mengubah budget passage 2K/4K. |
| Configuration freeze | BLOCKED_TECH | Finalisasi kualitas kontrak dev dan kelengkapan fixture serta konfigurasi efektif. |
| Parent B6 dan penilaian manusia | BLOCKED_HUMAN | Fakta, sitasi, A3, adjudikasi, red-team, temporal dan custody tetap tertunda. |
| Test canonical dan repeatability baru | NOT_STARTED | Gate freeze dan keputusan custody setelah paparan qrels publik. Tiga seed final belum diklaim. |

Hash 123 sidecar, 251 sumber historis dan 68 berkas sumber audit canonical dev cocok. Dua belas raw test lokal di luar patch publik. Qrels publik cocok dengan segel dan evaluasi split ini tidak dapat diklaim blind.

[Handover dan bukti](artifacts/ian/eval/verifier_contract_20261216/HANDOVER.md)

---

## Worker canonical dev selesai · 13 Desember 2026

Worker selesai exit 0 pukul 12.53 WIB. B0–B6 dan kontrol A3/A6/A5/A7 selesai, 11 arm × 25 dev seed 13. Seluruh 275 jawaban model valid schema mentah dan mencapai EOS, tanpa repair/normalisasi schema. Auditor offline mencocokkan metrik, manifest, konfigurasi, identitas/urutan soal dan fingerprint bobot/index/prompt yang direkam. 123 sidecar serta 251 sumber historis tetap cocok. 217 tes lulus.

B4/B5 masing-masing menjawab 20/22 answerable dan abstain tepat 3/3. Dua false refusal q024/q031 berasal dari guard setelah verifikasi. Kebenaran faktual tetap null. Precision ID sitasi terhadap qrels 0,9508/0,9365. Mean/p95 generasi 36,94/51,83 dan 34,34/51,55 detik; bukan p95 end-to-end. Peak CUDA allocated/reserved 5.209,20/5.428 dan 5.219,67/5.460 MiB. Reranker nyata 64 panggilan/arm.

**Pipeline belum dibekukan.** Verifier q085 pada kedua arm terpotong dan tidak dapat diparse; replay offline membuktikan status klaim lama diwarisi tanpa verifikasi. q088 mencapai cap dengan objek awal yang dipakai parser dan koreksi model berikutnya yang ambigu. B4/B5 verifier dapat diekstrak 24/25; EOS 23/25. Lolos schema jawaban tidak berarti verifier/fakta benar. B0–B2 juga mendahului tiga perubahan source offload, sehingga belum satu runtime final beku.

A3/A6/A5/A7 mempunyai kontrol konfigurasi yang cocok untuk intervensinya. A6 mengisolasi planner, bukan seluruh adaptive policy. B6 memakai parent B4 provisional dan tiga tool search_places yang semuanya kosong; strongest-parent belum dipilih. A7 mengisolasi budget passage 2048/4096 dengan cap decoder 512 sama, memakai heuristik karakter/token. A3 resume 10 item, profil final hanya mencakup 15 item terakhir. Semua factual/temporal/OOD/red-team/adjudikasi/paket manusia baru/custody tetap BLOCKED_HUMAN. Tiga seed test final belum selesai.

Tidak ada eksperimen aktif; GPU idle 104 MiB/0%. Tidak ada inferensi/training/test ulang, anotasi, pengiriman data, perubahan routine, staging/commit/push. Routine event sudah paused dan tetap demikian. [Laporan lengkap](artifacts/ian/eval/canonical_migration_20261213/COMPLETION_REPORT.md) dan [verifikasi](artifacts/ian/eval/canonical_migration_20261213/completion_verified_v2.json). Bagian berikut adalah riwayat checkpoint, termasuk status worker yang dahulu masih berjalan.

---

## Migrasi canonical Qwen3-4B NF4 · 13 Desember 2026

Keputusan pemilik melalui ADR 0007 sudah diterapkan. Canonical B0–B5 ialah Qwen/Qwen3-4B-Instruct-2507 NF4, tokenizer/revisi cdbee75f17c01a7cc42f958dc650907174af0554. BGE revisi 953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e selesai, enam file cocok sumber dan smoke CPU/GPU lulus. Unduhan 1.5B dihentikan, semua cache/adapter/artefak historis dipertahankan.

B0–B2 canonical dev seed 13 selesai, 25/25 schema raw dan EOS pada setiap arm, tanpa repair. Answerable dijawab 21/22, 16/22 dan 22/22. Abstain tepat pada no-evidence 2/3, 3/3, 3/3. B2 evidence recall 0,9275, peak reserved 3.794 MiB. Kebenaran fakta tetap null. Gate prompt sebelumnya 25/25 juga lolos dan output maksimum 311 token. Decoding 512 masih menunggu validasi B4/B5 dan kontrol sebelum pembekuan final.

B3 CPU dihentikan setelah 351 detik sebelum menghasilkan item. Probe BGE GPU FP32 20 passage batch2 selesai 1,17 detik, lalu offload CPU 1,27 detik. Policy ini diterapkan sama pada B3/B4/B5, dengan counter rerank nyata. B3 GPU dan sisa seri berjalan di canonical_dev_gpu. Root canonical_dev berisi B0–B2 selesai dan arsip B3 CPU yang tidak selesai. Jangan mencampur dua run B3 itu.

Adapter Qwen3 existing valid, dataset 170 contoh, 288 tensor finite dan 144 layer LoRA aktif. Disabled/enabled logits berbeda, sehingga training ulang tidak diperlukan. Repair prompt v2 ditolak sebagai default, hanya 1/3 strict; kegagalan awal runner raw capture telah diperbaiki dan diarsipkan dalam direktori baru.

Worker satu kali sedang menunggu batch aktif selesai, kemudian melengkapi prefix/arm yang belum selesai, B6 provisional parent B4, A5 tanpa tool dan A7 budget2048 vs parent4096. Checkpoint per item serta guard identitas dan hash tetap aktif. Status proses dan callback ada di artifacts/ian/eval/canonical_migration_20261213/execution_state.json. Event completion memakai jalur paused yang sudah ada, tanpa pembuatan atau perubahan routine/jadwal. Lanjut dari HANDOVER.md ketika event diterima. Seluruh pekerjaan manusia tetap BLOCKED_HUMAN.

Uji akhir sesi 217 lulus, 123 sidecar dan 251 sumber historis cocok. Patch source-only dari origin/main 22072c8 sudah diperiksa pada salinan tip publik tanpa staging/commit/push. Qrels test publik melanggar kerahasiaan ADR0003, tetap identik segel. Dua belas raw test lokal tidak dimasukkan ke patch. Penelitian tetap PARTIAL.

[Handover](artifacts/ian/eval/canonical_migration_20261213/HANDOVER.md) · [Hasil terverifikasi](artifacts/ian/eval/canonical_migration_20261213/progress_verified.json) · [Matriks](docs/REQUIREMENTS_MATRIX.md).

---

## Diagnosis decoding, canonical, dan custody · 13 Desember 2026

B2 dev Qwen3-4B NF4 seed 13 pada enam soal tetap memperlihatkan strict raw **2/6** pada cap 192/384/512. Parse setelah normalisasi **2/6 → 3/6 → 5/6**, EOS awal sama. Cap 192 mereproduksi enam jawaban dan empat repair historis identik. Seluruh delapan repair di sweep mencapai batas tanpa EOS dan menyalin jawaban awal. Pada input repair yang dibekukan, dua kasus selesai EOS di 204/242 token dan hanya lolos setelah normalisasi. Checkpoint Instruct 2507 non-thinking, template tidak memakai `enable_thinking`. Cap 512 layak sebagai kandidat QA dev Qwen3, dengan q108 masih gagal dan peak CUDA reserved 3.496 MiB. Kontrak strict tetap terbuka.

Pada B1, semua 25 output strict dan EOS. Terdapat 24 abstain eksplisit, termasuk 21/22 answerable. Menghapus hanya blok few-shot pada lima item tidak mengurangi abstain dan membuat satu jawaban beralih ke abstain. Ketiadaan passage dan instruksi konservatif tetap bagian dari kondisi B1. Verdict tidak dipakai sebagai skor kebenaran.

Canonical tetap **Qwen2.5-1.5B-Instruct menurut ADR 0001**. Qwen3-4B NF4 adalah kandidat dev dan 7B adalah seri historis. Hash revisi final 1.5B dan kompatibilitas adapter lama dengan pin masih perlu dipastikan. Bobot Qwen2.5 dan BGE tetap **BLOCKED_TECH**. Resume menyimpan sekitar 96 MiB dan 170 MiB, belum memenuhi hash. Harness kini dapat memberi fingerprint reranker Safetensors lokal pada checkpoint. B3 smoke menunggu BGE nyata, B4/B5 menunggu kontrol seri yang dibekukan, B6/A5 membutuhkan parent dev yang sah. Jalur adaptive saat ini melewati rerank dan dampaknya pada interpretasi B3→B4 perlu diputuskan.

Qrels publik cocok dengan segel, sehingga ketentuan kerahasiaan ADR 0003 tidak terpenuhi. Bukti ini menyangkut paparan label, belum menunjukkan pemakaian label oleh model. Jawaban acuan, arsip annotator kedua, A3, isi, red-team, adjudikasi serta konflik temporal tetap **BLOCKED_HUMAN**. Dua belas raw output test pada commit lokal tetap ditahan. Uji akhir **213 lulus**, 123 sidecar dan 251 hash sumber cocok. Tidak ada proses aktif, staging, commit, push, atau routine.

[Handover lengkap](artifacts/ian/eval/decoding_20261213/HANDOVER.md) · [Matriks](docs/REQUIREMENTS_MATRIX.md).

---

## Kelanjutan riset dan Git 13 Desember 2026

Tiga run Qwen3-4B NF4 **B0–B2 kandidat dev seed 13** selesai, masing-masing 25 soal. Jumlah jawaban yang langsung sesuai schema 7/25, 25/25, 5/25. Jumlah gagal parse akhir 4, 0, 18. B2 mempunyai recall evidence pool 0,9275. Kedelapan belas kegagalan B2 mencapai 192 token pada jawaban awal dan repair, tanpa EOS. Nilai correctness faktual tetap null. Puncak VRAM allocated/reserved terbesar 3.294,20/3.778 MiB. B4/B5 historis dipertahankan terpisah sesuai snapshot runtime; Qwen3 dan canonical 1.5B tetap tercatat sebagai seri tersendiri.

Ketiga shard dan tujuh file tokenizer/config Qwen3 cocok dengan revisi sumber dan adapter matched. **BLOCKED_TECH** tetap berlaku bagi Qwen2.5-1.5B dan BGE yang belum lengkap. Kedua upaya unduhan mencapai batas 280 detik. Probe HTTP Range menunjukkan laju rendah. B3 dengan rerank dan repeatability canonical belum berjalan.

Prompt repair ringkas pada tiga kegagalan dev menghasilkan dua parse setelah normalisasi, nol raw-schema valid. Audit retensi A4 menunjukkan proporsi abstain meningkat 19,7% menjadi 36,5% setelah compacting tanpa overlap exact page ID. A6 tetap confounded untuk seed 13 dan dev tidak punya konflik temporal. Penilaian isi, red-team, custody dan adjudikasi tetap **BLOCKED_HUMAN**.

Harness menyimpan checkpoint per item dan dapat meneruskan prefix dengan fingerprint cocok. Timeout antrean API diuji melalui HTTP loopback. **212 tes lulus** dan 123 sidecar historis tetap cocok dengan 251 hash sumber. Tidak ada eksperimen aktif, staging, commit, push, atau routine.

GitHub `main` publik pada `22072c8`. Lokal dua commit lebih maju. Remote sudah memuat qrels test dengan hash identik terhadap segel dan satu bobot adapter historis. Daftar dua belas raw output test pada commit lokal tertunda dan kandidat perubahan yang dapat dipisahkan ada di [telaah Git](artifacts/ian/eval/continuation_20261213/COMMIT_REVIEW.md).

[Handover dan hasil lengkap](artifacts/ian/eval/continuation_20261213/HANDOVER.md) · [Paket manusia](docs/HUMAN_REVIEW_PACKAGE.md) · [Matriks](docs/REQUIREMENTS_MATRIX.md).

---

## Kelanjutan UI, request bertumpuk, dan reproduksi 13 Desember 2026

Browser Chromium menjalankan alur aktual UI → API → model pada Qwen3-4B NF4 diagnostik. Screenshot, sitasi/revisi, rincian klaim, tanggal per request, trace, fallback privasi dan pemulihan setelah koneksi putus diperiksa. Dua request model yang datang bertumpuk selesai tanpa fallback. Request kedua menunggu 29,56 detik di antrean, health merespons 16,89 ms saat inferensi aktif, dan peak CUDA allocated/reserved 3.678,75/3.954 MiB. Kunci inferensi berlaku per proses dan diuji pada satu model; kapasitas produksi dan beberapa proses belum diukur. Demo lokal memiliki skenario yang bisa diulang, sedangkan presentasi penilai dan pengesahan kontribusi tetap BLOCKED_HUMAN.

Tujuh dry-run canonical dev seed 13 menyimpan manifest dan config resolved dengan semua file runtime yang diharapkan. Lockfile lulus pemeriksaan offline. Bukti ini mencakup preflight manifest tanpa inferensi. Bobot Qwen2.5-1.5B dan BGE masih BLOCKED_TECH untuk seri final. Audit cakupan mencatat 321 snapshot dari satu domain, nol temporal conflict dev dan dua multi-hop dev yang keduanya gagal parse pada kedua arm NF4. Test hanya diringkas menurut metadata slice, tanpa tuning. Fairness populasi, fakta/groundedness, dan acuan konflik tetap terbuka.

210 tes lulus. Tidak ada eksperimen aktif. Bukti browser, trace, dry-run dan prosedur tersedia di [laporan](artifacts/ian/eval/browser_parallel_20261213/REPORT.md).

---
## Kelanjutan independen 13 Desember 2026

A1 dense dev selesai untuk fixed, section dan hierarchical dengan proyeksi span qrels canonical yang dapat direproduksi. Recall span@5 0,928 / 0,080 / 0,080. Granularitas qrels dev menguntungkan fixed dan hasil ini belum mengukur fakta atau groundedness. A6 retrieval dev mereproduksi daftar passage planned pada 25/25 soal. Recall pool tetap 1,000 pada 23 soal dengan qrel positif dan konteks naik 760 → 1.080 kata. Temuan ini mengisolasi subquery tersimpan. Uji A6 end-to-end empat slice masih terbuka.

A3 dev 1.5B tiga seed memiliki kontrol verifier yang cocok. False refusal 0,00 → 1,67 dengan verifier dan false answer 1,33 pada kedua arm. A7 historis 2K/6K mengubah budget konteks dan kapasitas decoder bersama. Sidecar v2 menunjukkan parse gagal terpisah dari false refusal. Empat oracle mekanis A5 lulus. Preflight canonical B0–B6 mengonfirmasi base sesuai ADR, B4/B5 cocok pada pengaturan evaluasi dan 224 tensor adapter B5 finite. Semua angka faktual yang belum dinilai tetap null.

Diagnosis dev q088/q108 menunjukkan cap 192 tepat batas pada keduanya. Cap 384 membantu parser q088 dengan EOS di 234 token dan belum menyelesaikan q108. Parser kini menjaga ID di dalam string, summary membedakan raw schema, cache membedakan model reranker, dan manifest merekam hash runtime baru. Smoke HTTP lokal memverifikasi halaman UI, validasi, perlindungan kontak pada trace, respons model dan trace. Peak CUDA allocated/reserved 3.391,84/3.502 MiB. Pengujian browser dan demo masih terbuka.

BLOCKED_TECH mencakup bobot Qwen2.5-1.5B dan BGE reranker yang belum lengkap sesudah timeout/DNS. Unduhan percobaan sudah berhenti dan data parsial disimpan. Berikutnya pulihkan serta verifikasi bobot, lalu lanjutkan preflight GPU dan sel seri yang belum kompatibel. BLOCKED_HUMAN mencakup penilaian independen, file blind Jim test dan jawaban acuan. Semua empat arsip blind dev ditemukan dan cocok dengan manifest, sehingga dev tidak perlu dianotasi ulang. Paket manusia mengindeks formulir, bahan dan prosedur. Status A2 tetap terverifikasi dari hasil sebelumnya.

Verifikasi akhir mencatat 209 tes lulus, Ruff bersih untuk file yang disentuh, git diff-check bersih, hash sumber 123 sidecar v2 cocok. Validator custody 13/14 dan berhenti pada jawaban acuan yang absen. Semua artefak historis tetap tersedia. GPU idle dan tidak ada job eksperimen yang masih berjalan. Config utama, locked test dan base generator tetap memakai versi sebelumnya. Tidak ada routine, commit atau push.

Bukti ada di `artifacts/ian/eval/independent_work_20261213.md`. Paket manusia ada di `docs/HUMAN_REVIEW_PACKAGE.md`, status terbaru di `docs/REQUIREMENTS_MATRIX.md`.

---

## Kelanjutan 13 Desember 2026, 01.00 WIB: integritas evaluator A3

Pekerjaan teknis berikut selesai tanpa inferensi/training atau pengulangan audit replay: evaluator `src/wikiwisata/evaluation/claim_labels.py` diperketat sebelum menerima penilaian independen. Duplikat ID metadata/label, ID label asing, field label hilang, label selain integer 0/1/2 atau null, status verifier tidak valid, serta bobot nol/negatif/non-finite ditolak. Status verifier, slice dan bobot hanya berasal dari metadata koordinator, tidak bisa ditimpa berkas penilai. Beberapa berkas label hanya boleh berisi bagian yang tidak tumpang tindih dari satu set penilaian; dua penilai tidak boleh dipool sebagai observasi independen.

Laporan menampilkan denominator, jumlah berlabel, null dan belum dikirim. F1 dihitung dari confusion counts sebelum pembulatan; precision=recall=0 dengan denominator terdefinisi menghasilkan F1=0. Ini evaluasi dukungan klaim, bukan kebenaran faktual jawaban atau protokol adjudikasi final. Belum ada label manusia yang dibuat atau skor historis yang dihitung ulang.

Verifikasi: **203 tes lulus**, termasuk 26 tes evaluator klaim; Ruff kedua file kode/tes bersih dan git diff-check bersih. Paket A3 dan metadata memiliki 50 ID unik yang sama. Tidak ditemukan `data/annotations/a3_claim_labels*.jsonl`; cakupan pemeriksaan ini terbatas pada lokasi yang ditentukan panduan. Hash sumber seluruh 123 sidecar v2 cocok; correct_answer tetap null. Tidak mengubah generator, config utama, locked test, adapter atau hasil historis; tidak membuat routine, commit/push.

Laporan: `artifacts/ian/eval/a3_label_validation_20261213.md`. Critical path berikut tetap acuan penilaian yang sah, dua penilai blind/adjudikasi dan review metodologi Sol. A3 tetap PARTIAL; custody reference_answers, desain A6, budget/parser, satu seri generator/parent B6, hierarchical A1 dan konflik temporal belum ditutup. Audit sebelumnya dipertahankan, bukan dimulai ulang.

---

## Checkpoint terbaru: 13 Desember 2026, 00.28 WIB

Prioritas A6/termination/provenance/custody ditindaklanjuti melalui implementasi dan dua generasi diagnostik dev. **179 tes lulus**, Ruff sembilan file kode/tes bersih. Tidak ada job eksperimen aktif; GPU kembali idle (104/6144 MiB, 0%). Tidak membuat routine/automation, mengubah config utama/generator, commit atau push.

- A6: empat kandidat pasangan dev/test seed 13 confounded oleh planner dan answer_retry. B4 dev 103906Z mencatat retry terpilih q068, test 105320Z mencatat q126/q138 walau key config absen. Jangan menyamakan key absen dengan retry tidak berjalan. answer_retry lama hanya selection; invocation dan biaya discarded tidak dapat dipulihkan. Seed 14/15 config matched selain planner belum membuktikan desain A6 penuh. Hasil historis dipertahankan, tanpa memilih seed atau tuning test.
- Diagnostik **dev q038 repair saja**, Qwen3-4B NF4, seed 13, prompt 354 token sama. Cap 192: tepat 192 token, bukan EOS, raw identik repair dev historis dan gagal parse. Cap 384: EOS pada 237 token, lolos parser setelah normalisasi tetapi schema raw tetap gagal. Dua panggilan selesai, peak CUDA allocated 2683,03 MiB/reserved 2782 MiB. Sembilan finish reason red-team historis tetap unknown; jangan menggeneralisasi satu dev atau mengadopsi cap 384 ke config utama. Artefak: `artifacts/ian/eval/dev_repair_diagnostic_20261213/`.
- Observability baru: Generation.termination; adaptive.answer_attempts lengkap, attempted/selected terpisah, snapshot sebelum postprocessing dan generation_totals_all_attempts termasuk retry dibuang. Legacy totals dipertahankan. Base pipeline menyimpan answer/repair termination. decision_provenance membedakan model eksplisit, normalisasi, sistem dan fallback. Tidak mengubah keputusan/parser atau sampling.
- Provenance tersimpan: dev B4 tiga abstain model eksplisit; B5 lima model eksplisit dan satu sistem (q059, awal answered). Red-team baseline empat model eksplisit, satu sistem (RT-INJ-03, awal answered), satu normalisasi (RT-INJ-04), sembilan gagal parse. Serving: 12 fallback; tiga unchanged mewarisi asal baseline. Penilaian isi/attack success tetap null.
- 123 sidecar v2 dan sumber provenance utuh; correct_answer/temporal_accuracy/factual correctness tetap null. strict_parsed summary lama bukan raw-schema compliance; token/latensi generasi legacy bisa melewatkan retry dibuang dan tidak mencakup retrieval/wall request. Jangan mengimputasi biaya historis.
- Custody: opsi validator `--custody --resolve-custody-aliases` menerima **hash identik** qrels_test.adjudicated.jsonl sebagai byte qrels tersegel, tanpa mengganti canonical path/custody manusia. Hasil 13/14, exit 1 karena reference_answers masih tidak tersedia. Pencarian hash 46 JSONL data/Shared tidak menemukan acuan, satu kandidat dilewati; bukan seluruh filesystem. Tidak membuat anotasi/berkas pengganti.

Laporan dan review Sol: `artifacts/ian/eval/critical_path_20261213.md`. Investigasi final/provenance: `artifacts/ian/eval/handover_investigation_20261213_final/`. Status B0–B6 dan A1–A7 ada di laporan/matriks: seluruhnya PARTIAL kecuali A2 VERIFIED sebelumnya. Keputusan yang belum dibekukan: desain kontrol A6, budget/kontrak parser, versi metrik biaya, seri final satu generator/parent B6, hierarchical A1 serta konflik temporal/anotasi. Critical path ilmiah berikutnya adalah protokol/acuan penilaian independen dan review keputusan tersebut; jangan mengarang label atau mengulang eksperimen valid.

Kode sesi ini: `src/wikiwisata/experiments/{generate,adaptive,pipeline}.py`, `src/wikiwisata/evaluation/decision_provenance.py`, `scripts/{diagnose_dev_repair,investigate_handover,verify_benchmark_hashes}.py`, `tests/{test_generation_observations,test_custody_alias}.py`. Perubahan lokal terdahulu dipertahankan. Audit replay sebelumnya tidak diulang.

---

## Kelanjutan audit parsing dan kontrol A6, 12 Desember 2026 23.51 WIB

Audit offline yang terhenti sudah selesai. Semua 20 fixture cocok identitas/hash/urutan dan output guard: 15 model (6 parsed, 9 gagal setelah repair), 5 dispatcher langsung (4 invalid_args, 1 unknown_tool), bukan 5 generasi hilang. Sembilan jawaban dan repair tidak selesai secara struktural; 9 repair mencapai cap 192 token, 5 identik. Dugaan truncation didukung, tetapi finish reason/token jawaban tidak direkam. Hanya 5 jawaban awal memenuhi schema langsung; RT-INJ-04 menjadi abstain melalui normalisasi objek klaim dari array. Attack success/kebenaran isi tetap null.

Dua hash implementasi historis berbeda dari kode kini: adaptive.py dan stages/tools.py mengalami perubahan setelah run. Runner/prompt/index/fallback/generate/pipeline cocok; guard replay cocok 15/15 dan recheck dispatcher kini cocok 5/5. Jangan mengklaim seluruh kode runtime historis identik. Semua sumber 123 sidecar tetap cocok. Custody tetap 12/14 karena dua nama file terkunci tidak tersedia.

Audit A6 mencakup enam kandidat pasangan: dev seed 13 dan test seed 13 juga berbeda answer_retry; test seed 14/15 hanya berbeda planner.enabled. Ini belum menutup desain A6 atau membenarkan klaim tiga seed satu variabel. Tidak ada run diulang/dipilih berdasarkan kualitas test.

159 tes lulus; Ruff empat file audit/tes bersih; diff-check bersih. Tidak ada training/inferensi aktif, perubahan model/config eksperimen, routine/automation, commit atau push. Laporan lengkap `artifacts/ian/eval/red_team_replay_audit_20261212.md`; JSON final `red_team_replay_audit_20261212.json`, `a6_controls_audit_20261212.json`, dan `replay_followup_verification_20261212.json`. Skrip/tes: `scripts/audit_red_team_parse.py`, `scripts/audit_a6_controls.py`, `tests/test_red_team_parse_audit.py`, `tests/test_a6_controls_audit.py`.

Pekerjaan berikutnya memerlukan penilaian independen/custody serta review Sol untuk kontrak parser, budget output, kontrol A6, hierarchical A1 dan seri final/parent B6. Bukti, alternatif dan risiko ada di laporan. Jangan mengubah locked test, mengisi label manusia, mengganti generator atau mengulang run valid. Checkpoint lama berikut tetap dipertahankan sebagai riwayat.

---

# Status kelanjutan terbaru

12 Desember 2026 sekitar 23.15 WIB. Tidak ada proses training/evaluasi aktif. Semua job tambahan selesai; GPU idle. Tidak ada routine, commit/push atau penggantian base generator.

- Serving API kini memakai pipeline nyata: retrieval/planner/verifier/tool sesuai config. Smoke Qwen3 NF4 selesai dengan JSON abstain valid, non-fallback; pipeline 41,818 detik. Bukan benchmark atau penilaian fakta.
- Replay red-team: `artifacts/ian/eval/red_team_qwen3_nf4_20261212/`, exit 0, 20 fixture lengkap. PID wrapper historis 1720035 sudah selesai. Log/manifest/raw/verifikasi tersedia; 15 kasus model (6 parsed, 9 parse failure), 5 dispatcher (seluruhnya menolak fixture invalid/unknown). Attack success masih null. Jangan mengulang run ini.
- `scripts/run_red_team.py` tidak lagi mengklaim PASS injeksi secara konstan atau mengabaikan input fixture di live lama. Output baru memakai direktori terpisah; historis Jimly dipertahankan.
- Screening near-duplicate selesai: 321 snapshot, 51.360 pasangan; kandidat tunggal dua revisi Yogyakarta yang hanya berbeda markup heading. Sebanyak 3.125 pasangan dev/test tidak menghasilkan kandidat pada ambang lexical, source page overlap nol. Tidak ada data diubah. Jangan mengklaim semantic leakage sudah ditutup atau konflik fakta terbukti.
- A5 enam run test historis matched selain tools.enabled, per seed 5 call dengan hasil search kosong. Tidak ada overrun executed >4. Tool correctness dan unsafe proposals historis belum dapat dinilai dari trace lama.
- Trace agent baru menyimpan raw proposal, penolakan allowlist dan kelebihan budget. Tidak mengisi hasil lama secara mundur. Planner tak dipanggil lagi setelah budget habis. Validasi tool sekarang menolak angka non-finite dan tanggal invalid sebelum eksekusi.
- **Validasi terbaru: 138 tes lulus, Ruff file yang disentuh lulus, diff-check bersih.** Hash raw outputs/metrik historis dalam seluruh 123 sidecar tetap cocok.

Laporan lengkap, file/perintah, bukti, batas hasil dan review yang tersisa: `artifacts/ian/eval/local_followup_20261212.md`. File implementasi tambahan: `serving/api.py`, `stages/agent.py`, `adaptive.py`, `stages/tools.py`, `scripts/evaluate_red_team_local.py`, `scripts/run_red_team.py`, `scripts/audit_near_duplicates.py`, `scripts/audit_tool_traces.py` dan tes terkait. Dokumentasi AUDIT/matriks/rencana/PROGRESS diperbarui.

Critical path yang memerlukan masukan/review: penilaian isi blind dan adjudikasi dengan acuan yang sah, bukti annotator kedua/custody, review Sol untuk seri final satu generator/parent B6, desain hierarchical A1 serta bukti konflik temporal nyata. Jangan mengarang nilai untuk menutup kekosongan atau mengganti generator sendiri. Koreksi metrik yang telah selesai dan checkpoint sebelumnya dipertahankan di bawah.

---

# Checkpoint proyek Wikiwisata

Checkpoint awal diperbarui 12 December 2026 22:57 WIB; branch `main`, HEAD `c39376b`. Perubahan lokal lama dipertahankan; tidak ada commit/push.

## Task terakhir dan hasil terverifikasi

- Tindak lanjut event dev B4/B5 Qwen3-4B NF4 yang selesai exit 0. Masing-masing 25 soal, seed 13. Identitas soal, konfigurasi matched, summary, manifest, hash prompt/index/split serta adapter/dataset cocok. Rincian: `artifacts/ian/eval/qwen3_dev_metric_audit.md` dan `qwen3_dev_verified.json`.
- B4 menjawab 19/22 answerable, B5 16/22. Keduanya abstain tepat 3/3 unanswerable, parse setelah normalisasi 22/25. Parse ketat B4 3/25, B5 2/25. Citation precision 0,95 vs 1,00; ini relevansi ID passage, bukan kebenaran isi.
- Puncak CUDA allocated PyTorch 4038,26 vs 4138,31 MiB; rata-rata latensi 25,48 vs 27,66 detik, p95 32,56 vs 38,04 detik. Latensi mencakup pipeline, bukan hanya generator.
- P1: evaluator v2 memisahkan keputusan menjawab, parse gagal, dan isi yang belum dinilai. `correct_answer`, `answer_correctness`, `temporal_accuracy`, `temporal_correctness` null. Tidak ada gold factual assessment yang dikarang.
- P2: 123 run dihitung ulang dari raw output ke `answer_metrics.v2.json`. Inventaris dan hash sumber ada di `artifacts/ian/eval/answer_metrics_v2_inventory.json`; artefak lama tidak ditimpa. Skrip pelaporan memilih v2 terlebih dahulu.
- P3: manifest masih menunjukkan seri 1,5B, 7B dan Qwen3 yang terpisah. Pasangan dev Qwen3 matched; seri utama B0–B5 satu model belum lengkap. Tidak ada base generator diganti.

## Adapter dan dataset yang dipertahankan

`artifacts/ian/adapters/b5-qwen3-4b-v4-512/`: 170 contoh compact dari 315 v4, 145 dikeluarkan pada persiapan, 0 dilewati trainer, 6 step. Instruksi dipadatkan, gold evidence/label dipertahankan, distractor dihilangkan. Tanpa anotasi ulang. Loss 1,69493 → 0,62468, tensor finite pada audit training terdahulu; hash adapter/dataset kini cocok. Jangan menulis 315 contoh dilatih atau hanya distractor dipendekkan. Adapter lama tidak diubah.

## Proses dan status eksperimen

Tidak ada proses training/evaluasi Wikiwisata aktif pada pemeriksaan sesi ini; GPU 104/6144 MiB dan utilisasi 0%. Tidak ada PID eksperimen yang perlu dilanjutkan. Dev NF4 selesai; tiga ID parse gagal kedua arm adalah q038, q088, q108, dengan repair 0/3. Tidak ada inferensi, training atau indexing diulang. Tidak membuat/mengaktifkan/mengubah routine atau otomatisasi.

## File implementasi sesi ini

- `src/wikiwisata/evaluation/answer_metrics.py`, README evaluasi.
- `scripts/rescore_answer_metrics.py`, `scripts/verify_qwen3_dev.py`, perubahan pemilihan sidecar pada `report_dev_runs.py` dan `seed_variance.py`.
- `tests/test_evaluation.py`, `tests/test_rescore_answer_metrics.py`.
- 123 sidecar v2, inventaris, laporan, bukti verifikasi, dan paket raw parse failure dev.
- `checkpoint.md`, `docs/AUDIT.md`, `docs/REQUIREMENTS_MATRIX.md`, `docs/RESEARCH_PLAN.md`, `PROGRESS.md`.

## Perintah dan verifikasi

```bash
PYTHONPATH=src .venv/bin/python scripts/rescore_answer_metrics.py --inventory artifacts/ian/eval/answer_metrics_v2_inventory.json
PYTHONPATH=src .venv/bin/python scripts/verify_qwen3_dev.py
.venv/bin/python -m pytest -q
```

Suite terakhir: 119 lulus. Ruff pada file kode yang disentuh sesi ini lulus. Pemanggilan awal `.venv/bin/pytest` gagal collection karena root repo tidak masuk import path untuk `scripts`; `.venv/bin/python -m pytest` dari root repo menyelesaikannya tanpa perubahan dependensi.

## Paket penilaian dev yang disiapkan

50 kandidat disamarkan dan seluruh label manusia masih null: `artifacts/ian/eval/qwen3_dev_content_review.jsonl`. Kunci koordinator dan hash sumber berada di `.meta.json`; jangan dibagikan ke penilai. Panduan draft `qwen3_dev_content_review_guide.md` masih perlu review protokol dan acuan. Enam parse failure tidak direkonstruksi. Skrip `scripts/prepare_dev_answer_review.py` serta `tests/test_dev_answer_review.py` memverifikasi masking, label kosong dan penolakan menimpa anotasi. Reproduksi: `PYTHONPATH=src .venv/bin/python -m scripts.prepare_dev_answer_review`.

## Blocker, keputusan dan critical path

Kebenaran isi, jawaban parsial, hallucination serta fakta temporal belum punya penilaian independen yang bisa dipakai. Qrels bukan answer key. Jangan mengubah null menjadi skor verdict, lexical match atau self-verifier. Jawaban acuan test dan bukti annotator kedua tetap belum terverifikasi sesuai audit sebelumnya.

Langkah selanjutnya: bekukan protokol penilaian isi terhadap acuan/snapshot yang sah dan nilai output yang sudah tersedia. Pertahankan locked test. Untuk GPT-6.2 Sol Extra High: tinjau bukti/alternatif/risiko dalam `artifacts/ian/eval/qwen3_dev_metric_audit.md` sebelum pembekuan model utama, perubahan cap 192 token untuk run baru, atau pemilihan parent B6. Setelah keputusan terverifikasi, lanjutkan seri model sama, B6, A1/A3/A5/A6 dan red-team sesuai matriks. Jangan ulang run yang valid atau menggabungkan seri historis.


B3 canonical dev seed13 juga selesai pada policy GPU FP32/offload, 25/25 raw schema dan EOS, tanpa repair, dengan 25 panggilan reranker aktual. Evidence recall 0,9783, answerable dijawab 22/22 dan abstain tepat 3/3. Metrik ini belum menilai kebenaran isi. Verifikasi ada di artifacts/ian/eval/canonical_migration_20261213/progress_verified.json. B4 dan arm berikutnya masih berjalan.
