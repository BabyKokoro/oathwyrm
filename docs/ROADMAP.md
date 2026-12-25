# ROADMAP

## 1. Prinsip

- Pembagian fitur per versi **belum dikunci**.
- Yang sudah ditetapkan hanya batas level rilis pertama, yaitu 24.
- Sebelum setiap versi dimulai, pengguna menambah, mengurangi, atau mengubah isinya.
- Isi versi baru dikunci setelah pengguna berkata setuju. Sesudah itu, ide baru masuk ke kumpulan fitur.

## 2. Rilis pertama: v0.1

**Status: terbuka, masih dapat ditambah.**

**Versi coba pertama:** alur awal, tutorial, dan masuk kota, dimainkan lewat browser.

Bahan awal yang sudah dibahas:

- Alur awal: loading, nickname, class, kustomisasi, pilih kota, tutorial
- Kota yang dapat dijelajahi
- Class Warrior dan 2 class Advanced
- Level 1 sampai 24
- Rekan AI yang ikut naik level dan berganti class
- Dungeon
- NPC dan equipment
- Main, daily, dan side quest

## 3. Kumpulan fitur tanpa versi

| Fitur | Ketergantungan |
|---|---|
| Menambah jumlah dan kedalaman petualang AI | Uji performa di laptop |
| Guild dan lambang guild | Petualang AI, karena anggotanya adalah karakter AI |
| Dragon Lair | Combat dan boss sudah matang |
| Costume, termasuk decal dan wings | Sistem equipment |
| Tunggangan | Area yang cukup luas |
| Ultimate class Advanced | Batas level minimal 40 |
| Pilihan class level 45 | Batas level minimal 45 |
| Awakening | Batas level minimal 90 |
| Kota lain | Hearthmere selesai |
| Class dasar selain Warrior | Warrior selesai |
| Percakapan bebas dengan LLM lokal | Perangkat yang lebih kuat |

Urutan tabel ini bukan urutan pengerjaan.

## 4. Tahap teknis menuju v0.1

Tahap ini menjelaskan urutan kerja, bukan pembatasan fitur.

| Tahap | Hasil | Syarat lanjut |
|---|---|---|
| 0. Persiapan | Dokumen, repo, proyek kosong | Dokumen disetujui |
| 1. Uji performa | Potongan kota di laptop | Target fps dan suhu aman |
| 2. Combat | Warrior dan musuh berbentuk sederhana | Pengguna menilai combat enak |
| 3. Alur awal | Dari loading sampai tutorial | Dapat dilalui tanpa bantuan |
| 4. Rekan AI | Combat, level, dan pergantian class | Tes AI lulus |
| 5. Memori dan dialog | Hubungan dan percakapan | Dialog sesuai kejadian nyata |
| 6. Dunia | Kota, NPC, quest, equipment | Quest dapat diselesaikan |
| 7. Visual | Model, animasi, efek, suara | Tetap memenuhi target performa |
| 8. Dungeon | Stage dan boss | Dapat diselesaikan dari awal sampai akhir |
| 9. Rilis | PWA di GitHub Pages | Kriteria PRD terpenuhi |

## Rencana jauh (D-061)

Belum masuk versi mana pun: class Archer, Cleric, dan Mage, peningkatan item (enhance), jewel, heraldry, mount, pet, serta gacha dengan mata uang dalam game.
