# Tinjauan enam pertanyaan dev tanpa label 2

Keputusan diambil dengan suara terbanyak empat penilai. Hasilnya tidak
mengubah qrels: tidak ada passage yang mencapai label 2, dan dua baris
seri 2-2 mempertahankan label lebih tinggi. Rincian di bawah.

## Keputusan: suara terbanyak empat penilai

Aturan: label dengan suara terbanyak dipakai apa adanya. Pada seri 2-2, label
yang lebih tinggi dipertahankan agar bukti tidak hilang, dan barisnya ditandai.

| Pertanyaan | Chunk | Suara | Hasil | Qrels |
|---|---|---|---|---|
| q038 | `3506:34580:fixed:0` | nad=1, elias=0, ian=2, jim=1 | 1 (2/4) | 1 |
| q038 | `3506:34580:fixed:150` | nad=1, elias=0, ian=1, jim=1 | 1 (3/4) | 1 |
| q038 | `3511:28216:fixed:0` | nad=0, elias=1, ian=0, jim=1 | 1 (seri, label tinggi) | 1 |
| q048 | `3969:35361:fixed:0` | nad=0, elias=1, ian=0, jim=0 | 0 (3/4) | 0 |
| q048 | `4392:37295:fixed:0` | nad=1, elias=0, ian=1, jim=0 | 1 (seri, label tinggi) | 1 |
| q048 | `4394:37383:fixed:0` | nad=0, elias=0, ian=1, jim=0 | 0 (3/4) | 0 |
| q088 | `1129:37011:fixed:0` | nad=1, elias=2, ian=1, jim=1 | 1 (3/4) | 1 |
| q088 | `1129:37011:fixed:150` | nad=1, elias=0, ian=1, jim=0 | 1 (seri, label tinggi) | 1 |
| q092 | `3831:32809:fixed:0` | nad=1, elias=0, ian=1, jim=1 | 1 (3/4) | 1 |
| q093 | `1035:38713:fixed:150` | nad=1, elias=0, ian=2, jim=0 | 0 (2/4) | 0 |
| q093 | `1160:35388:fixed:0` | nad=0, elias=0, ian=0, jim=1 | 0 (3/4) | 0 |
| q097 | `4026:32608:fixed:0` | nad=1, elias=0, ian=0, jim=0 | 0 (3/4) | 0 |

Label yang berubah dari qrels sekarang: **0**.



## q038 (multi_hop, answerable=True)

Pertanyaan: Aku mau keliling Atapuerca tanpa mobil dan menginap di asrama. Enaknya keliling pakai apa, dan apa yang perlu kutanyakan kalau aku bukan peziarah?

Dokumen sumber: `3506:34580`

- **label 1** `3506:34580:fixed:0`
  - kutipan: Introduction Atapuerca merupakan sebuah desa di Castile and León, Spanyol. Desa ini memiliki sekitar 120 penduduk dan berada di tengah Jalur Perancis di Camino de Santiago. Pahami Atapuerca berada di ketinggian . Populasinya mencapai 172 jiwa pada tahun 2018. Informasi turis * Centro Turístico-Cultural "Batalla de Atapuerca". Menuju ke sini Bandara utama di sekitarnya adalah Bilbao, Madrid, dan Santander. Desa ini ti
  - alasan anotator: Plurality vote 2/4; label 1 (2-1-1 split)
- **label 1** `3506:34580:fixed:150`
  - kutipan: phone= | tollfree= | hours= | price= | wikidata=Q5188454 | lastedit=2025-06-02 | content=Kompetisi lari lintas alam dengan jarak sekitar . }} Beli Ada minimarket bernama Alimentación Atapuerca. Makan Ada beberapa restoran dan bar yang menyediakan makanan. Beberapa akomodasi mungkin juga menyediakan makanan siap saji. Minum Di seluruh desa terdapat banyak pancuran air minum. Ada juga beberapa bar. Tidur Jika Anda buka
  - alasan anotator: Majority vote 3/4; label 1
- **label 1** `3511:28216:fixed:0`
  - kutipan: Introduction Belorado merupakan sebuah desa di Castile dan León, Spanyol. Desa ini memiliki sekitar 1.700 penduduk dan berada di tengah Jalur Perancis di Camino de Santiago. Menuju ke sini Bandara utama di sekitar desa ini adalah Bilbao, Madrid dan Santander. Desa ini tidak memiliki jalur kereta api. Berkeliling Belorado dapat dengan mudah dijelajahi dengan berjalan kaki. Lihat * Ruinas del Castillo de Belorado. Pema
  - alasan anotator: Teks membahas desa tetangga (Belorado) alih-alih Atapuerca, sehingga bagian berkeliling ("dengan berjalan kaki") tidak tepat lokasi, meskipun aturan menginap di asrama untuk non-peziarah ("tanyakan terlebih dahulu apakah asrama hanya dapat digunakan oleh peziarah") relevan dengan konteks Camino de Santiago.
- **label 0** `992:34457:fixed:1200`
  - kutipan: luar angkasa jangka panjang di masa depan. Walau makanan yang dihasilkan diakui enak oleh kru ilmuwan, jumlahnya terlalu sedikit untuk bertahan tempat dingin seperti ini. Di lapangan, makanan harus dibawa atau diangkut dengan cara lain. Makanan harus kompak, kaya energi, dan kering; apa pun yang cair akan membeku padat. Menghidrasi ulang mungkin merupakan tantangan yang lebih besar daripada memanaskannya. Perkemahan 
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.

Catatan: bandingkan kutipan dengan panduan label di `data/benchmark/ANNOTATION_GUIDE.md` sebelum memutuskan.

## q048 (easy, answerable=True)

Pertanyaan: Kalau mau ke Bantimurung di Sulawesi Selatan, aku harus menuju kabupaten mana?

Dokumen sumber: `4392:37295`

- **label 1** `4392:37295:fixed:0`
  - kutipan: Introduction Bantimurung adalah kecamatan yang berada di Kabupaten Maros, Provinsi Sulawesi Selatan Pahami Bantimurung berasal dari Bahasa Bugis ''benti yang memiliki arti tetesan air dan merrung'' yang berarti bunyi gemuruh
  - alasan anotator: Teks menyebut lokasi yang benar
- **label 0** `1077:34835:fixed:0`
  - kutipan: Introduction Bangkalan adalah salah satu kabupaten di Madura, Jawa Timur. right|300px Pahami * Air Terjun Batu Raja * Bukit Arosbaya * Bukit Goa Putih * Bukit Geger * Pantai Rongkang * Pantai Sambilangan * Pantai Siring Kemuning, Desa Macajah, Tanjungbumi * Perahu Peninggalan Saichona Moh. Chollil, Desa Telaga Biru, Tanjungbumi] * Mercusuar Sambilangan Melalui jalan darat * Jembatan Suramadu ( Jembatan Suramadu ). Je
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `3889:34659:fixed:0`
  - kutipan: Introduction Balangan adalah sebuah kabupaten di Kalimantan Selatan, Indonesia. Ibu kotanya adalah Paringin. Menuju ke sini Perjalanan menuju Kabupaten Balangan dari Banjarmasin atau Bandara Syamsudin Noor dapat ditempuh dalam 4 hingga 5 jam melalui jalur darat. Mobil Pribadi/Taksi: Rute utama melalui Jalan Ahmad Yani menuju utara. Transportasi Umum: Naik bus dari Terminal Pal 6 Banjarmasin atau gunakan layanan trave
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `3969:35361:fixed:0`
  - kutipan: Introduction Batu Bara adalah salah satu kabupaten yang berada di provinsi Sumatera Utara, Indonesia. Kabupaten ini merupakan bagian dari pulau Sumatera di mana terdapat pulau-pulau kecil di sekitarnya yang masuk dalam administrasi kabupaten ini. Pahami Batu Bara adalah sebuah kabupaten di pesisir timur Sumatera Utara, Indonesia. Kabupaten Batu Bara memiliki wisata alam dan budaya yang cukup besar. Letaknya di kawasa
  - alasan anotator: Majority vote 3/4; label 0
- **label 0** `4394:37383:fixed:0`
  - kutipan: Introduction Bantaeng merupakan salah satu kabupaten di Provinsi Sulawesi Selatan. Daerah ini mempunyai julukan "Butta Toa", yang dalam bahasa Makassar berarti Tanah Tua, yang menggambarkan wilayah ini sebagai salah satu daerah bersejarah paling awal bagi etnik Makassar. Kabupaten dengan populasi sekitar 214,1 ribu jiwa ini terletak kurang lebih 125 km dari Kota Makassar. Objek pariwisatanya mencakup pesisir pantai m
  - alasan anotator: Majority vote 3/4; label 0

Catatan: bandingkan kutipan dengan panduan label di `data/benchmark/ANNOTATION_GUIDE.md` sebelum memutuskan.

## q088 (multi_hop, answerable=True)

Pertanyaan: Aku mau ke Berastagi lewat udara lalu naik delman di sana. Bandara terdekatnya apa, dan di sekitar tempat wisata mana aku bisa cari delman?

Dokumen sumber: `1129:37011`

- **label 1** `1129:37011:fixed:0`
  - kutipan: Introduction Berastagi adalah sebuah kecamatan di Kabupaten Karo, Provinsi Sumatera Utara, Indonesia. Berastagi menjadi kecamatan yang cukup besar di Kabupaten ini, Berastagi juga menjadi tujuan para wisatawan lokal dan mancanegara. Pahami Berastagi merupakan kawasan untuk berwisata, kawasan daerah Berastagi memiliki Panorama alam yang indah karena di himpit Gunung Sinabung dan Gunung Sibayak. Menuju ke sini Berastag
  - alasan anotator: Majority vote 3/4; label 1
- **label 1** `1129:37011:fixed:150`
  - kutipan: medan berastagi kisaran harga 25.000/ orang Dengan transportasi umum Bus melayani rute ke banyak desa seperti halnya di wilayah lain di Indonesia. Tarifnya serupa dengan harga di tempat lain di Indonesia. Banyak bus mini yang berlalu-lalang di sepanjang jalan utama. Pasar sentral adalah perhentian utama mereka. Dengan berjalan kaki Berastagi adalah kota kecil dan berjalan kaki dapat dilakukan jika Anda menginap di ko
  - alasan anotator: hanya menjawab bagian delman namun bandara terdekat tidak menjawab
- **label 0** `1007:34510:fixed:300`
  - kutipan: dan Paraguay) daun dari Jorge Newbery Jorge. Pastikan Anda berada di bandara yang tepat! Anda harus bisa naik motorcoach atau menyewa taksi layanan dari salah satu bilik setelah Anda kebiasaan yang jelas. Dengan suku bunga tetap untuk taksi dari bandara internasional Ezeiza ke Buenos Aires adalah 130 peso, tingkat dari Jorge Newbery bandara domestik ke kota adalah 40 peso. (Harga 03/03/12) Ezeiza International Airpor
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1077:34835:fixed:150`
  - kutipan: di kota besar seperti Surabaya. Namun kamu biasanya bisa cari ojek pangkalan atau taksi lokal di sekitar terminal/area ramai. Kalau hanya mau pindah antar titik dekat (mis. alun-alun → objek wisata), ojek pangkalan bisa jadi pilihan murah. Harga bisa mulai Rp10.000 – Rp30.000 per rute tergantung jarak dan negosiasi dengan pengemudi. Bus kota Kalau kamu ingin berkunjung dari/ke kota lain dan mampir di Bangkalan, ada l
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.

Catatan: bandingkan kutipan dengan panduan label di `data/benchmark/ANNOTATION_GUIDE.md` sebelum memutuskan.

## q092 (no_evidence, answerable=False)

Pertanyaan: Berapa harga masuk Taman Nasional Tangkoko di Bitung?

Dokumen sumber: `3831:32809`

- **label 1** `3831:32809:fixed:0`
  - kutipan: Introduction Bitung adalah kota dan pelabuhan dalam utama yang terletak di Sulawesi Utara. Berlokasi di bagian timur provinsi sulawesi utara sehingga memberikan akses yang mudah ke gunung api, taman nasional dan tempat menyelam. Dengan pesawat Pelabuhan terdekat adalah Bandar udara Internasional Sam Ratulangi, berlokasi 35km di sebelah barat dari Manado. Untuk sampai ke bitung dari bandara dapat diakses menggunakan t
  - alasan anotator: Majority vote 3/4; label 1
- **label 0** `1025:4953:fixed:150`
  - kutipan: seekor hewan tidak bergerak, Anda mungkin akan berjalan melewatinya tanpa menyadarinya, jadi berhati-hatilah. Bergerak dengan tenang. Dan jika Anda ingin melihat hewan liar di suatu tempat yang jumlah pengunjungnya sedikit, pertimbangkan untuk pergi pagi-pagi sekali, sebelum orang lain sempat "menakuti" hewan tersebut. Afrika * Taman Nasional Afrika * Satwa liar Afrika * Satwa Liar Madagaskar * Safari Amerika Utara *
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1025:4953:fixed:300`
  - kutipan: air panas Islandia * Taman Nasional Inggris Raya Amerika Selatan * Satwa liar Amerika Tengah dan Selatan * Satwa liar Galapagos * Taman nasional di Venezuela Asia * Wisata botani di Singapura * Gurun Musim Dingin Turan * Satwa liar Eurasia * Taman nasional dan suaka margasatwa India * Kebun binatang dan kebun raya India * Taman nasional di Indonesia * Kebun binatang dan kebun raya Indonesia * Taman Nasional Israel * 
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1123:23501:fixed:1500`
  - kutipan: Bengkulu. Taman Nasional lainnya terletak di Selatan Kaur, 80 km dari Manna. Taman ini merupakan bagian dari Taman Nasional Sumatra Selatan (TNSS I). Berbagai macam hewan dapat dijumpai di sana.
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `940:26292:fixed:450`
  - kutipan: ini lebih populer disebut "spam", kecuali surel tersebut datang dari grup berita yang anda ikuti (yahoo groups, google group, dll), forum diskusi, maupun nawala yang telah anda daftar sebelumnya. Terakhir, apabila anda telah menemukan penyedia jasa yang telah lulus 6 persyaratan diatas, hal terakhir yang patut anda lakukan adalah melakukan test pemesanan produk. Lakukan pemesanan melalui surel dan tunggu berapa lama 
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `954:34326:fixed:300`
  - kutipan: Taman Nasional Tomorr * Air Terjun Sotira * Taman Nasioanal Fir of Hotova
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.

Catatan: bandingkan kutipan dengan panduan label di `data/benchmark/ANNOTATION_GUIDE.md` sebelum memutuskan.

## q093 (no_evidence, answerable=False)

Pertanyaan: Berapa tarif menginap semalam di Hotel Nirwana, Bojonegoro?

Dokumen sumber: `1160:35388`

- **label 0** `1035:38713:fixed:150`
  - kutipan: khas daerah ini. Tidur # Bahan hotel # Hotel Kesuma # Hotel Lion # Hotel Bahan siapi-api Harga terjangkau mulai dari 150-300 ribuan permalam. Tujuan berikutnya * Ke Barat, Pulau Berkey.
  - alasan anotator: Plurality vote 2/4; label 0 (2-1-1 split)
- **label 0** `1048:38818:fixed:150`
  - kutipan: bakar seafood # Kepiting kenari # Amplang #Nasi Kuning #Mantau #Pisang Gapit #Abon Kepiting dan Peyek Kepiting #Bolu Gunung Jenebora #Onde-onde Ubi Ungu Minum * Color Beat Pub (Hotel Blue Sky) * Borneo Bar (Hotel Le Grandeur) * Borneo Sports Fishing Club di Jl Sudirman 24, Gunung Bahagia. * Rende Vu (Hotel Novotel) * Red Square (Hotel Sagita) * Lamaru Pub (Hotel Grand Senyiur) * SQ (Hotel Adhika Bahtera) * Nakhoda (H
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1084:38020:fixed:300`
  - kutipan: jangan harap bisa menemukan minuman alkohol di luar hotel-hotel besar. Tetap aman * Tujuan berikutnya *Balikpapan *Banjarbaru *Palangkaraya
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1150:33306:fixed:150`
  - kutipan: lapangan kelas dunia. Makan dan minum Banyak tempat menarik dengan kelas mewah untuk makanan dan minuman di Bintan Resorts, berikut uraiannya: * Warung Pak Lagoi * Strawbella Pool Bar * The Patio Restaurant & Bar * Tidal Bar Lagoi Bay * Otak Otak Stalls * Bude Nino Ayam Presto * Kampoeng Kelong Seafood Restaurant * Akau Potong Lembu * Pizza Casa Italia * Pujasera Township & Food Centre * Lamak Basamo Tidur * Angsana 
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1155:35924:fixed:150`
  - kutipan: sekitar 4 jam). Dengan kereta api Blitar terletak di salah satu jalur kereta api utama Jawa Timur. Terdapat layanan harian yang menghubungkan stasiun kereta api Blitar dengan kota-kota lain di kawasan ini dan di Jawa Tengah, serta akses kereta api jarak jauh dari Jakarta dan Bandung. Periksa situs web PT Kereta Api (Persero) untuk jadwal terperinci. Salah satu cara untuk sampai ke Blitar adalah dengan menaiki kereta 
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1160:35388:fixed:0`
  - kutipan: Pahami Bojonegoro adalah sebuah kota di Jawa Timur, Indonesia. Bojonegoro merupakan Lembah Kendeng dan lintasan Sungai Bengawan yang selalu punya peran historis hampir di setiap zaman. Dari zaman Kuno, Hindu-Budha, maupun zaman Islam. Sebagai kawasan yang mendominasi aliran air terpanjang di Pulau Jawa, Sungai Bengawan, Bojonegoro merupakan wilayah penting hampir di setiap zaman. Murah * Hotel Kudus, Jalan Diponegoro
  - alasan anotator: Majority vote 3/4; label 0

Catatan: bandingkan kutipan dengan panduan label di `data/benchmark/ANNOTATION_GUIDE.md` sebelum memutuskan.

## q097 (no_evidence, answerable=False)

Pertanyaan: Berapa tarif kereta dari Stasiun Brebes ke Jakarta?

Dokumen sumber: `4026:32608`

- **label 0** `1060:38827:fixed:1050`
  - kutipan: kota dengan akses yang masih terbatas. Dengan kereta Kereta api adalah sarana transportasi yang sudah digunakan puluhan tahun untuk mencapai Bandung. Ada dua stasiun besar di Bandung, yaitu Stasiun Bandung Hall dan Stasiun Kiaracondong. Kota asal yang memungkinkan penggunaan kereta api untuk mencapai Bandung diantaranya adalah Cianjur, Jakarta, Purwakarta, Bekasi, Karawang dan Cikampek dari arah barat, serta Semarang
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1060:38827:fixed:1200`
  - kutipan: api dari Malang, Blitar, dan Surabaya akan menggunakan jalur yang sama dari Kertosono menuju Bandung via Madiun dan Yogyakarta. Apabila wisatawan berasal dari Solo dan Yogyakarta, Anda dapat menaiki kereta api Lodaya dan kereta lain yang berangkat dari Surabaya, Malang, dan Blitar. Dari Kutoarjo, kereta api Kutojaya Selatan dapat menjadi opsi tambahan menuju Kota Bandung. Kereta api Serayu memulai perjalanan dari Pur
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1060:38827:fixed:900`
  - kutipan: banyak bus langsung sampai jam 21:00 dari Terminal Baranangsiang, Rp 65.000, 4-5 jam tergantung lalu lintas) dan Banten termasuk pelabuhan Merak) dan di Bandung Timur yang melayani bus dari arah timur (Cirebon, Garut, Parahyangan Timur, dan tujuan di Jawa Tengah dan Jawa Timur serta Bali). Banyak bus rute dari Jakarta dengan tujuan ke arah timur melewati Bandung, meski biasanya tidak berhenti di terminal Bandung, ban
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `1091:34917:fixed:0`
  - kutipan: Introduction Baoji (宝鸡; Bǎojī) adalah sebuah kota di Shaanxi. Dengan kereta Dari Xi'an: 50 menit dengan kereta berkecepatan tinggi seharga ¥50 yang menghubungkan dua stasiun khusus di jalur berkecepatan tinggi. 2 jam dengan kereta cepat ¥30, lalu 3 jam dengan kereta reguler ¥22 yang menghubungkan dua stasiun utama. Tiket biasanya tersedia pada hari itu juga meski Anda mungkin mendapatkan kursi yang kurang enak. Lihat
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `4008:33477:fixed:150`
  - kutipan: bisa melewati jalur pantura yang menghubungkan Jakarta-Semarang-Surabaya-Banyuwangi. Jika arah dari Bandung dapat melalui jalur pantura yaitu Bandung-Cirebon-Brebes-Tegal-Pemalang. Selain itu, tersedia jalur alternatif untuk menghindari kemacetan ini menuju ke Batang, yaitu melalui: *Batang-Warungasem-Wonotunggal-Bandar-Pecalungan-Limpung-Tersono–Plantungan-Sukorejo-Pageruyung-Weleri-Semarang. *Batang-Warungasem-Wono
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.
- **label 0** `4026:32608:fixed:0`
  - kutipan: Introduction Brebes adalah sebuah kabupaten yang terletak di ujung barat Provinsi Jawa Tengah, Indonesia, berbatasan dengan Jawa Barat (Kabupaten Cirebon) di sebelah barat. Kabupatennya dikenal luas karena produksi telur asin, bawang merah, serta ragam potensi wisata alam dan budaya yang semakin berkembang. Menuju ke sini Brebes dapat diakses dengan mudah menggunakan berbagai moda transportasi darat, baik dari kota-k
  - alasan anotator: Majority vote 3/4; label 0
- **label 0** `4026:32608:fixed:150`
  - kutipan: wilayah ini antara lain: * Terminal Tipe A Brebes * Terminal Ketanggungan Dari terminal, perjalanan dapat dilanjutkan dengan angkutan pedesaan, ojek, atau kendaraan sewaan menuju tempat wisata tertentu. Dengan motor * Sepeda motor banyak digunakan oleh wisatawan lokal karena fleksibel dan cocok untuk menjangkau jalan-jalan kecil menuju destinasi alam. * Rental mobil atau motor tersedia di sekitar stasiun dan pusat ko
  - alasan anotator: Unanimous label among Nad, Elias, Ian, and Jim.

Catatan: bandingkan kutipan dengan panduan label di `data/benchmark/ANNOTATION_GUIDE.md` sebelum memutuskan.

