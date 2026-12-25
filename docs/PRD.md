# PRD: Oathwyrm, action RPG offline dengan rekan AI

| | |
|---|---|
| Nama | Oathwyrm |
| Versi dokumen | 0.6 (memuat keputusan pengguna) |
| Cara dibagikan | PWA: dibuka di browser, dapat dipasang, berjalan tanpa internet |
| Tanggal | 25 Desember 2026 |
| Tujuan proyek | Pribadi, dimainkan sendiri |
| Bahasa game | Inggris sepenuhnya |
| Bahasa dokumen | Indonesia, dengan istilah game dalam bahasa Inggris |

Tanda **[USULAN]** berarti angka atau aturan tersebut berasal dari Claude dan belum disetujui.

## 1. Ringkasan

Game action RPG 3D bergaya semi-realistis untuk satu pemain, sepenuhnya offline. Pemain menjelajahi dungeon per stage bersama rekan yang dikendalikan komputer. Rekan ikut naik level, berganti class, memiliki kepribadian, dan mengingat kejadian bersama pemain.

Dragon Nest menjadi acuan rasa bermain. Nama, karakter, peta, cerita, dan aset dibuat orisinal atau memakai aset berlisensi.

## 2. Alur bermain utama

Kota → pilih quest dan rekan → dungeon → boss → loot dan XP → upgrade → kembali ke kota.

**Pertama kali bermain:** loading dengan logo, bar, dan tips → isi nickname → pilih class → kustomisasi karakter → pilih kota asal → loading → tutorial singkat → pindah ke kota → main, daily, dan side quest terbuka.

## 3. Sistem level dan class

| Tahap | Level | Pilihan | Bentuk class per class dasar |
|---|---|---|---|
| Base | 1 | Class dasar | 1 |
| Advanced | 15 | 2 class berbeda | 2 |
| Tahap 3 (nama belum ditentukan) | 45 | 2 pilihan lagi dari tiap class Advanced | 4 |
| Awakening | 90 | Tidak bercabang, membuka skill khusus | 4 |

Totalnya 11 bentuk class untuk setiap class dasar. Angka ini mengasumsikan setiap class Advanced memiliki 2 cabang sendiri di level 45.

**Batas level rilis pertama: 24.** Rilis pertama hanya mencakup Base dan Advanced. Struktur data sudah mendukung keempat tahap agar pembaruan berikutnya tidak membongkar sistem.

Class pertama adalah **Warrior**, pemegang longsword, great axe, dan great hammer. Longsword dipilih karena lebih ringan daripada greatsword, sehingga cocok untuk gaya lincah.

- **Oathblade**: Advanced yang fokus pada longsword, lincah dan beruntun.
- **Warbreaker**: Advanced yang fokus pada great axe atau great hammer, berat dan menghancurkan.

Setiap class memiliki skill sendiri. Class Advanced mendapat **ultimate di level 40**, sehingga ultimate baru hadir saat batas level dinaikkan melewati 24. Rinciannya ada di `DESIGN.md`.

## 4. Karakter AI

### Tahap A: rekan party (rilis pertama)

**Pemain memulai sendirian.** Rekan dicari di kota saat ada misi yang mengharuskan tim (D-039).

- 2 rekan, memakai pohon class yang sama dengan pemain.
- Rekan menerima XP, naik level sampai 24, dan memilih class Advanced di level 15 sesuai kepribadiannya.
- Setiap keputusan dipengaruhi tiga hal: kondisi pertarungan, kepribadian, dan memori.
- Memori mencatat kejadian penting, misalnya diselamatkan, ditinggalkan, atau mengalahkan boss bersama.
- Hubungan dengan pemain berubah menurut kejadian tersebut dan memengaruhi dialog serta perilaku.

### Tahap B: petualang lain

- Banyak petualang AI hidup di dunia yang sama dan harus terasa hidup. Prototipe memakai 12 orang, lalu jumlahnya dinaikkan setelah uji performa di laptop.
- Mereka punya jadwal, menjalankan misi, naik level, dan berganti perlengkapan.
- Saat tidak terlihat, mereka disimulasikan secara ringkas, bukan dijalankan penuh, supaya CPU tidak terbebani.
- Mereka dapat ditemui di kota dan direkrut.
- Mereka juga menjadi anggota guild.

### Aturan level AI **[USULAN]**

- Memakai kurva XP yang sama dengan pemain, tanpa bonus tersembunyi.
- Rekan yang tidak dibawa tetap memperoleh XP dari misi simulasi.
- Selisih level yang terlalu jauh dikejar bertahap, tidak dilompatkan.

## 5. Dialog

Percakapan bebas dengan LLM lokal **tidak masuk rilis pertama**. Laptop target memiliki 2 core CPU dan memorinya sudah terpakai 86% saat diperiksa, sehingga LLM dan game 3D tidak layak berjalan bersamaan.

Penggantinya adalah dialog tertulis dinamis:

- Pemain memilih topik dan nada bicara.
- Jawaban dipilih menurut kepribadian, memori, hubungan, level, dan situasi.
- Baris yang baru dipakai tidak langsung diulang.

Sistem dialog dibuat di balik satu antarmuka (`DialogueProvider`), sehingga LLM dapat ditambahkan bila perangkat berubah.

## 6. Perangkat target

| Komponen | Kondisi laptop | Akibat pada desain |
|---|---|---|
| CPU | AMD Ryzen 3 3250U, 2 core, 4 thread | AI dihitung bergiliran, tidak setiap frame |
| GPU | Radeon Graphics terintegrasi | Tanpa ray tracing, bayangan dan efek dibatasi |
| RAM | 9,9 GB, memori GPU berbagi dari sini | Tekstur kecil, aset dimuat per area |
| Suhu GPU | Pernah tercatat 92 °C. Pengguna menyatakan suhu sudah aman | Pilihan batas 30 fps tetap disediakan |
| Penyimpanan | SSD, 477 GB menurut pengguna. Perlu dipastikan apakah ini kapasitas total atau sisa ruang | Sediakan sekitar 20 GB ruang kosong **[USULAN]** |

**Target performa [USULAN]:** minimal 30 fps pada 1280×720 dengan 1 pemain, 2 rekan, dan 6 musuh. Angka ini wajib dibuktikan lewat uji di laptop sebelum aset akhir dibuat.

## 7. Arah visual

**Semi-realistis fantasi** dengan kamera orang ketiga. Material, cahaya, dan proporsi mendekati nyata. Kota berupa tempat 3D yang dapat dijelajahi.

Dragon Nest menjadi rujukan suasana, bukan untuk ditiru. Kualitas dicapai lewat tekstur, normal map, dan cahaya yang dihitung di awal, karena laptop target tidak kuat menampilkan jumlah segitiga yang besar. Realistis setingkat film atau game AAA berada di luar kemampuan perangkat ini.

## 8. Teknologi

| Kebutuhan | Pilihan |
|---|---|
| Cara dibagikan | PWA |
| Engine | three.js (D-038) |
| Renderer | WebGL 2 |
| Model 3D | Blender |
| Bahasa kode | JavaScript untuk prototipe |
| Versi dan arsip | GitHub, repositori publik |

## 9. Scope rilis pertama (v0.1)

Status scope: **terbuka**. Pengguna masih akan menambahkan fitur sebelum versi ini dikunci.

**Versi coba pertama** berisi alur awal, tutorial, dan masuk kota (D-034). Bagian lain di bawah menyusul.

**Bahan awal**

1. Alur awal lengkap: loading, pembuatan karakter, pilih kota, dan tutorial
2. Kota Hearthmere yang dapat dijelajahi dengan berjalan kaki. Kota lain tampil terkunci **[USULAN]**
3. Class Warrior dan 2 class Advanced
4. Level 1 sampai 24
5. 1 dungeon dengan 3 stage, 3 jenis musuh, dan 1 boss
6. 2 rekan AI yang naik level dan berganti class
7. Equipment 7 slot (helmet, clothes, gloves, pants, shoes, main weapon, secondary weapon), 4 slot aksesori (earrings, ring kiri, ring kanan, necklace), loot, dan upgrade dasar
8. NPC serta main, daily, dan side quest
9. Dialog tertulis dinamis
10. Save dan load

Fitur lain yang sudah disebut (guild, Dragon Lair, costume, tunggangan, ultimate, class level 45, dan Awakening) disimpan di `ROADMAP.md` **tanpa nomor versi**. Isi setiap versi dibahas bersama sebelum versi itu dimulai.

**Tidak termasuk**

- Multiplayer, fitur online, atau pembelian dengan uang nyata
- Gamepad pada v0.1
- LLM di dalam game pada v0.1
- Pengisi suara, crafting, dan dunia terbuka

## 10. Kriteria selesai v0.1

1. Game dapat diselesaikan dari level 1 sampai 24 tanpa galat yang menghentikan permainan.
2. Pemain dan kedua rekan berhasil berganti class di level 15.
3. Kedua rekan mengambil keputusan berbeda pada situasi yang sama karena kepribadiannya.
4. Rekan menyebut minimal 5 jenis kejadian yang benar-benar dialami bersama pemain.
5. Save dan load mengembalikan level, class, perlengkapan, memori, dan hubungan dengan benar.
6. Target performa tercapai di laptop target.
7. Seluruh teks game berbahasa Inggris.
8. Semua tes otomatis lulus dan semua aset tercatat lisensinya.

## 11. Risiko utama

| Risiko | Penanganan |
|---|---|
| Laptop terlalu panas atau lambat | Uji performa lebih dulu, bersihkan pendingin, beri batas fps |
| Scope membesar | Isi versi dikunci setelah dibahas. Ide sesudahnya masuk kumpulan fitur di ROADMAP.md |
| Tampilan game kalah jauh dari gambar sasaran | Potongan kota diuji di laptop sebelum kota lengkap dibuat |
| Animasi karakter sulit dibuat | Memakai aset animasi gratis berlisensi jelas |
| Karakter AI terasa mekanis | Uji main rutin dan variasi waktu reaksi serta kesalahan kecil |

## 12. Pertanyaan terbuka

1. Cerita, NPC, tim, guild, combo, dan pembuka. Usulannya ada di `STORY.md`.
2. Fitur tambahan untuk rilis pertama, sebelum isinya dikunci.
3. Gaya rambut karakter.
4. Level maksimum akhir dan nama tahap class level 45, dibahas nanti.
