import { WEAPONS } from './weapons.js';

/** Every number shown in the character window, worked out from level and gear. */
export function stats(player) {
  const L = player.level, w = WEAPONS[(player.equipment.main_weapon ?? '').replace('item.wooden_', '')] ?? { damage: 4 };
  const iron = 1 + 0.06 * (player.skills?.['skill.iron_body'] ?? 0);
  return {
    hp: 160 + 38 * L, mp: 60 + 9 * L,
    attack: w.damage + 3 * L, magic: 4 + L, defense: Math.round((6 + 2 * L) * iron), resist: 4 + Math.round(1.5 * L),
    critical: 5 + 0.3 * L, critDamage: 150, paralyze: w.paralyze ?? 0, stagger: w.stagger ?? 0, finalDamage: 0,
    attackSpeed: Math.round((w.pace ?? 1) * 100), moveSpeed: 100, hpRegen: +(1 + 0.25 * L).toFixed(1), mpRegen: +(2.4 + 0.2 * L).toFixed(1),
  };
}
/** One number for how strong a character is. Guilds and parties look at it. */
export const battlePower = (s) => Math.round(s.attack * 9 + s.magic * 3 + s.defense * 5 + s.resist * 4 + s.hp * 0.5 + s.mp * 0.4 + s.critical * 6 + s.paralyze * 4 + s.stagger * 3);
const range = (v) => `${Math.floor(v * 0.92)}-${Math.ceil(v * 1.08)}`;
/** Groups of the character window. */
export const STAT_GROUPS = [
  ['Special Attack Info', [['Critical', (s) => s.critical.toFixed(1) + '%'], ['Critical Damage', (s) => s.critDamage + '%'], ['Stun', (s) => s.stagger + '%'], ['Paralyze', (s) => s.paralyze + '%'], ['Final Damage', (s) => s.finalDamage + '%']]],
  ['Basic Info', [['Attack Power', (s) => range(s.attack)], ['Magic Attack', (s) => range(s.magic)], ['Defense', (s) => s.defense], ['Magic Defense', (s) => s.resist], ['Attack Speed', (s) => s.attackSpeed + '%'], ['Move Speed', (s) => s.moveSpeed + '%']]],
];
