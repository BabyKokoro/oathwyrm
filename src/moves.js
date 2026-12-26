/**
 * Timing of every attack, in seconds of its clip. `from` the blade starts to cut, `hits` it lands, `to` the cut ends, `next` another move may begin, `end` the body is back in its stance.
 * `light` attacks only need the upper body, so the legs may walk, stand or jump meanwhile. `lunge` is how fast the attacker may close a gap to the target.
 */
export const MOVES = {
  sword1: { from: 0.12, hits: [0.21], to: 0.33, next: 0.36, end: 0.62, lunge: 3.2, power: 1, light: true },
  sword2: { from: 0.1, hits: [0.2], to: 0.32, next: 0.36, end: 0.6, lunge: 3, power: 1, light: true },
  thrust: { from: 0.12, hits: [0.23], to: 0.35, next: 0.4, end: 0.64, lunge: 3.6, power: 1.15, more: 0.35, half: 0.6, light: true },
  sword3: { from: 0.12, hits: [0.22], to: 0.34, next: 0.38, end: 0.64, lunge: 3, power: 1.15, light: true },
  sword4: { from: 0.17, hits: [0.25, 0.46], to: 0.58, next: 0.72, end: 0.93, lunge: 2.6, power: 0.95, half: 3.2, last: true },
  axe1: { from: 0.2, hits: [0.33], to: 0.46, next: 0.54, end: 0.88, lunge: 2.8, power: 1.1, light: true },
  axe2: { from: 0.27, hits: [0.42], to: 0.56, next: 0.64, end: 0.96, lunge: 2.8, power: 1.2, half: 1.25, light: true },
  axe_chop: { from: 0.22, hits: [0.41], to: 0.5, next: 0.6, end: 0.92, lunge: 2.6, power: 1.35, slam: 0.3, light: true },
  axe3: { from: 0.25, hits: [0.38, 0.62], to: 0.8, next: 1.0, end: 1.32, lunge: 2.4, power: 1.15, half: 3.2, last: true },
  hammer1: { from: 0.3, hits: [0.45], to: 0.52, next: 0.64, end: 0.96, lunge: 2.6, power: 1.3, slam: 0.35, light: true },
  hammer2: { from: 0.2, hits: [0.33], to: 0.46, next: 0.56, end: 0.94, lunge: 2.6, power: 1.2, light: true },
  hammer3: { from: 0.22, hits: [0.38, 0.83], to: 0.9, next: 1.12, end: 1.46, lunge: 2.2, power: 1.3, half: 3.2, slam: 0.8, last: true },
  air_sword: { from: 0.1, hits: [0.21], to: 0.32, next: 0.4, end: 0.5, lunge: 0, power: 1.2, more: 0.3, light: true, air: true },
  air_heavy: { from: 0.15, hits: [0.31], to: 0.38, next: 0.46, end: 0.56, lunge: 0, power: 1.4, more: 0.3, light: true, air: true },
  // right click, one for each kind of weapon
  riposte: { from: 0.1, hits: [0.22], to: 0.34, next: 0.46, end: 0.74, lunge: 4.2, power: 1.6, more: 0.4, half: 1, special: true },
  hook: { from: 0.2, hits: [0.42], to: 0.6, next: 0.7, end: 0.98, lunge: 2.4, power: 1.2, more: 0.4, special: true, pull: true },
  slam: { from: 0.36, hits: [0.5], to: 0.58, next: 0.82, end: 1.1, lunge: 2.6, power: 1.9, more: 0.1, half: 1, special: true, slam: 0.55 },
  // skills
  cleave: { clip: (w) => (w === 'longsword' ? 'cleave_sword' : 'cleave_axe'), from: 0.18, hits: [0.34], to: 0.72, next: 0.88, end: 1.1, lunge: 3, skill: true, reach: 3.4, half: 1.35, look: 'cleave' },
  ground_slam: { clip: 'slam', from: 0.36, hits: [0.5], to: 0.58, next: 0.84, end: 1.1, lunge: 2.4, skill: true, reach: 3.7, half: 3.2, slam: 1 },
  shoulder_charge: { clip: 'charge', from: 0.18, hits: [0.28, 0.38, 0.5], to: 0.56, next: 0.66, end: 0.9, lunge: 0, skill: true, reach: 1.7, half: 1.2, once: true, look: 'charge' },
  war_cry: { clip: 'cry', from: 2, hits: [0.42], to: 1, next: 1.05, end: 1.38, lunge: 0, skill: true, reach: 0, look: 'cry' },
  rising_slash: { clip: 'rise', from: 0.18, hits: [0.3], to: 0.44, next: 0.72, end: 1, lunge: 3, skill: true, reach: 2.9, half: 0.9, look: 'rise' },
  whirlwind: { clip: 'whirl', from: 0.2, hits: [0.32, 0.6, 0.9, 1.2], to: 1.36, next: 1.5, end: 1.78, lunge: 0, skill: true, reach: 2.9, half: 3.2, look: 'whirl', drift: 2.2 },
};
export const clipOf = (name, weapon) => { const c = MOVES[name].clip ?? name; return typeof c === 'function' ? c(weapon) : c; };
/** How fast the legs go while a light attack is under way. */
export const STRIDE = { longsword: 2.3, axe: 1.9, hammer: 1.6 };
