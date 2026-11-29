# Hasil per slice (dev)

Status: **baseline retrieval BM25 saja**. Dense, hybrid, dan B2/B3 belum
dijalankan karena indeks dense belum dibangun dan retrieval belum tersambung
ke pipeline eksperimen.

- Tag run: `bm25-fixed`
- Metode: BM25 pada chunk `fixed` (1.021 chunk), kedalaman 10
- Qrels: `data/benchmark/qrels_dev.jsonl` (120 pasangan, pooled)
- Pertanyaan dinilai: 23 dari 25. Dua pertanyaan `no_evidence` tanpa passage
  relevan tidak masuk metrik retrieval.
- Sumber angka: `metrics_bm25-fixed.csv`, dihitung ulang dengan
  `python scripts/eval_retrieval.py --method bm25 --chunks data/chunks_fixed.jsonl`.

| Slice | n | MRR | Recall@5 | nDCG@5 | Recall@10 | nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|
| easy | 20 | 0,9500 | 1,0000 | 0,9556 | 1,0000 | 0,9556 |
| multi_hop | 2 | 1,0000 | 0,8333 | 0,8827 | 0,8333 | 0,8827 |
| no_evidence | 1 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 |
| all | 23 | 0,9565 | 0,9855 | 0,9512 | 0,9855 | 0,9512 |

## Catatan pembacaan

- Qrels bersifat pooled: hanya 120 pasangan yang dinilai. Chunk relevan di luar
  pool dihitung tidak relevan, jadi recall@k di sini **optimistis** dan tidak
  boleh dipakai untuk mengklaim kualitas absolut.
- `precision@k` rendah karena definisinya dibagi `k` tetap, sedangkan sebagian
  besar pertanyaan hanya punya satu passage relevan.
- Slice `no_evidence` hanya berisi satu pertanyaan yang kebetulan punya passage
  relevansi 1; dua lainnya tanpa passage relevan. Jumlah ini terlalu kecil untuk
  dibaca sebagai metrik slice.
- Satu-satunya kekurangan retrieval: `q038` (multi_hop) kehilangan satu dari
  tiga passage relevan di top-5, lihat `error_analysis_bm25-fixed.md`.
