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
- Peringkat relevan yang terambil: 10
- Hasil teratas: 3831:32809:listing:0, 3831:32809:listing:1, 1155:35924:fixed:300, 4063:38825:fixed:600, 1150:33306:fixed:150

## Passage relevan terlewat sebagian

### q038 (multi_hop)

- Pertanyaan: Aku mau keliling Atapuerca tanpa mobil dan menginap di asrama. Enaknya keliling pakai apa, dan apa yang perlu kutanyakan kalau aku bukan peziarah?
- recall@5: 0.3333
- Passage relevan: 3506:34580:fixed:150, 3506:34580:fixed:0, 3511:28216:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3506:34580:fixed:150, 4334:36969:fixed:1800, 1058:34763:fixed:750, 1026:27440:fixed:600, 4315:36616:fixed:300

