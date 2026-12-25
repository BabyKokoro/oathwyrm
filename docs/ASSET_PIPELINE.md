# ASSET_PIPELINE: dari model sampai masuk game

## 1. Alur

```mermaid
flowchart LR
    A[Kartu tugas aset] --> B{Buat atau pakai aset gratis?}
    B -- Buat --> C[Model lewat skrip Blender]
    B -- Aset gratis --> D[Periksa dan catat lisensi]
    D --> E[Sesuaikan bentuk dan warna]
    C --> F[Periksa segitiga, skala, tekstur]
    E --> F
    F --> G[Render pratinjau]
    G --> H{Pengguna setuju?}
    H -- Revisi --> C
    H -- Setuju --> I[Ekspor .glb]
    I --> J[Impor ke game dan tes]
```

## 2. Siapa membuat apa

| Aset | Cara utama |
|---|---|
| Bangunan, properti, senjata | Dibuat Claude lewat skrip Blender |
| Batu, pohon, dan tanah | Dibuat atau memakai aset gratis |
| Tubuh karakter dan animasi | Aset gratis berlisensi jelas, lalu disesuaikan |
| Naga dan boss | Ditentukan saat tahapnya tiba, termasuk kemungkinan membeli |
| Musik dan suara | Aset gratis berlisensi jelas |

Animasi karakter adalah bagian tersulit untuk dibuat lewat skrip. Karena itu aset animasi dicari dan diuji lebih awal.

## 3. Aturan teknis

| Hal | Ketentuan |
|---|---|
| Skala | 1 unit = 1 meter |
| Titik asal | Di telapak kaki atau dasar benda |
| Format masuk game | `.glb` |
| Format sumber | `.blend` atau skrip Python di `source_art/` |
| Nama file | `jenis_nama_nomor`, misalnya `prop_barrel_01.glb` |
| Material | Maksimal 2 per benda biasa, 3 per karakter |
| Kerangka | Satu kerangka bersama untuk semua karakter manusia |

Batas segitiga dan tekstur berada di `IO_CONTRACT.md` bagian 5.

## 4. Dari model rinci menjadi versi game

1. Buat model rinci sebagai sumber.
2. Buat versi ringan dengan bentuk luar yang sama.
3. Pindahkan detail genteng, batu, kayu, dan bayangan halus ke tekstur serta normal map.
4. Bandingkan kedua versi dari jarak kamera bermain.
5. Gunakan versi ringan jika perbedaannya tidak mengganggu dan batasnya terpenuhi.

Scene sasaran Hearthmere memiliki sekitar 1,8 juta segitiga, sehingga langkah ini wajib sebelum masuk ke game.

## 5. Blender di laptop

Blender di laptop bersifat opsional karena CPU laptop berada di bawah persyaratan minimum. Gunakan hanya untuk melihat atau mengubah bagian kecil. File yang kamu ubah disimpan di `source_art/`, lalu Claude mengekspor ulang.

## 6. Daftar periksa

- [ ] Lisensi tercatat
- [ ] Jumlah segitiga dan ukuran tekstur dalam batas
- [ ] Skala dan titik asal benar
- [ ] Tidak ada permukaan terbalik
- [ ] Impor ke game tanpa galat
- [ ] Pratinjau disetujui

## Urutan membuat aset prototipe

| Langkah | Skrip di `source_art/game/` |
|---|---|
| Karakter, rambut, dan gerakan | `python3 make.py`, memakai `char.py`, `hair.py`, `moves.py` |
| Kota | `python3 town.py 28 3072` |
| Tempat latihan | `python3 train.py` |
| Wajah, dilukis tajam dari depan | `python3 face.py`, lalu `make.py` |
| Pegunungan, awan, dan pohon jauh | `python3 horizon.py 8192` |
| Musik dan suara | `python3 sounds.py` |
| Versi jauh karakter | `node tools/make-lods.mjs` |

Rambut hanya mengambil arah umum dari gambar rujukan. Bentuk helainya dibuat sendiri oleh `hair.py`.
