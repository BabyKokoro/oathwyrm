# ROADMAP

## 1. Prinsip

- Pembagian fitur per versi **belum dikunci**. Bagian 2 adalah usulan.
- Yang sudah ditetapkan hanya batas level rilis pertama, yaitu 24.
- Yang sudah selesai dicatat di `CHANGELOG.md`, dan yang akan datang dicatat di sini.
- Sebelum setiap versi dimulai, pengguna menambah, mengurangi, atau mengubah isinya.
- Isi versi baru dikunci setelah pengguna berkata setuju. Sesudah itu, ide baru masuk ke kumpulan fitur.

## 2. Rencana patch [USULAN]

Urutannya mengikuti bab di `STORY.md`. Setiap patch bisa langsung dimainkan.

| Patch | Isi | Tugas |
|---|---|---|
| v0.0.5 | Perbaikan pemasangan: identitas aplikasi sendiri dan patch yang aman | T-011 |
| v0.0.6 | Pembenahan dari uji laptop: serangan sambil bergerak, combo per senjata, 5 skill Warrior lain, bayangan, dan detail outfit | T-012, T-007, T-008 |
| v0.0.7 | Perbaikan pembaruan aplikasi, nomor versi di game, dan alamat pratinjau | T-015, T-016 |
| v0.0.8 | Pembuka Warrior: cutscene, 3 Goblin, loot copper, menggendong Liora. Menahan mengurangi damage. Gambar skill baru dan animasi mengobrol tambahan. | T-006, T-013 |
| v0.0.9 | Bab 1, level 1 sampai 5: toko, ramuan, equipment, loot, dan daily quest. Pembahasan scaling stats dan pilihan bentuk wajah | T-009, T-014 |
| v0.0.10 | Bab 2, level 5 sampai 9: mencari tim 3 orang, dungeon pertama, boss Bog Matron | T-010 |
| v0.0.11 | Bab 3, level 10 sampai 14: melamar atau mendirikan guild | T-010 |
| v0.0.12 | Bab 4 dan lanjutannya, level 15 sampai 24: Oathblade dan Warbreaker | Belum ada |
| v0.1.0 | Rilis pertama: dirapikan, diseimbangkan, dan memenuhi kriteria PRD | Belum ada |

**Cara membaca nomor:** `v0.0.5` adalah patch kelima sebelum rilis pertama. Angka terakhir naik setiap patch, angka tengah naik saat rilis besar, dan angka pertama menjadi 1 saat game dianggap lengkap.

## 3. Rilis pertama: v0.1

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

## 4. Kumpulan fitur tanpa versi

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

## 5. Tahap teknis menuju v0.1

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
