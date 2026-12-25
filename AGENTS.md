# AGENTS: instruksi untuk semua agen AI

Oathwyrm adalah action RPG 3D offline untuk satu pemain, dibagikan sebagai PWA. Prototipe memakai JavaScript dan three.js. Pilihan engine akhir menunggu keputusan pengguna, lihat `docs/ARCHITECTURE.md`. Perangkat target adalah laptop 2 core dengan grafis terintegrasi.

## Baca sebelum bekerja

1. `docs/PROGRESS.md`: posisi terakhir dan tugas berikutnya
2. `docs/PRD.md`: tujuan dan scope
3. `docs/RULES.md`: aturan wajib
4. `docs/IO_CONTRACT.md`: kartu tugas, input, dan output

Baca dokumen lain hanya jika tugas membutuhkannya:

| Jika mengerjakan | Baca |
|---|---|
| Combat, class, quest, kontrol | `docs/DESIGN.md` |
| Struktur kode | `docs/ARCHITECTURE.md` |
| File data atau save | `docs/SCHEMA.md` |
| Rekan dan petualang AI | `docs/AI_BEHAVIOR.md` |
| Tampilan | `docs/ART_BIBLE.md` |
| Model dan tekstur | `docs/ASSET_PIPELINE.md`, `docs/ASSET_LICENSES.md` |
| Tes | `docs/TEST_PLAN.md` |
| Commit dan pull request | `docs/GIT_WORKFLOW.md` |

## Urutan jika dokumen bertentangan

Permintaan terbaru pengguna → PRD → RULES → IO_CONTRACT → dokumen lainnya. Laporkan pertentangan tersebut, lalu usulkan perbaikan dokumennya.

## Cara kerja

1. Satu sesi untuk satu tugas.
2. Isi kartu tugas sebelum mengubah file.
3. Kerjakan satu langkah, jalankan tes, lalu lanjutkan.
4. Tampilkan pratinjau untuk perubahan yang terlihat.
5. Perbarui `docs/PROGRESS.md` di akhir sesi.

## Larangan

- Menganggap pilihan tampilan penting sudah final tanpa menunjukkannya kepada pengguna.
- Merge atau push langsung ke `main`.
- Mengubah file di luar kartu tugas.
- Mengarang hasil tes, performa, atau lisensi.
- Menambahkan fitur online, pembelian, atau telemetri.
