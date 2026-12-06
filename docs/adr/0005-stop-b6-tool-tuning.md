# ADR 0005: Hentikan tuning tool agen di B6

Status: accepted
Tanggal: 2026-12-07
Pemilik: Ian

## Konteks

B6 menambahkan loop tool read-only, terutama `search_places`, di atas B4.
Ablation A5 membandingkan B6 dengan dan tanpa tool.

Pada dev 25 dengan model 1,5B, gating memangkas panggilan tool dari 8 menjadi 4
tanpa mengubah verdict, sitasi, maupun claim. A5 diulang pada test 125 dengan
model 7B:

| Varian | Dijawab | FR | FA | Claim support | Citation precision | Item memakai tool |
|---|---|---|---|---|---|---|
| B6 | 111 | 8 | 2 | 0,873 | 0,683 | 2 dari 125 |
| B6 tanpa tool | 110 | 9 | 2 | 0,859 | 0,688 | 0 |

Retrieval kedua varian sama (MRR 0,8068). Hanya 2 soal memakai tool, total 5
panggilan `search_places`, dan selisih hasil berada dalam variasi antar run.

## Keputusan

Hentikan tuning tool untuk B6.

## Konsekuensi

- Tool hampir tidak dipakai, jadi tidak ada sinyal yang cukup untuk diperbaiki.
- Tidak ada keunggulan konsisten dibanding B6 tanpa tool, sementara tool
  menambah latensi dan menurunkan parse rate menjadi 96,8 persen karena format
  panggilan tool.
- B6 dilaporkan sebagai ablasi yang menunjukkan tool belum berguna pada korpus
  dan model ini, bukan sebagai sistem final.
- Jalur tool dibuka lagi hanya bila dipakai di minimal 20 persen soal dan
  menurunkan false refusal atau false answer dibanding B6 tanpa tool di tiga
  seed. Tanpa syarat itu, jalur tool ditutup.
