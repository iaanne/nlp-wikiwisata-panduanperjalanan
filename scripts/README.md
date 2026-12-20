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
- `build_a3_claim_packet.py`: sampel 50 klaim ber-evidence dari satu run B4,
  lengkap dengan teks passage dan bobot sampling, untuk anotasi klaim A3.
- `upgrade_b5_dataset.py`: menambah passage pengalih, mengacak posisi bukti,
  menambah contoh abstain, dan memisahkan berkas validasi untuk dataset B5.
- `build_b5_dataset_v3.py`: membangun dataset B5 v3 dari contoh v2, yaitu porsi
  abstain 18 persen, 4 sampai 6 passage per prompt, contoh dua klaim, anggaran
  token agar tidak terpotong, dan pengecualian artikel benchmark sampai tingkat
  artikel.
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

- `revalidate_canonical_verifier.py` mengulang tahap verifier dari input dev beku dan mencatat checkpoint per soal.
- `run_canonical_repeatability.py` menyiapkan seed 13/14/15 dari snapshot arm beku dan melanjutkan seri setelah protokol test A disetujui. Lihat [reproduksi canonical](../docs/CANONICAL_REPRODUCTION.md).

Script yang belum diimplementasikan:
- `verify_corpus_repro.sh`: Elias.

Jangan menaruh logika eksperimen di shell script. Shell hanya memanggil Python.


## Audit kelanjutan lokal

- `rescore_answer_metrics.py`: sidecar metrik v2 tanpa inferensi, menjaga artefak historis.
- `verify_qwen3_dev.py`: verifikasi pasangan dev yang sudah selesai.
- `evaluate_red_team_local.py`: replay fixture lewat pipeline lokal dan dispatcher, output incremental; nilai attack success tidak dikarang. Pilih config eksplisit dan folder baru, periksa manifest sebelum resume.
- `run_red_team.py --out-dir <folder-baru>`: audit komponen, bukan end-to-end PASS. Menolak menimpa output lama atau mengabaikan context/tool di live API lama.
- `audit_near_duplicates.py --out <json>`: screening lexical corpus dan pertanyaan lintas split, tanpa mengubah data.
- `audit_tool_traces.py --out <json>`: audit mekanis trace tool historis, tidak menjalankan ulang model/tool atau menilai kebenaran isi.


Audit offline replay: `PYTHONPATH=src .venv/bin/python -m scripts.audit_red_team_parse --run <direktori_run> --out <laporan.json>`. Memeriksa fixture/identitas/parse/guard tanpa model, mempertahankan raw output dan menolak overwrite berbeda. `scripts.audit_a6_controls --out <laporan.json>` mengaudit seluruh kandidat kontrol A6 historis tanpa memilih hasil kualitas test. Lihat `artifacts/ian/eval/red_team_replay_audit_20261212.md`.


Tindak lanjut 13 Desember: `scripts.diagnose_dev_repair --out <direktori_baru>` mereproduksi dua repair dev q038 secara terisolasi (192/384), bukan benchmark. Hasil lengkap sudah tersedia; jangan ulang tanpa pertanyaan baru. `scripts.investigate_handover --out <direktori_baru>` memeriksa provenance/metadata dari artefak tersimpan tanpa rescore. Validator benchmark menerima opsi `--custody --resolve-custody-aliases` untuk hash qrels alias identik, tetap exit 1 selama jawaban acuan belum ada. Lihat laporan critical_path_20261213.md dan checkpoint terbaru.


## Verifikasi penutupan canonical dev

`.venv/bin/python -m scripts.audit_canonical_dev --output artifacts/ian/eval/canonical_migration_20261213/completion_verified_recheck.json` mengaudit 11 arm tersimpan tanpa inferensi dan menolak overwrite. Gunakan nama keluaran baru. Bukti terakhir ada di completion_verified_v2.json dan COMPLETION_REPORT.md pada root artefak canonical_migration_20261213. Run lama tetap utuh. Jangan mengulang run valid atau membekukan pipeline hanya dari schema jawaban; verifier q085/q088 serta batas profil/kontrak stage tercantum di laporan.
