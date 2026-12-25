# WORKFLOW: diagram alir

GitHub menampilkan diagram di bawah ini secara otomatis.

## 1. Tahap pengerjaan

```mermaid
flowchart TD
    A[Kesepakatan dan PRD] --> B[Dokumen inti lengkap]
    B --> C[Repositori GitHub dan proyek Godot kosong]
    C --> D[Uji performa di laptop]
    D --> E{Minimal 30 fps?}
    E -- Tidak --> F[Turunkan batas aset atau ganti renderer]
    F --> D
    E -- Ya --> G[Prototipe combat dengan bentuk kotak]
    G --> H{Combat terasa enak?}
    H -- Belum --> G
    H -- Ya --> I[Rekan AI: combat, level, class]
    I --> J[Memori, hubungan, dan dialog]
    J --> K[Aset visual akhir]
    K --> L[Kota, dungeon 3 stage, dan boss]
    L --> M[v0.1: level 1 sampai 24]
    M --> N[Bahas dan kunci isi versi berikutnya]
    N --> O[Kerjakan versi berikutnya]
    O --> N
```

## 2. Alur satu sesi

```mermaid
flowchart TD
    A[Baca PROGRESS.md] --> B[Isi kartu tugas: input, output, batas, tes]
    B --> C{Masih dalam scope?}
    C -- Tidak --> D[Tanya pengguna]
    D --> B
    C -- Ya --> E[Kerjakan satu langkah]
    E --> F[Jalankan tes]
    F --> G{Lulus?}
    G -- Tidak --> H{Sudah 3 kali gagal?}
    H -- Belum --> E
    H -- Sudah --> D
    G -- Ya --> P{Masih ada langkah?}
    P -- Ya --> E
    P -- Tidak --> I[Tampilkan pratinjau]
    I --> J{Pengguna setuju?}
    J -- Revisi --> E
    J -- Setuju --> K[Claude: commit, push, pull request]
    K --> L[Pengguna: review dan merge]
    L --> M[Perbarui PROGRESS.md]
```

## 3. Alur pertama kali bermain

```mermaid
flowchart TD
    A[Buka aplikasi] --> B[Loading: logo, bar, dan tips]
    B --> C{Sudah punya karakter?}
    C -- Belum --> D[Isi nickname]
    D --> E[Pilih class]
    E --> F[Kustomisasi karakter]
    F --> G[Pilih kota asal]
    G --> H[Loading screen]
    H --> I[Tutorial singkat]
    I --> J[Pindah ke kota]
    C -- Sudah --> K[Pilih karakter]
    K --> J
    J --> L[Main quest, daily quest, side quest]
```

## 4. Alur bermain utama

```mermaid
flowchart TD
    A[Kota] --> B[NPC, equipment, dan rekan]
    B --> C[Pilih quest]
    C --> D[Stage dungeon]
    D --> E{Party bertahan?}
    E -- Tidak --> A
    E -- Ya --> F{Stage terakhir?}
    F -- Belum --> D
    F -- Ya --> G[Boss]
    G --> H{Menang?}
    H -- Tidak --> A
    H -- Ya --> I[Loot dan XP untuk pemain dan rekan]
    I --> J{Ada yang mencapai level 15?}
    J -- Ya --> K[Pilih class Advanced]
    J -- Tidak --> L[Simpan progres]
    K --> L
    L --> A
```

## 5. Cara rekan AI mengambil keputusan

```mermaid
flowchart LR
    A[Situasi: HP, posisi, musuh] --> D[Beri skor setiap aksi]
    B[Kepribadian] --> D
    C[Memori dan hubungan] --> D
    D --> E[Pilih aksi dengan sedikit variasi]
    E --> F[Serang, hindar, lindungi, atau mundur]
    F --> G[Hasil kejadian]
    G --> C
    G --> A
```

## 6. Tahap class

```mermaid
flowchart TD
    A[Level 1: Warrior] --> B[Level 15: Oathblade, pedang]
    A --> C[Level 15: Warbreaker, great axe atau great hammer]
    B -- Ultimate level 40 --> D[Level 45: A1]
    B -- Ultimate level 40 --> E[Level 45: A2]
    C -- Ultimate level 40 --> F[Level 45: B1]
    C -- Ultimate level 40 --> G[Level 45: B2]
    D --> H[Level 90: Awakening A1]
    E --> I[Level 90: Awakening A2]
    F --> J[Level 90: Awakening B1]
    G --> K[Level 90: Awakening B2]
```

Rilis pertama berhenti di level 24, sehingga hanya memuat Warrior dan kedua class Advanced.
