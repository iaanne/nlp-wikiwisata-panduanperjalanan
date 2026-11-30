# Analisis kesalahan retrieval (menampilkan 5 hasil teratas)

Kegagalan berarti tidak ada passage berlabel relevan di hasil teratas.
ID yang tidak tercatat di qrels dianggap tidak relevan (pooled qrels),
jadi kegagalan di sini bisa juga berarti passage relevan tidak pernah
ikut dinilai anotator.

Total pertanyaan dinilai: 23; gagal total di k=5: 1; sebagian passage relevan terlewat: 1.

## Kegagalan total

### q092 (no_evidence)

- Pertanyaan: Berapa harga masuk Taman Nasional Tangkoko di Bitung?
- recall@5: 0.0000
- Passage relevan: 3831:32809:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1082:34871:listing:0, 2728:38824:listing:2, 1043:34668:fixed:450, 3831:32809:listing:0, 1169:33600:fixed:1350

## Passage relevan terlewat sebagian

### q108 (easy)

- Pertanyaan: Kalau ke Aceh, makanan khas apa yang bisa dicoba?
- recall@5: 0.5000
- Passage relevan: 924:34244:fixed:900, 924:34244:fixed:1050
- Peringkat relevan yang terambil: 2
- Hasil teratas: 4459:38520:fixed:900, 924:34244:fixed:1050, 1053:34726:fixed:1950, 1053:34726:fixed:1800, 1053:34726:fixed:1650

