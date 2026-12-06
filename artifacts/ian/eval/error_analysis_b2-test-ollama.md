# Analisis kesalahan retrieval (menampilkan 5 hasil teratas)

Kegagalan berarti tidak ada passage berlabel relevan di hasil teratas.
ID yang tidak tercatat di qrels dianggap tidak relevan (pooled qrels),
jadi kegagalan di sini bisa juga berarti passage relevan tidak pernah
ikut dinilai anotator.

Total pertanyaan dinilai: 119; gagal total di k=5: 12; sebagian passage relevan terlewat: 47.

## Kegagalan total

### q021 (easy)

- Pertanyaan: Di mana alamat Australia di Afrika Selatan?
- recall@5: 0.0000
- Passage relevan: 934:34266:listing:32
- Peringkat relevan yang terambil: -
- Hasil teratas: 934:34266:fixed:0, 934:34266:section:0, 1030:34598:fixed:600, 1030:34598:section:5, 936:34288:fixed:0

### q067 (no_evidence)

- Pertanyaan: Kalau saya ke Yogyakarta akhir tahun ini, ada info wisata yang berubah belakangan ini?
- recall@5: 0.0000
- Passage relevan: 2728:38824:fixed:150, 2728:38824:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1088:34909:section:15, 1060:38827:section:5, 1103:35238:section:14, 3345:27445:section:2, 1107:35243:section:22

### q074 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banská Bystrica akhir November 2026, di mana alamat balai kota di banská bystrica?
- recall@5: 0.0000
- Passage relevan: 1086:34890:listing:4, 1086:34890:listing:24
- Peringkat relevan yang terambil: -
- Hasil teratas: 1086:34890:section:0, 1086:34890:listing:23, 1086:34890:fixed:0, 1086:34890:fixed:300, 4336:37024:section:2

### q083 (temporal_conflict)

- Pertanyaan: Kalau saya ke Batusangkar akhir November 2026, jam berapa istano basa pagaruyung di batusangkar buka?
- recall@5: 0.0000
- Passage relevan: 1103:35238:listing:5
- Peringkat relevan yang terambil: -
- Hasil teratas: 1098:38865:listing:26, 4026:32608:listing:1, 4026:32608:listing:10, 1098:38865:listing:10, 3250:26677:listing:1

### q107 (easy)

- Pertanyaan: Kalau mau ke Bengkulu (provinsi), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1123:23501:fixed:150, 1123:23501:fixed:300, 1123:23501:fixed:0, 1123:23501:fixed:1200
- Peringkat relevan yang terambil: -
- Hasil teratas: 1122:35490:section:20, 1122:35490:section:0, 1123:23501:section:0, 3989:35435:section:0, 1119:37917:section:0

### q111 (easy)

- Pertanyaan: Kalau mau ke Afghanistan Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4385:37255:fixed:0, 4385:37255:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 936:34288:section:16, 936:34288:fixed:150, 934:34266:section:1, 975:33038:section:9, 930:34249:fixed:0

### q126 (easy)

- Pertanyaan: Kalau mau ke Banlung, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4233:35869:fixed:0, 4233:35869:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1119:37917:section:0, 4336:37024:section:2, 1074:34817:section:0, 1077:34835:section:0, 1045:34682:section:1

### q127 (easy)

- Pertanyaan: Kalau mau ke Anderson, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 984:4524:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 984:4524:fixed:0, 983:34423:section:25, 1055:36665:fixed:150, 991:34449:section:0

### q128 (easy)

- Pertanyaan: Kalau mau ke Bangka, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1073:32867:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1073:32867:section:0, 4063:38825:section:1, 1073:32867:section:2, 4063:38825:section:6, 1074:34817:section:0

### q131 (easy)

- Pertanyaan: Kalau mau ke Batu Pahat, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4212:35317:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4212:35317:fixed:0, 1083:38185:section:11, 3969:35361:section:1, 1101:38368:section:0

### q142 (easy)

- Pertanyaan: Kalau mau ke Albertville (Alabama), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 955:34327:section:5, 955:34327:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 965:34348:section:0, 959:34333:section:22, 948:34314:section:22, 967:34349:section:0, 959:34333:section:0

### q149 (easy)

- Pertanyaan: Kalau mau ke Anlong Veng, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4251:35901:section:0, 4251:35901:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1119:37917:section:0, 4335:36989:section:0, 1055:36665:fixed:150, 972:34371:section:2, 3506:34580:section:4

## Passage relevan terlewat sebagian

### q006 (easy)

- Pertanyaan: Di mana alamat BBA Bus Aarau di Aarau?
- recall@5: 0.5000
- Passage relevan: 4345:36978:listing:0, 4345:36978:section:5
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4345:36978:listing:0, 4345:36978:fixed:150, 4345:36978:fixed:0, 4345:36978:section:4, 4345:36978:section:3

### q009 (easy)

- Pertanyaan: Di mana alamat Abadeh di Abadeh?
- recall@5: 0.5000
- Passage relevan: 4347:36997:listing:1, 4347:36997:fixed:0
- Peringkat relevan yang terambil: 2
- Hasil teratas: 4347:36997:listing:0, 4347:36997:fixed:0, 4347:36997:section:0, 4347:36997:section:1

### q010 (easy)

- Pertanyaan: Di mana alamat Plaza de Armas Abancay di Abancay?
- recall@5: 0.5000
- Passage relevan: 4336:37024:listing:0, 4336:37024:listing:1
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4336:37024:listing:0, 4336:37024:listing:5, 4336:37024:fixed:0, 4336:37024:section:1, 4336:37024:listing:6

### q011 (easy)

- Pertanyaan: Di mana alamat Kapal Pemecah Es Wisata Aurora di Abashiri?
- recall@5: 0.5000
- Passage relevan: 916:34208:listing:0, 916:34208:listing:2
- Peringkat relevan yang terambil: 1
- Hasil teratas: 916:34208:listing:0, 916:34208:section:0, 916:34208:fixed:0, 992:34457:fixed:750, 992:34457:section:7

### q022 (easy)

- Pertanyaan: Di mana alamat Museum Kebudayaan dan Kemajuan Asmat di Agats?
- recall@5: 0.5000
- Passage relevan: 4315:36616:listing:1, 4315:36616:listing:23
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4315:36616:listing:1, 1022:34577:listing:1, 4315:36616:section:0, 4315:36616:section:1, 1022:34577:listing:7

### q027 (easy)

- Pertanyaan: Di mana alamat Bandar Udara Pattimura di Ambon?
- recall@5: 0.6667
- Passage relevan: 3385:38457:fixed:750, 3385:38457:fixed:600, 3385:38457:fixed:900
- Peringkat relevan yang terambil: 3,5
- Hasil teratas: 3385:38457:listing:0, 3385:38457:section:7, 3385:38457:fixed:750, 3385:38457:section:6, 3385:38457:fixed:600

### q028 (easy)

- Pertanyaan: Di mana alamat Pantai Jemeluk di Amed?
- recall@5: 0.6667
- Passage relevan: 972:34371:listing:3, 972:34371:listing:0, 972:34371:listing:2
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 972:34371:listing:0, 972:34371:listing:3, 972:34371:section:0, 972:34371:fixed:0, 972:34371:section:3

### q035 (easy)

- Pertanyaan: Di mana alamat Pusat informasi turis di Asahikawa?
- recall@5: 0.5000
- Passage relevan: 1011:34536:listing:0, 1011:34536:fixed:150
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1011:34536:listing:0, 1011:34536:section:0, 1011:34536:fixed:0, 1011:34536:listing:2, 1011:34536:section:3

### q040 (easy)

- Pertanyaan: Di mana alamat Stasiun kereta Tabriz di Azerbaijan Iran?
- recall@5: 0.6667
- Passage relevan: 4128:34613:fixed:600, 4128:34613:fixed:900, 4128:34613:fixed:300
- Peringkat relevan yang terambil: 1,4
- Hasil teratas: 4128:34613:fixed:600, 4128:34613:section:12, 4128:34613:fixed:750, 4128:34613:fixed:300, 4128:34613:section:9

### q041 (easy)

- Pertanyaan: Di mana alamat Kedaton Kesultanan Bacan di Bacan?
- recall@5: 0.5000
- Passage relevan: 4413:38086:listing:0, 4413:38086:listing:16
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4413:38086:listing:0, 4413:38086:section:0, 4413:38086:fixed:0, 4413:38086:listing:19, 4413:38086:listing:1

### q053 (multi_hop)

- Pertanyaan: Kalau mau ke Pantai Lakeba di Bau-Bau, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.5000
- Passage relevan: 1104:38983:listing:1, 1104:38983:listing:2
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1104:38983:listing:1, 1055:36665:fixed:150, 3247:35240:section:8, 944:34307:section:0, 1104:38983:section:0

### q069 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bangli akhir November 2026, di mana alamat danau batur di bangli?
- recall@5: 0.5000
- Passage relevan: 3832:34853:listing:0, 3832:34853:listing:1
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3832:34853:listing:0, 3832:34853:listing:4, 1169:33600:listing:17, 4026:32608:listing:8, 1160:35388:listing:5

### q086 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bengkalis akhir November 2026, di mana alamat pantai pasir panjang rupat utara di bengkalis?
- recall@5: 0.6667
- Passage relevan: 3989:35435:listing:0, 3989:35435:fixed:0, 3989:35435:listing:1
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 3989:35435:listing:0, 3989:35435:fixed:0, 1088:34909:listing:0, 3989:35435:section:1, 3989:35435:section:3

### q099 (easy)

- Pertanyaan: Kalau mau ke Asia Timur, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1021:23422:fixed:150, 1021:23422:fixed:300, 1021:23422:section:0, 1021:23422:fixed:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 1021:23422:section:0, 1021:23422:fixed:0, 1017:33992:fixed:750, 1017:33992:fixed:600, 1046:34688:section:0

### q100 (easy)

- Pertanyaan: Kalau mau ke Begusarai, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1110:35246:fixed:0, 1110:35246:section:1, 1110:35246:section:4, 1110:35246:section:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 1110:35246:section:0, 1110:35246:fixed:0, 1055:36665:fixed:150, 3247:35240:section:23, 972:34371:section:2

### q102 (easy)

- Pertanyaan: Kalau mau ke Bira, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 4393:37429:fixed:150, 4393:37429:fixed:0, 4393:37429:fixed:300
- Peringkat relevan yang terambil: 2,5
- Hasil teratas: 4393:37429:section:0, 4393:37429:fixed:0, 4393:37429:section:1, 942:34299:section:0, 4393:37429:fixed:150

### q105 (easy)

- Pertanyaan: Kalau mau ke Air terjun, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 945:37260:section:0, 945:37260:fixed:0, 945:37260:fixed:300, 945:37260:fixed:150
- Peringkat relevan yang terambil: 2,3
- Hasil teratas: 945:37260:section:5, 945:37260:fixed:150, 945:37260:fixed:300, 972:34371:section:2, 945:37260:section:4

### q106 (easy)

- Pertanyaan: Kalau mau ke Breaza, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.7500
- Passage relevan: 1178:23547:fixed:0, 1178:23547:section:0, 1178:23547:section:1, 1178:23547:section:3
- Peringkat relevan yang terambil: 1,2,3
- Hasil teratas: 1178:23547:section:0, 1178:23547:fixed:0, 1178:23547:section:1, 1178:23547:section:6, 1120:37250:section:10

### q109 (easy)

- Pertanyaan: Kalau mau ke Ashby, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.7500
- Passage relevan: 1013:23414:fixed:0, 1013:23414:section:2, 1013:23414:section:0, 1013:23414:section:1
- Peringkat relevan yang terambil: 1,2,4
- Hasil teratas: 1013:23414:section:0, 1013:23414:fixed:0, 3965:34533:section:10, 1013:23414:section:1, 1026:27440:fixed:600

### q112 (easy)

- Pertanyaan: Kalau mau ke Bali Utara, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 1047:34692:fixed:0, 1047:34692:section:1, 1047:34692:section:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 1047:34692:section:0, 1047:34692:fixed:0, 1046:34688:section:0, 1042:34663:section:0, 1043:34668:section:3

### q113 (easy)

- Pertanyaan: Kalau mau ke Berlin, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.7500
- Passage relevan: 1136:29414:fixed:0, 1136:29414:fixed:150, 1136:29414:fixed:300, 1136:29414:fixed:450
- Peringkat relevan yang terambil: 1,4,5
- Hasil teratas: 1136:29414:fixed:0, 1136:29414:section:0, 1136:29414:section:1, 1136:29414:fixed:300, 1136:29414:fixed:150

### q114 (easy)

- Pertanyaan: Kalau mau ke Antarktika, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 992:34457:fixed:0, 992:34457:fixed:600, 992:34457:fixed:150, 992:34457:fixed:1350
- Peringkat relevan yang terambil: 4
- Hasil teratas: 992:34457:section:5, 992:34457:fixed:1500, 992:34457:fixed:450, 992:34457:fixed:0, 992:34457:section:0

### q115 (easy)

- Pertanyaan: Kalau mau ke Bangsal, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1081:34868:fixed:0, 1081:34868:section:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1081:34868:fixed:0, 1120:37250:section:10, 4200:35088:fixed:0

### q116 (easy)

- Pertanyaan: Kalau mau ke Afrika Utara, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.3333
- Passage relevan: 937:34293:fixed:0, 937:34293:fixed:150, 937:34293:section:2
- Peringkat relevan yang terambil: 4
- Hasil teratas: 937:34293:section:0, 936:34288:fixed:0, 934:34266:section:1, 937:34293:fixed:0, 936:34288:fixed:150

### q117 (easy)

- Pertanyaan: Kalau mau ke Bosnia Tengah, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 1170:23540:section:0, 1170:23540:fixed:0, 1170:23540:section:1
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 1170:23540:section:0, 1170:23540:fixed:0, 1171:27450:fixed:0, 1171:27450:section:0, 1049:32069:section:0

### q118 (easy)

- Pertanyaan: Kalau mau ke Atraksi budaya, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1026:27440:fixed:0, 1044:34671:fixed:750
- Peringkat relevan yang terambil: 3
- Hasil teratas: 1026:27440:section:0, 1021:23422:section:0, 1026:27440:fixed:0, 4311:36476:section:13

### q120 (easy)

- Pertanyaan: Kalau mau ke Ambarawa, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 971:38834:section:0, 971:38834:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 971:38834:fixed:0, 1009:34523:section:0, 972:34371:section:2, 1038:34636:fixed:900

### q121 (easy)

- Pertanyaan: Kalau mau ke Bintan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1149:31179:fixed:0, 1149:31179:listing:2
- Peringkat relevan yang terambil: 4
- Hasil teratas: 1150:33306:section:0, 1149:31179:section:0, 1150:33306:fixed:0, 1149:31179:fixed:0, 1150:33306:section:3

### q122 (easy)

- Pertanyaan: Kalau mau ke Abomey, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 4343:36912:section:1, 4343:36912:fixed:0, 4343:36912:fixed:150, 4343:36912:section:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 4343:36912:section:0, 4343:36912:fixed:0, 4343:36912:section:5, 4336:37024:section:2, 944:34307:section:0

### q123 (easy)

- Pertanyaan: Kalau mau ke Area Metropolitan Surabaya, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 1005:34503:fixed:150, 1005:34503:fixed:0, 1005:34503:section:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 1005:34503:section:0, 1005:34503:fixed:0, 3958:38823:section:18, 3247:35240:section:23, 1055:36665:fixed:150

### q125 (easy)

- Pertanyaan: Kalau mau ke Antigua Guatemala, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.7500
- Passage relevan: 4377:37239:section:2, 4377:37239:fixed:0, 4377:37239:fixed:150, 4377:37239:section:0
- Peringkat relevan yang terambil: 1,2,3
- Hasil teratas: 4377:37239:section:0, 4377:37239:fixed:0, 4377:37239:section:2, 977:34384:section:2, 4258:35954:fixed:300

### q129 (easy)

- Pertanyaan: Kalau mau ke Addison (Alabama), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 929:34247:section:0, 929:34247:section:15, 929:34247:fixed:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 929:34247:section:0, 929:34247:fixed:0, 917:34211:section:27, 969:34350:section:0, 983:34423:section:0

### q130 (easy)

- Pertanyaan: Kalau mau ke Asia Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.3333
- Passage relevan: 1018:32088:fixed:0, 1018:32088:fixed:150, 1018:32088:section:0
- Peringkat relevan yang terambil: 4
- Hasil teratas: 1018:32088:section:2, 1021:23422:section:0, 1018:32088:section:4, 1018:32088:fixed:0, 975:33038:section:9

### q132 (easy)

- Pertanyaan: Kalau mau ke Bamiyan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1052:34724:fixed:0, 1053:34726:fixed:0
- Peringkat relevan yang terambil: 2
- Hasil teratas: 932:37517:section:4, 1052:34724:fixed:0, 972:34371:section:2, 1055:36665:fixed:150

### q133 (easy)

- Pertanyaan: Kalau mau ke Betlehem, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1141:23515:section:0, 1141:23515:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1141:23515:fixed:0, 1119:37917:section:0, 4187:34649:section:17, 1120:37250:section:10

### q134 (easy)

- Pertanyaan: Kalau mau ke Area Metropolitan Banjarmasin, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 3958:38823:fixed:0, 3958:38823:fixed:300, 3958:38823:fixed:150, 3958:38823:listing:0
- Peringkat relevan yang terambil: 3
- Hasil teratas: 3958:38823:section:0, 1003:34495:section:17, 3958:38823:fixed:0, 1003:34495:section:0, 932:37517:section:4

### q135 (easy)

- Pertanyaan: Kalau mau ke Arab Saudi, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 997:34480:fixed:0, 997:34480:fixed:150, 997:34480:fixed:300, 997:34480:fixed:450
- Peringkat relevan yang terambil: 1,3
- Hasil teratas: 997:34480:fixed:0, 997:34480:section:0, 997:34480:fixed:150, 4349:36998:section:0, 1038:34636:fixed:900

### q136 (easy)

- Pertanyaan: Kalau mau ke Brasil, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 1175:38811:fixed:0, 1175:38811:fixed:300, 1175:38811:fixed:150, 1175:38811:fixed:600
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1175:38811:fixed:0, 1175:38811:section:1, 1175:38811:section:8, 1175:38811:fixed:750, 975:33038:fixed:450

### q137 (easy)

- Pertanyaan: Kalau mau ke Austria, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1031:34605:fixed:0, 1031:34605:section:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1031:34605:fixed:0, 1026:27440:fixed:600, 1055:36665:fixed:150, 1021:23422:section:0

### q138 (easy)

- Pertanyaan: Kalau mau ke Amerika Serikat, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 976:34381:fixed:0, 976:34381:fixed:150, 976:34381:section:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 976:34381:section:0, 976:34381:fixed:0, 975:33038:section:9, 1026:27440:fixed:600, 1139:35603:section:6

### q139 (easy)

- Pertanyaan: Kalau mau ke Adama, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 4259:35955:section:0, 4259:35955:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4259:35955:fixed:0, 980:34404:section:1, 983:34423:section:0, 979:34396:section:2

### q140 (easy)

- Pertanyaan: Kalau mau ke Aomori (prefektur), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 2086:38033:fixed:150, 2086:38033:fixed:0, 2086:38033:section:5, 2086:38033:section:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 2086:38033:section:0, 2086:38033:fixed:0, 2086:38033:section:1, 972:34371:section:2, 947:34313:section:1

### q141 (easy)

- Pertanyaan: Kalau mau ke Batu Karas, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1099:35020:fixed:0, 1099:35020:section:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1099:35020:fixed:0, 3969:35361:section:1, 1083:38185:section:11, 1055:36665:fixed:150

### q143 (easy)

- Pertanyaan: Kalau mau ke Bali Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1044:34671:fixed:300, 1044:34671:fixed:0, 1044:34671:fixed:150, 1044:34671:fixed:450
- Peringkat relevan yang terambil: 2,3
- Hasil teratas: 1044:34671:section:0, 1044:34671:fixed:150, 1044:34671:fixed:0, 1042:34663:fixed:750, 1044:34671:section:15

### q144 (easy)

- Pertanyaan: Kalau mau ke Berjalan di Pegunungan Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1133:23508:fixed:0, 1133:23508:section:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1133:23508:fixed:0, 1005:34503:section:22, 975:33038:section:9, 936:34288:fixed:150

### q145 (easy)

- Pertanyaan: Kalau mau ke Anjou, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 989:23396:fixed:0, 989:23396:section:2
- Peringkat relevan yang terambil: 2
- Hasil teratas: 989:23396:section:0, 989:23396:fixed:0, 944:34307:section:0, 942:34299:section:0, 1021:23422:section:0

### q147 (easy)

- Pertanyaan: Kalau mau ke Alpen Jepang, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 968:23376:section:0, 968:23376:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 968:23376:fixed:0, 954:34326:section:0, 1026:27440:fixed:600, 916:34208:fixed:300

