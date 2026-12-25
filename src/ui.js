import * as THREE from 'three';
import { sfx } from './audio.js';
import { WEAPONS } from './weapons.js';
import { xpToNext, LEVEL_CAP } from './save.js';

export const $ = (s, r = document) => r.querySelector(s);
export function el(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'class') e.className = v; else if (k.startsWith('aria-') && typeof v === 'boolean') e.setAttribute(k, String(v)); else if (v !== undefined && v !== null && v !== false) e.setAttribute(k, v === true ? '' : v);
  e.append(...kids.flat().filter((k) => k !== null && k !== undefined && k !== false));
  return e;
}
const icon = (d, extra = '') => { const s = el('span', { class: 'ico', 'aria-hidden': 'true' }); s.innerHTML = `<svg viewBox="0 0 36 36">${d}</svg>${extra}`; return s; };
const CLEAVE = '<path d="M7 28L24 11L30 6L25 12L8 30Z" fill="#E9EEF0"/><path d="M4 20C10 30 22 34 32 24" fill="none" stroke="#7FF0C0" stroke-width="3" stroke-linecap="round"/>';
export const SKILLS = { 'skill.cleave': { name: 'Cleave', icon: CLEAVE, cooldown: 4 } };

export class UI {
  constructor(game) {
    this.game = game; this.root = $('#ui'); this.bubbles = new Map(); this.tags = new Map(); this.floats = []; this.row = 0; this.v = new THREE.Vector3();
    this.world = el('div', { class: 'world' }); this.hud = el('div', { class: 'hud', hidden: true }); this.root.append(this.world, this.hud);
    this.party = el('section', { class: 'party', 'aria-label': 'Party' }); this.quests = el('section', { class: 'quests', 'aria-label': 'Quests' });
    this.guide = el('section', { class: 'guide', hidden: true, 'aria-live': 'polite' }); this.prompt = el('div', { class: 'prompt', hidden: true });
    this.log = el('div', { class: 'log', 'aria-label': 'Town chat' }); this.input = el('input', { class: 'say', maxlength: 80, placeholder: 'Say something to the people near you', 'aria-label': 'Say something', hidden: true });
    this.toasts = el('div', { class: 'toasts', 'aria-live': 'polite' }); this.fps = el('div', { class: 'fps', hidden: true });
    this.bar = el('section', { class: 'bar', 'aria-label': 'Skills' }); this.reticle = el('div', { class: 'reticle' });
    this.hud.append(this.party, this.quests, this.guide, this.prompt, el('div', { class: 'chat' }, this.log, this.input), this.bar, this.reticle);
    this.root.append(this.toasts, this.fps);
    this.input.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Enter') { const t = this.input.value.trim(); this.closeSay(); if (t) this.game.playerSays(t); } if (e.key === 'Escape') this.closeSay(); });
    this.buildBar();
  }
  // ---------- hud ----------
  buildBar() {
    this.slots = Array.from({ length: 10 }, (_, i) => el('div', { class: 'slot' }, el('b', {}, String((i + 1) % 10))));
    this.rowKey = el('div', { class: 'slot row' }, el('b', {}, '~'), el('small', {}, 'Row 1'));
    this.ult = el('div', { class: 'slot locked' }, el('b', {}, 'R'), el('small', {}, 'Lv 40')); this.potion = el('div', { class: 'slot locked' }, el('b', {}, 'Q'), el('small', {}, '0'));
    this.hp = el('i', {}); this.st = el('i', {}); this.xp = el('i', {});
    this.bar.append(el('div', { class: 'vitals' }, el('span', { class: 'hp' }, this.hp), el('span', { class: 'st' }, this.st)), el('div', { class: 'slots' }, this.rowKey, this.slots, this.ult, this.potion), el('span', { class: 'xp' }, this.xp));
  }
  fillBar() {
    const ids = this.game.save.player.skill_bars[this.row];
    this.rowKey.lastChild.textContent = `Row ${this.row + 1}`;
    this.slots.forEach((s, i) => { s.querySelector('.ico')?.remove(); s.querySelector('em')?.remove(); s.dataset.skill = ids[i] ?? ''; if (ids[i]) { s.append(icon(SKILLS[ids[i]].icon), el('em', {})); s.title = SKILLS[ids[i]].name; } });
  }
  swapRow() { this.row ^= 1; this.fillBar(); sfx.click(); this.game.emit('row'); }
  vitals() {
    const g = this.game, p = g.save.player;
    this.st.style.transform = `scaleX(${g.player.stamina / 100})`; this.xp.style.transform = `scaleX(${p.level >= LEVEL_CAP ? 1 : p.xp / xpToNext(p.level)})`;
    for (const s of this.slots) if (s.dataset.skill) { const left = (g.player.cool[s.dataset.skill] ?? 0) - g.time, cd = SKILLS[s.dataset.skill].cooldown, m = s.querySelector('em'); m.style.transform = `scaleY(${Math.max(0, left / cd)})`; m.textContent = ''; }
  }
  setParty(list) { this.party.replaceChildren(...list.map((m) => el('div', {}, el('p', {}, el('strong', {}, m.name), el('span', {}, String(m.level))), el('span', { class: 'hp' }, el('i', {}))))); }
  setQuests(list) { this.quests.replaceChildren(...list.map((q) => el('div', { class: q.kind }, el('strong', {}, q.title), el('span', {}, q.text)))); this.quests.hidden = !list.length; }
  setGuide(step) {
    this.guide.hidden = !step; if (!step) return;
    this.guide.replaceChildren(el('p', { class: 'keys' }, step.keys.map((k) => k === 'mouse' ? icon('<rect x="10" y="4" width="16" height="28" rx="8" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M18 9v6" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>') : k === 'click' ? icon('<rect x="10" y="4" width="16" height="28" rx="8" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M18 5a7 7 0 0 0-7 7v5h7z" fill="currentColor"/>') : el('kbd', {}, k))), el('div', {}, el('strong', {}, step.title), el('span', {}, step.text)), ...(step.count ? [el('b', {}, step.count)] : []));
  }
  setPrompt(text) { if (this.pt === text) return; this.pt = text; this.prompt.hidden = !text; if (text) this.prompt.replaceChildren(el('kbd', {}, 'F'), el('span', {}, text)); }
  toast(text, kind = '') { const t = el('div', { class: 'toast ' + kind }, text); this.toasts.append(t); while (this.toasts.childElementCount > 3) this.toasts.firstChild.remove(); setTimeout(() => t.classList.add('out'), 2600); setTimeout(() => t.remove(), 3100); }
  banner(title, sub) { const b = el('div', { class: 'banner' }, el('strong', {}, title), el('span', {}, sub)); this.root.append(b); setTimeout(() => b.remove(), 4600); }
  feed(text, kind = 'info') { this.addLog(el('p', { class: kind }, text)); }
  addLog(p) { this.log.append(p); while (this.log.childElementCount > 40) this.log.firstChild.remove(); this.log.scrollTop = 1e6; }
  openSay() { this.input.hidden = false; this.input.value = ''; this.hud.classList.add('typing'); this.game.player.locked = true; this.game.keys = {}; setTimeout(() => this.input.focus()); }
  closeSay() { this.input.hidden = true; this.input.blur(); this.hud.classList.remove('typing'); this.game.player.locked = !!this.talking; }
  // ---------- in the world ----------
  project(p, y) { this.v.set(p.x, p.y + y, p.z).project(this.game.camera); const w = innerWidth, h = innerHeight; return { x: (this.v.x * 0.5 + 0.5) * w, y: (-this.v.y * 0.5 + 0.5) * h, ok: this.v.z < 1 && Math.abs(this.v.x) < 1.15 && Math.abs(this.v.y) < 1.2 }; }
  bubble(who, text) {
    const far = who.pos.distanceTo(this.game.player.pos);
    if (who !== this.game.player && far > 17) return;
    this.bubbles.get(who)?.e.remove();
    const e = el('div', { class: 'bubble', style: 'display:none' }, text); this.world.append(e); this.bubbles.set(who, { e, w: 0, until: this.game.time + 2.2 + text.length * 0.05 });
    this.addLog(el('p', {}, el('b', {}, who === this.game.player ? this.game.save.player.name : who.name), ' ' + text));
  }
  float(pos, text, kind = '') { if (this.floats.length > 14) return; const e = el('div', { class: 'float ' + kind }, text); this.world.append(e); this.floats.push({ e, p: pos.clone(), t: 0, dx: (Math.random() - 0.5) * 34 }); }
  updateWorld(dt) {
    const g = this.game, cam = g.camera.position;
    const names = [], boxes = [];
    for (const who of [...g.people].sort((a, b) => a.pos.distanceToSquared(g.player.pos) - b.pos.distanceToSquared(g.player.pos))) {
      const d = who.pos.distanceTo(g.player.pos), show = !who.away && d < 13 && who.group.visible && !this.talking;
      let t = this.tags.get(who);
      if (!show) { if (t) { t.remove(); this.tags.delete(who); } continue; }
      const key = (who.title ?? `Lv ${who.level}`) + (who.guild && d < 6 ? ` · ${who.guild}` : '');
      if (!t) { t = el('div', { class: 'tag ' + (who.companion ? 'ally' : who.title ? 'npc' : '') }, el('strong', {}, who.name), el('span', {}, '')); this.tags.set(who, t); this.world.append(t); }
      if (t.dataset.k !== key) { t.dataset.k = key; t.lastChild.textContent = key; }
      const s = this.project(who.pos, 2.02 * (who.size ?? 1)); const free = s.ok && !names.some((n) => Math.abs(n.x - s.x) < 78 && Math.abs(n.y - s.y) < 27); if (free) names.push(s); t.style.display = free ? '' : 'none'; t.style.transform = `translate(-50%,-100%) translate(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px)`; t.style.opacity = Math.min(1, (13 - d) / 4).toFixed(2);
    }
    for (const [who, b] of [...this.bubbles].sort((a, c) => a[0].pos.distanceToSquared(g.player.pos) - c[0].pos.distanceToSquared(g.player.pos))) {
      if (g.time > b.until || who.away) { b.e.remove(); this.bubbles.delete(who); continue; }
      const s = this.project(who.pos, 2.02), me = who === g.player, lift = me || this.talking ? 6 : 40;
      b.e.style.display = s.ok ? '' : 'none'; if (!s.ok) continue;
      if (!b.w) { b.w = b.e.offsetWidth; b.h = b.e.offsetHeight; }
      const x = Math.max(b.w / 2 + 8, Math.min(innerWidth - b.w / 2 - 8, s.x)); let y = Math.max(b.h + 8, s.y - lift);
      for (let k = 0; k < 6; k++) { const hit = boxes.find((q) => Math.abs(q.x - x) < (q.w + b.w) / 2 + 5 && y > q.y - q.h - 5 && y - b.h < q.y + 5); if (!hit) break; y = hit.y - hit.h - 6; }
      boxes.push({ x, y, w: b.w, h: b.h }); b.y = b.y === undefined || Math.abs(b.y - y) > 90 ? y : b.y + (y - b.y) * 0.25; b.e.style.transform = `translate(-50%,-100%) translate(${x.toFixed(1)}px,${b.y.toFixed(1)}px)`;
      b.e.style.opacity = Math.min(1, (b.until - g.time) * 4, Math.max(0.35, 1.5 - who.pos.distanceTo(cam) / 22)).toFixed(2);
    }
    this.floats = this.floats.filter((f) => { f.t += dt; if (f.t > 0.85) { f.e.remove(); return false; } const s = this.project(f.p, 0), k = f.t / 0.85; f.e.style.transform = `translate(-50%,-50%) translate(${s.x + f.dx * k}px,${s.y - 58 * (1 - (1 - k) ** 3)}px) scale(${1 + 0.6 * Math.max(0, 1 - k * 6)})`; f.e.style.opacity = s.ok ? Math.min(1, (1 - k) * 2.4) : 0; return true; });
  }
  clearWorld() { this.world.replaceChildren(); this.tags.clear(); this.bubbles.clear(); this.floats = []; this.log.replaceChildren(); }
  // ---------- dialogue ----------
  /** Shows lines one by one, then the choices. Resolves with the index of the choice. */
  talk(who, lines, choices = []) {
    this.game.setTalking(true); this.talking = who; this.setPrompt(null);
    return new Promise((done) => {
      let i = 0, typing = 0; const text = el('p', {}), opts = el('div', { class: 'choices' }), more = el('span', { class: 'more' }, el('kbd', {}, 'F'), ' Continue');
      this.talkBox?.remove(); const box = (this.talkBox = el('section', { class: 'talk', role: 'dialog', 'aria-label': who.name }, el('header', {}, el('strong', {}, who.name), el('span', {}, who.title ?? `Level ${who.level}`)), text, opts, more)); this.root.append(box);
      const finish = (n) => { clearInterval(typing); removeEventListener('keydown', key, true); box.remove(); this.talkBox = null; done(n); };
      const show = () => {
        const line = lines[i], full = typeof line === 'string' ? line : line.text; let n = 0; clearInterval(typing); sfx.talk(); who.gesture?.(Math.min(4, 1 + full.length * 0.03)); opts.replaceChildren(); more.hidden = false;
        typing = setInterval(() => { n += 2; text.textContent = full.slice(0, n); if (n >= full.length) end(); }, 22);
      };
      const end = () => { clearInterval(typing); typing = 0; text.textContent = lines[i]; if (i === lines.length - 1 && choices.length) { more.hidden = true; opts.replaceChildren(...choices.map((c, k) => el('button', { onclick: (e) => { e.stopPropagation(); sfx.click(); finish(k); } }, el('kbd', {}, String(k + 1)), c))); } };
      const next = () => { if (typing) return end(); if (i < lines.length - 1) { i++; show(); } else if (!choices.length) finish(-1); };
      const key = (e) => { if (e.repeat) return; if (['KeyF', 'Space', 'Enter'].includes(e.code)) { e.preventDefault(); e.stopPropagation(); if (!(e.code === 'Enter' && e.target.tagName === 'BUTTON')) next(); else e.target.click(); } const k = Number(e.key) - 1; if (!typing && i === lines.length - 1 && k >= 0 && k < choices.length) { e.stopPropagation(); sfx.click(); finish(k); } };
      box.addEventListener('click', next); addEventListener('keydown', key, true); show();
    });
  }
  endTalk() { this.talking = null; this.game.setTalking(false); }
}
/** Character window with the agreed equipment, accessory and costume slots. */
const NAMES = { cloth_bandana: 'Cloth bandana', worn_tank_top: 'Worn tank top', worn_gloves: 'Worn gloves', short_trousers: 'Short trousers', old_sandals: 'Old sandals' };
export function characterSheet(game, close) {
  const p = game.save.player, e = p.equipment, item = (id) => { if (!id) return null; const k = id.slice(5); return NAMES[k] ?? WEAPONS[k.replace('wooden_', '')]?.name ?? k; };
  const rows = (list, from) => list.map(([label, k]) => { const v = from ? item(from[k]) : null; return el('li', { class: v ? '' : 'empty' }, el('span', {}, label), el('strong', {}, v ?? 'Empty')); });
  const gear = [['Helmet', 'head'], ['Clothes', 'body'], ['Gloves', 'arms'], ['Pants', 'thighs'], ['Shoes', 'feet'], ['Main weapon', 'main_weapon'], ['Secondary weapon', 'secondary_weapon']], acc = [['Earrings', 'earrings'], ['Ring, left', 'ring_left'], ['Ring, right', 'ring_right'], ['Necklace', 'necklace']];
  const body = el('div', { class: 'cols' });
  const tab = (n) => { tabs.forEach((t, i) => t.setAttribute('aria-pressed', i === n)); body.replaceChildren(...(n === 0 ? [el('div', {}, el('h3', {}, 'Equipment'), el('ul', {}, rows(gear, e))), el('div', {}, el('h3', {}, 'Accessories'), el('ul', {}, rows(acc, e)))] : [el('div', {}, el('h3', {}, 'Costume'), el('ul', {}, rows(gear, null))), el('div', {}, el('h3', {}, 'Costume accessories'), el('ul', {}, rows(acc, null)), el('h3', {}, 'Extras'), el('ul', {}, rows([['Decal', 'x'], ['Wings', 'x']], null)))])); };
  const tabs = ['Equipment', 'Costume'].map((t, i) => el('button', { onclick: () => { sfx.click(); tab(i); } }, t)); tab(0);
  return el('section', { class: 'panel sheet', role: 'dialog', 'aria-label': 'Character' }, el('header', {}, el('h2', {}, p.name), el('span', {}, `Level ${p.level} Warrior`), el('div', { class: 'tabs' }, tabs)), body, el('footer', {}, el('button', { class: 'main', onclick: close }, 'Close')));
}
