# IO_CONTRACT: input, output, dan batas kerja

Dokumen ini menjaga setiap sesi tetap dalam scope. Jika permintaan bertentangan dengan dokumen ini, Claude berhenti dan bertanya sebelum mengerjakan.

## 1. Aturan satu sesi

1. Satu sesi mengerjakan **satu tugas**.
2. Tugas dimulai setelah kartu tugas terisi.
3. Hanya file yang tercantum pada kartu tugas yang boleh diubah.
4. Tes dijalankan setelah setiap langkah. Jika gagal, langkah berikutnya tidak dimulai.
5. Perubahan yang terlihat wajib disertai pratinjau.
6. Sesi ditutup dengan memperbarui `PROGRESS.md`.

## 2. Kartu tugas

```text
ID            : T-000
Tujuan        : satu kalimat
Input         : file, data, atau keputusan yang dibutuhkan
Output        : file atau perilaku yang dihasilkan
File diubah   : daftar path
Di luar scope : hal yang sengaja tidak dikerjakan
Tes           : perintah atau skenario, dan syarat lulus
Pratinjau     : gambar, render, atau rekaman
Persetujuan   : keputusan yang harus diambil pengguna
```

## 3. Input dan output per jenis pekerjaan

| Pekerjaan | Input | Output | Tes wajib | Pratinjau |
|---|---|---|---|---|
| Dokumen | Keputusan pengguna | File `.md` | Tidak bertentangan dengan PRD | File terbaca |
| Sistem game | PRD, SCHEMA, kartu tugas | Kode game dan tes | Tes otomatis tanpa layar | Log atau rekaman |
| Data (item, skill, musuh) | SCHEMA | File data | Validasi skema dan rentang angka | Tabel ringkas |
| Perilaku AI | AI_BEHAVIOR, SCHEMA | Kode dan data kepribadian | Simulasi skenario berulang | Log keputusan |
| Model 3D | ART_BIBLE, batas poligon | `.blend` dan `.glb` | Jumlah segitiga, skala, impor ke game | Render beberapa sudut |
| Antarmuka | ART_BIBLE, DESIGN | Scene UI | Terbaca pada 1280×720 | Gambar layar |
| Dungeon | DESIGN, aset | Scene | Dapat diselesaikan, tanpa celah | Gambar dan rekaman |
| Performa | Versi yang bisa dimainkan | Catatan fps, RAM, suhu | Memenuhi target PRD | Tabel hasil |

## 4. Tempat menjalankan pekerjaan

| Pekerjaan | Tempat | Alasan |
|---|---|---|
| Menulis kode dan dokumen | Ruang kerja Claude | Tidak membebani laptop |
| Tes logika otomatis | Ruang kerja Claude | Godot 4.8 sudah terbukti berjalan tanpa layar |
| Membuat dan mengekspor model | Ruang kerja Claude | Blender lewat Python sudah terbukti berjalan |
| Menyunting visual secara manual | Blender di laptop | Opsional, lihat batasan di bawah |
| Bermain dan menilai rasa combat | Laptop | Hanya pengguna yang dapat menilai |
| Uji fps dan suhu | Laptop | Hasil di tempat lain tidak mewakili |

**Batasan Blender di laptop:** persyaratan minimum resminya 4 core CPU, sedangkan laptop memiliki 2 core. Blender mungkin terbuka, tetapi berada di bawah persyaratan. Karena itu Blender MCP di laptop bersifat opsional.

**Uji rantai alat (25 Desember 2026):** model tong dibuat di Blender 5.3.1, diekspor ke `.glb`, diimpor ke Godot 4.8, lalu diperiksa satu tes otomatis. Hasil: lulus. Uji ini membuktikan alurnya berjalan, bukan kualitas visual atau performa di laptop.

## 5. Batas awal aset **[USULAN]**

Angka ini adalah titik awal dan dikoreksi setelah uji performa di laptop.

| Aset | Segitiga maksimum | Tekstur maksimum |
|---|---|---|
| Karakter dari dekat | 13.000. Otomatis turun ke sekitar 5.500 dan 3.500 saat jauh | 1024×1024 |
| Musuh biasa | 5.000 | 1024×1024 |
| Boss | 12.000 | 2048×2048 |
| Properti kecil | 800 | 512×512 atau atlas bersama |
| Seluruh layar | 300.000. Pengguna mencatat 60 fps di kota yang luas pada 26 Desember 2026. Versi dengan danau, hutan, dan wajah baru belum diukur | Tidak berlaku |

## 6. Siapa mengerjakan apa

| Aktivitas | Claude | Pengguna |
|---|---|---|
| Menulis kode, apply patch, menjalankan tes | Ya | |
| Commit dan push ke branch fitur | Ya | |
| Membuat pull request | Ya | |
| Meninjau dan merge ke `main` | | Ya |
| Membuat repositori GitHub | Memandu | Ya |
| Login, token, kata sandi, pembayaran | | Ya |
| Membeli aset | Mengusulkan beserta harga | Memutuskan dan membayar |
| Uji main dan uji performa di laptop | Memandu | Ya |

## 7. Kapan Claude wajib berhenti dan bertanya

- Tugas membutuhkan perubahan pada PRD atau scope.
- File di luar kartu tugas perlu diubah.
- Ada pembelian atau lisensi yang tidak jelas.
- File milik pengguna akan dihapus.
- Tes tetap gagal setelah 3 percobaan perbaikan.
- Ada dua keputusan desain yang sama-sama masuk akal dan sulit dibatalkan.

## 8. Definisi selesai

Sebuah tugas selesai jika output sesuai kartu, tes lulus, pratinjau disetujui, perubahan sudah di-commit, dan `PROGRESS.md` diperbarui.
