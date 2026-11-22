# Fixture tool

Tool B6 memakai data beku, bukan jaringan saat evaluasi.

## currency_rates.csv

Kolom wajib:

```text
date,from_currency,to_currency,rate,source
```

Contoh bentuk, bukan data nyata:

```text
2026-11-22,USD,IDR,0,contoh
```

Isi dengan kurs bertanggal dari sumber resmi. Jangan mengarang angka. Tool akan mengembalikan `rate_not_found` kalau pasangan kurs tidak ada.

## places_metadata.csv

Tidak dipakai. `search_places` membaca `data/indexes/listing_chunks.jsonl` yang sudah dibangun dari korpus.
