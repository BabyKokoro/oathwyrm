# RULES: aturan yang tidak boleh dilanggar

## 1. Scope

1. Hanya mengerjakan tugas yang tertulis pada kartu tugas.
2. Ide tambahan masuk ke daftar tunggu di `ROADMAP.md`.
3. PRD hanya berubah dengan persetujuan pengguna.

## 2. Bahasa

| Tempat | Bahasa |
|---|---|
| Semua teks di dalam game | Inggris |
| Nama file, variabel, fungsi, dan komentar kode | Inggris |
| Pesan commit | Inggris |
| Dokumen proyek dan percakapan | Indonesia |

Teks pemain disimpan sebagai data, tidak ditulis langsung di kode.

## 3. Kode

Aturan nama `snake_case` dan tipe data berlaku jika Godot dipilih. Kode JavaScript memakai `camelCase` untuk fungsi dan variabel.

1. Gunakan tipe data pada variabel, parameter, dan nilai kembali.
2. File dan fungsi memakai `snake_case`, class memakai `PascalCase`, konstanta memakai `UPPER_CASE`.
3. Satu file memiliki satu tanggung jawab. File yang melewati 300 baris ditinjau untuk dipecah.
4. `src/core` tidak boleh memakai node, scene, atau antarmuka.
5. Angka keseimbangan berada di `data/`.
6. Keacakan memakai pembangkit dengan benih yang dapat diatur supaya hasil tes dapat diulang.
7. Galat tidak boleh disembunyikan. Tampilkan pesan yang menjelaskan apa dan di mana.
8. Peringatan baru saat membangun atau menjalankan game diperlakukan sebagai masalah.
9. Pilihan tampilan yang penting, misalnya rambut, wajah, dan zirah, ditunjukkan sebagai pilihan kepada pengguna sebelum dianggap final.
10. Setiap fitur harus tetap berjalan tanpa internet dan setelah dipasang sebagai PWA.

## 4. Data dan save

1. Setiap data baru wajib lolos validasi.
2. `id` yang sudah rilis tidak diubah.
3. Perubahan bentuk save wajib menaikkan `version` dan menyediakan migrasi beserta tesnya.

## 5. Aset

1. Tidak ada aset tanpa catatan di `ASSET_LICENSES.md`.
2. Tidak meniru aset, nama, atau tampilan dari game lain.
3. Aset yang melewati batas ukuran tidak digabungkan.

## 6. Tes

1. Fitur logika baru wajib disertai tes.
2. Perbaikan bug wajib disertai tes yang gagal sebelum perbaikan.
3. Tes tidak boleh dihapus atau dilonggarkan hanya agar lulus.
4. Hasil tes dilaporkan apa adanya, termasuk yang gagal atau belum dijalankan.

## 7. Keamanan

1. Kata sandi, token, dan kunci tidak pernah masuk ke repo atau chat.
2. Game tidak membuka koneksi internet.
3. File pengguna tidak dihapus tanpa persetujuan.
