# Benchmark

Folder ini dilacak git karena berisi data kecil yang menentukan reproduksi.

## Hash dan stabilitas

- Semua hash di `split.json` dihitung dari isi file yang dinormalisasi ke
  **LF**. `crlf` di checkout Windows tidak lagi mengubah hash, karena
  `.gitattributes` menetapkan `*.jsonl text eol=lf`.
- Periksa dengan `python scripts/verify_benchmark_hashes.py`. Skrip itu juga
  memastikan dev dan test tidak beririsan dan tidak ada halaman yang bocor.
- `question_sha256` merujuk `questions_150.draft.jsonl`, `dev_sha256` merujuk
  `questions_dev.jsonl`, dan `packet_sha256` merujuk
  `annotation_packet_dev.jsonl`.

## File

Dev (sudah dibekukan):

- `questions_150.draft.jsonl`: 150 pertanyaan; 25 dev dan 125 test.
- `split.json`: pembagian final dev/test, hash, dan `hash_normalization: lf`.
- `test_ids.txt`: 125 id test untuk pemeriksaan kebocoran, identik dengan
  `test_ids` di `split.json`.
- `questions_dev.jsonl`: 25 pertanyaan dev (20 easy, 2 multi_hop, 3 no_evidence).
- `annotation_packet_dev.jsonl`: kandidat passage `fixed` untuk empat penilai.
- `qrels_dev.jsonl`: qrels dev hasil adjudikasi empat penilai.
- `pilot_10/`: pilot anotasi. Label AI di sana bukan anotasi manusia blind.

Test (pertanyaan, jawaban, paket kandidat, dan qrels sudah disegel):

- `test.jsonl`: 125 pertanyaan test dengan skema yang sama seperti dev.
- `test_reference_answers.locked.jsonl`: jawaban acuan dan chunk bukti;
  tidak dilacak git, hash-nya dicatat di `split.json`.
- `annotation_packet_test.jsonl`: paket kandidat resmi, 500 baris untuk 125
  pertanyaan (2 chunk dokumen sumber + 2 hasil hybrid retrieval), tanpa label.
  Dibangun dengan `python scripts/build_test_packet.py`.
- `annotation_packet_test.manifest.json`: hash pertanyaan, hash id test, hash
  paket, dan ringkasan jumlah baris.
- `annotation_packet_test.evidence.jsonl`: paket alternatif, 625 baris
  (chunk bukti + 3 chunk dokumen + 1 pengalih). Dipakai bila indeks final
  menggabungkan `fixed`, `listing`, dan `section`. Dibangun dengan
  `python scripts/build_test_packet_evidence.py`.
- `qrels_test.locked.jsonl`: sudah ada, 625 baris, disegel 5 Desember 2026
  dengan `scripts/seal_test_qrels.py --publish`. Tidak dilacak git, hash-nya
  dicatat di `split.json` (`e4c03817…52895a8d2`). Isinya identik dengan
  `qrels_test.adjudicated.jsonl` yang di-commit, jadi hash-nya bisa dicek.
- `qrels_test.adjudicated.jsonl`: salinan qrels test hasil adjudikasi yang
  disimpan di git. Hash-nya sama dengan `qrels_test.locked.jsonl`.
- `split.json` mencatat hash pertanyaan, jawaban, dan kedua paket test, serta
  komposisi slice: 86 easy, 14 multi_hop, 17 temporal_conflict, 8 no_evidence.

Riwayat adjudikasi test ada di `data/annotations/adjudication_log.jsonl` dan
`data/annotations/kappa_per_slice.csv`.

Catatan kelayakan: 64 pertanyaan test memakai fakta listing yang tidak ada di
chunk `fixed`. Selama B2/B3 memakai `retrieval.chunking: fixed`, pertanyaan itu
tidak bisa dijawab dari passage yang diambil. Lihat
`artifacts/nad/test_set_audit.md` untuk pilihan perbaikannya. Karena itu test
memakai indeks `combined` (fixed + listing + section), sedangkan dev tetap
`fixed`, dan anotasi test memakai `annotation_packet_test.evidence.jsonl`.

Metrik BM25 test pertama ada di `artifacts/nad/metrics_bm25-test-sealed.csv`
(`all` MRR 0.2768, nDCG@10 0.1797 pada 119 soal yang punya passage relevan).

Draf lain:

- `questions_dev.draft.jsonl`, `annotation_packet_dev.draft.jsonl`,
  `qrels_150_candidates.draft.jsonl`, `qrels_candidates.draft.jsonl`: bahan
  kerja, bukan qrels final untuk B2/B3.

## Aturan

- `qrels_test.locked.jsonl` dipegang Nad, tidak di-commit; hash-nya
  dipublikasikan.
- Setelah test dikunci, tidak ada perubahan pertanyaan, prompt, atau indeks.
- Jangan menaruh data mentah atau indeks di sini.
