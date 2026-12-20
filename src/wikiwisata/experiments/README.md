# Experiments

Pemilik: Ian.

File:
- `config.py`: memuat YAML dan menggabungkan `extends`.
- `manifest.py`: hash, versi package, dan manifest run.
- `schema.py`: validasi JSON Schema.
- `prompt_manager.py`: registry prompt dan pemeriksaan hash.
- `harness.py`: CLI runner dan dry-run.
- `pipeline.py`: pipeline dasar B0 sampai B3 dan B6.
- `adaptive.py`: pipeline B4, yaitu planner, retrieval, cek bukti, jawab,
  verifier, dan retry jawaban.
- `stages/planner.py`: memecah pertanyaan menjadi sub-pertanyaan retrieval.
- `stages/verifier.py`: cek kecukupan bukti dan verifikasi status klaim.
- `stages/agent.py` dan `stages/tools.py`: loop tool read-only untuk B6.
- `generate.py`: pemanggilan model lokal dan backend ollama.
- `parse.py`: ekstraksi JSON, perbaikan format, dan normalisasi jawaban.
- `train_lora.py`: pelatihan adapter LoRA/QLoRA untuk B5.

Status seri dicatat terpisah di [checkpoint](../../../checkpoint.md). ADR 0007
menetapkan Qwen3-4B-Instruct-2507 NF4 untuk B0–B5 dan parent B6. Run historis 7B dan diagnosis dev Qwen3-4B
NF4 memiliki model, konfigurasi dan manifest masing-masing.

Catatan tool B6: setiap panggilan tool dibatasi waktu lewat
`tools.timeout_seconds` (bawaan 5 detik). Panggilan yang melewati batas
dikembalikan sebagai `status: timeout` dan tidak menghentikan item lain. Tool
tetap tidak dipakai di konfigurasi final karena A5 menunjukkan tidak ada
keunggulan (ADR 0005).

## Checkpoint item untuk run lokal panjang

Harness dapat menyimpan satu prefix output dalam urutan split setelah tiap item. `--checkpoint` memulai run baru. `--resume <direktori-run>` mencocokkan hash config, prompt, split, kode runtime, indeks, bobot/tokenizer lokal dan adapter sebelum meneruskan item pertama yang belum terekam. Run dengan summary final ditolak untuk resume. Mode ini memakai kunci file Linux; jangan menjalankan dua penulis pada direktori run yang sama.

```bash
HF_HUB_OFFLINE=1 uv run python -m wikiwisata.experiments.harness \
  --config <config-model-transformers-lokal.yaml> --split dev --seed 13 \
  --checkpoint --output-dir <root-run>
HF_HUB_OFFLINE=1 uv run python -m wikiwisata.experiments.harness \
  --config <config-model-transformers-lokal.yaml> --split dev --seed 13 \
  --resume <root-run>/<run-id>
```

`outputs.checkpoint.jsonl` bersifat privat. Hanya `manifest.json` dengan summary dan jumlah item yang cocok menandakan run selesai. Profil CUDA dan durasi pada run yang disambung berlaku untuk segmen terakhir. Mode ini memerlukan direktori Transformers lokal dengan Safetensors. Pada konfigurasi `hybrid_rerank`, set `retrieval.reranker_model` ke direktori snapshot lokal terverifikasi di salinan konfigurasi run. Harness memfingerprint bobot, config dan tokenizer reranker dalam `checkpoint_reranker_sha256`. Reranking yang memakai snapshot eksplisit menghitung ulang skor kandidat, sehingga hasil dari cache reranker lama tidak dipakai. Dry-run tetap hanya membangun manifest. Cara memulihkan snapshot dan syarat membekukan konfigurasi tersedia di [handover decoding](../../../artifacts/ian/eval/decoding_20261213/HANDOVER.md).

## Reproduksi canonical Qwen3 setelah migrasi

Model registry `configs/model_registry.json` memuat revisi, tokenizer, NF4/BF16 serta hash sepuluh file generator dan enam file reranker. Lokasi bobot lokal tersedia melalui `model.local_path`. Loader menolak mismatch identitas/byte dan adapter dari base/revisi berbeda. BGE FP32 GPU memakai batch 2 dan offload kembali CPU setelah setiap panggilan di B3/B4/B5. Resource smoke mendahului pemilihan policy ini, setelah percobaan CPU B3 berhenti sebelum menghasilkan item. Bobot reranker tetap sama. Seluruh parameter model canonical harus berada di GPU.

Config lama disimpan di `configs/historical/`. Varian historis diarahkan ke parent yang dibekukan. Gunakan `config.resolved.yaml` dan manifest dari run lama untuk menafsirkan hasil sebelumnya. Run canonical saat ini berada di root khusus `artifacts/ian/eval/canonical_migration_20261213/canonical_dev/runs`.

```bash
HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 PYTHONPATH=src .venv/bin/python -m scripts.run_canonical_dev \
  --root artifacts/ian/eval/canonical_migration_20261213/canonical_dev \
  --arms B0 B1 B2
HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 PYTHONPATH=src .venv/bin/python -m scripts.run_canonical_dev \
  --root artifacts/ian/eval/canonical_migration_20261213/canonical_dev_gpu \
  --arms B3 B4 B5 A3 A6
```

Runner melewati arm yang memiliki metrik dan meneruskan prefix run terputus melalui fingerprint harness. Checkpoint ditulis setelah setiap soal. Config resolved, prompt/tokenizer/weights, indeks, seed dan output berada pada manifest. Penambahan sumber atau perubahan runtime akan ditolak saat resume, sehingga kode run sebaiknya dibekukan selama proses.

Canonical adaptive menghormati `retrieval.rerank_adaptive` dan melaporkan jumlah panggilan reranker yang benar-benar terjadi. A3 mengubah verifier saja, sedangkan A6 mengubah planner saja dengan answer_retry tetap false. A7 membandingkan satu budget konteks sambil mempertahankan cap decoder. `truncate_passages` memakai estimasi empat karakter per token, dan token aktual tetap direkam. Kualitas faktual, groundedness dan semantik red-team menunggu label independen.

Pengunduhan canonical 1.5B dihentikan setelah keputusan migrasi. File parsial dan cache dipertahankan. BGE yang selesai diverifikasi tersedia melalui snapshot cache revisi 953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e.
