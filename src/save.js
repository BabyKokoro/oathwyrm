const KEY = 'oathwyrm.save';
export const VERSION = 1;
export const xpToNext = (level) => Math.round(60 * level ** 1.5) + 40;
export const LEVEL_CAP = 24;

let memory = null; // used when the browser refuses storage
export function load() {
  try {
    const raw = localStorage.getItem(KEY) ?? localStorage.getItem(KEY + '.bak');
    const data = raw ? JSON.parse(raw) : memory;
    return data && data.version === VERSION && data.player?.name ? data : null;
  } catch { return memory; }
}
export function store(data) {
  memory = data;
  try {
    const old = localStorage.getItem(KEY);
    if (old) localStorage.setItem(KEY + '.bak', old);
    localStorage.setItem(KEY, JSON.stringify(data));
    return true;
  } catch { return false; }
}
export function erase() { memory = null; try { localStorage.removeItem(KEY); localStorage.removeItem(KEY + '.bak'); } catch { /* storage blocked */ } }

export function newSave(name, look, town) {
  return {
    version: VERSION, created_at: new Date().toISOString(), game_day: 1, home_town: town, tutorial_done: false, quest: 'oathkeeper', met: [], gold: 0,
    player: {
      name, class_id: 'class.warrior', level: 1, xp: 0, appearance: look,
      equipment: { head: look.bandana ? 'item.cloth_bandana' : null, body: 'item.worn_tank_top', arms: 'item.worn_gloves', thighs: 'item.short_trousers', feet: 'item.old_sandals', main_weapon: 'item.wooden_' + look.weapon, secondary_weapon: null, earrings: null, ring_left: null, ring_right: null, necklace: null },
      skill_bars: [['skill.cleave', ...Array(9).fill(null)], Array(10).fill(null)],
    },
  };
}
/** Adds XP, returns how many levels were gained. */
export function gainXp(c, amount) {
  let ups = 0;
  if (c.level >= LEVEL_CAP) return 0;
  c.xp += amount;
  while (c.level < LEVEL_CAP && c.xp >= xpToNext(c.level)) { c.xp -= xpToNext(c.level); c.level++; ups++; }
  if (c.level >= LEVEL_CAP) c.xp = 0;
  return ups;
}
export const validName = (n) => /^[A-Za-z0-9]{3,16}$/.test(n);
