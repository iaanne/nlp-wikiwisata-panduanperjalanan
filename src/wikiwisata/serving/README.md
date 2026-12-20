# Serving

Pemilik: Jimly.

File yang direncanakan:
- `api.py`: endpoint pertanyaan dan tanggal perjalanan.
- `fallback.py`: mode jawaban terbatas saat retrieval gagal.
- `tracer.py`: trace dan log per request.
- `ui_app.py`: UI jawaban, sitasi, tanggal data, dan status abstain.

Kontrak output memakai `schemas/answer.schema.json`.


Kelanjutan 12 Desember: `predict` memakai pipeline eksperimen yang sama sesuai config, termasuk retrieval/planner/verifier/tool. Trace mencatat `pipeline_ms` sebagai agregat; jangan menafsirkannya sebagai waktu generator saja. Tanggal kalender invalid ditolak sebelum pemuatan model. Smoke lokal dan batas validasi ada di `artifacts/ian/eval/local_followup_20261212.md`. Tidak ada config generator default diganti.

## Request bertumpuk dan demo lokal

Serving satu proses mengeksekusi satu pipeline model pada satu waktu agar cache, seed dan VRAM dapat dipakai dengan aman. Trace membedakan `queue_ms` dari `pipeline_ms`. Health serta validasi dan fallback sebelum inferensi berjalan di luar antrean. UI mencegah pengiriman ganda per sesi dan menyimpan tanggal yang dipakai setiap request untuk footer hasil.

[Uji browser dan dua klien](../../../artifacts/ian/eval/browser_parallel_20261213/REPORT.md) mencakup skenario demo, screenshot, trace, fallback privasi/koneksi, dan pengukuran GPU dari dua request bertumpuk. Hasil berlaku untuk satu proses dan satu model.

`timeout_seconds` pada konfigurasi serving membatasi waktu menunggu giliran sebelum inferensi. Request yang melewati batas mendapat fallback JSON dengan trace `inference_queue_timeout` dan tidak memanggil pipeline. Inferensi Transformers yang sudah aktif masih berjalan hingga terminasi model. Batas ini mengukur antrean, sementara timeout pada klien backend Ollama berlaku untuk panggilan HTTP backend.
