# Audit test set 125

Tanggal: 2026-11-30
Status: pertanyaan, jawaban acuan, paket anotasi, dan qrels test sudah disegel.
Qrels test disegel 5 Desember 2026 setelah adjudikasi dua penilai (Ian dan Jim),
dengan 0 beda label dan 0 gap. Lihat `qrels_review_13_25.md` untuk keputusan
segelnnya.

## Yang sudah ada

| Berkas | Isi | Lacak git |
|---|---|---|
| `data/benchmark/test.jsonl` | 125 pertanyaan test, skema sama dengan dev | ya |
| `data/benchmark/test_reference_answers.locked.jsonl` | jawaban acuan + chunk bukti | tidak (hash di `split.json`) |
| `data/benchmark/annotation_packet_test.draft.jsonl` | 625 baris, 5 chunk per pertanyaan, label null | ya |

Status jawaban: 71 `verified` (teks jawaban muncul verbatim di chunk),
39 `extracted` (kalimat pembuka artikel), 11 `curated` (diedit dari teks artikel),
3 `abstain` (no_evidence), 1 `revision_diff` (q067).
Lima puluh empat jawaban masih perlu persetujuan manusia; semuanya diberi
`needs_human_review: true` di berkas jawaban.

## Temuan yang harus diputuskan: 64 pertanyaan tidak cocok dengan indeks `fixed`

B2/B3 memakai chunk `fixed` (`retrieval.chunking: fixed`). Tetapi 64 dari 125
pertanyaan test memakai fakta listing yang **hanya** ada di chunk `listing`:
alamat, jam buka, dan harga. Chunk `fixed` tidak memuat isi listing.

| Bukti jawaban ada di | Jumlah | Dampak pada run `fixed` |
|---|---:|---|
| `fixed` | 58 | bisa dinilai |
| `listing` saja | 64 | evidence recall 0 sejak awal |
| tidak ada (no_evidence) | 3 | benar bila abstain |

Angka 58 terdiri dari 50 pertanyaan deskripsi, 7 pertanyaan listing yang
kebetulan juga muncul di chunk `fixed`, dan q067.

Konsekuensinya: kalau test dijalankan dengan konfigurasi B2/B3 sekarang,
64 pertanyaan akan selalu gagal retrieval dan `must_recall`-nya tidak bisa
dihitung. Itu bukan kegagalan model, melainkan ketidakcocokan unit indeks.

### Pilihan

| Pilihan | Yang dikerjakan | Biaya | Risiko |
|---|---|---|---|
| **A. Indeks gabungan** (rekomendasi) | gabungkan `fixed` + `listing` + `section` menjadi satu indeks `combined`, tambah opsi `chunking: combined`, jalankan ulang B0-B4 di dev | bangun indeks + 5 run dev | qrels dev tetap sah karena chunk `fixed` masih ada; angka dev sedikit berubah karena kandidat bertambah |
| B. Ganti 64 pertanyaan | buat 64 pertanyaan baru yang jawabannya ada di `fixed`, lalu anotasi ulang | menulis + anotasi 64 soal | kehilangan slice fakta listing; komposisi slice berubah |
| C. Pakai indeks `listing` untuk test | jalankan test dengan `chunking: listing` | satu run tambahan | 58 pertanyaan lain justru gagal; dev dan test tidak sebanding |
| D. Terima sebagai batasan | laporkan 0 recall untuk 64 soal | nol | benchmark mengukur ketidakcocokan indeks, bukan kemampuan RAG |

Rekomendasi: **A**. Semua 125 pertanyaan tetap dipakai, qrels dev tidak perlu
dianotasi ulang, dan test qrels bisa menunjuk chunk mana pun yang benar-benar
membuktikan jawaban.

## Masalah slice

| Slice | Jumlah | Temuan |
|---|---:|---|
| easy | 90 | 50 deskripsi cocok untuk `fixed`; 40 fakta listing tidak |
| multi_hop | 14 | 14/14 menyimpan dua fakta dalam **satu** chunk listing, bukan dua passage |
| temporal_conflict | 18 | hanya q067 pasangan revisi nyata; 17 sisanya pertanyaan listing berprefiks tanggal |
| no_evidence | 3 | tidak ada harga di seluruh chunk; status abstain konsisten |

Untuk multi_hop, definisi di `ANNOTATION_GUIDE.md` mensyaratkan dua passage
yang masing-masing menyediakan satu mata rantai. Empat belas soal ini tidak
memenuhi definisi itu. Usulan: ganti nama slice menjadi `multi_fact`, atau
tulis ulang 14 soal dengan dua dokumen berbeda.

Untuk temporal, 17 soal tidak menguji konflik. Usulan: ganti nama menjadi
`temporal_lookup`, sisakan q067 sebagai `temporal_conflict`, atau tambah 2-3
pasangan revisi nyata.

## Yang belum bisa diselesaikan mesin

1. **Empat anotasi blind test.** Nad, Elias, Ian, dan Jim harus mengisi 625
   baris masing-masing. Perintah: `python scripts/annotate.py --packet
   data/benchmark/annotation_packet_test.draft.jsonl --annotator nad --split test`.
2. **Adjudikasi.** Setelah empat berkas lengkap, hitung kappa, catat
   perbedaan, lalu hasilkan qrels final.
3. **Penyegelan.** `python scripts/seal_test_qrels.py --qrels <hasil
   adjudikasi> --publish`.
4. **Run final.** Butuh indeks dan model di mesin Ian; `data/indexes/` di
   mesin ini kosong dan `sentence-transformers` tidak terpasang.

## Perintah yang sudah dijalankan

```powershell
python scripts/build_test_set.py
python scripts/build_test_packet.py
python scripts/audit_test_set.py
python scripts/update_test_manifest.py
python scripts/verify_benchmark_hashes.py --custody
```
