import '@fontsource/grenze-gotisch/latin-800.css';
import '@fontsource/alegreya-sans/latin-500.css';
import '@fontsource/alegreya-sans/latin-700.css';
import './style.css';
import * as THREE from 'three';
import { loadCharacters, CHARACTER_STEPS, Character } from './character.js';
import { Zone, Backdrop, SUN_DIR, ZONE_STEPS, BACKDROP_STEPS } from './world.js';
import { Trail, Crescents, Particles, Marker, makeShadow } from './fx.js';
import { sfx, startAudio, setVolume, sound } from './audio.js';
import { Player } from './player.js';
import { Nav } from './nav.js';
import { Dummy } from './dummy.js';
import { Villager, Companion, Adventurer, VILLAGERS, COMPANIONS, adventurerList } from './people.js';
import { NICE, COMPANION } from './lines.js';
import { UI, $, el, characterSheet } from './ui.js';
import { Tutorial, Quests } from './story.js';
import { createCharacter } from './creation.js';
import * as store from './save.js';

const TIPS = ['Dodge costs stamina. Leave some for the second hit.', 'Press ~ to reach your second row of skills.', 'Adventurers remember you. Greet them twice.', 'Press Enter to talk to anyone nearby.', 'Cleave hits everything in front of you.', 'The board in the square changes every in-game day.', 'Hobb lets you rest until morning, free of charge.'];
const QUALITY = { auto: 1, low: 0.65, high: 1.5 };

class Game {
  constructor() {
    this.keys = {}; this.time = 0; this.hitstop = 0; this.people = []; this.adventurers = []; this.companions = []; this.villagers = {}; this.dummies = []; this.conversations = 0; this.queue = []; this.mode = 'loading';
    this.settings = { quality: 'auto', cap: 60, volume: 0.6, shake: true, fps: false };
    try { Object.assign(this.settings, JSON.parse(localStorage.getItem('oathwyrm.settings') ?? '{}')); } catch { /* storage blocked */ }
    this.calm = !this.settings.shake; sound.volume = this.settings.volume;
    this.canvas = $('#view');
    this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, powerPreference: 'low-power' });
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = 0.95;
    this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(56, 1, 0.1, 900);
    this.scene.add(new THREE.HemisphereLight(new THREE.Color(0.5, 0.66, 0.92), new THREE.Color(0.3, 0.28, 0.19), 2.6));
    const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.8, 0.58), 6.2); sun.position.copy(SUN_DIR); this.scene.add(sun);
    this.scaler = { k: 1, frames: 0, t: 0, good: 0, top: 1, fps: 0 };
    this.trail = new Trail(this.scene); this.crescents = new Crescents(this.scene); this.particles = new Particles(this.scene); this.marker = new Marker(this.scene);
    this.ui = new UI(this); this.ui.fps.hidden = !this.settings.fps;
    addEventListener('resize', () => this.resize()); this.resize(); this.bind();
  }
  resize() {
    const w = innerWidth, h = innerHeight; this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5) * (this.settings.quality === 'auto' ? this.scaler.k : Math.min(1, QUALITY[this.settings.quality]))); this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h; this.camera.fov = w / h < 1.2 ? 66 : 56; this.camera.updateProjectionMatrix(); this.particles.points.material.uniforms.scale.value = h * this.renderer.getPixelRatio() * 0.94;
  }
  /** Run something later in game time, so it waits while the game is paused. */
  after(seconds, f) { this.queue.push({ at: this.time + seconds, f }); }
  sound(name, x) { sfx[name](x); }
  // ---------- loading ----------
  async loading(label, total, job) {
    const box = $('#loading'), bar = $('#loading .fill'), tip = $('#loading .tip'), text = $('#loading .what'); box.hidden = false; box.classList.remove('gone'); text.textContent = label; let n = 0, i = Math.floor(Math.random() * TIPS.length);
    const rotate = () => { tip.textContent = TIPS[i++ % TIPS.length]; }; rotate(); const timer = setInterval(rotate, 4200), set = (k) => { bar.style.transform = `scaleX(${k})`; box.querySelector('[role=progressbar]').setAttribute('aria-valuenow', Math.round(k * 100)); }; set(0);
    try { await job(() => set(Math.min(1, ++n / total))); } finally { clearInterval(timer); }
    set(1); await new Promise((r) => setTimeout(r, 180));
  }
  reveal() { const b = $('#loading'); b.classList.add('gone'); setTimeout(() => { b.hidden = true; }, 450); }
  async boot() {
    this.save = store.load(); const first = this.save?.tutorial_done ? 'town' : 'train';
    await this.loading('Waking the wyrm', CHARACTER_STEPS + BACKDROP_STEPS + ZONE_STEPS, async (step) => {
      const zone = new Zone(first); [, this.backdrop] = await Promise.all([loadCharacters(step), new Backdrop().load(step), zone.load(step)]); this.setZone(zone);
      this.scene.add(this.backdrop.sky, this.backdrop.water);
    });
    this.loop = this.loop.bind(this); requestAnimationFrame(this.loop);
    if (this.save) return this.title(first);
    this.mode = 'create'; this.reveal(); await this.newCharacter();
  }
  title(first) {
    this.mode = 'title'; const s = this.zone.info.poi.spawn; this.titleAt = first === 'town' ? { p: [2.4, 3.2, 6], l: [0, 2.2, -14] } : { p: [2.2, 2.6, 11], l: [0, 1.4, -4] }; this.camera.position.set(...this.titleAt.p); this.reveal(); void s;
    const p = this.save.player, panel = el('section', { class: 'panel title' }, el('h1', {}, 'Oathwyrm'), el('p', {}, `${p.name}, level ${p.level} Warrior`), el('button', { class: 'main', onclick: async () => { startAudio(); panel.remove(); await this.play(first); } }, 'Continue'), el('button', { onclick: () => this.confirmNew(panel) }, 'New character'));
    this.ui.root.append(panel); $('.main', panel).focus();
  }
  confirmNew(panel) {
    const box = el('section', { class: 'panel title', role: 'alertdialog' }, el('h2', {}, 'Delete this character?'), el('p', {}, `${this.save.player.name} will be gone for good.`), el('button', { class: 'main', onclick: () => box.replaceWith(panel) }, 'Keep character'), el('button', { onclick: () => { store.erase(); location.reload(); } }, 'Delete and start over')); panel.replaceWith(box);
  }
  async newCharacter() {
    const c = await createCharacter(this); startAudio(); this.save = store.newSave(c.name, c.look, c.town); this.persist(); this.hero?.group.removeFromParent(); this.hero = null;
    $('#loading .what').textContent = 'Travelling'; await this.fade(true); await this.play('train'); await this.fade(false);
  }
  /** Live model on the creation screens. */
  preview(look, pose) {
    if (!this.hero || this.hero.body.look.body !== look.body) { this.hero?.group.removeFromParent(); const body = new Character(look), group = new THREE.Group(); group.add(body.root, makeShadow()); group.children[1].position.y = 0.03; const at = [0, 3.6]; group.position.set(at[0], this.zone.height(...at), at[1]); this.scene.add(group); this.hero = { body, group, spin: 0.35, vel: 0 }; }
    this.hero.body.setLook({ ...look }); if (pose) this.previewPose(pose);
  }
  previewPose(p) { const b = this.hero?.body; if (!b) return; b.draw(p === 'ready'); b.play(p, 0.3); }
  fade(on) { const f = $('#fade'); f.classList.toggle('on', on); return new Promise((r) => setTimeout(r, 420)); }

  // ---------- zones ----------
  setZone(zone) {
    if (this.zone) { this.scene.remove(this.zone.group); this.zone.group.traverse((o) => { o.geometry?.dispose(); if (o.isInstancedMesh) o.dispose(); }); }
    this.zone = zone; this.nav = new Nav(zone); this.scene.add(zone.group);
  }
  clearPeople() { this.queue = []; for (const p of this.people) p.group.removeFromParent(); for (const d of this.dummies) d.root.removeFromParent(); this.people = []; this.adventurers = []; this.companions = []; this.villagers = {}; this.dummies = []; this.yard = null; this.conversations = 0; this.marker.hide(); this.ui.clearWorld(); }
  add(p) { this.people.push(p); this.scene.add(p.group); return p; }
  villager(id, at) { const v = this.add(new Villager(this, VILLAGERS[id])); v.place(at[0], at[1]); v.home = v.yaw = v.aim = VILLAGERS[id].yaw ?? at[2] ?? 0; this.villagers[id] = v; return v; }
  dummy(at, toward) { const d = new Dummy(this.zone, at[0], at[1], toward); this.dummies.push(d); this.scene.add(d.root); return d; }
  async play(name) {
    this.clearPeople(); const s = this.save;
    if (this.zone.name !== name) await this.loading(name === 'town' ? 'Walking to Hearthmere' : 'Travelling', ZONE_STEPS, async (step) => { const z = new Zone(name); await z.load(step); this.setZone(z); });
    this.zone.group.updateMatrixWorld(true);
    if (!this.player) { this.player = new Player(this, s.player.appearance); this.scene.add(this.player.group); }
    const P = this.zone.info.poi, p = this.player; p.place(P.spawn[0], P.spawn[1], Math.PI); p.locked = false; this.exitOpen = false;
    s.companions ??= COMPANIONS.map((c) => ({ name: c.name, level: 1, xp: 0 }));
    this.companions = COMPANIONS.map((c, i) => { const q = this.add(new Companion(this, { ...c, ...s.companions[i] })); q.place(P.spawn[0] + c.side * 1.5, P.spawn[1] + 1.2, Math.PI); return q; });
    if (name === 'train') {
      for (const k of ['dummy1', 'dummy2', 'dummy3']) this.dummy(P[k], { x: 0, z: -3.4 });
      this.villager('trainer', P.trainer); this.companions[0].drill = this.dummies[0]; this.companions[1].drill = this.dummies[2];
      this.companions.forEach((c) => { c.place(c.drill.stand.x, c.drill.stand.z); });
      this.tutorial = new Tutorial(this); this.quests = null; this.ui.setQuests([]); this.tutorial.next();
    } else {
      this.tutorial = null; this.ui.setGuide(null);
      for (const id of ['oathkeeper', 'smith', 'alchemist', 'innkeeper']) this.villager(id, P[id]);
      this.yard = [this.dummy([P.yard[0] - 0.2, P.yard[1] + 2.0], { x: 2, z: P.yard[1] + 1.2 }), this.dummy([P.yard[0] - 0.4, P.yard[1] + 3.9], { x: 2, z: P.yard[1] + 4.2 })];
      s.world ??= {}; this.liveWhileAway();
      const spots = ['mid', 'square_e', 'lake', 'stall1', 'lane_e', 'square_w', 'bench1', 'stall2', 'south', 'lane_w', 'bench2', 'board'];
      this.adventurers = adventurerList().map((d, i) => { const a = this.add(new Adventurer(this, { ...d, ...(s.world[d.name] ?? {}) })), [x, z] = a.near(P[spots[i]], 1.4), q = this.nav.nearestOpen(this.nav.cell(x, z)); a.place(this.nav.x0 + (q % this.nav.w) * 0.5, this.nav.z0 + Math.floor(q / this.nav.w) * 0.5, Math.random() * 6); return a; });
      this.quests = new Quests(this); this.quests.refresh();
      this.after(5.2, () => this.companions[1].say(COMPANION.Ysolde.town[0])); this.after(9, () => this.companions[0].say(COMPANION.Brannoc.town[0]));
    }
    this.mode = 'play'; this.ui.hud.hidden = false; this.ui.fillBar(); this.party(); this.reveal(); this.ui.banner(name === 'town' ? 'Hearthmere' : 'Training ground', name === 'town' ? 'Town of the oath stone' : 'A short walk from Hearthmere'); this.capture();
  }
  /** The world moves on between sessions, up to one day's worth. */
  liveWhileAway() {
    const s = this.save, hours = Math.min(24, (Date.now() - Date.parse(s.saved_at ?? new Date())) / 36e5), news = []; if (hours < 0.5) return;
    for (const d of adventurerList()) { const a = { level: d.level, xp: 0, ...(s.world[d.name] ?? {}) }, up = store.gainXp(a, Math.round(hours * d.brave * 30)); s.world[d.name] = a; if (up) news.push(`${d.name} reached level ${a.level} while you were away.`); }
    this.after(1.5, () => news.slice(0, 4).forEach((t) => this.ui.feed(t, 'good')));
  }
  async travel() { this.exitOpen = false; this.save.tutorial_done = true; this.persist(); this.release(); this.player.locked = true; this.ui.hud.hidden = true; await this.fade(true); await this.play('town'); await this.fade(false); }
  async sleep() { this.player.locked = true; await this.fade(true); const s = this.save; s.game_day++; s.daily = { day: s.game_day, taken: false, hits: 0, done: false }; for (const a of this.adventurers) a.mood = Math.min(1, a.mood + 0.4); this.player.stamina = 100; await new Promise((r) => setTimeout(r, 500)); await this.fade(false); this.player.locked = false; this.ui.banner(`Day ${s.game_day}`, 'New work is on the board'); }

  // ---------- combat ----------
  targets() { return this.dummies; }
  nearestTarget(pos, range, yaw) { let best = null, score = range; for (const d of this.targets()) { const dx = d.pos.x - pos.x, dz = d.pos.z - pos.z, r = Math.hypot(dx, dz); if (r > range) continue; const a = Math.abs(Math.atan2(Math.sin(Math.atan2(dx, dz) - yaw), Math.cos(Math.atan2(dx, dz) - yaw))); if (a > 1.25) continue; const v = r + a; if (v < score) { score = v; best = d.pos; } } return best; }
  strike(pos, dir, reach, half, damage, kind) {
    let n = 0; for (const d of this.targets()) { const v = new THREE.Vector3().subVectors(d.pos, pos).setY(0), r = v.length(); if (r > reach || v.normalize().dot(dir) < Math.cos(half)) continue; this.hitDummy(d, damage, this.player, kind); n++; }
    if (n) this.emit(kind === 'cleave' ? 'cleave' : 'hit', n);
    if (kind === 'cleave' && !n) { const w = this.adventurers.find((a) => !a.away && !a.partner && a.distance(pos) < 5); if (w && this.time - (this.nice ?? -20) > 14) { this.nice = this.time; w.face(pos); w.say(NICE[Math.floor(Math.random() * NICE.length)]); } }
    return n;
  }
  hitDummy(d, damage, who, kind) {
    const mine = who === this.player, at = d.pos.clone(); at.y += 1.2; d.hit(who.pos, kind === 'cleave' ? 4.4 : mine ? 2.6 : 1.8);
    if (d.pos.distanceTo(this.player.pos) > 16) return; const near = at.clone().lerp(who.pos.clone().setY(at.y), 0.18);
    this.particles.burst(near, mine ? 12 : 6, { color: '#d9b96c', speed: 2.6, up: 2.4, size: 0.04 }); if (mine) { this.particles.burst(near, 5, { color: '#fff2c8', speed: 4.5, up: 1.4, size: 0.03, life: 0.25, gravity: 0 }); this.ui.float(at, String(damage), kind ?? ''); sfx.hit(); }
  }
  blockers(p, r) { for (const o of this.dummies) this.pushOut(p, o.pos, r + 0.28); for (const o of this.people) if (!o.away) this.pushOut(p, o.pos, r + 0.2, 0.6); }
  pushOut(p, q, r, k = 1) { const dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz); if (d < r && d > 1e-4) { p.x += dx / d * (r - d) * k; p.z += dz / d * (r - d) * k; } }
  spread() { const P = this.people; for (let i = 0; i < P.length; i++) { if (P[i].away) continue; for (const d of this.dummies) this.pushOut(P[i].pos, d.pos, 0.55); for (let j = i + 1; j < P.length; j++) { if (P[j].away) continue; const a = P[i], b = P[j], dx = a.pos.x - b.pos.x, dz = a.pos.z - b.pos.z, d = Math.hypot(dx, dz); if (d < 0.62 && d > 1e-3) { const k = (0.62 - d) * 0.12 / d; if (!(a instanceof Villager)) { a.pos.x += dx * k; a.pos.z += dz * k; } if (!(b instanceof Villager)) { b.pos.x -= dx * k; b.pos.z -= dz * k; } } } } }
  emit(name, data) { this.tutorial?.event(name, data); if (name === 'hit' || name === 'cleave') this.quests?.hit(); }
  give(xp, title) {
    if (title) this.ui.toast(title, 'good'); this.ui.toast(`+${xp} XP`); sfx.quest(); const p = this.save.player, ups = store.gainXp(p, xp); for (const c of this.companions) store.gainXp(c, xp);
    if (ups) { sfx.level(); this.after(0.7, () => this.ui.banner(`Level ${p.level}`, 'You feel stronger')); const q = this.player.pos.clone(); q.y += 0.2; this.particles.burst(q, 46, { color: '#ffd98a', speed: 1.6, up: 3.4, size: 0.055, life: 1.3, gravity: 1.2 }); const c = this.companions[Math.floor(Math.random() * 2)]; this.after(2.4, () => c.say(COMPANION[c.name].level[0])); }
    this.party(); this.persist();
  }
  stoneFlash() { const s = this.zone.info.poi.stone, q = new THREE.Vector3(s[0], this.zone.height(...s) + 1.6, s[1]); this.particles.burst(q, 60, { color: '#7ff0c0', speed: 2.4, up: 3.2, size: 0.07, life: 1.6, gravity: 0.2 }); }
  party() { const s = this.save; this.ui.setParty([{ name: s.player.name, level: s.player.level }, ...this.companions]); }
  persist() { const s = this.save; if (!s) return; s.saved_at = new Date().toISOString(); if (this.companions.length) s.companions = this.companions.map(({ name, level, xp }) => ({ name, level, xp })); for (const a of this.adventurers) s.world[a.name] = { level: a.level, xp: a.xp, memory: a.memory, last: a.last }; this.saved = store.store(s); }

  // ---------- talking ----------
  nearby() { const p = this.player; let best = null, score = 2.7; for (const w of this.people) { if (w.away || w.fighting) continue; const d = w.distance(p.pos) + (w.companion ? 0.9 : 0) - (w.title ? 1 : 0); if (w.distance(p.pos) > 2.7) continue; if (d < score) { score = d; best = w; } } return best; }
  spot() {
    if (this.mode !== 'play' || this.player.locked || this.player.move) return null; const p = this.player.pos, P = this.zone.info.poi, near = (s, r) => Math.hypot(p.x - s[0], p.z - s[1]) < r;
    if (this.exitOpen && near(P.exit, 2.6)) return { text: 'Travel to Hearthmere', go: () => this.travel() };
    const board = P.board && near(P.board, 2.4), w = this.nearby(), post = w && Object.values(this.villagers).includes(w);
    if (w && (post || !board)) { const id = Object.keys(this.villagers).find((k) => this.villagers[k] === w); return { text: `Talk to ${w.name}`, go: () => id === 'trainer' ? this.tutorial.talkTrainer() : id ? this.quests.talk(id) : w.companion ? (this.quests ?? new Quests(this)).companion(w) : this.quests.adventurer(w) }; }
    if (board) return { text: 'Read the notice board', go: () => this.quests.board() };
    return null;
  }
  setTalking(on) { this.player.locked = on; this.ui.hud.classList.toggle('talking', on); this.keys = {}; if (on) this.release(); else this.capture(); }
  playerSays(text) {
    this.ui.bubble(this.player, text); const near = this.people.filter((w) => !w.away && w.distance(this.player.pos) < 9).sort((a, b) => a.distance(this.player.pos) - b.distance(this.player.pos)), named = near.find((w) => text.toLowerCase().includes(w.name.toLowerCase()));
    const list = named ? [named] : [near.find((w) => !w.companion) ?? near[0]]; if (!named && near.length > 2 && Math.random() < 0.35) list.push(near[2]);
    list.filter(Boolean).forEach((w, i) => this.after(0.7 + i * 1.5 + Math.random() * 0.5, () => { w.wait = 4; if (!w.fighting) w.route = null; w.reply(text); }));
    if (!list[0]) this.after(0.5, () => this.ui.feed('Nobody is close enough to hear you.'));
  }

  // ---------- input ----------
  capture() { if (this.mode !== 'play' || this.noLock) return; try { const r = this.canvas.requestPointerLock?.(); r?.catch?.(() => {}); } catch { this.noLock = true; } }
  release() { this.intended = true; if (document.pointerLockElement) document.exitPointerLock(); setTimeout(() => { this.intended = false; }, 200); }
  bind() {
    const c = this.canvas; let drag = null;
    document.addEventListener('pointerlockchange', () => { const on = document.pointerLockElement === c; this.captured = on; document.body.classList.toggle('captured', on); if (!on && !this.intended && this.mode === 'play' && !this.player.locked) this.pause(); });
    document.addEventListener('pointerlockerror', () => { if (++this.lockFails > 1) this.noLock = true; });
    this.lockFails = 0;
    c.addEventListener('contextmenu', (e) => e.preventDefault());
    c.addEventListener('mousedown', (e) => { startAudio(); if (this.mode === 'create') { drag = { hero: true }; return; } if (this.mode !== 'play') return; if (this.captured) { if (e.button === 0) this.player.attack(); return; } drag = { d: 0, b: e.button }; if (!this.noLock) this.capture(); });
    addEventListener('mousemove', (e) => { if (this.mode === 'create' && drag) { this.hero.spin += e.movementX * 0.011; return; } if (this.mode !== 'play') return; if (this.captured) { if (Math.abs(e.movementX) < 400) this.player.look(e.movementX, e.movementY); } else if (drag) { drag.d += Math.abs(e.movementX) + Math.abs(e.movementY); this.player.look(e.movementX * 1.4, e.movementY * 1.4); } });
    addEventListener('mouseup', () => { if (drag && !drag.hero && !this.captured && this.noLock && drag.b === 0 && drag.d < 6) this.player.attack(); drag = null; });
    addEventListener('keydown', (e) => {
      if (this.mode === 'paused') { if (e.code === 'Escape' && !e.repeat) { e.preventDefault(); this.resume(); } return; }
      if (this.mode !== 'play' || e.target.tagName === 'INPUT') return;
      if (this.player.locked) return;
      if (['Space', 'ArrowUp', 'ArrowDown', 'Tab', 'Backquote', 'Quote'].includes(e.code) || e.code.startsWith('Digit')) e.preventDefault();
      this.keys[e.code] = true; if (e.repeat) return;
      if (e.code.startsWith('Digit')) { const i = (Number(e.code[5]) + 9) % 10, id = this.save.player.skill_bars[this.ui.row][i]; if (id) this.player.skill(id); }
      else if (e.code === 'Space') this.player.roll(); else if (e.code === 'Backquote' || e.key === '~' || e.key === '`') this.ui.swapRow(); else if (e.code === 'KeyF') this.near?.go(); else if (e.code === 'Enter') { e.preventDefault(); this.ui.openSay(); } else if (e.code === 'KeyC') this.pause('sheet'); else if (e.code === 'Escape') this.pause(); else if (e.code === 'KeyR') this.ui.toast('Your ultimate wakes at level 40'); else if (e.code === 'KeyQ') this.ui.toast('You have no potions yet');
    });
    addEventListener('keyup', (e) => { this.keys[e.code] = false; }); addEventListener('blur', () => { this.keys = {}; });
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.persist(); });
  }
  pause(view = 'menu') {
    if (this.mode !== 'play') return; this.mode = 'paused'; this.keys = {}; this.release(); this.menu = view === 'sheet' ? characterSheet(this, () => this.resume()) : this.menuPanel(); const back = el('div', { class: 'shade' }, this.menu); this.ui.root.append(back); this.shade = back; $('button.main', back)?.focus(); this.persist();
  }
  resume() { this.shade?.remove(); this.mode = 'play'; this.capture(); }
  menuPanel() {
    const s = this.settings, keep = () => { try { localStorage.setItem('oathwyrm.settings', JSON.stringify(s)); } catch { /* storage blocked */ } this.scaler.k = 1; this.scaler.top = 1; this.resize(); };
    const choice = (label, key, list) => { const row = el('div', { class: 'options' }), draw = () => row.replaceChildren(...list.map(([v, t]) => el('button', { 'aria-pressed': s[key] === v, onclick: () => { sfx.click(); s[key] = v; keep(); this.calm = !s.shake; this.ui.fps.hidden = !s.fps; draw(); } }, t))); draw(); return el('fieldset', {}, el('legend', {}, label), row); };
    const vol = el('input', { type: 'range', min: 0, max: 1, step: 0.05, value: s.volume, 'aria-label': 'Volume', oninput: () => { s.volume = Number(vol.value); setVolume(s.volume); keep(); } });
    const keys = [['W A S D', 'Move'], ['Shift', 'Walk'], ['Mouse', 'Look'], ['Left click', 'Attack'], ['Space', 'Dodge'], ['1 to 0', 'Skills'], ['~', 'Switch skill row'], ['F', 'Talk'], ['Enter', 'Chat'], ['C', 'Character']];
    return el('section', { class: 'panel menu', role: 'dialog', 'aria-label': 'Menu' }, el('header', {}, el('h2', {}, 'Paused')), el('div', { class: 'cols' },
      el('div', {}, choice('Quality', 'quality', [['auto', 'Auto'], ['low', 'Low'], ['high', 'High']]), choice('Frame limit', 'cap', [[30, '30 FPS'], [60, '60 FPS']]), choice('Camera shake', 'shake', [[true, 'On'], [false, 'Off']]), choice('Show FPS', 'fps', [[true, 'On'], [false, 'Off']]), el('fieldset', {}, el('legend', {}, 'Volume'), vol)),
      el('div', {}, el('h3', {}, 'Controls'), el('dl', {}, keys.map(([k, t]) => [el('dt', {}, k), el('dd', {}, t)]).flat()), this.saved === false ? el('p', { class: 'hint bad' }, 'This browser blocks saving. Progress lasts until you close the page.') : null)),
      el('footer', {}, this.tutorial ? el('button', { onclick: () => { this.shade.remove(); this.mode = 'play'; this.travel(); } }, 'Skip tutorial') : null, el('button', { onclick: () => { this.shade.remove(); this.mode = 'play'; this.pause('sheet'); } }, 'Character'), el('button', { class: 'main', onclick: () => this.resume() }, 'Resume')));
  }

  // ---------- frame ----------
  loop(now) {
    requestAnimationFrame(this.loop); if (this.manual) return; const gap = 1000 / this.settings.cap; this.last ??= now - gap; if (now - this.last < gap - 2.5) return; const real = (now - this.last) / 1000; this.last = now;
    this.adapt(real); this.step(Math.min(0.05, real)); this.renderer.render(this.scene, this.camera);
  }
  step(dt) {
    const cam = this.camera; if (this.mode !== 'paused') this.time += dt;
    if (this.mode === 'create' && this.hero) { const h = this.hero, y = h.group.position.y, wide = cam.aspect > 1.15; h.group.children[0].rotation.y = h.spin; h.body.update(dt); h.body.shade(this.zone.sunAt(0, 3.6)); const z = (h.zoom = THREE.MathUtils.damp(h.zoom ?? 0, this.closer ? 1 : 0, 4, dt)); cam.position.set(wide ? -0.15 + z * 0.02 : 0, y + 1.28 + z * 0.27, 3.6 + (wide ? 3.0 - z * 1.45 : 4.6 - z * 1.6)); cam.lookAt(wide ? -0.86 + z * 0.42 : 0, y + (wide ? 1.0 + z * 0.47 : 0.35 + z * 0.6), 3.6); }
    if (this.mode === 'title') { const a = this.titleAt; cam.position.x = a.p[0] + Math.sin(this.time * 0.12) * 0.7; cam.position.y = a.p[1] + this.zone.height(a.p[0], a.p[2]); cam.position.z = a.p[2]; cam.lookAt(...a.l); }
    if (this.mode === 'play') {
      if (this.queue.length) { const due = this.queue.filter((q) => q.at <= this.time); if (due.length) { this.queue = this.queue.filter((q) => q.at > this.time); due.forEach((q) => q.f()); } }
      this.player.update(dt); this.player.body.shade(this.zone.sunAt(this.player.pos.x, this.player.pos.z));
      if (this.ui.talking?.pos) { const a = this.player.pos, b = this.ui.talking.pos, side = Math.atan2(b.x - a.x, b.z - a.z); this.player.yaw += Math.atan2(Math.sin(side - this.player.yaw), Math.cos(side - this.player.yaw)) * Math.min(1, dt * 6); const mid = a.clone().lerp(b, 0.55), q = side + 1.95 + Math.PI * 0; const goal = new THREE.Vector3(mid.x + Math.sin(q) * 3, mid.y + 1.45, mid.z + Math.cos(q) * 3), look = mid.clone(); look.y += 0.98; const room = this.zone.clearance(look, goal.clone().sub(look).normalize(), 3.1); goal.sub(look).setLength(Math.max(1.6, Math.min(3.05, room))).add(look); const k = 1 - Math.exp(-5 * dt); (this.talkCam ??= { p: cam.position.clone(), l: this.player.cam.look.clone() }).p.lerp(goal, k); this.talkCam.l.lerp(look, k); cam.position.copy(this.talkCam.p); cam.lookAt(this.talkCam.l); }
      else { this.talkCam = null; this.player.camera(cam, dt); }
      this.player.body.root.visible = this.player.cam.cur > 0.95 || !!this.talkCam;
      for (const p of this.people) p.update(dt); this.spread(); for (const d of this.dummies) d.update(dt);
      this.crescents.update(dt); this.particles.update(dt); this.marker.update(this.time); this.marker.group.scale.setScalar(this.ui.talking ? 0.001 : 1); this.tutorial?.tick();
      this.near = this.spot(); this.ui.setPrompt(this.near?.text ?? null); this.ui.vitals(); cam.updateMatrixWorld(); this.ui.updateWorld(dt);
      if (this.quests && this.save.quest === 'meet' && this.time - (this.rq ?? 0) > 1.5) { this.rq = this.time; this.quests.refresh(); }
      if (this.time - (this.sv ?? 0) > 30) { this.sv = this.time; this.persist(); }
    }
    this.zone.update(this.time, cam); this.backdrop.update(cam);
  }
  /** Lower the resolution when the laptop struggles, raise it again when there is room. */
  adapt(dt) {
    const s = this.scaler; s.frames++; s.t += dt; if (s.t < 1.5) return; s.fps = s.frames / s.t; s.frames = s.t = 0;
    if (this.settings.fps) this.ui.fps.textContent = `${Math.round(s.fps)} FPS · ${this.renderer.domElement.width}×${this.renderer.domElement.height} · ${this.renderer.info.render.calls} calls · ${Math.round(this.renderer.info.render.triangles / 1000)}k tris`;
    if (this.settings.quality !== 'auto' || document.hidden || this.mode === 'loading') return;
    if (s.fps < this.settings.cap * 0.82 && s.k > 0.55) { s.k = Math.max(0.55, s.k - 0.1); s.top = s.k + 0.1; s.good = 0; this.resize(); } else if (s.fps > this.settings.cap * 0.96 && ++s.good > 8 && s.k < Math.min(1, s.top)) { s.good = 0; s.k = Math.min(1, s.k + 0.05); this.resize(); } else if (s.good > 60) s.top = 1;
  }
}

const game = new Game();
window.oathwyrm = game; // used by the automated tests
game.boot().catch((e) => { console.error(e); $('#loading .what').textContent = 'The game could not start'; $('#loading .tip').textContent = /WebGL/i.test(String(e)) ? 'This browser has no 3D support. Turn on hardware acceleration, then reload.' : 'Check your connection, then reload the page.'; });
if (import.meta.env.PROD && 'serviceWorker' in navigator && !import.meta.env.VITE_NO_SW) navigator.serviceWorker.register(import.meta.env.BASE_URL + 'sw.js').catch(() => {});
