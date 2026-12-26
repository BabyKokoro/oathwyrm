import * as THREE from 'three';
import { sfx } from './audio.js';
import { lookup } from './data.js';
import { xpToNext, LEVEL_CAP, count } from './save.js';

export const $ = (s, r = document) => r.querySelector(s);
export function el(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'class') e.className = v; else if (k.startsWith('aria-') && typeof v === 'boolean') e.setAttribute(k, String(v)); else if (v !== undefined && v !== null && v !== false) e.setAttribute(k, v === true ? '' : v);
  e.append(...kids.flat().filter((k) => k !== null && k !== undefined && k !== false));
  return e;
}
export const icon = (d) => { const s = el('span', { class: 'ico', 'aria-hidden': 'true' }); s.innerHTML = `<svg viewBox="0 0 36 36">${d}</svg>`; return s; };

export class UI {
  constructor(game) {
    this.game = game; this.root = $('#ui'); this.bubbles = new Map(); this.tags = new Map(); this.floats = []; this.row = 0; this.v = new THREE.Vector3();
    this.world = el('div', { class: 'world' }); this.hud = el('div', { class: 'hud', hidden: true }); this.root.append(this.world, this.hud);
    this.party = el('section', { class: 'party', 'aria-label': 'Party' }); this.quests = el('section', { class: 'quests', 'aria-label': 'Quests' });
    this.guide = el('section', { class: 'guide', hidden: true, 'aria-live': 'polite' }); this.prompt = el('div', { class: 'prompt', hidden: true });
    this.log = el('div', { class: 'log', 'aria-label': 'Town chat' }); this.input = el('input', { class: 'say', maxlength: 80, placeholder: 'Say something to the people near you', 'aria-label': 'Say something', hidden: true });
    this.toasts = el('div', { class: 'toasts', 'aria-live': 'polite' }); this.fps = el('div', { class: 'fps', hidden: true });
    this.bar = el('section', { class: 'bar', 'aria-label': 'Skills' }); this.reticle = el('div', { class: 'reticle' }); this.hint = el('p', { class: 'click' }, 'Click to control the camera');
    this.hud.append(this.party, this.quests, this.guide, this.prompt, el('div', { class: 'chat' }, this.log, this.input), this.bar, this.reticle, this.hint);
    this.root.append(this.toasts, this.fps);
    this.input.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Enter') { const t = this.input.value.trim(); this.closeSay(); if (t) this.game.playerSays(t); } if (e.key === 'Escape') this.closeSay(); });
    this.buildBar();
  }
  // ---------- hud ----------
  buildBar() {
    this.slots = Array.from({ length: 10 }, (_, i) => {
      const s = el('div', { class: 'slot' }, el('b', {}, this.game.controls.name(`slot${i + 1}`)));
      s.addEventListener('dragover', (e) => { e.preventDefault(); s.classList.add('over'); }); s.addEventListener('dragleave', () => s.classList.remove('over'));
      s.addEventListener('drop', (e) => { e.preventDefault(); s.classList.remove('over'); const id = e.dataTransfer.getData('text/plain'); if (lookup(id)) this.assign(i, id); });
      s.addEventListener('contextmenu', (e) => { e.preventDefault(); this.assign(i, null); }); s.addEventListener('click', () => { const id = this.game.save.player.skill_bars[this.row][i]; if (id) this.game.player.use(id); });
      return s;
    });
    this.rowKey = el('button', { class: 'row', 'aria-label': 'Switch slot row', onclick: () => this.swapRow() }, el('b', {}, this.game.controls.name('row')), el('small', {}, '1'));
    const gauge = (cls, name) => { const fill = el('i', {}), text = el('span', {}, ''); return [el('div', { class: 'gauge ' + cls }, fill, el('b', {}, name), text), fill, text]; };
    let hp, mp; [hp, this.hp, this.hpText] = gauge('hp', 'HP'); [mp, this.mp, this.mpText] = gauge('mp', 'MP'); this.xp = el('i', {}); this.levelText = el('strong', {}, '');
    this.bar.append(el('div', { class: 'vitals' }, hp, this.levelText, mp), el('div', { class: 'slots' }, this.rowKey, this.slots), el('span', { class: 'xp' }, this.xp));
  }
  /** Show the current keys after one was changed. */
  relabel() { const c = this.game.controls; this.slots.forEach((s, i) => { s.firstChild.textContent = c.name(`slot${i + 1}`); }); this.rowKey.firstChild.textContent = c.name('row'); this.pt = null; }
  /** Put a skill or item on a slot of the row that is showing. */
  assign(i, id) { const bar = this.game.save.player.skill_bars[this.row]; if (id) for (let k = 0; k < 10; k++) if (bar[k] === id) bar[k] = null; bar[i] = id; this.fillBar(); this.game.persist(); this.game.emit('assign', id); }
  /** A skill that was reset leaves the bar. */
  dropUnlearned() { const p = this.game.save.player; for (const bar of p.skill_bars) bar.forEach((id, i) => { if (id?.startsWith('skill.') && !p.skills[id]) bar[i] = null; }); this.fillBar(); }
  fillBar() {
    const s = this.game.save, ids = s.player.skill_bars[this.row];
    this.rowKey.lastChild.textContent = String(this.row + 1);
    this.slots.forEach((e, i) => { e.querySelectorAll('.ico,em,.left,small').forEach((x) => x.remove()); const id = ids[i], k = lookup(id); e.dataset.id = k ? id : ''; if (!k) { e.title = ''; return; } e.append(icon(k.icon), el('em', {}), el('span', { class: 'left' })); if (id.startsWith('item.')) { const n = count(s, id); e.append(el('small', {}, String(n))); e.classList.toggle('none', !n); } else e.classList.remove('none'); e.title = k.name; });
  }
  swapRow() { this.row ^= 1; this.fillBar(); sfx.click(); this.game.emit('row'); }
  vitals() {
    const g = this.game, p = g.save.player, me = g.player, st = me.stats, put = (e, v) => { if (e.textContent !== v) e.textContent = v; };
    this.hp.style.transform = `scaleX(${me.hp / st.hp})`; this.mp.style.transform = `scaleX(${me.mp / st.mp})`; put(this.hpText, `${Math.round(me.hp)} / ${st.hp}`); put(this.mpText, `${Math.round(me.mp)} / ${st.mp}`); put(this.levelText, `Lv ${p.level}`);
    this.xp.style.transform = `scaleX(${p.level >= LEVEL_CAP ? 1 : p.xp / xpToNext(p.level)})`;
    for (const s of this.slots) if (s.dataset.id) { const left = Math.max(0, (me.cool[s.dataset.id] ?? 0) - g.time), k = lookup(s.dataset.id), cost = !!k.mp && me.mp < k.mp; s.querySelector('em').style.transform = `scaleY(${left / k.cooldown})`; put(s.querySelector('.left'), left > 0 ? (left < 1 ? left.toFixed(1) : String(Math.ceil(left))) : ''); s.classList.toggle('poor', cost); }
  }
  setParty(list) { this.party.hidden = list.length < 2; this.party.replaceChildren(...list.map((m) => el('div', {}, el('p', {}, el('strong', {}, m.name), el('span', {}, String(m.level))), el('span', { class: 'hp' }, el('i', {}))))); }
  setQuests(list) { this.quests.replaceChildren(...list.map((q) => el('div', { class: q.kind }, el('strong', {}, q.title), el('span', {}, q.text), q.track ? el('em', {}) : null))); this.quests.hidden = !list.length; }
  /** Metres to the tracked goal, under its quest. */
  setDistance(m) { const e = this.quests.querySelector('em'), t = m > 3.4 ? `${Math.round(m)} m` : 'Here'; if (e && e.textContent !== t) e.textContent = t; }
  setGuide(step) {
    this.guide.hidden = !step; if (!step) return;
    this.guide.replaceChildren(el('p', { class: 'keys' }, step.keys.map((k) => k === 'mouse' ? icon('<rect x="10" y="4" width="16" height="28" rx="8" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M18 9v6" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>') : k === 'click' ? icon('<rect x="10" y="4" width="16" height="28" rx="8" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M18 5a7 7 0 0 0-7 7v5h7z" fill="currentColor"/>') : el('kbd', {}, k.startsWith('@') ? this.game.controls.name(k.slice(1)) : k))), el('div', {}, el('strong', {}, step.title), el('span', {}, step.text.replace(/@(\w+)/g, (_, id) => this.game.controls.name(id)))), ...(step.count ? [el('b', {}, step.count)] : []));
  }
  /** What the keys do here: a list of [action, text]. */
  setPrompt(list) { const id = list?.map((p) => p[1]).join('|') ?? ''; if (this.pt === id) return; this.pt = id; this.prompt.hidden = !id; if (id) this.prompt.replaceChildren(...list.map(([key, text]) => el('div', {}, el('kbd', {}, this.game.controls.name(key)), el('span', {}, text)))); }
  toast(text, kind = '') { const t = el('div', { class: 'toast ' + kind }, text); this.toasts.append(t); while (this.toasts.childElementCount > 3) this.toasts.firstChild.remove(); setTimeout(() => t.classList.add('out'), 2600); setTimeout(() => t.remove(), 3100); }
  /** Tab shows which mode the character is in. */
  mode(on) { this.modeBox?.remove(); const t = (this.modeBox = el('div', { class: 'mode ' + (on ? 'on' : '') }, 'Combat mode: ', el('b', {}, on ? 'on' : 'off'))); this.hud.append(t); setTimeout(() => t.remove(), 1900); }
  banner(title, sub) { const b = el('div', { class: 'banner' }, el('strong', {}, title), el('span', {}, sub)); this.root.append(b); setTimeout(() => b.remove(), 4600); }
  feed(text, kind = 'info') { this.addLog(el('p', { class: kind }, text)); }
  addLog(p) { this.log.append(p); while (this.log.childElementCount > 40) this.log.firstChild.remove(); this.log.scrollTop = 1e6; }
  openSay() { this.input.hidden = false; this.input.value = ''; this.hud.classList.add('typing'); this.game.player.locked = true; this.game.keys = {}; setTimeout(() => this.input.focus()); }
  closeSay() { this.input.hidden = true; this.input.blur(); this.hud.classList.remove('typing'); this.game.player.locked = !!this.talking; if (!this.game.windows.any) this.game.capture(); }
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
      let i = 0, typing = 0; const text = el('p', {}), opts = el('div', { class: 'choices' }), more = el('span', { class: 'more' }, el('kbd', {}, this.game.controls.name('talk')), ' Continue');
      this.talkBox?.remove(); const box = (this.talkBox = el('section', { class: 'talk', role: 'dialog', 'aria-label': who.name }, el('header', {}, el('strong', {}, who.name), el('span', {}, who.title ?? `Level ${who.level}`)), text, opts, more)); this.root.append(box);
      const finish = (n) => { clearInterval(typing); removeEventListener('keydown', key, true); box.remove(); this.talkBox = null; done(n); };
      const show = () => {
        const line = lines[i], full = typeof line === 'string' ? line : line.text; let n = 0; clearInterval(typing); sfx.talk(); who.gesture?.(Math.min(4, 1 + full.length * 0.03)); opts.replaceChildren(); more.hidden = false;
        typing = setInterval(() => { n += 2; text.textContent = full.slice(0, n); if (n >= full.length) end(); }, 22);
      };
      const end = () => { clearInterval(typing); typing = 0; text.textContent = lines[i]; if (i === lines.length - 1 && choices.length) { more.hidden = true; opts.replaceChildren(...choices.map((c, k) => el('button', { onclick: (e) => { e.stopPropagation(); sfx.click(); finish(k); } }, el('kbd', {}, String(k + 1)), c))); } };
      const next = () => { if (typing) return end(); if (i < lines.length - 1) { i++; show(); } else if (!choices.length) finish(-1); };
      const key = (e) => { if (e.repeat) return; if (['Space', 'Enter'].includes(e.code) || this.game.controls.action(e.code) === 'talk') { e.preventDefault(); e.stopPropagation(); if (!(e.code === 'Enter' && e.target.tagName === 'BUTTON')) next(); else e.target.click(); } const k = Number(e.key) - 1; if (!typing && i === lines.length - 1 && k >= 0 && k < choices.length) { e.stopPropagation(); sfx.click(); finish(k); } };
      box.addEventListener('click', next); addEventListener('keydown', key, true); show();
    });
  }
  endTalk0() { this.talkBox?.remove(); this.talkBox = null; this.talking = null; this.hud.classList.remove('talking'); }
  endTalk() { this.talking = null; this.game.setTalking(false); }
}
