# Analisis kesalahan retrieval (menampilkan 5 hasil teratas)

Kegagalan berarti tidak ada passage berlabel relevan di hasil teratas.
ID yang tidak tercatat di qrels dianggap tidak relevan (pooled qrels),
jadi kegagalan di sini bisa juga berarti passage relevan tidak pernah
ikut dinilai anotator.

Total pertanyaan dinilai: 23; gagal total di k=5: 0; sebagian passage relevan terlewat: 1.

## Passage relevan terlewat sebagian

### q038 (multi_hop)

- Pertanyaan: Aku mau keliling Atapuerca tanpa mobil dan menginap di asrama. Enaknya keliling pakai apa, dan apa yang perlu kutanyakan kalau aku bukan peziarah?
- recall@5: 0.6667
- Passage relevan: 3506:34580:fixed:150, 3506:34580:fixed:0, 3511:28216:fixed:0
- Peringkat relevan yang terambil: 1,5,6
- Hasil teratas: 3506:34580:fixed:150, 958:27277:fixed:600, 958:27277:fixed:450, 1116:27486:fixed:4200, 3506:34580:fixed:0

