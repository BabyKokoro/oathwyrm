/** Skills and items: names, numbers and small drawn icons. */
const line = (d, c = '#E9EEF0', w = 3) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`, fill = (d, c) => `<path d="${d}" fill="${c}"/>`;
const BLADE = fill('M7 28L24 11L30 6L25 12L8 30Z', '#E9EEF0');

export const SKILLS = {
  'skill.cleave': { at: [1, 0], name: 'Cleave', level: 1, branch: 'Warrior', type: 'Active', mp: 12, cooldown: 4, power: 2.2, ready: true, text: 'A wide cut that hits everyone in front of you. Longsword cuts twice through the air, great axe sweeps one broad arc, and great hammer breaks the ground.', icon: BLADE + line('M4 20C10 30 22 34 32 24', '#7FF0C0') },
  'skill.ground_slam': { at: [0, 1], from: 'skill.cleave', name: 'Ground Slam', level: 3, branch: 'Warrior', type: 'Active', mp: 16, cooldown: 8, power: 1.8, ready: true, text: 'Raise your weapon overhead and strike the ground. Everyone close to you is hurt and staggers.', icon: line('M18 4V20M12 15L18 22L24 15') + line('M4 28L12 26L18 31L25 26L32 29', '#FFC648') },
  'skill.shoulder_charge': { at: [2, 1], from: 'skill.cleave', name: 'Shoulder Charge', level: 5, branch: 'Warrior', type: 'Active', mp: 14, cooldown: 7, power: 1.6, ready: true, text: 'Rush forward with your shoulder and push enemies out of the way.', icon: line('M8 8L20 18L8 28') + line('M20 8L31 18L20 28', '#FF9B3D') },
  'skill.war_cry': { at: [0, 2], from: 'skill.ground_slam', name: 'War Cry', level: 8, branch: 'Warrior', type: 'Buff', mp: 20, cooldown: 40, ready: true, text: 'Raise your attack power for 15 seconds.', icon: fill('M6 14L18 9V27L6 22Z', '#E9EEF0') + line('M23 12C26 15 26 21 23 24M28 8C33 13 33 23 28 28', '#E8BC62') },
  'skill.iron_body': { at: [2, 2], from: 'skill.shoulder_charge', name: 'Iron Body', level: 10, branch: 'Warrior', type: 'Passive', mp: 0, cooldown: 0, ready: true, text: 'Raises your defense and makes you harder to stagger. Always active.', icon: line('M18 4L30 9V18C30 25 25 30 18 33C11 30 6 25 6 18V9Z') + line('M18 11V25M12 17H24', '#7CC7A2') },
  'skill.rising_slash': { at: [1, 2], from: 'skill.cleave', name: 'Rising Slash', level: 11, branch: 'Warrior', type: 'Active', mp: 18, cooldown: 9, power: 2.1, ready: true, text: 'Cut upwards and throw your target into the air.', icon: line('M7 30C20 30 29 21 29 6') + line('M22 11L29 5L33 13', '#7FF0C0') },
  'skill.whirlwind': { at: [1, 3], from: 'skill.rising_slash', name: 'Whirlwind', level: 14, branch: 'Warrior', type: 'Active', mp: 26, cooldown: 14, power: 0.9, hits: 4, ready: true, text: 'Spin with your weapon and hit everything around you.', icon: line('M18 18C18 14 24 14 24 19C24 26 11 26 11 17C11 7 29 7 30 19') + line('M6 24C9 31 18 34 26 30', '#7FF0C0') },
  'skill.twin_arc': { at: [1, 0], name: 'Twin Arc', level: 15, branch: 'Oathblade', type: 'Active', mp: 18, cooldown: 5, text: 'Two fast cuts in a row.', icon: line('M5 12C14 22 24 24 32 14') + line('M5 24C14 14 24 12 32 22', '#7FF0C0') },
  'skill.piercing_vow': { at: [1, 1], from: 'skill.twin_arc', name: 'Piercing Vow', level: 18, branch: 'Oathblade', type: 'Active', mp: 24, cooldown: 10, text: 'Lunge through a whole line of enemies.', icon: line('M4 18H30M23 11L31 18L23 25') + line('M8 10V26M14 12V24', '#7FF0C0', 2) },
  'skill.oathstorm': { at: [1, 2], from: 'skill.piercing_vow', name: 'Oathstorm', level: 22, branch: 'Oathblade', type: 'Active', mp: 40, cooldown: 24, text: 'A chain of cuts that grows longer while you keep hitting.', icon: line('M6 8L28 28M28 8L6 28M18 3V33') + line('M3 18H33', '#7FF0C0') },
  'skill.sunder': { at: [1, 0], name: 'Sunder', level: 15, branch: 'Warbreaker', type: 'Active', mp: 18, cooldown: 9, text: 'A crushing blow that lowers the defense of your target.', icon: line('M18 4L30 9V18C30 25 25 30 18 33C11 30 6 25 6 18V9Z') + line('M20 5L15 15L21 19L16 31', '#FF9B3D') },
  'skill.earthsplitter': { at: [1, 1], from: 'skill.sunder', name: 'Earthsplitter', level: 18, branch: 'Warbreaker', type: 'Active', mp: 26, cooldown: 12, text: 'Split the ground in a straight line and stagger everyone on it.', icon: line('M18 3V13') + line('M18 13L12 19L20 23L15 33M18 13L25 18L23 27', '#FFC648') },
  'skill.avalanche_swing': { at: [1, 2], from: 'skill.earthsplitter', name: 'Avalanche Swing', level: 22, branch: 'Warbreaker', type: 'Active', mp: 42, cooldown: 26, text: 'Hold the key to gather strength, then release one huge swing.', icon: line('M5 28C6 12 18 5 31 9') + fill('M24 3L34 9L25 17Z', '#FFC648') + line('M10 31H28') },
};
/** One tab per class tier. A tab opens only after the character really reached that class. */
export const TIERS = [{ name: 'Warrior', level: 1 }, { name: 'Advanced class', level: 15, paths: ['Oathblade', 'Warbreaker'] }, { name: 'Master class', level: 45 }, { name: 'Awakened', level: 90 }];
export const SKILL_MAX = 5;
/** Damage of a skill at a skill level. */
export const powerAt = (id, n) => (SKILLS[id].power ?? 0) * (1 + 0.12 * (Math.max(1, n) - 1));
/** Character level needed for a skill level. */
export const levelFor = (id, n) => SKILLS[id].level + 2 * (n - 1);
export const spTotal = (level) => 2 * level - 1;
export const spUsed = (skills) => Object.values(skills).reduce((a, b) => a + b, 0);
/** Why the next level of a skill cannot be learned yet, or null when it can. */
export function blocked(id, skills, level) {
  const k = SKILLS[id], n = (skills[id] ?? 0) + 1;
  if (!k.ready) return 'Not in this build yet'; if (n > SKILL_MAX) return 'Highest level'; if (level < levelFor(id, n)) return `Needs character level ${levelFor(id, n)}`;
  if (k.from && !skills[k.from]) return `Learn ${SKILLS[k.from].name} first`; if (spUsed(skills) >= spTotal(level)) return 'No SP left'; return null;
}
const bottle = (c) => fill('M14 5H22V11L28 22C30 28 26 32 18 32C10 32 6 28 8 22L14 11Z', '#D7E4E0') + fill('M11 20H25L27 24C28 28 25 30 18 30C11 30 8 28 9 24Z', c) + fill('M13 3H23V7H13Z', '#8A5A33');
export const ITEMS = {
  'item.red_potion': { name: 'Red potion', kind: 'Consumable', text: 'Restores 90 HP. Can be used again after 8 seconds.', heal: 90, cooldown: 8, icon: bottle('#C93A3A') },
  'item.blue_potion': { name: 'Blue potion', kind: 'Consumable', text: 'Restores 45 MP. Can be used again after 8 seconds.', mana: 45, cooldown: 8, icon: bottle('#3F78D0') },
  'item.warm_loaf': { name: 'Warm loaf', kind: 'Quest item', text: 'Hobb baked it for Wrenna. It still smells wonderful.', icon: fill('M4 22C4 13 12 10 18 10C24 10 32 13 32 22C32 27 28 28 18 28C8 28 4 27 4 22Z', '#C88B45') + line('M12 14L15 21M18 13L21 20M24 14L27 20', '#8A5A2B', 2) },
  'item.cloth_bandana': { name: 'Cloth bandana', kind: 'Helmet', text: 'Keeps the sweat out of your eyes.', icon: fill('M5 16C8 7 28 7 31 16L27 20C22 16 14 16 9 20Z', '#A04452') + fill('M26 18L33 24L27 27Z', '#7E3040') },
  'item.worn_tank_top': { name: 'Worn tank top', kind: 'Clothes', text: 'Thin, patched, and loved.', icon: fill('M9 5H13C14 11 22 11 23 5H27V14C27 17 29 18 29 18V32H7V18C7 18 9 17 9 14Z', '#D9D0BA') },
  'item.worn_crop_top': { name: 'Worn crop top', kind: 'Clothes', text: 'Cut short for the heat, and for running.', icon: fill('M9 7H13C14 14 22 14 23 7H27V15C27 18 29 19 29 19V26H7V19C7 19 9 18 9 15Z', '#D9D0BA') + line('M7 26H29', '#A89C80', 2) },
  'item.worn_gloves': { name: 'Worn gloves', kind: 'Gloves', text: 'Borrowed. Someone wrote a name inside.', icon: fill('M11 33V20L6 14L9 11L13 15V6H17V14H19V5H23V15H25V8H28V22L25 33Z', '#7A5636') },
  'item.short_trousers': { name: 'Short trousers', kind: 'Pants', text: 'Good for running.', icon: fill('M7 6H29L31 28H20L18 15L16 28H5Z', '#8D8069') },
  'item.old_sandals': { name: 'Old sandals', kind: 'Shoes', text: 'They have walked further than you have.', icon: fill('M4 26C10 22 24 22 32 26C32 30 28 31 18 31C8 31 4 30 4 26Z', '#6B4526') + line('M10 24C13 14 22 14 26 24M18 17V24', '#A67A4B') },
  'item.wooden_longsword': { name: 'Wooden longsword', kind: 'Main weapon', text: 'Quick and light. Made for practice.', icon: fill('M9 25L26 6L31 4L30 9L12 28Z', '#C08B4C') + line('M7 21L15 29M5 32L10 27', '#6D4524') },
  'item.wooden_axe': { name: 'Wooden great axe', kind: 'Main weapon', text: 'Wide swings. Give it room.', icon: line('M7 32L27 8', '#6D4524') + fill('M20 5C28 3 34 9 32 18L24 12Z', '#C08B4C') },
  'item.wooden_hammer': { name: 'Wooden great hammer', kind: 'Main weapon', text: 'Slow, heavy, and very convincing.', icon: line('M7 32L23 13', '#6D4524') + fill('M14 9L22 2L33 14L25 21Z', '#C08B4C') },
};
export const lookup = (id) => SKILLS[id] ?? ITEMS[id];
export const EQUIP = [['Helmet', 'head'], ['Clothes', 'body'], ['Gloves', 'arms'], ['Pants', 'thighs'], ['Shoes', 'feet'], ['Main weapon', 'main_weapon'], ['Secondary weapon', 'secondary_weapon']];
export const ACCESSORIES = [['Earrings', 'earrings'], ['Ring, left', 'ring_left'], ['Ring, right', 'ring_right'], ['Necklace', 'necklace']];
