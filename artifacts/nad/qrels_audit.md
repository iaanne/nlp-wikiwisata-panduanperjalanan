# Audit qrels test — 5 Desember 2026

## Ringkasan

- **239 dari 239** beda label sudah diputuskan. Log berisi 285 baris (46 dev + 239 test), tanpa duplikat.
- Qrels hasil build: **625 baris, 125 soal**; sebaran 0=384, 1=132, 2=109.
- `seal_test_qrels.py --dry-run`: **GAGAL**. Ada **36 soal berjawab tanpa label 2**.
- Belum ada yang disegel; `split.json` tidak disentuh.

## 36 soal yang menghalangi segel

| Kelompok | Jumlah | Arti |
|---|---:|---|
| Tidak punya label 2 sama sekali | 19 | Ian dan Jim sama-sama tidak memberi 2, dan adjudikasi tidak menetapkan must-have |
| Punya 2 dari penilai, tetapi diturunkan | 17 | 2 hanya ada di pasangan yang diputuskan ulang menjadi 0/1 |
| **Total** | **36** | 31 easy, 4 temporal_conflict, 1 multi_hop |

Daftar lengkap dengan kelima passage: `artifacts/nad/must_have_review.txt`.
Tabel ringkas untuk kerja: `artifacts/nad/qrels_test_gaps.csv`.

## Temuan 1 — 13 bukti acuan terverifikasi tidak berlabel 2

Ini chunk yang ditunjuk `evidence_chunk_ids` di `test_reference_answers.locked.jsonl`
dengan `answer_status: verified`.

| Soal | Chunk bukti | Label final | Sumber keputusan | Jawaban acuan |
|---|---|---:|---|---|
| q004 | `4335:36989:listing:0` | 1 | adjudikasi | 12AM-12PM |
| q005 | `4348:37000:listing:0` | 0 | adjudikasi | ¥ |
| q009 | `4347:36997:listing:0` | 0 | adjudikasi | Abadeh terletak di ketinggian 6200 kaki… |
| q016 | `4337:36982:listing:0` | 1 | adjudikasi | 12PM-12AM |
| q017 | `4344:36986:listing:0` | 0 | adjudikasi | Blvr. Venezuela, San Salvador, El Salvador |
| q021 | `934:34266:listing:0` | 0 | adjudikasi | Level 1, 117 York St, Sydney |
| q029 | `978:34526:listing:0` | 0 | adjudikasi | 5596386 |
| q034 | `3965:34533:fixed:0` | 1 | sepakat 1/1 | Jl. Stasiun Kereta Api |
| q057 | `1122:35490:listing:5` | 1 | sepakat 1/1 | {address: Jalan Moh. Hasan, hours: 11:00-20:30} |
| q075 | `1088:34909:listing:2` | 1 | sepakat 1/1 | Nitiprayan |
| q083 | `1103:35238:listing:5` | 1 | sepakat 1/1 | 8AM |
| q084 | `3247:35240:listing:1` | 0 | adjudikasi | Jl. Martadinata, Pulopancikan… |
| q089 | `963:34336:listing:0` | 1 | sepakat 1/1 | 955 Camino Del Pueblo |

Sebelas di antaranya termasuk 36 soal di atas; q021 dan q084 tidak, karena chunk lain
sudah mendapat 2.

Triage awal (perlu keputusan Nad, bukan diterapkan otomatis):

| Kelompok | Soal | Tindakan yang disarankan |
|---|---|---|
| Jawaban persis ada di chunk, tetapi label 0/1 | q004, q009, q016, q034, q075, q083, q089 | Kandidat kuat label 2 |
| Jawaban acuan tampak keliru/ambigu | q017, q021, q084 | Perbaiki jawaban acuan atau soal; q021 justru menunjukkan chunk Pretoria yang benar |
| Soal rusak | q005, q029 | Ganti atau tandai tidak berjawab |
| Bukan multi-hop sungguhan | q057 | Satu listing memuat alamat dan jam sekaligus; tinjau ulang slice |

Contoh yang paling jelas: q004. Jawaban acuan `12AM-12PM` ada **verbatim** di chunk,
tetapi keputusan akhirnya 1 dengan alasan:

> "…kolom jam tertulis 12AM-12PM … padahal Bandara Schiphol beroperasi penuh 24 jam
> sehari (seharusnya 12AM-12AM atau 24 jam)."

Alasan itu memakai fakta dunia nyata, bukan isi passage. Qrels menilai apakah passage
membuktikan jawaban dari korpus, bukan apakah datanya benar di dunia nyata. Hal serupa
terjadi di q017: chunk berisi field `Alamat: Blvr. Venezuela, San Salvador, El Salvador`,
tetapi diturunkan ke 0 karena "alamatnya di San Salvador, bukan di Acajutla".

Sebaliknya, q021 menunjukkan mengapa 13 ini tidak boleh otomatis dijadikan 2:
soal bertanya "alamat Australia di Afrika Selatan", jawaban acuannya justru alamat di
Sydney, sedangkan chunk yang mendapat 2 berisi alamat Pretoria. Di sini qrels tampak
lebih benar daripada jawaban acuannya.

## Temuan 2 — 25 soal gap jawabannya belum disetujui manusia

| Status jawaban | Jumlah | Slice |
|---|---:|---|
| `extracted` | 18 | easy |
| `curated` | 6 | easy |
| `revision_diff` | 1 | temporal_conflict (q067) |

Semuanya `needs_human_review: true`. Dua puluh empat soal adalah template
"Kalau mau ke X, apa yang perlu saya tahu tentang tempat itu?" dengan jawaban mesin
dari kalimat pembuka artikel. Selama jawabannya belum disetujui, tidak ada dasar
menetapkan satu passage sebagai wajib (label 2).

Di seluruh test, **51 jawaban answerable** masih belum `verified`; 50 di antaranya
ada di slice easy. Ini bukan masalah qrels saja, melainkan test set yang belum final.

## Temuan 3 — tiga jawaban berstatus "verified" tetapi rusak

| Soal | Pertanyaan | Jawaban acuan | Masalah |
|---|---|---|---|
| q005 | Berapa harga masuk Aalst di Aalst? | `¥` | Simbol tanpa angka; tidak menjawab |
| q029 | Jam berapa Jygfg di Amerika Utara buka? | `5596386` | Entitas dan jawaban tidak bermakna |
| q021 | Di mana alamat Australia di Afrika Selatan? | Level 1, 117 York St, Sydney | Alamat di Australia, bukan Afrika Selatan |

Pemeriksaan "teks jawaban cocok verbatim dengan chunk bukti" hanya memastikan teksnya
ada di chunk, bukan bahwa jawabannya masuk akal atau menjawab soal. Jadi status
`verified` belum menjamin kualitas.

## Temuan 4 — pola keputusan adjudikasi

- 82 keputusan memiliki label 2 dari sedikitnya satu penilai; 37 di antaranya diturunkan.
- Label 2 yang hanya dimiliki **Jim**: 36 kasus, **34 diturunkan**.
- Label 2 yang hanya dimiliki **Ian**: 46 kasus, **3 diturunkan**.

Hasil akhir hampir selalu mengikuti Ian saat terjadi 2 vs non-2. Ini perlu dijelaskan
sebelum qrels dipakai: kalau adjudikasi memang mengikuti Ian sebagai acuan, protokolnya
harus ditulis begitu; kalau tidak, ada bias yang harus diperiksa.

## Yang membuka segel

1. **Review 13 bukti acuan** di atas. Kalau jawaban acuannya benar, chunk itu harus 2;
   kalau jawabannya salah (q021, q005, q029), perbaiki jawaban atau soalnya.
2. **Setujui atau perbaiki 25 jawaban** yang belum `verified`, lalu jadikan chunk
   buktinya label 2. q067 perlu keputusan tersendiri: perubahannya struktural,
   bukan konflik nilai, jadi definisi slice `temporal_conflict` perlu ditinjau.
3. **Audit 239 keputusan** yang memakai fakta dunia nyata sebagai alasan, minimal pada
   37 kasus yang menurunkan label 2.
4. Baru build qrels dan jalankan
   `seal_test_qrels.py --qrels … --packet data/benchmark/annotation_packet_test.evidence.jsonl --publish`.

## Uji struktur

Kalau semua jawaban acuan diterima apa adanya, 38 label berubah (36 soal) dan
`seal_test_qrels.py --dry-run` **lolos** (625 baris, 125 soal). Itu hanya membuktikan
tidak ada masalah struktur; bukan rekomendasi, karena q021 dan q005 menunjukkan
jawaban acuan bisa salah.

## Perubahan berkas

- `scripts/adjudicate.py`: `need_fix` dan peringatan qrels kini memakai label final,
  bukan "pernah ada penilai yang memberi 2". Status melaporkan 36, bukan 19.
- `artifacts/nad/qrels_test_gaps.csv`: 36 soal, status jawaban, chunk bukti, label.
- `artifacts/nad/must_have_review.txt`: kelima passage untuk tiap soal gap.
- Tidak ada commit dan tidak ada segel.
