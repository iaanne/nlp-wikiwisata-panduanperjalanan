# Analisis kesalahan retrieval (menampilkan 5 hasil teratas)

Kegagalan berarti tidak ada passage berlabel relevan di hasil teratas.
ID yang tidak tercatat di qrels dianggap tidak relevan (pooled qrels),
jadi kegagalan di sini bisa juga berarti passage relevan tidak pernah
ikut dinilai anotator.

Total pertanyaan dinilai: 119; gagal total di k=5: 75; sebagian passage relevan terlewat: 40.

## Kegagalan total

### q001 (easy)

- Pertanyaan: Di mana alamat La Gloira di A Coruña?
- recall@5: 0.0000
- Passage relevan: 915:34199:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 915:34199:fixed:450, 915:34199:fixed:0, 915:34199:fixed:150, 1038:34636:fixed:1500, 915:34199:fixed:300

### q003 (easy)

- Pertanyaan: Di mana alamat Bandar Udara Aalborg di Aalborg?
- recall@5: 0.0000
- Passage relevan: 4341:36993:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4341:36993:fixed:0, 1058:34763:fixed:0, 948:34314:fixed:0, 3385:38457:fixed:750, 1095:23479:fixed:0

### q004 (easy)

- Pertanyaan: Jam berapa Amsterdam Airport Schiphol di Aalsmeer buka?
- recall@5: 0.0000
- Passage relevan: 4335:36989:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4335:36989:fixed:450, 4335:36989:fixed:0, 980:34404:fixed:0, 980:34404:fixed:150, 1114:35370:fixed:150

### q006 (easy)

- Pertanyaan: Di mana alamat BBA Bus Aarau di Aarau?
- recall@5: 0.0000
- Passage relevan: 4345:36978:listing:0, 4345:36978:section:5
- Peringkat relevan yang terambil: -
- Hasil teratas: 4345:36978:fixed:150, 4345:36978:fixed:0, 1038:34636:fixed:1500, 3965:34533:fixed:0, 919:34228:fixed:150

### q007 (easy)

- Pertanyaan: Di mana alamat Billund Airport di Aarhus?
- recall@5: 0.0000
- Passage relevan: 4339:36999:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4339:36999:fixed:0, 1038:34636:fixed:1500, 1007:34510:fixed:300, 923:34243:fixed:0, 959:34333:fixed:0

### q008 (easy)

- Pertanyaan: Di mana alamat Bandara Internasional Abadan di Abadan?
- recall@5: 0.0000
- Passage relevan: 4340:36990:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4340:36990:fixed:0, 1007:34510:fixed:300, 1038:34636:fixed:1500, 1007:34510:fixed:0, 1027:34591:fixed:300

### q010 (easy)

- Pertanyaan: Di mana alamat Plaza de Armas Abancay di Abancay?
- recall@5: 0.0000
- Passage relevan: 4336:37024:listing:0, 4336:37024:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 4336:37024:fixed:0, 964:34347:fixed:0, 1038:34636:fixed:1500, 915:34199:fixed:450, 915:34199:fixed:600

### q011 (easy)

- Pertanyaan: Di mana alamat Kapal Pemecah Es Wisata Aurora di Abashiri?
- recall@5: 0.0000
- Passage relevan: 916:34208:listing:0, 916:34208:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 916:34208:fixed:150, 916:34208:fixed:0, 1116:27486:fixed:4050, 1028:34592:fixed:0, 992:34457:fixed:750

### q012 (easy)

- Pertanyaan: Di mana alamat Rumah Burt-Stark di Abbeville (Carolina Selatan)?
- recall@5: 0.0000
- Passage relevan: 3879:34215:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 3879:34215:fixed:0, 917:34211:fixed:300, 917:34211:fixed:150, 1156:23529:fixed:0, 917:34211:fixed:0

### q013 (easy)

- Pertanyaan: Di mana alamat Museum Burung Kota Abiko di Abiko?
- recall@5: 0.0000
- Passage relevan: 4338:36992:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4338:36992:fixed:0, 1143:23517:fixed:0, 1038:34636:fixed:1500, 1027:34591:fixed:300, 1022:34577:fixed:300

### q014 (easy)

- Pertanyaan: Di mana alamat Bandar Udara Regional Abilene di Abilene?
- recall@5: 0.0000
- Passage relevan: 4333:37221:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4333:37221:fixed:0, 1058:34763:fixed:0, 1116:27486:fixed:3000, 948:34314:fixed:0, 3385:38457:fixed:750

### q015 (easy)

- Pertanyaan: Di mana alamat Danau Jabi di Abuja?
- recall@5: 0.0000
- Passage relevan: 919:34228:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 919:34228:fixed:150, 919:34228:fixed:0, 1038:34636:fixed:1500, 919:34228:fixed:300, 1027:34591:fixed:300

### q017 (easy)

- Pertanyaan: Di mana alamat Terminal de Buses de Occidente yang menjadi titik transit menuju Acajutla?
- recall@5: 0.0000
- Passage relevan: 4344:36986:listing:0, 4344:36986:fixed:150
- Peringkat relevan yang terambil: 9
- Hasil teratas: 4344:36986:fixed:0, 915:34199:fixed:450, 915:34199:fixed:600, 4348:37000:fixed:0, 923:34243:fixed:0

### q018 (easy)

- Pertanyaan: Di mana alamat Accrington railway station di Accrington?
- recall@5: 0.0000
- Passage relevan: 4342:36983:listing:6, 4342:36983:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 4342:36983:fixed:0, 1038:34636:fixed:1500, 4128:34613:fixed:600, 919:34228:fixed:150, 923:34243:fixed:0

### q019 (easy)

- Pertanyaan: Jam berapa Alsahareej di Aden buka?
- recall@5: 0.0000
- Passage relevan: 4332:36995:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 4332:36995:fixed:0, 4332:36995:fixed:150, 1107:35243:fixed:450, 1107:35243:fixed:300, 940:26292:fixed:450

### q020 (easy)

- Pertanyaan: Di mana alamat Adrian Lion's Club Farm and Ranch Museum di Adrian (Texas)?
- recall@5: 0.0000
- Passage relevan: 3881:34248:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 3881:34248:fixed:0, 4333:37221:fixed:0, 965:34348:fixed:0, 961:23370:fixed:0, 934:34266:fixed:4500

### q021 (easy)

- Pertanyaan: Di mana alamat Australia di Afrika Selatan?
- recall@5: 0.0000
- Passage relevan: 934:34266:listing:32
- Peringkat relevan yang terambil: -
- Hasil teratas: 1134:28046:fixed:300, 936:34288:fixed:150, 936:34288:fixed:0, 934:34266:fixed:0, 935:34268:fixed:0

### q022 (easy)

- Pertanyaan: Di mana alamat Museum Kebudayaan dan Kemajuan Asmat di Agats?
- recall@5: 0.0000
- Passage relevan: 4315:36616:listing:1, 4315:36616:listing:23
- Peringkat relevan yang terambil: -
- Hasil teratas: 4315:36616:fixed:150, 4315:36616:fixed:0, 1022:34577:fixed:150, 1022:34577:fixed:450, 1022:34577:fixed:0

### q025 (easy)

- Pertanyaan: Di mana alamat Pearlridge Center di Aiea?
- recall@5: 0.0000
- Passage relevan: 944:34307:listing:3
- Peringkat relevan yang terambil: -
- Hasil teratas: 944:34307:fixed:0, 1038:34636:fixed:1500, 1094:34982:fixed:0, 934:34266:fixed:2700, 1145:26017:fixed:300

### q028 (easy)

- Pertanyaan: Di mana alamat Pantai Jemeluk di Amed?
- recall@5: 0.0000
- Passage relevan: 972:34371:listing:3, 972:34371:listing:0, 972:34371:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 972:34371:fixed:0, 1046:34688:fixed:0, 1042:34663:fixed:1200, 1038:34636:fixed:1500, 1042:34663:fixed:300

### q032 (easy)

- Pertanyaan: Di mana alamat Avant House di Andalusia (Alabama)?
- recall@5: 0.0000
- Passage relevan: 983:34423:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 983:34423:fixed:0, 969:34350:fixed:0, 967:34349:fixed:0, 982:34419:fixed:0, 951:34322:fixed:0

### q033 (easy)

- Pertanyaan: Di mana alamat Nije-Brink di Ansen?
- recall@5: 0.0000
- Passage relevan: 991:34449:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 991:34449:fixed:0, 1038:34636:fixed:1500, 1145:26017:fixed:300, 1053:34726:fixed:1650, 1145:26017:fixed:150

### q036 (easy)

- Pertanyaan: Di mana alamat Patung Tangan di Asmat?
- recall@5: 0.0000
- Passage relevan: 1022:34577:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 1060:38827:fixed:3000, 1022:34577:fixed:0, 1022:34577:fixed:150, 1022:34577:fixed:300, 1145:26017:fixed:300

### q039 (easy)

- Pertanyaan: Di mana alamat Aurora Inn di Aurora (Missouri)?
- recall@5: 0.0000
- Passage relevan: 1028:34592:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1028:34592:fixed:0, 992:34457:fixed:750, 984:4524:fixed:0, 965:34348:fixed:0, 3373:27226:fixed:0

### q041 (easy)

- Pertanyaan: Di mana alamat Kedaton Kesultanan Bacan di Bacan?
- recall@5: 0.0000
- Passage relevan: 4413:38086:listing:0, 4413:38086:listing:16
- Peringkat relevan yang terambil: -
- Hasil teratas: 4413:38086:fixed:0, 4413:38086:fixed:150, 4413:38086:fixed:300, 4413:38086:fixed:450, 1038:34636:fixed:1500

### q043 (easy)

- Pertanyaan: Di mana alamat Hotel Lading di Banda Aceh?
- recall@5: 0.0000
- Passage relevan: 1053:34726:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 924:34244:fixed:1350, 1053:34726:fixed:1650, 1053:34726:fixed:1200, 1053:34726:fixed:0, 924:34244:fixed:900

### q045 (easy)

- Pertanyaan: Di mana alamat Masjid Raya Al Bakrie Lampung di Bandar Lampung?
- recall@5: 0.0000
- Passage relevan: 1054:35945:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 1054:35945:fixed:0, 1054:35945:fixed:150, 3535:30260:fixed:450, 1087:37083:fixed:300, 1123:23501:fixed:150

### q046 (multi_hop)

- Pertanyaan: Kalau mau ke Dinas Kebudayaan dan Pariwisata Kota Bandung di Bandung, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 1060:38827:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1060:38827:fixed:450, 1060:38827:fixed:2550, 1060:38827:fixed:2100, 1060:38827:fixed:4500, 1060:38827:fixed:5250

### q050 (multi_hop)

- Pertanyaan: Kalau mau ke Harmoni One Hotel di Batam Centre, di mana alamatnya dan berapa biayanya?
- recall@5: 0.0000
- Passage relevan: 1094:34982:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1093:36673:fixed:0, 4063:38825:fixed:300, 1077:34835:fixed:150, 1055:36665:fixed:0, 1093:36673:fixed:150

### q051 (multi_hop)

- Pertanyaan: Kalau mau ke Beach Safari di Batang, di mana alamatnya dan berapa biayanya?
- recall@5: 0.0000
- Passage relevan: 4008:33477:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 4063:38825:fixed:300, 1077:34835:fixed:150, 4008:33477:fixed:0, 4008:33477:fixed:150, 4008:33477:fixed:450

### q053 (multi_hop)

- Pertanyaan: Kalau mau ke Pantai Lakeba di Bau-Bau, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 1104:38983:listing:1, 1104:38983:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 3385:38457:fixed:900, 1077:34835:fixed:0, 957:34332:fixed:0, 1077:34835:fixed:150, 1104:38983:fixed:150

### q054 (multi_hop)

- Pertanyaan: Kalau mau ke Bali Botanical Gardens di Bedugul, jam berapa bukanya dan berapa biayanya?
- recall@5: 0.0000
- Passage relevan: 1107:35243:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1107:35243:fixed:150, 1107:35243:fixed:300, 1107:35243:fixed:0, 940:26292:fixed:450, 1077:34835:fixed:150

### q055 (multi_hop)

- Pertanyaan: Kalau mau ke Situ Rawa Gede di Bekasi, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 1113:38837:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 1113:38837:fixed:300, 1113:38837:fixed:900, 1113:38837:fixed:750, 1060:38827:fixed:5250, 1077:34835:fixed:150

### q057 (multi_hop)

- Pertanyaan: Kalau mau ke Bakso Arema Rizki di Bengkulu, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 1122:35490:listing:5
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 1090:34913:fixed:150, 3918:31272:fixed:450, 1077:34835:fixed:0, 4063:38825:fixed:300

### q058 (multi_hop)

- Pertanyaan: Kalau mau ke Finlandia di Bern, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 1140:32093:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1140:32093:fixed:0, 1077:34835:fixed:150, 1090:34913:fixed:150, 1008:34522:fixed:0, 1077:34835:fixed:0

### q060 (multi_hop)

- Pertanyaan: Kalau mau ke Lapangan Merdeka Binjai di Binjai, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 3970:35548:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 3970:35548:fixed:0, 3970:35548:fixed:300, 3970:35548:fixed:150, 3970:35548:fixed:450, 3606:34635:fixed:0

### q062 (multi_hop)

- Pertanyaan: Kalau mau ke Bogor Tourist Information Centre di Bogor, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 1157:37574:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1157:37574:fixed:450, 1157:37574:fixed:150, 1157:37574:fixed:0, 1060:38827:fixed:5250, 1158:35993:fixed:0

### q063 (multi_hop)

- Pertanyaan: Kalau mau ke Pantai Bungin di Bolaang Mongondow, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.0000
- Passage relevan: 4467:38763:listing:0, 4467:38763:listing:3, 4467:38763:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 4467:38763:fixed:300, 4467:38763:fixed:0, 4467:38763:fixed:150, 4467:38763:fixed:450, 1077:34835:fixed:0

### q065 (multi_hop)

- Pertanyaan: Kalau mau ke Lotus 1 Guest House di Borobudur, di mana alamatnya dan berapa biayanya?
- recall@5: 0.0000
- Passage relevan: 1169:33600:listing:7, 1169:33600:listing:8
- Peringkat relevan yang terambil: -
- Hasil teratas: 934:34266:fixed:8400, 4063:38825:fixed:300, 934:34266:fixed:8550, 1077:34835:fixed:150, 4063:38825:fixed:450

### q066 (multi_hop)

- Pertanyaan: Kalau mau ke Patrie's Raspberries di Bowdon, jam berapa bukanya dan berapa biayanya?
- recall@5: 0.0000
- Passage relevan: 1173:23543:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 940:26292:fixed:450, 1173:23543:fixed:0, 1077:34835:fixed:150, 4063:38825:fixed:300, 4063:38825:fixed:450

### q067 (no_evidence)

- Pertanyaan: Kalau saya ke Yogyakarta akhir tahun ini, ada info wisata yang berubah belakangan ini?
- recall@5: 0.0000
- Passage relevan: 2728:38824:fixed:150, 2728:38824:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 1169:33600:fixed:300, 4377:37239:fixed:0, 1169:33600:fixed:450, 1058:34763:fixed:0

### q069 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bangli akhir November 2026, di mana alamat danau batur di bangli?
- recall@5: 0.0000
- Passage relevan: 3832:34853:listing:0, 3832:34853:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 3832:34853:fixed:150, 3832:34853:fixed:300, 3832:34853:fixed:450, 3832:34853:fixed:0, 1045:34682:fixed:0

### q071 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banjarbaru akhir November 2026, di mana alamat museum lambung mangkurat di banjarbaru?
- recall@5: 0.0000
- Passage relevan: 1083:38185:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1083:38185:fixed:0, 1084:38020:fixed:300, 3958:38823:fixed:0, 981:34405:fixed:0, 1083:38185:fixed:150

### q072 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banjarmasin akhir November 2026, di mana alamat polresta banjarmasin di banjarmasin?
- recall@5: 0.0000
- Passage relevan: 1084:38020:listing:1
- Peringkat relevan yang terambil: -
- Hasil teratas: 1084:38020:fixed:0, 3959:34933:fixed:300, 3889:34659:fixed:0, 3958:38823:fixed:0, 1003:34495:fixed:150

### q073 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banjarnegara akhir November 2026, di mana alamat terminal banjarnegara di banjarnegara?
- recall@5: 0.0000
- Passage relevan: 1085:34886:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1085:34886:fixed:0, 4112:35120:fixed:900, 1085:34886:fixed:150, 1089:34912:fixed:150, 4112:35120:fixed:750

### q074 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banská Bystrica akhir November 2026, di mana alamat balai kota di banská bystrica?
- recall@5: 0.0000
- Passage relevan: 1086:34890:listing:4, 1086:34890:listing:24
- Peringkat relevan yang terambil: -
- Hasil teratas: 1086:34890:fixed:0, 1086:34890:fixed:450, 1086:34890:fixed:300, 1086:34890:fixed:150, 1086:34890:fixed:600

### q075 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bantul akhir November 2026, di mana alamat bale banjar sangkring di bantul?
- recall@5: 0.0000
- Passage relevan: 1088:34909:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 1088:34909:fixed:0, 4459:38520:fixed:450, 1082:34871:fixed:0, 1006:34504:fixed:0, 1038:34636:fixed:1500

### q076 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banyuasin akhir November 2026, di mana alamat taman asih sidomulyo di banyuasin?
- recall@5: 0.0000
- Passage relevan: 3918:31272:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 3918:31272:fixed:0, 3918:31272:fixed:900, 3918:31272:fixed:150, 3918:31272:fixed:600, 3918:31272:fixed:750

### q077 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banyumas akhir November 2026, jam berapa museum wayang sendang mas di banyumas buka?
- recall@5: 0.0000
- Passage relevan: 1089:34912:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 1089:34912:fixed:0, 1089:34912:fixed:150, 4112:35120:fixed:0, 4112:35120:fixed:150, 4112:35120:fixed:600

### q078 (temporal_conflict)

- Pertanyaan: Kalau saya ke Banyuwangi akhir November 2026, di mana alamat dinas kebudayaan dan pariwisata pemerintah banyuwangi di banyuwangi?
- recall@5: 0.0000
- Passage relevan: 1090:34913:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1090:34913:fixed:150, 1090:34913:fixed:0, 1090:34913:fixed:300, 1090:34913:fixed:450, 1090:34913:fixed:750

### q080 (temporal_conflict)

- Pertanyaan: Kalau saya ke Barito Utara akhir November 2026, di mana alamat pasar tradisional ipu di barito utara?
- recall@5: 0.0000
- Passage relevan: 4031:34955:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 3959:34933:fixed:150, 3959:34933:fixed:0, 4031:34955:fixed:0, 3958:38823:fixed:0, 1084:38020:fixed:0

### q083 (temporal_conflict)

- Pertanyaan: Kalau saya ke Batusangkar akhir November 2026, jam berapa istano basa pagaruyung di batusangkar buka?
- recall@5: 0.0000
- Passage relevan: 1103:35238:listing:5
- Peringkat relevan yang terambil: -
- Hasil teratas: 1103:35238:fixed:150, 1103:35238:fixed:300, 1103:35238:fixed:0, 1107:35243:fixed:450, 1107:35243:fixed:300

### q084 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bawean akhir November 2026, di mana alamat pelabuhan feri gresik (feri ekspres) di bawean?
- recall@5: 0.0000
- Passage relevan: 3247:35240:listing:2, 3247:35240:listing:4
- Peringkat relevan yang terambil: -
- Hasil teratas: 3247:35240:fixed:150, 3247:35240:fixed:300, 3247:35240:fixed:450, 1005:34503:fixed:150, 3247:35240:fixed:0

### q087 (temporal_conflict)

- Pertanyaan: Kalau saya ke Beppu akhir November 2026, berapa harga masuk ogawa di beppu?
- recall@5: 0.0000
- Passage relevan: 1128:23506:listing:2
- Peringkat relevan yang terambil: -
- Hasil teratas: 1128:23506:fixed:0, 1148:23521:fixed:150, 4459:38520:fixed:450, 1077:34835:fixed:150, 940:26292:fixed:450

### q089 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bernalillo akhir November 2026, di mana alamat silva's saloon di bernalillo?
- recall@5: 0.0000
- Passage relevan: 963:34336:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 963:34336:fixed:0, 1060:38827:fixed:4500, 1006:34504:fixed:0, 1038:34636:fixed:1500, 957:34332:fixed:300

### q095 (no_evidence)

- Pertanyaan: Berapa harga masuk Budget Inn Motel di Bourbon?
- recall@5: 0.0000
- Passage relevan: 3373:27226:listing:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 3373:27226:fixed:0, 940:26292:fixed:450, 965:34348:fixed:0, 1060:38827:fixed:4650, 917:34211:fixed:300

### q099 (easy)

- Pertanyaan: Kalau mau ke Asia Timur, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1021:23422:fixed:150, 1021:23422:fixed:300, 1021:23422:section:0, 1021:23422:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 1077:34835:fixed:0, 958:27277:fixed:600, 1148:23521:fixed:0, 958:27277:fixed:750

### q100 (easy)

- Pertanyaan: Kalau mau ke Begusarai, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1110:35246:fixed:0, 1110:35246:section:1, 1110:35246:section:4, 1110:35246:section:0
- Peringkat relevan yang terambil: 7
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 1169:33600:fixed:2100

### q111 (easy)

- Pertanyaan: Kalau mau ke Afghanistan Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4385:37255:fixed:0, 4385:37255:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 932:37517:fixed:0

### q112 (easy)

- Pertanyaan: Kalau mau ke Bali Utara, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1047:34692:fixed:0, 1047:34692:section:1, 1047:34692:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 1077:34835:fixed:0, 958:27277:fixed:600, 1148:23521:fixed:0, 1060:38827:fixed:3750

### q118 (easy)

- Pertanyaan: Kalau mau ke Atraksi budaya, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1026:27440:fixed:0, 1044:34671:fixed:750
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 1169:33600:fixed:2100

### q119 (easy)

- Pertanyaan: Kalau mau ke Belanda Barat, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1115:35584:fixed:0, 1115:35584:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1060:38827:fixed:150, 1060:38827:fixed:3750

### q120 (easy)

- Pertanyaan: Kalau mau ke Ambarawa, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 971:38834:section:0, 971:38834:fixed:0
- Peringkat relevan yang terambil: 10
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 4104:35925:fixed:150, 1148:23521:fixed:0

### q126 (easy)

- Pertanyaan: Kalau mau ke Banlung, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4233:35869:fixed:0, 4233:35869:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 1169:33600:fixed:2100

### q127 (easy)

- Pertanyaan: Kalau mau ke Anderson, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 984:4524:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 984:4524:fixed:0, 1077:34835:fixed:0, 1148:23521:fixed:0

### q130 (easy)

- Pertanyaan: Kalau mau ke Asia Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1018:32088:fixed:0, 1018:32088:fixed:150, 1018:32088:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 1148:23521:fixed:0, 958:27277:fixed:600, 958:27277:fixed:750, 1077:34835:fixed:0

### q131 (easy)

- Pertanyaan: Kalau mau ke Batu Pahat, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4212:35317:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 4212:35317:fixed:0, 1077:34835:fixed:0, 1083:38185:fixed:150, 958:27277:fixed:600

### q133 (easy)

- Pertanyaan: Kalau mau ke Betlehem, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1141:23515:section:0, 1141:23515:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 1169:33600:fixed:2100

### q134 (easy)

- Pertanyaan: Kalau mau ke Area Metropolitan Banjarmasin, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 3958:38823:fixed:0, 3958:38823:fixed:300, 3958:38823:fixed:150, 3958:38823:listing:0
- Peringkat relevan yang terambil: 6,8
- Hasil teratas: 1077:34835:fixed:150, 1003:34495:fixed:150, 1077:34835:fixed:0, 958:27277:fixed:600, 1060:38827:fixed:3750

### q136 (easy)

- Pertanyaan: Kalau mau ke Brasil, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1175:38811:fixed:0, 1175:38811:fixed:300, 1175:38811:fixed:150, 1175:38811:fixed:600
- Peringkat relevan yang terambil: 10
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1175:38811:fixed:750, 1148:23521:fixed:0

### q137 (easy)

- Pertanyaan: Kalau mau ke Austria, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1031:34605:fixed:0, 1031:34605:section:0
- Peringkat relevan yang terambil: 6
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 1169:33600:fixed:2100

### q138 (easy)

- Pertanyaan: Kalau mau ke Amerika Serikat, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 976:34381:fixed:0, 976:34381:fixed:150, 976:34381:section:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 958:27277:fixed:750, 1077:34835:fixed:150, 958:27277:fixed:600, 1148:23521:fixed:0, 1077:34835:fixed:0

### q139 (easy)

- Pertanyaan: Kalau mau ke Adama, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 4259:35955:section:0, 4259:35955:fixed:0
- Peringkat relevan yang terambil: 6
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 1169:33600:fixed:2100

### q142 (easy)

- Pertanyaan: Kalau mau ke Albertville (Alabama), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 955:34327:section:5, 955:34327:fixed:0
- Peringkat relevan yang terambil: -
- Hasil teratas: 948:34314:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 959:34333:fixed:0

### q143 (easy)

- Pertanyaan: Kalau mau ke Bali Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.0000
- Passage relevan: 1044:34671:fixed:300, 1044:34671:fixed:0, 1044:34671:fixed:150, 1044:34671:fixed:450
- Peringkat relevan yang terambil: -
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0, 1060:38827:fixed:3750

## Passage relevan terlewat sebagian

### q002 (easy)

- Pertanyaan: Di mana alamat Maastricht Aachen Airport di Aachen?
- recall@5: 0.5000
- Passage relevan: 4334:36969:listing:0, 4334:36969:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4334:36969:fixed:0, 4334:36969:fixed:150, 4334:36969:fixed:900, 4334:36969:fixed:750, 4334:36969:fixed:1500

### q009 (easy)

- Pertanyaan: Di mana alamat Abadeh di Abadeh?
- recall@5: 0.5000
- Passage relevan: 4347:36997:listing:1, 4347:36997:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4347:36997:fixed:0, 4347:36997:fixed:150, 4347:36997:fixed:300, 1038:34636:fixed:1500, 1145:26017:fixed:300

### q016 (easy)

- Pertanyaan: Jam berapa Bandara Internasional Sohag (HMB) di Abydos buka?
- recall@5: 0.5000
- Passage relevan: 4337:36982:listing:0, 4337:36982:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4337:36982:fixed:0, 4347:36997:fixed:300, 1169:33600:fixed:900, 1107:35243:fixed:450, 1107:35243:fixed:300

### q023 (easy)

- Pertanyaan: Di mana alamat Madam Julie Restaurant di Ahiara?
- recall@5: 0.5000
- Passage relevan: 942:34299:listing:0, 942:34299:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 942:34299:fixed:0, 1038:34636:fixed:1500, 1053:34726:fixed:1650, 944:34307:fixed:0, 1150:33306:fixed:150

### q026 (easy)

- Pertanyaan: Di mana alamat Castillo de Santa Barbara di Alicante?
- recall@5: 0.5000
- Passage relevan: 964:34347:listing:0, 964:34347:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 964:34347:fixed:0, 915:34199:fixed:450, 3511:28216:fixed:0, 1175:38811:fixed:450, 1038:34636:fixed:1500

### q030 (easy)

- Pertanyaan: Di mana alamat Taman Ujung di Amlapura?
- recall@5: 0.5000
- Passage relevan: 3836:34392:listing:2, 3836:34392:fixed:150
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3836:34392:fixed:150, 3836:34392:fixed:0, 3836:34392:fixed:300, 1038:34636:fixed:1500, 994:38769:fixed:150

### q034 (easy)

- Pertanyaan: Di mana alamat KA Putri Deli di Asahan?
- recall@5: 0.5000
- Passage relevan: 3965:34533:listing:0, 3965:34533:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3965:34533:fixed:0, 4104:35925:fixed:150, 1038:34636:fixed:1500, 919:34228:fixed:150, 1056:25460:fixed:0

### q035 (easy)

- Pertanyaan: Di mana alamat Pusat informasi turis di Asahikawa?
- recall@5: 0.5000
- Passage relevan: 1011:34536:listing:0, 1011:34536:fixed:150
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1011:34536:fixed:150, 1011:34536:fixed:0, 1146:29979:fixed:0, 1038:34636:fixed:1500, 1060:38827:fixed:4500

### q042 (easy)

- Pertanyaan: Di mana alamat Bandar Udara Turelelo Soa di Bajawa?
- recall@5: 0.5000
- Passage relevan: 3936:37049:fixed:0, 3936:37049:listing:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3936:37049:fixed:0, 1058:34763:fixed:0, 948:34314:fixed:0, 3385:38457:fixed:750, 1095:23479:fixed:0

### q049 (multi_hop)

- Pertanyaan: Kalau mau ke Pasar Plaza Beringin Buntok di Barito Selatan, di mana alamatnya dan jam berapa bukanya?
- recall@5: 0.3333
- Passage relevan: 3729:34944:listing:0, 3729:34944:section:0, 3729:34944:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3729:34944:fixed:0, 3959:34933:fixed:0, 3959:34933:fixed:150, 1077:34835:fixed:150, 3958:38823:fixed:0

### q086 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bengkalis akhir November 2026, di mana alamat pantai pasir panjang rupat utara di bengkalis?
- recall@5: 0.3333
- Passage relevan: 3989:35435:listing:0, 3989:35435:fixed:0, 3989:35435:listing:1
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3989:35435:fixed:0, 3989:35435:fixed:150, 1077:34835:fixed:0, 1123:23501:fixed:150, 1006:34504:fixed:0

### q090 (temporal_conflict)

- Pertanyaan: Kalau saya ke Bima akhir November 2026, di mana alamat bandar udara sultan muhammad salahudin di bima?
- recall@5: 0.5000
- Passage relevan: 3800:31365:fixed:0, 3800:31365:listing:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 3800:31365:fixed:0, 3800:31365:fixed:150, 4459:38520:fixed:300, 1053:34726:fixed:0, 3385:38457:fixed:750

### q101 (easy)

- Pertanyaan: Kalau mau ke Aljazair, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 966:34334:fixed:0, 966:34334:section:0, 966:34334:section:1, 966:34334:fixed:150
- Peringkat relevan yang terambil: 1,5
- Hasil teratas: 966:34334:fixed:150, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 966:34334:fixed:0

### q102 (easy)

- Pertanyaan: Kalau mau ke Bira, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 4393:37429:fixed:150, 4393:37429:fixed:0, 4393:37429:fixed:300
- Peringkat relevan yang terambil: 4,5
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 4393:37429:fixed:0, 4393:37429:fixed:150

### q103 (easy)

- Pertanyaan: Kalau mau ke Bandar Seri Begawan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1055:36665:section:0, 1055:36665:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1055:36665:fixed:0, 1072:34794:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0

### q105 (easy)

- Pertanyaan: Kalau mau ke Air terjun, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 945:37260:section:0, 945:37260:fixed:0, 945:37260:fixed:300, 945:37260:fixed:150
- Peringkat relevan yang terambil: 3,10
- Hasil teratas: 1077:34835:fixed:0, 1077:34835:fixed:150, 945:37260:fixed:150, 958:27277:fixed:600, 992:34457:fixed:1350

### q106 (easy)

- Pertanyaan: Kalau mau ke Breaza, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 1178:23547:fixed:0, 1178:23547:section:0, 1178:23547:section:1, 1178:23547:section:3
- Peringkat relevan yang terambil: 3
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1178:23547:fixed:0, 1077:34835:fixed:0, 1148:23521:fixed:0

### q107 (easy)

- Pertanyaan: Kalau mau ke Bengkulu (provinsi), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 1123:23501:fixed:150, 1123:23501:fixed:300, 1123:23501:fixed:0, 1123:23501:fixed:1200
- Peringkat relevan yang terambil: 4,6
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1123:23501:fixed:1200, 1122:35490:fixed:0

### q109 (easy)

- Pertanyaan: Kalau mau ke Ashby, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 1013:23414:fixed:0, 1013:23414:section:2, 1013:23414:section:0, 1013:23414:section:1
- Peringkat relevan yang terambil: 1
- Hasil teratas: 1013:23414:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0

### q113 (easy)

- Pertanyaan: Kalau mau ke Berlin, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1136:29414:fixed:0, 1136:29414:fixed:150, 1136:29414:fixed:300, 1136:29414:fixed:450
- Peringkat relevan yang terambil: 4,5,8
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1136:29414:fixed:300, 1136:29414:fixed:450

### q114 (easy)

- Pertanyaan: Kalau mau ke Antarktika, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.7500
- Passage relevan: 992:34457:fixed:0, 992:34457:fixed:600, 992:34457:fixed:150, 992:34457:fixed:1350
- Peringkat relevan yang terambil: 1,2,4,7
- Hasil teratas: 992:34457:fixed:0, 992:34457:fixed:150, 1077:34835:fixed:150, 992:34457:fixed:1350, 958:27277:fixed:600

### q115 (easy)

- Pertanyaan: Kalau mau ke Bangsal, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1081:34868:fixed:0, 1081:34868:section:0
- Peringkat relevan yang terambil: 4
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1081:34868:fixed:0, 1148:23521:fixed:0

### q116 (easy)

- Pertanyaan: Kalau mau ke Afrika Utara, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.3333
- Passage relevan: 937:34293:fixed:0, 937:34293:fixed:150, 937:34293:section:2
- Peringkat relevan yang terambil: 4
- Hasil teratas: 1077:34835:fixed:150, 1077:34835:fixed:0, 958:27277:fixed:600, 937:34293:fixed:0, 1148:23521:fixed:0

### q117 (easy)

- Pertanyaan: Kalau mau ke Bosnia Tengah, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.3333
- Passage relevan: 1170:23540:section:0, 1170:23540:fixed:0, 1170:23540:section:1
- Peringkat relevan yang terambil: 3
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1170:23540:fixed:0, 1077:34835:fixed:0, 1148:23521:fixed:0

### q121 (easy)

- Pertanyaan: Kalau mau ke Bintan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1149:31179:fixed:0, 1149:31179:listing:2
- Peringkat relevan yang terambil: 5
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1150:33306:fixed:0, 1077:34835:fixed:0, 1149:31179:fixed:0

### q122 (easy)

- Pertanyaan: Kalau mau ke Abomey, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 4343:36912:section:1, 4343:36912:fixed:0, 4343:36912:fixed:150, 4343:36912:section:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4343:36912:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0

### q123 (easy)

- Pertanyaan: Kalau mau ke Area Metropolitan Surabaya, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 1005:34503:fixed:150, 1005:34503:fixed:0, 1005:34503:section:0
- Peringkat relevan yang terambil: 4,5
- Hasil teratas: 1077:34835:fixed:150, 1077:34835:fixed:0, 958:27277:fixed:600, 1005:34503:fixed:0, 1005:34503:fixed:150

### q124 (easy)

- Pertanyaan: Kalau mau ke Al Khor, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.6667
- Passage relevan: 950:34316:fixed:0, 950:34316:fixed:150, 950:34316:section:0
- Peringkat relevan yang terambil: 1,2
- Hasil teratas: 950:34316:fixed:0, 950:34316:fixed:150, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0

### q125 (easy)

- Pertanyaan: Kalau mau ke Antigua Guatemala, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 4377:37239:section:2, 4377:37239:fixed:0, 4377:37239:fixed:150, 4377:37239:section:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4377:37239:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 977:34384:fixed:0

### q129 (easy)

- Pertanyaan: Kalau mau ke Addison (Alabama), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.3333
- Passage relevan: 929:34247:section:0, 929:34247:section:15, 929:34247:fixed:0
- Peringkat relevan yang terambil: 2
- Hasil teratas: 927:34245:fixed:0, 929:34247:fixed:0, 948:34314:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600

### q132 (easy)

- Pertanyaan: Kalau mau ke Bamiyan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1052:34724:fixed:0, 1053:34726:fixed:0
- Peringkat relevan yang terambil: 3
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1052:34724:fixed:0, 1077:34835:fixed:0, 1148:23521:fixed:0

### q135 (easy)

- Pertanyaan: Kalau mau ke Arab Saudi, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 997:34480:fixed:0, 997:34480:fixed:150, 997:34480:fixed:300, 997:34480:fixed:450
- Peringkat relevan yang terambil: 1,3,8,10
- Hasil teratas: 997:34480:fixed:0, 1077:34835:fixed:150, 997:34480:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0

### q140 (easy)

- Pertanyaan: Kalau mau ke Aomori (prefektur), apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 2086:38033:fixed:150, 2086:38033:fixed:0, 2086:38033:section:5, 2086:38033:section:0
- Peringkat relevan yang terambil: 1,4
- Hasil teratas: 2086:38033:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 2086:38033:fixed:150, 1077:34835:fixed:0

### q141 (easy)

- Pertanyaan: Kalau mau ke Batu Karas, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1099:35020:fixed:0, 1099:35020:section:0
- Peringkat relevan yang terambil: 4
- Hasil teratas: 1077:34835:fixed:150, 1077:34835:fixed:0, 1083:38185:fixed:150, 1099:35020:fixed:0, 958:27277:fixed:600

### q144 (easy)

- Pertanyaan: Kalau mau ke Berjalan di Pegunungan Selatan, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1133:23508:fixed:0, 1133:23508:section:0
- Peringkat relevan yang terambil: 5
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 992:34457:fixed:0, 1077:34835:fixed:0, 1133:23508:fixed:0

### q145 (easy)

- Pertanyaan: Kalau mau ke Anjou, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 989:23396:fixed:0, 989:23396:section:2
- Peringkat relevan yang terambil: 4
- Hasil teratas: 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 989:23396:fixed:0, 1148:23521:fixed:0

### q147 (easy)

- Pertanyaan: Kalau mau ke Alpen Jepang, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 968:23376:section:0, 968:23376:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 968:23376:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 958:27277:fixed:750

### q148 (easy)

- Pertanyaan: Kalau mau ke Bandar Udara Internasional Ngurah Rai, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 1057:34759:fixed:0, 1057:34759:section:0
- Peringkat relevan yang terambil: 2
- Hasil teratas: 1042:34663:fixed:0, 1057:34759:fixed:0, 3832:34853:fixed:0, 972:34371:fixed:0, 1042:34663:fixed:150

### q149 (easy)

- Pertanyaan: Kalau mau ke Anlong Veng, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.5000
- Passage relevan: 4251:35901:section:0, 4251:35901:fixed:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 4251:35901:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0

### q150 (easy)

- Pertanyaan: Kalau mau ke Akita, apa yang perlu saya tahu tentang tempat itu?
- recall@5: 0.2500
- Passage relevan: 947:34313:fixed:0, 947:34313:section:3, 947:34313:section:1, 947:34313:section:0
- Peringkat relevan yang terambil: 1
- Hasil teratas: 947:34313:fixed:0, 1077:34835:fixed:150, 958:27277:fixed:600, 1077:34835:fixed:0, 1148:23521:fixed:0

