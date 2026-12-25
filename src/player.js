import * as THREE from 'three';
import { Character } from './character.js';
import { WEAPONS } from './weapons.js';
import { SKILLS, ITEMS, powerAt } from './data.js';
import { stats } from './stats.js';
import { takeItem } from './save.js';
import { makeShadow } from './fx.js';
import { sfx } from './audio.js';

const UP = new THREE.Vector3(0, 1, 0);
const damp = THREE.MathUtils.damp;
const turn = (a, b, k) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d * k; };

// `lunge` is how fast the attacker may close a gap to the target. Times are in seconds of the clip: when the blade starts, lands, and when the next move may begin.
const MOVES = {
  slash1: { from: 0.06, hit: 0.27, to: 0.42, next: 0.44, end: 0.73, lunge: 3.2, power: 1 },
  slash2: { from: 0.2, hit: 0.36, to: 0.52, next: 0.54, end: 0.77, lunge: 3.2, power: 1.1 },
  slash3: { from: 0.04, hit: 0.27, to: 0.42, next: 0.6, end: 0.9, lunge: 3.2, power: 1.5 },
  cleave: { from: 0.1, hit: 0.42, to: 0.66, next: 0.78, end: 1.03, lunge: 3.2, skill: true, reach: 3.4, half: 1.35 },
  ground_slam: { clip: 'slam', from: 0.3, hit: 0.47, to: 0.6, next: 0.8, end: 1.06, lunge: 2.4, skill: true, reach: 3.7, half: 3.2, slam: 1 },
  // right click, one for each kind of weapon
  riposte: { from: 0.1, hit: 0.24, to: 0.42, next: 0.48, end: 0.74, lunge: 4.6, power: 1.4, more: 0.6, half: 0.5, special: true },
  hook: { from: 0.18, hit: 0.38, to: 0.62, next: 0.7, end: 0.98, lunge: 2.4, power: 1.2, more: 0.4, half: 0.95, special: true, pull: true },
  slam: { from: 0.3, hit: 0.47, to: 0.6, next: 0.78, end: 1.06, lunge: 2.6, power: 1.9, more: 0.1, half: 1.0, special: true, slam: 0.55 },
};
const STYLE = {
  longsword: { color: '#3fe3a0', spark: '#b4ffdf', size: 3.2, tilt: 0.3, echo: true, ground: 2.6, cracks: 0, shake: 0.2 },
  axe: { color: '#ff9b3d', spark: '#ffd9a0', size: 3.5, tilt: 0.12, echo: false, ground: 3, cracks: 0.6, shake: 0.32 },
  hammer: { color: '#ffc648', spark: '#fff0b8', size: 2.9, tilt: 0.06, echo: false, ground: 3.8, cracks: 1, shake: 0.5 },
};
const JUMP = 5.6, GRAVITY = 15.5, ROLL = { rate: 1.72, reach: 1.62, back: 1.3, wait: 1.1 };

export class Player {
  constructor(game, look) {
    this.game = game;
    this.body = new Character(look);
    this.pos = new THREE.Vector3(); this.vel = new THREE.Vector3(); this.yaw = 0; this.vy = 0; this.grounded = true;
    this.shadow = makeShadow();
    this.group = new THREE.Group(); this.group.add(this.body.root, this.shadow);
    this.cam = { yaw: 0, pitch: 0.2, dist: 4.3, zoom: 4.3, cur: 4.3, look: new THREE.Vector3(), shake: 0 };
    this.cool = {}; this.move = null; this.queue = null; this.stepT = 0; this.armed = false; this.walking = false;
    this.locked = false; // true while a dialogue is open
    this.refresh(true);
  }
  /** Read level and gear again. */
  refresh(full = false) { const s = (this.stats = stats(this.game.save.player)); this.hp = full ? s.hp : Math.min(this.hp, s.hp); this.mp = full ? s.mp : Math.min(this.mp, s.mp); }
  place(x, z, yaw = 0) {
    this.guard = null; this.pos.set(x, this.game.zone.height(x, z), z); this.yaw = this.lastYaw = yaw; this.vel.set(0, 0, 0); this.move = null; this.dodge = null; this.vy = 0; this.grounded = true;
    this.cam.yaw = yaw + Math.PI; this.cam.pitch = 0.16; this.cam.look.copy(this.pos).y += 1.45; this.armed = false; this.body.reach = null; this.body.draw(false);
  }
  get facing() { return new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)); }
  get busy() { return this.locked || this.dodge || !this.grounded || !!this.body.reach; }

  /** Right click. Longsword: hold to guard, let go to thrust. Axe: hook and pull. Hammer: a blow that breaks a guard. */
  heavy(down) {
    if (!down) { if (this.guard) { this.guard = null; this.begin('riposte'); } return; }
    if (this.locked || this.dodge || !this.grounded) return; if (!this.armed) { this.toggleWeapon(); return; }
    if (this.body.reach || (this.move && !this.move.free) || (this.cool.special ?? 0) > this.game.time) return;
    const w = this.body.look.weapon; if (w === 'longsword') { this.move = null; this.guard = { t: 0 }; this.body.play('guard', 0.12); sfx.draw(true); } else this.begin(w === 'axe' ? 'hook' : 'slam');
  }
  /** Tab: take the weapon in hand or put it away. */
  toggleWeapon() {
    if (this.busy || this.move) return;
    this.guard = null; this.armed = !this.armed; this.body.switchWeapon(this.armed); sfx.draw(this.armed); this.game.ui.mode?.(this.armed); this.game.emit('weapon', this.armed);
  }
  attack() {
    if (this.locked || this.dodge || !this.grounded) return;
    if (!this.armed) { this.toggleWeapon(); return; } // the first click only draws the weapon
    if (this.guard) { this.heavy(false); return; }
    if (this.body.reach) { this.queue = 'attack'; return; }
    if (this.move) { this.queue = 'attack'; return; }
    this.begin(this.chain && this.game.time - this.chain.at < 0.55 ? this.chain.next : 'slash1');
  }
  /** Runs whatever sits on a slot: a skill or an item. */
  use(id) { return id?.startsWith('item.') ? this.consume(id) : this.skill(id); }
  skill(id) {
    const k = SKILLS[id], say = (t) => { this.game.ui.toast(t); return false; };
    if (!k?.ready || this.locked) return false; const level = this.game.save.player.skills[id] ?? 0;
    if (!level) return say(`Learn ${k.name} first`);
    if (this.game.zone.name === 'town') return say('Skills are sealed inside the town');
    if (!this.armed) return say(`Combat mode is off (${this.game.controls.name('weapon')})`);
    if (this.dodge || !this.grounded || (this.cool[id] ?? 0) > this.game.time) return false;
    if (this.mp < k.mp) return say('Not enough MP');
    if (this.body.reach || (this.move && !this.move.free)) { this.queue = id; return false; }
    this.mp -= k.mp; this.cool[id] = this.game.time + k.cooldown;
    this.guard = null; this.begin(id.slice(6), powerAt(id, level)); this.game.emit('skill', id);
    return true;
  }
  consume(id) {
    const it = ITEMS[id], g = this.game, say = (t) => { g.ui.toast(t); return false; };
    if (!it?.cooldown || this.locked || (this.cool[id] ?? 0) > g.time) return false;
    if (it.heal && this.hp >= this.stats.hp) return say('HP is already full');
    if (it.mana && this.mp >= this.stats.mp) return say('MP is already full');
    if (!takeItem(g.save, id)) return say(`No ${it.name.toLowerCase()} left`);
    this.hp = Math.min(this.stats.hp, this.hp + (it.heal ?? 0)); this.mp = Math.min(this.stats.mp, this.mp + (it.mana ?? 0)); this.cool[id] = g.time + it.cooldown;
    const p = this.pos.clone(); p.y += 0.5; g.particles.burst(p, 18, { color: it.heal ? '#ff8f7d' : '#86b6ff', speed: 0.7, up: 2.4, size: 0.05, life: 0.9, gravity: 0.4 }); g.ui.float(p.setY(p.y + 1.3), `+${it.heal ?? it.mana}`, it.heal ? 'heal' : 'mana');
    sfx.drink(); g.ui.fillBar(); g.emit('item', id); return true;
  }
  begin(name, power = MOVES[name].power) {
    const m = MOVES[name], clip = m.clip ?? name, pace = m.special ? Math.max(1, WEAPONS[this.body.look.weapon].pace) : WEAPONS[this.body.look.weapon].pace; if (m.special) this.cool.special = this.game.time + 1.1;
    this.body.play(clip, 0.1, { once: true, speed: pace, restart: true });
    const free = this.inputYaw() ?? this.cam.yaw + Math.PI, aim = this.game.nearestTarget(this.pos, 3.8, free);
    this.aimYaw = aim ? Math.atan2(aim.x - this.pos.x, aim.z - this.pos.z) : free;
    this.move = { name, m, power, t: 0, pace, hit: false, trail: false, free: false, aim, root: this.body.info[clip].root, at: 0 }; this.queue = null;
  }
  /**
   * Shift or a double tap: roll the way the keys point and stand up again.
   * Forward and to the sides the body dives into the roll, but it always ends facing where the camera looks. Backward it rolls over the back.
   */
  roll() {
    if (this.busy || (this.cool.roll ?? 0) > this.game.time || (this.move && this.move.t < this.move.m.from)) return;
    this.cool.roll = this.game.time + ROLL.wait; this.move = this.guard = null; this.queue = null; this.game.trail.stop();
    const want = this.inputYaw(), front = want === null ? this.yaw : this.cam.yaw + Math.PI, off = want === null ? 0 : Math.atan2(Math.sin(want - front), Math.cos(want - front)), back = Math.abs(off) > 2;
    const name = back ? 'rollback' : 'roll', root = this.body.info[name].root, side = Math.abs(off) > 1.2 && !back;
    this.yaw = back ? want + Math.PI : side ? this.yaw : want ?? this.yaw;
    this.dodge = { t: 0, at: 0, root, end: (root.length - 1) / 30, way: back ? want + Math.PI : want ?? this.yaw, front: side ? front : null, kind: back ? 'back' : side ? (off > 0 ? 'left' : 'right') : 'front' };
    this.body.play(name, 0.1, { once: true, speed: ROLL.rate, restart: true }); sfx.dodge();
    this.game.after(0.3, () => this.dust(12)); this.game.emit('dodge', this.dodge.kind);
  }
  jump() {
    if (this.busy || this.move || this.guard) return;
    const moving = Math.hypot(this.vel.x, this.vel.z) > 2, name = moving ? 'jump' : 'hop', m = this.body.info[name].meta, air = (2 * JUMP) / GRAVITY;
    this.vy = JUMP; this.grounded = false; this.air = { name, moving };
    this.body.play(name, 0.08, { once: true, speed: (m.down - m.up) / air, restart: true }).time = Math.max(0, m.up - 0.03);
    sfx.jump(); this.game.emit('jump');
  }
  dust(n) { const p = this.pos.clone(); p.y += 0.05; this.game.particles.burst(p, n, { color: '#b9ab8c', speed: 1.4, up: 0.5, size: 0.2, life: 0.6, gravity: 0.3, grow: 1.7, alpha: 0.34 }); }
  /** Direction from the keys, relative to the camera, or null. */
  inputYaw() {
    const g = this.game, x = g.held('right') - g.held('left'), z = g.held('forward') - g.held('back');
    if ((!x && !z) || this.locked) return null;
    return this.cam.yaw + Math.PI + Math.atan2(-x, z);
  }
  /** Follow the distance the recorded person really covered, so the feet do not slide. */
  travel(s, dt, rate, scale, way = this.yaw) {
    const at = Math.min(s.root.length - 1, s.at + dt * rate * 30), get = (k) => { const i = Math.floor(k), f = k - i, a = s.root[i], b = s.root[Math.min(i + 1, s.root.length - 1)]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; };
    const a = get(s.at), b = get(at), x = (b[0] - a[0]) * scale, z = (b[1] - a[1]) * scale, c = Math.cos(way), n = Math.sin(way); s.at = at;
    this.pos.x += x * c + z * n; this.pos.z += -x * n + z * c;
  }

  update(dt) {
    const g = this.game, want = this.inputYaw(), prev = this.pos.clone(), st = this.stats;
    this.hp = Math.min(st.hp, this.hp + st.hpRegen * dt); this.mp = Math.min(st.mp, this.mp + st.mpRegen * dt);
    const target = new THREE.Vector3(); let rate = 11;
    if (this.dodge) {
      const d = this.dodge, late = d.front !== null && d.t > d.end * 0.66; d.t += dt * ROLL.rate; this.yaw = turn(this.yaw, late ? d.front : d.way, 1 - Math.exp(-(late ? 13 : 26) * dt)); this.travel(d, dt, ROLL.rate, d.kind === 'back' ? ROLL.back : ROLL.reach, d.way); this.vel.set(0, 0, 0);
      if (d.t > d.end || (d.t > d.end * 0.8 && want !== null)) { this.dodge = null; if (want !== null) this.vel.set(Math.sin(want), 0, Math.cos(want)).multiplyScalar(2.6); }
    } else if (this.move) this.stepMove(dt, target);
    else if (this.guard) { this.guard.t += dt; this.yaw = turn(this.yaw, this.cam.yaw + Math.PI, 1 - Math.exp(-14 * dt)); }
    else if (want !== null) {
      target.set(Math.sin(want), 0, Math.cos(want)).multiplyScalar(this.walking ? 1.6 : 4.6);
      this.yaw = turn(this.yaw, want, 1 - Math.exp(-(this.grounded ? 13 : 4) * dt)); if (!this.grounded) rate = 3.5;
    } else if (!this.grounded) rate = 1.2;
    if (!this.dodge) { this.vel.x = damp(this.vel.x, target.x, rate, dt); this.vel.z = damp(this.vel.z, target.z, rate, dt); this.pos.x += this.vel.x * dt; this.pos.z += this.vel.z * dt; }
    g.zone.collide(this.pos, 0.34); g.blockers?.(this.pos, 0.34);
    const floor = g.zone.height(this.pos.x, this.pos.z);
    if (this.grounded) this.pos.y = damp(this.pos.y, floor, 22, dt);
    else {
      this.vy -= GRAVITY * dt; this.pos.y += this.vy * dt;
      if (this.pos.y <= floor && this.vy < 0) { this.pos.y = floor; this.grounded = true; this.land = this.air.moving && want !== null ? 0 : 0.2; sfx.land(); this.dust(7); }
    }
    this.land = Math.max(0, (this.land ?? 0) - dt);
    const real = Math.hypot(this.pos.x - prev.x, this.pos.z - prev.z) / Math.max(dt, 1e-4);
    if (!this.move && !this.dodge && !this.guard && this.grounded && (this.land <= 0 || want !== null)) this.body.locomotion(Math.min(real, 5.4), this.armed && this.body.drawn);
    if (this.grounded && !this.dodge) { this.stepT += real * dt; if (this.stepT > (real > 3 ? 1.5 : 0.8)) { this.stepT = 0; sfx.step(); } }
    this.moved = (this.moved ?? 0) + real * dt;
    if (!this.body.reach && !this.move && this.queue && !this.busy) { const q = this.queue; this.queue = null; if (q === 'attack') this.attack(); else this.use(q); }
    const spin = Math.atan2(Math.sin(this.yaw - (this.lastYaw ?? this.yaw)), Math.cos(this.yaw - (this.lastYaw ?? this.yaw))) / Math.max(dt, 1e-3); this.lastYaw = this.yaw;
    const calmBody = this.move || this.dodge || !this.grounded, ahead = (this.vel.x - (this.was?.x ?? 0)) * Math.sin(this.yaw) + (this.vel.z - (this.was?.z ?? 0)) * Math.cos(this.yaw); this.was = this.vel.clone();
    this.body.root.position.copy(this.pos); this.body.root.rotation.y = this.yaw;
    const h = floor + 0.03; this.shadow.position.set(this.pos.x, h, this.pos.z); this.shadow.material.opacity = Math.max(0.25, 1 - (this.pos.y - floor) * 0.7);
    this.body.update(dt);
    this.body.settle(dt, { lean: calmBody ? 0 : THREE.MathUtils.clamp(-spin * real * 0.012, -0.2, 0.2), pitch: calmBody ? 0 : THREE.MathUtils.clamp((ahead / Math.max(dt, 1e-3)) * 0.007, -0.12, 0.14), ground: (x, z) => g.zone.height(x, z), air: !this.grounded || !!this.dodge });
    this.weaponTrail(dt);
  }
  stepMove(dt, target) {
    const s = this.move, m = s.m, g = this.game, w = WEAPONS[this.body.look.weapon], held = g.hitstop > 0;
    if (g.hitstop > 0) { g.hitstop -= dt; this.body.current.timeScale = 0.04; } else { s.t += dt * s.pace; this.body.current.timeScale = s.pace; }
    if (!s.trail && s.t >= m.from) { s.trail = true; g.trail.life = m.skill ? 0.3 : 0.17; g.trail.start(m.skill || m.special ? STYLE[this.body.look.weapon].color : '#fff0c4', m.skill ? 1.7 : m.special ? 1.3 : s.name === 'slash3' ? 1.15 : 0.8); if (m.skill) sfx.cleave(); else sfx.swing(this.body.look.weapon === 'longsword' ? 0 : 1); }
    this.yaw = turn(this.yaw, this.aimYaw, 1 - Math.exp(-18 * dt));
    if (!held && s.root) this.travel(s, dt, s.pace, 1);
    if (s.aim && s.t < m.hit && Math.hypot(s.aim.x - this.pos.x, s.aim.z - this.pos.z) > 1.55) target.copy(this.facing).multiplyScalar(m.lunge);
    if (!s.hit && s.t >= m.hit) {
      s.hit = true;
      const style = STYLE[this.body.look.weapon]; if (m.slam) this.slam(style, m.slam); else if (m.skill) this.cleave(style); else if (m.special) this.sweep(style, m);
      const n = g.strike(this.pos, this.facing, m.reach ?? w.reach + (m.more ?? 0), m.half ?? 0.95, this.damage(s.power), s.name === 'cleave' ? 'cleave' : m.skill ? 'slam' : m.pull ? 'pull' : 'attack');
      if (n) { g.hitstop = m.skill ? 0.085 : 0.05; this.cam.shake = Math.max(this.cam.shake, m.skill ? 0.3 : 0.12); }
    }
    if (s.trail && s.t > m.to) g.trail.stop();
    s.free = s.t >= m.next;
    if (s.free) {
      if (!m.skill) this.chain = { next: s.name === 'slash1' ? 'slash2' : s.name === 'slash2' ? 'slash3' : 'slash1', at: g.time };
      if (this.queue) { const q = this.queue; this.queue = null; if (q === 'attack') this.begin(m.skill ? 'slash1' : this.chain.next); else { this.move = null; this.use(q); } return; }
      if (this.inputYaw() !== null || s.t >= m.end) { this.move = null; g.trail.stop(); }
    }
  }
  /** The longsword cuts twice through the air; axe and hammer also shake the ground. */
  cleave(style) {
    const g = this.game, p = this.pos.clone(), front = this.pos.clone().addScaledVector(this.facing, 1.1); p.y += 0.92;
    g.crescents.spawn(p, this.yaw, style.color, style.size, style.tilt);
    if (style.echo) g.after(0.09, () => g.crescents.spawn(p.clone().addScaledVector(this.facing, 0.55), this.yaw, style.color, style.size * 0.86, -style.tilt * 1.3));
    g.crescents.shock(front, style.color, style.ground, style.cracks);
    g.particles.burst(p.clone().addScaledVector(this.facing, 1.3), 24, { color: style.spark, speed: 5, up: 2, size: 0.05, life: 0.5, gravity: 2 });
    g.particles.burst(front, style.cracks ? 26 : 12, { color: '#b9ab8c', speed: style.cracks ? 3.4 : 2.6, up: 1.1, size: 0.3, life: 0.8, gravity: 0.6, grow: 1.8, alpha: 0.42 });
    if (style.cracks) g.particles.burst(front, 14, { color: '#8d8674', speed: 2.8, up: 5, size: 0.075, life: 0.9, gravity: 11 });
    this.cam.shake = style.shake;
  }
  /** Weapon meets ground: a ring, cracks and dust. */
  slam(style, k) {
    const g = this.game, at = this.pos.clone().addScaledVector(this.facing, k < 1 ? 1.15 : 0.7); at.y += 0.02;
    g.crescents.shock(at, style.color, 3.9 * k, 1); if (k === 1) g.after(0.1, () => g.crescents.shock(at, style.spark, 5.2, 0.4));
    g.particles.burst(at, Math.round(34 * k), { color: '#b9ab8c', speed: 3.8 * k + 1, up: 1.5, size: 0.32, life: 0.9, gravity: 0.6, grow: 1.9, alpha: 0.44 }); g.particles.burst(at, Math.round(20 * k), { color: '#8d8674', speed: 3.2, up: 5.4, size: 0.08, life: 0.95, gravity: 11 });
    if (k === 1) g.particles.burst(at, 18, { color: style.spark, speed: 4, up: 3, size: 0.05, life: 0.6, gravity: 3 }); this.cam.shake = 0.5 * k + 0.12; sfx.land();
  }
  /** A small flash in the air for the thrust and the hook. */
  sweep(style, m) { const g = this.game, p = this.pos.clone().addScaledVector(this.facing, m.pull ? 0.7 : 1.3); p.y += 1.05; if (m.pull) g.crescents.spawn(p, this.yaw, style.color, 1.9, 0.1); g.particles.burst(p, 12, { color: style.spark, speed: 3.4, up: 0.6, size: 0.04, life: 0.35, gravity: 0 }); }
  damage(power) { const crit = Math.random() * 100 < this.stats.critical; this.crit = crit; return Math.round(this.stats.attack * power * (crit ? this.stats.critDamage / 100 : 1) * (0.92 + Math.random() * 0.16)); }
  weaponTrail(dt) {
    const w = this.body.weapon; if (!w) return;
    w.updateWorldMatrix(true, false);
    const tip = WEAPONS[this.body.look.weapon].tip;
    this.game.trail.update(dt, new THREE.Vector3(0, tip * 0.35, 0).applyMatrix4(w.matrixWorld), new THREE.Vector3(0, tip * 1.04, 0).applyMatrix4(w.matrixWorld));
  }
  look(dx, dy) { if (this.locked) return; this.cam.yaw -= dx * 0.0026; this.cam.pitch = THREE.MathUtils.clamp(this.cam.pitch + dy * 0.0022, -0.42, 1.05); this.looked = (this.looked ?? 0) + Math.abs(dx) + Math.abs(dy); }
  /** Mouse wheel: from the upper body to a wide view of the fight. */
  wheel(d) { this.cam.dist = THREE.MathUtils.clamp(this.cam.dist * Math.exp(d * 0.0011), 1.25, 7.5); }
  camera(cam, dt) {
    const c = this.cam, focus = this.pos.clone(); c.zoom = damp(c.zoom, c.dist, 10, dt); focus.y += 1.45;
    c.look.lerp(focus, 1 - Math.exp(-16 * dt));
    const dir = new THREE.Vector3(Math.sin(c.yaw) * Math.cos(c.pitch), Math.sin(c.pitch), Math.cos(c.yaw) * Math.cos(c.pitch));
    const free = this.game.zone.clearance(c.look, dir, c.zoom);
    c.cur = free < c.cur ? free : damp(c.cur, free, 9, dt);
    cam.position.copy(c.look).addScaledVector(dir, c.cur);
    cam.position.addScaledVector(new THREE.Vector3().crossVectors(UP, dir).normalize(), 0.32 * Math.min(1, c.cur / 3.4));
    cam.position.y = Math.max(cam.position.y, this.game.zone.height(cam.position.x, cam.position.z) + 0.25);
    c.shake = Math.max(0, c.shake - dt * 1.3);
    if (c.shake > 0 && !this.game.calm) { const s = c.shake * 0.12; cam.position.x += (Math.random() - 0.5) * s; cam.position.y += (Math.random() - 0.5) * s; }
    const to = c.look.clone().addScaledVector(new THREE.Vector3().crossVectors(UP, dir).normalize(), 0.32 * Math.min(1, c.cur / 3.4)); cam.lookAt(to);
  }
}
