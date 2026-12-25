# TEST_PLAN: rencana pengujian

## 1. Jenis tes

| Kode | Jenis | Tempat | Kapan |
|---|---|---|---|
| T1 | Logika: combat, XP, class, quest | Ruang kerja Claude | Setiap langkah |
| T2 | Validasi data | Ruang kerja Claude | Setiap data berubah |
| T3 | Save, muat, dan migrasi | Ruang kerja Claude | Setiap bentuk save berubah |
| T4 | Simulasi AI | Ruang kerja Claude | Setiap perilaku AI berubah |
| T5 | Scene dapat dimuat tanpa galat | Ruang kerja Claude | Setiap scene berubah |
| T6 | Aset: segitiga, skala, tekstur | Ruang kerja Claude | Setiap model baru |
| T7 | Performa: fps, RAM, suhu | Laptop pengguna | Akhir setiap tahap |
| T8 | Uji main | Laptop pengguna | Akhir setiap tahap |

## 2. Menjalankan tes otomatis

```bash
npm ci
npm test
```

Kode keluar 0 berarti lulus. Kode lain berarti gagal, dan pekerjaan tidak dilanjutkan. Perintah itu membangun game, lalu menjalankan tiga tes:

| File | Isi |
|---|---|
| `test/rules.test.mjs` | Nickname, XP, save baru, slot, percakapan, dan manifest PWA |
| `test/offline.mjs` | Game dibuka ulang tanpa internet |
| `test/flow.mjs` | Memainkan game dari nickname sampai quest di kota selesai, lalu mengamati petualang AI selama 10 menit waktu game |

`npm run shots` menjalankan tes alur sambil menyimpan gambar layar di `test/shots/`. Tes yang sama berjalan otomatis di GitHub pada setiap pull request.

## 3. Tes wajib v0.1

| Bagian | Contoh pemeriksaan |
|---|---|
| Level | XP lebih naik ke level berikutnya, dan berhenti di 24 |
| Class | Class Advanced tidak dapat dipilih sebelum level 15 |
| Skill | Tersedia 2 baris berisi 10 slot, `~` berpindah baris, dan ultimate tertutup sebelum level 40 |
| Slot equipment | Setiap item hanya masuk ke slot yang sesuai dan ke class yang boleh memakainya |
| Combat | Damage tidak negatif, dan menghindar memberi waktu kebal |
| Equipment | Statistik berubah saat dipasang dan kembali saat dilepas |
| Quest | Hadiah hanya diterima sekali |
| Daily | Berganti hanya saat hari game berganti |
| Save | Data sebelum disimpan sama dengan data setelah dimuat |
| Save rusak | Game memakai cadangan dan memberi tahu pemain |
| Nickname | Menolak spasi, kurang dari 3, dan lebih dari 16 karakter |
| Bahasa | Semua teks pemain terisi dan berasal dari data |

Tes AI tercantum di `AI_BEHAVIOR.md` bagian 9.

## 4. Uji performa di laptop

1. Pastikan suhu saat diam sudah normal. Jika GPU masih sekitar 90 °C saat hampir tanpa beban, tunda pengujian.
2. Tutup browser dan aplikasi berat, lalu sambungkan pengisi daya.
3. Buka game, tekan Esc, lalu nyalakan **Show FPS**. Bermain di Hearthmere selama 10 menit.
4. Catat fps rata-rata, fps terendah, RAM, dan suhu.
5. Ulangi dengan **Quality: Low** dan **Frame limit: 30 FPS**, lalu bandingkan.

| Tanggal | Renderer | Fps rata-rata | Fps terendah | RAM | Suhu | Hasil |
|---|---|---|---|---|---|---|
| Belum diuji | | | | | | |

Hentikan pengujian jika laptop mati mendadak, tercium bau terbakar, atau terlalu panas untuk disentuh.

## 5. Lembar uji main

1. Apa yang terasa paling enak?
2. Kapan kamu merasa bingung atau bosan?
3. Apakah pukulan terasa berbobot?
4. Apakah rekan membantu, mengganggu, atau tidak terasa?
5. Bagian mana yang ingin kamu ulangi?

## 6. Laporan tes

Laporan memuat jumlah tes yang lulus, gagal, dan tidak dijalankan. Tes yang tidak dijalankan harus disebutkan beserta alasannya.

## Tes prototipe browser (T-003)

`npm test` menjalankan semuanya. GitHub Actions menjalankan perintah yang sama pada setiap pull request.

| Tes | Jumlah | Yang diperiksa |
|---|---|---|
| `test/rules.test.mjs` | 10 | Nama, XP, save lama, tas, angka karakter, percakapan, manifest |
| `test/offline.mjs` | 1 | Game terbuka dan kedua zona dimuat tanpa internet |
| `test/flow.mjs` | 85 | Dari membuat karakter sampai quest pertama, semua jendela, portal, dodge empat arah, tremor, ganti tombol, kursor, musik, dan petualang selama sepuluh menit game |

`test/poses.mjs` hanya membuat lembar gambar karakter untuk dinilai mata. Tes ini berjalan tanpa kartu grafis, jadi fps dan rasa bermain tetap harus dicoba di laptop.
