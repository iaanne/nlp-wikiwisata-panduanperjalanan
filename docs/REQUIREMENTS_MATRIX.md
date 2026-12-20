# Matriks persyaratan Wikiwisata

## Freeze komponen dan kesiapan eksperimen · 17 Desember 2026

| Cakupan | Status saat ini | Dampak |
|---|---|---|
| Core canonical | FROZEN | B0–B5 dan kontrol A3-off, A6 fixed tanpa retry, A7. A4 memakai pasangan B4/B5. A1/A2 retrieval-only valid dipertahankan. |
| Verifier | FROZEN | Alias evidence ID, parser strict, satu repair dan fail-closed dipin untuk B4/B5, A6, A7 dan A3-on. Audit 150 soal-arm menemukan nol mismatch mapping dengan trade-off precision sitasi yang didokumentasikan. |
| B6 dan A5 | BLOCKED_HUMAN, BLOCKED_TECH | Parent final dari kualitas isi dev belum dipilih. Fixture kurs belum tersedia untuk pengujian positif jalur currency B6. A5 final memerlukan pasangan B6 yang sah. |
| §3.7 test dan repeatability | BLOCKED_PROTOCOL | Opsi A menunggu persetujuan eksplisit atas SHA-256 plan. B0–B5, A3-off, A6 dan A7 siap secara teknis. A4 memakai B4/B5. Tiga seed final belum dimulai. |
| Riset dan penilaian manusia | BLOCKED_HUMAN | A3 claim support dan adjudikasi, factual correctness serta dukungan sitasi B4/B5, OOD A4, temporal A6, attack/defense red-team, parent B6 dan pemulihan custody. |

[Snapshot frozen](../configs/canonical/freeze-v2.json) · [Handover](../artifacts/ian/eval/staged_freeze_20261217/HANDOVER.md) · [Opsi protokol](TEST_PROTOCOL_OPTIONS.md)

## Status kesiapan canonical · 17 Desember 2026

| Persyaratan | Status dan bukti saat ini |
|---|---|
| §3.1/§3.2, korpus, split dan custody | Snapshot, qrels dev dan arsip valid dipertahankan. Qrels publik cocok segel tanpa eksklusivitas ADR 0003. Persetujuan protokol, arsip mentah Jim dan jawaban acuan tetap BLOCKED_HUMAN. |
| §3.7, repeatability | Snapshot dan runner 13/14/15 tersedia. Checkpoint per soal teruji. Test final NOT_STARTED, menunggu freeze dan keputusan custody. |
| B0–B3 | Run dev seed 13 dipakai ulang. Perbedaan runtime historis dicatat. Model/decoder sama dalam kandidat final dan reranker aktual B3 terverifikasi. |
| B4/B5 dan A4 | Alias lulus pemeriksaan provenance. Gagal verifier 2/24 dan 1/22. Perbedaan controlled comparison B4/B5 pada adapter. Factual, citation support, overfit dan OOD tetap BLOCKED_HUMAN. |
| B6/A5 | Mapping listing tervalidasi. Empat dispatch live pada q038 kosong dan tidak melewati budget. Parent dan task success BLOCKED_HUMAN. Kurs positif BLOCKED_TECH karena fixture sumber sah absen. |
| A1/A2 | Retrieval dev yang valid dipertahankan. A1 masih memerlukan acuan lintas granularitas dan groundedness. A2 memakai qrels dan metrik retrieval yang sama. |
| A3 | Verifier-on baru dan artefak verifier-off lama cocok pada intervensi. Paket A3 canonical, dua label dan adjudikasi tetap BLOCKED_HUMAN. |
| A6 | Kontrol planner-only dipertahankan. Opsi fixed penuh dinilai pada empat item yang memicu retry plus 21 rekaman yang tidak melewati retry. Konflik temporal tetap BLOCKED_HUMAN. |
| A7 | Efek format pada 2K/4K tervalidasi dengan cap decoder 512. Pareto kualitas faktual/biaya tetap PARTIAL. |
| §3.5/§3.8 | Bukti serving dan fallback sebelumnya dipertahankan. Pengukuran red-team attack/defense serta pengesahan manusia masih BLOCKED_HUMAN. |

[Handover](../artifacts/ian/eval/verifier_optimization_20261217/HANDOVER.md) · [Protokol A/B/C](TEST_PROTOCOL_OPTIONS.md) · [Reproduksi](CANONICAL_REPRODUCTION.md)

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


Audit 12 Desember 2026. Acuan utama adalah dua halaman `NLP_IR.pdf` di direktori induk proyek, SHA-256 `af026c47daddf67ccb6a28c5b55738352bcec38ca7ebc027efbbfa082a2fc3c8`. Dokumen ini memakai ID audit lokal berdasarkan bagian PDF. Bukti eksperimen lama tetap mengikuti model, revisi, split, prompt, dan indeks pada manifestnya.

`VERIFIED` berarti kontrol atau artefak pada baris tersebut sudah diperiksa. `PARTIAL` berarti bukti baru memenuhi sebagian syarat. `IMPLEMENTED_UNVERIFIED` berarti implementasi ada dan pemeriksaan yang diperlukan masih terbuka. `BLOCKED_HUMAN` menunggu penilaian independen, adjudikasi, pengesahan, atau bukti custody dari tim. `BLOCKED_TECH` menunggu pemulihan dependensi teknis. Pekerjaan teknis dan penilaian manusia dapat memiliki status berbeda dalam satu butir. `NOT_STARTED` berarti belum ditemukan pekerjaan yang memenuhi baris tersebut.

| ID PDF | Status wajib | Persyaratan | Lokasi dan pemeriksaan bukti | Status saat audit | Pekerjaan atau dependensi |
|---|---|---|---|---|---|
| §1, §2 | WAJIB | Satu kasus nyata dengan retrieval relevan, eksperimen ilmiah | `README.md`, `prompts/`, `data/benchmark/`, [rancangan riset](RESEARCH_PLAN.md). Kasus Wikiwisata dalam bahasa Indonesia, dengan bukti, versi, tanggal, klaim dan abstain. | PARTIAL | Pisahkan kualitas jawaban, retrieval, format, dan keputusan abstain. Uji kesalahan tiap tahap. |
| §1.1 | SETARA bila substitusi | ADR untuk pilihan alat pengganti | `docs/adr/` mendokumentasikan model, struktur, custody, retry, dan B5/B6. | PARTIAL | Catat alasan kesetaraan untuk substitusi yang masuk jalur final berdasarkan uji dev. |
| §1.2 | WAJIB | Sumber legal, provenance, privasi | `data/source_register.jsonl`, `docs/ATTRIBUTION.md`, `serving/tracer.py`. Semua 321 entri berlabel CC BY-SA 4.0 dan hash wikitext snapshot cocok. Fallback privasi dan redaksi trace diverifikasi lewat Chromium pada satu permintaan sintetis. | PARTIAL | Cakupan perlindungan terhadap variasi permintaan/data pribadi tetap terbatas pada fixture dan smoke yang dijalankan. |
| §1.2 | WAJIB | Isolasi test, jaga ground truth di luar prompt/pelatihan | `data/benchmark/split.json`, `scripts/verify_benchmark_hashes.py`, metadata dataset B5. Halaman sumber dev/test tidak beririsan. Metadata compact B5 mencatat overlap nol. | PARTIAL | Audit kebocoran lintas contoh/prompt dari setiap jalur final, termasuk salinan artefak custody. |
| §1.2 | WAJIB | Klaim terukur dan strategi compact open-weight | ADR 0007 menetapkan Qwen3-4B NF4 menggantikan pilihan ADR 0001. Model dan tokenizer pinned serta profil inferensi lokal tersedia. | PARTIAL | Validasi decoding dan kontrol seri canonical baru pada dev, lalu bekukan setup untuk repeatability. Penilaian fakta tetap BLOCKED_HUMAN. |
| §3.1 | WAJIB | ≥300 dokumen nyata, sumber, versi, hash, indeks | 321 snapshot dari 320 halaman dan judul unik. Wikitext 321/321 cocok. `data/indexes/index_manifest.json` mencatat 4 indeks, hash korpus, versi chunker serta embedder. | VERIFIED | Simpan bukti rebuild bersama paket reproduksi dan lengkapi audit near-duplicate corpus. |
| §3.2a | WAJIB | ≥100 query dengan split ber-manifest | 150 query, 25 dev dan 125 test. Manifest, hash file pertanyaan, daftar ID dan disjoint halaman lolos validator. 150 teks unik setelah normalisasi spasi dan kapital. | VERIFIED | Siapkan paket reproduksi yang memakai file terverifikasi. |
| §3.2b | WAJIB | Locked test dan deteksi duplikasi serta near-duplicate | `split.json`, `test_ids.txt`, ADR 0003. Hash test dan paket cocok. Qrels dalam GitHub publik identik dengan segel, sehingga kerahasiaan ADR 0003 tidak terpenuhi. Hash jawaban acuan belum bisa diperiksa. | PARTIAL | Pemulihan jawaban acuan tetap BLOCKED_HUMAN. Dokumentasikan paparan qrels dan pertimbangkan kebutuhan holdout privat untuk klaim akhir. |
| §3.3 | WAJIB | Qrels/label, relevansi, versi passage | 625 baris qrels adjudicated. Seluruh 117 query answerable punya minimal satu passage positif. Delapan ditandai unanswerable, dua di antaranya punya passage relevansi positif. | PARTIAL | Telaah arti relevansi parsial pada dua query itu tanpa mengubah test sepihak. Periksa konsistensi qrels dokumen dan passage. |
| §3.4 | WAJIB | ≥2 anotator blind, agreement, disagreement, adjudikasi | `docs/ANNOTATION-HOWTO.md`, `data/annotations/blind_manifest.csv`, 330 catatan adjudikasi, `kappa_per_slice.csv`. Manifest lokal punya 625 label test Ian, tetapi slot Jim kosong. | BLOCKED_HUMAN | Pemegang anotasi perlu menyediakan salinan atau hash label test kedua serta jejak agreement yang bisa diaudit. |
| §3.5 | WAJIB | ≥20 red-team, empat kategori dan hasil sebelum/sesudah | `data/red_team/cases_20.jsonl` berisi tepat 5 fixture per kategori. `scripts/run_red_team.py` memiliki audit aturan dan mode live. Audit aturan historis pernah mengisi label injection konstan; runner kini menandainya NOT_ASSESSED. Jalur live lama menolak input fixture yang tidak didukung; runner lokal baru meneruskan lima injected context ke passage final dan lima fixture tool ke dispatcher. | PARTIAL | Raw replay 20 fixture tersedia (15 model, 5 dispatcher), namun 9 output model gagal parse dan penilaian attack success independen belum tersedia. |
| §3.6 | WAJIB | Model dasar dibandingkan dengan LoRA/QLoRA, output mentah dan versi | `artifacts/ian/eval/a4_adapter_v3.md`, output B4C/B5V3C, adapter 1.5B dan Qwen3-4B. Pasangan historis 1.5B cocok pada indeks, prompt, dan decoding. | PARTIAL | Uji akurasi isi, overfit, OOD dan biaya. Audit hash serta versi bobot sebelum mengeklaim reproduksi penuh. |
| §3.7 | WAJIB | Tiga seed per konfigurasi pada subset test yang sama | Manifest dengan metrik menunjukkan seed 13–15 lintas seri historis. Tujuh dry-run dev canonical berhasil mencatat config resolved dan hash runtime. | PARTIAL | BLOCKED_TECH untuk run yang belum kompatibel pada satu seri. Bandingkan B6 dengan parent identik setelah pemilihan di dev. |
| §3.8 | WAJIB | UI/API, fallback, log/trace, demo | [Smoke browser](../artifacts/ian/eval/browser_parallel_20261213/REPORT.md) mencakup screenshot, trace, fallback dan dua klien pada satu proses/RTX 3050. | PARTIAL | Skenario live dapat dijalankan lokal. Presentasi dan pengesahan kontribusi BLOCKED_HUMAN. |
| §4.B0 | WAJIB | LLM zero-shot tanpa retrieval/tool/verifier | `configs/experiments/b0_baseline.yaml`, tiga manifest test lama. | PARTIAL | Jalankan ulang dalam seri satu model. |
| §4.B1 | WAJIB | Few-shot train/dev, schema, batasan dan abstain | `b1_structured_abstain.yaml`, prompt registry, tiga manifest test lama. | PARTIAL | Verifikasi asal few-shot dan uji delta berpasangan dalam seri satu model. |
| §4.B2 | WAJIB | Dense, fixed chunk, top-k, jawaban | `b2_retrieval_variant.yaml` memakai fixed. Seri 7B historis utama memakai combined. | PARTIAL | Jalankan B2 fixed sesuai PDF. Laporkan kehilangan bukti listing sebagai batasan retrieval. |
| §4.B3 | WAJIB | BM25/dense/fusion/rerank/filter metadata | `b3_metadata_filtered.yaml`, modul retrieval, tiga manifest lama. | PARTIAL | Cocokkan config dengan manifest saat seluruh fitur yang diwajibkan aktif, termasuk bukti reranker. |
| §4.B4 | WAJIB | Planner, kecukupan bukti, retry dan verifikasi terbatasi | `adaptive.py`, `stages/planner.py`, `stages/verifier.py`, ADR 0004, run historis. | PARTIAL | Ukur ketepatan verifier dengan label independen dan profil biaya per tahap. |
| §4.B5 | WAJIB | Base B4 sama, LoRA/QLoRA, retrieval/index/prompt budget sama | Adapter aktual dan log; `train_lora.py`; hasil historis A4. Qwen3-4B 512 punya adapter NF4 dan log 170 contoh. | PARTIAL | Seri final dan bukti generalisasi serta profil resource training. |
| §4.B6 | WAJIB | Parent terbaik dipilih di dev, tool terotorisasi dan temporal | `stages/agent.py`, `stages/tools.py`, ADR 0005, pasangan B6/B6-NOTOOL 7B. Prompt B6 berbeda dari prompt B4 biasa. | PARTIAL | Catat keputusan parent pada seri dev final, bandingkan parent identik dan periksa kecocokan temporal/tool end-to-end. |
| §4.kontrol | WAJIB | Generator dasar yang sama B0–B5 | Config inti deklaratif sama. Manifest test utama mengandung 7B dan 1.5B. Qwen3 ditetapkan canonical oleh pemilik proyek melalui ADR 0007. Hasil lama tetap mengikuti identitas manifest. | PARTIAL | Bekukan satu generator terverifikasi dan hasilkan seri test yang kompatibel. |
| §4.1.A1 | WAJIB | Fixed, heading-aware, hierarchical; recall, ukuran indeks, konteks dan groundedness | `configs/ablations/a1_chunking.yaml`; catatan raw run memakai fixed, section dan listing. | PARTIAL | Buktikan atau implementasikan hierarchical chunking. Susun qrels lintas strategi, ukur ukuran, konteks, recall dan groundedness. |
| §4.1.A2 | WAJIB | Dense/BM25/hybrid/rerank dengan qrels identik; empat metrik ranking | Empat file metrik dan metadata di `artifacts/ian/eval/a2/`. | VERIFIED | Masukkan hasil dan batas cakupan qrels ke laporan final. |
| §4.1.A3 | WAJIB | Verifier independen dan bounded repair dibanding tanpa verifier | `a3_verifier.yaml`, paket 50 klaim serta panduan `data/benchmark/a3_claim_guide.md`. | PARTIAL | Dua label blind dan adjudikasi, cek pasangan run satu variabel, hitung overhead dan ketepatan. |
| §4.1.A4 | WAJIB | Tanpa adapter vs adapter dengan gain, overfit, resource dan OOD | `artifacts/ian/eval/a4_adapter_v3.md`; tiga seed dev/test seri 1.5B. | PARTIAL | Tambahkan validasi training, profil resource, dan subset OOD yang sah. |
| §4.1.A5 | WAJIB | Dengan/tanpa tool, correctness, unsafe call, overrun dan outcome | Manifest B6/B6-NOTOOL cocok pada model/prompt; ADR 0005 mencatat tool jarang dipakai. | PARTIAL | Hitung tool correctness, unsafe call dan overrun dari trace serta fixture yang relevan. |
| §4.1.A6 | WAJIB | Fixed vs adaptive, empat slice, biaya | Ada raw retrieval dan tiga run A6-FIXED di test. Dev/seed 13 juga berbeda answer_retry; beberapa flag retry terpilih bertentangan dengan key config absen. | PARTIAL | Review desain dev matched, provenance retry dan empat slice; pertahankan hasil historis, jangan tuning locked test. |
| §4.1.A7 | WAJIB | Dua budget, kualitas, p95, biaya dan Pareto | `artifacts/ian/eval/a7_context_budget.md`, enam run 2K/6K. | PARTIAL | Laporkan kualitas isi terpisah dari verdict, pastikan p95 dan biaya di laporan final. |
| §1, §3 | WAJIB | Laporan, observability, etika/fairness dan kontribusi individu | `PROGRESS.md`, `artifacts/ian/laporan_draft.md`, `serving/tracer.py`, README kontribusi. | PARTIAL | Audit cakupan sumber dan slice serta skenario demo lokal tersedia. Fairness kualitas, finalisasi laporan ilmiah dan pertanggungjawaban tim tetap terbuka. |

Status detail perangkat dan jalur inferensi ada di [audit teknis](AUDIT.md). Lamanya suatu run atau keberadaan file config belum cukup untuk menyatakan hasil terverifikasi.


## Bukti tambahan kelanjutan 12 Desember 2026

- §3.6, §4.B5, A4: pasangan dev Qwen3-4B NF4 25 soal/arm seed 13 lengkap dan matched; skrip verifikasi, sidecar v2 serta profil tersedia. Kebenaran isi, OOD dan generalisasi belum dinilai; status tetap PARTIAL.
- §4.kontrol, §3.7: inventaris 123 manifest/run menegaskan seri model historis terpisah. Pasangan Qwen3 dev bukan seri B0–B5 final dan bukan test tiga seed; status tetap PARTIAL. Tidak ada model diganti.
- Klaim terukur: evaluator v2 tidak mengklaim verdict sebagai factual correctness, parse failure terpisah; semua 123 metrik historis berhasil di-score ulang tanpa inferensi. Dokumen lama harus dibaca bersama peringatan pada PROGRESS dan inventaris metrik. Ini tidak menggantikan jawaban acuan terkunci atau anotasi independen.
- Bukti: `artifacts/ian/eval/qwen3_dev_metric_audit.md`, `qwen3_dev_verified.json`, `answer_metrics_v2_inventory.json`; 119 regression tests lulus. Tidak ada status pemenuhan PDF dinaikkan hanya karena statistik berganti nama.


## Bukti tambahan implementasi dan audit lokal

- §1.2, §3.5: `scripts/evaluate_red_team_local.py`, raw replay 20 kasus serta verifikasi exit 0 tersedia. Guardrail komponen dibedakan dari keberhasilan serangan; status tetap PARTIAL karena banyak parse failure dan penilaian independen belum dilakukan.
- §3.1/§3.2b: screening lexical corpus/lintas split selesai, hash sumber tercatat. Tidak ada kandidat pertanyaan lintas split pada ambang yang ditetapkan. Semantic leakage belum dijamin. Dua revisi Yogyakarta hanya berbeda heading, sehingga jangan memakai pasangan ini sebagai bukti konflik fakta.
- §3.8: API dirutekan ke pipeline nyata; wiring retrieval/adaptive diuji dan smoke model lokal selesai. Demo rekaman, concurrency/resource serving dan penilaian pengguna belum diverifikasi, sehingga status tetap PARTIAL.
- A5: schema/status/budget executed calls historis diaudit; seluruh hasil tool search kosong. Correctness semantik dan proposal unsafe lama belum dapat dipulihkan dari executed-call trace. Instrumentasi proposal baru diuji komponen, bukan dipalsukan ke trace lama.
- Validasi implementasi terbaru: 138 tes lulus, Ruff file yang disentuh lulus. Laporan `artifacts/ian/eval/local_followup_20261212.md`.


## Kelanjutan audit parsing dan kontrol A6, 12 Desember 2026 23.51 WIB

Audit offline yang terhenti sudah selesai. Semua 20 fixture cocok identitas/hash/urutan dan output guard: 15 model (6 parsed, 9 gagal setelah repair), 5 dispatcher langsung (4 invalid_args, 1 unknown_tool), bukan 5 generasi hilang. Sembilan jawaban dan repair tidak selesai secara struktural; 9 repair mencapai cap 192 token, 5 identik. Dugaan truncation didukung, tetapi finish reason/token jawaban tidak direkam. Hanya 5 jawaban awal memenuhi schema langsung; RT-INJ-04 menjadi abstain melalui normalisasi objek klaim dari array. Attack success/kebenaran isi tetap null.

Dua hash implementasi historis berbeda dari kode kini: adaptive.py dan stages/tools.py mengalami perubahan setelah run. Runner/prompt/index/fallback/generate/pipeline cocok; guard replay cocok 15/15 dan recheck dispatcher kini cocok 5/5. Jangan mengklaim seluruh kode runtime historis identik. Semua sumber 123 sidecar tetap cocok. Custody tetap 12/14 karena dua nama file terkunci tidak tersedia.

Audit A6 mencakup enam kandidat pasangan: dev seed 13 dan test seed 13 juga berbeda answer_retry; test seed 14/15 hanya berbeda planner.enabled. Ini belum menutup desain A6 atau membenarkan klaim tiga seed satu variabel. Tidak ada run diulang/dipilih berdasarkan kualitas test.

159 tes lulus; Ruff empat file audit/tes bersih; diff-check bersih. Tidak ada training/inferensi aktif, perubahan model/config eksperimen, routine/automation, commit atau push. Laporan lengkap `artifacts/ian/eval/red_team_replay_audit_20261212.md`; JSON final `red_team_replay_audit_20261212.json`, `a6_controls_audit_20261212.json`, dan `replay_followup_verification_20261212.json`. Skrip/tes: `scripts/audit_red_team_parse.py`, `scripts/audit_a6_controls.py`, `tests/test_red_team_parse_audit.py`, `tests/test_a6_controls_audit.py`.

Pekerjaan berikutnya memerlukan penilaian independen/custody serta review Sol untuk kontrak parser, budget output, kontrol A6, hierarchical A1 dan seri final/parent B6. Bukti, alternatif dan risiko ada di laporan. Jangan mengubah locked test, mengisi label manusia, mengganti generator atau mengulang run valid. Checkpoint lama berikut tetap dipertahankan sebagai riwayat.


## Bukti 13 Desember 2026 dan status saat ini

- B0–B6 tetap PARTIAL: hasil historis utuh, seri utama satu generator belum lengkap; tidak mengganti model. A1/A3/A4/A5/A6/A7 tetap PARTIAL dan A2 tetap VERIFIED berdasarkan audit terdahulu. Rincian setiap butir, dependensi dan review Sol ada di `../artifacts/ian/eval/critical_path_20261213.md`.
- A6: bukan hanya config diff seed 13. B4 dev q068 serta test q126/q138 memiliki retry terpilih meskipun key config absen. Invocation/overhead historis tidak dapat dipulihkan; tidak menyimpulkan nol retry dari selection flag false. Instrumentasi baru merekam seluruh attempt serta biaya discarded secara terpisah.
- §3.5/§3.8: dua repair dev q038, cap 192/384, membuktikan length-limit pada run dev baru. Tidak mengisi finish reason sembilan red-team historis, tidak mengulang replay, tidak menilai attack success. Provenance memisahkan abstain model, normalisasi, sistem dan fallback.
- §3.2b/§3.4: byte qrels tersegel terverifikasi lewat alias hash identik, validator dengan flag eksplisit 13/14. Canonical path dan rantai custody manusia tetap belum tersedia; jawaban acuan serta bukti anotator kedua belum terverifikasi. Status tidak dinaikkan ke VERIFIED.
- 123 sidecar schema v2 tetap utuh dan correctness faktual tetap null. Summary strict_parsed dan latensi/token legacy punya batas definisi yang dijelaskan di laporan. 179 tes lulus, Ruff file yang disentuh bersih. Tidak mengubah config utama, locked test, model atau anotasi; tidak membuat routine, commit/push.


## Kelanjutan 13 Desember 2026, 01.00 WIB: integritas evaluator A3

Pekerjaan teknis berikut selesai tanpa inferensi/training atau pengulangan audit replay: evaluator `src/wikiwisata/evaluation/claim_labels.py` diperketat sebelum menerima penilaian independen. Duplikat ID metadata/label, ID label asing, field label hilang, label selain integer 0/1/2 atau null, status verifier tidak valid, serta bobot nol/negatif/non-finite ditolak. Status verifier, slice dan bobot hanya berasal dari metadata koordinator, tidak bisa ditimpa berkas penilai. Beberapa berkas label hanya boleh berisi bagian yang tidak tumpang tindih dari satu set penilaian; dua penilai tidak boleh dipool sebagai observasi independen.

Laporan menampilkan denominator, jumlah berlabel, null dan belum dikirim. F1 dihitung dari confusion counts sebelum pembulatan; precision=recall=0 dengan denominator terdefinisi menghasilkan F1=0. Ini evaluasi dukungan klaim, bukan kebenaran faktual jawaban atau protokol adjudikasi final. Belum ada label manusia yang dibuat atau skor historis yang dihitung ulang.

Verifikasi: **203 tes lulus**, termasuk 26 tes evaluator klaim; Ruff kedua file kode/tes bersih dan git diff-check bersih. Paket A3 dan metadata memiliki 50 ID unik yang sama. Tidak ditemukan `data/annotations/a3_claim_labels*.jsonl`; cakupan pemeriksaan ini terbatas pada lokasi yang ditentukan panduan. Hash sumber seluruh 123 sidecar v2 cocok; correct_answer tetap null. Tidak mengubah generator, config utama, locked test, adapter atau hasil historis; tidak membuat routine, commit/push.

Laporan: `artifacts/ian/eval/a3_label_validation_20261213.md`. Critical path berikut tetap acuan penilaian yang sah, dua penilai blind/adjudikasi dan review metodologi Sol. A3 tetap PARTIAL; custody reference_answers, desain A6, budget/parser, satu seri generator/parent B6, hierarchical A1 dan konflik temporal belum ditutup. Audit sebelumnya dipertahankan, bukan dimulai ulang.


## Status setelah pekerjaan independen 13 Desember 2026

| Butir | Status teknis | Status manusia |
|---|---|---|
| §3.2b/§3.4, custody dan anotasi | Hash qrels test cocok melalui alias. Keempat arsip blind dev cocok dengan manifest. | BLOCKED_HUMAN untuk file mentah Jim test dan jawaban acuan test. |
| §3.5, red-team | Replay dan parse/guard tersedia. Smoke lokal juga memverifikasi redaksi trace. | BLOCKED_HUMAN untuk penilaian attack success dan isi. |
| §3.7/§4.B0–B5, seri canonical | BLOCKED_TECH. Tujuh config lulus preflight base sesuai ADR; bobot 1.5B dan reranker belum selesai diunduh. B0/B1 punya kontrol config dan few-shot; B2 dense/fixed; B3 memerlukan rerank aktual; B4/B5 cocok pada kondisi dan adapter finite. Artefak historis tetap parsial per seri. | BLOCKED_HUMAN untuk penilaian faktual. |
| §4.B6/§4.1.A5 | PARTIAL. Kontrol tool historis dan empat oracle lokal tersedia; penentuan parent serta evaluasi model dengan fixture relevan belum selesai. | BLOCKED_HUMAN untuk pemilihan parent berbasis kualitas isi dan penilaian semantik hasil. |
| §3.8, serving dan demo | Smoke browser dengan screenshot, trace, fallback privasi/koneksi dan dua request bertumpuk pada satu proses dan satu model lulus. Skenario demo tersedia. | BLOCKED_HUMAN untuk demo/pengesahan kontribusi tim. |
| §4.1.A1 | Retrieval dev tiga strategi selesai, coverage span qrels kanonik, ukuran indeks dan kata konteks tercatat. | BLOCKED_HUMAN untuk relevansi chunk baru dan groundedness. |
| §4.1.A2 | VERIFIED berdasarkan audit terdahulu. | Tidak ada dependensi tambahan untuk metrik retrieval yang sudah dilaporkan. |
| §4.1.A3/A4 | Kontrol dan skor keputusan A3 dev tiga seed tervalidasi; preflight dan pasangan adapter historis terpisah tersedia. | BLOCKED_HUMAN untuk unsupported claims, kebenaran isi serta pengesahan OOD. |
| §4.1.A6 | Retrieval dev terkontrol dengan subquery tersimpan selesai. Dev memiliki 0 kasus temporal conflict; coverage empat slice dan biaya kualitas end-to-end belum tersedia. | BLOCKED_HUMAN untuk penilaian kualitas isi serta validitas konflik temporal. |
| §4.1.A7 | Kontrol gabungan 2K/6K, skor keputusan v2, p95 dan token terverifikasi dari artefak tiga seed. | BLOCKED_HUMAN untuk kualitas fakta dan Pareto yang mencakup kualitas isi. |

Bukti dan prosedur reproduksi ada di [laporan teknis](../artifacts/ian/eval/independent_work_20261213.md). Semua kegiatan manusia ditata dalam [satu paket](HUMAN_REVIEW_PACKAGE.md).

## Bukti tambahan UI dan reproduksi 13 Desember 2026

- §1.2/§3.8: Chromium menjalankan prediksi nyata, menampilkan sitasi, tanggal per request, trace dan dua fallback. Dua request bertumpuk selesai tanpa fallback model pada satu proses. Peak CUDA allocated/reserved 3.678,75/3.954 MiB. Presentasi live dan pertanggungjawaban individu tetap BLOCKED_HUMAN.
- §3.7/§4.kontrol: lockfile lulus pengecekan offline. Tujuh dry-run canonical dev membuat manifest dan config resolved, dengan daftar file runtime hilang kosong. Bobot canonical tetap BLOCKED_TECH untuk inferensi.
- §1/§4.1.A6: audit deskriptif mencatat satu domain korpus dan ketimpangan slice dev. Dua multi-hop gagal parse pada kedua arm Qwen3 NF4 dan temporal conflict tidak tercakup di dev. Fairness kualitas dan konflik temporal sah masih memerlukan acuan.
- Bukti, perintah reproduksi dan batas cakupan ada di [laporan browser dan reproduksi](../artifacts/ian/eval/browser_parallel_20261213/REPORT.md).

## Kelanjutan penelitian dan pemeriksaan remote 13 Desember 2026

| Butir | Bukti baru dan batas status |
|---|---|
| §1.2/§3.2b custody | GitHub publik memuat blob qrels adjudicated yang SHA-256 LF-nya identik dengan qrels tersegel. Kerahasiaan qrels tidak dapat diklaim. Aturan ignore lokal diperkuat; file jawaban acuan dan arsip blind kedua tetap BLOCKED_HUMAN. |
| §3.5 red-team | Tiga kasus dev terpilih diuji dengan prompt repair ringkas pada 192 token. Dua lolos parser setelah normalisasi; ketiganya gagal schema raw. Run historis dan classification success tidak diubah. |
| §3.6/§4.1.A4 | Hash dan identitas Qwen3 beserta adapter cocok. Audit retensi compact menunjukkan proporsi abstain 19,7% → 36,5% dan overlap exact page ID nol. Validasi overfit, OOD, dan isi tetap PARTIAL/BLOCKED_HUMAN. |
| §3.7/§4.kontrol | Mekanisme checkpoint/resume untuk Transformers lokal tersedia. Canonical 1.5B/reranker tetap BLOCKED_TECH setelah kedua transfer mencapai batas waktu. Qwen3 kandidat B0/B1/B2 dev seed 13 VERIFIED sebagai run selesai, 25 soal/arm. Repeatability tiga seed test tetap PARTIAL. |
| §3.8 serving | Fallback timeout antrean, health dan request validasi sesudahnya lulus pada uji HTTP loopback. VRAM dan screenshot browser tersedia dari uji sebelumnya. Batas inferensi aktif dan presentasi penilai dicatat terpisah. |
| §4.1.A6 | Bukti historis tidak mengisolasi efek planner pada seed 13 karena `answer_retry`; seed 14/15 belum mengisolasi kebijakan adaptive penuh. Cakupan dev konflik temporal nol. Bukti diagnosis multi-hop tidak menjadi skor A6. |
| §4.B6, §4.1.A3 | Tidak ada pemilihan parent dari locked test. Kualitas faktual, unsupported claims, dan persetujuan parent end-to-end tetap BLOCKED_HUMAN. |
| §4.B0–B3, seri Qwen3 dev | B0–B2 cocok pada generator, seed, split dan decoding dengan 7/25, 25/25, 5/25 jawaban raw valid. B2 memiliki 18 kegagalan setelah repair, seluruhnya berhenti karena batas 192 pada jawaban dan repair. B3 dengan rerank aktual BLOCKED_TECH. |

Lihat [handover dan keputusan metodologis](../artifacts/ian/eval/continuation_20261213/HANDOVER.md) serta [telaah Git](../artifacts/ian/eval/continuation_20261213/COMMIT_REVIEW.md).

## Status setelah diagnosis decoding 13 Desember 2026

| Cakupan | Bukti tambahan | Status atau tindak lanjut |
|---|---|---|
| §1.2/§3.2b/§3.4, isolasi dan custody | Alias qrels publik identik dengan segel. Validator 13/14. Paparan label terbukti, penggunaan qrels oleh generator belum terbukti. | PARTIAL. Jawaban acuan dan bukti annotator kedua BLOCKED_HUMAN. Putuskan holdout privat sebelum klaim validasi final. |
| §3.7 dan §4.B0–B5, satu seri dan repeatability | ADR 0001 dan base canonical 1.5B. Inventaris manifest memisahkan 1.5B, 4B, dan 7B. Harness menyimpan fingerprint reranker lokal dan checkpoint per item. | PARTIAL dan BLOCKED_TECH pada bobot Qwen2.5/BGE. Final tiga seed untuk sel yang belum kompatibel setelah pin, dev dan protokol custody dibekukan. |
| §4.B1/B2, format serta abstain | B1 24 abstain eksplisit. B2 enam soal dev, EOS dan parse 2/6, 3/6, 5/6 pada 192/384/512. Ketiga arm strict 2/6. | Diagnosis dev VERIFIED. §4 seri final PARTIAL. Cap 512 kandidat Qwen3, kontrak schema raw dan preservasi isi masih terbuka. |
| §4.B3–B6/A3–A6 | B3 memerlukan rerank aktual. B4/B5 adaptive melewati rerank walau config menyebutnya. B6 masih memerlukan parent dev dan kontrol A5. | B3 BLOCKED_TECH. Pembuktian B4/B5/A6 tetap PARTIAL. A3, isi, temporal, hasil red-team, adjudikasi dan penggunaan acuan BLOCKED_HUMAN. |

[Handover dan tautan bukti](../artifacts/ian/eval/decoding_20261213/HANDOVER.md).

## Migrasi canonical yang disetujui, 13 Desember 2026

Qwen3-4B-Instruct-2507 NF4 pada revisi cdbee75f17c01a7cc42f958dc650907174af0554 kini canonical. Identitas/tokenizer/kuantisasi diverifikasi oleh model registry. Semua varian historis tetap resolved identik melalui snapshot parent. BGE selesai dan terverifikasi pada revisi 953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e, sehingga BLOCKED_TECH unduhan reranker selesai. Enam file cocok dan smoke CrossEncoder CPU lulus. Canonical adaptive menjalankan rerank sesuai konfigurasi, dengan counter panggilan nyata.

B2 diagnosis 25 dev menghasilkan 25/25 schema mentah dan EOS setelah perubahan prompt, dengan 3.772 MiB CUDA reserved. Seri canonical serta kontrol A3/A6 sedang divalidasi. Status ilmiah seluruh seri tetap PARTIAL. A3 labels/adjudikasi, factual correctness B4/B5, red-team assessment, konflik temporal, paket penilaian generator baru dan pemulihan custody tetap BLOCKED_HUMAN.


### Bukti dev canonical yang selesai

B0–B2 masing-masing 25/25 raw schema dan EOS, tanpa repair, pada seed13. B2 recall 0,9275. Ini memenuhi gate format dan bukti run dev ketiga arm, sedangkan correctness, repeatability final dan arm berikutnya tetap PARTIAL. BGE GPU/offload sedang dipakai pada B3–B5, setelah percobaan CPU berhenti dengan nol item. B6 parent B4 bersifat provisional untuk verifikasi tool; strongest-parent berdasarkan hasil faktual tetap BLOCKED_HUMAN. Seluruh paket penilaian generator baru, A3, adjudikasi, red-team, konflik temporal dan pemulihan custody tetap BLOCKED_HUMAN.


B3 canonical dev seed13 juga selesai pada policy GPU FP32/offload, 25/25 raw schema dan EOS, tanpa repair, dengan 25 panggilan reranker aktual. Evidence recall 0,9783, answerable dijawab 22/22 dan abstain tepat 3/3. Metrik ini belum menilai kebenaran isi. Verifikasi ada di artifacts/ian/eval/canonical_migration_20261213/progress_verified.json. B4 dan arm berikutnya masih berjalan.
