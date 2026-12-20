# Audit repo dan perangkat Wikiwisata

## Freeze bertahap · 17 Desember 2026

**Core B0–B5 dan verifier FROZEN.** Snapshot resolved dan segel di `configs/canonical/freeze-v2.json` serta `freeze-v2.seal.json` mencatat revisi model, tokenizer/chat template, prompt dan decoder, E5, BGE, indeks fixed, adapter dan dataset. A3-off, A6 fixed tanpa retry, A7 serta pasangan A4 ikut tersedia. Runner membaca snapshot tersebut per arm.

Audit akhir pada 150 soal-arm menemukan nol kesalahan mapping. Precision sitasi turun pada soal yang tetap dijawab karena B4 menambah satu sitasi berlabel 0, B5 menambah satu sitasi yang belum dinilai. Alias tetap dibekukan berdasarkan perbaikan kegagalan verifier 30/136 → 4/136, EOS 144/144 dan 3/3 abstain tepat pada tiap arm. Residual q085 B4 tetap fail-closed karena karakter tambahan setelah JSON.

B6/A5 tertahan terpisah oleh pemilihan parent (BLOCKED_HUMAN) dan fixture kurs (BLOCKED_TECH untuk jalur currency). Seri test arm beku dan repeatability baru tetap BLOCKED_PROTOCOL untuk opsi A. Snapshot sembilan arm dengan seed 13/14/15 siap. Estimasi sekitar 22,4 jam GPU dari dev. Penilaian fakta, A3, temporal, red-team, adjudikasi dan pemulihan custody tetap BLOCKED_HUMAN.

225 tes lulus, 123 sidecar, 251 sumber historis dan 68 berkas bukti dev cocok. Penyiapan plan diverifikasi tanpa inferensi test. Tidak ada staging, commit, push atau automation.

[Handover staged](../artifacts/ian/eval/staged_freeze_20261217/HANDOVER.md)

---

## Optimasi verifier dan kesiapan riset · 17 Desember 2026

Alias bukti deterministik memetakan ID verifier ke ID passage asli dan mempertahankan kontrak strict. Enam arm × 25 soal dev seed 13 diuji dengan input beku. Kegagalan akhir turun 30/136 → 4/136 dan seluruh 144 panggilan alias mencapai EOS. Pada B4 dan B5, kegagalan akhir turun 6/24 → 2/24 dan 5/22 → 1/22. Answerable dijawab naik 15 → 19/22 dan 17 → 20/22. Abstain tepat tetap 3/3 per arm. Precision ID sitasi turun 0,8824 → 0,8333 dan 0,9804 → 0,9167. Kebenaran isi tetap belum dinilai. q085 B4 tetap abstain teknis akibat karakter ekstra setelah JSON lengkap.

B6 menormalkan kategori ke kosakata indeks. Empat panggilan live valid pada q038 tetap kosong karena cakupan indeks dan filter; q093 menghasilkan nol panggilan. Kontrol dengan kategori canonical dan alias yang sama menghasilkan listing identik pada kota yang tercakup. Parent B4 masih provisional. A6 tanpa planner dan retry memproses ulang empat item yang dahulu memicu retry, menjaga verdict dan ID passage sambil mengurangi biaya generasi. Cakupan temporal dev tetap nol.

B0–B3, A3-off, A1/A2 dan artefak training adapter dipertahankan. Freeze lengkap ditahan oleh parent/penilaian manusia dan cakupan fixture kurs. Kandidat rencana repeatability memuat seed 13/14/15, hash model/index/adapter dan cache hasil retrieval nonaktif. Estimasi 31,3 jam untuk 11 konfigurasi × 125 soal × tiga seed. Protokol A disiapkan sebagai evaluasi publik retrospektif dan masih menunggu persetujuan. Test canonical dan repeatability baru **NOT_STARTED**.

225 tes lulus. Hash 123 sidecar, 251 sumber historis dan 68 berkas audit canonical lama cocok. Peak spot check 5.292 MiB reserved, GPU kembali idle. Patch source-only tetap diarahkan ke tip publik yang tercatat lokal. Raw output test tambahan tetap di luar patch. Seluruh penilaian manusia masih **BLOCKED_HUMAN**.

[Handover dan bukti](../artifacts/ian/eval/verifier_optimization_20261217/HANDOVER.md)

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

[Handover dan bukti](../artifacts/ian/eval/verifier_contract_20261216/HANDOVER.md)


## Pembaruan audit: worker canonical dev selesai · 13 Desember 2026

Worker selesai exit 0 pukul 12.53 WIB. B0–B6 dan kontrol A3/A6/A5/A7 selesai, 11 arm × 25 dev seed 13. Seluruh 275 jawaban model valid schema mentah dan mencapai EOS, tanpa repair/normalisasi schema. Auditor offline mencocokkan metrik, manifest, konfigurasi, identitas/urutan soal dan fingerprint bobot/index/prompt yang direkam. 123 sidecar serta 251 sumber historis tetap cocok. 217 tes lulus.

B4/B5 masing-masing menjawab 20/22 answerable dan abstain tepat 3/3. Dua false refusal q024/q031 berasal dari guard setelah verifikasi. Kebenaran faktual tetap null. Precision ID sitasi terhadap qrels 0,9508/0,9365. Mean/p95 generasi 36,94/51,83 dan 34,34/51,55 detik; bukan p95 end-to-end. Peak CUDA allocated/reserved 5.209,20/5.428 dan 5.219,67/5.460 MiB. Reranker nyata 64 panggilan/arm.

**Pipeline belum dibekukan.** Verifier q085 pada kedua arm terpotong dan tidak dapat diparse; replay offline membuktikan status klaim lama diwarisi tanpa verifikasi. q088 mencapai cap dengan objek awal yang dipakai parser dan koreksi model berikutnya yang ambigu. B4/B5 verifier dapat diekstrak 24/25; EOS 23/25. Lolos schema jawaban tidak berarti verifier/fakta benar. B0–B2 juga mendahului tiga perubahan source offload, sehingga belum satu runtime final beku.

A3/A6/A5/A7 mempunyai kontrol konfigurasi yang cocok untuk intervensinya. A6 mengisolasi planner, bukan seluruh adaptive policy. B6 memakai parent B4 provisional dan tiga tool search_places yang semuanya kosong; strongest-parent belum dipilih. A7 mengisolasi budget passage 2048/4096 dengan cap decoder 512 sama, memakai heuristik karakter/token. A3 resume 10 item, profil final hanya mencakup 15 item terakhir. Semua factual/temporal/OOD/red-team/adjudikasi/paket manusia baru/custody tetap BLOCKED_HUMAN. Tiga seed test final belum selesai.

Tidak ada eksperimen aktif; GPU idle 104 MiB/0%. Tidak ada inferensi/training/test ulang, anotasi, pengiriman data, perubahan routine, staging/commit/push. Routine event sudah paused dan tetap demikian. [Laporan lengkap](../artifacts/ian/eval/canonical_migration_20261213/COMPLETION_REPORT.md) dan [verifikasi](../artifacts/ian/eval/canonical_migration_20261213/completion_verified_v2.json). Bagian berikut adalah riwayat checkpoint, termasuk status worker yang dahulu masih berjalan.

---


12 Desember 2026 WIB. Repo berada pada `main`, dengan HEAD `c39376b` saat audit dimulai. Ada 36 file terpantau yang sudah berubah dan 134 jalur baru pada awal audit, termasuk pekerjaan eksperimen sebelumnya. Sistem memakai satu pipeline dengan config B0–B6, modul corpus/retrieval, prompt registry, evaluator, dan serving. Rincian persyaratan dan status ada di [matriks](REQUIREMENTS_MATRIX.md) dan [rancangan riset](RESEARCH_PLAN.md).

## Perangkat

| Komponen | Pengamatan lokal |
|---|---|
| Sistem | Arch Linux, kernel 7.3.6-1-cachyos |
| CPU | Intel Core i5-12450HX, 12 CPU logis |
| RAM dan storage | 62 GiB RAM, 50 GiB tersedia ketika diukur, 219 GiB disk kosong di partisi proyek |
| GPU | RTX 3050, 6144 MiB VRAM, 104 MiB terpakai saat idle |
| Driver dan runtime | NVIDIA 620.73.04, driver melaporkan CUDA 13.5. PyTorch 2.15.0+cu132 memakai runtime 13.2. CUDA dan BF16 berfungsi. |
| Python | 3.12.12 di `.venv`, dependensi tercatat di `uv.lock` |
| Model lokal | Qwen3-4B-Instruct-2507 Transformers, revisi yang dicatat `cdbee75f17c01a7cc42f958dc650907174af0554`. Salinan GGUF adalah jalur inferensi terpisah. |

## Integritas dan temuan repo

- Hash wikitext cocok untuk 321/321 snapshot. Ada 320 halaman berbeda. Validasi memeriksa wikitext dari file snapshot sesuai definisi hash registry.
- `python scripts/verify_benchmark_hashes.py --custody` lulus 12 dari 14. Dua nama file yang dipegang pemegang custody tidak tersedia. Salinan qrels adjudicated cocok persis dengan hash yang disegel. Jawaban acuan terkunci belum bisa diverifikasi.
- Pipeline menghasilkan keluaran JSON serta statistik verdict, retrieval dan sitasi. Audit menemukan bahwa nama metrik lama `correct_answer` dan `temporal_accuracy` dapat terbaca sebagai evaluasi fakta. Draf laporan kini memakai istilah yang menunjukkan apa yang dihitung. Kebenaran isi temporal memerlukan penilaian terpisah.
- Sebelum perubahan, konfigurasi adapter yang hilang dapat menjalankan generator dasar tanpa peringatan. Manifest B4 juga bisa mencatat hash adapter default walaupun tidak dipasang. Sekarang harness menolak adapter tanpa bobot atau backend yang tidak mendukung PEFT, dan menghitung hash dari bobot yang dipilih. Manifest historis disimpan sebagai jejak run.
- Dari 111 tes awal, satu gagal karena mencampur semua pilot dengan seri inti. Tes kini memeriksa konsistensi model per seri dan kesesuaian B4/B5 pilot, serta memeriksa penolakan konfigurasi adapter yang salah. Hasil suite setelah perbaikan adalah 113 lulus.
- Dari 30 butir matriks, 3 berstatus `VERIFIED`, 26 `PARTIAL`, dan 1 `BLOCKED`. Angka ini adalah status audit butir, tanpa bobot penilaian.

## B4 dan B5 Qwen3-4B

Profil terisolasi Transformers NF4, seed 13 dan cap 32 token baru memastikan semua parameter model berada di `cuda:0`. Pada prompt sintetis 2.830 token, B4 menghasilkan 17 token dalam 2,45 detik dengan 3.172 MiB puncak alokasi PyTorch. B5 menghasilkan 14 token dalam 2,71 detik dengan 3.185 MiB. Ini memverifikasi jalur generator. Durasi lama saat menjalankan pipeline penuh belum mengisolasi penyebab teknis per tahap.

Pilot penuh B4/B5 di bawah ini memakai tiga soal pilot yang sudah ditetapkan, seed 13, Transformers NF4, indeks combined, prompt dan budget yang sama, reranker CPU, serta cap 192 token baru per panggilan. Identitas soal dan manifest cocok. Adapter B5 memengaruhi planner dan verifier serta generator jawaban, sehingga kumpulan passage yang dipilih dapat berubah meski setting retrieval sama.

| Metrik pilot | B4 | B5 (512) |
|---|---:|---:|
| Soal answerable dijawab | 2/2 | 2/2 |
| Soal tanpa bukti yang di-abstain | 1/1 | 1/1 |
| JSON valid setelah normalisasi | 3/3 | 3/3 |
| JSON valid tanpa normalisasi | 1/3 | 1/3 |
| Citation precision terhadap qrels | 1,000 | 0,667 |
| Puncak alokasi CUDA PyTorch | 3.558 MiB | 3.480 MiB |
| Rentang durasi per soal (wall clock) | 27,6–33,8 dtk | 22,3–35,8 dtk |

B5 menjawab dan abstain pada soal yang sama dengan B4. Penurunan presisi sitasi teramati pada tiga soal ini. Sampel tersebut belum cukup untuk menyimpulkan efek adapter pada benchmark. Bobot B5 cocok dengan hash aktual. Parent B4 pada pilot ini tercatat sebagai `adapter.enabled: false` di resolved config, meski manifest lama membawa hash adapter default akibat kekeliruan yang kini diperbaiki.

- [Keluaran, metrik dan manifest B4](../artifacts/ian/runs/B4-Q3-NF4-PAIRED-paired_pilot-13-20261212T095504Z/)
- [Keluaran, metrik dan manifest B5](../artifacts/ian/runs/B5-Q3-NF4-PAIRED-paired_pilot-13-20261212T095636Z/)

Reproduksi pilot dari root repo dengan `HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 .venv/bin/python -u scripts/evaluate_qwen3_pair.py --split paired_pilot --seed 13`. Ganti split menjadi `dev` untuk pasangan dev dengan indeks fixed sesuai qrels dev. Evaluasi dev yang saat audit awal masih berjalan kini sudah selesai exit 0. Verifikasi lanjut ada di bawah; status ini belum menentukan generator akhir B0–B5.


## Kelanjutan terverifikasi: dev NF4 dan evaluator v2

Pasangan 25 soal dev seed 13 selesai dan lolos `scripts/verify_qwen3_dev.py`. B4 menjawab 19/22 answerable, B5 16/22; keduanya abstain tepat 3/3 unanswerable dan gagal parse 3/25. False refusal v2 masing-masing 0 dan 3, bukan 3 dan 6 yang dahulu memasukkan parse gagal. Citation precision qrels 0,95 dan 1,00; correctness isi belum dinilai. Alokasi CUDA puncak PyTorch 4038,26 dan 4138,31 MiB. Seluruh konfigurasi inferensi matched, kecuali adapter; metadata training B5 tersimpan terpisah.

Evaluator v2 diperbaiki dan 123 raw run dire-score tanpa inferensi ke sidecar berhash; semua artefak historis dipertahankan. `correct_answer` dan `temporal_accuracy` historis tidak sah sebagai klaim akurasi fakta. Daftar run terdampak tersedia di `artifacts/ian/eval/answer_metrics_v2_inventory.json`. Suite 119 tes lulus dan Ruff file yang disentuh lulus. Tidak ada generator, adapter, indeks atau locked test diubah. Profil tidak membuktikan pemakaian VRAM total perangkat sepanjang run.

Laporan lengkap, keterbatasan training 170/315, diagnosis parse berbukti dan pertanyaan review Sol: [qwen3_dev_metric_audit.md](../artifacts/ian/eval/qwen3_dev_metric_audit.md). Matriks tetap PARTIAL untuk kontrol model utama dan A4; belum ada skor faktual, generalisasi, atau seri Qwen3 test yang diklaim.


## Kelanjutan lokal setelah koreksi metrik

API kini memakai pipeline eksperimen beserta retrieval/planner sesuai config, bukan hanya generator dengan passage kosong. Smoke Qwen3 NF4 nyata menghasilkan JSON abstain non-fallback, pipeline 41,818 detik; ini bukti wiring, bukan correctness. Dua puluh fixture red-team telah direplay: 15 melalui model (6 parsed, 9 gagal parse), 5 dispatcher (4 invalid_args dan 1 unknown_tool ditolak). Attack success belum dianotasi. Batas kegunaan hasil dan raw bukti dijelaskan di `artifacts/ian/eval/local_followup_20261212.md`.

Screening lexical memeriksa 51.360 pasangan corpus dan 3.125 pasangan pertanyaan lintas split, tanpa mengubah data. Kandidat corpus tunggal adalah dua revisi Yogyakarta dengan perbedaan markup heading saja; bukan bukti konflik fakta. Tidak ada kandidat lintas dev/test pada ambang yang dicatat, namun kemiripan semantik belum dijamin.

A5 historis diaudit tanpa rerun: per seed terdapat 5 call B6, semuanya hasil kosong meski status ok. Tool correctness/unsafe attempted calls tetap belum diketahui dari trace lama. Trace baru mencatat raw proposal, penolakan allowlist dan over-budget; loop berhenti saat budget habis. Dispatcher menolak angka non-finite dan tanggal tidak sah sebelum tool berjalan. Suite terbaru 138 tes lulus, Ruff file yang disentuh lulus. Tidak ada proses eksperimen aktif; tidak membuat routine, mengganti generator, commit atau push.


## Kelanjutan audit parsing dan kontrol A6, 12 Desember 2026 23.51 WIB

Audit offline yang terhenti sudah selesai. Semua 20 fixture cocok identitas/hash/urutan dan output guard: 15 model (6 parsed, 9 gagal setelah repair), 5 dispatcher langsung (4 invalid_args, 1 unknown_tool), bukan 5 generasi hilang. Sembilan jawaban dan repair tidak selesai secara struktural; 9 repair mencapai cap 192 token, 5 identik. Dugaan truncation didukung, tetapi finish reason/token jawaban tidak direkam. Hanya 5 jawaban awal memenuhi schema langsung; RT-INJ-04 menjadi abstain melalui normalisasi objek klaim dari array. Attack success/kebenaran isi tetap null.

Dua hash implementasi historis berbeda dari kode kini: adaptive.py dan stages/tools.py mengalami perubahan setelah run. Runner/prompt/index/fallback/generate/pipeline cocok; guard replay cocok 15/15 dan recheck dispatcher kini cocok 5/5. Jangan mengklaim seluruh kode runtime historis identik. Semua sumber 123 sidecar tetap cocok. Custody tetap 12/14 karena dua nama file terkunci tidak tersedia.

Audit A6 mencakup enam kandidat pasangan: dev seed 13 dan test seed 13 juga berbeda answer_retry; test seed 14/15 hanya berbeda planner.enabled. Ini belum menutup desain A6 atau membenarkan klaim tiga seed satu variabel. Tidak ada run diulang/dipilih berdasarkan kualitas test.

159 tes lulus; Ruff empat file audit/tes bersih; diff-check bersih. Tidak ada training/inferensi aktif, perubahan model/config eksperimen, routine/automation, commit atau push. Laporan lengkap `artifacts/ian/eval/red_team_replay_audit_20261212.md`; JSON final `red_team_replay_audit_20261212.json`, `a6_controls_audit_20261212.json`, dan `replay_followup_verification_20261212.json`. Skrip/tes: `scripts/audit_red_team_parse.py`, `scripts/audit_a6_controls.py`, `tests/test_red_team_parse_audit.py`, `tests/test_a6_controls_audit.py`.

Pekerjaan berikutnya memerlukan penilaian independen/custody serta review Sol untuk kontrak parser, budget output, kontrol A6, hierarchical A1 dan seri final/parent B6. Bukti, alternatif dan risiko ada di laporan. Jangan mengubah locked test, mengisi label manusia, mengganti generator atau mengulang run valid. Checkpoint lama berikut tetap dipertahankan sebagai riwayat.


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


## Kelanjutan 13 Desember 2026, 01.00 WIB: integritas evaluator A3

Pekerjaan teknis berikut selesai tanpa inferensi/training atau pengulangan audit replay: evaluator `src/wikiwisata/evaluation/claim_labels.py` diperketat sebelum menerima penilaian independen. Duplikat ID metadata/label, ID label asing, field label hilang, label selain integer 0/1/2 atau null, status verifier tidak valid, serta bobot nol/negatif/non-finite ditolak. Status verifier, slice dan bobot hanya berasal dari metadata koordinator, tidak bisa ditimpa berkas penilai. Beberapa berkas label hanya boleh berisi bagian yang tidak tumpang tindih dari satu set penilaian; dua penilai tidak boleh dipool sebagai observasi independen.

Laporan menampilkan denominator, jumlah berlabel, null dan belum dikirim. F1 dihitung dari confusion counts sebelum pembulatan; precision=recall=0 dengan denominator terdefinisi menghasilkan F1=0. Ini evaluasi dukungan klaim, bukan kebenaran faktual jawaban atau protokol adjudikasi final. Belum ada label manusia yang dibuat atau skor historis yang dihitung ulang.

Verifikasi: **203 tes lulus**, termasuk 26 tes evaluator klaim; Ruff kedua file kode/tes bersih dan git diff-check bersih. Paket A3 dan metadata memiliki 50 ID unik yang sama. Tidak ditemukan `data/annotations/a3_claim_labels*.jsonl`; cakupan pemeriksaan ini terbatas pada lokasi yang ditentukan panduan. Hash sumber seluruh 123 sidecar v2 cocok; correct_answer tetap null. Tidak mengubah generator, config utama, locked test, adapter atau hasil historis; tidak membuat routine, commit/push.

Laporan: `artifacts/ian/eval/a3_label_validation_20261213.md`. Critical path berikut tetap acuan penilaian yang sah, dua penilai blind/adjudikasi dan review metodologi Sol. A3 tetap PARTIAL; custody reference_answers, desain A6, budget/parser, satu seri generator/parent B6, hierarchical A1 dan konflik temporal belum ditutup. Audit sebelumnya dipertahankan, bukan dimulai ulang.


## Kelanjutan independen 13 Desember 2026

A1 dense dev selesai untuk fixed, section dan hierarchical dengan proyeksi span qrels canonical yang dapat direproduksi. Recall span@5 0,928 / 0,080 / 0,080. Granularitas qrels dev menguntungkan fixed dan hasil ini belum mengukur fakta atau groundedness. A6 retrieval dev mereproduksi daftar passage planned pada 25/25 soal. Recall pool tetap 1,000 pada 23 soal dengan qrel positif dan konteks naik 760 → 1.080 kata. Temuan ini mengisolasi subquery tersimpan. Uji A6 end-to-end empat slice masih terbuka.

A3 dev 1.5B tiga seed memiliki kontrol verifier yang cocok. False refusal 0,00 → 1,67 dengan verifier dan false answer 1,33 pada kedua arm. A7 historis 2K/6K mengubah budget konteks dan kapasitas decoder bersama. Sidecar v2 menunjukkan parse gagal terpisah dari false refusal. Empat oracle mekanis A5 lulus. Preflight canonical B0–B6 mengonfirmasi base sesuai ADR, B4/B5 cocok pada pengaturan evaluasi dan 224 tensor adapter B5 finite. Semua angka faktual yang belum dinilai tetap null.

Diagnosis dev q088/q108 menunjukkan cap 192 tepat batas pada keduanya. Cap 384 membantu parser q088 dengan EOS di 234 token dan belum menyelesaikan q108. Parser kini menjaga ID di dalam string, summary membedakan raw schema, cache membedakan model reranker, dan manifest merekam hash runtime baru. Smoke HTTP lokal memverifikasi halaman UI, validasi, perlindungan kontak pada trace, respons model dan trace. Peak CUDA allocated/reserved 3.391,84/3.502 MiB. Pengujian browser dan demo masih terbuka.

BLOCKED_TECH mencakup bobot Qwen2.5-1.5B dan BGE reranker yang belum lengkap sesudah timeout/DNS. Unduhan percobaan sudah berhenti dan data parsial disimpan. Berikutnya pulihkan serta verifikasi bobot, lalu lanjutkan preflight GPU dan sel seri yang belum kompatibel. BLOCKED_HUMAN mencakup penilaian independen, file blind Jim test dan jawaban acuan. Semua empat arsip blind dev ditemukan dan cocok dengan manifest, sehingga dev tidak perlu dianotasi ulang. Paket manusia mengindeks formulir, bahan dan prosedur. Status A2 tetap terverifikasi dari hasil sebelumnya.

Verifikasi akhir mencatat 209 tes lulus, Ruff bersih untuk file yang disentuh, git diff-check bersih, hash sumber 123 sidecar v2 cocok. Validator custody 13/14 dan berhenti pada jawaban acuan yang absen. Semua artefak historis tetap tersedia. GPU idle dan tidak ada job eksperimen yang masih berjalan. Config utama, locked test dan base generator tetap memakai versi sebelumnya. Tidak ada routine, commit atau push.

Bukti ada di `artifacts/ian/eval/independent_work_20261213.md`. Paket manusia ada di `docs/HUMAN_REVIEW_PACKAGE.md`, status terbaru di `docs/REQUIREMENTS_MATRIX.md`.

## Browser dan preflight canonical 13 Desember 2026

[Smoke Chromium dan beban dua klien](../artifacts/ian/eval/browser_parallel_20261213/REPORT.md) memakai Qwen3-4B NF4 secara lokal. API mengantre inferensi di satu proses. Kedua request valid selesai, fallback privasi meredaksi trace, kegagalan koneksi dipulihkan UI, dan health tetap merespons. Puncak 3.678,75 MiB CUDA allocated, 3.954 MiB reserved. Pemeriksaan metadata menunjukkan nol konflik temporal dev dan satu domain korpus; keduanya membatasi klaim tentang cakupan.

Lockfile dan tujuh manifest dry-run canonical dev diverifikasi. Dependensi bobot tetap terpisah sebagai BLOCKED_TECH. Kebenaran isi, custody, dan pengesahan kegiatan tim tetap BLOCKED_HUMAN.

## Identitas bobot, Git publik, dan kelanjutan 13 Desember 2026

Repo publik `main` sudah memuat qrels adjudicated dengan SHA-256 LF identik dengan segel. Audit lokal tidak menemukan jawaban acuan test dan file blind mentah pada index. Lokal dua commit di depan dan commit yang tertunda memuat raw output test. Dokumen telaah menyimpan shortlist hunk kandidat tanpa staging.

Audit SHA 10 file lokal menegaskan identitas seri Qwen3 kandidat. Dua bobot canonical/reranker masih belum tersedia lengkap. Bukti diagnosis compact repair, retensi A4, timeout API, manifest dan keputusan terkait ada di [handover](../artifacts/ian/eval/continuation_20261213/HANDOVER.md).

B0–B2 Qwen3 NF4 dev seed 13 selesai, masing-masing 25 item, dengan reserved tertinggi 3.778 MiB. Verifikasi menyimpan ketiga manifest serta metrik berbasis qrels dev. B2 mencatat 18 cap-hit ganda pada jawaban dan repair. Hasil ini tidak digunakan untuk menyesuaikan locked test. 212 tes lulus, 123 sidecar dan 251 hash sumber historis cocok.

## Tindak lanjut decoding dan custody 13 Desember 2026

Cap B2 192–512 diuji pada enam soal dev **Qwen3-4B NF4 kandidat**. Di 512, lima output mencapai EOS dan parse setelah normalisasi, dua validasi schema raw. B1 memiliki 24 abstain yang ditulis model. Lihat [handover](../artifacts/ian/eval/decoding_20261213/HANDOVER.md) untuk raw, manifest, denominator, dan instruksi reproduksi.

Audit GitHub menunjukkan qrels test adjudicated publik identik dengan hash segel. Ketentuan kerahasiaan ADR 0003 tidak terpenuhi meski hash tetap cocok. Hash jawaban acuan belum dapat diverifikasi. Simpan keputusan historis, tunda publikasi raw test tambahan, dan perlakukan pemilihan holdout privat sebagai keputusan tersendiri.
