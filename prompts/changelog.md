# Changelog prompt

| Tanggal | Prompt | Versi | Perubahan | Alasan |
|---|---|---|---|---|
| 2026-11-21 | b0_default | 1.0.0 | Versi awal | Baseline tanpa retrieval |
| 2026-11-22 | b0_default | 1.0.0 | Tambah placeholder pertanyaan dan kontrak output | B0 perlu pertanyaan aktual dan bentuk JSON eksplisit |
| 2026-11-22 | b0_default | 1.1.0 | Enum verdict dan status eksplisit | B0 memakai verdict di luar schema |
| 2026-11-21 | b1_structured_abstain | 1.0.0 | Versi awal | Skema JSON dan aturan abstain |
| 2026-11-22 | b1_structured_abstain | 1.1.0 | Aturan passage kondisional dan kontrak output | B1 tidak memakai retrieval, aturan lama memaksa abstain |
| 2026-11-22 | b1_structured_abstain | 1.2.0 | Larangan field tambahan, sitasi ketat, aturan abstain data berubah | B1 menjawab tanpa bukti dan memakai field sitasi liar |
| 2026-11-21 | b4_answer | 1.0.0 | Versi awal | Klaim atomik dan verifikasi |
| 2026-11-22 | b4_answer | 1.1.0 | Tambah passage, pertanyaan, dan kontrak sitasi | Pipeline B4 butuh konteks dan sitasi |
| 2026-11-22 | b4_answer | 1.2.0 | Hapus nilai contoh yang disalin model | Model menulis `passage_id` literal sebagai evidence |
| 2026-11-29 | b4_answer | 1.3.0 | Kutip nomor passage, larang evidence_ids kosong | Model menyalin contoh `evidence_ids: []` dan klaim kehilangan bukti |
| 2026-12-07 | b4_answer_listing | 1.4.0 | Panduan membaca field listing dan pencocokan nama entitas | Tiga false refusal terjadi karena model mengabaikan field Jam, Harga, dan Alamat pada listing |
| 2026-11-21 | b6_tool_system | 1.0.0 | Versi awal | Aturan tool read-only |
| 2026-11-21 | query_planner | 1.0.0 | Versi awal | Dekomposisi pertanyaan |
| 2026-11-21 | evidence_check | 1.0.0 | Versi awal | Kecukupan bukti |
| 2026-11-21 | claim_verifier | 1.0.0 | Versi awal | Verifikasi klaim |
| 2026-11-29 | claim_verifier | 1.1.0 | Definisi status eksplisit dan larangan contradicted tanpa bukti | Model menilai ketiadaan informasi sebagai kontradiksi |
| 2026-11-22 | format_repair | 1.0.0 | Versi awal | Perbaikan format satu kali setelah parse gagal |
| 2026-11-29 | b6_tool_system | 1.1.0 | Tambah hasil tool dan kontrak evidence | B6 butuh hasil tool di prompt jawaban |
| 2026-11-29 | tool_plan | 1.0.0 | Versi awal | Model memilih tool read-only maksimum empat panggilan |
| 2026-11-29 | tool_plan | 1.1.0 | Satu tool per langkah dan larangan tool di luar daftar | Model memanggil empat tool sekaligus dan tidak relevan |
