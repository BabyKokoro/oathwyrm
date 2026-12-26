# GIT_WORKFLOW: aturan GitHub

Repo: https://github.com/BabyKokoro/oathwyrm

## 1. Pembagian tugas

| Langkah | Pelaksana |
|---|---|
| Membuat repo (publik) dan memberi akses ke Claude | Pengguna |
| Apply patch, tes, commit, push ke branch fitur | Claude |
| Membuat pull request | Claude |
| Review dan merge ke `main` | Pengguna |
| Membuat tag rilis | Claude, setelah pengguna menyetujui |

## 2. Branch

- `main`: selalu dalam keadaan dapat dijalankan.
- `feat/T-012-warrior-combo`: fitur.
- `fix/T-020-save-backup`: perbaikan.
- `docs/T-001-core-docs`: dokumen.
- `art/T-031-barrel`: aset.

Repo yang masih kosong belum memiliki `main`. Pengguna membuatnya dengan menambahkan README dari halaman GitHub. Setelah itu semua perubahan dari Claude melewati branch dan pull request, tanpa pengecualian.

## 3. Pesan commit

```text
feat(combat): add four-hit longsword combo
fix(save): restore backup when main file is broken
docs(prd): set first level cap to 24
```

Satu commit berisi satu perubahan yang dapat dijelaskan dalam satu kalimat.

## 4. Isi pull request

1. Tujuan dan nomor tugas
2. Perubahan utama
3. Hasil tes, termasuk yang tidak dijalankan
4. Pratinjau
5. Hal yang perlu diperiksa pengguna

## 5. Alur setiap patch [DISETUJUI]

1. Claude mengerjakan patch di branch terpisah bernama `patch-x.y.z`, lalu membuat pull request.
2. Claude memberi dua tautan di chat: **Pratinjau** untuk mencoba di web, dan **Merge** untuk pull request.
3. Pengguna mencoba pratinjau. Aplikasi yang terpasang di laptop belum berubah.
4. Pengguna menyampaikan perubahan yang diinginkan.
5. Pengguna melakukan merge. Perubahan dari langkah 4 dikerjakan di patch berikutnya.
6. Jika pratinjau rusak atau tidak bisa dimainkan, jangan merge. Claude memperbaikinya di branch yang sama.
7. Setelah merge, aplikasi terpasang memperbarui dirinya: buka, tunggu satu menit, tutup, buka lagi.

Pratinjau branch dibuat Cloudflare dari `wrangler.jsonc` setelah repo dihubungkan sekali oleh pengguna. Sebelum itu, pratinjau memakai game di kartu chat.

## 6. File besar

Tipe berikut memakai Git LFS: `.blend`, `.glb`, `.png`, `.jpg`, `.wav`, `.ogg`, `.psd`.

- GitHub menolak file biasa di atas 100 MiB.
- Akun gratis mendapat 10 GiB penyimpanan dan 10 GiB bandwidth LFS per bulan (diperiksa 25 Desember 2026).
- Setiap versi file LFS dihitung penuh, sehingga file sumber besar tidak di-commit berulang untuk perubahan kecil.
- Pemakaian diperiksa di setiap akhir tahap.

## 7. Yang tidak boleh masuk repo

- Kata sandi, token, atau kunci
- Folder `node_modules/`, `dist/`, `.godot/`, dan hasil build lain
- File save pribadi
- Aset tanpa lisensi

## 8. Jika terjadi masalah

Perubahan yang sudah di-merge dibatalkan dengan `git revert` melalui pull request baru. Riwayat `main` tidak pernah ditulis ulang.
