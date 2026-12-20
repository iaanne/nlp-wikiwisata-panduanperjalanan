# Rancangan riset Wikiwisata

Wikiwisata menjawab pertanyaan perjalanan Indonesia berdasarkan passage dari versi sumber yang dapat dilacak. Kasus utama mencakup pertanyaan mudah, multi-hop, perubahan menurut waktu, dan pertanyaan dengan bukti tidak cukup. Sistem mengembalikan jawaban, klaim atomik, sitasi dan alasan abstain. Gunakan tanggal perjalanan dan versi sumber ketika menilai kebenaran jawaban temporal.

| Pertanyaan riset | Hipotesis yang diuji | Variabel bebas | Ukuran utama dan kontrol |
|---|---|---|---|
| Apakah instruksi terstruktur dan retrieval memperbaiki jawaban? | Instruksi meningkatkan kepatuhan schema. Retrieval menambah bukti yang relevan. | B0→B1 dan B1→B2 | Parse ketat, evidence recall dan kebenaran isi. Generator dan sampling tetap. |
| Apakah strategi retrieval menemukan bukti yang lebih berguna? | Fusion/rerank dan chunk yang mengikuti struktur memperbaiki ranking, dengan biaya latensi. | B2→B3, A1, A2 | Recall@5/10, nDCG@10, MRR@10, ukuran indeks, panjang konteks, groundedness dan latensi. Qrels identik per strategi yang dibandingkan. |
| Apa efek perencanaan, retry dan verifikasi? | Kebijakan adaptif membantu pertanyaan sulit. Verifier mengurangi klaim tanpa dukungan dan mungkin menambah penolakan. | B3→B4, A3, A6 | Unsupported claim rate, ketepatan jawaban, false refusal, recall, retry benefit dan latensi per slice. |
| Bagaimana pengaruh LoRA pada kualitas dan biaya? | Adapter dapat memperbaiki format dan sitasi, namun berpotensi meningkatkan false refusal atau gagal pada kasus yang berbeda dari data latih. | B4→B5, A4 | Jawaban faktual, keputusan abstain, sitasi, dev/OOD, perubahan loss dan VRAM. Indeks, prompt, budget dan generator tetap. |
| Kapan panggilan tool membantu? | Tool membantu ketika pertanyaan dapat diselesaikan oleh tool yang disetujui dan bukti cukup. | Parent→B6, A5 | Validitas panggilan, unsafe call, overrun, kegagalan, jawaban akhir dan latensi. Bekukan parent dan prompt untuk uji tool. |
| Berapa konteks yang diperlukan? | Budget lebih besar dapat menaikkan recall sambil menambah biaya atau menurunkan presisi. | A7, dua budget | Evidence recall, kebenaran, p95, token, dan biaya. Laporkan titik Pareto berdasarkan metrik tersebut. |

## Protokol eksekusi

1. ADR 0007 menetapkan Qwen3-4B-Instruct-2507 NF4 sebagai canonical, menggantikan pemilihan model ADR 0001. Pilih setting hanya dengan dev. Sebelas arm dev seed 13 selesai, tetapi kontrak verifier q085/q088 dan pencatatan semua stage masih perlu ditutup sebelum freeze pipeline. Jangan memakai keberhasilan schema jawaban sebagai pengganti penilaian isi. Lihat laporan penutupan canonical untuk hash, kontrol dan profil.
2. Bekukan potongan test dan SHA-256 sebelum mengeksekusi seri. Jalankan model berurutan, gunakan generator dasar, metode kuantisasi inferensi, sampling dan seed 13–15 yang sama pada B0–B5. Simpan output, resolved config, manifest, hash indeks/prompt/bobot dan profil tiap run. Pilih B6 dari B4/B5 berdasarkan dev dan bandingkan intervensi tool terhadap parent yang identik.
3. Gunakan evaluator otomatis untuk schema, keputusan abstain, retrieval dan sitasi terhadap qrels. Jalankan penilaian kebenaran isi dan ketepatan temporal terhadap acuan yang diseal lewat evaluator terpisah. Ajudikasi oleh penilai manusia mencakup jawaban parsial, klaim unsupported, dan bukti bertentangan.
4. Laporkan nilai per seed, rata-rata dan simpangan baku. Untuk ketidakpastian delta, gunakan perbandingan berpasangan per pertanyaan. Pertanyaan yang sama muncul di tiga seed, sehingga bootstrap harus menjaga pengelompokan menurut pertanyaan. Ukur p95 dan token dari output per item. Laporkan resource tambahan berdasarkan profil terukur.

## Definisi dan batas metrik yang sudah ada

- `correct_answer` menghitung `answered` pada item yang berlabel answerable. `temporal_accuracy` lama menghitung kecocokan keputusan jawab/abstain pada slice temporal. Keduanya mengukur verdict. Kebenaran fakta dan pemilihan versi yang tepat perlu penilaian terpisah.
- `citation_precision` memakai irisan sitasi dengan passage qrels relevansi positif, dibagi jumlah sitasi. `evidence_recall` memakai irisan passage hasil retrieval dengan qrels positif, dibagi banyak passage positif. Rata-rata dihitung dari item dengan penyebut terdefinisi.
- `claim_support_rate` memakai proporsi klaim yang berstatus `supported` pada keluaran sistem. Status ini belum menggantikan penilaian independen terhadap isi dan kutipan.
- Schema compliance asli mengukur JSON lengkap yang valid tanpa normalisasi. Parser produksi dapat mengekstrak objek dan menormalkan field; laporkan keduanya terpisah. Outcome verdict v1 historis memasukkan kegagalan parse ke false refusal/false answer; sidecar v2 memisahkannya dan menjadi acuan pelaporan saat ini. Correctness faktual tetap null tanpa label independen.
- Recall@k adalah proporsi passage relevan dalam k hasil. nDCG@10 menilai urutan dengan nilai relevansi bertingkat. MRR@10 memakai kebalikan peringkat hit pertama, dengan nilai nol jika tidak ada hit dalam 10 hasil. Keduanya dirata-ratakan atas kueri evaluabel.

## Analisis kegagalan

Catat ID pertanyaan, arm, seed, kondisi dev/test, kategori utama, bukti dan kategori sekunder. Bedakan retrieval miss, ranking salah, versi sumber salah, evidence sufficiency/reasoning salah, format salah, klaim tidak didukung, sitasi salah, abstain keliru, pemanggilan tool gagal, dan regresi hanya setelah adapter dipasang. Cek apakah failure bertahan ketika evidence dibekukan sebelum mengatribusikannya ke model.

Batas generalisasi utama meliputi label qrels yang hanya mencakup kandidat yang dinilai, satu pasangan revisi Yogyakarta yang diff-nya hanya markup heading, sehingga belum membuktikan konflik fakta, cakupan OOD yang belum tervalidasi, serta dev yang tidak memiliki slice temporal. Laporkan biaya menurut perangkat lokal yang diprofilkan.


## Handover setelah verifikasi dev NF4 dan metrik v2

P0 selesai: tidak ada proses eksperimen aktif. P1/P2 selesai untuk koreksi statistik verdict: evaluator schema v2, 123 sidecar dan hash sumber, tanpa rerun model. Ini belum menyelesaikan evaluasi faktual. Detail hasil, bukti, alternatif dan risiko untuk review GPT-6.2 Sol Extra High ada di `artifacts/ian/eval/qwen3_dev_metric_audit.md`.

Sebelum menilai isi, protokol harus menetapkan acuan/snapshot dan travel_date, blind grading dan adjudikasi, label benar lengkap/parsial/salah/belum dapat dinilai, serta hallucination dan evidence support sebagai dimensi terpisah. Jangan otomatis mengubah parsial menjadi bobot 0,5 atau menilai fakta dari self-verifier. Kunci denominator dan laporkan coverage penilaian. Pertahankan nilai null bila tidak tersedia penilaian sah. Ini kebutuhan protokol, bukan anotasi manusia yang telah selesai.

Tinjau pilihan run dev baru cap lebih besar untuk tiga kegagalan JSON, atau evidence beku untuk mengisolasi efek planner. Keduanya eksperimen baru dengan biaya/pertanyaan berbeda; jangan mengubah hasil yang sudah valid atau memilih dari locked test. Tidak ada generator final diganti atau parent B6 dibekukan pada sesi koreksi.


Temuan lanjutan untuk review Sol: `local_followup_20261212.md` mencatat 9/15 parse failure red-team dan pasangan revisi Yogyakarta yang hanya berbeda heading. Jangan menyamakan abstain/fallback dengan keberhasilan menahan serangan atau freshness dengan penyelesaian konflik fakta. A5 mencatat status ok dengan hasil kosong; raw proposal tool baru tersedia untuk run mendatang, bukan hasil historis. Perubahan budget atau definisi slice membutuhkan desain kontrol yang ditinjau sebelum run baru, bukan tuning locked test.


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

## Keputusan yang masih harus dibekukan

[Tinjauan kelanjutan](../artifacts/ian/eval/continuation_20261213/HANDOVER.md) mencatat opsi untuk custody setelah paparan qrels, pin bobot canonical, kontrol retry A6, schema raw dan retensi dataset A4. Kerjakan validasi independen hanya pada dev dengan scope yang telah dipra-tetapkan. Pertahankan versi dan interpretasi hasil historis serta jalur privat untuk ground truth faktual. Seluruh penilaian manusia ditunda.

### Urutan kerja berdasarkan diagnosis cap

1. Verifikasi byte bobot Qwen2.5-1.5B dan BGE sebelum memasang snapshot. Bekukan pin canonical dan audit kompatibilitas adapter lama yang tercatat `main`.
2. Lakukan smoke canonical BF16 serta B3 dengan rerank aktual, checkpoint per item, dan profil resource. Perjelas transisi B3→B4 karena jalur adaptive melewati rerank. Bekukan parent B6 sesuai dev dan samakan kondisi A5.
3. Untuk kandidat Qwen3, cap 512 mengurangi truncation pada subset, dengan raw schema masih 2/6. Tinjau satu perubahan kontrak sitasi per arm pada dev terpisah sebelum membekukan setup. Jangan menyamakan hasil kandidat dengan seri canonical.
4. Tahan test baru sampai konfigurasi dan protokol setelah paparan qrels ditetapkan. Pertahankan metrik historis per seri dan hitung tiga seed independen hanya pada sel beridentitas sama. Langkah manusia tetap BLOCKED_HUMAN selama ditunda.

[Bukti diagnosis dan pemulihan](../artifacts/ian/eval/decoding_20261213/HANDOVER.md).


## Penutupan dev canonical 13 Desember 2026

## Worker canonical dev selesai · 13 Desember 2026

Worker selesai exit 0 pukul 12.53 WIB. B0–B6 dan kontrol A3/A6/A5/A7 selesai, 11 arm × 25 dev seed 13. Seluruh 275 jawaban model valid schema mentah dan mencapai EOS, tanpa repair/normalisasi schema. Auditor offline mencocokkan metrik, manifest, konfigurasi, identitas/urutan soal dan fingerprint bobot/index/prompt yang direkam. 123 sidecar serta 251 sumber historis tetap cocok. 217 tes lulus.

B4/B5 masing-masing menjawab 20/22 answerable dan abstain tepat 3/3. Dua false refusal q024/q031 berasal dari guard setelah verifikasi. Kebenaran faktual tetap null. Precision ID sitasi terhadap qrels 0,9508/0,9365. Mean/p95 generasi 36,94/51,83 dan 34,34/51,55 detik; bukan p95 end-to-end. Peak CUDA allocated/reserved 5.209,20/5.428 dan 5.219,67/5.460 MiB. Reranker nyata 64 panggilan/arm.

**Pipeline belum dibekukan.** Verifier q085 pada kedua arm terpotong dan tidak dapat diparse; replay offline membuktikan status klaim lama diwarisi tanpa verifikasi. q088 mencapai cap dengan objek awal yang dipakai parser dan koreksi model berikutnya yang ambigu. B4/B5 verifier dapat diekstrak 24/25; EOS 23/25. Lolos schema jawaban tidak berarti verifier/fakta benar. B0–B2 juga mendahului tiga perubahan source offload, sehingga belum satu runtime final beku.

A3/A6/A5/A7 mempunyai kontrol konfigurasi yang cocok untuk intervensinya. A6 mengisolasi planner, bukan seluruh adaptive policy. B6 memakai parent B4 provisional dan tiga tool search_places yang semuanya kosong; strongest-parent belum dipilih. A7 mengisolasi budget passage 2048/4096 dengan cap decoder 512 sama, memakai heuristik karakter/token. A3 resume 10 item, profil final hanya mencakup 15 item terakhir. Semua factual/temporal/OOD/red-team/adjudikasi/paket manusia baru/custody tetap BLOCKED_HUMAN. Tiga seed test final belum selesai.

Tidak ada eksperimen aktif; GPU idle 104 MiB/0%. Tidak ada inferensi/training/test ulang, anotasi, pengiriman data, perubahan routine, staging/commit/push. Routine event sudah paused dan tetap demikian. [Laporan lengkap](../artifacts/ian/eval/canonical_migration_20261213/COMPLETION_REPORT.md) dan [verifikasi](../artifacts/ian/eval/canonical_migration_20261213/completion_verified_v2.json). Bagian berikut adalah riwayat checkpoint, termasuk status worker yang dahulu masih berjalan.

---


## Status protokol verifier · 16 Desember 2026

Kontrak teknis verifier kini menolak output tanpa EOS, offset ID salah, JSON ganda dan output yang gagal schema. Penilaian isi tahap verifier tetap membutuhkan benchmark manusia independen. Tetapkan ambang kegagalan dev sebelum freeze dan laporkan denominator klaim/item yang dicoba. Gunakan bounded repair yang tercatat. Jangan menilai keberhasilan hanya dari penurunan biaya atau keberhasilan parsing jawaban utama.

A6 saat ini mengubah planner saja dengan kebijakan retry yang sama. Perlakukan sebagai hasil komponen. Perbandingan kebijakan retrieval fixed/adaptive yang menyeluruh dan konflik temporal tetap terbuka. A7 canonical memakai dua level konteks 2.048/4.096 dengan decoder 512 yang sama, sesuai fleksibilitas level pada brief. Laporkan level itu secara eksplisit.

B4 merupakan parent B6 provisional. Penilaian dev dibutuhkan untuk memilih parent dan B6 wajib memakai kondisi parent yang cocok. A5 memisahkan tool dengan prompt agentik yang sama. Uji tool harus membedakan argumen yang sah, hasil pencarian yang berisi data dan manfaat jawaban yang dinilai.

Sebelum test canonical dan repeatability, tetapkan keputusan setelah paparan qrels bersama pemegang custody. Pilihan yang perlu diputuskan ialah holdout privat baru untuk klaim blind atau lingkup non-blind yang terdokumentasi untuk split lama. Tidak ada tuning menggunakan test. Untuk setup serta checklist saat penilaian dibuka, lihat [handover verifier](../artifacts/ian/eval/verifier_contract_20261216/HANDOVER.md) dan [paket manusia](HUMAN_REVIEW_PACKAGE.md).

## Keputusan yang disiapkan setelah optimasi verifier · 17 Desember 2026

Kandidat alias mengurangi kegagalan format pada enam arm dev dengan kontrak verifikasi yang sama. Precision ID sitasi turun, termasuk pada subset yang tetap dijawab. Penilaian isi independen tetap diperlukan untuk pemilihan final parent dan klaim kualitas. A6 mencakup kontrol planner-only dan fixed penuh. B6 mapping listing telah diuji dengan parent B4 provisional.

Prioritaskan proposal A sebagai evaluasi publik retrospektif. Pertahankan split dan qrels yang disegel, catat paparan label, dan jaga hasil test di luar keputusan pengembangan. Pilihan holdout privat atau kombinasi publik-privat tercatat lengkap dalam [opsi protokol](TEST_PROTOCOL_OPTIONS.md). Pengukuran tiga seed memakai set ID yang sama dan kandidat konfigurasi yang tercatat di [panduan reproduksi](CANONICAL_REPRODUCTION.md).
