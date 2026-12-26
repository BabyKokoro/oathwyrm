import '@fontsource/grenze-gotisch/latin-800.css';
import '@fontsource/alegreya-sans/latin-500.css';
import '@fontsource/alegreya-sans/latin-700.css';
import './style.css';
import * as THREE from 'three';
import { loadCharacters, CHARACTER_STEPS, Character } from './character.js';
import { Zone, Backdrop, SUN_DIR, ZONE_STEPS, BACKDROP_STEPS } from './world.js';
import { Trail, Crescents, Particles, Marker, Pointer, makePortal, makeShadow } from './fx.js';
import { SunShadows } from './shadows.js';
import { sfx, startAudio, sound, music, nowPlaying } from './audio.js';
import { Keys } from './keys.js';
import { Player } from './player.js';
import { Nav } from './nav.js';
import { Dummy } from './dummy.js';
import { Drop } from './loot.js';
import { Villager, Adventurer, VILLAGERS, adventurerList, startMastery } from './people.js';
import { NICE } from './lines.js';
import { UI, $, el } from './ui.js';
import { Windows } from './windows.js';
import { selectCharacter } from './select.js';
import { Tutorial, Quests } from './story.js';
import { createCharacter } from './creation.js';
import * as store from './save.js';

const TIPS = ['Skills need your weapon in your hands.', 'Press ~ to reach your second row of slots.', 'You can walk and jump while you attack.', 'The last hit of every combo is a full turn. It reaches everyone around you.', 'Adventurers remember you. Greet them twice.', 'Press Enter to talk to anyone nearby.', 'Drag a skill or a potion onto any slot of the bar.', 'Tap any direction twice to roll that way.', 'Press Ctrl to show the cursor. Hold a mouse button to turn the camera with it.', 'Hold the right mouse button with a longsword to guard, then let go to cut back.', 'Axe and hammer have their own right click attack.', 'Every key can be changed under Menu, Shortkeys.', 'The board in the square changes every in-game day.', 'Hobb lets you rest until morning, free of charge.', 'Scroll to look at your character up close.'];
const QUALITY = { low: 0.65, high: 1, ultra: 1.4 }; // ultra draws more pixels than the screen has, then shrinks the picture

class Game {
  constructor() {
    this.keys = {}; this.time = 0; this.hitstop = 0; this.people = []; this.adventurers = []; this.companions = []; this.villagers = {}; this.dummies = []; this.drops = []; this.conversations = 0; this.queue = []; this.mode = 'loading';
    this.settings = { quality: 'auto', cap: 60, volume: 0.6, music: 0.5, shake: true, shadows: true, fps: false, mouse: 1, doubleTap: true, keys: {} };
    try { Object.assign(this.settings, JSON.parse(localStorage.getItem('oathwyrm.settings') ?? '{}')); } catch { /* storage blocked */ }
    this.calm = !this.settings.shake; sound.volume = this.settings.volume; sound.music = this.settings.music; this.controls = new Keys(this.settings.keys);
    this.canvas = $('#view');
    this.renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, powerPreference: 'low-power' });
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = 0.95;
    this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(56, 1, 0.1, 900);
    this.scene.add(new THREE.HemisphereLight(new THREE.Color(0.5, 0.66, 0.92), new THREE.Color(0.3, 0.28, 0.19), 2.6));
    const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.8, 0.58), 6.2); sun.position.copy(SUN_DIR); this.scene.add(sun);
    this.scaler = { k: 1, frames: 0, t: 0, good: 0, top: 1, fps: 0 };
    this.trail = new Trail(this.scene); this.crescents = new Crescents(this.scene); this.particles = new Particles(this.scene); this.marker = new Marker(this.scene); this.pointer = new Pointer(this.scene); this.shadows = new SunShadows(this.scene, SUN_DIR);
    this.ui = new UI(this); this.windows = new Windows(this); this.ui.fps.hidden = !this.settings.fps;
    addEventListener('resize', () => this.resize()); this.resize(); this.bind();
  }
  resize() {
    const w = innerWidth, h = innerHeight; this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5) * (this.settings.quality === 'auto' ? this.scaler.k : QUALITY[this.settings.quality] ?? 1)); this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h; this.camera.fov = w / h < 1.2 ? 66 : 56; this.camera.updateProjectionMatrix(); this.particles.points.material.uniforms.scale.value = h * this.renderer.getPixelRatio() * 0.94;
  }
  /** Run something later in game time. */
  after(seconds, f) { this.queue.push({ at: this.time + seconds, f }); }
  sound(name, x) { sfx[name](x); }
  song() { return nowPlaying(); }
  // ---------- loading ----------
  async loading(label, total, job) {
    const box = $('#loading'), bar = $('#loading .fill'), tip = $('#loading .tip'), text = $('#loading .what'); box.hidden = false; box.classList.remove('gone'); text.textContent = label; let n = 0, i = Math.floor(Math.random() * TIPS.length);
    const rotate = () => { tip.textContent = TIPS[i++ % TIPS.length]; }; rotate(); const timer = setInterval(rotate, 4200), set = (k) => { bar.style.transform = `scaleX(${k})`; box.querySelector('[role=progressbar]').setAttribute('aria-valuenow', Math.round(k * 100)); }; set(0);
    try { await job(() => set(Math.min(1, ++n / total))); } finally { clearInterval(timer); }
    set(1); await new Promise((r) => setTimeout(r, 180));
  }
  reveal() { const b = $('#loading'); b.classList.add('gone'); setTimeout(() => { b.hidden = true; }, 450); }
  async boot() {
    this.all = store.load();
    await this.loading('Waking the wyrm', CHARACTER_STEPS + BACKDROP_STEPS + ZONE_STEPS, async (step) => {
      const zone = new Zone('train'); [, this.backdrop] = await Promise.all([loadCharacters(step), new Backdrop().load(step), zone.load(step)]); this.setZone(zone);
      this.backdrop.shore(zone.info); this.scene.add(this.backdrop.sky, this.backdrop.water);
    });
    this.loop = this.loop.bind(this); requestAnimationFrame(this.loop); this.reveal(); await this.lobby();
  }
  /** Character list, or the creation screens when there is nobody yet. */
  async lobby() {
    for (;;) {
      music('title');
      if (this.all.characters.length) {
        this.mode = 'select'; this.selectReady = false; const r = await selectCharacter(this); if (r.again) continue;
        if (r.play !== undefined) { startAudio(); this.all.last = r.play; this.save = this.all.characters[r.play]; await this.fade(true); await this.play(this.save.tutorial_done ? 'town' : 'train'); await this.fade(false); return; }
      }
      this.mode = 'create'; const c = await createCharacter(this, this.all.characters.length > 0); this.hero?.group.removeFromParent(); this.hero = null; if (!c) continue;
      startAudio(); this.all.characters.push(store.newSave(c.name, c.look, c.town)); this.all.last = this.all.characters.length - 1; this.persistAll();
    }
  }
  /** Leave the world and go back to the character list. */
  async toSelect() {
    this.persist(); this.release(); this.mode = 'loading'; await this.fade(true); this.ui.hud.hidden = true; this.clearPeople(); this.player?.group.removeFromParent(); this.player = null; this.tutorial = this.quests = null; this.ui.endTalk0(); this.save = null;
    if (this.zone.name !== 'train') { await this.loading('Back to the training ground', ZONE_STEPS, async (step) => { const z = new Zone('train'); await z.load(step); this.setZone(z); }); this.reveal(); }
    this.fade(false); await this.lobby();
  }
  /** Close the game. The menu asks first. */
  exit() {
    this.persist(); this.release(); music(null); this.mode = 'exit'; this.ui.hud.hidden = true; window.close();
    const box = el('section', { class: 'panel title' }, el('h1', {}, 'Oathwyrm'), el('p', {}, 'Your progress is saved. You can close this tab.'), el('button', { class: 'main', onclick: () => { box.remove(); this.toSelect(); } }, 'Back to characters')); this.ui.root.append(box);
  }
  /** Live model on the creation screens. */
  preview(look, pose) {
    if (!this.hero || this.hero.body.look.body !== look.body) { this.hero?.group.removeFromParent(); const body = new Character(look), group = new THREE.Group(); group.add(body.root, makeShadow()); group.children[1].position.y = 0.03; const at = [0, 3.6]; group.position.set(at[0], this.zone.height(...at), at[1]); this.scene.add(group); this.hero = { body, group, spin: 0.35, vel: 0 }; }
    this.hero.body.setLook({ ...look }); if (pose) this.previewPose(pose);
  }
  previewPose(p) { const b = this.hero?.body; if (!b) return; b.reach = null; b.draw(p === 'ready'); b.play(p === 'ready' ? b.stance(p) : p, 0.3); }
  fade(on) { const f = $('#fade'); f.classList.toggle('on', on); return new Promise((r) => setTimeout(r, 420)); }

  // ---------- zones ----------
  setZone(zone) {
    if (this.zone) { this.scene.remove(this.zone.group); this.zone.group.traverse((o) => { o.geometry?.dispose(); if (o.isInstancedMesh) o.dispose(); }); }
    this.zone = zone; this.nav = new Nav(zone); this.scene.add(zone.group); this.pointer.field = null; this.backdrop?.shore(zone.info);
    const p = zone.info.portal; if (p) { const m = makePortal(p.w, p.h); m.position.set(p.x, zone.height(p.x, p.z) + 0.02, p.z); m.rotation.y = p.r ?? 0; m.name = 'portal'; zone.group.add(m); }
  }
  clearPeople() { this.queue = []; for (const p of this.people) p.group.removeFromParent(); for (const d of this.dummies) d.root.removeFromParent(); this.people = []; this.adventurers = []; this.companions = []; this.villagers = {}; this.dummies = []; for (const d of this.drops) d.group.removeFromParent(); this.drops = []; this.nearDrop = null; this.yard = null; this.hitstop = 0; this.windows.closeAll(true); this.conversations = 0; this.marker.hide(); this.ui.clearWorld(); }
  add(p) { this.people.push(p); this.scene.add(p.group); return p; }
  villager(id, at) { const v = this.add(new Villager(this, VILLAGERS[id])); v.place(at[0], at[1]); v.home = v.yaw = v.aim = VILLAGERS[id].yaw ?? at[2] ?? 0; this.villagers[id] = v; return v; }
  /** Let an item fall to the ground, from the height of `from` if given. */
  dropItem(id, x, z, from) { const d = new Drop(this, id, x, z, from); this.drops.push(d); this.scene.add(d.group); return d; }
  take(d) {
    if (!this.drops.includes(d)) return; if (!store.addItem(this.save, d.id)) { this.ui.toast('Your bag is full'); return; }
    this.drops.splice(this.drops.indexOf(d), 1); d.group.removeFromParent(); const q = d.pos.clone(); q.y += 0.2; this.particles.burst(q, 16, { color: '#ffd98a', speed: 0.9, up: 1.8, size: 0.045, life: 0.6, gravity: 0.6 }); sfx.bag(); this.ui.toast(`${d.name} picked up`, 'good'); this.ui.fillBar(); this.windows.refresh('inventory'); this.persist(); this.emit('loot', d.id);
  }
  dummy(at, toward) { const d = new Dummy(this.zone, at[0], at[1], toward); this.dummies.push(d); this.scene.add(d.root); return d; }
  async play(name) {
    this.clearPeople(); const s = this.save;
    if (this.zone.name !== name) await this.loading(name === 'town' ? 'Walking to Hearthmere' : 'Travelling', ZONE_STEPS, async (step) => { const z = new Zone(name); await z.load(step); this.setZone(z); });
    this.zone.group.updateMatrixWorld(true);
    this.player?.group.removeFromParent(); this.player = new Player(this, s.player.appearance); this.scene.add(this.player.group);
    const P = this.zone.info.poi, p = this.player; p.place(P.spawn[0], P.spawn[1], Math.PI); p.locked = false; this.exitOpen = false; this.quests = null; this.tutorial = null;
    if (name === 'train') {
      for (const k of ['dummy1', 'dummy2', 'dummy3']) this.dummy(P[k], { x: 0, z: -3.4 });
      this.villager('trainer', P.trainer); this.ui.setQuests([]); this.ui.setGuide(null);
      if (s.tutorial_done) { this.exitOpen = true; p.place(P.exit[0], P.exit[1] + 6, 0); for (const [k, id] of [['dummy1', 'item.red_potion'], ['dummy3', 'item.blue_potion']]) this.dropItem(id, P[k][0] * 0.8, P[k][1] + 1.3); } else { this.tutorial = new Tutorial(this); this.tutorial.next(); }
    } else {
      this.tutorial = null; this.ui.setGuide(null);
      for (const id of ['oathkeeper', 'smith', 'alchemist', 'innkeeper']) this.villager(id, P[id]);
      this.yard = [this.dummy([P.yard[0] - 0.2, P.yard[1] + 2.0], { x: 2, z: P.yard[1] + 1.2 }), this.dummy([P.yard[0] - 0.4, P.yard[1] + 3.9], { x: 2, z: P.yard[1] + 4.2 })];
      s.world ??= {}; this.liveWhileAway();
      const spots = this.zone.info.stroll, start = Math.floor(Math.random() * spots.length);
      this.adventurers = adventurerList().map((d, i) => { const a = this.add(new Adventurer(this, { ...d, ...(s.world[d.name] ?? {}) })), [x, z] = a.near(P[spots[(start + i) % spots.length]], 1.4), q = this.nav.nearestOpen(this.nav.cell(x, z)); a.place(this.nav.x0 + (q % this.nav.w) * 0.5, this.nav.z0 + Math.floor(q / this.nav.w) * 0.5, Math.random() * 6); return a; });
      this.quests = new Quests(this); this.quests.refresh();
    }
    this.mode = 'play'; music(name); this.freeCursor = false; this.ui.hud.hidden = false; this.ui.fillBar(); this.party(); this.reveal(); this.ui.banner(name === 'town' ? 'Hearthmere' : 'Training ground', name === 'town' ? 'Town of the oath stone' : 'A short walk from Hearthmere'); this.capture();
  }
  /** The world moves on between sessions, up to one day's worth. */
  liveWhileAway() {
    const s = this.save, hours = Math.min(24, (Date.now() - Date.parse(s.saved_at ?? new Date())) / 36e5), news = []; if (hours < 0.5) return;
    for (const d of adventurerList()) { const a = { level: d.level, xp: 0, ...(s.world[d.name] ?? {}) }, up = store.gainXp(a, Math.round(hours * d.brave * 30)); a.mastery = Math.min(1, (a.mastery ?? startMastery(d.level)) + 0.012 * hours * (0.5 + d.brave)); s.world[d.name] = a; if (up) news.push(`${d.name} reached level ${a.level} while you were away.`); }
    this.after(1.5, () => news.slice(0, 4).forEach((t) => this.ui.feed(t, 'good')));
  }
  /** `to` is a zone name. The first trip to town ends the tutorial. */
  async travel(to = 'town') { this.exitOpen = false; if (to === 'town') this.save.tutorial_done = true; this.persist(); this.release(); this.windows.closeAll(true); this.player.locked = true; sfx.portal(); await this.fade(true); this.ui.hud.hidden = true; this.tutorial = null; await this.play(to); await this.fade(false); }
  portalFlash(at) { const q = at.clone(); q.y += 1; this.particles.burst(q, 30, { color: '#8ff5cf', speed: 1.5, up: 2.2, size: 0.07, life: 0.9, gravity: 0.3 }); }
  async sleep() { this.player.locked = true; sfx.door(); await this.fade(true); const s = this.save; s.game_day++; s.daily = { day: s.game_day, taken: false, hits: 0, done: false }; for (const a of this.adventurers) a.mood = Math.min(1, a.mood + 0.4); this.player.refresh(true); await new Promise((r) => setTimeout(r, 500)); await this.fade(false); this.player.locked = false; this.ui.banner(`Day ${s.game_day}`, 'New work is on the board'); }

  // ---------- combat ----------
  targets() { return this.dummies; }
  nearestTarget(pos, range, yaw) { let best = null, score = range; for (const d of this.targets()) { const dx = d.pos.x - pos.x, dz = d.pos.z - pos.z, r = Math.hypot(dx, dz); if (r > range) continue; const a = Math.abs(Math.atan2(Math.sin(Math.atan2(dx, dz) - yaw), Math.cos(Math.atan2(dx, dz) - yaw))); if (a > 1.25) continue; const v = r + a; if (v < score) { score = v; best = d.pos; } } return best; }
  strike(pos, dir, reach, half, damage, kind, struck = null) {
    let n = 0; for (const d of this.targets()) { if (struck?.has(d)) continue; const v = new THREE.Vector3().subVectors(d.pos, pos).setY(0), r = v.length(); if (r > reach || v.normalize().dot(dir) < Math.cos(half)) continue; struck?.add(d); this.hitDummy(d, damage, this.player, kind); n++; }
    if (n) this.emit(kind === 'cleave' ? 'cleave' : 'hit', n);
    if (kind === 'cleave' && !n) { const w = this.adventurers.find((a) => !a.away && !a.partner && a.distance(pos) < 5); if (w && this.time - (this.nice ?? -20) > 14) { this.nice = this.time; w.face(pos); w.say(NICE[Math.floor(Math.random() * NICE.length)]); } }
    return n;
  }
  hitDummy(d, damage, who, kind) {
    const mine = who === this.player, at = d.pos.clone(); at.y += 1.2; const from = kind === 'pull' ? d.pos.clone().multiplyScalar(2).sub(who.pos) : who.pos; d.hit(from, kind === 'cleave' || kind === 'slam' ? 4.4 : kind === 'pull' ? 3.8 : mine ? 2.6 : 1.8);
    if (d.pos.distanceTo(this.player.pos) > 16) return; const near = at.clone().lerp(who.pos.clone().setY(at.y), 0.18);
    this.particles.burst(near, mine ? 12 : 6, { color: '#d9b96c', speed: 2.6, up: 2.4, size: 0.04 }); if (mine) { this.particles.burst(near, 5, { color: '#fff2c8', speed: 4.5, up: 1.4, size: 0.03, life: 0.25, gravity: 0 }); this.ui.float(at, String(damage), this.player.crit ? 'crit' : kind ?? ''); sfx.hit(); }
  }
  blockers(p, r) { for (const o of this.dummies) this.pushOut(p, o.pos, r + 0.28); for (const o of this.people) if (!o.away) this.pushOut(p, o.pos, r + 0.2, 0.6); }
  pushOut(p, q, r, k = 1) { const dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz); if (d < r && d > 1e-4) { p.x += dx / d * (r - d) * k; p.z += dz / d * (r - d) * k; } }
  spread() { const P = this.people; for (let i = 0; i < P.length; i++) { if (P[i].away) continue; for (const d of this.dummies) this.pushOut(P[i].pos, d.pos, 0.55); for (let j = i + 1; j < P.length; j++) { if (P[j].away) continue; const a = P[i], b = P[j], dx = a.pos.x - b.pos.x, dz = a.pos.z - b.pos.z, d = Math.hypot(dx, dz); if (d < 0.62 && d > 1e-3) { const k = (0.62 - d) * 0.12 / d; if (!(a instanceof Villager)) { a.pos.x += dx * k; a.pos.z += dz * k; } if (!(b instanceof Villager)) { b.pos.x -= dx * k; b.pos.z -= dz * k; } } } } }
  emit(name, data) { this.tutorial?.event(name, data); if (name === 'hit' || name === 'cleave') this.quests?.hit(); }
  give(xp, title) {
    if (title) this.ui.toast(title, 'good'); this.ui.toast(`+${xp} XP`); sfx.quest(); const p = this.save.player, ups = store.gainXp(p, xp);
    if (ups) { sfx.level(); this.player.refresh(true); this.after(0.7, () => this.ui.banner(`Level ${p.level}`, `+${ups * 2} SP. Open the skill window to use it.`)); const q = this.player.pos.clone(); q.y += 0.2; this.particles.burst(q, 46, { color: '#ffd98a', speed: 1.6, up: 3.4, size: 0.055, life: 1.3, gravity: 1.2 }); }
    this.party(); this.windows.refreshAll(); this.persist();
  }
  stoneFlash() { const s = this.zone.info.poi.stone, q = new THREE.Vector3(s[0], this.zone.height(...s) + 1.6, s[1]); this.particles.burst(q, 60, { color: '#7ff0c0', speed: 2.4, up: 3.2, size: 0.07, life: 1.6, gravity: 0.2 }); }
  party() { const s = this.save; this.ui.setParty([{ name: s.player.name, level: s.player.level }, ...this.companions]); }
  persist() { const s = this.save; if (!s) return; s.saved_at = new Date().toISOString(); for (const a of this.adventurers) s.world[a.name] = { level: a.level, xp: a.xp, memory: a.memory, last: a.last, mastery: +a.mastery.toFixed(4) }; this.persistAll(); }
  persistAll() { this.saved = store.store(this.all); }

  // ---------- talking ----------
  /** Who the talk key means: the closest person, but whoever a quest waits for comes first. */
  nearby() { const p = this.player; let best = null, score = 2.7; for (const w of this.people) { if (w.away || w.fighting) continue; const d = w.distance(p.pos) + (w.companion ? 0.9 : 0) - (w.title ? 1 : 0) - (this.quests?.needs(w) ? 3 : 0); if (w.distance(p.pos) > 2.7) continue; if (d < score) { score = d; best = w; } } return best; }
  spot() {
    if (this.mode !== 'play' || this.player.locked || this.player.move || this.player.dodge || this.player.picking || !this.player.grounded) return null; const p = this.player.pos, P = this.zone.info.poi, near = (s, r) => Math.hypot(p.x - s[0], p.z - s[1]) < r;
    if (this.exitOpen && near(P.exit, 2.4)) return { text: this.save.tutorial_done ? 'Return to Hearthmere' : 'Travel to Hearthmere', go: () => this.travel() };
    if (this.zone.name === 'town' && near(P.portal, 3.2)) return { text: 'Enter the portal', go: () => this.windows.show('portal') };
    const board = P.board && near(P.board, 2.4), w = this.nearby(), post = w && Object.values(this.villagers).includes(w);
    if (w && (post || !board)) { const id = Object.keys(this.villagers).find((k) => this.villagers[k] === w); return { text: `Talk to ${w.name}`, go: () => id === 'trainer' ? (this.tutorial ? this.tutorial.talkTrainer() : Tutorial.after(this)) : id ? this.quests.talk(id) : this.quests.adventurer(w) }; }
    if (board) return { text: 'Read the notice board', go: () => this.quests.board() };
    return null;
  }
  /** The closest thing on the ground within reach. */
  spotDrop() { const p = this.player; if (p.busy || p.move) return null; let best = null, r = 1.9; for (const d of this.drops) { const q = Math.hypot(d.pos.x - p.pos.x, d.pos.z - p.pos.z); if (q < r && d.t > 0.5) { r = q; best = d; } } return best; }
  setTalking(on) { this.player.locked = on; if (on) this.windows.closeAll(true); this.ui.hud.classList.toggle('talking', on); this.keys = {}; if (on) this.release(); else this.capture(); }
  playerSays(text) {
    this.ui.bubble(this.player, text); const near = this.people.filter((w) => !w.away && w.distance(this.player.pos) < 9).sort((a, b) => a.distance(this.player.pos) - b.distance(this.player.pos)), named = near.find((w) => text.toLowerCase().includes(w.name.toLowerCase()));
    const list = named ? [named] : [near.find((w) => !w.companion) ?? near[0]]; if (!named && near.length > 2 && Math.random() < 0.35) list.push(near[2]);
    list.filter(Boolean).forEach((w, i) => this.after(0.7 + i * 1.5 + Math.random() * 0.5, () => { w.wait = 4; if (!w.fighting) w.route = null; w.reply(text); }));
    if (!list[0]) this.after(0.5, () => this.ui.feed('Nobody is close enough to hear you.'));
  }

  // ---------- input ----------
  /** True while the key of a movement action, or its arrow key, is held. */
  held(id) { return !!(this.keys[this.controls.map[id]] || this.keys[{ forward: 'ArrowUp', back: 'ArrowDown', left: 'ArrowLeft', right: 'ArrowRight' }[id]]); }
  capture() { if (this.mode !== 'play' || this.freeCursor || this.noLock || this.windows.any || this.player?.locked) return; try { const r = this.canvas.requestPointerLock?.(); r?.catch?.((e) => { if (e?.name === 'SecurityError' || e?.name === 'NotSupportedError') this.noLock = true; }); } catch { this.noLock = true; } }
  release() { if (!document.pointerLockElement) return; this.intended = true; document.exitPointerLock(); }
  /**
   * Ctrl: let go of the mouse, or take it back. While the cursor is free, holding a mouse button turns the camera and nothing attacks.
   * A click never changes this state, so Ctrl always does the opposite of what the screen shows. If the browser refuses to take the mouse back at once, the next key or click does it.
   */
  toggleCursor() {
    if (this.windows.any) return; this.freeCursor = !this.freeCursor;
    if (this.freeCursor) { this.release(); this.ui.toast(`Cursor shown (${this.controls.name('cursor')} to hide)`); return; }
    this.capture(); setTimeout(() => { if (!this.freeCursor && this.mode === 'play') this.ui.toast(this.captured || this.noLock ? 'Cursor hidden' : 'Move or click once to hide the cursor'); }, 260);
  }
  /** Browsers close the tab on Ctrl+W. In full screen the game may keep that key for itself. */
  async fullscreen() { try { if (document.fullscreenElement) { await document.exitFullscreen(); return; } await document.documentElement.requestFullscreen(); await navigator.keyboard?.lock?.(['KeyW', 'KeyS', 'KeyD', 'KeyF', 'Tab', 'ControlLeft']); } catch { this.ui.toast('This browser does not allow full screen here'); } }
  bind() {
    const c = this.canvas; let drag = null;
    document.addEventListener('pointerlockchange', () => { const on = document.pointerLockElement === c, meant = this.intended; this.intended = false; this.captured = on; document.body.classList.toggle('captured', on); if (on && (this.freeCursor || this.windows.any || this.mode !== 'play' || this.player?.locked)) { this.release(); return; } if (!on) this.letGo = performance.now(); if (!on && !meant && this.mode === 'play' && !this.player.locked && !this.windows.any && !this.freeCursor && document.hasFocus()) this.windows.show('menu'); });
    // Give up on hiding the cursor only when real clicks are refused again and again, as inside a frame that forbids it.
    document.addEventListener('pointerlockerror', () => { const now = performance.now(); if (now - (this.clicked ?? -1e4) < 800 && now - (this.letGo ?? -1e4) > 2500 && ++this.lockFails > 1) this.noLock = true; });
    this.lockFails = 0;
    c.addEventListener('contextmenu', (e) => e.preventDefault());
    c.addEventListener('mousedown', (e) => { startAudio(); this.clicked = performance.now(); if (this.mode === 'create') { drag = { hero: true }; return; } if (this.mode !== 'play') return; if (this.freeCursor || this.windows.any) { drag = { d: 0, b: -1 }; return; } if (this.captured) { if (e.button === 0) this.player.attack(); if (e.button === 2) this.player.heavy(true); return; } if (this.noLock && e.button === 2) this.player.heavy(true); drag = { d: 0, b: e.button }; if (!this.noLock) this.capture(); });
    addEventListener('mousemove', (e) => { const m = this.settings.mouse; if (this.mode === 'create' && drag && this.hero) { this.hero.spin += e.movementX * 0.011; return; } if (this.mode !== 'play') return; if (this.captured) { if (Math.abs(e.movementX) < 400) this.player.look(e.movementX * m, e.movementY * m); } else if (drag) { drag.d += Math.abs(e.movementX) + Math.abs(e.movementY); this.player.look(e.movementX * 1.4 * m, e.movementY * 1.4 * m); } });
    addEventListener('mouseup', (e) => { if (e.button === 2 && this.mode === 'play') this.player.heavy(false); if (drag && !drag.hero && !this.captured && this.noLock && !this.freeCursor && !this.windows.any && drag.b === 0 && drag.d < 6) this.player.attack(); drag = null; });
    c.addEventListener('wheel', (e) => { e.preventDefault(); if (this.mode === 'play' && !this.player.locked) this.player.wheel(e.deltaMode ? e.deltaY * 33 : e.deltaY); }, { passive: false });
    const press = { jump: () => this.player.jump(), dash: () => this.player.roll(), weapon: () => this.player.toggleWeapon(), row: () => this.ui.swapRow(), walk: () => { this.player.walking = !this.player.walking; this.ui.toast(this.player.walking ? 'Walking' : 'Running'); }, talk: () => this.near?.go(), loot: () => { if (this.nearDrop) this.player.pick(this.nearDrop); }, chat: () => this.ui.openSay(), cursor: () => this.toggleCursor(), inventory: () => this.windows.toggle('inventory'), character: () => this.windows.toggle('character'), skills: () => this.windows.toggle('skills') };
    const tapped = {};
    addEventListener('keydown', (e) => {
      if (this.mode !== 'play' || this.windows.binding || (e.target.tagName === 'INPUT' && e.target.type !== 'range') || this.player.locked || e.metaKey) return;
      const does = this.controls.action(e.code) ?? (e.key === '~' || e.key === '`' ? this.controls.action('Backquote') : undefined);
      if (e.ctrlKey && does !== 'cursor' && this.controls.map.cursor.startsWith('Control')) { if (['forward', 'back', 'left', 'right'].includes(does)) e.preventDefault(); else return; }
      if (this.windows.any) { // an open window takes the keyboard: only walking, Esc and the window's own key still work
        if (e.target.tagName === 'BUTTON' && ['Space', 'Enter'].includes(e.code)) return; if (e.target.tagName === 'INPUT' && e.code.startsWith('Arrow')) return;
        if (['forward', 'back', 'left', 'right'].includes(does) || e.code.startsWith('Arrow')) { e.preventDefault(); this.keys[e.code] = true; return; }
        if (does || e.code === 'Escape' || e.code.startsWith('Alt')) e.preventDefault(); if (e.repeat) return;
        if (e.code === 'Escape') this.windows.closeTop(); else if (this.windows.open.has(does)) this.windows.toggle(does); return;
      }
      if (!this.captured && !/^(Control|Shift|Alt|Meta|Escape)/.test(e.code)) this.capture();
      if (does || e.code.startsWith('Arrow') || e.code.startsWith('Alt')) e.preventDefault();
      this.keys[e.code] = true; if (e.repeat) return;
      if (e.code === 'Escape') { this.windows.show('menu'); return; }
      if (['forward', 'back', 'left', 'right'].includes(does)) { const now = performance.now(); if (this.settings.doubleTap && now - (tapped[does] ?? -1e3) < 280) { tapped[does] = -1e3; this.player.roll(); } else { for (const k in tapped) delete tapped[k]; tapped[does] = now; } }
      if (does?.startsWith('slot')) { const id = this.save.player.skill_bars[this.ui.row][Number(does.slice(4)) - 1]; if (id) this.player.use(id); } else press[does]?.();
    });
    addEventListener('beforeunload', (e) => { if (this.mode === 'play' && !this.manual) { this.persist(); e.preventDefault(); } });
    addEventListener('keyup', (e) => { this.keys[e.code] = false; }); addEventListener('blur', () => { this.keys = {}; this.player?.heavy(false); });
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.persist(); });
  }

  // ---------- frame ----------
  loop(now) {
    requestAnimationFrame(this.loop); if (this.manual) return; const gap = 1000 / this.settings.cap; this.last ??= now - gap; if (now - this.last < gap - 2.5) return; const real = (now - this.last) / 1000; this.last = now;
    this.adapt(real); this.step(Math.min(0.05, real)); this.draw(Math.min(0.05, real));
  }
  draw(dt) { this.windows.drawViews(this.renderer, dt); this.shadows.render(this); this.renderer.render(this.scene, this.camera); }
  step(dt) {
    const cam = this.camera; this.time += dt;
    if (this.mode === 'create' && this.hero) { const h = this.hero, y = h.group.position.y, wide = cam.aspect > 1.15; h.group.children[0].rotation.y = h.spin; h.body.update(dt); h.body.settle(dt); h.body.shade(this.zone.sunAt(0, 3.6)); const z = (h.zoom = THREE.MathUtils.damp(h.zoom ?? 0, this.closer ? 1 : 0, 4, dt)); cam.position.set(wide ? -0.15 + z * 0.02 : 0, y + 1.28 + z * 0.27, 3.6 + (wide ? 3.0 - z * 1.78 : 4.6 - z * 1.6)); cam.lookAt(wide ? -0.86 + z * 0.52 : 0, y + (wide ? 1.0 + z * 0.54 : 0.35 + z * 0.6), 3.6); }
    if (this.mode === 'select') this.selecting?.(dt, cam);
    if (this.mode === 'exit' && this.player) this.player.camera(cam, dt);
    if (this.mode === 'play') {
      if (this.queue.length) { const due = this.queue.filter((q) => q.at <= this.time); if (due.length) { this.queue = this.queue.filter((q) => q.at > this.time); due.forEach((q) => q.f()); } }
      this.player.update(dt); this.player.body.shade(this.zone.sunAt(this.player.pos.x, this.player.pos.z));
      if (this.ui.talking?.pos) { const a = this.player.pos, b = this.ui.talking.pos, side = Math.atan2(b.x - a.x, b.z - a.z); this.player.yaw += Math.atan2(Math.sin(side - this.player.yaw), Math.cos(side - this.player.yaw)) * Math.min(1, dt * 6); const mid = a.clone().lerp(b, 0.55), q = side + 1.95 + Math.PI * 0; const goal = new THREE.Vector3(mid.x + Math.sin(q) * 3, mid.y + 1.45, mid.z + Math.cos(q) * 3), look = mid.clone(); look.y += 0.98; const room = this.zone.clearance(look, goal.clone().sub(look).normalize(), 3.1); goal.sub(look).setLength(Math.max(1.6, Math.min(3.05, room))).add(look); const k = 1 - Math.exp(-5 * dt); (this.talkCam ??= { p: cam.position.clone(), l: this.player.cam.look.clone() }).p.lerp(goal, k); this.talkCam.l.lerp(look, k); cam.position.copy(this.talkCam.p); cam.lookAt(this.talkCam.l); }
      else { this.talkCam = null; this.player.camera(cam, dt); }
      this.player.body.root.visible = this.player.cam.cur > 0.95 || !!this.talkCam;
      for (const p of this.people) p.update(dt); this.spread(); for (const d of this.dummies) d.update(dt);
      this.crescents.update(dt); this.particles.update(dt); this.marker.update(this.time); this.marker.group.scale.setScalar(this.ui.talking ? 0.001 : 1); this.tutorial?.tick();
      const goal = this.marker.group.visible && !this.ui.talking ? this.marker.group.position : null; this.pointer.update(dt, this.time, this.player.pos, goal, this.nav, (x, z) => this.zone.height(x, z)); if (goal) this.ui.setDistance(this.pointer.distance > 3.4 ? this.pointer.length ?? this.pointer.distance : 0);
      document.body.classList.toggle('loose', !this.captured && !this.freeCursor && !this.noLock && !this.windows.any && !this.player.locked);
      for (const d of this.drops) d.update(dt); this.near = this.spot(); this.nearDrop = this.spotDrop(); this.ui.setPrompt([this.near && ['talk', this.near.text], this.nearDrop && ['loot', `Pick up ${this.nearDrop.name.toLowerCase()}`]].filter(Boolean)); this.ui.vitals(); cam.updateMatrixWorld(); this.ui.updateWorld(dt);
      if (this.quests && this.save.quest === 'meet' && this.time - (this.rq ?? 0) > 1.5) { this.rq = this.time; this.quests.refresh(); }
      if (this.time - (this.sv ?? 0) > 30) { this.sv = this.time; this.persist(); }
    }
    this.zone.update(this.time, cam); this.backdrop.update(cam);
  }
  /** Lower the resolution when the laptop struggles, raise it again when there is room. */
  adapt(dt) {
    const s = this.scaler; s.frames++; s.t += dt; if (s.t < 1.5) return; s.fps = s.frames / s.t; s.frames = s.t = 0;
    if (this.settings.fps) this.ui.fps.textContent = `${Math.round(s.fps)} FPS`;
    if (this.settings.quality !== 'auto' || document.hidden || this.mode === 'loading') return;
    if (s.fps < this.settings.cap * 0.82 && s.k > 0.55) { s.k = Math.max(0.55, s.k - 0.1); s.top = s.k + 0.1; s.good = 0; this.resize(); } else if (s.fps > this.settings.cap * 0.96 && ++s.good > 8 && s.k < Math.min(1, s.top)) { s.good = 0; s.k = Math.min(1, s.k + 0.05); this.resize(); } else if (s.good > 60) s.top = 1;
  }
}

document.querySelector('#version').textContent = `Version ${__VERSION__}`;
const start = async () => { const game = new Game(); window.oathwyrm = game; /* used by the automated tests */ await game.boot(); };
start().catch((e) => { console.error(e); $('#loading .what').textContent = 'The game could not start'; $('#loading .tip').textContent = /WebGL/i.test(String(e)) ? 'This browser has no 3D support. Turn on hardware acceleration, then reload.' : 'Check your connection, then reload the page.'; });
if (import.meta.env.PROD && 'serviceWorker' in navigator && !import.meta.env.VITE_NO_SW) {
  // Other apps on the same address may delete our stored files. Fetch them again, but never while a new version is on its way.
  navigator.serviceWorker.register(import.meta.env.BASE_URL + 'sw.js').then(async () => { const r = await navigator.serviceWorker.ready; await r.update(); if (!r.installing && !r.waiting) r.active.postMessage('refill'); }).catch(() => {});
}
