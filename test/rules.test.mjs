import test from 'node:test';
import assert from 'node:assert/strict';
import { gainXp, xpToNext, validName, newSave, upgrade, addItem, takeItem, count, LEVEL_CAP } from '../src/save.js';
import { SKILLS, ITEMS, blocked, spTotal, spUsed, levelFor, SKILL_MAX } from '../src/data.js';
import { stats } from '../src/stats.js';
import { EXCHANGES, INTENTS } from '../src/lines.js';
import { readFileSync } from 'node:fs';

test('nickname: 3 to 16 letters or numbers', () => {
  for (const ok of ['Abc', 'Aldric', 'A1b2C3', 'x'.repeat(16)]) assert.ok(validName(ok), ok);
  for (const bad of ['', 'ab', 'x'.repeat(17), 'a b c', 'Ald!', 'Zoë1', '<b>x']) assert.ok(!validName(bad), bad);
});
test('experience: levels go up in order and stop at the cap', () => {
  for (let l = 1; l < LEVEL_CAP; l++) assert.ok(xpToNext(l + 1) > xpToNext(l));
  const c = { level: 1, xp: 0 }; assert.equal(gainXp(c, xpToNext(1) - 1), 0); assert.equal(gainXp(c, 1), 1); assert.deepEqual(c, { level: 2, xp: 0 });
  gainXp(c, 1e9); assert.deepEqual(c, { level: LEVEL_CAP, xp: 0 });
});
test('new save: starter gear and every agreed slot', () => {
  const s = newSave('Aldric', { weapon: 'axe', bandana: false }, 'town.hearthmere'), e = s.player.equipment;
  assert.deepEqual(Object.keys(e), ['head', 'body', 'arms', 'thighs', 'feet', 'main_weapon', 'secondary_weapon', 'earrings', 'ring_left', 'ring_right', 'necklace']);
  assert.equal(e.main_weapon, 'item.wooden_axe'); assert.equal(e.head, null); assert.equal(s.player.skill_bars.length, 2); assert.ok(s.player.skill_bars.every((r) => r.length === 10));
});
test('conversations use known placeholders and answer in plain text', () => {
  for (const x of EXCHANGES) for (const [who, line] of x) { assert.match(who, /^[ab]$/); for (const [, k] of line.matchAll(/\{(\w+)\}/g)) assert.ok(['weapon', 'other', 'foe', 'level', 'name'].includes(k), k); }
  const s = { self: 'Petra', player: 'Aldric', playerLevel: 2, level: 5, weapon: 'great axe', mood: 0.5, foe: 'bog hound' };
  for (const [re, f] of INTENTS) { assert.ok(re instanceof RegExp); const t = f(s); assert.ok(t.length > 4 && !t.includes('undefined'), t); }
});
test('app manifest has what a browser needs to install the game', () => {
  const m = JSON.parse(readFileSync(new URL('../public/manifest.webmanifest', import.meta.url))); assert.ok(m.name && m.start_url && m.display); assert.ok(['192x192', '512x512'].every((s) => m.icons.some((i) => i.sizes === s)));
});
test('bag: stacks, runs out, and refuses what is not there', () => {
  const s = newSave('Aldric', { weapon: 'axe' }, 'town.hearthmere'); assert.equal(count(s, 'item.red_potion'), 5); addItem(s, 'item.red_potion', 2); assert.equal(count(s, 'item.red_potion'), 7);
  assert.ok(takeItem(s, 'item.red_potion', 7)); assert.equal(count(s, 'item.red_potion'), 0); assert.ok(!takeItem(s, 'item.red_potion')); assert.ok(!s.bag.some((b) => b.id === 'item.red_potion'));
});
test('stats grow with every level', () => {
  const p = newSave('Aldric', { weapon: 'hammer' }, 'town.hearthmere').player; let old = stats(p);
  for (p.level = 2; p.level <= LEVEL_CAP; p.level++) { const s = stats(p); for (const k of ['hp', 'mp', 'attack', 'magic', 'defense', 'resist', 'critical']) assert.ok(s[k] > old[k], k); old = s; }
});
test('saves from the first build are upgraded once and keep progress', () => {
  const c = upgrade({ version: 1, quest: 'return', side: 'bread', player: { name: 'Old', level: 5, xp: 9, appearance: { hair: 1, weapon: 'longsword' }, equipment: { main_weapon: 'item.wooden_longsword' }, skill_bars: [['skill.cleave', ...Array(9).fill(null)], Array(10).fill(null)] } });
  assert.equal(c.player.level, 5); assert.equal(c.quest, 'return'); assert.equal(c.player.appearance.hair, 4); assert.equal(count(c, 'item.warm_loaf'), 1); const again = upgrade(structuredClone(c)); assert.deepEqual(again, c);
});
test('skills and items have everything the windows need', () => {
  for (const [id, k] of Object.entries({ ...SKILLS, ...ITEMS })) { assert.match(id, /^(skill|item)\./); assert.ok(k.name && k.text && k.icon, id); }
  for (const k of Object.values(SKILLS)) assert.ok(['Active', 'Passive', 'Buff'].includes(k.type) && k.level >= 1 && k.level <= LEVEL_CAP);
});
test('skill points: order, level and SP all count', () => {
  const start = newSave('Aldric', { weapon: 'axe' }, 'town.hearthmere').player.skills; assert.deepEqual(start, { 'skill.cleave': 1 }); assert.equal(spTotal(1) - spUsed(start), 0);
  assert.match(blocked('skill.ground_slam', start, 1), /level 3/); assert.equal(blocked('skill.ground_slam', start, 3), null); assert.match(blocked('skill.ground_slam', {}, 3), /Cleave first/); assert.match(blocked('skill.cleave', { 'skill.cleave': SKILL_MAX }, 24), /Highest/);
  assert.match(blocked('skill.cleave', { 'skill.cleave': 1, 'skill.ground_slam': 4 }, 3), /No SP/); assert.ok(levelFor('skill.whirlwind', SKILL_MAX) <= LEVEL_CAP);
  for (const [id, k] of Object.entries(SKILLS)) { assert.equal(k.at.length, 2, id); if (k.from) assert.ok(SKILLS[k.from].branch === k.branch && SKILLS[k.from].at[1] < k.at[1] && SKILLS[k.from].level <= k.level, id); }
});
