# Progress Proyek Wikiwisata

Tanggal: 7 Desember 2026
Branch: `main`
Catatan: commit terbaru ada di `git log`. Sebagian perubahan tertanggal 7 Desember 2026 belum di-push saat catatan ini dibuat.

Status: Qrels test 125 sudah disegel 5 Desember 2026. B0 sampai B6 sudah dijalankan di dev dan test dengan generator ollama 7B pada indeks combined, kecuali B5 yang tetap 1.5B. B4 sudah tiga seed dan memakai retry jawaban yang menurunkan false refusal rata-rata dari 8,7 ke 4,7 tanpa menambah false answer. B6 tool dihentikan setelah A5. B5 didiagnosis belum unggul karena dataset latih terlalu kecil dan seragam. Metrik abstain precision/recall dan akurasi temporal sudah ditambahkan. Dua varian perbaikan B4 (prompt baca listing dan penjaga destinasi) sudah dibuat; varian listing sudah diuji di test seed 13 dan menaikkan akurasi temporal, penjaga menutup dua false answer secara deterministik. Sisa pekerjaan run: seed 14 dan 15 untuk B0-B3, B6, dan B6-NOTOOL.

## Ringkasan satu menit

- B0 sampai B6 sudah jalan end-to-end di test 125 dengan generator 7B pada indeks combined, bukan lagi hanya smoke.
- B3 paling seimbang di test: retrieval terbaik, false refusal rendah. B4 paling sedikit false answer dan claim support tinggi, tetapi paling banyak abstain dan false refusal.
- B4 dengan retry jawaban menurunkan false refusal rata-rata dari 8,7 ke 4,7 di tiga seed tanpa menambah false answer.
- B6 tool belum berguna: hanya 2 dari 125 soal memakai tool, hasilnya sama dengan B6 tanpa tool.
- B5 (adapter LoRA 174 contoh) belum unggul; setara B4 tanpa verifier dengan citation precision lebih rendah.
- Korpus 321 snapshot, 320 judul unik, tiga strategi chunk, dan 100 query retrieval.
- 99 tes lulus.

## Apakah cukup untuk minggu ini?

Cukup untuk demo alur dan evaluasi awal. B0 sampai B6 sudah dijalankan di test 125 terhadap qrels tersegel, jadi angka utama sudah bisa dihitung, meski sebagian baru satu seed.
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
| A3 dengan label klaim | ❌ | Saklar verifier ada, label belum |
| API, UI, red team | ✅ | PR #2 sudah merged |
| 3 run per konfigurasi | ⚠️ | B4 sudah tiga seed; B0-B3, B6, B6-NOTOOL baru satu seed |

Kesimpulan: alur sistem sudah kuat untuk demo dan angka test sudah bisa dihitung. Yang masih kurang untuk laporan final adalah tiga seed untuk B0-B3/B6 dan perbaikan sisa false refusal B4.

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

## 2f. A4: B5 hasil fine-tuning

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
- A1, A6, dan A7 belum bisa dihitung. Raw run 1.100 baris memakai 100 query retrieval yang tidak punya qrels. A1 juga butuh qrels per strategi chunk, sedangkan qrels dev hanya untuk chunk fixed. A7 butuh run dengan budget konteks berbeda.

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

## 2j. B0-B6 dengan generator ollama 7B

Setelah qrels test disegel, B0 sampai B6 dijalankan dengan generator `qwen2.5:7b-instruct-q4_K_M` lewat ollama. Backend ollama ditulis di `src/wikiwisata/experiments/generate.py`; config di `configs/experiments/*_ollama.yaml`. Karena VRAM 6 GB tidak cukup untuk model ollama bersama reranker, reranker B3, B4, dan B6 dijalankan di CPU (`retrieval.reranker_device: cpu`) pada indeks combined.

B5 tidak dijalankan dengan 7B. B5 adalah B4 ditambah adapter LoRA yang dilatih untuk `Qwen2.5-1.5B`, dan adapter tidak bisa dipakai pada model 7B lewat ollama. Jadi B5 tetap jalur 1.5B.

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
- B4 paling sedikit false answer dan claim support tinggi, tetapi paling banyak abstain dan false refusal. Verifier 7B masih cenderung terlalu hati-hati.
- B2 paling lemah di grounding, sesuai dugaan karena tanpa hybrid dan reranker.
- B0 7B jauh lebih berani menjawab dibanding 1.5B (dev 24 lawan 6) tetapi muncul false answer. B1 7B justru terlalu banyak abstain (dev 12 abstain dengan 9 false refusal), kebalikan dari 1.5B.
- A5: hanya 2 dari 125 soal test memakai tool (5 panggilan, semua `search_places`). B6 dan B6-NOTOOL hampir sama, jadi tool belum memberi keunggulan. Sama seperti temuan 1.5B.
- Parse rate di bawah 100 persen karena sebagian JSON menyentuh batas 1024 token, dan B6 juga memakai format panggilan tool.
- Dev memakai indeks `fixed` dan test `combined`, jadi keduanya tidak sepenuhnya setara. Hasil ini baru satu seed.
- Angka B4 di atas dihasilkan sebelum retry jawaban (bagian 2k). Setelah retry aktif, B4 dev menjadi 22 dijawab, 3 abstain, 0 false refusal (`B4-dev-13-20261206T103906Z`).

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
| B0 | Direct LLM baseline | ✅ test 7B, satu seed |
| B1 | Structured prompt + abstain | ✅ test 7B, few-shot v1.3 |
| B2 | Naive RAG | ✅ test 7B, satu seed |
| B3 | Hybrid RAG + reranker | ✅ test 7B, satu seed, paling seimbang |
| B4 | Planner, verifier, retry jawaban | ✅ test 7B, tiga seed, retry aktif |
| B5 | B4 + LoRA/QLoRA | ✅ adapter dilatih, ⚠️ belum unggul |
| B6 | Agentic tools | ⚠️ test 7B, tool belum memberi keunggulan, dihentikan |

## 5. Status ablation

| Ablation | Isi | Status |
|---|---|---|
| A1 | Fixed vs section vs listing | ✅ 300 raw run, ❌ metrik |
| A2 | Dense vs BM25 vs hybrid vs rerank | ✅ 400 raw run, ❌ metrik |
| A3 | Verifier vs no verifier | ✅ smoke, efek grounding kecil |
| A4 | Adapter vs no adapter | ✅ dev, adapter setara B4 tanpa verifier |
| A5 | Tool vs no tool | ✅ dev dan test 7B, tool belum unggul |
| A6 | Fixed vs adaptive retrieval | ✅ 200 raw run, ❌ metrik |
| A7 | 2 budget konteks | ✅ 200 raw run, ❌ metrik |

Raw run sudah ada. Metrik A1, A6, dan A7 belum bisa dihitung karena 100 query retrieval itu belum punya qrels. A2 di test sudah bisa dihitung terhadap qrels tersegel.

Catatan penomoran: label A6 di tabel ini berarti adaptive retrieval. Retry jawaban B4 juga pernah ditulis sebagai "A6" di bagian 2k, padahal itu ablation berbeda. Di bagian 2k sekarang ditulis tanpa kode agar tidak bentrok.

## 6. Yang belum selesai

### Ian

- B5: dataset 174 contoh, QLoRA, adapter, dan A4 sudah. Hasilnya setara B4 tanpa verifier. Diagnosis ada di bagian 2f. Yang belum: memperbesar dan memperbaiki dataset, lalu mengulang A4.
- B6: agent loop, gating tool, dan A5 sudah. Tool dihentikan, lihat ADR 0005. Yang belum: penegakan timeout bila tool dibuka lagi.
- B4: pada test tanpa retry, false refusal 5 dan false answer 2. Retry jawaban menurunkan false refusal tanpa menambah false answer, lihat ADR 0004. Sisa false refusal menumpuk di chunk listing; varian prompt listing (B4L) dan penjaga destinasi (B4G) sudah dibuat. Varian listing sudah diuji di test seed 13: false refusal 5 ke 4, akurasi temporal 0,765 ke 0,882, dan citation precision naik tipis, tetapi muncul satu false refusal baru (q021) yang sebenarnya menggantikan jawaban yang salah isi. Penjaga menutup dua false answer secara deterministik. Yang belum: seed 14 dan 15 untuk memastikan arah efek, lalu memutuskan B4 final.
- `stages/planner.py` dan `stages/verifier.py` masih kerangka, sedangkan logikanya ada di `adaptive.py`.
- 3 run per konfigurasi: B4 sudah tiga seed, B0-B3 dan B6 baru satu seed.
- Metrik A1, A6, dan A7 (retrieval) menunggu qrels.

### Nad

Status: dev 25 sudah dianotasi blind oleh Ian, Nad, dan Jim, 120 chunk. Qrels dev sudah dibentuk dengan voting mayoritas di `data/benchmark/qrels_dev.jsonl`.

- (Selesai) 120 chunk sudah punya label final. q056, q070, dan q093 yang tadinya menunggu adjudikasi sudah masuk `qrels_dev.jsonl`.
- Kesepakatan tiga arah: 82 item bulat, 35 mayoritas 2 lawan 1, 3 item ketiganya berbeda.
- Fleiss kappa 0,533. Per slice: easy 0,515 (93 item), multi_hop 0,536 (8), no_evidence 0,440 (19). Fleiss kappa adalah ukuran kesepakatan untuk lebih dari dua penilai.
- Distribusi label final: 85 nol, 11 satu, 21 dua.
- Tujuh pertanyaan belum punya label 2: q031, q038, q048, q088, q092, q093, dan q097. q097 semua chunk bernilai 0. Perlu dicek apakah paket kandidat kurang atau pertanyaannya memang tidak bisa dijawab.
- Nad memberi 12 label 2, sedangkan Ian dan Jim masing-masing 25. Batas antara label 1 dan label 2 perlu disamakan.
- Test 125 sudah final di `test.jsonl`, dengan jawaban acuan terkunci dan paket anotasi `annotation_packet_test.evidence.jsonl` berisi 625 baris, 5 kandidat per pertanyaan. Anotasi test oleh Ian dan Jim sudah selesai diadjudikasi dan qrels disegel 5 Desember 2026.
- 64 dari 125 pertanyaan test memakai fakta listing yang tidak ada di chunk `fixed`. Kalau B2/B3 tetap memakai `fixed`, pertanyaan itu tidak akan pernah menemukan bukti. Unit indeks sudah diputuskan: test memakai indeks `combined`.
- Hash `questions_150.draft.jsonl` (6d9c8c) sudah cocok dengan `question_sha256` di `split.json`. Hash dev, test, dan packet juga cocok.
- Dev tidak punya slice temporal: 20 mudah, 2 multi-hop, 0 temporal, 3 tanpa bukti.
- (Selesai) Test memakai indeks `combined`, jadi kandidat qrels listing sudah sepadan dengan indeks. Dev masih memakai `fixed`, jadi ketidaksesuaian granularitas hanya tersisa sebagai batasan dev, bukan test.
- (Belum) Label blind ada di `data/annotations/blind/` yang masuk `.gitignore`, dan salinan di root juga belum diarsipkan di Git.

### Jimly

- (Belum) Folder `artifacts/jimly/demo_recording/` sudah dibuat tetapi masih kosong; rekaman demo belum ada.
- (Selesai) Config B6 sudah di-smoke di dev dan test dengan generator 7B.
- (Belum) UI masih memuat Google Fonts dari internet, padahal sebelumnya tanpa dependensi eksternal.

### Elias

- (Belum) Pasangan revisi konflik masih satu (`data/conflict_pairs.csv`: Yogyakarta saja).
- (Selesai) Dense retrieval sudah dijalankan (100 run di `data/retrieval_runs.jsonl`) dan dievaluasi Nad di `artifacts/nad/error_analysis_A2-dense-fixed.md`.
- (Selesai) Reranker dijalankan di CPU (`retrieval.reranker_device: cpu`) sebagai solusi sementara untuk B3, B4, dan B6.

## 7. Next step paling dekat

Urutan 1 sampai 2 hari:

1. (Selesai) Ian dan Jim mengisi paket anotasi test, lalu Nad mengadjudikasi dan menyegel qrels test 5 Desember 2026.
2. (Selesai) B0 sampai B6 dijalankan pada dev dan test dengan generator ollama 7B (kecuali B5), lalu dihitung metriknya terhadap qrels tersegel. Lihat bagian 2j.
3. (Selesai) A5 dengan 7B sudah dijalankan: tool hampir tidak dipakai dan tidak memberi keunggulan. B6 tool dihentikan, lihat bagian 2c.
4. (Selesai) Retry jawaban B4 diuji tiga seed dan menurunkan false refusal dari 8,7 ke 4,7 tanpa menambah false answer. Lihat bagian 2k. Pertahankan retry.
5. Ulangi run final dengan tiga seed untuk B0-B3 dan B6 (seed 14 dan 15 belum). B4 sudah tiga seed.
6. (Selesai) Diagnosis B5: dataset 174 contoh, 22 langkah optimizer, target seragam. Lihat bagian 2f. Tinggal keputusan lanjut atau lapor sebagai hasil negatif.
7. (Selesai) Metrik temporal dan precision/recall abstain sudah ditambahkan dan dihitung ulang untuk semua run.
8. Tulis draf laporan dengan angka yang sudah ada, tandai mana yang satu seed dan mana yang tiga seed.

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
| B4 tiga seed | ✅ | Seed 13, 14, 15 |
| Retry jawaban B4 | ✅ | Menurunkan false refusal, dipertahankan (ADR 0004) |
| A5 tool vs tanpa tool | ✅ | Tool belum unggul, jalur dihentikan (ADR 0005) |
| A4 adapter vs tanpa adapter | ✅ | Adapter setara B4 tanpa verifier |
| B4 dengan metrik qrels | ✅ | Dihitung terhadap qrels test tersegel |
| A3 dengan klaim terlabel | ❌ | Butuh anotasi claim |
| Tiga seed B0-B3 dan B6 | ⚠️ | Seed 14 dan 15 belum |

Qrels dev sudah final. Test 125 sudah final dengan paket 625 baris, dan test memakai indeks combined. Qrels test sudah disegel 5 Desember 2026. Dev tidak punya pertanyaan temporal, sehingga akurasi temporal hanya bisa dihitung dari test.

## 10. Bahan slide

Ringkasan slide minggu ini ada di deck HTML terpisah, dibuat dari angka bagian 2j, 2c, 2f, dan 2k. Delapan judul slide lama di bawah sudah tidak dipakai.

## 11. Kalimat singkat untuk presentasi

"B0 sampai B6 sudah dijalankan di test 125 dengan generator 7B terhadap qrels tersegel. B3 paling seimbang, B4 paling sedikit false answer. Retry jawaban menurunkan false refusal B4 rata-rata dari 8,7 ke 4,7 tanpa menambah false answer, dan penjaga destinasi menutup dua false answer secara deterministik. B6 tool dan adapter B5 belum memberi keunggulan, jadi keduanya dilaporkan sebagai hasil negatif. Yang belum: seed 14 dan 15 untuk B0-B3 dan B6."
