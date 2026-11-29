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

Test (paket siap, anotasi belum):

- `annotation_packet_test.jsonl`: 500 kandidat blind untuk 125 pertanyaan test,
  4 per pertanyaan (2 chunk dokumen sumber, 2 hasil hybrid retrieval). Tidak
  memuat label atau `draft_answer`.
- `annotation_packet_test.manifest.json`: hash pertanyaan, hash id test, hash
  paket, dan ringkasan jumlah baris.
- Belum ada jawaban acuan, `qrels_test.locked.jsonl`, atau hash qrels test.
  `split.json` sudah mencatat 125 id test beserta komposisi slice: 90 easy,
  14 multi_hop, 18 temporal_conflict, 3 no_evidence.
- Saran protokol: dua anotator blind, lalu adjudikasi. Paket dibangun dengan
  `python scripts/build_test_packet.py`.

Draf lain:

- `questions_dev.draft.jsonl`, `annotation_packet_dev.draft.jsonl`,
  `qrels_150_candidates.draft.jsonl`, `qrels_candidates.draft.jsonl`: bahan
  kerja, bukan qrels final untuk B2/B3.

## Aturan

- `qrels_test.locked.jsonl` dipegang Nad, tidak di-commit; hash-nya
  dipublikasikan.
- Setelah test dikunci, tidak ada perubahan pertanyaan, prompt, atau indeks.
- Jangan menaruh data mentah atau indeks di sini.
