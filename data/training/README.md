# Data latih B5

Setiap contoh di `b5_sft.jsonl` mencatat:
- `example_id`
- `source_doc_id` dan `rev_id`
- `split` bernilai train
- `license`
- `generator`
- `verified_by`
- `prompt` dan `completion` untuk SFT

Data test dilarang masuk. Artikel yang dipakai benchmark dev dan test juga
dikecualikan lewat `source_doc_id`. Data silver dari model besar ditandai pada
field `generator`, lalu disaring dengan pemeriksaan grounding.

## Membangun dataset

```bash
python scripts/build_b5_dataset.py \
  --articles data/articles.jsonl \
  --exclude-questions data/benchmark/questions_150.draft.jsonl data/benchmark/questions_dev.jsonl \
  --model qwen2.5:7b-instruct-q4_K_M \
  --per-article 2 --limit 300 \
  --output data/training/b5_sft.jsonl
```

Pemeriksaan yang dijalankan: jawaban wajib memakai kata dari passage minimal 70
persen, pertanyaan tidak boleh mirip pertanyaan benchmark, dan `source_doc_id`
tidak boleh berasal dari benchmark.

## Melatih adapter

```bash
python -m wikiwisata.experiments.train_lora \
  --config configs/experiments/b5_lora_qlora.yaml
```

Adapter disimpan di `artifacts/ian/adapters/b5`, lengkap dengan
`adapter_manifest.json` berisi hash adapter, dataset, dan jumlah contoh. Pipeline
akan memuat adapter itu otomatis ketika config B5 punya `adapter.enabled: true`.
