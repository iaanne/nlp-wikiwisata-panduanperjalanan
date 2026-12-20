# Reproduksi verifier canonical dan persiapan tiga seed

Semua perintah dijalankan dari root repo dengan lingkungan lokal yang sudah diverifikasi. Qwen3-4B-Instruct-2507 NF4, tokenizer, adapter B5, BGE, split dan indeks dirujuk lewat hash. Model, adapter, dan dataset training tidak berubah. Gunakan satu proses GPU aktif. Catat peak allocated/reserved PyTorch dan ruang yang dipakai GPU di luar PyTorch secara terpisah.

## Replay dev yang diubah

```bash
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=src:.
evidence_root=artifacts/ian/eval/verifier_optimization_20261217
run_root=artifacts/ian/eval/verifier_alias_reproduction
for arm in B4 B5 A6 A7 B6 A5; do
  .venv/bin/python -m scripts.revalidate_canonical_verifier \
    --arm "$arm" --output "$run_root/replay/$arm" || exit
done
.venv/bin/python "$evidence_root/recheck_pipeline.py" --output "$run_root/pipeline"
.venv/bin/python "$evidence_root/audit_dev.py" --root "$run_root"
```

Periksa bukti tersimpan dengan menjalankan auditor tanpa `--root`. Gunakan direktori baru untuk menguji input atau runtime yang berbeda. Snapshot replay 17 Desember mendahului flag matikan cache untuk final. Default perilaku retrieval tetap sama. Gunakan salinan `retrieval_at_dev_run.py` dalam checkout terisolasi jika perlu mereproduksi fingerprint kode persis untuk resume replay lama. Replay menyediakan fingerprint dan checkpoint urutan per soal. Perintah yang sama melanjutkan prefix setelah hash konfigurasi, kode, split, output sumber, bobot terdaftar, adapter dan indeks diperiksa. Periksa metrik, hash outputs, cakupan 25 ID dan profil. Profil segmen resume mencakup segmen terakhir sehingga peak total memerlukan profil semua segmen. Pada replay alias, retrieval, tool result, dan raw jawaban tersimpan digunakan kembali. Proses live memeriksa B6 pada seluruh soal dev yang melewati allowlist, B4/B5 pada kasus diagnosis, serta A6 fixed pada soal yang dahulu benar-benar memicu retry.

## Pemisahan eksperimen

- **B0–B3.** Raw jawaban dan hasil dev canonical tetap berlaku pada konfigurasi asal. Tidak ada verifier pada arm ini. Run lama B0–B2 mendahului perubahan offload dan bukan seed final dari runtime yang kelak dibekukan.
- **B4, B5 dan A4.** Cek perbedaan efektif adapter dan bandingkan keduanya pada ID yang sama. Ikat bobot dan konfigurasi adapter ke hash artefak training yang tercatat. Analisis kualitas isi dan OOD mengikuti paket manusia.
- **A1 dan A2.** Pertahankan hasil retrieval yang memakai qrels dan indeks yang sama. A1 masih punya keterbatasan qrels berbasis fixed untuk strategi chunk alternatif. A2 tidak melewati verifier.
- **A3.** Arm tanpa verifier tetap berlaku. Evaluasi (supported, partially_supported, unsupported) memerlukan label independen pada output yang benar-benar dinilai. Laporkan kegagalan verifikasi sebagai outcome teknis.
- **B6 dan A5.** B6 dan A5 berbagi prompt agentic. A5 menonaktifkan tools. Pertahankan perbandingan berbeda untuk B6 terhadap parent B4/B5 karena prompt berbeda. Hasil dari parent provisional bukan hasil parent terpilih.
- **A6 dan A7.** Replay A6 mempertahankan retry saat mengisolasi planner. Kontrol fixed penuh menonaktifkan keduanya sebagai satu intervensi kebijakan retrieval. A7 mempertahankan cap output 512 dan mengubah budget passage 2K/4K saja. Pasangkan pertanyaan dan laporkan slice yang tidak tercakup.

## Snapshot seri final untuk arm yang sudah beku

Runner memverifikasi [snapshot core dan verifier](../configs/canonical/freeze-v2.json) terhadap [segel](../configs/canonical/freeze-v2.seal.json) dan file yang dipakai arm. Persiapan membaca metadata split, tanpa membuka isi pertanyaan atau label test. Konfigurasi default B0–B5, A3-off, A6 fixed tanpa retry dan A7 2K. A4 memakai hasil B4/B5.

```bash
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=src
.venv/bin/python -m scripts.run_canonical_repeatability \
  --plan artifacts/ian/eval/final_plan.staged.json --prepare
```

Pilih subset dengan `--arms B0 B1 B2 B3` saat menyiapkan plan apabila perlu. A3-off boleh dipersiapkan sendiri. B6/A5 dipisahkan, sehingga parent B6 dan fixture kurs tidak diperiksa oleh penyiapan plan core. Opsi A memerlukan keputusan eksplisit yang mengikat SHA-256 plan, rujukan keputusan, dan `blind: false`. [Template approval pending](../artifacts/ian/eval/staged_freeze_20261217/approval.pending.json) merekam persetujuan yang belum ada. Lihat [opsi protokol test](TEST_PROTOCOL_OPTIONS.md).

Sesudah izin, runner memakai `--approval` dan `--output` sebagai pengganti `--prepare`. Pilihan arm melekat pada plan yang disetujui. Seed 13, 14 dan 15 berurutan. Harness mencatat manifest, resolved config, output dan checkpoint per soal. Direktori yang sama melanjutkan run parsial yang fingerprint-nya cocok. Hasil lengkap diverifikasi kembali dan qrels dipakai di evaluator lokal. Untuk interval delta, bootstrap menurut ID pertanyaan dengan tiga seed dikelompokkan di setiap ID.

Provenance lokal dan gate approval sudah diverifikasi. Eksekusi test baru berstatus BLOCKED_PROTOCOL. Finalisasi B6/A5 dan penilaian manusia berada di jalur terpisah.
