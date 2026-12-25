import test from 'node:test';
import assert from 'node:assert/strict';
import { gainXp, xpToNext, validName, newSave, LEVEL_CAP } from '../src/save.js';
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
