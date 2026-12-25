# ARCHITECTURE: susunan sistem

## 1. Prinsip

1. **Logika terpisah dari tampilan.** Rumus combat, XP, quest, dan AI dapat dites tanpa membuka layar.
2. **Isi game adalah data.** Menambah skill atau item tidak memerlukan kode baru jika efeknya sudah tersedia.
3. **Ringan untuk CPU 2 core.** Pekerjaan berat dibagi ke beberapa frame.
4. **Modul berbicara lewat sinyal**, bukan saling memanggil langsung.

## 2. Lapisan

```mermaid
flowchart TD
    UI[ui: menu dan HUD] --> GAME[game: scene, karakter, kamera]
    GAME --> CORE[core: aturan murni]
    AI[ai: keputusan dan memori] --> CORE
    GAME --> AI
    CORE --> DATA[data: file JSON]
    SAVE[save: simpan dan muat] --> CORE
```

Arah panah berarti "bergantung pada". `core` tidak boleh mengenal `game` atau `ui`.

## 3. Struktur folder

```text
oathwyrm/
  AGENTS.md  CLAUDE.md  README.md
  docs/                 dokumen proyek
  project.godot
  src/
    core/               combat, xp, inventory, quest, class
    ai/                 utility, kepribadian, memori, dialog
    game/               player, companion, enemy, kamera, dungeon
    save/               simpan, muat, migrasi
    ui/                 loading, pembuatan karakter, HUD, menu
  data/                 class, skill, item, enemy, quest, dialog
  scenes/               kota, dungeon, layar
  assets/               model .glb, tekstur, audio
  source_art/           .blend dan skrip pembuat model
  tests/                tes otomatis
  tools/                validasi data dan pratinjau
```

## 4. Layanan global

| Nama | Tugas |
|---|---|
| `EventBus` | Sinyal antarmodul |
| `DataRegistry` | Memuat dan memvalidasi file data |
| `GameState` | Karakter, rekan, hari game, dan progres aktif |
| `SaveManager` | Simpan, muat, cadangan, dan migrasi |
| `SceneRouter` | Perpindahan scene dan layar loading |
| `Settings` | Grafis, suara, dan tombol |

Tidak ada layanan global baru tanpa catatan di `DECISIONS.md`.

## 5. Status aplikasi

```mermaid
stateDiagram-v2
    [*] --> Boot
    Boot --> CreateCharacter: belum ada karakter
    Boot --> CharacterSelect: sudah ada karakter
    CreateCharacter --> TownSelect
    TownSelect --> Tutorial
    Tutorial --> Town
    CharacterSelect --> Town
    Town --> Dungeon
    Dungeon --> Town
    Town --> CharacterSelect
```

Setiap perpindahan melewati `SceneRouter`, sehingga layar loading dan tips selalu konsisten.

## 6. Aliran satu serangan

1. `game` membaca tombol atau keputusan AI.
2. `core/combat` memeriksa stamina, cooldown, dan sasaran.
3. `core/combat` menghitung hasil dan mengembalikannya sebagai data.
4. `EventBus` mengirim `damage_dealt`.
5. `game` memutar animasi, `ui` menampilkan angka, dan `ai/memory` mencatat jika penting.

Pemain, rekan, dan musuh melewati jalur yang sama. Rekan AI tidak memiliki rumus khusus.

## 7. Aturan performa

| Bagian | Aturan |
|---|---|
| Keputusan AI | 5 kali per detik, bergiliran antar karakter |
| Pencarian jalur | Maksimal 2 permintaan per frame |
| Musuh aktif | Maksimal 6 pada layar, sisanya menunggu |
| Petualang di luar layar | Disimulasikan sebagai data, tanpa model 3D |
| Efek dan proyektil | Memakai ulang objek |
| Cahaya | Baked, 1 cahaya dinamis utama |

Angka diperbarui setelah uji performa di laptop.

## 8. Save

- Format JSON di folder `user://saves/`.
- Ditulis ke file sementara, diperiksa, baru mengganti file utama.
- Dua cadangan terakhir disimpan.
- Setiap save memiliki `version`. Versi lama dinaikkan lewat migrasi bertahap.
- File save dibaca sebagai data dan tidak pernah dijalankan sebagai kode.

## 9. Titik perluasan

| Antarmuka | Sekarang | Nanti |
|---|---|---|
| `DialogueProvider` | Dialog tertulis dinamis | LLM lokal |
| `ClassTree` | 2 tahap aktif | 4 tahap |
| `Encounter` | Dungeon | Dragon Lair |
| `Traversal` | Jalan dan lari | Tunggangan |
