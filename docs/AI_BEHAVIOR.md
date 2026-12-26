# AI_BEHAVIOR: karakter yang terasa hidup

## 1. Tujuan

Rekan terasa seperti pemain lain: punya kebiasaan, kadang salah, ikut berkembang, dan ingat perjalanan bersama. Semua berjalan offline tanpa LLM.

## 2. Cara mengambil keputusan

Setiap 0,2 detik karakter menilai semua aksi yang mungkin, lalu memilih salah satu yang bernilai tertinggi.

`skor = kebutuhan × kecocokan_kepribadian × keyakinan + variasi_kecil`

| Aksi | Naik ketika |
|---|---|
| Menyerang | Sasaran dekat dan stamina cukup |
| Menghindar | Tanda serangan musuh terlihat |
| Melindungi | HP rekan rendah dan hubungan baik |
| Membangunkan | Ada rekan jatuh dan area cukup aman |
| Mundur | HP sendiri rendah |
| Minum ramuan | HP rendah dan ada jeda |
| Mengikuti | Terlalu jauh dari party |
| Menjalankan perintah | Pemain memberi perintah lewat Tab |

Aksi yang sedang berjalan mendapat sedikit nilai tambahan supaya karakter tidak berubah pikiran terus-menerus.

## 3. Kepribadian

| Sifat | Nilai rendah | Nilai tinggi |
|---|---|---|
| Bravery | Menjaga jarak | Maju lebih dulu |
| Caution | Terlambat menghindar | Cepat menghindar dan mundur |
| Kindness | Mengurus diri sendiri | Mengutamakan rekan |
| Patience | Menyerang terburu-buru | Menunggu celah |
| Ambition | Puas dengan yang ada | Mengejar loot dan level |

## 4. Supaya tidak seperti mesin

- Waktu reaksi 0,25 sampai 0,6 detik, bergantung kepribadian.
- Sesekali memilih aksi terbaik kedua.
- Tidak mengetahui hal yang tidak dapat dilihat atau didengar.
- Tidak memakai bonus damage atau XP tersembunyi.
- Kesalahan tidak boleh membuat rekan terasa tidak berguna. Batasnya diuji lewat simulasi.

## 5. Memori

| Kejadian | Penting | Hubungan |
|---|---|---|
| `rescued_by_player` | 0,9 | +8 |
| `rescued_player` | 0,8 | +4 |
| `left_behind` | 0,9 | -10 |
| `boss_defeated` | 0,8 | +5 |
| `party_wiped` | 0,7 | 0 |
| `gift_received` | 0,5 | +3 |
| `class_changed` | 1,0 | +2 |
| `command_ignored_danger` | 0,6 | -4 |

Maksimal 50 memori. Memori lama yang kurang penting dilupakan lebih dahulu. Memori dengan nilai 0,9 ke atas tidak dilupakan. Jika memori permanen penuh, kejadian sejenis digabung menjadi satu catatan dengan jumlah.

## 6. Naik level dan class

1. Rekan dalam party menerima XP yang sama dengan pemain.
2. Rekan yang tidak dibawa menjalankan misi simulasi setiap pergantian hari.
3. Di level 15, rekan menghitung kecocokan setiap class Advanced dari kepribadian, senjata, dan gaya bermain yang sering dipakai.
4. Rekan menyampaikan pilihannya kepada pemain. Pemain dapat berpendapat, tetapi keputusan akhir tetap milik rekan **[USULAN]**.

### Kemahiran bertarung

Setiap petualang punya kemahiran 0 sampai 1 yang tersimpan. Nilainya naik setiap mengayun senjata, setiap pulang misi, dan selama pemain tidak bermain. Kalah memberi pelajaran lebih banyak daripada menang.

| Kemahiran | Cara bertarung |
|---|---|
| 0 | Satu ayunan, sering meleset, jeda panjang |
| 0,20 | Dua serangan berturut-turut |
| 0,42 | Combo penuh sampai putaran penutup |
| 0,62 | Menambahkan serangan klik kanan |
| 0,80 | Mundur dari jangkauan, lalu menyerang lagi |

Musuh akan memakai tangga yang sama saat ditambahkan **[USULAN]**: musuh di daerah level tinggi bereaksi lebih cepat, mengelak lebih sering, dan bekerja sama. Musuh yang sering dikalahkan dengan cara yang sama belajar menghindarinya, dengan batas supaya tetap adil.

## 7. Dialog

1. Pemain memilih topik dan nada: friendly, neutral, atau blunt.
2. Sistem mengumpulkan baris yang syaratnya terpenuhi.
3. Baris yang paling khusus diutamakan. Baris yang menyebut memori nyata mengalahkan baris umum.
4. Baris yang baru dipakai ditunda.
5. Bagian seperti `{place}` diisi dari memori yang benar-benar terjadi.

Rekan juga berbicara sendiri saat ada kejadian penting, dengan jeda minimal 20 detik agar tidak mengganggu.

## 8. Tahap B: petualang lain

- 12 petualang memiliki nama, class, level, tujuan, dan hubungan antar mereka **[USULAN]**.
- Jadwal harian: kota, misi, latihan, atau istirahat.
- Hasil misi dihitung ringkas dari level, equipment, dan kepribadian.
- Pemain dapat melihat kabar mereka di notice board dan merekrut mereka.

## 9. Tes wajib

| Tes | Syarat lulus |
|---|---|
| Perbedaan kepribadian | Pada 1.000 situasi yang sama, karakter berani lebih sering menyerang daripada karakter hati-hati |
| Kejujuran memori | Dialog tidak pernah menyebut kejadian yang tidak tercatat |
| Kegunaan | Party dengan rekan menyelesaikan dungeon uji lebih sering daripada pemain simulasi sendirian |
| Kestabilan | 10.000 keputusan tanpa galat atau karakter terdiam lebih dari 3 detik saat combat |
| Pengulangan | Benih acak yang sama menghasilkan keputusan yang sama |
| Beban CPU | Diukur di laptop, bukan di ruang kerja |
