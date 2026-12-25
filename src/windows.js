import { el, $, icon } from './ui.js';
import { SKILLS, ITEMS, EQUIP, ACCESSORIES, lookup } from './data.js';
import { STAT_ROWS } from './stats.js';
import { BAG_SIZE, xpToNext, LEVEL_CAP } from './save.js';
import { sfx, setVolume } from './audio.js';
import { Stage } from './stage.js';

export const SHORTKEYS = [['W A S D', 'Move'], ['Mouse', 'Look around'], ['Mouse wheel', 'Zoom in and out'], ['Tab', 'Draw or put away weapon'], ['Left click', 'Attack'], ['Space', 'Jump'], ['Shift or W twice', 'Dash'], ['X', 'Walk or run'], ['1 to 0', 'Use a slot'], ['~', 'Switch slot row'], ['F', 'Talk, read, enter'], ['Enter', 'Chat'], ['P', 'Character'], ['I', 'Inventory'], ['K', 'Skills'], ['Esc', 'Menu']];

/** Windows float over the running game. The game never stops while they are open. */
export class Windows {
  constructor(game) { this.game = game; this.open = new Map(); this.root = $('#ui'); }
  get any() { return this.open.size > 0; }
  toggle(name) { if (this.open.has(name)) this.close(name); else this.show(name); }
  show(name) {
    if (this.open.has(name)) return; const g = this.game;
    if (['menu', 'settings', 'shortkeys', 'portal'].includes(name)) this.closeAll(true);
    const [title, body, cls] = this[name](), w = el('section', { class: `panel window ${name} ${cls ?? ''}`, role: 'dialog', 'aria-label': title });
    const bar = el('header', { class: 'grab' }, el('h2', {}, title), el('button', { class: 'x', 'aria-label': 'Close', onclick: () => this.close(name) }, '×'));
    w.append(bar, ...[body].flat()); this.root.append(w); this.open.set(name, w); document.body.classList.toggle('windowed', true); this.drag(w, bar); sfx.click(); g.keys = {}; g.release();
  }
  refresh(name) { const w = this.open.get(name); if (!w) return; const [, body] = this[name](); w.replaceChildren(w.firstChild, ...[body].flat()); }
  refreshAll() { for (const n of ['inventory', 'character', 'skills']) if (n !== 'skills') this.refresh(n); }
  close(name, quiet) { const w = this.open.get(name); if (!w) return; w.remove(); this.open.delete(name); document.body.classList.toggle('windowed', this.open.size > 0); this.tip?.remove(); if (name === 'skills') this.preview = null; if (!quiet) { sfx.click(); if (!this.any) this.game.capture(); } }
  closeAll(quiet) { for (const n of [...this.open.keys()]) this.close(n, true); if (!quiet) this.game.capture(); }
  closeTop() { const n = [...this.open.keys()].pop(); if (n) this.close(n); return !!n; }
  drag(w, bar) {
    bar.addEventListener('pointerdown', (e) => {
      if (e.target.tagName === 'BUTTON') return; const r = w.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top; bar.setPointerCapture(e.pointerId); w.style.translate = 'none'; w.style.right = w.style.bottom = 'auto';
      const move = (m) => { w.style.left = Math.max(60 - r.width, Math.min(innerWidth - 60, m.clientX - dx)) + 'px'; w.style.top = Math.max(0, Math.min(innerHeight - 40, m.clientY - dy)) + 'px'; }; move(e);
      bar.addEventListener('pointermove', move); bar.addEventListener('pointerup', () => bar.removeEventListener('pointermove', move), { once: true });
    });
  }
  /** An icon that can be dragged onto a slot of the skill bar. */
  token(id, extra) { const t = el('button', { class: 'token', draggable: 'true', title: lookup(id).name }, icon(lookup(id).icon), extra); t.addEventListener('dragstart', (e) => { e.dataTransfer.setData('text/plain', id); e.dataTransfer.effectAllowed = 'copy'; }); return t; }
  slotPicker(id) {
    const g = this.game, bars = g.save.player.skill_bars, row = el('div', { class: 'picker' });
    const draw = () => row.replaceChildren(...bars[g.ui.row].map((v, i) => el('button', { 'aria-pressed': v === id, 'aria-label': `Put on key ${(i + 1) % 10}`, onclick: () => { sfx.click(); g.ui.assign(i, v === id ? null : id); draw(); } }, String((i + 1) % 10)))); draw();
    return el('div', { class: 'assign' }, el('span', {}, `Put on a key, row ${g.ui.row + 1}`), row);
  }

  inventory() {
    const g = this.game, s = g.save, info = el('div', { class: 'info' }), show = (id) => {
      const it = ITEMS[id]; info.replaceChildren(el('strong', {}, it.name), el('span', { class: 'kind' }, it.kind), el('p', {}, it.text), ...(it.cooldown ? [this.slotPicker(id), el('button', { class: 'main', onclick: () => { g.player.use(id); this.refresh('inventory'); } }, 'Use')] : []));
    };
    info.append(el('p', {}, 'Click an item to read about it. Drag potions onto the skill bar.'));
    const grid = el('div', { class: 'bag' }, Array.from({ length: BAG_SIZE }, (_, i) => { const b = s.bag[i]; if (!b) return el('span', { class: 'cell' }); const t = this.token(b.id, el('b', {}, String(b.n))); t.classList.add('cell'); t.addEventListener('click', () => { sfx.click(); show(b.id); }); t.addEventListener('dblclick', () => { g.player.use(b.id); this.refresh('inventory'); }); return t; }));
    return ['Inventory', [grid, info, el('p', { class: 'gold' }, `${s.gold} gold`, el('span', {}, `${s.bag.length} of ${BAG_SIZE} slots`))]];
  }

  character() {
    const g = this.game, p = g.save.player, st = g.player.stats, cell = (label, id) => { const it = ITEMS[id]; const c = el('div', { class: 'gear' + (it ? '' : ' empty') }, el('span', { class: 'cell' }, it ? icon(it.icon) : null), el('div', {}, el('small', {}, label), el('strong', {}, it?.name ?? 'Empty'))); return c; };
    const list = (rows, from) => rows.map(([l, k]) => cell(l, from?.[k]));
    const pages = {
      Equipment: () => [el('h3', {}, 'Equipment'), ...list(EQUIP, p.equipment)], Accessories: () => [el('h3', {}, 'Accessories'), ...list(ACCESSORIES, p.equipment)],
      Costume: () => [el('h3', {}, 'Costume'), ...list(EQUIP), ...list(ACCESSORIES), ...list([['Decal'], ['Wings']])],
    }, left = el('div', { class: 'gearlist' }), tabs = Object.keys(pages).map((t) => el('button', { onclick: () => { sfx.click(); draw(t); } }, t));
    const draw = (t) => { this.tab = t; tabs.forEach((b) => b.setAttribute('aria-pressed', String(b.textContent === t))); left.replaceChildren(...pages[t]()); }; draw(this.tab ?? 'Equipment');
    const live = [['HP', `${Math.round(g.player.hp)} / ${st.hp}`], ['MP', `${Math.round(g.player.mp)} / ${st.mp}`]];
    return [p.name, [el('p', { class: 'sub' }, `Level ${p.level} Warrior`, el('span', {}, p.level >= LEVEL_CAP ? 'Highest level' : `${p.xp} / ${xpToNext(p.level)} XP`)), el('div', { class: 'tabs' }, tabs), el('div', { class: 'cols' }, left, el('div', {}, el('h3', {}, 'Details'), el('dl', { class: 'stats' }, [...live, ...STAT_ROWS.slice(2).map(([n, f]) => [n, String(f(st))])].map(([a, b]) => [el('dt', {}, a), el('dd', {}, b)]).flat())))]];
  }

  skills() {
    const g = this.game, p = g.save.player, side = el('div', { class: 'detail' }), nodes = {};
    const pick = (id) => {
      const k = SKILLS[id], open = p.level >= k.level && k.ready, view = el('div', { class: 'view' }); this.pick = id; for (const [i, n] of Object.entries(nodes)) n.setAttribute('aria-pressed', String(i === id));
      if (k.ready) { this.stage ??= new Stage(g); this.stage.save = structuredClone(g.save); this.stage.player.body.setLook({ ...p.appearance }); this.stage.skill = id; this.stage.reset(); this.preview = view; } else { this.preview = null; view.classList.add('none'); view.append(el('span', {}, 'The preview appears here once this skill is made.')); }
      side.replaceChildren(view, el('div', { class: 'about' }, el('strong', {}, k.name), el('span', { class: 'kind' }, `${k.type} skill, ${k.branch}, level ${k.level}`), el('p', {}, k.text), el('dl', { class: 'stats' }, [['MP cost', k.mp || 'None'], ['Cooldown', k.cooldown ? `${k.cooldown} s` : 'None'], ...(k.power ? [['Damage', `${Math.round(k.power * 100)}% of Attack Power`]] : [])].map(([a, b]) => [el('dt', {}, a), el('dd', {}, String(b))]).flat()),
        open && k.type !== 'Passive' ? this.slotPicker(id) : el('p', { class: 'hint' }, k.ready ? `Opens at level ${k.level}.` : `Planned for level ${k.level}. Not in this build yet.`)));
    };
    const node = (id) => { const k = SKILLS[id], open = p.level >= k.level && k.ready, n = open ? this.token(id) : el('button', { class: 'token' }, icon(k.icon)); n.classList.toggle('shut', !open); n.classList.add('node'); n.append(el('small', {}, `Lv ${k.level}`)); n.setAttribute('aria-label', `${k.name}, level ${k.level}`); n.addEventListener('click', () => { sfx.click(); pick(id); }); nodes[id] = n; return n; };
    const of = (b) => Object.keys(SKILLS).filter((i) => SKILLS[i].branch === b).sort((a, c) => SKILLS[a].level - SKILLS[c].level).map(node);
    const tree = el('div', { class: 'tree' }, el('h3', {}, 'Warrior'), el('div', { class: 'trunk' }, of('Warrior')), el('p', { class: 'fork' }, 'Choose one path at level 15'), el('div', { class: 'branches' }, el('div', {}, el('h3', {}, 'Oathblade'), el('div', { class: 'trunk' }, of('Oathblade'))), el('div', {}, el('h3', {}, 'Warbreaker'), el('div', { class: 'trunk' }, of('Warbreaker')))));
    pick(this.pick ?? 'skill.cleave'); return ['Skills', el('div', { class: 'split' }, tree, side)];
  }

  menu() {
    const g = this.game, b = (t, f, cls) => el('button', { class: cls, onclick: () => { sfx.click(); f(); } }, t);
    return ['Menu', el('nav', {}, b('Character', () => { this.close('menu', true); this.show('character'); }), b('Inventory', () => { this.close('menu', true); this.show('inventory'); }), b('Skills', () => { this.close('menu', true); this.show('skills'); }), b('Shortkeys', () => this.show('shortkeys')), b('Settings', () => this.show('settings')), g.tutorial ? b('Skip tutorial', () => { this.closeAll(true); g.travel(); }) : null, b('Select character', () => { this.closeAll(true); g.toSelect(); }), b('Exit game', () => { this.closeAll(true); g.exit(); }))];
  }
  portal() {
    const g = this.game, go = (name, text, to) => el('button', { disabled: !to, onclick: () => { this.closeAll(true); g.travel(to); } }, el('strong', {}, name), el('span', {}, text));
    return ['Portal', el('div', { class: 'cards' }, go('Training ground', 'Practise with Corvane.', 'train'), go('Reedmarsh', 'Opens with the first story chapter.'), go('Hollow Quarry', 'Opens with the first dungeon.'))];
  }
  shortkeys() { return ['Shortkeys', [el('dl', { class: 'keys' }, SHORTKEYS.map(([k, t]) => [el('dt', {}, k), el('dd', {}, t)]).flat()), this.back()]]; }
  back() { return el('footer', {}, el('button', { onclick: () => { sfx.click(); this.show('menu'); } }, 'Back to menu')); }
  settings() {
    const g = this.game, s = g.settings, keep = () => { try { localStorage.setItem('oathwyrm.settings', JSON.stringify(s)); } catch { /* storage blocked */ } g.scaler.k = 1; g.scaler.top = 1; g.resize(); g.calm = !s.shake; g.ui.fps.hidden = !s.fps; };
    const choice = (label, key, list) => { const row = el('div', { class: 'options' }), draw = () => row.replaceChildren(...list.map(([v, t]) => el('button', { 'aria-pressed': s[key] === v, onclick: () => { sfx.click(); s[key] = v; keep(); draw(); } }, t))); draw(); return el('fieldset', {}, el('legend', {}, label), row); };
    const vol = el('input', { type: 'range', min: 0, max: 1, step: 0.05, value: s.volume, 'aria-label': 'Volume', oninput: () => { s.volume = Number(vol.value); setVolume(s.volume); keep(); } }), aim = el('input', { type: 'range', min: 0.4, max: 2, step: 0.1, value: s.mouse, 'aria-label': 'Mouse speed', oninput: () => { s.mouse = Number(aim.value); keep(); } });
    return ['Settings', [choice('Quality', 'quality', [['auto', 'Auto'], ['low', 'Low'], ['high', 'High']]), choice('Frame limit', 'cap', [[30, '30 FPS'], [60, '60 FPS']]), choice('Show FPS', 'fps', [[true, 'On'], [false, 'Off']]), choice('Camera shake', 'shake', [[true, 'On'], [false, 'Off']]), el('fieldset', {}, el('legend', {}, 'Mouse speed'), aim), el('fieldset', {}, el('legend', {}, 'Volume'), vol), g.saved === false ? el('p', { class: 'hint bad' }, 'This browser blocks saving. Progress lasts until you close the page.') : '', this.back()]];
  }
}
