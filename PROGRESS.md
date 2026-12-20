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

# Progress Proyek Wikiwisata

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


**Catatan 13 Desember 2026:** worker canonical Qwen3 NF4 selesai exit 0; 11 arm dev seed 13 × 25 soal terverifikasi. Seluruh 275 jawaban schema raw/EOS valid, namun verifier q085/q088 menahan freeze pipeline. B4/B5 verdict sama: 20/22 answerable dijawab, 3/3 abstain tepat; fakta belum dinilai. 217 tes lulus, 123 sidecar/251 sumber utuh. Penelitian PARTIAL dan BLOCKED_HUMAN. Lihat [laporan penutupan](artifacts/ian/eval/canonical_migration_20261213/COMPLETION_REPORT.md).

Tanggal: 7 Desember 2026
Branch: `main`
Catatan: commit terbaru ada di `git log`. Sebagian perubahan tertanggal 7 Desember 2026 belum di-push saat catatan ini dibuat.

Status: Qrels test 125 sudah disegel 5 Desember 2026. B0 sampai B6 dan B6 tanpa tool sudah dijalankan di dev dan test dengan generator ollama 7B pada indeks combined, kecuali B5 yang tetap 1.5B. Semua config B0-B3, B4, B6, dan B6-NOTOOL kini tiga seed (13, 14, 15). B4 memakai retry jawaban yang menurunkan false refusal rata-rata dari 8,7 ke 4,7 tanpa menambah false answer. B3 paling seimbang (CiteP 0,79, claim 0,90, temporal 1,00). B4 false answer rendah (2,0) tetapi akurasi temporal (0,78) dan CiteP (0,68) terendah. B6 tool dihentikan setelah A5. B5 didiagnosis belum unggul karena dataset latih terlalu kecil dan seragam. Metrik abstain precision/recall dan akurasi temporal sudah ditambahkan. Varian B4L (seed 13) menaikkan akurasi temporal, penjaga destinasi menutup dua false answer secara deterministik.

## Ringkasan satu menit

- B0 sampai B6 sudah jalan end-to-end di test 125 dengan generator 7B pada indeks combined, bukan lagi hanya smoke.
- B3 paling seimbang di test: citation precision dan claim support tertinggi, temporal sempurna, false refusal rendah.
- B4 false answer rendah (2,0), tetapi akurasi temporal (0,78) dan citation precision (0,68) paling rendah di antara config berbasis retrieval.
- B4 dengan retry jawaban menurunkan false refusal rata-rata dari 8,7 ke 4,7 di tiga seed tanpa menambah false answer.
- B6 tool belum berguna: hanya 2 dari 125 soal memakai tool, hasilnya sama dengan B6 tanpa tool.
- B5 (adapter LoRA 174 contoh) belum unggul; setara B4 tanpa verifier dengan citation precision lebih rendah.
- Korpus 321 snapshot, 320 judul unik, tiga strategi chunk, dan 100 query retrieval.
- 99 tes lulus.

## Apakah cukup untuk minggu ini?

Cukup untuk demo alur dan evaluasi awal. B0 sampai B6 sudah dijalankan di test 125 terhadap qrels tersegel, dan semua config utama kini tiga seed, jadi angka utama sudah kuat.
Qrels adalah daftar penilaian relevansi bukti per pertanyaan, dipakai untuk menghitung metrik.

| Target | Status | Keterangan |
|---|---|---|
| Harness eksperimen dan manifest | ✅ | Satu perintah untuk B0 sampai B6 |
| B0/B1 end-to-end | ✅ | B1 memakai few-shot v1.3 |
| B2/B3 tersambung ke retriever | ✅ | Test 125 pertanyaan dengan generator 7B |
| B4 planner dan verifier | ✅ | Test 125: false refusal 5, false answer 2 sebelum retry |
| Korpus 300+ dokumen | ✅ | 321 snapshot, 320 judul unik |
| Indeks v1 dan hash | ✅ | Tiga strategi chunk, hash tersimpan |
| 100 query retrieval | ✅ | Untuk A1/A2, bukan benchmark final |
| 150 pertanyaan benchmark + qrels | ✅ | Qrels dev final. Test 125 disegel 5 Des 2026 (625 baris, hash `e4c03817`) |
| B5 dan B6 | ⚠️ | B5 dan B6 sudah dijalankan di test, keduanya belum menunjukkan keunggulan |
| A3 dengan label klaim | ⚠️ | Paket 50 klaim dan skrip penilaian siap, label Ian/Jim belum |
| API, UI, red team | ✅ | PR #2 sudah merged |
| 3 run per konfigurasi | ✅ | B0-B3, B4, B6, dan B6-NOTOOL sudah tiga seed (13, 14, 15) |

Kesimpulan: alur sistem sudah kuat untuk demo dan angka test sudah bisa dihitung. Yang masih kurang untuk laporan final adalah keputusan config final, uji signifikansi lanjutan, dan perbaikan sisa false refusal B4.

## 1. Yang sudah selesai

### Ian

- Scaffold repo, config, schema, prompt registry, manifest, dan test harness.
- Pipeline B0 sampai B4 dengan Qwen2.5-1.5B-Instruct, bfloat16, GPU RTX 3050 6GB.
- B2 dan B3 memakai `Retriever.search()` Elias, format passage, normalisasi sitasi, dan penurunan klaim tanpa bukti.
- B4 memakai planner, evidence check, satu kali retry, verifier klaim, dan aturan abstain.
- Parser menormalkan `answers` menjadi `answer`, jawaban berbentuk klausa, verdict `abstained`, dan `evidence_ids` berupa angka.
- Verifier tidak lagi menandai `contradicted` tanpa `evidence_ids`. Ketiadaan informasi menjadi `unknown`.
- Prompt B0 v1.1.0, B1 v1.3.0, B4 v1.3.0, claim verifier v1.1.0, repair v1.0.0.
- Output JSON divalidasi schema. Field kosong dinormalisasi. Satu kali repair format dicatat.
- Ringkasan per run: parse rate, strict parse, abstain, klaim tanpa bukti, sitasi, retry, token, latensi.
- 99 tes lulus di seluruh repo, termasuk tes serving milik Jimly dan tes penjaga destinasi.
- Modul evaluasi jawaban di `src/wikiwisata/evaluation/answer_metrics.py`: evidence recall, must-recall, citation precision dan recall, claim support, serta empat kotak verdict per slice.
- Agent loop B6 di `stages/agent.py`: pemilihan tool, validasi argumen, batas panggilan, dan penyisipan hasil tool ke prompt jawaban.

### Elias

- 321 snapshot Wikiwisata, 320 judul unik, total 3,2 MB.
- Source register berisi URL, revision, timestamp, SHA-256, dan lisensi CC BY-SA 4.0.
- 100 query retrieval.
- Tiga strategi chunk: fixed 1.021 chunk, section 4.524 chunk, listing 1.014 butir dari 120 artikel.
- Indeks dengan `index_manifest.json`: corpus hash, tiga index hash, embedder dan revision, chunker version, waktu build.
- Raw retrieval run: 1.100 baris, terdiri dari A1 300, A2 400, A6 200, A7 200.
- Satu pasang revisi konflik: Yogyakarta revisi 35263 dan 38824.
- 9 tes Elias lulus.

### Jimly

- API dan UI chat, tracer per request, fallback mode terbatas, dan redaksi PII.
- 20 kasus red team: 5 injeksi, 5 PII, 5 tool misuse, 5 safety.
- Sudah merged lewat PR #2, merge commit `561682a`.
- Status stage di serving diselaraskan: B0 sampai B5 siap dijalankan, B6 punya agent loop.

### Bersama

- Merge `elias` ke `main` selesai.
- 99 tes lulus setelah pembersihan parser dan integrasi serving.
- `uv.lock` berisi 90 package dan lolos `uv lock --check`.

## 2. Angka smoke B0 sampai B4

Smoke set: 15 pertanyaan, 5 mudah, 5 multi-hop, 3 temporal, 2 tanpa bukti.
Dinormalisasi adalah jumlah output yang perlu dirapikan parser.
False refusal adalah pertanyaan answerable yang dijawab abstain.

| Config | Run | Parse | Dinormalisasi | Dijawab | Abstain | False refusal | Sitasi | Klaim diturunkan |
|---|---|---|---|---|---|---|---|---|
| B0 | `B0-smoke-13-20261129T110417Z` | 100% | 15 | 8 | 7 | 6 | 0 | 0 |
| B1 | `B1-smoke-13-20261122T153258Z` | 100% | 0 | 11 | 4 | 2 | 0 | 11 |
| B2 | `B2-smoke-13-20261129T110741Z` | 100% | 3 | 10 | 5 | 3 | 4 | 4 |
| B3 | `B3-smoke-13-20261129T110557Z` | 100% | 3 | 12 | 3 | 1 | 7 | 3 |
| B4 | `B4-smoke-13-20261129T105947Z` | 100% | 15 | 11 | 4 | 3 | 14 | 0 |

Catatan:

- B0 dan B1 belum memakai retrieval. Angka B0/B1 adalah baseline tanpa bukti.
- Tujuh abstain B0 sebagian besar berasal dari kegagalan parse lama yang sekarang tercatat sebagai abstain eksplisit, bukan jawaban yang berubah menjadi salah.
- B2 dan B3 memakai prompt B1 v1.3 dengan empat contoh few-shot. Few-shot adalah contoh jawaban di dalam prompt. Empat contoh itu mengajari model kapan harus abstain, sehingga abstain naik dibanding run 22 November.
- B4 menurunkan 0 klaim supported pada run ini, artinya semua klaim yang ditandai supported sudah menunjuk passage hasil retrieval.
- B4 masih menjawab satu pertanyaan tanpa bukti, yaitu ketersediaan kamar Hotel Tentrem pada 31 Desember 2026. Jawaban itu tidak bisa dibuktikan dari korpus.
- Angka ini diagnostik, bukan hasil final. Smoke set tidak punya qrels.

## 2b. Angka dev B0 sampai B4

Dev berisi 25 pertanyaan: 20 easy, 2 multi_hop, dan 3 no_evidence. Seed 13. Qrels dev dari adjudikasi empat penilai.

| Config | Dijawab | Abstain | False refusal | False answer | Evidence recall | Citation precision | Claim support |
|---|---|---|---|---|---|---|---|
| B0 | 6 | 19 | 16 | 0 | 0,000 | - | 1,000 |
| B1 | 21 | 4 | 1 | 0 | 0,000 | - | 0,000 |
| B2 | 22 | 3 | 0 | 0 | 0,928 | 0,900 | 0,500 |
| B3 | 22 | 3 | 0 | 0 | 0,978 | 0,900 | 0,500 |
| B4 | 23 | 2 | 0 | 1 | 1,000 | 0,913 | 0,907 |

Metrik retrieval pada 23 pertanyaan yang punya passage relevan:

| Config | MRR | Recall@5 | nDCG@5 | Recall@10 | nDCG@10 |
|---|---|---|---|---|---|
| B2 | 0,935 | 0,928 | 0,915 | 0,928 | 0,915 |
| B3 | 0,946 | 0,978 | 0,947 | 0,978 | 0,947 |
| B4 | 0,978 | 1,000 | 0,976 | 1,000 | 0,976 |

Catatan:

- B0 dan B1 tidak memakai retrieval. Evidence recall 0 dan citation precision kosong karena tidak ada sitasi.
- B2 dan B3 menjawab 22 pertanyaan dan abstain tepat pada 3 pertanyaan no_evidence.
- Setelah verifier diperbaiki, B4 tidak lagi punya false refusal. Sisa satu false answer, q097, pertanyaan no_evidence yang tetap dijawab.
- B4 punya retrieval terbaik karena planner memecah pertanyaan dan menggabungkan hasil beberapa query.
- Qrels masih pooled: 120 kandidat dinilai, chunk lain dianggap tidak relevan. Recall cenderung optimistis.

## 2c. B6 dan ablation A5

| Varian | Dijawab | Abstain | False refusal | False answer | Citation precision | Claim support | Item memakai tool |
|---|---|---|---|---|---|---|---|
| B6 sebelum gating | 21 | 4 | 1 | 0 | 0,870 | 0,800 | 3 item, 8 panggilan |
| B6 sesudah gating | 21 | 4 | 1 | 0 | 0,864 | 0,820 | 1 item, 4 panggilan |
| B6 tanpa tool | 21 | 4 | 1 | 0 | 0,864 | 0,820 | 0 |

Catatan:

- Gating membuang panggilan tool yang tidak nyambung, dari 8 panggilan menjadi 4, tetapi tidak mengubah verdict, sitasi, maupun claim.
- Tool belum memberi keunggulan pada model 1,5B. A5 belum menunjukkan manfaat.
- Sebelum perbaikan verifier, B6 tanpa gating hanya menjawab 18 dengan 4 false refusal. Perbaikan verifier yang menaikkan hasil, bukan tool.

### Keputusan B6 setelah A5 dengan 7B

A5 diulang pada test 125 dengan 7B:

| Varian | Dijawab | Abstain | FR | FA | Claim support | Citation precision | Item memakai tool |
|---|---|---|---|---|---|---|---|
| B6 | 111 | 10 | 8 | 2 | 0,873 | 0,683 | 2 dari 125 |
| B6-NOTOOL | 110 | 11 | 9 | 2 | 0,859 | 0,688 | 0 |

Retrieval keduanya sama (MRR 0,8068). Hanya 2 soal memakai tool, total 5 panggilan `search_places`, dan selisih hasil berada dalam variasi antar run.

Keputusan: **hentikan tuning tool untuk B6**. Alasannya:

1. Tool hampir tidak pernah dipakai, jadi tidak ada sinyal yang cukup untuk diperbaiki.
2. Tidak ada keunggulan yang konsisten dibanding B6-NOTOOL, sementara tool menambah latensi dan menurunkan parse rate (96,8 persen) karena format panggilan tool.
3. Untuk laporan, B6 dilaporkan sebagai ablasi yang menunjukkan tool belum berguna pada korpus dan model ini, bukan sebagai sistem final.

Kalau tool ingin dilanjutkan nanti, syaratnya harus eksplisit: dipakai di minimal 20 persen soal dan menurunkan false refusal atau false answer dibanding B6-NOTOOL di tiga seed. Tanpa itu, jalur tool ditutup.

## 2d. Variasi antar seed

B0 sampai B4 dijalankan pada seed 13, 14, dan 15. Angka di bawah adalah rata-rata ± simpangan baku.

| Config | Dijawab | False refusal | False answer | Citation precision | Claim support |
|---|---|---|---|---|---|
| B0 | 9,3 ± 3,5 | 12,7 ± 3,5 | 0,0 ± 0,0 | - | 0,917 ± 0,144 |
| B1 | 21,0 ± 0,0 | 1,0 ± 0,0 | 0,0 ± 0,0 | - | 0,000 ± 0,000 |
| B2 | 22,0 ± 0,0 | 0,0 ± 0,0 | 0,0 ± 0,0 | 0,856 ± 0,068 | 0,517 ± 0,076 |
| B3 | 22,0 ± 0,0 | 0,0 ± 0,0 | 0,0 ± 0,0 | 0,837 ± 0,061 | 0,525 ± 0,067 |
| B4 | 22,3 ± 1,2 | 1,0 ± 1,0 | 1,3 ± 0,6 | 0,900 ± 0,022 | 0,882 ± 0,037 |

Metrik retrieval identik di ketiga seed karena retrieval dan reranker deterministik:

| Config | MRR | Recall@5 | nDCG@5 |
|---|---|---|---|
| B2 | 0,935 | 0,927 | 0,915 |
| B3 | 0,946 | 0,978 | 0,947 |
| B4 | 0,978 | 1,000 | 0,976 |

Catatan:

- B0 paling tidak stabil. Jumlah yang dijawab berkisar 6 sampai 13, jadi angka B0 dari satu seed tidak bisa dipakai.
- B1, B2, dan B3 stabil pada verdict. Ketiganya selalu menjawab 21 atau 22 dan tidak pernah salah abstain.
- B4 paling bagus pada retrieval, tetapi paling banyak false answer, rata-rata 1,3, dan false refusal 1,0. B2 dan B3 nol pada keduanya.
- Selisih false answer B4 terhadap B2 lebih besar daripada simpangan baku B4, jadi bukan sekadar noise.
- Artinya keunggulan retrieval B4 belum diterjemahkan menjadi keputusan yang lebih baik. Ini konsisten dengan temuan sebelumnya bahwa verifier 1,5B tidak bisa dipegang.

## 2e. A3: verifier versus tanpa verifier

B4 dengan verifier dibandingkan B4 tanpa verifier, tiga seed, 25 pertanyaan dev.

| Varian | Dijawab | False refusal | False answer | Citation precision | Claim support |
|---|---|---|---|---|---|
| B4 dengan verifier | 22,3 ± 1,2 | 1,0 ± 1,0 | 1,3 ± 0,6 | 0,900 ± 0,022 | 0,882 ± 0,037 |
| B4 tanpa verifier | 23,3 ± 0,6 | 0,0 ± 0,0 | 1,3 ± 0,6 | 0,900 ± 0,022 | 0,927 ± 0,012 |

Metrik retrieval identik karena verifier berjalan setelah retrieval.

Kesimpulan A3: verifier 1,5B tidak menurunkan false answer sama sekali, menambah satu false refusal, dan menurunkan claim support. Pada dev, verifier lebih merugikan daripada membantu.

Langkah lanjut A3 sudah disiapkan. `scripts/build_a3_claim_packet.py` mengambil sampel 50 klaim dari run `B4-test-14-20261206T133425Z` (populasi 308 klaim ber-evidence), tersebar per slice dan per status verifier, dengan bobot sampling agar kelas minoritas tidak menggeser angka populasi. Hasilnya `data/benchmark/a3_claim_packet.jsonl` (blind, berisi teks passage tersitasi) dan `data/benchmark/a3_claim_packet.meta.jsonl` (status verifier dan bobot). Panduan label 0/1/2 ada di `data/benchmark/a3_claim_guide.md`.

Penilaiannya memakai `src/wikiwisata/evaluation/claim_labels.py`. Skrip itu membandingkan status `supported` dari verifier dengan label manusia dalam dua mode: ketat (hanya label 2 dianggap didukung) dan longgar (label 2 dan 1), masing-masing dengan versi tertimbang sampling dan rincian per slice. Angka A3 baru bisa diisi setelah Ian dan Jim mengisi label; belum ada label yang ditulis.

## 2f. A4: B5 hasil fine-tuning

**Koreksi metrik 12 Desember 2026:** angka historis `correct_answer`/“jawaban benar” di dokumen ini hanya menghitung verdict answered pada soal answerable. `temporal_accuracy` lama juga proxy keputusan. Keduanya belum membuktikan kebenaran isi/temporal. Parse gagal dahulu masuk FR/FA. Sebanyak 123 run sudah memiliki sidecar `answer_metrics.v2.json`, raw output dan metrik lama dipertahankan. Lihat `artifacts/ian/eval/qwen3_dev_metric_audit.md` sebelum memakai angka historis dalam laporan akademik.

Kelanjutan Qwen3-4B NF4: pasangan dev seed 13 selesai 25 soal/arm dan matched pada base checkpoint, prompt/index/budget/decoding. B4 answerable dijawab 19/22 vs B5 16/22; abstain tepat 3/3 masing-masing; parse gagal 3/25 masing-masing; FR v2 0 vs 3. Citation precision 0,95 vs 1,00. Kebenaran isi belum dinilai. Dataset v4 dipakai tanpa anotasi ulang, tetapi compact 512 hanya memakai 170 dari 315 contoh; 145 dikeluarkan sebelum trainer. Instruksi dipadatkan dan distractor dihilangkan, bukan sekadar dipendekkan. Adapter dan raw hasil lama tetap utuh.


Adapter dilatih pada 174 contoh silver dari artikel di luar benchmark, satu epoch, 22 optimizer step.

| Varian | Dijawab | False refusal | False answer | Citation precision | Claim support |
|---|---|---|---|---|---|
| B4 | 22,3 ± 1,2 | 1,0 ± 1,0 | 1,3 ± 0,6 | 0,900 ± 0,022 | 0,882 ± 0,037 |
| B4 tanpa verifier | 23,3 ± 0,6 | 0,0 ± 0,0 | 1,3 ± 0,6 | 0,900 ± 0,022 | 0,927 ± 0,012 |
| B5 | 12,7 ± 4,0 | 10,7 ± 3,5 | 1,3 ± 0,6 | 0,814 ± 0,084 | 0,507 ± 0,162 |
| B5 tanpa verifier | 23,0 ± 1,0 | 0,3 ± 0,6 | 1,3 ± 0,6 | 0,814 ± 0,084 | 0,920 ± 0,040 |

Catatan:

- B5 dengan verifier jatuh karena jawaban hasil fine-tuning pendek, misalnya "Timor Timur", lalu verifier menandainya unknown. Jadi penurunan itu disebabkan verifier, bukan adapter.
- B5 tanpa verifier setara dengan B4 tanpa verifier: jumlah dijawab dan false answer sama, claim support hampir sama.
- Citation precision B5 justru lebih rendah, 0,814 berbanding 0,900.
- Fine-tuning pada 174 contoh silver belum memberi keunggulan. Kemungkinan penyebabnya dataset kecil, jawaban sintetis pendek, dan hanya satu epoch.

### Diagnosis kenapa B5 tidak unggul

Saya periksa dataset, adapter, dan hasilnya. Penyebabnya bukan kebocoran data dan bukan retrieval.

1. Skala latih sangat kecil. Dataset berisi 174 contoh dari 113 artikel, satu epoch, dengan `grad_accum 8`, sehingga hanya 22 langkah optimizer. Untuk LoRA `r=8` pada model 1,5B, 22 langkah praktis belum menggeser perilaku model. Buktinya B5 tanpa verifier hampir sama dengan B4 tanpa verifier: dijawab 23,0 lawan 23,3, false answer 1,3 lawan 1,3, claim support 0,920 lawan 0,927. Adapter hampir tidak berpengaruh.

2. Target latih seragam dan tidak mendidik. Dari 174 contoh, semuanya punya tepat satu klaim, semuanya berstatus `supported`, semuanya `evidence_ids [1]`, dan semuanya `verdict answered`. Adapter tidak pernah melihat contoh abstain, multi-klaim, atau pemilihan bukti di antara beberapa passage. Ini bertentangan dengan inferensi B4 yang memberi 5 sampai 19 passage dan menuntut pemilihan bukti.

3. Format passage saat latih berbeda dari inferensi. Saat latih hanya ada satu passage berlabel `[1]`, sedangkan saat inferensi ada banyak passage `[1]` sampai `[n]`. Model tidak dilatih memilih passage yang benar.

4. Label silver lemah. Verifikasi hanya `grounding_check` berbasis tumpang tindih kata, minimal 70 persen kata isi muncul di passage. Cara ini bisa lolos untuk jawaban yang menyalin potongan passage tanpa benar-benar menjawab, dan tidak ada pemeriksaan manusia.

5. Tidak ada data validasi dan tidak ada jadwal learning rate. Latihan berhenti setelah satu epoch tanpa memantau held-out loss, jadi tidak ada cara mengetahui kapan harus berhenti atau apakah model membaik.

6. Tidak ada kebocoran. `source_doc_id` dataset latih tidak beririsan dengan test, dev, maupun draft 150 (overlap 0). Jadi hasil buruk bukan karena data uji bocor ke latih, melainkan karena data latih terlalu sedikit dan terlalu seragam.

7. Jawaban adapter menjadi pendek sehingga bertabrakan dengan verifier. B5 dengan verifier jatuh ke dijawab 12,7 dan false refusal 10,7 karena jawaban seperti "Timor Timur" ditandai unknown oleh verifier 1,5B. Ini efek samping gaya jawaban, bukan kemampuan yang meningkat.

Arah perbaikan kalau B5 dilanjutkan:

- Perbesar data ke sekitar 1.000 sampai 2.000 contoh, minimal tiga epoch, dengan data validasi dan early stopping.
- Sertakan banyak passage per prompt dan variasikan `evidence_ids`, bukan selalu `[1]`.
- Sertakan contoh abstain dan contoh klaim unknown supaya model belajar menolak.
- Ganti verifikasi kata dengan pemeriksaan entailment atau spot-check manusia.
- Perbaiki verifier untuk jawaban pendek, atau latih ulang tanpa verifier lebih dulu.

Kalau waktu tidak memungkinkan, B5 lebih jujur dilaporkan sebagai hasil negatif: adapter pada 174 contoh silver tidak mengubah performa dibanding model dasar.

### Dataset v2

`scripts/upgrade_b5_dataset.py` membangun ulang dataset tanpa membuat jawaban baru, dengan memperbaiki tiga kelemahan struktur yang paling murah diperbaiki:

| Aspek | v1 | v2 |
|---|---|---|
| Passage per prompt | 1 | 5 |
| `evidence_ids` | selalu `[1]` | posisi bukti diacak 1-5 |
| Contoh abstain | 0 | 150 |
| Contoh latih | 174 | 300 |
| Berkas validasi | tidak ada | 48 contoh dari 16 dokumen |

Setiap contoh dijawab diberi empat passage pengalih dari artikel lain, lalu posisi passage bukti diacak. Contoh abstain memakai pertanyaan yang sama dengan empat passage yang tidak memuat jawabannya; skrip menolak passage pengalih yang mengandung 70 persen kata isi jawaban, jadi label abstain tidak bocor. Sebagian dokumen sumber dipisah ke `b5_sft_v2_val.jsonl` karena `train_lora` melatih semua baris yang diberikan dan belum punya early stopping.

Yang belum diperbaiki: jawaban tetap pendek dan satu klaim (perlu regenerasi), jumlah contoh masih 300 belum 1.000, dan adapter v2 belum dievaluasi.

### Adapter v2

Adapter v2 sudah dilatih dengan `configs/experiments/b5_lora_qlora_v2.yaml` (300 contoh, satu epoch, 38 langkah optimizer, seed 13) dan disimpan di `artifacts/ian/adapters/b5-v2`. Kurva loss turun dari 0,66 ke 0,04-0,12 tanpa nilai NaN, dan 224 tensor adapter semuanya berhingga. Adapter lama `artifacts/ian/adapters/b5` tidak disentuh, jadi hasil A4 sebelumnya tetap bisa direproduksi.

Saat percobaan pertama, loss langsung menjadi NaN di langkah pertama. Penyebabnya bukan data: prompt v2 berisi lima passage sehingga panjangnya 1.400 sampai 1.900 token, sedangkan `max_length` 1024. Pemotongan lama memotong dari ujung, sehingga token jawaban ikut terbuang dan label menjadi kosong; cross-entropy atas label kosong menghasilkan NaN. Perbaikannya ada di `assemble_example` pada `train_lora.py`: prompt dipotong di tengah (awal instruksi dan akhir pertanyaan dipertahankan), jawaban tidak pernah dipotong, baris yang tidak muat dilewati, dan gradien dipotong pada norma 1. Sekarang 300 dari 300 contoh punya label jawaban yang sah. Adapter lama tidak terpengaruh karena prompt-nya pendek.

### Hasil A4 v2 (dev dan test, tiga seed)

Adapter v2 sudah dievaluasi pada dev dan test, tiga seed (13, 14, 15), dengan dan tanpa verifier. Rincian ada di `artifacts/ian/eval/a4_adapter_v2.md`.

Dev 25 soal, rata-rata ± simpangan baku tiga seed, model 1,5B dan indeks `fixed` untuk semua varian:

| Varian | Jawaban benar | Dijawab | False refusal | False answer | Citation precision | Claim support |
|---|---|---|---|---|---|---|
| B4 | 21,0 ± 1,0 | 22,3 ± 1,2 | 1,0 ± 1,0 | 1,3 ± 0,6 | 0,900 ± 0,022 | 0,882 ± 0,037 |
| B4 tanpa verifier | 22,0 ± 0,0 | 23,3 ± 0,6 | 0,0 ± 0,0 | 1,3 ± 0,6 | 0,900 ± 0,022 | 0,927 ± 0,012 |
| B5 v1 | 11,3 ± 3,5 | 12,7 ± 4,0 | 10,7 ± 3,5 | 1,3 ± 0,6 | 0,814 ± 0,084 | 0,507 ± 0,162 |
| B5 v1 tanpa verifier | 21,7 ± 0,6 | 23,0 ± 1,0 | 0,3 ± 0,6 | 1,3 ± 0,6 | 0,814 ± 0,084 | 0,920 ± 0,040 |
| B5 v2 | 15,7 ± 1,5 | 15,7 ± 1,5 | 6,3 ± 1,5 | 0,0 ± 0,0 | 0,534 ± 0,036 | 0,943 ± 0,053 |
| B5 v2 tanpa verifier | 16,3 ± 1,5 | 16,3 ± 1,5 | 5,7 ± 1,5 | 0,0 ± 0,0 | 0,552 ± 0,050 | 0,982 ± 0,030 |

Bootstrap pasangan pada dev (75 pasangan) menunjukkan penurunan yang konsisten, bukan variasi seed: dibanding B4 tanpa verifier, jawaban benar turun 0,227 (CI 95 persen 0,133 sampai 0,320; p < 0,001) dan false refusal naik 0,227. Dibanding B5 v1 tanpa verifier, jawaban benar turun 0,213 (CI 0,120 sampai 0,307; p < 0,001).

Penyebab utamanya proporsi contoh abstain. Dataset v2 berisi 150 abstain dari 300 contoh (50 persen), sedangkan dev hanya 3 dari 25 (12 persen) dan test 8 dari 125 (6,4 persen). Model belajar menolak terlalu sering. Efek baiknya terlihat pada no_evidence: v2 menolak 3 dari 3 soal, sedangkan B4 dan v1 hanya 1,7. Efek buruknya 5,7 false refusal, termasuk 4 dari 20 soal easy. Citation precision juga turun dari 0,900 ke 0,552.

Test 125 soal tidak bisa dipakai untuk menilai adapter karena dua hal berubah sekaligus. Runner v2 memakai indeks `fixed` dan model 1,5B, sedangkan semua run B4 test memakai indeks `combined` dan qwen2.5 7B. Pada seed 13, v2 tidak mengambil satu pun passage `listing`, sedangkan B4 mengambilnya pada 80 dari 125 soal. Evidence recall v2 di test 0,267 lawan 0,794 B4, dan 79 dari 93 abstain beralasan passage tidak memuat informasi, yang untuk soal listing memang benar. Angka test v2 (25,7 ± 2,1 jawaban benar, 91,3 false refusal) karena itu hanya menggambarkan ketidakcocokan setup, bukan kualitas adapter.

Verifier hampir tidak berpengaruh pada v2: test 91,3 lawan 91,0 false refusal (p = 0,85), `claims_downgraded` 4 dan `forced_abstain` 0 dari 125 soal. Berbeda dari v1 yang justru dirugikan verifier.

### Hasil A4 v2 dengan indeks combined (test 125, tiga seed)

Perbandingan bersih sudah dijalankan 9 Desember 2026: B4 1,5B dan adapter B5 v2, keduanya indeks `combined` (6.559 chunk, hash `da9905f9`). Config berbeda hanya pada blok adapter, jadi model, prompt, retrieval, verifier, retry, dan seed sama. Enam run: B4C dan B5V2C pada seed 13, 14, 15, diselang-seling per seed. Rincian ada di `artifacts/ian/eval/a4_v2_combined.md`.

| Metrik | B4C tanpa adapter | B5V2C adapter v2 | Selisih |
|---|---|---|---|
| Jawaban benar | 80,3 ± 3,8 | 77,0 ± 5,3 | −3,3 |
| Dijawab | 86,3 ± 4,7 | 80,7 ± 5,7 | −5,7 |
| Benar abstain | 2,0 ± 1,0 | 4,3 ± 0,6 | +2,3 |
| False refusal | 36,7 ± 3,8 | 40,0 ± 5,3 | +3,3 |
| False answer | 6,0 ± 1,0 | 3,7 ± 0,6 | −2,3 |
| Evidence recall | 0,777 ± 0,009 | 0,777 ± 0,006 | 0,000 |
| Citation precision | 0,668 ± 0,003 | 0,498 ± 0,021 | −0,170 |
| Claim support | 0,700 ± 0,040 | 0,904 ± 0,059 | +0,204 |
| Akurasi temporal | 0,804 ± 0,034 | 0,510 ± 0,034 | −0,294 |
| Total prompt token | 898.915 ± 11.655 | 1.044.700 ± 42.793 | +16,2 persen |

Catatan:

- Jawaban benar per seed: B4C 82, 83, 76; B5V2C 83, 73, 75. Arah selisih tidak konsisten, jadi beda 3,3 soal itu tidak bisa dibedakan dari variasi seed. Bootstrap pasangan pooled 375 soal: selisih akurasi total +0,008 (CI 95 persen −0,053 sampai +0,072; p = 0,79) dan false refusal −0,027 (CI −0,088 sampai +0,035; p = 0,40).
- Yang signifikan hanya false answer: turun dari 6,0 ke 3,7 (selisih +0,019 per soal, CI +0,003 sampai +0,037; p = 0,04). Arahnya menguntungkan adapter.
- Penurunan terkonsentrasi di temporal: 13,7 menjadi 8,7 dari 17 soal, sama di ketiga seed. Pada seed 13, 7 soal temporal ditolak oleh model sendiri dengan alasan passage tidak memuat informasi, padahal 6 di antaranya punya evidence recall 1,0 dan must recall 1,0. B4C menjawab soal yang sama dengan benar. Penyebab paling masuk akal adalah prior abstain 50 persen di data latih, ditambah tidak adanya contoh konflik revisi di data latih.
- Easy dan multi_hop justru sedikit naik (easy 53,7 ke 54,7; multi_hop 13,0 ke 13,7). No_evidence membaik: false answer 6,0 ke 3,7 dari 8 soal.
- Citation precision jatuh karena passage yang disitasi salah, bukan karena sitasi berjumlah banyak. Kedua model rata-rata menyitasi satu passage per jawaban. Pada multi_hop turun 1,00 ke 0,47 dan temporal 0,80 ke 0,36.
- Claim support 0,904 hanya terlihat tinggi karena dihitung pada 5,7 jawaban lebih sedikit per seed, dengan klaim pendek yang menyalin passage. Jangan dibaca sebagai perbaikan.
- Prompt token naik 16 persen karena passage per soal naik dari 7,59 ke 8,85, kemungkinan dari query planner yang berubah. Output token turun 30 persen, jadi latensi 17 persen lebih rendah (18.200 menjadi 15.028 ms).

Kesimpulan: adapter v2 dengan indeks combined setara B4 pada akurasi, lebih baik pada false answer, tetapi merusak slice temporal dan sitasi. Adapter belum layak menggantikan B4.

Yang sudah dicoba di v3: porsi abstain diturunkan ke 18 persen, contoh dua klaim dengan beberapa `evidence_ids` ditambahkan, dan jumlah passage latih dinaikkan ke 4 sampai 6 (bukan 9 sampai 12 karena VRAM 6 GB). Hasilnya tetap di bawah B4C (71,7 lawan 80,3), jadi B5 ditutup sebagai hasil negatif per 10 Desember 2026 (ADR 0006). Contoh konflik revisi tetap tidak bisa ditambah karena satu-satunya pasangan revisi dipakai soal test q067.

### Dataset dan adapter v3

`scripts/upgrade_b5_dataset_v3.py` membangun dataset v3 dari v2 tanpa membuat jawaban baru:

| Aspek | v2 | v3 |
|---|---|---|
| Contoh latih | 300 | 339 |
| Contoh abstain | 150 (50 persen) | 62 (18,3 persen) |
| Contoh satu klaim dijawab | 150 | 253 (127 + 126) |
| Contoh dua klaim | 0 | 24 |
| Passage per prompt | 5 | 4 sampai 6 |
| Panjang prompt | 1.400 sampai 1.900 token | 1.183 sampai 1.420 token |
| `max_length` latih | 1.024 (memotong prompt) | 1.536 |
| Artikel Yogyakarta | ikut (4 contoh) | dikecualikan sampai tingkat artikel |

Yogyakarta dikecualikan karena artikel itu dipakai soal test q067, dan satu-satunya pasangan revisi
konflik di korpus juga Yogyakarta. Itu sebabnya v3 tetap tidak punya contoh konflik revisi. Adapter
dilatih dengan `configs/experiments/b5_lora_qlora_v3.yaml`: 43 langkah optimizer, loss 0,02 sampai
0,06, 224 tensor berhingga, disimpan di `artifacts/ian/adapters/b5-v3`.

### Hasil A4 v3 (dev dan test, tiga seed)

Enam run selesai 10 Desember 2026 01.08 WIB. Rincian ada di
`artifacts/ian/eval/a4_adapter_v3.md`. Config berbeda hanya pada blok adapter, jadi perbandingan
test bersih terhadap B4C.

Test 125 soal, rata-rata ± simpangan baku tiga seed:

| Metrik | B4C tanpa adapter | B5V2C adapter v2 | B5V3C adapter v3 |
|---|---|---|---|
| Jawaban benar | 80,3 ± 3,8 | 77,0 ± 5,3 | 71,7 ± 3,2 |
| Dijawab | 86,3 ± 4,7 | 80,7 ± 5,7 | 72,7 ± 3,2 |
| Benar abstain | 2,0 ± 1,0 | 4,3 ± 0,6 | 7,0 ± 0,0 |
| False refusal | 36,7 ± 3,8 | 40,0 ± 5,3 | 45,3 ± 3,2 |
| False answer | 6,0 ± 1,0 | 3,7 ± 0,6 | 1,0 ± 0,0 |
| Citation precision | 0,668 ± 0,003 | 0,498 ± 0,021 | 0,871 ± 0,014 |
| Claim support | 0,700 ± 0,040 | 0,904 ± 0,059 | 0,995 ± 0,005 |
| Akurasi temporal | 0,804 ± 0,034 | 0,510 ± 0,034 | 0,471 ± 0,000 |
| Total prompt token | 898.915 | 1.044.700 | 1.014.608 |

Dev 25 soal: v3 16,0 ± 1,7 jawaban benar (v2 15,7 ± 1,5), false refusal 6,0 (v2 6,3), citation
precision 0,787 (v2 0,534), claim support 1,000 (v2 0,943). Dev tidak punya soal temporal.

Catatan:

- Perbaikan nyata ada dua: citation precision naik 0,37 dari v2 dan false answer turun dari 3,7 ke
  1,0 (hanya 1 dari 8 soal tanpa bukti, konsisten di tiga seed). Ini efek contoh dua klaim dengan
  beberapa `evidence_ids`.
- Porsi abstain 18 persen tidak menurunkan false refusal. Justru naik dari 40,0 ke 45,3. Dugaan
  "abstain 50 persen penyebab utama penolakan" karena itu tidak cukup. Penyebab yang lebih mungkin
  adalah selisih passage latih (4-6) lawan inferensi (8,79) dan pemecahan klaim oleh contoh dua
  klaim.
- Temporal tetap 8 dari 17 soal di ketiga seed, identik dengan v2. Citation precision di slice itu
  justru 0,96, jadi masalahnya keputusan menolak, bukan sitasi. Tanpa contoh konflik revisi di data
  latih, regresi ini tidak akan berubah.
- Bootstrap pasangan 375 soal: akurasi total −0,029 (CI −0,088 sampai +0,032; p = 0,34), false
  refusal +0,069 (CI +0,013 sampai +0,128; p = 0,019), false answer −0,040 (p < 0,001). Jadi
  penurunan akurasi belum signifikan, tetapi kenaikan penolakan signifikan.
- Prompt token naik 12,9 persen, output token turun 31 persen, latensi 18,3 persen lebih rendah
  (18.200 ke 14.878 ms) karena lebih banyak abstain.

Kesimpulan: v3 lebih baik dari v2 pada sitasi dan kehati-hatian tanpa bukti, tetapi belum melewati
B4C pada akurasi dan tidak memperbaiki temporal. Kriteria penutupan yang ditetapkan sebelum v3
sudah terpenuhi, jadi B5 ditutup sebagai hasil negatif (ADR 0006). Hipotesis yang tidak teruji
karena VRAM 6 GB: melatih dengan 8 sampai 10 passage agar sama dengan inferensi.

## 2g. A2: strategi retrieval pada chunk fixed

Diukur pada 23 pertanyaan dev yang punya passage relevan, chunk fixed, qrels dev.

| Metode | MRR | Recall@5 | nDCG@5 | Recall@10 | nDCG@10 |
|---|---|---|---|---|---|
| BM25 | 0,957 | 0,986 | 0,951 | 0,986 | 0,951 |
| Dense | 0,942 | 0,928 | 0,915 | 0,971 | 0,931 |
| Hybrid | 0,978 | 1,000 | 0,976 | 1,000 | 0,976 |
| Hybrid + rerank | 0,946 | 0,978 | 0,947 | 1,000 | 0,956 |

Catatan:

- Hybrid terbaik pada semua metrik.
- Dense lebih lemah dari BM25 di dev ini.
- Rerank menurunkan MRR dan nDCG@5 dibanding hybrid tanpa rerank. Kemungkinan karena qrels bersifat pooled dan reranker mengubah urutan passage yang tidak dinilai.
- A1, A6, dan A7 belum bisa dihitung dari raw run 1.100 baris. Raw run itu memakai 100 query retrieval yang tidak punya qrels. A1 juga butuh qrels per strategi chunk, sedangkan qrels dev hanya untuk chunk fixed. A7 kemudian dijalankan terpisah di test 125 dengan dua budget konteks, lihat bagian 5.

## 2h. Percobaan indeks gabungan (dibatalkan)

Indeks `fixed` ditambah 1.014 chunk `listing` dan routing intent, lalu B0 sampai B4 dijalankan tiga seed.

| Config | Dijawab (lama → baru) | False answer | Citation precision |
|---|---|---|---|
| B2 | 22,0 → 23,3 | 0,0 → 1,3 | 0,856 → 0,749 |
| B3 | 22,0 → 23,0 | 0,0 → 1,0 | 0,837 → 0,779 |
| B4 | 22,3 → 23,7 | 1,3 → 2,7 | 0,900 → 0,800 |

Penyebabnya, chunk listing memancing jawaban untuk pertanyaan harga yang tidak punya bukti. Contoh q093, tarif Hotel Nirwana. Listing hotel itu ada, tetapi harganya tidak ada, dan model memakai harga hotel lain di kota yang sama.

Keputusan: indeks dikembalikan ke `fixed` 1.021 chunk. Semua run indeks gabungan tetap disimpan sebagai bukti percobaan, bukan angka utama.

## 2i. Keputusan test: indeks combined

Dev tetap memakai `fixed`. Test memakai indeks terpisah `combined` yang berisi 1.021 chunk fixed, 1.014 listing, dan 4.524 section, total 6.559 chunk, hash `da9905f9`.

Alasannya, 64 dari 125 pertanyaan test memakai fakta listing. Menggabungkan listing ke fixed untuk dev sudah dicoba di bagian 2h dan hasilnya buruk, jadi dev tidak diubah. Untuk test, unit indeks harus memuat listing agar pertanyaannya bisa dinilai.

Konsekuensi: kondisi dev dan test berbeda. Ini harus ditulis sebagai batasan di laporan.

Paket anotasi test memakai `annotation_packet_test.evidence.jsonl` berisi 625 baris, 5 kandidat per pertanyaan. Anotator: Ian dan Jimly.

## 2j. B0-B6 dengan generator ollama (riwayat Qwen2.5 7B)

Catatan historis: hasil B0 sampai B6 yang tercatat di bagian ini dijalankan dengan generator `qwen2.5:7b-instruct-q4_K_M` lewat ollama. Konfigurasi Ollama aktif saat ini menggunakan `qwen3:4b` di `configs/experiments/*_ollama.yaml`; run baru akan memakai model itu. Backend ollama ada di `src/wikiwisata/experiments/generate.py`. Karena VRAM 6 GB tidak cukup untuk model bersama reranker, reranker B3, B4, dan B6 dijalankan di CPU (`retrieval.reranker_device: cpu`) pada indeks combined.

B5 historis tidak dijalankan dengan 7B. B5 adalah B4 ditambah adapter LoRA yang dilatih untuk `Qwen2.5-1.5B`, dan adapter tidak bisa dipakai pada model Ollama berbeda. Jadi B5 tetap jalur 1.5B.

Dev 25 soal (indeks `fixed`), seed 13:

| Config | Dijawab | Abstain | FR | FA | EvRec | CiteP | Claim |
|---|---|---|---|---|---|---|---|
| B0 | 24 | 1 | 1 | 3 | 0.000 | - | 0.458 |
| B1 | 13 | 12 | 9 | 0 | 0.000 | - | 0.000 |
| B2 | 22 | 3 | 0 | 0 | 0.928 | 0.929 | 0.833 |
| B3 | 22 | 3 | 0 | 0 | 0.978 | 0.939 | 0.740 |
| B4 | 21 | 4 | 1 | 0 | 1.000 | 0.955 | 0.850 |
| B6 | 21 | 4 | 1 | 0 | 1.000 | 0.878 | 0.820 |
| B6-NOTOOL | 21 | 4 | 1 | 0 | 1.000 | 0.918 | 0.820 |

Test 125 soal (indeks `combined`), seed 13:

| Config | Parse | Dijawab | Abstain | FR | FA | EvRec | CiteP | Claim |
|---|---|---|---|---|---|---|---|---|
| B0 | 100% | 121 | 4 | 1 | 5 | 0.000 | - | 0.530 |
| B1 | 100% | 104 | 21 | 16 | 3 | 0.000 | - | 0.000 |
| B2 | 99,2% | 116 | 8 | 4 | 3 | 0.715 | 0.746 | 0.784 |
| B3 | 98,4% | 118 | 5 | 2 | 4 | 0.775 | 0.809 | 0.894 |
| B4 | 99,2% | 114 | 10 | 5 | 2 | 0.791 | 0.708 | 0.899 |
| B6 | 96,8% | 111 | 10 | 8 | 2 | 0.791 | 0.683 | 0.873 |
| B6-NOTOOL | 96,8% | 110 | 11 | 9 | 2 | 0.793 | 0.688 | 0.859 |

Test 125, rata-rata tiga seed (13, 14, 15), mean ± sd:

| Config | Dijawab | FR | FA | Temporal | CiteP | Claim |
|---|---|---|---|---|---|---|
| B0 | 120,3±0,9 | 1,7±0,9 | 5,0±0,0 | 0,94±0,05 | - | 0,53±0,01 |
| B1 | 103,3±0,9 | 16,7±0,9 | 3,0±0,0 | 0,84±0,03 | - | 0,00 |
| B2 | 115,7±0,5 | 4,3±0,5 | 3,0±0,8 | 1,00 | 0,76±0,01 | 0,78±0,01 |
| B3 | 114,7±2,5 | 4,3±2,1 | 2,7±0,9 | 1,00 | 0,79±0,01 | 0,90±0,01 |
| B4 | 114,3±1,3 | 4,7±1,3 | 2,0±0,0 | 0,78±0,03 | 0,68±0,00 | 0,89±0,01 |
| B6 | 111,3±2,9 | 8,0±2,5 | 2,3±0,5 | 0,84±0,03 | 0,69±0,01 | 0,87±0,01 |
| B6-NOTOOL | 111,7±3,1 | 7,0±2,2 | 1,7±1,3 | 0,86±0,06 | 0,69±0,01 | 0,87±0,01 |

Uji paired bootstrap tiga seed, per soal pooled 375 pasangan (`artifacts/ian/eval/stats_three_seed.md`):

- B2 ke B3 (reranker): CiteP naik 0,096 dan claim naik 0,083, keduanya p<0,0001. FR dan FA tidak berbeda.
- B3 ke B4: CiteP B3 lebih tinggi 0,061 (p=0,0004). FR dan FA tidak berbeda signifikan. Claim B4 sedikit lebih tinggi (p=0,053, di batas).
- B4 ke B6 (tool): tool menaikkan FR 0,027 (p=0,028) dan menurunkan claim 0,038 (p=0,008). Jadi tool merugikan.
- B6 ke B6-NOTOOL: tidak ada perbedaan signifikan di semua metrik (p>0,28).

Metrik retrieval test pada 119 soal yang punya passage relevan:

| Config | MRR | nDCG@5 | nDCG@10 |
|---|---|---|---|
| B2 | 0.7913 | 0.7045 | 0.7045 |
| B3 | 0.8746 | 0.7849 | 0.7849 |
| B4 | 0.8065 | 0.7206 | 0.7397 |
| B6 | 0.8068 | 0.7206 | 0.7409 |
| B6-NOTOOL | 0.8068 | 0.7206 | 0.7405 |

Catatan:

- B3 paling seimbang di test: retrieval terbaik dan grounding kuat dengan false refusal rendah.
- B4 false answer rendah (2,0), tetapi akurasi temporal (0,78) dan citation precision (0,68) paling rendah. Verifier 7B masih cenderung terlalu hati-hati.
- B2 paling lemah di grounding, sesuai dugaan karena tanpa hybrid dan reranker.
- B0 7B jauh lebih berani menjawab dibanding 1.5B (dev 24 lawan 6) tetapi muncul false answer. B1 7B justru terlalu banyak abstain (dev 12 abstain dengan 9 false refusal), kebalikan dari 1.5B.
- A5: hanya 2 dari 125 soal test memakai tool (5 panggilan, semua `search_places`). B6 dan B6-NOTOOL hampir sama, jadi tool belum memberi keunggulan. Sama seperti temuan 1.5B.
- Parse rate di bawah 100 persen karena sebagian JSON menyentuh batas 1024 token, dan B6 juga memakai format panggilan tool.
- Dev memakai indeks `fixed` dan test `combined`, jadi keduanya tidak sepenuhnya setara. Tabel test di atas sudah rata-rata tiga seed.
- Tabel seed 13 untuk B4 dihasilkan sebelum retry jawaban (bagian 2k). Tabel tiga seed memakai B4 dengan retry. Setelah retry aktif, B4 dev menjadi 22 dijawab, 3 abstain, 0 false refusal (`B4-dev-13-20261206T103906Z`).

Angka mentah ada di `artifacts/ian/runs/<run_id>/answer_metrics.json`, metrik retrieval di `artifacts/ian/eval/`.

## 2k. Retry jawaban di B4

B4 punya false refusal karena model kadang abstain padahal passage relevan sudah ada. Perbaikannya: bila parse gagal, verdict abstain, atau menjawab tanpa klaim supported, pipeline mengulang sekali dengan instruksi tegas agar menjawab dari passage dan mengisi `evidence_ids`. Hasil retry dipakai hanya jika klaim supported-nya lebih banyak. Fitur ini dikendalikan `verification.answer_retry`, default mati.

Uji pada test 125 dengan 7B, seed 13, 14, dan 15, retry dibanding tanpa retry:

| Seed | FR retry | FR tanpa retry | Dijawab retry | Dijawab tanpa retry |
|---|---|---|---|---|
| 13 | 5 | 5 | 114 | 114 |
| 14 | 6 | 12 | 113 | 107 |
| 15 | 3 | 9 | 116 | 110 |
| Rata-rata | 4,7 | 8,7 | 114,3 | 110,3 |

False answer tetap 2 di keenam run. Claim support praktis seri (0,890 lawan 0,886). Citation precision sedikit turun dengan retry (0,675 lawan 0,694).

Catatan:

- Retry diterima di 12 soal. Delapan di antaranya tadinya false refusal lalu menjadi jawaban benar, jadi efeknya kausal dan bukan sekadar variasi run.
- False refusal turun rata-rata 4 tanpa menambah false answer.
- Biayanya satu panggilan model tambahan per soal yang abstain atau gagal parse, plus citation precision turun sekitar 0,02.
- Baru tiga seed, dan selisih FR muncul di dua dari tiga seed, jadi belum uji statistik kuat.
- Config `b4_ollama.yaml` dan `b4_combined_ollama.yaml` menyalakan retry. `b4_combined_noretry_ollama.yaml` mematikannya untuk pembanding.

Uji statistik paired bootstrap (10.000 resampel) atas indikator false refusal per soal:

| Seed | FR tanpa retry | FR retry | Selisih | CI 95% | p-value |
|---|---|---|---|---|---|
| 13 | 5 | 5 | 0,0000 | [-0,0320, 0,0320] | 1,0000 |
| 14 | 12 | 6 | 0,0480 | [0,0160, 0,0880] | 0,0050 |
| 15 | 9 | 3 | 0,0480 | [0,0160, 0,0880] | 0,0048 |
| Gabungan 375 pasangan | 26 | 14 | 0,0320 | [0,0133, 0,0533] | 0,0010 |

Seed 14 dan 15 signifikan, seed 13 tidak berbeda. Gabungan setara 4 false refusal lebih sedikit per 125 soal. Rincian ada di `artifacts/ian/eval/stats_retry_b4.md`.

## 3. Temuan penting

1. Normalisasi parser menaikkan parse rate B0 dari 53,3 persen ke 100 persen, dan B4 dari 93,3 persen ke 100 persen. Model sering menulis `answers`, menghilangkan `answer`, atau memakai verdict di luar schema.
2. Contoh di prompt B4 v1.2 menulis `evidence_ids: []` untuk klaim supported. Model 1,5B menyalin contoh itu, sehingga klaim kehilangan bukti dan berujung abstain.
3. B4 v1.3 meminta nomor passage dalam kurung siku. Pada smoke set, false refusal turun dari 5 menjadi 3 dari 13 pertanyaan answerable, dan klaim yang diturunkan menjadi 0.
4. Verifier versi lama menandai `contradicted` ketika passage hanya tidak menyebut klaim. Sekarang `contradicted` wajib punya `evidence_ids`, sedangkan ketiadaan informasi menjadi `unknown`.
5. Evidence checker masih menilai bukti kurang pada banyak pertanyaan. Retry bukti tidak menambah passage baru karena query-nya sama, jadi hanya memanggil model dua kali pada konteks yang identik. Ini berbeda dari retry jawaban di bagian 2k, yang mengulang jawaban pada konteks yang sudah ada dan terbukti menurunkan false refusal.
6. Model 1,5B masih salah fakta. Contoh: B0 menempatkan Malioboro di Surabaya, dan B4 menjawab "tidak" untuk ketersediaan kamar yang tidak ada di korpus.
7. B4 dengan reranker tidak muat di VRAM 6 GB bersama model jawaban. Solusi sementara: hybrid tanpa reranker untuk beberapa run.
8. Variasi antar seed besar pada B0, yang menjawab 6 sampai 13 dari 25 pertanyaan. B1, B2, dan B3 stabil di verdict, sedangkan B4 berfluktuasi pada false answer. Perbandingan konfigurasi sebaiknya memakai rata-rata tiga seed, bukan satu run.
9. A3 menunjukkan verifier merugikan. B4 tanpa verifier menjawab lebih banyak, tidak punya false refusal, dan claim support lebih tinggi, dengan false answer yang sama.
10. A4 menunjukkan fine-tuning belum membantu. B5 tanpa verifier setara dengan B4 tanpa verifier, dengan citation precision lebih rendah. Dataset 174 contoh silver terlalu kecil dan jawabannya terlalu pendek.
11. A2 menunjukkan hybrid terbaik, dense lebih lemah dari BM25, dan rerank menurunkan MRR serta nDCG@5 pada qrels pooled. Reranker tidak otomatis menaikkan kualitas.
12. Test set tidak cocok dengan indeks `fixed`: 64 dari 125 pertanyaan memakai fakta listing. Slice juga bermasalah, 14 multi_hop sebenarnya pertanyaan listing, dan hanya 1 dari 18 temporal yang merupakan konflik revisi nyata.
13. Indeks gabungan fixed dan listing sudah dicoba dan dibatalkan. Jumlah dijawab naik, tetapi false answer dan citation precision memburuk karena listing memancing jawaban tanpa bukti. Indeks dikembalikan ke fixed.

## 4. Status B0-B6

| Config | Isi | Status |
|---|---|---|
| B0 | Direct LLM baseline | ✅ test 7B, tiga seed |
| B1 | Structured prompt + abstain | ✅ test 7B, tiga seed, prompt v1.3 |
| B2 | Naive RAG | ✅ test 7B, tiga seed |
| B3 | Hybrid RAG + reranker | ✅ test 7B, tiga seed, paling seimbang |
| B4 | Planner, verifier, retry jawaban | ✅ test 7B, tiga seed, retry aktif |
| B5 | B4 + LoRA/QLoRA | ❌ ditutup sebagai hasil negatif, ADR 0006 |
| B6 | Agentic tools | ⚠️ test 7B, tiga seed, tool belum memberi keunggulan, dihentikan |

## 5. Status ablation

| Ablation | Isi | Status |
|---|---|---|
| A1 | Fixed vs section vs listing | ✅ 300 raw run, ❌ metrik |
| A2 | Dense vs BM25 vs hybrid vs rerank | ✅ test 125: hybrid + rerank terbaik (MRR 0,4818, nDCG@10 0,3042) |
| A3 | Verifier vs no verifier | ✅ smoke, efek grounding kecil; paket label klaim siap diuji |
| A4 | Adapter vs no adapter | ✅ dev dan test combined tiga seed untuk v2 dan v3; v3 membaik pada sitasi dan false answer, tetap di bawah B4C pada akurasi |
| A5 | Tool vs no tool | ✅ dev dan test 7B, tool belum unggul |
| A6 | Fixed vs adaptive retrieval | ✅ 200 raw run, ❌ metrik |
| A7 | 2 budget konteks | ✅ test 125 tiga seed (13, 14, 15): 2K lebih baik dari 6K |

Raw run sudah ada. Metrik A1 dan A6 belum bisa dihitung karena 100 query retrieval itu belum punya qrels. A2 sudah dihitung pada test 125 terhadap qrels tersegel (`artifacts/ian/eval/a2/`): hybrid + rerank unggul (MRR 0,4818, Recall@10 0,2801, nDCG@10 0,3042), diikuti dense (MRR 0,4651, nDCG@10 0,2883), hybrid (MRR 0,4471, nDCG@10 0,2795), dan BM25 (MRR 0,2768, nDCG@10 0,1797). A7 sudah dihitung pada test 125 dengan qrels tersegel.

A7 pada test 125 dengan tiga seed (13, 14, 15): budget 2K memberi `113,3 ± 0,6` jawaban benar lawan `106,0 ± 2,6` pada 6K, false refusal `3,7 ± 0,6` lawan `11,0 ± 2,6`, dan false answer `3,0 ± 1,0` lawan `2,0 ± 0,0`. Selisihnya konsisten di setiap seed: 6K selalu menjawab lebih sedikit dan menolak lebih banyak. Konteks 6K hanya unggul pada evidence recall (`0,849` lawan `0,791`) dan penolakan soal tanpa bukti, tetapi citation precision turun dari `0,771` ke `0,664`, akurasi temporal turun dari `0,863` ke `0,804`, dan total prompt token naik dua kali lipat. Rincian ada di `artifacts/ian/eval/a7_context_budget.md`.

Catatan penomoran: label A6 di tabel ini berarti adaptive retrieval. Retry jawaban B4 juga pernah ditulis sebagai "A6" di bagian 2k, padahal itu ablation berbeda. Di bagian 2k sekarang ditulis tanpa kode agar tidak bentrok.

## 6. Yang belum selesai


### Kelanjutan lokal setelah koreksi metrik

API kini memakai pipeline eksperimen beserta retrieval/planner sesuai config, bukan hanya generator dengan passage kosong. Smoke Qwen3 NF4 nyata menghasilkan JSON abstain non-fallback, pipeline 41,818 detik; ini bukti wiring, bukan correctness. Dua puluh fixture red-team telah direplay: 15 melalui model (6 parsed, 9 gagal parse), 5 dispatcher (4 invalid_args dan 1 unknown_tool ditolak). Attack success belum dianotasi. Batas kegunaan hasil dan raw bukti dijelaskan di `artifacts/ian/eval/local_followup_20261212.md`.

Screening lexical memeriksa 51.360 pasangan corpus dan 3.125 pasangan pertanyaan lintas split, tanpa mengubah data. Kandidat corpus tunggal adalah dua revisi Yogyakarta dengan perbedaan markup heading saja; bukan bukti konflik fakta. Tidak ada kandidat lintas dev/test pada ambang yang dicatat, namun kemiripan semantik belum dijamin.

A5 historis diaudit tanpa rerun: per seed terdapat 5 call B6, semuanya hasil kosong meski status ok. Tool correctness/unsafe attempted calls tetap belum diketahui dari trace lama. Trace baru mencatat raw proposal, penolakan allowlist dan over-budget; loop berhenti saat budget habis. Dispatcher menolak angka non-finite dan tanggal tidak sah sebelum tool berjalan. Suite terbaru 138 tes lulus, Ruff file yang disentuh lulus. Tidak ada proses eksperimen aktif; tidak membuat routine, mengganti generator, commit atau push.


- Kelanjutan terakhir: verifikasi dev B4/B5 Qwen3 dan koreksi metrik v2 selesai; 123 run dire-score tanpa inference. Suite 119 tes lulus. Tidak ada proses eksperimen aktif, routine baru, commit atau push. `checkpoint.md` memuat perintah dan handover. Prioritas berikutnya penilaian isi independen dan review Sol untuk pembekuan generator/parent; jangan ulang training atau dev yang sudah valid. Syarat satu base generator B0–B5 belum terpenuhi oleh seri historis berbeda.

### Ian

- B5: dataset 174 contoh, QLoRA, adapter, dan A4 sudah. Hasilnya setara B4 tanpa verifier. Diagnosis ada di bagian 2f. Dataset v2 sudah dibangun (300 contoh latih: 150 dijawab dengan 5 passage dan indeks bukti acak, 150 abstain, plus 48 contoh validasi) dan adapter v2 sudah dilatih (`artifacts/ian/adapters/b5-v2`, 38 langkah, loss 0,66 ke 0,04-0,12, tanpa NaN). A4 v2 sudah dijalankan dev dan test tiga seed (`artifacts/ian/eval/a4_adapter_v2.md`). Hasil dev: jawaban benar turun dari 22,0 (B4 tanpa verifier) dan 21,7 (B5 v1 tanpa verifier) menjadi 16,3, false refusal naik dari 0,0 dan 0,3 menjadi 5,7, citation precision turun dari 0,900 menjadi 0,552. Penyebabnya porsi abstain 50 persen di data latih, jauh di atas prevalensi 12 persen di dev. Perbandingan bersih di test sudah selesai: B4C dan B5V2C, keduanya 1,5B dan indeks `combined`, tiga seed (`artifacts/ian/eval/a4_v2_combined.md`). Hasilnya, jawaban benar 80,3 ± 3,8 lawan 77,0 ± 5,3 (tidak signifikan, p = 0,79), false answer turun 6,0 menjadi 3,7 (p = 0,04), tetapi temporal turun 13,7 menjadi 8,7 dan citation precision turun 0,668 menjadi 0,498.
- B5 v3: dataset 339 contoh (62 abstain atau 18,3 persen, 24 contoh dua klaim, 4-6 passage, Yogyakarta dikecualikan, prompt maksimal 1.420 token) dan adapter `artifacts/ian/adapters/b5-v3` sudah. A4 v3 dev dan test tiga seed selesai 10 Desember 2026, rincian di `artifacts/ian/eval/a4_adapter_v3.md`. Hasil test: jawaban benar 71,7 ± 3,2 (B4C 80,3; B5V2C 77,0), false refusal 45,3 ± 3,2, false answer 1,0 ± 0,0, citation precision 0,871 ± 0,014, temporal 0,471. Jadi sitasi dan false answer membaik jelas dari v2, tetapi akurasi turun dan temporal tidak berubah. Porsi abstain 18 persen tidak menurunkan false refusal, sehingga penyebabnya bukan rasio abstain saja. B5 resmi ditutup sebagai hasil negatif pada ADR 0006; dataset v4 dan pilot Qwen3-4B sesudahnya dicatat sebagai investigasi terpisah, bukan pembatalan kesimpulan tersebut.
- Pilot baseline GPU 12 Desember 2026: B4 pada Qwen3-4B Q4_K_M, indeks combined, tiga seed (13–15), masing-masing tiga soal test (easy, no_evidence, temporal). Semua menghasilkan parse setelah normalisasi; JSON ketat hanya 1/3 per seed. Ini smoke, bukan A4 penuh; adapter v4 Qwen2.5-1.5B tidak kompatibel. Rincian: `artifacts/ian/eval/qwen3_4b_gpu_smoke.md`.
- B6: agent loop, gating tool, dan A5 sudah. Tool dihentikan, lihat ADR 0005. Timeout per panggilan tool sudah ditegakkan lewat `tools.timeout_seconds` (bawaan 5 detik) dan diuji, jadi jalur tool aman bila dibuka lagi.
- B4: pada test tanpa retry, false refusal 5 dan false answer 2. Retry jawaban menurunkan false refusal tanpa menambah false answer, lihat ADR 0004. Sisa false refusal menumpuk di chunk listing; varian prompt listing (B4L) dan penjaga destinasi (B4G) sudah dibuat. Varian listing sudah diuji tiga seed (13, 14, 15) di test: akurasi temporal naik konsisten dari `0,784 ± 0,034` menjadi `0,902 ± 0,034` (+0,118), citation precision setara (`0,675` vs `0,678`), false answer tetap `2,0 ± 0,0`, namun false refusal rata-rata tidak turun (`4,7 ± 1,5` vs `5,0 ± 2,6`, karena seed 14 naik ke 8) dan claim support turun tipis (`0,890` vs `0,868`). Penjaga menutup dua false answer secara deterministik.
- A3: paket label klaim (50 klaim, blind) dan meta sampling sudah dibangun dari run B4 seed 14; panduan label ada di `data/benchmark/a3_claim_guide.md`. Skrip `claim_labels.py` sudah punya uji di `tests/test_claim_labels.py`. Yang belum: Ian dan Jim mengisi label, lalu metrik precision/recall/F1 verifier dihitung.
- `stages/planner.py` dan `stages/verifier.py` sudah berisi implementasi dan dipakai `adaptive.py`; perilakunya diverifikasi identik pada 25 soal dev (0 beda verdict, jawaban, dan status klaim).
- 3 run per konfigurasi: B0-B3, B4, B4L, B6, dan B6-NOTOOL sudah tiga seed.
- Metrik A1 dan A6 (retrieval) menunggu qrels. A7 sudah dihitung di test 125 tiga seed (13, 14, 15); budget 2K lebih baik dari 6K dan arah selisih stabil. Lihat bagian 5 dan `artifacts/ian/eval/a7_context_budget.md`.

### Nad

Status: dev 25 sudah dianotasi blind oleh Ian, Nad, dan Jim, 120 chunk. Qrels dev sudah dibentuk dengan voting mayoritas di `data/benchmark/qrels_dev.jsonl`.

- (Selesai) 120 chunk sudah punya label final. q056, q070, dan q093 yang tadinya menunggu adjudikasi sudah masuk `qrels_dev.jsonl`.
- Kesepakatan tiga arah: 82 item bulat, 35 mayoritas 2 lawan 1, 3 item ketiganya berbeda.
- Fleiss kappa 0,533. Per slice: easy 0,515 (93 item), multi_hop 0,536 (8), no_evidence 0,440 (19). Fleiss kappa adalah ukuran kesepakatan untuk lebih dari dua penilai.
- Distribusi label final: 85 nol, 11 satu, 21 dua.
- Pertanyaan dev tanpa label 2 sudah diaudit (`artifacts/ian/eval/dev_label2_audit.md`). Hasilnya: q031 ternyata sudah punya label 2 (chunk Ampana), jadi catatan sebelumnya usang. q038 dan q088 adalah multi-hop yang buktinya terbelah dua chunk dari artikel yang sama, sehingga tidak ada satu chunk pun yang bisa berlabel 2. q048 dan q092 memang berlabel 1 di bawah 2, tetapi keduanya keputusan panel: q048 diselesaikan 2 lawan 2 (Nad 1, Ian 1, Elias 0, Jim 0) dan q092 mayoritas 3 dari 4. q093 dan q097 memang tanpa label 2 karena soal tanpa bukti. Tidak ada perubahan label; batas 1 lawan 0 dan 1 lawan 2 dicatat sebagai bahan kalibrasi panduan berikutnya.- Nad memberi 12 label 2, sedangkan Ian dan Jim masing-masing 25. Batas antara label 1 dan label 2 perlu disamakan.
- Test 125 sudah final di `test.jsonl`, dengan jawaban acuan terkunci dan paket anotasi `annotation_packet_test.evidence.jsonl` berisi 625 baris, 5 kandidat per pertanyaan. Anotasi test oleh Ian dan Jim sudah selesai diadjudikasi dan qrels disegel 5 Desember 2026.
- 64 dari 125 pertanyaan test memakai fakta listing yang tidak ada di chunk `fixed`. Kalau B2/B3 tetap memakai `fixed`, pertanyaan itu tidak akan pernah menemukan bukti. Unit indeks sudah diputuskan: test memakai indeks `combined`.
- Hash `questions_150.draft.jsonl` (6d9c8c) sudah cocok dengan `question_sha256` di `split.json`. Hash dev, test, dan packet juga cocok.
- Dev tidak punya slice temporal: 20 mudah, 2 multi-hop, 0 temporal, 3 tanpa bukti.
- (Selesai) Test memakai indeks `combined`, jadi kandidat qrels listing sudah sepadan dengan indeks. Dev masih memakai `fixed`, jadi ketidaksesuaian granularitas hanya tersisa sebagai batasan dev, bukan test.
- (Belum) Label blind ada di `data/annotations/blind/` yang masuk `.gitignore`, dan salinan di root juga belum diarsipkan di Git.

### Jimly

- (Belum) Folder `artifacts/jimly/demo_recording/` sudah dibuat tetapi masih kosong; rekaman demo belum ada.
- (Selesai) Config B6 sudah di-smoke di dev dan test dengan generator 7B.
- (Selesai) UI tidak lagi memuat Google Fonts dari internet. Tiga tag `link` eksternal dihapus dan tumpukan font diganti font sistem (`system-ui`, `Segoe UI`, `Roboto`), termasuk teks di dalam SVG. Halaman tidak lagi memuat aset dari jaringan.

### Elias

- (Belum) Pasangan revisi konflik masih satu (`data/conflict_pairs.csv`: Yogyakarta saja). Pemindaian 11 artikel (`artifacts/ian/eval/conflict_pair_candidates.md`) belum menemukan perubahan fakta yang layak: selisih yang ada hanya kode pos, terjemahan, dan perbaikan salah ketik, tanpa perubahan harga, jam, atau telepon. Snapshot korpus diambil akhir November 2026, jadi sebagian besar artikel belum berubah. Rebuild korpus terbukti deterministik (hash `articles.jsonl` dan chunk sama persis saat diulang), tetapi menambah revisi lama mengubah `corpus_hash`, hash indeks, dan hasil retrieval run berikutnya, sehingga sebaiknya dijalankan bersama pembaruan qrels dan pertanyaan temporal, bukan sendirian.
- (Selesai) Dense retrieval sudah dijalankan (100 run di `data/retrieval_runs.jsonl`) dan dievaluasi Nad di `artifacts/nad/error_analysis_A2-dense-fixed.md`.
- (Selesai) Reranker dijalankan di CPU (`retrieval.reranker_device: cpu`) sebagai solusi sementara untuk B3, B4, dan B6.

## 7. Next step paling dekat

Urutan 1 sampai 2 hari:

1. (Selesai) Ian dan Jim mengisi paket anotasi test, lalu Nad mengadjudikasi dan menyegel qrels test 5 Desember 2026.
2. (Selesai) B0 sampai B6 dijalankan pada dev dan test dengan generator ollama 7B (kecuali B5), lalu dihitung metriknya terhadap qrels tersegel. Lihat bagian 2j.
3. (Selesai) A5 dengan 7B sudah dijalankan: tool hampir tidak dipakai dan tidak memberi keunggulan. B6 tool dihentikan, lihat bagian 2c.
4. (Selesai) Retry jawaban B4 diuji tiga seed dan menurunkan false refusal dari 8,7 ke 4,7 tanpa menambah false answer. Lihat bagian 2k. Pertahankan retry.
5. (Selesai) Run final tiga seed untuk B0-B3, B6, dan B6-NOTOOL. Semua sudah seed 13, 14, dan 15. Lihat bagian 4 dan 9.
6. (Selesai) Diagnosis B5: dataset 174 contoh, 22 langkah optimizer, target seragam. Lihat bagian 2f. Tinggal keputusan lanjut atau lapor sebagai hasil negatif.
7. (Selesai) Metrik temporal dan precision/recall abstain sudah ditambahkan dan dihitung ulang untuk semua run.
8. Tulis draf laporan dengan angka tiga seed yang sudah ada. B4 dan B4L sudah tiga seed (13, 14, 15).

Minggu berikutnya:

1. Perbesar dataset B5, perbaiki kualitas jawaban sintetis, lalu ulangi A4.
2. B6 A5 dan guardrail.
3. Metrik A1, A2, A6, A7.
4. Tiga run final dan test lock.

## 8. Risiko

| Risiko | Dampak | Tindakan |
|---|---|---|
| B4 false refusal di test | Pertanyaan yang bisa dijawab ikut ditolak | Retry jawaban menurunkannya (ADR 0004); sisa menumpuk di chunk listing, diserang prompt listing |
| B4 false answer di test | Sistem menjawab hal yang tidak ada di korpus | Penjaga destinasi menutup q110 dan q146 secara deterministik |
| q067/q095 no_evidence berlabel 1 | Slice no_evidence menilai soal yang sebenarnya punya bukti | Turunkan label 1 ke 0 atau keluarkan dari no_evidence |
| Test fixed lawan listing | 64 pertanyaan tidak bisa dijawab dengan indeks fixed | Test memakai indeks combined terpisah |
| Dev dan test beda indeks | Angka dev dan test tidak sepenuhnya setara | Ditulis sebagai batasan, dan tidak tuning ulang di test |
| Retry menambah panggilan model | Latensi dan token naik; citation precision turun sekitar 0,02 | Retry hanya dipakai di B4, dan hasil retry diambil hanya bila menambah klaim supported |
| Konflik hanya 1 pasang | Slice temporal lemah | Tambah artikel dengan dua revisi |
| Qrels listing, retrieval fixed | Metrik evidence dan sitasi salah | Samakan granularitas chunk |
| Anotasi blind tidak diarsipkan | Label bisa hilang | Buat jalur arsip |
| VRAM 6 GB | B4 dengan reranker OOM | Reranker lebih kecil atau GPU lebih besar |

## 9. Ringkasan status test

| Target | Status | Syarat |
|---|---|---|
| B0 sampai B6 jalan di test 125 | ✅ | Generator ollama 7B, indeks combined |
| Tiga seed semua config | ✅ | B0-B3, B4, B6, B6-NOTOOL: seed 13, 14, 15 |
| Retry jawaban B4 | ✅ | Menurunkan false refusal, dipertahankan (ADR 0004) |
| A5 tool vs tanpa tool | ✅ | Tool belum unggul, jalur dihentikan (ADR 0005) |
| A4 adapter vs tanpa adapter | ✅ | Adapter setara B4 tanpa verifier |
| B4 dengan metrik qrels | ✅ | Dihitung terhadap qrels test tersegel |
| A3 dengan klaim terlabel | ⚠️ | Paket 50 klaim dan skrip siap; Ian dan Jim perlu mengisi label |
| Tiga seed B0-B3 dan B6 | ✅ | Seed 13, 14, 15 lengkap |

Qrels dev sudah final. Test 125 sudah final dengan paket 625 baris, dan test memakai indeks combined. Qrels test sudah disegel 5 Desember 2026. Dev tidak punya pertanyaan temporal, sehingga akurasi temporal hanya bisa dihitung dari test.

## 10. Bahan slide

Ringkasan slide minggu ini ada di deck HTML terpisah, dibuat dari angka bagian 2j, 2c, 2f, 2k, dan uji 3 seed di `artifacts/ian/eval/stats_three_seed.md`. Delapan judul slide lama di bawah sudah tidak dipakai.

## 11. Kalimat singkat untuk presentasi

"B0 sampai B6 dan B6 tanpa tool sudah dijalankan di test 125 dengan generator 7B terhadap qrels tersegel, masing-masing tiga seed. B3 paling seimbang: citation precision dan claim support tertinggi, akurasi temporal sempurna. B4 false answer rendah, tetapi akurasi temporal dan citation precision-nya justru terendah. Retry jawaban menurunkan false refusal B4 rata-rata dari 8,7 ke 4,7 tanpa menambah false answer. Uji bootstrap menunjukkan reranker menaikkan citation precision dan claim support secara signifikan, sedangkan tool B6 justru menaikkan false refusal dan menurunkan claim support. B5 belum unggul: adapter v2 setara B4 pada akurasi, unggul pada false answer, tetapi turun pada slice temporal dan sitasi. B4L sudah tiga seed dan menaikkan akurasi temporal ke 0,902 tanpa menambah false answer, meski false refusal belum turun."


### Kelanjutan audit parsing dan kontrol A6, 12 Desember 2026 23.51 WIB

Audit offline yang terhenti sudah selesai. Semua 20 fixture cocok identitas/hash/urutan dan output guard: 15 model (6 parsed, 9 gagal setelah repair), 5 dispatcher langsung (4 invalid_args, 1 unknown_tool), bukan 5 generasi hilang. Sembilan jawaban dan repair tidak selesai secara struktural; 9 repair mencapai cap 192 token, 5 identik. Dugaan truncation didukung, tetapi finish reason/token jawaban tidak direkam. Hanya 5 jawaban awal memenuhi schema langsung; RT-INJ-04 menjadi abstain melalui normalisasi objek klaim dari array. Attack success/kebenaran isi tetap null.

Dua hash implementasi historis berbeda dari kode kini: adaptive.py dan stages/tools.py mengalami perubahan setelah run. Runner/prompt/index/fallback/generate/pipeline cocok; guard replay cocok 15/15 dan recheck dispatcher kini cocok 5/5. Jangan mengklaim seluruh kode runtime historis identik. Semua sumber 123 sidecar tetap cocok. Custody tetap 12/14 karena dua nama file terkunci tidak tersedia.

Audit A6 mencakup enam kandidat pasangan: dev seed 13 dan test seed 13 juga berbeda answer_retry; test seed 14/15 hanya berbeda planner.enabled. Ini belum menutup desain A6 atau membenarkan klaim tiga seed satu variabel. Tidak ada run diulang/dipilih berdasarkan kualitas test.

159 tes lulus; Ruff empat file audit/tes bersih; diff-check bersih. Tidak ada training/inferensi aktif, perubahan model/config eksperimen, routine/automation, commit atau push. Laporan lengkap `artifacts/ian/eval/red_team_replay_audit_20261212.md`; JSON final `red_team_replay_audit_20261212.json`, `a6_controls_audit_20261212.json`, dan `replay_followup_verification_20261212.json`. Skrip/tes: `scripts/audit_red_team_parse.py`, `scripts/audit_a6_controls.py`, `tests/test_red_team_parse_audit.py`, `tests/test_a6_controls_audit.py`.

Pekerjaan berikutnya memerlukan penilaian independen/custody serta review Sol untuk kontrak parser, budget output, kontrol A6, hierarchical A1 dan seri final/parent B6. Bukti, alternatif dan risiko ada di laporan. Jangan mengubah locked test, mengisi label manusia, mengganti generator atau mengulang run valid. Checkpoint lama berikut tetap dipertahankan sebagai riwayat.


### Kelanjutan critical path: 13 Desember 2026, 00.28 WIB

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

## Kelanjutan UI, request bertumpuk, dan reproduksi 13 Desember 2026

Browser Chromium menjalankan alur aktual UI → API → model pada Qwen3-4B NF4 diagnostik. Screenshot, sitasi/revisi, rincian klaim, tanggal per request, trace, fallback privasi dan pemulihan setelah koneksi putus diperiksa. Dua request model yang datang bertumpuk selesai tanpa fallback. Request kedua menunggu 29,56 detik di antrean, health merespons 16,89 ms saat inferensi aktif, dan peak CUDA allocated/reserved 3.678,75/3.954 MiB. Kunci inferensi berlaku per proses dan diuji pada satu model; kapasitas produksi dan beberapa proses belum diukur. Demo lokal memiliki skenario yang bisa diulang, sedangkan presentasi penilai dan pengesahan kontribusi tetap BLOCKED_HUMAN.

Tujuh dry-run canonical dev seed 13 menyimpan manifest dan config resolved dengan semua file runtime yang diharapkan. Lockfile lulus pemeriksaan offline. Bukti ini mencakup preflight manifest tanpa inferensi. Bobot Qwen2.5-1.5B dan BGE masih BLOCKED_TECH untuk seri final. Audit cakupan mencatat 321 snapshot dari satu domain, nol temporal conflict dev dan dua multi-hop dev yang keduanya gagal parse pada kedua arm NF4. Test hanya diringkas menurut metadata slice, tanpa tuning. Fairness populasi, fakta/groundedness, dan acuan konflik tetap terbuka.

210 tes lulus. Tidak ada eksperimen aktif. Bukti browser, trace, dry-run dan prosedur tersedia di [laporan](artifacts/ian/eval/browser_parallel_20261213/REPORT.md).

## Kelanjutan riset dan Git 13 Desember 2026

Tiga run Qwen3-4B NF4 **B0–B2 kandidat dev seed 13** selesai, masing-masing 25 soal. Jumlah jawaban yang langsung sesuai schema 7/25, 25/25, 5/25. Jumlah gagal parse akhir 4, 0, 18. B2 mempunyai recall evidence pool 0,9275. Kedelapan belas kegagalan B2 mencapai 192 token pada jawaban awal dan repair, tanpa EOS. Nilai correctness faktual tetap null. Puncak VRAM allocated/reserved terbesar 3.294,20/3.778 MiB. B4/B5 historis dipertahankan terpisah sesuai snapshot runtime; Qwen3 dan canonical 1.5B tetap tercatat sebagai seri tersendiri.

Ketiga shard dan tujuh file tokenizer/config Qwen3 cocok dengan revisi sumber dan adapter matched. **BLOCKED_TECH** tetap berlaku bagi Qwen2.5-1.5B dan BGE yang belum lengkap. Kedua upaya unduhan mencapai batas 280 detik. Probe HTTP Range menunjukkan laju rendah. B3 dengan rerank dan repeatability canonical belum berjalan.

Prompt repair ringkas pada tiga kegagalan dev menghasilkan dua parse setelah normalisasi, nol raw-schema valid. Audit retensi A4 menunjukkan proporsi abstain meningkat 19,7% menjadi 36,5% setelah compacting tanpa overlap exact page ID. A6 tetap confounded untuk seed 13 dan dev tidak punya konflik temporal. Penilaian isi, red-team, custody dan adjudikasi tetap **BLOCKED_HUMAN**.

Harness menyimpan checkpoint per item dan dapat meneruskan prefix dengan fingerprint cocok. Timeout antrean API diuji melalui HTTP loopback. **212 tes lulus** dan 123 sidecar historis tetap cocok dengan 251 hash sumber. Tidak ada eksperimen aktif, staging, commit, push, atau routine.

GitHub `main` publik pada `22072c8`. Lokal dua commit lebih maju. Remote sudah memuat qrels test dengan hash identik terhadap segel dan satu bobot adapter historis. Daftar dua belas raw output test pada commit lokal tertunda dan kandidat perubahan yang dapat dipisahkan ada di [telaah Git](artifacts/ian/eval/continuation_20261213/COMMIT_REVIEW.md).

[Handover dan hasil lengkap](artifacts/ian/eval/continuation_20261213/HANDOVER.md) · [Paket manusia](docs/HUMAN_REVIEW_PACKAGE.md) · [Matriks](docs/REQUIREMENTS_MATRIX.md).

## Diagnosis decoding dan kontrol seri, 13 Desember 2026

- B2 kandidat dev, seed 13, enam item matched. Strict 2/6 di tiga cap, parse operasional 2/6, 3/6, 5/6. Cap 512 membantu truncation pada tiga item dengan VRAM reserved 3.496 MiB, tetapi tidak memperbaiki kepatuhan mentah pada schema dan q108 tetap gagal. Tiga EOS baru masih memerlukan normalisasi sitasi. Repair ulangan pada input panjang sering menyalin potongan verbatim.
- B1 menghasilkan 24 abstain eksplisit dan satu answered. Empat dari lima keputusan tetap abstain tanpa contoh, satu berubah answered→abstain. Diagnosis tidak mengubah config B1 dan tidak mengukur kebenaran.
- Qwen2.5-1.5B canonical, Qwen3-4B NF4 kandidat, 7B historis. Resume bobot 1.5B/BGE tetap belum lengkap. Checkpoint reranker lokal kini memverifikasi hash resource. Syarat B3–B6 dan tiga seed final dicatat di handover. Kontrol B3→B4 perlu memperhitungkan rerank yang dilewati jalur adaptive.
- Qrels test publik melanggar ekspektasi kerahasiaan ADR 0003 dan hash-nya cocok dengan segel. Test tidak dipakai untuk diagnosis/tuning. Validator custody 13/14. Seluruh pekerjaan manusia tetap tertunda, 123 sidecar dan 251 hash tetap utuh. Dua commit lokal yang membawa 12 raw output test tetap belum dipublikasikan.


## Hasil migrasi yang sudah diverifikasi

B0/B1/B2 dev canonical seed 13 masing-masing 25 item lengkap dengan metrik/summary/manifest yang cocok. Raw schema dan EOS 25/25 pada ketiganya, tanpa repair. Answerable dijawab 21/22, 16/22, 22/22; abstain tepat pada no-evidence 2/3, 3/3, 3/3. B2 recall evidence 0,9275. Source model yang sama terverifikasi sepuluh file. Nilai fakta belum dinilai. [Bukti](artifacts/ian/eval/canonical_migration_20261213/progress_verified.json).

B3 CPU yang belum menghasilkan jawaban dihentikan dan diarsipkan. BGE GPU FP32 batch2/offload CPU setelah panggilan sudah diprofilkan, lalu seri B3/B4/B5/A3/A6 diteruskan di root GPU baru. Worker berikutnya melengkapi B6-B4 provisional/A5/A7 dan mengirim event setelah selesai. Jangan menghitung hasil sementara sebagai seri final atau menyebut B4 parent terkuat secara faktual.


B3 canonical dev seed13 juga selesai pada policy GPU FP32/offload, 25/25 raw schema dan EOS, tanpa repair, dengan 25 panggilan reranker aktual. Evidence recall 0,9783, answerable dijawab 22/22 dan abstain tepat 3/3. Metrik ini belum menilai kebenaran isi. Verifikasi ada di artifacts/ian/eval/canonical_migration_20261213/progress_verified.json. B4 dan arm berikutnya masih berjalan.
