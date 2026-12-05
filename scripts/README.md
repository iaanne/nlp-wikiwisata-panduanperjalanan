# Scripts

- `check_tree.py`: memeriksa kelengkapan struktur.
- `check_env.py`: mencetak versi Python, torch, dan GPU.
- `check_config_delta.py`: membandingkan dua config dan mencetak field yang berubah.
- `verify_benchmark_hashes.py`: memeriksa hash dan konsistensi split benchmark
  (hash dihitung dari isi LF, jadi stabil di Windows maupun Linux).
- `eval_retrieval.py`: menilai hasil retrieval terhadap qrels dev dan menulis
  metrik per slice ke `artifacts/nad/`.
- `report_dev_runs.py`: menggabungkan `answer_metrics.json` B0-B4 menjadi tabel
  per slice, uji bootstrap, dan laporan analisis kesalahan.
- `prepare_nad_dev.py`: menyiapkan split dev sementara dan paket anotasi blind.
- `build_test_set.py`: menulis `test.jsonl` dan jawaban acuan test dari snapshot.
- `build_test_packet.py`: paket anotasi blind resmi test (empat kandidat per soal).
- `build_test_packet_evidence.py`: paket alternatif yang menyertakan chunk bukti
  (lima kandidat per soal), untuk rencana indeks gabungan.
- `audit_test_set.py`: menghitung kecocokan bukti test dengan indeks `fixed`.
- `update_test_manifest.py`: mencatat hash pertanyaan, jawaban, dan paket test.
- `seal_test_qrels.py`: memvalidasi, menulis, dan mempublikasikan hash qrels test.
- `annotate.py`: mengisi paket anotasi dev atau test.
- `adjudicate.py`: adjudikasi dua penilai test (Ian dan Jim), mencatat
  keputusan di `data/annotations/adjudication_log.jsonl`, dan membentuk qrels
  final dengan `--build-qrels`.
- `draft_nad_benchmark.py`, `draft_nad_150.py`: menyusun draf pertanyaan benchmark.
- `fetch_destinations.py`: mengambil daftar halaman kandidat dari Wikivoyage.
- `run_red_team.py`, `verify_trace_log.py`: red team dan pemeriksaan trace Jimly.

Script yang belum diimplementasikan:
- `verify_corpus_repro.sh`: Elias.
- `run_3x_eval.sh`: Nad dan Ian.

Jangan menaruh logika eksperimen di shell script. Shell hanya memanggil Python.
