import * as THREE from 'three';
import { Character, EYE_COLORS } from './character.js';
import { WEAPONS, COMBO } from './weapons.js';
import { MOVES, clipOf } from './moves.js';
import { makeShadow } from './fx.js';
import * as L from './lines.js';
import { gainXp, xpToNext } from './save.js';

const pick = (a) => a[Math.floor(Math.random() * a.length)];
const rand = (a, b) => a + Math.random() * (b - a);
const wrap = (d) => { d %= Math.PI * 2; return d > Math.PI ? d - Math.PI * 2 : d < -Math.PI ? d + Math.PI * 2 : d; };
const SHORT = { longsword: 'longsword', axe: 'great axe', hammer: 'great hammer' };

/** Anyone who is not the player: walks, turns, talks. */
export class Person {
  constructor(game, def) {
    Object.assign(this, { pace: 1.45, mood: 0.6, level: 1, xp: 0, ...def });
    this.game = game;
    const eyes = Object.keys(EYE_COLORS); this.body = new Character({ eyes: eyes[[...(def.name ?? '')].reduce((a, c) => a * 31 + c.charCodeAt(0), 7) % eyes.length], ...def.look });
    this.body.root.scale.setScalar(def.size ?? 1);
    this.shadow = makeShadow();
    this.group = new THREE.Group(); this.group.add(this.body.root, this.shadow);
    this.pos = new THREE.Vector3(); this.yaw = 0; this.aim = 0; this.speed = 0; this.route = null; this.acc = Math.random() * 0.1;
    this.foe = pick(L.FOES);
  }
  place(x, z, yaw = 0) { this.pos.set(x, this.game.zone.height(x, z), z); this.yaw = this.aim = yaw; this.route = null; }
  goTo(x, z, run = false) { this.route = this.game.nav.path(this.pos.x, this.pos.z, x, z); this.running = run; this.stuck = 0;
    if (this.route) { let d = 0, p = this.pos; for (const q of this.route) { d += Math.hypot(q.x - p.x, q.z - p.z); p = q; } this.patience = d / (run ? 4.6 : this.pace) * 1.5 + 3; }
    return !!this.route;
  }
  face(p) { this.aim = Math.atan2(p.x - this.pos.x, p.z - this.pos.z); }
  distance(p) { return Math.hypot(p.x - this.pos.x, p.z - this.pos.z); }
  fill(text, extra = {}) {
    const g = this.game, v = { self: this.name, name: g.save.player.name, weapon: SHORT[this.look.weapon] ?? 'blade', foe: this.foe, place: this.placeName ?? '', level: this.level, other: '', ...extra };
    return text.replace(/\{(\w+)\}/g, (_, k) => v[k]);
  }
  say(text, extra) { const t = this.fill(text, extra); this.body.speak?.(0.8 + t.length * 0.05); this.game.ui.bubble(this, t); return t; }

  /** Getting better at fighting. Reaching a new stage is worth telling the town. */
  learn(amount) { const old = stageOf(this.mastery ?? 0.2); this.mastery = Math.min(1, (this.mastery ?? 0.2) + amount); const now = stageOf(this.mastery); if (now > old && this.name && !this.title) { this.game.ui.feed(`${this.name} now ${STAGES[now][1]}.`, 'good'); this.mood = Math.min(1, this.mood + 0.2); } }
  /** Take the weapon in hand or put it away. Returns true once that is done. */
  arm(on) { const b = this.body; if (!b.weapon) return true; if (!b.reach && !!b.drawn !== on) b.switchWeapon(on); return !b.reach && !!b.drawn === on; }
  think() {}
  update(dt) {
    if (this.away) { this.think(dt); return; }
    this.think(dt);
    let want = 0;
    if (this.route && (this.patience -= dt) < 0) this.route = null; // somebody stands in the way: close enough
    if (this.route?.length) {
      const p = this.route[0], d = this.distance(p);
      if (d < 0.3) { this.route.shift(); if (!this.route.length) this.route = null; }
      else { this.face(p); want = this.running ? 4.6 : this.pace; if (Math.abs(wrap(this.aim - this.yaw)) > 1.2) want *= 0.35; }
    }
    if (this.push) want = this.push;
    this.yaw += wrap(this.aim - this.yaw) * (1 - Math.exp(-8 * dt));
    this.speed = THREE.MathUtils.damp(this.speed, want, 7, dt);
    if (this.speed > 0.04) {
      const bx = this.pos.x, bz = this.pos.z;
      this.pos.x += Math.sin(this.yaw) * this.speed * dt; this.pos.z += Math.cos(this.yaw) * this.speed * dt;
      this.game.zone.collide(this.pos, 0.3);
      const moved = Math.hypot(this.pos.x - bx, this.pos.z - bz);
      if (this.route && moved < want * dt * 0.3) { this.stuck += dt; if (this.stuck > 1.5) { const e = this.route.at(-1); const left = this.patience; if (this.goTo(e.x, e.z, this.running)) this.patience = Math.min(left, this.patience); } }
    }
    this.pos.y = this.game.zone.height(this.pos.x, this.pos.z);
    this.draw(dt);
  }
  /** Far people use a lighter mesh and update their pose less often. */
  draw(dt) {
    const far = this.pos.distanceTo(this.game.camera.position), b = this.body;
    this.group.visible = !this.away && far < 46 && far > 1.55;
    if (!this.group.visible) return;
    b.detail(far > 15 ? 2 : far > 7 ? 1 : 0);
    b.root.position.copy(this.pos); b.root.rotation.y = this.yaw;
    this.shadow.position.set(this.pos.x, this.pos.y + 0.025, this.pos.z);
    if (!this.busy) b.locomotion(this.speed, b.drawn && !b.reach);
    this.acc += dt;
    if (this.acc > (far > 26 ? 0.1 : far > 14 ? 0.045 : 0)) { b.shade(this.game.zone.sunAt(this.pos.x, this.pos.z)); b.update(this.acc); if (far < 8) b.settle(this.acc, { ground: (x, z) => this.game.zone.height(x, z) }); this.acc = 0; }
  }
  /** Short looping talk gesture. */
  gesture(seconds) { this.body.speak(seconds); if (this.speed > 0.3) return; this.busy = true; this.body.play('talk', 0.3); const id = (this.gt = {}); this.game.after(seconds, () => { if (this.gt === id && !this.fighting) this.busy = false; }); }
  state() {
    const p = this.game.save.player;
    return { self: this.name, player: p.name, playerLevel: p.level, level: this.level, weapon: SHORT[this.look.weapon] ?? 'blade', mood: this.mood, foe: this.foe, last: this.last, guild: this.guild, companion: this.companion };
  }
  reply(text) {
    const t = text.toLowerCase(), hit = L.INTENTS.find(([re]) => re.test(t));
    this.face(this.game.player.pos); this.gesture(2.4);
    return this.say(hit ? hit[1](this.state()) : pick(L.UNSURE));
  }
}

/** Shopkeepers and quest givers stay near their post and look at whoever comes close. */
export class Villager extends Person {
  think() {
    const p = this.game.player.pos;
    if (this.distance(p) < 4.2) { this.face(p); if (!this.waved) { this.waved = true; if (this.hail) { this.say(this.hail); this.gesture(2.2); } } }
    else { this.aim = this.home; if (this.distance(p) > 12) this.waved = false; }
  }
}

/** How well somebody fights, from 0 to 1. It grows with every swing and every trip, and it is saved. */
export const STAGES = [[0, 'swings once and hopes'], [0.2, 'links two attacks'], [0.42, 'finishes the full combo'], [0.62, 'adds a special attack'], [0.8, 'steps out of reach and strikes back']];
export const stageOf = (m) => STAGES.filter(([k]) => m >= k).length - 1;
export const startMastery = (level) => Math.min(0.85, 0.04 + 0.075 * level);
/** Fights a dummy. Beginners swing once, miss now and then, and need long breaks. The better they get, the longer and cleaner the chain. */
function practise(who, dt, target) {
  who.fighting = true; if (!who.arm(true)) return; const kind = who.look.weapon, m = who.mastery ?? 0.2, stage = stageOf(m), g = who.game;
  if (who.dodging) { who.dodging -= dt; const back = who.yaw + Math.PI; who.pos.x += Math.sin(back) * 1.5 * dt; who.pos.z += Math.cos(back) * 1.5 * dt; g.zone.collide(who.pos, 0.3); if (who.dodging <= 0) { who.dodging = 0; who.swing = 0.15; } return; }
  who.face(target.pos); who.swing = (who.swing ?? 0.6) - dt; if (who.swing > 0) return;
  if (!who.chain?.length) {
    const combo = COMBO[kind], n = stage === 0 ? 1 : stage === 1 ? 2 : combo.length; who.chain = combo.slice(0, n); if (stage >= 3 && Math.random() < 0.6) who.chain.push(kind === 'axe' ? 'hook' : kind === 'hammer' ? 'slam' : 'riposte');
    if (who.distance(target.pos) > 1.9) { const d = who.distance(target.pos), k = Math.min(0.5, d - 1.6); who.pos.x += ((target.pos.x - who.pos.x) / d) * k; who.pos.z += ((target.pos.z - who.pos.z) / d) * k; }
  }
  const name = who.chain.shift(), v = MOVES[name], pace = 0.82 + 0.22 * m, miss = Math.random() > 0.72 + 0.4 * m; who.busy = true; who.body.play(clipOf(name, kind), 0.12, { once: true, restart: true, speed: pace });
  for (const t of v.hits) g.after(t / pace, () => { if (who.fighting && !who.away && !miss) g.hitDummy(target, Math.round(WEAPONS[kind].damage * v.power * (0.7 + 0.5 * m) * rand(0.9, 1.1)), who); });
  who.learn(0.0012); if (who.chain.length) { who.swing = (v.next + 0.3 * (1 - m) * Math.random()) / pace; return; }
  who.swing = (v.end + rand(0.5, 2.6) * (1.25 - m)) / pace; g.after((v.end - 0.05) / pace, () => { who.busy = false; });
  if (stage >= 4 && Math.random() < 0.5) g.after((v.end + 0.02) / pace, () => { if (who.fighting && !who.away) { who.dodging = 0.5; who.busy = true; who.body.play(who.body.stance('walk_armed'), 0.1, { speed: -1.4 }); g.after(0.5, () => { who.busy = false; }); } });
}
function calm(who) { if (who.fighting) { who.fighting = false; who.chain = null; who.dodging = 0; who.busy = false; who.arm(false); } }

/** Party member: keeps formation, comments on what happens, helps at the training ground. */
export class Companion extends Person {
  companion = true;
  think(dt) {
    const g = this.game, p = g.player;
    this.chat = (this.chat ?? rand(18, 34)) - dt;
    if (this.drill) { if (this.distance(this.drill.pos) > 1.7) { if (!this.route) this.goTo(this.drill.stand.x, this.drill.stand.z); } else { this.route = null; practise(this, dt, this.drill); } return; }
    calm(this);
    const back = p.yaw + Math.PI + this.side * 1.2, tx = p.pos.x + Math.sin(back) * 1.9, tz = p.pos.z + Math.cos(back) * 1.9, d = this.distance(p.pos), slot = Math.hypot(tx - this.pos.x, tz - this.pos.z);
    this.re = (this.re ?? 0) - dt;
    if (d > 26) { this.place(tx, tz, p.yaw); this.game.zone.collide(this.pos, 0.35); }
    else if (d > 3.3 && slot > 1 && this.re <= 0) { this.re = 0.45; this.goTo(tx, tz, d > 4.2); }
    else if (d < 2.6 && this.route && Math.hypot(p.vel.x, p.vel.z) < 0.5) this.route = null;
    if (this.running && this.route) this.running = d > 3.4 || Math.hypot(p.vel.x, p.vel.z) > 2;
    if (!this.route && Math.hypot(p.vel.x, p.vel.z) < 0.4) {
      this.glance = (this.glance ?? 2) - dt;
      if (this.glance < 0) { this.glance = rand(3, 7); if (Math.random() < 0.5) this.face(p.pos); else this.aim = this.yaw + rand(-1.1, 1.1); }
    }
    if (this.chat < 0 && !g.ui.talking) { this.chat = rand(28, 60); this.say(pick(L.COMPANION[this.name].walk)); }
  }
}

/** World adventurer: has a level, a mood, a memory of the player, and plans of their own. */
export class Adventurer extends Person {
  constructor(game, def) { super(game, def); this.plan = null; this.wait = rand(2, 24); this.questReady = game.time + rand(5, 150); this.memory = { met: 0, ...(def.memory ?? {}) }; this.greeted = -99; this.mastery = def.mastery ?? startMastery(this.level); }
  think(dt) {
    const g = this.game;
    if (this.away) { this.away -= dt; if (this.away <= 0) this.comeBack(); return; }
    if (this.held) { this.route = null; this.face(g.player.pos); return; } // talking to the player
    if (this.partner) return; // a scripted chat drives both people
    this.notice();
    if (this.route) return;
    if (this.plan?.then) { const f = this.plan.then; this.plan.then = null; f(); return; }
    if (this.plan?.target) { practise(this, dt, this.plan.target); }
    this.wait -= dt;
    if (this.wait > 0) { this.idle(dt); return; }
    calm(this);
    this.decide();
  }
  idle(dt) { if (this.plan?.target) return; this.glance = (this.glance ?? 1) - dt; if (this.glance < 0) { this.glance = rand(2.5, 6); this.aim = this.yaw + rand(-0.9, 0.9); } }
  notice() {
    const g = this.game, p = g.player, d = this.distance(p.pos);
    if (d > 4.5 || g.time - this.greeted < 75 || g.time - (g.lastGreeting ?? -9) < 7) return;
    this.greeted = g.lastGreeting = g.time;
    if (Math.random() > this.social + 0.25 && this.memory.met) return;
    this.route = null; this.face(p.pos); this.wait = 3.4; this.plan = null; calm(this); this.gesture(2.6);
    this.say(pick(this.memory.met === 0 ? L.GREET.first : this.memory.met > 3 ? L.GREET.friend : L.GREET.again), { level: g.save.player.level, weapon: SHORT[g.save.player.appearance.weapon] });
    this.memory.met++;
  }
  /** Score a few things to do and take the best one. Personality and mood change the scores. */
  decide() {
    const P = this.game.zone.info.poi, r = () => Math.random() * 0.55, tired = 1 - this.mood;
    const options = [
      ['quest', this.brave * 0.8 + this.mood * 0.3 - (this.game.time < this.questReady ? 2 : 0) + r()],
      ['train', this.brave * 0.55 + 0.1 - (this.recent === 'train' ? 0.5 : 0) + r()],
      ['chat', this.social * 0.9 + 0.1 - (this.recent === 'chat' ? 0.3 : 0) + r()],
      ['shop', 0.3 + this.greed * 0.4 - (this.recent === 'shop' ? 0.5 : 0) + r()],
      ['rest', tired * 0.8 + 0.12 + r()],
      ['stroll', 0.32 + r()],
    ].sort((a, b) => b[1] - a[1]);
    for (const [name] of options) if (this[name](P)) { this.recent = name; return; }
    this.wait = 3;
  }
  near(spot, r = 1.3) { const a = Math.random() * 6.28; return [spot[0] + Math.cos(a) * r, spot[1] + Math.sin(a) * r]; }
  visit(spot, r, stay, then) { const [x, z] = this.near(spot, r); if (!this.goTo(x, z)) return false; this.plan = { then: () => { this.face({ x: spot[0], z: spot[1] }); this.wait = rand(...stay); then?.(); } }; return true; }
  stroll(P) { return this.visit(P[pick(this.game.zone.info.stroll)], 1.2, [9, 22], () => { if (Math.random() < 0.3) this.say(pick(L.SOLO)); }); }
  rest(P) { return this.visit(P[pick(['bench1', 'bench2', 'lake', 'lake2', 'pier'])], 0.9, [18, 40], () => { this.mood = Math.min(1, this.mood + 0.35); if (Math.random() < 0.4) this.say(pick(L.SOLO)); }); }
  shop(P) { return this.visit(P[pick(['stall1', 'stall2', 'stall3', 'stall4', 'smith', 'alchemist'])], 1.5, [10, 20], () => { if (Math.random() < 0.6) { this.say(pick(L.SHOP)); this.gesture(2.4); } }); }
  train() { const d = this.game.yard?.find((y) => !this.game.adventurers.some((a) => a !== this && a.plan?.spot === y)); if (!d) return false; const s = d.stand; if (!this.goTo(s.x, s.z)) return false; this.plan = { then: () => { this.wait = rand(12, 26); this.plan = { target: d, spot: d }; }, spot: d }; return true; }
  chat() {
    const o = this.game.adventurers.filter((q) => q !== this && !q.away && !q.partner && !q.held && !q.plan?.target && q.distance(this.pos) < 30).sort((a, b) => a.distance(this.pos) - b.distance(this.pos))[0];
    if (!o || this.game.conversations > 2) return false;
    o.route = null; o.plan = null; o.partner = this; o.wait = 2; o.face(this.pos);
    const dx = this.pos.x - o.pos.x, dz = this.pos.z - o.pos.z, d = Math.hypot(dx, dz) || 1;
    if (!this.goTo(o.pos.x + dx / d * 1.15, o.pos.z + dz / d * 1.15)) { o.partner = null; return false; }
    this.plan = { then: () => this.converse(o) }; this.game.conversations++;
    const id = (this.guard = {}); this.game.after(30, () => { if (this.guard === id && o.partner === this && !this.partner) { o.partner = null; this.game.conversations--; this.plan = null; } });
    return true;
  }
  converse(o) {
    this.guard = null;
    if (o.partner !== this) { this.wait = 2; return; }
    this.partner = o; const lines = pick(L.EXCHANGES), say = { a: this, b: o }; let i = 0;
    const end = () => { for (const q of [this, o]) { q.partner = null; q.plan = null; q.wait = rand(1.5, 4); q.mood = Math.min(1, q.mood + 0.06); } this.game.conversations--; };
    const next = () => {
      this.face(o.pos); o.face(this.pos);
      if (i >= lines.length || this.held || o.held) return end();
      const [k, text] = lines[i++], s = say[k], q = k === 'a' ? o : this;
      s.gesture(2.5); s.say(text, { other: q.name, weapon: SHORT[(text.startsWith('Your') ? q : s).look.weapon], foe: s.foe });
      this.game.after(1.7 + text.length * 0.042, next);
    };
    next();
  }
  quest(P) {
    this.foe = pick(L.FOES); this.placeName = pick(L.PLACES);
    return this.visit(P.board, 1.2, [2, 4], () => {
      this.say(pick(L.DEPART)); this.gesture(2);
      this.plan = { then: () => { if (this.goTo(...this.near(P.gate, 0.5))) this.plan = { then: () => this.leave() }; } };
    });
  }
  leave() { this.game.portalFlash(this.pos); this.away = rand(28, 75); this.questReady = this.game.time + rand(110, 260); this.group.visible = false; this.game.ui.feed(`${this.name} left for ${this.placeName}.`); }
  comeBack() {
    const g = this.game, P = g.zone.info.poi; this.away = 0; this.place(...this.near(P.gate, 0.6), Math.PI); this.group.visible = true; g.portalFlash(this.pos);
    const win = Math.random() < 0.55 + this.brave * 0.2 + this.level * 0.02;
    this.last = win ? `I cleared a ${this.foe} at ${this.placeName}. The board has more.` : `The ${this.foe} at ${this.placeName} chased me off. I will try again.`;
    this.mood = THREE.MathUtils.clamp(this.mood + (win ? 0.12 : -0.4), 0, 1);
    this.learn(win ? 0.03 : 0.045); // a defeat teaches more
    const ups = gainXp(this, Math.round(xpToNext(this.level) * (win ? rand(0.35, 0.6) : 0.1)));
    this.plan = null; this.wait = 0.5; this.say(pick(win ? L.RETURN_WIN : L.RETURN_LOSS));
    if (ups) {
      g.ui.feed(`${this.name} reached level ${this.level}.`, 'good');
      g.after(2.6, () => { const o = pick(g.adventurers.filter((q) => q !== this && !q.away)); if (!o) return; o.say(pick(L.GRATS), { other: this.name, level: this.level }); o.gesture(2); });
    }
    this.goTo(...this.near(P.mid, 2)); this.plan = { then: () => { this.wait = 2; } };
  }
}

export const VILLAGERS = {
  oathkeeper: { id: 'oathkeeper', name: 'Serane', title: 'Oathkeeper', yaw: -0.35, look: { body: 'f', hair: 3, hairColor: 'silver', skin: 'light', cloth: 'moss', trousers: '#c4cec7' }, hail: 'Come closer, traveller.' },
  smith: { id: 'smith', name: 'Dunmar', title: 'Blacksmith', look: { body: 'm', hair: 0, hairColor: 'black', skin: 'brown', cloth: 'slate', bandana: true, trousers: '#ada093' }, size: 1.05, hail: 'Mind the sparks!' },
  alchemist: { id: 'alchemist', name: 'Wrenna', title: 'Alchemist', look: { body: 'f', hair: 5, hairColor: 'crimson', skin: 'tan', cloth: 'navy', trousers: '#acb2c0' }, size: 0.96, hail: 'Do not touch the blue one.' },
  innkeeper: { id: 'innkeeper', name: 'Hobb', title: 'Innkeeper', look: { body: 'm', hair: 2, hairColor: 'blond', skin: 'light', cloth: 'ochre', trousers: '#b9ab92' }, size: 0.98, hail: 'Hungry? Everyone is hungry.' },
  trainer: { id: 'trainer', name: 'Corvane', title: 'Master of the Training Ground', look: { body: 'm', hair: 0, hairColor: 'ash', skin: 'tan', cloth: 'wine', weapon: 'longsword', trousers: '#afa59d' }, size: 1.03 },
};
const A = (name, level, body, hair, hairColor, skin, cloth, weapon, brave, social, greed, guild, extra = {}) => ({ name, level, brave, social, greed, guild, size: rand(0.95, 1.05), pace: rand(1.3, 1.7), mood: rand(0.4, 0.9), xp: Math.round(xpToNext(level) * Math.random() * 0.85), look: { body, hair, hairColor, skin, cloth, weapon, bandana: !!extra.bandana, trousers: extra.trousers } });
export const adventurerList = () => [
  A('Brannoc', 4, 'm', 2, 'black', 'brown', 'navy', 'hammer', 0.6, 0.5, 0.3, null, { trousers: '#77705f', id: 'brannoc' }),
  A('Ysolde', 4, 'f', 4, 'blond', 'light', 'wine', 'longsword', 0.85, 0.8, 0.4, null, { trousers: '#8d7a62', id: 'ysolde' }),
  A('Nightjar', 6, 'f', 6, 'black', 'light', 'slate', 'longsword', 0.9, 0.3, 0.3, 'Lakewardens', { trousers: '#a2a7aa' }),
  A('SirLoaf', 3, 'm', 1, 'blond', 'light', 'ochre', 'hammer', 0.4, 0.95, 0.8, 'Lakewardens'),
  A('Petra', 5, 'f', 5, 'chestnut', 'brown', 'moss', 'axe', 0.75, 0.6, 0.4, 'Emberwake', { trousers: '#acab93' }),
  A('Odrik', 8, 'm', 3, 'crimson', 'light', 'wine', 'axe', 0.95, 0.5, 0.5, 'Emberwake', { trousers: '#a39890' }),
  A('Mossfoot', 2, 'm', 1, 'chestnut', 'tan', 'moss', 'longsword', 0.3, 0.8, 0.3, null, { bandana: true }),
  A('Liora', 4, 'f', 4, 'crimson', 'tan', 'linen', 'longsword', 0.6, 0.85, 0.5, 'Lakewardens'),
  A('Fenwick', 7, 'm', 0, 'silver', 'tan', 'slate', 'hammer', 0.65, 0.4, 0.7, null, { trousers: '#a8a49f' }),
  A('Quillon', 3, 'm', 2, 'black', 'deep', 'navy', 'longsword', 0.55, 0.7, 0.4, 'Emberwake'),
  A('Hazel', 2, 'f', 1, 'blond', 'light', 'ochre', 'hammer', 0.5, 0.9, 0.6, null, { trousers: '#bab299' }),
  A('Juniper', 5, 'f', 3, 'black', 'deep', 'wine', 'axe', 0.8, 0.55, 0.3, 'Lakewardens', { bandana: true }),
  A('Tobin', 1, 'm', 2, 'ash', 'tan', 'linen', 'axe', 0.45, 0.75, 0.5, null),
  A('Maren', 6, 'f', 6, 'sky', 'brown', 'navy', 'longsword', 0.7, 0.65, 0.4, 'Emberwake', { trousers: '#9ea4ae' }),
];
