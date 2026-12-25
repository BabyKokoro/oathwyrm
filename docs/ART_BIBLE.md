# ART_BIBLE: arah visual

## 1. Gaya: semi-realistis fantasi

Material, cahaya, dan proporsi mendekati nyata, dengan bentuk sedikit dilebihkan agar mudah dikenali. Batu tampak seperti batu, kayu memiliki serat, logam memantulkan cahaya, dan rumput tumbuh di sela jalan.

Rujukan suasana dari pengguna adalah beberapa gambar Dragon Nest. Yang diambil hanya kesannya:

- kamera orang ketiga di belakang karakter,
- jalan batu, rumput lebat, rumah desa, dan pohon besar,
- cahaya matahari hangat dengan bayangan jelas.

Karakter, bangunan, peta, antarmuka, dan logo tetap dirancang sendiri.

## 2. Identitas

| Unsur | Ketentuan |
|---|---|
| Nama | Oathwyrm |
| Logo | Wyrm melingkari pedang tegak |
| Huruf judul | Grenze Gotisch |
| Huruf antarmuka | Alegreya Sans |

Lisensi kedua huruf dicatat di `ASSET_LICENSES.md` sebelum file huruf dimasukkan ke repo.

## 3. Warna antarmuka

| Nama | Kode | Pemakaian |
|---|---|---|
| Deep Pine | `#10211D` | Latar |
| Pine | `#173029` | Panel |
| Moss | `#3B7F66` | Garis dan bagian nonaktif |
| Wyrm Mint | `#7CC7A2` | HP dan progres |
| Oath Gold | `#D9A441` | Tombol utama dan pilihan aktif |
| Bone | `#F1E7CF` | Teks |

Teks minimal 16 px pada menu dan 13 px pada HUD, diukur pada 1280×720. Ukuran HUD dapat diperbesar lewat pengaturan **[USULAN]**. Panel di atas dunia game memakai latar gelap semi transparan. Informasi penting tidak dibedakan hanya lewat warna.

## 4. Karakter

- Tinggi sekitar 7 sampai 7,5 kepala, mendekati proporsi nyata.
- Senjata dua tangan dibuat sedikit lebih besar supaya terbaca dari kamera.
- Pelindung bahu, senjata, dan kain pinggang menjadi pembeda siluet utama.
- Warrior tidak memakai jubah secara bawaan.
- Warna kain pinggang menjadi penanda pribadi.
- Lambang guild ditempatkan di dada kiri, menempel rata mengikuti lekuk pakaian atau zirah.
- Paha tidak memakai pelat zirah. Celana tampil sebagai kain atau kulit.
- Karakter baru memakai pakaian sederhana dan senjata kayu, sehingga perkembangan equipment terlihat.
- Rambut, wajah, dan rancangan zirah ditunjukkan sebagai pilihan kepada pengguna sebelum dianggap final.
- Wajah, tangan, dan proporsi berasal dari model dasar yang sama untuk semua manusia, sehingga animasi dapat dipakai bersama.

## 5. Kamera

- Orang ketiga, di belakang dan sedikit di atas karakter.
- Dapat diputar dengan mouse dan tidak menembus dinding.
- Karakter mengisi sekitar sepertiga tinggi layar saat berjalan.

### Antarmuka saat bermain

- Dunia game harus tetap mendominasi layar. Panel party dan misi dibuat kecil.
- Panel party di kiri atas: nama, level, dan bar HP setipis mungkin.
- Misi di kanan atas: satu baris untuk judul dan satu baris untuk tujuan.
- Skill di bawah tengah: 10 slot kecil, penanda baris aktif, lalu ultimate dan ramuan.

## 6. Kota

Kota adalah tempat yang dapat dijelajahi dengan berjalan kaki, bukan menu bergambar.

| Kota | Suasana | Ciri utama |
|---|---|---|
| Hearthmere | Tepi danau dan hangat | Rumah kayu, atap tanah liat, jalan batu, batu sumpah bercahaya |
| Frostgate | Benteng gunung | Batu, salju, api unggun |
| Saltreach | Pelabuhan dagang | Dermaga, layar kapal, pasar |

Isi minimal Hearthmere: alun-alun, penginapan, pandai besi, ahli ramuan, kios, papan pengumuman, tepi danau, dan jalan keluar menuju dungeon. Beberapa bangunan dapat dimasuki **[USULAN]**.

## 7. Cara mencapai tampilan ini di laptop target

| Teknik | Fungsi |
|---|---|
| Detail dipindahkan ke tekstur dan normal map | Genteng dan batu tampak rinci tanpa banyak segitiga |
| Cahaya dihitung di awal | Bayangan halus tanpa membebani GPU |
| Atlas tekstur bersama | Menghemat memori |
| Versi sederhana untuk benda jauh | Mengurangi beban gambar |
| Rumput padat hanya di dekat kamera | Menjaga kesan lebat |
| Gunung dan langit sebagai latar | Hampir tanpa beban |

## 8. Status pratinjau

Gambar Warrior memakai model rinci, rambut per helai, dan cahaya render. Versi gamenya memakai rambut berbentuk lembaran dan zirah yang disederhanakan.

Pada 25 Desember 2026 dibuat dua gambar Hearthmere dari model 3D asli proyek di Blender. Scene itu memakai sekitar 1,8 juta segitiga dan dirender beberapa menit per gambar. Gambar tersebut adalah **sasaran suasana**, bukan tangkapan layar game.

Versi game harus disederhanakan sampai memenuhi batas di `IO_CONTRACT.md`. Kedekatan hasilnya dengan gambar sasaran baru dapat dipastikan setelah uji di laptop.

Layar nickname, class, dan kustomisasi kini memakai render Warrior 3D semi-realistis. Gaya ini disetujui pengguna sebagai standar untuk gambar berikutnya. Frostgate dan Saltreach pada layar pilih kota masih ilustrasi 2D.

## 9. Larangan

- Meniru karakter, logo, baju, bangunan, atau peta dari Dragon Nest maupun game lain.
- Memakai aset tanpa lisensi yang jelas.
- Menambah detail yang tidak terlihat dari jarak kamera bermain.
