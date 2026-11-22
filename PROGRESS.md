# Progress Proyek Wikiwisata

Tanggal: 22 November 2026
Branch: `main`
Commit terakhir: `ec519e2` (`merge: integrate elias corpus and retrieval`)
Catatan: perubahan B2, B3, dan B4 belum di-commit.

Status: B0 sampai B4 sudah jalan di smoke set. Korpus 300+ dokumen dan indeks v1 tersedia. B5, B6, benchmark, dan serving belum.

## Ringkasan satu menit

- B0 sampai B4 sudah end-to-end di 15 pertanyaan smoke.
- B2 dan B3 memakai retriever Elias. B3 memakai hybrid dan reranker.
- B4 memakai planner, evidence check, retry, verifier klaim, dan abstain.
- 321 snapshot, 320 judul unik, 100 query retrieval, tiga strategi chunk.
- 29 tes lulus. `uv.lock` terkunci pada 90 package.
- Temuan utama: B2/B3 menaikkan parse rate, tetapi masih menjawab pertanyaan tanpa bukti. B4 sangat konservatif dan banyak false refusal.

## Apakah cukup untuk minggu ini?

Cukup untuk target implementasi Ian minggu ini. Belum cukup untuk evaluasi final atau demo sistem penuh.

| Target | Status | Keterangan |
|---|---|---|
| Harness eksperimen dan manifest | ✅ | Satu perintah untuk B0 sampai B4 |
| B0/B1 end-to-end | ✅ | B1 belum patuh perilaku abstain |
| B2/B3 tersambung ke retriever | ✅ | Smoke 15 pertanyaan |
| B4 planner dan verifier | ✅ | Smoke 15 pertanyaan, banyak false refusal |
| Korpus 300+ dokumen | ✅ | 321 snapshot, 320 judul unik |
| Indeks v1 dan hash | ✅ | Tiga strategi chunk, hash tersimpan |
| 100 query retrieval | ✅ | Untuk A1/A2, bukan benchmark final |
| 150 pertanyaan benchmark + qrels | ⚠️ | Draf 150 ada di mesin Nad, belum dipush dan belum dilabeli |
| B5 dan B6 | ❌ | Masih stub |
| A3 dengan label klaim | ❌ | Saklar verifier ada, label belum |
| API, UI, red team | ❌ | Belum ada |
| 3 run per konfigurasi | ❌ | Belum dijalankan |

Kesimpulan: untuk slide progress mingguan, bagian Ian dan Elias sudah kuat. Untuk demo yang menjawab dengan bukti dan bisa dipertanggungjawabkan, belum.

## 1. Yang sudah selesai

### Ian

- Scaffold repo, config, schema, prompt registry, manifest, dan test harness.
- Pipeline B0 sampai B4 dengan Qwen2.5-1.5B-Instruct, bfloat16, GPU RTX 3050 6GB.
- B2 dan B3 memakai `Retriever.search()` Elias, format passage, normalisasi sitasi, dan penurunan klaim tanpa bukti.
- B4 memakai planner, evidence check, satu kali retry, verifier klaim, dan aturan abstain.
- Prompt B0 v1.1.0, B1 v1.2.0, B4 v1.1.0, repair v1.0.0.
- Output JSON divalidasi schema. Field kosong dinormalisasi. Satu kali repair format dicatat.
- Ringkasan per run: parse rate, strict parse, abstain, klaim tanpa bukti, sitasi, retry, token, latensi.
- 20 tes Ian lulus.

### Elias

- 321 snapshot Wikiwasata, 320 judul unik, total 3,2 MB.
- Source register berisi URL, revision, timestamp, SHA-256, dan lisensi CC BY-SA 4.0.
- 100 query retrieval.
- Tiga strategi chunk: fixed 1.021 chunk, section 4.524 chunk, listing 1.014 butir dari 120 artikel.
- Indeks dengan `index_manifest.json`: corpus hash, tiga index hash, embedder dan revision, chunker version, waktu build.
- Raw retrieval run: 1.100 baris, terdiri dari A1 300, A2 400, A6 200, A7 200.
- Satu pasang revisi konflik: Yogyakarta revisi 35263 dan 38824.
- 9 tes Elias lulus.

### Bersama

- Merge `elias` ke `main` selesai.
- 29 tes lulus setelah merge dan setelah integrasi B2/B3/B4.
- `uv.lock` berisi 90 package dan lolos `uv lock --check`.

## 2. Angka smoke B0 sampai B4

Smoke set: 15 pertanyaan, 5 mudah, 5 multi-hop, 3 temporal, 2 tanpa bukti.

| Config | Run | Parse rate | Strict parse | Dijawab | Abstain | Sitasi | Klaim diturunkan |
|---|---|---|---|---|---|---|---|
| B0 | `B0-smoke-13-20261122T062437Z` | 53,3% | 26,7% | 6 | 2 | 0 | 0 |
| B1 | `B1-smoke-13-20261122T062618Z` | 53,3% | 53,3% | 8 | 0 | 0 | 0 |
| B2 | `B2-smoke-13-20261122T091509Z` | 80,0% | 80,0% | 12 | 0 | 7 | 5 |
| B3 | `B3-smoke-13-20261122T091810Z` | 80,0% | 80,0% | 11 | 1 | 7 | 8 |
| B4 | `B4-smoke-13-20261122T111201Z` | 93,3% | 80,0% | 7 | 7 | 8 | 5 |

Catatan:

- B0 dan B1 belum memakai retrieval. Angka B0/B1 adalah baseline tanpa bukti.
- B2 menjawab semua pertanyaan, termasuk dua pertanyaan tanpa bukti.
- B3 abstain satu kali, tepat pada pertanyaan tanpa bukti.
- B4 abstain 10 kali: 8 pada pertanyaan answerable dan 2 pada pertanyaan tanpa bukti.
- B4 melakukan retry pada 14 dari 15 pertanyaan.
- B4 memakai hybrid tanpa reranker karena VRAM 6 GB. B3 memakai reranker.
- A3 smoke: B4 dengan verifier menjawab 7 dan 5 false refusal. Tanpa verifier menjawab 8 dan 4 false refusal. Verifier menurunkan 1 klaim supported dan menambah 1 false refusal, jadi efek grounding-nya kecil di model 1.5B.
- Angka ini diagnostik, bukan hasil final. Smoke set tidak punya qrels.

## 3. Temuan penting

1. Retrieval menaikkan parse rate dari 53,3 persen ke 80 persen. Model lebih mudah mengikuti schema saat ada passage.
2. B2 dan B3 masih menjawab pertanyaan tanpa bukti. B2 0 abstain, B3 1 abstain dari 2 pertanyaan tanpa bukti.
3. B4 berhasil menurunkan klaim tanpa bukti menjadi 0, tetapi terlalu konservatif. 8 dari 13 pertanyaan answerable ikut ditolak.
4. Evidence checker B4 menilai bukti kurang pada 14 dari 15 pertanyaan. Karena itu B4 memakai evidence check sebagai pemicu retry, bukan gerbang abstain.
5. Model 1.5B masih salah fakta. Contoh: B2 menjawab Sate Ambal untuk pertanyaan gudeg, dan menempatkan Malioboro di Prawirotaman.
6. Verifier B4 menurunkan 12 klaim menjadi `unknown` dan membuang 6 sitasi yang tidak menunjuk passage hasil retrieval.
7. B4 dengan reranker tidak muat di VRAM 6 GB bersama model jawaban. Solusi sementara: hybrid tanpa reranker untuk B4 smoke.

## 4. Status B0-B6

| Config | Isi | Status |
|---|---|---|
| B0 | Direct LLM baseline | ✅ smoke |
| B1 | Structured prompt + abstain | ✅ smoke, ⚠️ abstain 0 |
| B2 | Naive RAG | ✅ smoke |
| B3 | Hybrid RAG + reranker | ✅ smoke |
| B4 | Planner, verifier, retry | ✅ smoke, ⚠️ false refusal tinggi |
| B5 | B4 + LoRA/QLoRA | ❌ stub |
| B6 | Agentic tools | ❌ stub |

## 5. Status ablation

| Ablation | Isi | Status |
|---|---|---|
| A1 | Fixed vs section vs listing | ✅ 300 raw run, ❌ metrik |
| A2 | Dense vs BM25 vs hybrid vs rerank | ✅ 400 raw run, ❌ metrik |
| A3 | Verifier vs no verifier | ✅ smoke, efek grounding kecil |
| A4 | Adapter vs no adapter | ❌ belum |
| A5 | Tool vs no tool | ❌ belum |
| A6 | Fixed vs adaptive retrieval | ✅ 200 raw run, ❌ metrik |
| A7 | 2 budget konteks | ✅ 200 raw run, ❌ metrik |

Raw run sudah ada. Metrik belum bisa dihitung karena qrels belum ada.

## 6. Yang belum selesai

### Ian

- A3 sudah smoke. Evaluasi dengan label klaim belum.
- B5: dataset latih, QLoRA, adapter, dan A4.
- B6: tool dasar dan tes sudah ada. Agent loop, guardrail panggilan, dan A5 belum.
- 3 run per konfigurasi dan test lock.
- Perbaiki B4: false refusal masih 5 dari 13 pertanyaan answerable.

### Nad

Status: draf 150 pertanyaan, panduan anotasi, dan kandidat qrels sudah ada di mesin Nad. Belum dipush, belum final, dan belum dianotasi blind.

- 150 pertanyaan draf dari 150 artikel berbeda. Komposisi masih 98 mudah, 21 multi-hop, 25 kandidat temporal, dan 6 kandidat tanpa bukti.
- Panduan anotasi dan kandidat qrels masih berupa draf.
- Kandidat qrels memakai chunk listing, sedangkan B2/B3 memakai chunk fixed. Granularitas ini harus disamakan sebelum metrik dihitung.
- Qrels final, split dev/test, anotasi blind, Cohen's kappa, dan adjudikasi belum ada.
- Harness metrik dan analisis kesalahan belum ada.

### Jimly

- API dan UI.
- Log dan trace per request.
- Fallback saat retrieval gagal.
- 20 kasus red team: 5 injeksi, 5 PII, 5 tool misuse, 5 safety.
- Rekaman demo.

### Elias

- Menambah pasangan revisi konflik.
- Menjalankan dense retrieval pada 300 dokumen dan melaporkan hasilnya.
- Menyediakan reranker yang lebih kecil atau konfigurasi GPU yang cukup untuk B4.

## 7. Next step paling dekat

Urutan 1 sampai 2 hari:

1. Sambungkan tool B6 ke B4: agent loop, validasi argumen, batas 4 panggilan.
2. Kurangi false refusal B4. Sekarang 5 dari 13 pertanyaan answerable masih ditolak.
3. Siapkan dataset latih B5 dari artikel di luar benchmark. Tunggu split Nad sebelum membekukan data.
4. Nad membuat 20 sampai 30 pertanyaan dev dan qrels dev.
5. Jimly memakai `predict()` untuk API dan UI.

Minggu berikutnya:

1. B5 QLoRA dan A4.
2. B6 A5 dan guardrail.
3. Qrels dev, lalu metrik A1/A2/A6/A7.
4. Tiga run final dan test lock.

## 8. Risiko

| Risiko | Dampak | Tindakan |
|---|---|---|
| B4 false refusal tinggi | Sistem menolak pertanyaan yang bisa dijawab | Perlonggar verifier atau pakai model lebih besar |
| B2/B3 menjawab tanpa bukti | Jawaban tidak grounded | B4 verifier, qrels, dan red team |
| Qrels terlambat | Tidak ada angka final | Nad prioritaskan 120 pertanyaan |
| Konflik hanya 1 pasang | Slice temporal lemah | Tambah artikel dengan dua revisi |
| Qrels listing, retrieval fixed | Evidence recall dan citation precision salah | Samakan granularitas chunk |
| B4 tanpa reranker | Perbandingan B3 dan B4 tidak setara | Catat sebagai batasan smoke |
| VRAM 6 GB | B4 dengan reranker OOM | Reranker lebih kecil atau GPU lebih besar |

## 9. B4 sudah tercapai, B5 belum

B4 sudah implementasi dan smoke. Yang belum adalah evaluasi yang bisa dipertanggungjawabkan, karena qrels belum ada.

| Target | Status | Syarat |
|---|---|---|
| B4 implementasi | ✅ | Sudah jalan |
| B4 smoke 15 pertanyaan | ✅ | Sudah jalan |
| A3 smoke verifier | ✅ | Sudah jalan, efek grounding kecil |
| B6 tools dasar | ✅ | 4 tool deterministik dan 8 tes |
| B4 dengan metrik qrels | ❌ | Anotasi belum mulai |
| A3 dengan klaim terlabel | ❌ | Butuh anotasi claim |
| B5 QLoRA | ❌ | Butuh data latih dan GPU |

Anotasi belum mulai. Nad sudah punya draf 150 pertanyaan dan panduan anotasi di mesin lokal, tetapi belum dipush. Belum ada qrels final, split dev/test, anotasi blind, atau kappa. Yang ada di repo ini baru `data/benchmark/smoke_yogyakarta.jsonl` berisi 15 pertanyaan dan `data/queries.json` berisi 100 query retrieval tanpa qrels.

## 10. Bahan slide

Slide 1: Judul dan status
- Wikiwisata: asisten rencana perjalanan berbasis RAG.
- Status: B0 sampai B4 sudah smoke, B5 dan B6 menyusul.

Slide 2: Satu menit
- 321 snapshot, 320 judul, 100 query.
- B0 sampai B4 end-to-end, 29 tes lulus.
- Temuan: retrieval menaikkan parse rate, B4 masih terlalu konservatif.

Slide 3: Arsitektur
- Korpus -> chunk -> indeks -> retriever -> prompt -> model -> parser/verifier -> jawaban dan sitasi.
- B2/B3 memakai retriever. B4 menambah planner dan verifier.

Slide 4: Hasil smoke
- Tabel B0 sampai B4: parse rate, dijawab, abstain, sitasi.
- Sebutkan 15 pertanyaan dan empat slice.

Slide 5: Temuan
- B2/B3 masih menjawab tanpa bukti.
- B4 menurunkan klaim tanpa bukti, tetapi false refusal tinggi.
- Model 1.5B masih salah fakta.

Slide 6: Korpus dan retrieval
- 321 snapshot, 3 strategi chunk, 3 index hash.
- 1.100 raw retrieval run untuk A1/A2/A6/A7.
- Metrik menunggu qrels.

Slide 7: Yang belum
- B5, B6, benchmark 120, qrels, API, UI, red team, 3 run.

Slide 8: Rencana
- A3 dan perbaikan B4.
- B5 QLoRA.
- Benchmark dan qrels dari Nad.
- Keputusan: verifier lebih longgar, model 3B, atau constrained decoding.

## 11. Kalimat singkat untuk presentasi

"Kami sudah menyelesaikan B0 sampai B4. Retrieval menaikkan parse rate dari 53 persen ke 80 persen, dan B4 berhasil menurunkan klaim tanpa bukti. Temuan utamanya, B4 masih terlalu konservatif dan model 1.5B masih salah fakta. Langkah berikutnya adalah A3, perbaikan verifier, B5 QLoRA, dan benchmark dengan qrels."
