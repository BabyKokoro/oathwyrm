import * as THREE from 'three';
import { Character } from './character.js';
import { WEAPONS } from './weapons.js';
import { makeShadow } from './fx.js';
import { sfx } from './audio.js';

const UP = new THREE.Vector3(0, 1, 0);
const damp = THREE.MathUtils.damp;
const turn = (a, b, k) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d * k; };

// Times are in seconds of the clip: when the blade starts, lands, and when the next move may begin.
const MOVES = {
  slash1: { from: 0.06, hit: 0.27, to: 0.42, next: 0.44, end: 0.73, step: 2.2, power: 1 },
  slash2: { from: 0.2, hit: 0.36, to: 0.52, next: 0.54, end: 0.77, step: 2.0, power: 1.1 },
  slash3: { from: 0.04, hit: 0.27, to: 0.42, next: 0.6, end: 0.9, step: 3.0, power: 1.5 },
  cleave: { from: 0.1, hit: 0.42, to: 0.66, next: 0.78, end: 1.03, step: 2.6, power: 2.2, skill: true },
};
const STYLE = {
  longsword: { color: '#3fe3a0', spark: '#b4ffdf', size: 3.2, tilt: 0.3, echo: true, ground: 2.6, cracks: 0, shake: 0.2 },
  axe: { color: '#ff9b3d', spark: '#ffd9a0', size: 3.5, tilt: 0.12, echo: false, ground: 3, cracks: 0.6, shake: 0.32 },
  hammer: { color: '#ffc648', spark: '#fff0b8', size: 2.9, tilt: 0.06, echo: false, ground: 3.8, cracks: 1, shake: 0.5 },
};
const PACE = { longsword: 1.22, axe: 1.04, hammer: 0.94 };

export class Player {
  constructor(game, look) {
    this.game = game;
    this.body = new Character(look);
    this.pos = new THREE.Vector3(); this.vel = new THREE.Vector3(); this.yaw = 0;
    this.shadow = makeShadow();
    this.group = new THREE.Group(); this.group.add(this.body.root, this.shadow);
    this.cam = { yaw: 0, pitch: 0.2, dist: 4.3, cur: 4.3, look: new THREE.Vector3(), shake: 0 };
    this.stamina = 100; this.cool = {}; this.move = null; this.queue = null; this.combat = 0; this.stepT = 0;
    this.locked = false; // true while a menu or dialogue is open
  }
  place(x, z, yaw = 0) {
    this.pos.set(x, this.game.zone.height(x, z), z); this.yaw = yaw; this.vel.set(0, 0, 0); this.move = null; this.dodge = null;
    this.cam.yaw = yaw + Math.PI; this.cam.pitch = 0.16; this.cam.look.copy(this.pos).y += 1.45; this.body.draw(false); this.combat = 0;
  }
  get facing() { return new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)); }

  attack() {
    if (this.locked || this.dodge) return;
    if (this.move) { this.queue = 'attack'; return; }
    this.begin(this.chain && this.game.time - this.chain.at < 0.55 ? this.chain.next : 'slash1');
  }
  skill(id) {
    if (this.locked || this.dodge || id !== 'skill.cleave') return false;
    if ((this.cool[id] ?? 0) > this.game.time) return false;
    if (this.stamina < 15) { this.game.ui.toast('Not enough stamina'); return false; }
    if (this.move && !this.move.free) { this.queue = id; return false; }
    this.stamina -= 15; this.cool[id] = this.game.time + 4;
    this.begin('cleave'); this.game.emit('skill', id);
    return true;
  }
  begin(name) {
    const m = MOVES[name], pace = PACE[this.body.look.weapon] ?? 1;
    this.body.draw(true); this.combat = 5;
    this.body.play(name, 0.09, { once: true, speed: pace, restart: true });
    const aim = this.game.nearestTarget(this.pos, 3.6, this.inputYaw() ?? this.cam.yaw + Math.PI);
    this.yaw = aim ? Math.atan2(aim.x - this.pos.x, aim.z - this.pos.z) : (this.inputYaw() ?? this.cam.yaw + Math.PI);
    this.move = { name, m, t: 0, pace, hit: false, trail: false, free: false }; this.queue = null;
  }
  roll() {
    if (this.locked || this.dodge || this.stamina < 20 || (this.move && this.move.t < this.move.m.from)) return;
    this.stamina -= 20; this.move = null; this.queue = null; this.game.trail.stop();
    const y = this.inputYaw() ?? this.yaw; this.yaw = y; this.dodge = { t: 0, dir: new THREE.Vector3(Math.sin(y), 0, Math.cos(y)) };
    this.body.play('run', 0.06, { speed: 1.75 }); sfx.dodge();
    this.game.particles.burst(this.pos, 9, { color: '#b9ab8c', speed: 1.5, up: 0.5, size: 0.16, life: 0.55, gravity: 0.3, grow: 1.6, alpha: 0.4 });
    this.game.emit('dodge');
  }
  /** Direction from the keys, relative to the camera, or null. */
  inputYaw() {
    const k = this.game.keys, x = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), z = (k.KeyW || k.ArrowUp ? 1 : 0) - (k.KeyS || k.ArrowDown ? 1 : 0);
    if ((!x && !z) || this.locked) return null;
    return this.cam.yaw + Math.PI + Math.atan2(-x, z);
  }

  update(dt) {
    const g = this.game, want = this.inputYaw(), prev = this.pos.clone();
    this.stamina = Math.min(100, this.stamina + dt * (this.move || this.dodge ? 6 : 22));
    this.combat = Math.max(0, this.combat - dt);
    let target = new THREE.Vector3(), rate = 11;
    if (this.dodge) {
      const d = this.dodge; d.t += dt; const k = d.t / 0.42;
      target.copy(d.dir).multiplyScalar(10.5 * Math.max(0.15, 1 - k * k)); rate = 40;
      this.body.model.rotation.x = Math.sin(Math.min(1, k) * Math.PI) * 0.5; this.body.model.position.y = -Math.sin(Math.min(1, k) * Math.PI) * 0.2;
      if (k >= 1) { this.dodge = null; this.body.model.rotation.x = 0; this.body.model.position.y = 0; }
    } else if (this.move) this.stepMove(dt, target);
    else if (want !== null) {
      const speed = g.keys.ShiftLeft || g.keys.ShiftRight ? 1.6 : 4.6;
      target.set(Math.sin(want), 0, Math.cos(want)).multiplyScalar(speed);
      this.yaw = turn(this.yaw, want, 1 - Math.exp(-13 * dt));
    }
    this.vel.x = damp(this.vel.x, target.x, rate, dt); this.vel.z = damp(this.vel.z, target.z, rate, dt);
    this.pos.addScaledVector(this.vel, dt);
    g.zone.collide(this.pos, 0.34); g.blockers?.(this.pos, 0.34);
    this.pos.y = damp(this.pos.y, g.zone.height(this.pos.x, this.pos.z), 18, dt);
    const real = Math.hypot(this.pos.x - prev.x, this.pos.z - prev.z) / Math.max(dt, 1e-4);
    if (!this.move && !this.dodge) {
      this.body.locomotion(Math.min(real, 5.2), this.combat > 0);
      if (this.combat <= 0) this.body.draw(false);
    }
    this.stepT += real * dt; if (this.stepT > (real > 3 ? 1.35 : 0.8)) { this.stepT = 0; sfx.step(); }
    this.moved = (this.moved ?? 0) + real * dt;
    this.body.root.position.copy(this.pos); this.body.root.rotation.y = this.yaw;
    this.shadow.position.set(this.pos.x, this.pos.y + 0.03, this.pos.z);
    this.body.update(dt);
    this.weaponTrail(dt);
  }
  stepMove(dt, target) {
    const s = this.move, m = s.m, g = this.game, w = WEAPONS[this.body.look.weapon];
    if (g.hitstop > 0) { g.hitstop -= dt; this.body.current.timeScale = 0.04; } else { s.t += dt * s.pace; this.body.current.timeScale = s.pace; }
    if (!s.trail && s.t >= m.from) { s.trail = true; g.trail.life = m.skill ? 0.3 : 0.17; g.trail.start(m.skill ? STYLE[this.body.look.weapon].color : '#fff0c4', m.skill ? 1.7 : s.name === 'slash3' ? 1.15 : 0.8); if (m.skill) sfx.cleave(); else sfx.swing(this.body.look.weapon === 'longsword' ? 0 : 1); }
    if (s.t > m.from && s.t < m.hit) target.copy(this.facing).multiplyScalar(m.step);
    if (!s.hit && s.t >= m.hit) {
      s.hit = true;
      if (m.skill) { this.cleave(STYLE[this.body.look.weapon]); }
      const n = g.strike(this.pos, this.facing, m.skill ? 3.4 : w.reach, m.skill ? 1.35 : 0.95, Math.round(w.damage * m.power * (0.92 + Math.random() * 0.16)), m.skill ? 'cleave' : 'attack');
      if (n) { g.hitstop = m.skill ? 0.085 : 0.05; this.cam.shake = Math.max(this.cam.shake, m.skill ? 0.3 : 0.12); }
    }
    if (s.trail && s.t > m.to) g.trail.stop();
    s.free = s.t >= m.next;
    if (s.free) {
      if (!m.skill) this.chain = { next: s.name === 'slash1' ? 'slash2' : s.name === 'slash2' ? 'slash3' : 'slash1', at: g.time };
      if (this.queue) { const q = this.queue; this.queue = null; if (q === 'attack') this.begin(m.skill ? 'slash1' : this.chain.next); else { this.move = null; this.skill(q); } return; }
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
  weaponTrail(dt) {
    const w = this.body.weapon; if (!w) return;
    w.updateWorldMatrix(true, false);
    const tip = WEAPONS[this.body.look.weapon].tip;
    this.game.trail.update(dt, new THREE.Vector3(0, tip * 0.35, 0).applyMatrix4(w.matrixWorld), new THREE.Vector3(0, tip * 1.04, 0).applyMatrix4(w.matrixWorld));
  }
  look(dx, dy) { if (this.locked) return; this.cam.yaw -= dx * 0.0026; this.cam.pitch = THREE.MathUtils.clamp(this.cam.pitch + dy * 0.0022, -0.42, 1.05); this.looked = (this.looked ?? 0) + Math.abs(dx) + Math.abs(dy); }
  camera(cam, dt) {
    const c = this.cam, focus = this.pos.clone(); focus.y += 1.45;
    c.look.lerp(focus, 1 - Math.exp(-16 * dt));
    const dir = new THREE.Vector3(Math.sin(c.yaw) * Math.cos(c.pitch), Math.sin(c.pitch), Math.cos(c.yaw) * Math.cos(c.pitch));
    const free = this.game.zone.clearance(c.look, dir, c.dist);
    c.cur = free < c.cur ? free : damp(c.cur, free, 4, dt);
    cam.position.copy(c.look).addScaledVector(dir, c.cur);
    cam.position.addScaledVector(new THREE.Vector3().crossVectors(UP, dir).normalize(), 0.32 * Math.min(1, c.cur / 3));
    cam.position.y = Math.max(cam.position.y, this.game.zone.height(cam.position.x, cam.position.z) + 0.25);
    c.shake = Math.max(0, c.shake - dt * 1.3);
    if (c.shake > 0 && !this.game.calm) { const s = c.shake * 0.12; cam.position.x += (Math.random() - 0.5) * s; cam.position.y += (Math.random() - 0.5) * s; }
    const to = c.look.clone().addScaledVector(new THREE.Vector3().crossVectors(UP, dir).normalize(), 0.32); cam.lookAt(to);
  }
}
