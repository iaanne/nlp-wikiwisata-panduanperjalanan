# Review 13 Bukti Acuan dan Keputusan 25 Jawaban Gap (Test)

Dokumen ini berisi hasil review **13 bukti acuan** (`answer_status: verified` yang berlabel final 0/1) dan **25 soal gap** (`answer_status != verified` yang tidak memiliki label 2) untuk membuka segel `qrels_test`.

> **Catatan protokol:** Belum ada label qrels, `adjudication_log.jsonl`, `test.jsonl`, maupun `test_reference_answers.locked.jsonl` yang diubah secara otomatis. Semua usulan di bawah menunggu persetujuan Nad sebelum dicatat dan disegel.

---

## Ringkasan Keputusan

- **Total penghalang segel (`seal_test_qrels.py --dry-run`):** 36 soal `answerable=true` tanpa label 2 (11 dari kelompok 13 bukti acuan + 25 dari kelompok gap belum terverifikasi).
- **13 bukti acuan `verified`:**
  - **6 soal layak naik langsung ke label 2:** `q004`, `q016`, `q057` (single-chunk multi-field), `q075`, `q083`, `q089`.
  - **1 soal perlu ganti target bukti ke `listing:0` sebelum naik ke label 2:** `q034` (`3965:34533:listing:0` menyebut `KA Putri Deli`, sedangkan `fixed:0` tidak).
  - **1 soal kasus batas template kota:** `q009` ("alamat Abadeh di Abadeh" — teks jawaban ada verbatim di `listing:0`, tetapi bentuk soalnya janggal).
  - **2 soal qrels sudah benar (sudah ada label 2 di chunk lain), tetapi jawaban acuan di `test_reference_answers.locked.jsonl` salah:** `q021` (acuan menunjuk Sydney padahal Pretoria benar), `q084` (acuan menunjuk Gresik padahal Bawean benar, dan redaksi soal rancu).
  - **3 soal bermasalah / rusak pada soal atau data:** `q005` (harga `¥`), `q029` (`Jygfg`, jam `5596386`), `q017` (premis soal menyebut "di Acajutla", padahal terminal berada di San Salvador).
- **25 soal gap belum `verified`:**
  - **12 soal layak disetujui (`verified`) & `fixed:0` naik ke label 2:** `q105`, `q111`, `q112`, `q113`, `q114`, `q116`, `q117`, `q121`, `q129`, `q130`, `q134`, `q150`.
  - **3 soal disambiguasi layak disetujui jika halaman disambiguasi diterima:** `q109`, `q127`, `q128`; plus **1 soal disambiguasi butuh koreksi jawaban** sebelum disetujui: `q145` (jawaban acuan melewatkan Montréal, Kanada).
  - **1 soal isi `Introduction` kosong tetapi masih menjawab akses jalan (`q142`):** layak disetujui dengan koreksi teks/catatan stub.
  - **5 soal *stub* pendek:** `q133`, `q141` layak disetujui; `q120`, `q131`, `q132` hanya 1 kalimat definisi kota (setujui sebagai batas korpus atau ganti soal).
  - **2 soal bukan nama tempat wisata:** `q110` (Alergi), `q146` (Astronomi) — tandai `answerable=false` atau revisi pertanyaan.
  - **1 soal perubahan struktural revisi (`q067`):** bukan konflik nilai; putuskan pindah definisi slice atau tandai `answerable=false` (jika tetap dipakai, wajibkan `2728:35263:section:1` dan `2728:38824:section:2` / `fixed:0`).

---

## Bagian 1 — Review 13 Bukti Acuan (`answer_status: verified`)

Lampiran kutipan lengkap kelima kandidat tiap soal tersedia di `artifacts/nad/review_13.md`.

| Soal | Slice | Gap? | Bukti Acuan | Suara (Ian/Jim/Final) | Temuan & Masalah | Keputusan yang Disarankan |
|---|---|---:|---|---|---|---|
| `q004` | `easy` | Ya | `4335:36989:listing:0` | 1 / 2 / **1** | Jawaban `12AM-12PM` ada verbatim di chunk. Ian menurunkan ke 1 memakai fakta dunia nyata (Schiphol buka 24 jam). | **Naikkan `4335:36989:listing:0` ke label 2** (nilai berdasar korpus). |
| `q005` | `easy` | Ya | `4348:37000:listing:0` | 0 / 1 / **0** | Soal menanyakan "harga masuk Aalst di Aalst", field `Harga` hanya berisi `¥` tanpa angka. | **Soal/jawaban rusak.** Jangan jadikan 2; ubah jadi `answerable=false` atau ganti soal. |
| `q009` | `easy` | Ya | `4347:36997:listing:0` | 0 / 2 / **0** | Pertanyaan template aneh ("alamat Abadeh di Abadeh"), tetapi field `Alamat` memang berisi teks jawaban acuan verbatim (juga sama di `listing:1` yang final=1). | **Kasus batas:** naikkan `4347:36997:listing:0` ke 2 jika soal tetap dipakai, atau ganti/tandai rusak jika template kota ditolak. |
| `q016` | `easy` | Ya | `4337:36982:listing:0` | 2 / 1 / **1** | Nama bandara (`Bandara Internasional Sohag (HMB)`) dan jam (`12PM-12AM`) cocok persis. Jim memberi 1 hanya karena chunk listing tidak mengulang kata "Abydos". | **Naikkan `4337:36982:listing:0` ke label 2.** |
| `q017` | `easy` | Ya | `4344:36986:listing:0` | 0 / 1 / **0** | Terminal de Buses de Occidente berlokasi di San Salvador (dipakai untuk transit ke Acajutla di `fixed:0`), bukan di Acajutla. | **Premis soal keliru.** Perbaiki redaksi soal ("...menuju Acajutla") + naikkan `listing:0` ke 2, atau tandai `answerable=false`. |
| `q021` | `easy` | Tidak | `934:34266:listing:0` | 0 / 1 / **0** | `listing:0` adalah alamat Australia di Sydney (salah). Chunk `934:34266:listing:32` (Pretoria) sudah berlabel **2** (Ian=2, Jim=1). | **Pertahankan qrels** (`listing:32`=2, `listing:0`=0). **Perbaiki acuan** di `test_reference_answers.locked.jsonl` ke Pretoria (`listing:32`). |
| `q029` | `easy` | Ya | `978:34526:listing:0` | 0 / 1 / **0** | Entitas spam/nonsense (`Jygfg`) dengan jam buka `5596386`. | **Soal/jawaban rusak.** Jangan jadikan 2; ubah jadi `answerable=false` atau ganti soal. |
| `q034` | `easy` | Ya | `3965:34533:fixed:0` | 1 / 1 / **1** | `fixed:0` hanya menyebut Stasiun Medan tanpa nama `KA Putri Deli`. Justru **`3965:34533:listing:0`** (Ian=1, Jim=2, final=1) memuat `Nama: KA Putri Deli \| Alamat: Jl. Stasiun Kereta Api`. | **Naikkan `3965:34533:listing:0` ke label 2** (bukan `fixed:0`), lalu perbarui `evidence_chunk_ids` di jawaban acuan ke `listing:0`. |
| `q057` | `multi_hop` | Ya | `1122:35490:listing:5` | 1 / 1 / **1** | Satu listing memuat alamat (`Jalan Moh. Hasan`) dan jam (`11:00-20:30`) sekaligus. Catatan: alasan Ian di `ian_test.jsonl` nyasar ke "Maastricht Aachen Airport", sedangkan Jim memberi 1 karena "ga nyinggung bengkulu". | **Naikkan `1122:35490:listing:5` ke label 2.** Catat di audit bahwa soal ini *single-chunk multi-field*, bukan multi-hop lintas chunk. |
| `q075` | `temporal_conflict` | Ya | `1088:34909:listing:2` | 1 / 1 / **1** | Chunk memuat `Nama: Bale Banjar Sangkring \| Alamat: Nitiprayan`. Ini satu-satunya bukti di korpus. | **Naikkan `1088:34909:listing:2` ke label 2.** |
| `q083` | `temporal_conflict` | Ya | `1103:35238:listing:5` | 1 / 1 / **1** | Chunk memuat `Nama: Istano Basa Pagaruyung \| Jam: 8AM`. Tidak ada info jam tutup di korpus. | **Naikkan `1103:35238:listing:5` ke label 2.** |
| `q084` | `temporal_conflict` | Tidak | `3247:35240:listing:1` | 0 / 1 / **0** | `listing:1` adalah Pelabuhan Feri Gresik (di daratan Gresik). Chunk `3247:35240:listing:2` (Pelabuhan Feri Bawean (feri ekspres), Sungai Tlk.) sudah berlabel **2** (Ian=2, Jim=2). | **Pertahankan qrels** (`listing:2`=2, `listing:1`=0). **Perbaiki soal atau jawaban acuan** agar konsisten menunjuk `listing:2` (Bawean). |
| `q089` | `temporal_conflict` | Ya | `963:34336:listing:0` | 1 / 1 / **1** | Chunk memuat `Nama: Silva's Saloon \| Alamat: 955 Camino Del Pueblo`. Catatan: alasan Ian di `ian_test.jsonl` nyasar ke "Aljazair". | **Naikkan `963:34336:listing:0` ke label 2.** |

### Temuan Tambahan pada File Anotasi Ian (`ian_test.jsonl`)

Saat memeriksa `q057`, `q083`, dan `q089`, ditemukan bahwa beberapa kolom `reason` di `data/annotations/blind/ian_test.jsonl` berisi alasan untuk artikel yang sama sekali berbeda:
- `q057` (`1122:35490:listing:5` — Bakso Arema Rizki, Bengkulu): alasan Ian membahas `Maastricht Aachen Airport` (Aachen).
- `q083` (`1103:35238:listing:0` — Batu Batikam): alasan Ian membahas `Pasar Plaza Be` dan tempat tidur tradisional.
- `q089` (`963:34336:listing:0` — Silva's Saloon, Bernalillo): alasan Ian membahas negara `Aljazair`.

Hal ini mempertegas perlunya verifikasi ulang keputusan label pada soal-soal yang diturunkan dari suara Jim.

---

## Bagian 2 — Keputusan 25 Soal Gap Belum Terverifikasi

Lampiran teks kelima kandidat tiap soal tersedia di `artifacts/nad/review_25.md`. Semua bukti acuan `q105`–`q150` cocok dengan isi chunk `fixed:0` (diambil dari kalimat pembuka artikel).

### 2.1 Tabel Keputusan Ringkas

| Soal | Slice | Status Saat Ini | Bukti Acuan | Suara Bukti (Ian/Jim/Final) | Kategori Kualitas | Keputusan yang Disarankan |
|---|---|---|---|---|---|---|
| `q067` | `temporal_conflict` | `revision_diff` | `2728:38824:fixed:0`, `2728:38824:section:2`, `2728:35263:section:1` | `fixed:0`: 1/0/**1**; `section:2`: 0/1/**0**; `35263:section:1`: 1/0/**1** | Perubahan struktural, bukan konflik nilai | **Tinjau definisi slice / tandai `answerable=false`.** Jika tetap dipertahankan, ubah status ke `verified` dan wajibkan `2728:35263:section:1` + `2728:38824:section:2` (label 2). |
| `q105` | `easy` | `extracted` | `945:37260:fixed:0` | 1 / 2 / **1** | Topik umum ("Air terjun"), tetapi isi informatif (Victoria, Niagara, Iguaçu) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** (catat: judul artikel berupa kategori wisata, bukan satu lokasi spesifik). |
| `q109` | `easy` | `curated` | `1013:23414:fixed:0` | 1 / 2 / **1** | Halaman disambiguasi (AS & Britania Raya) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** jika disambiguasi diterima. |
| `q110` | `easy` | `extracted` | `958:27277:fixed:0` | 0 / 1 / **0** | **Bukan tempat wisata** ("Alergi" adalah topik kesehatan) | **Tolak sebagai soal tempat.** Tandai `answerable=false` atau revisi pertanyaan agar tidak menyebut "tempat itu". |
| `q111` | `easy` | `extracted` | `4385:37255:fixed:0` | 1 / 1 / **1** | Wilayah nyata (6 provinsi Afghanistan Selatan) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q112` | `easy` | `curated` | `1047:34692:fixed:0` | 1 / 1 / **1** | Wilayah nyata (pesisir Bali, Lovina, Singaraja) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q113` | `easy` | `extracted` | `1136:29414:fixed:0` | 1 / 2 / **1** | Kota nyata, chunk sangat informatif | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** (opsional: perkaya jawaban acuan dari `fixed:0`). |
| `q114` | `easy` | `extracted` | `992:34457:fixed:0` | 1 / 2 / **1** | Wilayah nyata, chunk sangat informatif (biaya, kebugaran, Nov–Feb) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q116` | `easy` | `extracted` | `937:34293:fixed:0` | 1 / 2 / **1** | Wilayah nyata (cakupan 6 negara Afrika Utara) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q117` | `easy` | `extracted` | `1170:23540:fixed:0` | 1 / 2 / **1** | Wilayah nyata; bullet nama kota kosong di chunk karena markup wiki | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** (sebagai passage terbaik di korpus). |
| `q120` | `easy` | `extracted` | `971:38834:fixed:0` | 1 / 1 / **1** | **Stub 1 kalimat** (73 kar: kota kecil di Jawa Tengah) | **Putuskan:** setujui (`verified`, `fixed:0`=2) sebagai batas maksimum korpus, atau ganti soal karena artikel terlalu tipis. |
| `q121` | `easy` | `extracted` | `1149:31179:fixed:0` | 1 / 1 / **1** | Pulau nyata (Kepri, dekat Batam & Singapura) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q127` | `easy` | `extracted` | `984:4524:fixed:0` | 0 / 2 / **0** | Halaman disambiguasi (5 kota bernama Anderson di AS) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** jika disambiguasi diterima. |
| `q128` | `easy` | `curated` | `1073:32867:fixed:0` | 1 / 2 / **1** | Halaman disambiguasi (Bangka Sulawesi, Sumatera, Bangka-Belitung) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** jika disambiguasi diterima. |
| `q129` | `easy` | `extracted` | `929:34247:fixed:0` | 1 / 1 / **1** | Kota nyata (Winston County, Alabama + kuliner & kota terdekat) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q130` | `easy` | `extracted` | `1018:32088:fixed:0` | 1 / 2 / **1** | Wilayah nyata, chunk sangat informatif | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q131` | `easy` | `extracted` | `4212:35317:fixed:0` | 0 / 1 / **0** | **Stub 1 kalimat** (55 kar: kota di Malaysia; Ian menilai 0) | **Putuskan:** jika stub 1 kalimat ditolak, ganti soal; jika diterima sebagai batas korpus, setujui & naikkan `fixed:0` ke 2. |
| `q132` | `easy` | `extracted` | `1052:34724:fixed:0` | 1 / 1 / **1** | **Stub 1 kalimat** (100 kar: kota utama di Provinsi Bamiyan) | **Putuskan:** sama dengan `q120`/`q131` (setujui sebagai batas korpus, atau ganti soal). |
| `q133` | `easy` | `curated` | `1141:23515:fixed:0` | 1 / 1 / **1** | Pendek (273 kar), tetapi memberi lokasi spesifik (10 km selatan Kota Tua Yerusalem, Tepi Barat, Area A) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q134` | `easy` | `extracted` | `3958:38823:fixed:0` | 1 / 2 / **1** | Wilayah nyata (Banjarbakula + akses Bandara Syamsudin Noor) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q141` | `easy` | `extracted` | `1099:35020:fixed:0` | 1 / 1 / **1** | Pendek (191 kar), tetapi memberi lokasi & jarak (~1 jam dari Pangandaran) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** (catatan: `section:0` identik isinya). |
| `q142` | `easy` | `curated` | `955:34327:fixed:0` | 1 / 0 / **1** | Bagian `Introduction` kosong; `fixed:0` langsung berisi info `Jalan darat` (U.S. Hwy 431, AL-75, AL-205) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2** (info akses jalan akurat dari artikel). |
| `q145` | `easy` | `curated` | `989:23396:fixed:0` | 1 / 2 / **1** | Halaman disambiguasi, tetapi jawaban acuan **melewatkan `Montréal` (Kanada)** yang tertulis di `fixed:0` | **Perbaiki jawaban acuan** (tambahkan Montréal, Kanada), lalu **setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |
| `q146` | `easy` | `extracted` | `1023:23424:fixed:0` | 1 / 1 / **1** | **Bukan tempat wisata** ("Astronomi" adalah topik ilmu/astrowisata) | **Tolak sebagai soal tempat.** Tandai `answerable=false` atau revisi pertanyaan menjadi topik astrowisata. |
| `q150` | `easy` | `extracted` | `947:34313:fixed:0` | 1 / 2 / **1** | Kota nyata (ibu kota Prefektur Akita, Tohoku, Honshu + akses pesawat) | **Setujui (`verified`)** & **naikkan `fixed:0` ke 2.** |

### 2.2 Rekap Keputusan 25 Soal Gap

- **Siap disetujui & diberi label 2 (15 soal):** `q105`, `q111`, `q112`, `q113`, `q114`, `q116`, `q117`, `q121`, `q129`, `q130`, `q133`, `q134`, `q141`, `q142`, `q150`.
- **Halaman disambiguasi (4 soal):** `q109`, `q127`, `q128` (setujui jika disambiguasi dianggap valid), `q145` (perlu melengkapi jawaban dengan Montréal sebelum disetujui).
- **Artikel stub 1 kalimat (3 soal):** `q120` (Ambarawa), `q131` (Batu Pahat), `q132` (Bamiyan) — tidak ada konten lain di korpus selain kalimat definisi tersebut.
- **Pertanyaan non-tempat (2 soal):** `q110` (Alergi), `q146` (Astronomi) — perlu diputuskan apakah diubah jadi `answerable=false` atau diperbaiki redaksinya.
- **Perubahan struktural antar-revisi (1 soal):** `q067` (Yogyakarta) — bukan konflik nilai wisata; perlu keputusan slice `temporal_conflict`.

---

## Langkah Eksekusi Setelah Persetujuan Nad

1. **Tentukan keputusan final** untuk poin yang masih bercabang:
   - Soal rusak / premis keliru / non-tempat: `q005`, `q029`, `q017`, `q110`, `q146`, dan `q067` (apakah ditandai `answerable=false`, direvisi teksnya, atau tetap dipakai).
   - Kebijakan soal disambiguasi (`q109`, `q127`, `q128`, `q145`) dan stub 1 kalimat (`q120`, `q131`, `q132`).
   - Perbaikan `test_reference_answers.locked.jsonl` untuk `q021`, `q084`, `q034` (`evidence_chunk_ids`), dan `q145` (tambah Montréal).
2. **Catat keputusan `must_have`** pada `data/annotations/adjudication_log.jsonl` (menambah baris, tidak menghapus entri lama) dan setujui `answer_status: verified` (`needs_human_review: false`) untuk jawaban yang disetujui.
3. **Bangun ulang qrels dan uji segel:**
   ```powershell
   python scripts/adjudicate.py --build-qrels data/benchmark/qrels_test.adjudicated.jsonl
   python scripts/seal_test_qrels.py --qrels data/benchmark/qrels_test.adjudicated.jsonl --packet data/benchmark/annotation_packet_test.evidence.jsonl --dry-run
   ```
4. **Publikasikan segel setelah dry-run bersih:**
   ```powershell
   python scripts/seal_test_qrels.py --qrels data/benchmark/qrels_test.adjudicated.jsonl --packet data/benchmark/annotation_packet_test.evidence.jsonl --publish
   python scripts/verify_benchmark_hashes.py --custody
   ```

---

## Eksekusi 5 Desember 2026 (pasca-persetujuan Nad)

Perbaikan sudah ditulis, disegel, dan dipublikasikan pada 5 Desember 2026.

### Koreksi label passage

| Soal | Sebelum | Sesudah | Alasan |
|---|---|---|---|
| `q128` | `1048:38818:fixed:150`=2, `1073:32867:fixed:0`=1 | `1073:32867:fixed:0`=2, `1048:38818:fixed:150`=0 | `1048` artikel Balikpapan, bukan Bangka |
| `q075` | `1088:34909:listing:4`=2, `listing:2`=1 | `1088:34909:listing:2`=2, `listing:4`=0 | `listing:4` Woko Wader, bukan Bale Banjar Sangkring |
| `q110` | `958:27277:fixed:450`=2 | tidak ada label 2 | soal non-tempat; diubah ke `no_evidence` |

### Soal yang diubah menjadi `no_evidence`

| Soal | Alasan |
|---|---|
| `q005` | jawaban `¥` tanpa angka; soal/jawaban rusak |
| `q029` | entitas `Jygfg` dan jam `5596386` tidak bermakna |
| `q067` | hanya perubahan struktural revisi, bukan info wisata yang berubah |
| `q110` | `Alergi` topik kesehatan, bukan nama tempat |
| `q146` | `Astronomi` topik ilmu, bukan nama tempat |

`q017` tetap `answerable`; redaksi soal diperbaiki menjadi titik transit menuju Acajutla, dan `4344:36986:listing:0` tetap label 2.

### Perbaikan `test_reference_answers.locked.jsonl`

| Soal | Perubahan |
|---|---|
| `q021` | acuan ke `934:34266:listing:32`, jawaban Pretoria |
| `q034` | `evidence_chunk_ids` ke `3965:34533:listing:0` |
| `q084` | acuan ke `3247:35240:listing:2`, jawaban Pelabuhan Bawean |
| `q145` | jawaban dilengkapi Montréal, Kanada; status `verified` |
| `q005`, `q029`, `q067`, `q110`, `q146` | status `abstain`, tanpa evidence |

### Status

- `adjudicate.py --build-qrels`: **625 baris, sebaran 0=383, 1=102, 2=140**.
- `seal_test_qrels.py --dry-run`: **lolos** (625 baris, 125 pertanyaan).
- Hitungan slice test sekarang: easy 86, multi_hop 14, temporal_conflict 17, no_evidence 8.
- `qrels_test.locked.jsonl` disegel: 625 baris, sha256 `e4c0381786184a8eba008778aaf2efdfbe1ddd7522cddaf0296344b52895a8d2`.
- `verify_benchmark_hashes.py --custody`: **14/14 pemeriksaan lulus**; `split.json` berstatus `sealed`.

### Metrik test pertama (BM25 pada `chunks_fixed.jsonl`)

Dievaluasi terhadap qrels tersegel; 6 soal `no_evidence` dilewati karena tidak punya passage relevan.

| Slice | n | MRR | P@5 | R@5 | nDCG@5 | P@10 | R@10 | nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| easy | 86 | 0.3365 | 0.1233 | 0.2326 | 0.2044 | 0.0779 | 0.2849 | 0.2242 |
| multi_hop | 14 | 0.0714 | 0.0143 | 0.0238 | 0.0173 | 0.0071 | 0.0238 | 0.0173 |
| temporal_conflict | 17 | 0.1765 | 0.0353 | 0.1078 | 0.1091 | 0.0176 | 0.1078 | 0.1091 |
| no_evidence | 2 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| all | 119 | 0.2768 | 0.0958 | 0.1863 | 0.1653 | 0.0597 | 0.2241 | 0.1797 |

Catatan: `retrieval_eval.summarize()` diperbaiki agar ikut menampilkan `temporal_conflict`, yang sebelumnya hilang dari tabel per-slice. Dua soal `no_evidence` (`q067`, `q095`) masih dihitung karena punya passage berlabel 1; qrels tidak diubah setelah segel.
