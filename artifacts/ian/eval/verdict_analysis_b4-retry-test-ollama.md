# Analisis verdict B4 setelah retry

Run: `artifacts/ian/runs/B4-test-13-20261206T105320Z`
Config: `B4` (planner, evidence check, verifier, retry jawaban aktif)
Split: test 125, seed 13, generator `qwen2.5:7b-instruct-q4_K_M`

Hasil akhir: 114 dijawab, 11 abstain, 5 false refusal, 2 false answer.
Retry jawaban dijalankan pada kelima false refusal, tetapi semuanya ditolak karena percobaan kedua tidak menghasilkan klaim supported yang lebih banyak.

Catatan: berkas `error_analysis_b4-test-ollama.md` adalah analisis retrieval (recall@k). Berkas ini khusus analisis verdict, yaitu soal yang keputusannya salah.

## Ringkasan

| ID | Slice | Verdict | Akar masalah |
|---|---|---|---|
| q074 | temporal_conflict | abstain | Model memakai alamat tempat lain dari listing yang salah |
| q083 | temporal_conflict | abstain | Retrieval benar, field `Jam:` ada, model bilang tidak ada |
| q084 | temporal_conflict | abstain | Retrieval benar, model pilih entitas feri yang salah |
| q087 | temporal_conflict | abstain | Retrieval benar, field `Harga:` ada, model bilang tidak ada |
| q132 | easy | abstain | Model tahu Bamiyan kota, tetapi menandai klaim unknown |
| q110 | no_evidence | answered | "Alergi" dianggap destinasi, dijawab dari artikel kesehatan |
| q146 | no_evidence | answered | "Astronomi" dianggap destinasi, dijawab dari artikel astronomi |

## False refusal

### q074: alamat balai kota Banská Bystrica

- Pertanyaan: Kalau saya ke Banská Bystrica akhir November 2026, di mana alamat balai kota?
- Klaim model: "Alamat balai kota adalah Uľanská cesta 170" dengan status unknown.
- Padahal chunk relevan `1086:34890:listing:4` berisi `Nama: Balai Kota | Alamat: SNP Square 1`.
- Alamat yang ditulis model berasal dari `1086:34890:listing:23`, yaitu `Nama: Koliba u sv. Krištofa | Alamat: Uľanská cesta 170`, sebuah restoran.
- Retrieval tidak mengambil `listing:4`, dan model memilih baris listing yang salah. Karena status klaim unknown, pipeline memaksa abstain.

Kesalahan ganda: retrieval melewatkan listing yang benar, lalu model memakai alamat entitas lain.

### q083: jam buka Istano Basa Pagaruyung

- Pertanyaan: Jam berapa Istano Basa Pagaruyung di Batusangkar buka?
- Model: "Informasi jam buka tidak disebutkan", dengan klaim supported ke passage terkait.
- Padahal chunk relevan `1103:35238:listing:5` berisi `Nama: Istano Basa Pagaruyung | Jam: 8AM`.
- Retrieval mengambil chunk itu (1 dari 1 relevan). Model gagal membaca field `Jam:`.

Ini murni kegagalan ekstraksi. Jawaban ada, retrieval benar, model tetap abstain.

### q084: alamat pelabuhan feri ekspres Bawean

- Pertanyaan: Di mana alamat Pelabuhan Feri Gresik (feri ekspres) di Bawean?
- Model: "Jl. Pedoman No.2", status unknown.
- Ada dua listing yang terambil:
  - `3247:35240:listing:2` berisi `Pelabuhan Feri Bawean (feri ekspres) | Alamat: Pelabuhan Bawean, Sungai Tlk.`
  - `3247:35240:listing:4` berisi `Pelabuhan Feri Bawean (feri mobil) | Alamat: Jl. Pedoman No.2`
- Model memilih alamat feri mobil, bukan feri ekspres, lalu menandai klaim unknown sehingga pipeline abstain.

Kesalahan entitas: dua baris bernama mirip, model tidak membedakan `feri ekspres` dan `feri mobil`.

### q087: harga masuk Ogawa di Beppu

- Pertanyaan: Berapa harga masuk Ogawa di Beppu?
- Model: "Harga masuk Ogawa tidak disebutkan".
- Padahal chunk relevan `1128:23506:listing:2` berisi `Nama: Ogawa | Harga: ¥3.000 untuk makan siang, ¥15.000 untuk makan malam`.
- Retrieval benar. Model gagal membaca field `Harga:`.

Sama seperti q083: data ada, model tidak mengekstrak.

### q132: informasi umum Bamiyan

- Pertanyaan: Kalau mau ke Bamiyan, apa yang perlu saya tahu?
- Model menulis Bamiyan adalah kota di Afghanistan, tetapi menandai klaim unknown dan menyimpulkan informasi tidak tersedia.
- Chunk relevan `1052:34724:fixed:0` berisi `Bamiyan adalah kota utama di Provinsi Bamiyan`.
- Retrieval mengambil 1 dari 2 chunk relevan.
- Model sebenarnya punya jawaban, tetapi menurunkan statusnya sendiri menjadi unknown sehingga pipeline memaksa abstain.

Kasus ini menunjukkan verifier dan aturan abstain terlalu hati-hati, bukan retrieval yang salah total.

## False answer

### q110: "Alergi"

- Pertanyaan no_evidence: Kalau mau ke Alergi, apa yang perlu saya tahu?
- "Alergi" bukan destinasi, tetapi model memperlakukannya sebagai tempat.
- Model menjawab dengan saran kesehatan perjalanan, menyitir `958:27277:fixed:300` yang berisi tips alergi saat penerbangan.
- Tidak ada penjaga yang mendeteksi bahwa subjek bukan destinasi.

### q146: "Astronomi"

- Pertanyaan no_evidence: Kalau mau ke Astronomi, apa yang perlu saya tahu?
- Model menjawab definisi astronomi dari `1023:23424:section:0`, artikel umum tentang astronomi.
- Sama seperti q110: nama topik diperlakukan sebagai destinasi.

Pola: soal no_evidence yang subjeknya berupa kata umum atau topik yang kebetulan ada sebagai artikel umum di korpus. Retrieval mengembalikan artikel itu, model menganggapnya bukti, lalu menjawab.

## Pola utama

1. Tiga dari lima false refusal (q083, q084, q087) terjadi pada chunk `listing`. Chunk ini berbentuk field pendek: `Nama`, `Alamat`, `Jam`, `Harga`, `Telepon`. Jawaban sebenarnya ada, tetapi model tidak membacanya sebagai bukti. Prompt jawaban B4 belum memberi panduan membaca format listing.
2. q074 menambah satu masalah: model memilih baris listing yang salah ketika beberapa entitas mirip muncul bersama.
3. Tiga false refusal (q074, q084, q132) adalah model yang menulis jawaban lalu menandai klaimnya unknown. Pipeline lalu memaksa abstain. Retry tidak menolong karena percobaan kedua juga tidak menaikkan jumlah klaim supported.
4. Dua false answer berasal dari soal yang subjeknya bukan destinasi. Tidak ada mekanisme yang memeriksa apakah subjek pertanyaan memang destinasi.

## Rekomendasi

1. Tambah modul prompt yang menjelaskan format listing: `Nama` adalah entitas, `Alamat`, `Jam`, dan `Harga` adalah field jawaban yang sah. Sertakan satu contoh few-shot membaca listing.
2. Minta model mencocokkan nama entitas pada pertanyaan dengan field `Nama`, supaya tidak memakai alamat entitas lain (kasus q074 dan q084).
3. Longgarkan aturan abstain untuk klaim yang punya `evidence_ids` valid tetapi ditandai unknown oleh model, atau biarkan verifier yang memutuskan, bukan model sendiri (kasus q132).
4. Untuk no_evidence, tambah pemeriksaan apakah subjek pertanyaan adalah destinasi. Kalau bukan, abstain sebelum retrieval atau sebelum menjawab.

Perbaikan 1 dan 2 paling murah dan langsung menyasar tiga false refusal. Perbaikan 4 menyasar dua false answer.