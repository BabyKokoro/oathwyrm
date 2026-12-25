const KEY = 'oathwyrm.characters', OLD = 'oathwyrm.save';
export const VERSION = 2, MAX_CHARACTERS = 4, BAG_SIZE = 40;
export const xpToNext = (level) => Math.round(60 * level ** 1.5) + 40;
export const LEVEL_CAP = 24;

let memory = null; // used when the browser refuses storage
const fresh = () => ({ version: VERSION, last: 0, characters: [] });
/** Brings a character from an older build up to date. */
export function upgrade(c) {
  const p = c.player, e = p.equipment ?? {};
  p.equipment = Object.fromEntries(['head', 'body', 'arms', 'thighs', 'feet', 'main_weapon', 'secondary_weapon', 'earrings', 'ring_left', 'ring_right', 'necklace'].map((k) => [k, e[k] ?? null]));
  p.equipment.main_weapon ??= 'item.wooden_' + (p.appearance.weapon ?? 'longsword');
  if (p.appearance.body === 'f' && p.equipment.body === 'item.worn_tank_top') p.equipment.body = 'item.worn_crop_top';
  c.bag ??= [{ id: 'item.red_potion', n: 5 }, { id: 'item.blue_potion', n: 5 }];
  p.skill_bars ??= [['skill.cleave', ...Array(9).fill(null)], Array(10).fill(null)];
  if (c.version !== VERSION) { p.skill_bars[0][8] ??= 'item.red_potion'; p.skill_bars[0][9] ??= 'item.blue_potion'; if (c.side === 'bread' && !c.bag.some((b) => b.id === 'item.warm_loaf')) c.bag.push({ id: 'item.warm_loaf', n: 1 }); }
  if (c.version !== VERSION && c.player.appearance.styles !== 2) { const a = p.appearance; a.hair = [0, 4, 1][a.hair] ?? 1; a.styles = 2; }
  p.skills ??= { 'skill.cleave': 1 }; p.path ??= null;
  delete c.companions; c.version = VERSION; c.gold ??= 0;
  return c;
}
export function load() {
  try {
    const raw = localStorage.getItem(KEY) ?? localStorage.getItem(KEY + '.bak');
    let all = raw ? JSON.parse(raw) : memory;
    if (!all) { const one = JSON.parse(localStorage.getItem(OLD) ?? 'null'); if (one?.player?.name) all = { ...fresh(), characters: [one] }; }
    if (!all || !Array.isArray(all.characters)) return fresh();
    return { version: VERSION, last: all.last ?? 0, characters: all.characters.filter((c) => c?.player?.name).slice(0, MAX_CHARACTERS).map(upgrade) };
  } catch { return memory ?? fresh(); }
}
export function store(all) {
  memory = all;
  try {
    const old = localStorage.getItem(KEY); if (old) localStorage.setItem(KEY + '.bak', old);
    localStorage.setItem(KEY, JSON.stringify(all)); localStorage.removeItem(OLD);
    return true;
  } catch { return false; }
}
export function newSave(name, look, town) {
  return upgrade({
    created_at: new Date().toISOString(), saved_at: new Date().toISOString(), game_day: 1, home_town: town, tutorial_done: false, quest: 'oathkeeper', met: [], gold: 0,
    player: {
      name, class_id: 'class.warrior', level: 1, xp: 0, appearance: { ...look, styles: 2 },
      equipment: { head: look.bandana ? 'item.cloth_bandana' : null, body: look.body === 'f' ? 'item.worn_crop_top' : 'item.worn_tank_top', arms: 'item.worn_gloves', thighs: 'item.short_trousers', feet: 'item.old_sandals', main_weapon: 'item.wooden_' + look.weapon },
    },
  });
}
export const count = (save, id) => save.bag.reduce((n, b) => n + (b.id === id ? b.n : 0), 0);
export function addItem(save, id, n = 1) { const b = save.bag.find((x) => x.id === id); if (b) b.n += n; else if (save.bag.length < BAG_SIZE) save.bag.push({ id, n }); else return false; return true; }
export function takeItem(save, id, n = 1) { const b = save.bag.find((x) => x.id === id); if (!b || b.n < n) return false; b.n -= n; if (!b.n) save.bag.splice(save.bag.indexOf(b), 1); return true; }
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
