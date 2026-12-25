# SCHEMA: struktur data

## 1. Aturan umum

- Format JSON, UTF-8, nama field `snake_case` dalam bahasa Inggris.
- Setiap entri memiliki `id` unik berbentuk `jenis.nama`, misalnya `skill.cleave`.
- `id` yang sudah masuk rilis tidak boleh diganti karena dipakai oleh save.
- Teks yang dilihat pemain memakai bahasa Inggris.
- Waktu dalam detik, jarak dalam meter, persentase sebagai 0 sampai 1.

## 2. Class

```json
{
  "id": "class.oathblade",
  "name": "Oathblade",
  "tier": "advanced",
  "required_level": 15,
  "parent": "class.warrior",
  "weapons": ["longsword"],
  "growth": {"hp": 42, "attack": 6, "defense": 2, "stamina": 1},
  "skills": ["skill.twin_arc", "skill.piercing_vow", "skill.oathstorm"],
  "ultimate": null
}
```

| Field | Aturan |
|---|---|
| `tier` | `base`, `advanced`, `tier3`, atau `awakening` |
| `required_level` | 1, 15, 45, atau 90 sesuai `tier` |
| `parent` | `null` hanya untuk `base` |
| `weapons` | Senjata yang boleh dipakai. Warrior: semua. Oathblade: `longsword`. Warbreaker: `great_axe` dan `great_hammer` |
| `ultimate` | Diisi saat batas level mencapai 40 |

## 3. Skill

```json
{
  "id": "skill.cleave",
  "name": "Cleave",
  "description": "A wide swing that hits everyone in front of you.",
  "class_id": "class.warrior",
  "required_level": 1,
  "kind": "active",
  "cooldown": 4.0,
  "stamina_cost": 15,
  "effects": [
    {"type": "damage", "multiplier": 1.4, "shape": "cone", "range": 3.0, "angle": 120, "poise": 20}
  ]
}
```

`kind`: `active`, `passive`, `ultimate`, atau `awakening`.
`effects.type`: `damage`, `buff`, `debuff`, `heal`, `move`, atau `taunt`.

## 4. Item

```json
{
  "id": "item.old_oath_blade",
  "name": "Old Oath Blade",
  "slot": "main_weapon",
  "weapon_type": "longsword",
  "rarity": "common",
  "required_level": 1,
  "stats": {"attack": 12},
  "model": "res://assets/weapons/old_oath_blade.glb"
}
```

`slot`: `head`, `body`, `arms`, `thighs`, `feet`, `main_weapon`, `secondary_weapon`, `earrings`, `ring_left`, `ring_right`, atau `necklace`. Item costume memakai `"costume": true` dengan slot yang sama, ditambah `decal` dan `wings`. Untuk Warrior, `secondary_weapon` berisi `gauntlet`. Costume tidak boleh memiliki `stats`.

## 5. Enemy

```json
{
  "id": "enemy.mire_hound",
  "name": "Mire Hound",
  "level": 3,
  "stats": {"hp": 90, "attack": 9, "defense": 4, "poise": 30},
  "attacks": [
    {"id": "bite", "windup": 0.6, "multiplier": 1.0, "range": 1.8, "cooldown": 2.0}
  ],
  "xp": 14,
  "loot_table": "loot.mire_common"
}
```

`windup` minimal 0,4 detik agar serangan dapat dibaca pemain.

## 6. Quest

```json
{
  "id": "quest.side.net_full_of_trouble",
  "name": "A net full of trouble",
  "kind": "side",
  "required_level": 2,
  "requires": [],
  "steps": [
    {"type": "collect", "target": "item.fish_crate", "count": 3, "text": "Fish crates found"},
    {"type": "talk", "target": "npc.innkeeper", "count": 1, "text": "Speak with the innkeeper"}
  ],
  "rewards": {"xp": 60, "gold": 40, "items": []}
}
```

`kind`: `main`, `side`, atau `daily`. `steps.type`: `talk`, `collect`, `defeat`, `reach`, atau `clear`.

## 7. Dungeon

```json
{
  "id": "dungeon.sunken_chapel",
  "name": "Sunken Chapel",
  "kind": "dungeon",
  "recommended_level": 3,
  "stages": [
    {"scene": "res://scenes/dungeons/sunken_chapel_1.tscn", "goal": "defeat_all", "max_active_enemies": 6}
  ],
  "boss": "enemy.chapel_warden"
}
```

`kind`: `dungeon` atau `lair`.

## 8. Karakter

Struktur yang sama dipakai pemain dan rekan. Field `ai` hanya dimiliki rekan.

```json
{
  "id": "companion.ysolde",
  "name": "Ysolde",
  "class_id": "class.warrior",
  "level": 2,
  "xp": 35,
  "appearance": {"hair_style": "long", "hair_color": "#A8322D", "skin_color": "#F0C6A0", "cloth_color": "#7E2B3F"},
  "equipment": {"head": null, "body": "item.worn_tank_top", "arms": "item.worn_gloves", "thighs": "item.short_trousers", "feet": "item.old_sandals", "main_weapon": "item.wooden_longsword", "secondary_weapon": null, "earrings": null, "ring_left": null, "ring_right": null, "necklace": null},
  "skill_bars": [
    ["skill.cleave", null, null, null, null, null, null, null, null, null],
    [null, null, null, null, null, null, null, null, null, null]
  ],
  "guild_id": null,
  "ai": {
    "personality": {"bravery": 0.8, "caution": 0.2, "kindness": 0.5, "patience": 0.2, "ambition": 0.7},
    "relationship": {"player": 10},
    "memories": [
      {"event": "rescued_by_player", "day": 2, "place": "dungeon.sunken_chapel", "importance": 0.9}
    ]
  }
}
```

| Field | Rentang |
|---|---|
| `skill_bars` | Tepat 2 baris berisi 10 slot. Urutan slot: tombol 1 sampai 9, lalu 0 |
| `guild_id` | `null` jika belum bergabung dengan guild |
| `personality.*` | 0 sampai 1 |
| `relationship.*` | -100 sampai 100 |
| `memories` | Maksimal 50 per karakter |
| `importance` | 0 sampai 1 |

### Guild

Struktur awal, dapat berubah setelah cara kerja guild disepakati.

```json
{
  "id": "guild.lakeside_oath",
  "name": "Lakeside Oath",
  "emblem": {"shape": "round", "symbol": "wyrm", "primary_color": "#1E6B4A", "secondary_color": "#D9A441"},
  "leader": "player",
  "members": ["companion.ysolde"]
}
```

## 9. Baris dialog

```json
{
  "id": "line.ysolde.rescue_thanks_1",
  "speaker": "companion.ysolde",
  "topic": "last_battle",
  "tone": ["friendly", "neutral"],
  "conditions": {"memory": "rescued_by_player", "relationship_min": 0},
  "text": "You turned back for me in the {place}. I will not forget it."
}
```

## 10. Tips loading

```json
{"id": "tip.companion_memory", "text": "Companions remember who came back for them.", "min_level": 1}
```

## 11. Save

```json
{
  "version": 1,
  "created_at": "2026-12-25T14:00:00+07:00",
  "game_day": 2,
  "home_town": "town.hearthmere",
  "current_town": "town.hearthmere",
  "tutorial_done": true,
  "gold": 120,
  "player": {},
  "companions": [],
  "inventory": [{"item_id": "item.fish_crate", "count": 1, "upgrade": 0}],
  "quests": {"active": [], "completed": [], "daily": []}
}
```

`player` dan `companions` memakai struktur karakter pada bagian 8.

## 12. Pemeriksaan otomatis

Alat validasi menolak data jika ada `id` ganda, rujukan ke `id` yang tidak ada, angka di luar rentang, skill dengan level di luar class-nya, costume berstatistik, atau teks pemain yang kosong.

## Save di prototipe browser

Disimpan di `localStorage` dengan kunci `oathwyrm.characters`, ditambah cadangan `.bak`.

```json
{"version": 2, "last": 0, "characters": [{"player": {}, "bag": [{"id": "item.red_potion", "n": 5}], "gold": 0, "quest": "meet", "world": {}}]}
```

- `characters` berisi paling banyak 4 karakter. Setiap karakter memiliki dunia dan ingatan petualang sendiri.
- `skill_bars` berisi 2 baris, masing-masing 10 slot. Isinya id skill, id item, atau `null`.
- `skills` berisi level setiap skill, misalnya `{"skill.cleave": 1}`. `path` berisi nama advanced class, atau `null`.
- Save versi 1 (`oathwyrm.save`) dinaikkan otomatis menjadi versi 2.
