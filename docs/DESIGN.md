# DESIGN: aturan bermain Oathwyrm

Tanda **[USULAN]** berarti belum disetujui pengguna. Angka keseimbangan selalu disimpan sebagai data, bukan ditulis di dalam kode.

## 1. Alur pertama kali bermain

1. Buka aplikasi. Layar loading menampilkan logo, bar loading, dan tips singkat.
2. Jika belum ada karakter: isi nickname → pilih class → kustomisasi karakter.
3. Pilih kota asal.
4. Loading screen.
5. Tutorial singkat.
6. Pindah ke kota yang dipilih.
7. Main quest, daily quest, dan side quest terbuka.

Jika karakter sudah ada, langkah 2 sampai 5 diganti layar pilih karakter, lalu pemain masuk ke kota terakhir.

**Aturan nickname [USULAN]:** 3 sampai 16 huruf atau angka, tanpa spasi.

**Kustomisasi rilis pertama [USULAN]:** gaya rambut, warna rambut, warna kulit, dan warna kain. Bentuk wajah dan tubuh menyusul.

**Kota [USULAN]:** Hearthmere dibuat lebih dulu. Frostgate dan Saltreach tampil terkunci sampai dibuat.

**Menjelajahi kota:** pemain berjalan bebas dengan kamera orang ketiga, berbicara dengan NPC, dan melihat rekan berjalan di sekitarnya. Rincian tempat ada di `ART_BIBLE.md` bagian 6.

## 2. Kontrol: keyboard dan mouse

| Tombol | Fungsi |
|---|---|
| W A S D | Bergerak |
| Mouse | Kamera dan arah serangan |
| Roda mouse | Mendekatkan atau menjauhkan kamera, dengan batas |
| Tab | Combat mode on atau off. Hanya tombol ini yang mengubahnya |
| Klik kiri | Serangan biasa, dapat dirangkai sambil berjalan pelan atau melompat |
| Klik kanan | Serangan khusus senjata |
| Space | Lompat |
| Shift, atau arah dua kali | Dodge ke depan, belakang, kiri, atau kanan. Untuk Warrior berupa berguling |
| Ctrl | Memunculkan atau menyembunyikan kursor. Saat kursor tampil, menahan tombol mouse memutar kamera dan tidak menyerang |
| X | Berjalan atau berlari |
| 1 sampai 9, lalu 0 | 10 slot pada baris yang aktif, untuk skill, ultimate, dan item |
| ~ | Berpindah antara dua baris slot |
| E | Bicara, membaca, atau masuk portal |
| F | Mengambil item di tanah. Karakter menunduk mengambilnya |
| Enter | Mengobrol dengan orang di sekitar |
| I, P, K | Inventory, karakter, skill tree |
| Esc | Menu. Game tetap berjalan |

Semua tombol dapat diganti lewat pengaturan. Selama ada jendela terbuka, hanya WASD, Esc, dan tombol jendela itu sendiri yang bekerja.

## 3. Class Warrior

Petarung garis depan berzirah pelat. Longsword membuatnya lincah, sedangkan great axe dan great hammer membuat pukulannya berat. Ketiganya dipegang dengan dua tangan saat menyerang **[USULAN]**.

Warrior tidak memakai jubah secara bawaan.

### Jenis senjata

| Senjata | Ciri | Kelemahan |
|---|---|---|
| Longsword | Paling ringan dan lincah | Kerusakan per pukulan paling kecil |
| Great axe | Area luas, menyebabkan bleeding | Jeda setelah serangan lebih panjang |
| Great hammer | Merusak guard dan membuat musuh goyah | Paling lambat |

Warrior dasar dapat memakai ketiganya. Pilihan saat membuat karakter hanya menentukan senjata awal.

Mulai level 15, Oathblade memakai longsword, sedangkan Warbreaker memakai great axe atau great hammer. Jika senjata pemain tidak cocok dengan class yang dipilih, Oathkeeper memberi satu senjata awal yang sesuai **[USULAN]**.

### Pohon class

| Level | Class | Peran |
|---|---|---|
| 1 | Warrior | Dasar |
| 15 | Oathblade (nama **[USULAN]**) | Fokus pedang: serangan beruntun, bergerak lincah, dan mencari celah |
| 15 | Warbreaker (nama **[USULAN]**) | Fokus great axe atau great hammer: pukulan berat, area luas, dan menghancurkan guard |
| 45 | 2 pilihan dari tiap class Advanced | Dibahas nanti |
| 90 | Awakening | Skill khusus, tidak ada class lanjutan |

### Skill **[USULAN]**

Tujuh skill Warrior sudah berfungsi sejak v0.0.6. Lima skill berikut diusulkan supaya class pertama punya 12 skill dan setiap level ganjil membuka sesuatu:

| Level | Skill usulan | Jenis | Efek singkat |
|---|---|---|---|
| 2 | Kick | Aktif | Tendangan cepat tanpa MP, mematahkan serangan musuh |
| 4 | Weapon Mastery | Pasif | Menaikkan damage senjata yang dipakai |
| 7 | Leaping Strike | Aktif | Melompat ke arah musuh dan menghantam saat mendarat |
| 9 | Second Wind | Aktif | Memulihkan sebagian HP saat terdesak |
| 13 | Provoke | Aktif | Menarik perhatian musuh dan menaikkan pertahanan |

Daftar skill sekarang:

| Level | Skill | Class | Efek singkat |
|---|---|---|---|
| 1 | Cleave | Warrior | Tebasan lebar ke depan |
| 3 | Ground Slam | Warrior | Hantaman area, membuat goyah |
| 5 | Shoulder Charge | Warrior | Menerjang dan mendorong |
| 8 | War Cry | Warrior | Menaikkan serangan party sementara |
| 11 | Rising Slash | Warrior | Melontarkan musuh ke udara |
| 10 | Iron Body (pasif) | Warrior | Menaikkan pertahanan |
| 14 | Whirlwind | Warrior | Serangan berputar |
| 15 | Twin Arc | Oathblade | Dua tebasan cepat berurutan |
| 18 | Piercing Vow | Oathblade | Menusuk maju dan menembus barisan |
| 22 | Oathstorm | Oathblade | Rangkaian tebasan yang bertambah panjang jika terus mengenai |
| 15 | Sunder | Warbreaker | Menurunkan pertahanan musuh |
| 18 | Earthsplitter | Warbreaker | Retakan lurus yang membuat goyah |
| 22 | Avalanche Swing | Warbreaker | Ayunan besar yang dapat ditahan agar lebih kuat |
| 40 | Ultimate, satu untuk tiap class Advanced | Oathblade, Warbreaker | Masuk saat batas level dinaikkan |

Pemain memiliki **20 slot skill, terbagi dalam 2 baris berisi 10 slot**. Hanya satu baris yang aktif pada satu waktu.

- Tombol `1` sampai `9`, lalu `0`, menjalankan skill pada baris aktif.
- Tombol `~` berpindah ke baris lain. Menekannya lagi mengembalikan baris semula.
- Nomor baris yang aktif selalu terlihat di samping slot.
- Ultimate dan item dipasang di slot yang sama dengan skill. Caranya diseret atau dipilih nomor tombolnya.
- Skill hanya bekerja saat senjata ada di tangan. Item dapat dipakai kapan saja.
- Angka di tengah slot menunjukkan sisa cooldown dalam detik.
- Skill class sebelumnya tetap dapat dipakai.

Sampai level 24, satu Warrior memiliki 9 skill aktif, jadi baris pertama sudah cukup. Baris kedua dipakai untuk susunan lain atau saat skill bertambah.

**Ultimate tidak ada di v0.1** karena batas level rilis pertama adalah 24, sedangkan ultimate terbuka di level 40.

## 4. Combat

- Serangan biasa dirangkai sampai 4 pukulan.
- Dash memberi waktu kebal singkat dan memiliki jeda 1,1 detik.
- Skill memakai MP. HP dan MP pulih perlahan, atau cepat dengan ramuan.
- Musuh memiliki tanda sebelum menyerang yang terlihat jelas.
- Setiap musuh memiliki nilai poise. Jika habis, musuh goyah.
- Rekan yang jatuh dapat dibangunkan dengan menahan F. Kejadian ini dicatat dalam memori mereka.

Rumus kerusakan awal **[USULAN]**:

`damage = attack × skill_multiplier × 100 / (100 + defense) × critical`

## 5. Level dan XP

- Batas v0.1: level 24.
- XP menuju level berikutnya **[USULAN]**: `round(60 × level^1.5) + 40`.
- Pemain dan rekan memakai kurva yang sama.

## 6. Quest

| Jenis | Fungsi | Jumlah di v0.1 [USULAN] |
|---|---|---|
| Main | Cerita utama dan pembuka fitur | 8 |
| Side | Cerita warga dan rekan | 5 |
| Daily | Tujuan pendek yang berulang | 3 per hari dari 6 pilihan |

Daily quest memakai **hari di dalam game**. Hari berganti saat pemain beristirahat di penginapan. Cara ini membuat game tidak bergantung pada internet atau jam komputer, dan tidak ada hadiah yang hangus karena kamu tidak bermain.

## 7. Dungeon dan Dragon Lair

**Dungeon:** 3 stage pendek, lalu boss. Tiap stage selesai saat tujuan tercapai, bukan sekadar membunuh semua musuh. Tersedia tingkat Normal dan Hard.

**Dragon Lair:** tantangan besar melawan satu naga, terdiri dari beberapa fase dengan pola serangan yang harus dipelajari. Rekan AI dapat diberi peran, misalnya memancing atau menyerang titik lemah. Versinya belum ditentukan.

Naga dan pertarungannya dirancang orisinal.

## 8. Equipment, costume, dan tunggangan

| Fitur | Aturan |
|---|---|
| Equipment | 7 slot dan 4 slot aksesori, lihat tabel di bawah. Memengaruhi statistik |
| Rarity | Common, Uncommon, Rare, Epic, Legendary |
| Upgrade | +0 sampai +10, tidak pernah menghancurkan item **[USULAN]** |
| Costume | Hanya mengubah tampilan, dipasang di atas equipment. Memiliki semua slot equipment dan aksesori, ditambah **decal** dan **wings** |
| Tunggangan | Mempercepat perjalanan di luar combat, tidak dapat dipakai di dungeon |

Tidak ada pembelian dengan uang nyata. Semua didapat dengan bermain.

| Slot | Nama di game | Bagian tubuh | Isi saat karakter baru |
|---|---|---|---|
| 1 | Helmet | Kepala | Kosong atau bandana |
| 2 | Clothes | Badan | Kaus kutang |
| 3 | Gloves | Lengan | Glove usang |
| 4 | Pants | Paha | Celana pendek |
| 5 | Shoes | Kaki | Sandal |
| 6 | Main weapon | Tangan | Wooden longsword, great axe, atau great hammer |
| 7 | Secondary weapon | Tangan | Kosong. Untuk Warrior nantinya gauntlet |
| 8 | Earrings | Telinga | Kosong |
| 9 | Ring, left | Jari kiri | Kosong |
| 10 | Ring, right | Jari kanan | Kosong |
| 11 | Necklace | Leher | Kosong |

Zirah tidak memakai pelat di paha. Celana tampil sebagai kain atau kulit.

Senjata secondary berbeda untuk setiap class. Setiap bagian yang dipasang terlihat pada karakter. Helm dapat disembunyikan dari tampilan **[USULAN]**.

## 9. NPC

Daftar lengkap beserta usulannya ada di `STORY.md` bagian 4.

## 10. Tim

Pemain memulai sendirian (D-039). Cara mencari tim ada di `STORY.md` bagian 5. Brannoc dan Ysolde menjadi petualang biasa yang dapat diajak.

## 11. Guild

Status: fitur yang diminta pengguna. Versinya belum ditentukan.

**Yang sudah ditetapkan:**

- Anggota guild adalah petualang AI yang memiliki level, kepribadian, dan hubungan sendiri.
- Lambang guild berada di dada kiri dan menempel rata pada pakaian atau zirah. Sebelum bergabung, tempat itu polos.

**Rancangan awal [USULAN]:**

- Pemain dapat bergabung dengan guild yang ada atau mendirikan guild sendiri.
- Lambang disusun dari bentuk, simbol, dan warna.
- Jubah berlambang guild dapat menjadi hadiah peringkat guild, bukan pakaian bawaan.
- Kegiatan guild: misi bersama, peringkat, dan markas.

Pada gambar pratinjau, lambang Oathwyrm dipakai sebagai contoh sementara.

## 12. Standar skill

Setiap skill harus lulus daftar ini sebelum dianggap selesai:

1. **Sesuai class.** Longsword cepat dan mengiris udara. Great axe lebar dan berat. Great hammer mengguncang tanah.
2. **Terbaca.** Arah, jangkauan, dan saat mengenai sasaran terlihat jelas di siang hari.
3. **Terasa berat.** Ada jeda singkat saat kena, reaksi sasaran, suara, dan getaran kamera yang dapat dimatikan.
4. **Mulus.** Gerakan berasal dari rekaman gerak manusia, menyambung ke serangan berikutnya, dan tidak melompat.
5. **Ringan.** Tidak menurunkan fps di bawah target saat 3 karakter memakai skill bersamaan.

Contoh pertama adalah **Cleave**. Longsword menghasilkan dua sabetan hijau bersilang. Great axe menghasilkan satu busur lebar jingga. Great hammer menghasilkan gelombang dan retakan emas di tanah.
