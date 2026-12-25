# Source art

Scripts that build the target images in `docs/preview/`. They need Blender 5.3 as a Python module (`bpy`) and NumPy.

| Folder | Builds |
|---|---|
| `town/` | Hearthmere, with the Warrior and two companions |
| `hero/` | The Warrior: body, hair, armour, weapons, and the hall background |
| `logo/` | The Oathwyrm mark as SVG |

## Human base model

`hero/human.py` reads the CC0 base mesh, shape targets, skeleton, and weights from MPFB2. They are not copied into this repository.

```bash
git clone --depth 1 https://github.com/makehumancommunity/mpfb2.git
export MPFB_DATA=/path/to/mpfb2/src/mpfb/data
```

## Build

```bash
cd source_art/town && CAM=1 SPP=64 PC=100 EXP=.5 OUT=street.png python3 scene.py
cd source_art/hero && python3 batch.py full
```

`CAM=1` is the town road and `CAM=2` is the square.

These scenes are high-detail targets. They are not game-ready: the game needs lighter models that follow the limits in `docs/IO_CONTRACT.md`.

## Aset yang dipakai di dalam game (`game/`)

| Skrip | Hasil |
|---|---|
| `char.py`, `export.py`, `bvh.py`, `tex.py` | `char_m.glb`, `char_f.glb`, tekstur kulit, mata, rambut, dan kain |
| `textures.py` | Tekstur tanah, batu, kayu, atap, dan daun |
| `zone.py` | Pembuat bangunan, pohon, dan cahaya yang dihitung di awal |
| `town.py`, `train.py` | Hearthmere dan tempat latihan |
| `sky.py` | Langit dan pegunungan |

Butuh Python dengan paket `bpy`, data MPFB2 (`MPFB_DATA`), dan rekaman gerak CMU dalam format BVH (`CMU_MOCAP`). Hasilnya masuk ke `source_art/game/out/`, lalu disalin ke `public/assets/`. Setelah itu jalankan `node tools/make-lods.mjs`.
