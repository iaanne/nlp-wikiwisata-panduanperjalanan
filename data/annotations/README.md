# Anotasi

- Pertanyaan dan qrels ada di `data/benchmark/`.
- `blind/` menyimpan anotasi mentah empat penilai (Nad, Elias, Ian, Jim) dan tidak dilacak git.
- `adjudication_log.jsonl` menyimpan hasil akhir perbedaan label dan dilacak git.

Aturan blind: setiap penilai mengisi salinannya sendiri tanpa membuka file penilai lain. Perbandingan dan adjudikasi dimulai setelah keempat file lengkap. Qrels dev final dibuat dari hasil adjudikasi, bukan dari satu file penilai.
