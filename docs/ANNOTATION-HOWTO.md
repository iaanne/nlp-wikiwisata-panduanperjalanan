# Cara anotasi blind

## Sekali saja

Branch `nad` harus memuat skrip anotasi dari `main`.

```bash
git switch nad
git merge main
```

Kalau merge terasa ribet, minta Ian mengirim dua file ini:

- `scripts/annotate.py`
- `scripts/merge_annotations.py`

Paket yang dipakai sudah ada di branch `nad`:

- `data/benchmark/annotation_packet_dev.jsonl`
- `data/benchmark/questions_dev.jsonl`

## Nad

Jalankan dari folder proyek:

```bash
python scripts/annotate.py \
  --packet data/benchmark/annotation_packet_dev.jsonl \
  --annotator nad
```

Di Windows PowerShell:

```powershell
python scripts\annotate.py --packet data\benchmark\annotation_packet_dev.jsonl --annotator nad
```

Output:

```text
data/annotations/blind/nad_dev.jsonl
```

## Elias

Perintahnya sama, ganti nama annotator:

```bash
python scripts/annotate.py \
  --packet data/benchmark/annotation_packet_dev.jsonl \
  --annotator elias
```

Output:

```text
data/annotations/blind/elias_dev.jsonl
```

## Cara memberi label

Untuk setiap passage, layar menampilkan pertanyaan dan teks passage. Masukkan:

- `0` tidak relevan, salah tempat, atau tidak mendukung jawaban.
- `1` mendukung sebagian atau hanya memberi konteks.
- `2` wajib, tanpa passage ini jawaban tidak bisa dibuktikan.
- `s` lewati dulu.
- `q` simpan dan keluar.

Setelah memilih 0, 1, atau 2, tulis alasan singkat. Contoh: `alamat cocok`, `jam buka tidak ada`, `artikel kota lain`.

Nad dan Elias harus memberi label pada **120 passage yang sama**. Jangan dibagi separuh. Keduanya memberi label semua, supaya kappa bisa dihitung.

## Kalau keluar di tengah

Jalankan perintah yang sama lagi. Script melanjutkan dari yang belum dilabeli.

Cek progress:

```bash
python scripts/annotate.py \
  --packet data/benchmark/annotation_packet_dev.jsonl \
  --annotator nad --summary
```

Contoh hasil: `87/120 sudah diberi label`.

## Setelah dua-duanya selesai

Kirim dua file blind ke Ian lewat jalur pribadi, jangan lewat repo publik. File blind memang di-ignore git.

Ian menjalankan:

```bash
python scripts/merge_annotations.py \
  --packet data/benchmark/annotation_packet_dev.jsonl \
  --nad data/annotations/blind/nad_dev.jsonl \
  --elias data/annotations/blind/elias_dev.jsonl \
  --questions data/benchmark/questions_dev.jsonl
```

Output:

- `data/annotations/kappa_per_slice.csv`
- `data/annotations/adjudication_queue.jsonl`

Kalau salah satu file belum lengkap, script menolak dan menampilkan passage yang kurang.

## Adjudikasi

Buka `adjudication_queue.jsonl`. Isinya passage yang label Nad dan Elias berbeda.

Nad, Elias, dan Ian membahas setiap baris. Tulis keputusan akhir di:

```text
data/annotations/adjudication_log.jsonl
```

Qrels final baru dibuat setelah adjudikasi selesai.

## Aturan

- Jangan membuka file blind annotator lain sebelum keduanya selesai.
- Jangan melihat output model saat memberi label passage.
- Jangan memakai pertanyaan test untuk latihan.
- Untuk pertanyaan tanpa bukti, semua passage seharusnya 0. Kalau menemukan passage yang menjawab, masukkan ke adjudikasi.
- Jangan memakai `--redo` setelah melihat label lawan.
- Kalau kappa di bawah 0,6, perbaiki panduan dan ulangi 20 sampel.

## Perkiraan waktu

120 passage per orang. Kalau santai, 1 sampai 2 jam. Mulai 10 passage dulu untuk menyesuaikan panduan, lalu lanjut.
