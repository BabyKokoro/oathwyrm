import { el, $, icon } from './ui.js';
import { SKILLS, ITEMS, EQUIP, ACCESSORIES, TIERS, SKILL_MAX, lookup, powerAt, spTotal, spUsed, blocked } from './data.js';
import { STAT_GROUPS, battlePower } from './stats.js';
import { BAG_SIZE, xpToNext, LEVEL_CAP } from './save.js';
import { sfx, setVolume, setMusic } from './audio.js';
import { ACTIONS } from './keys.js';
import { Stage, Portrait } from './stage.js';

const FIXED = [['Left click', 'Attack'], ['Right click', 'Special attack'], ['Cursor shown', 'Drag to turn the camera'], ['Mouse wheel', 'Zoom in and out'], ['Esc', 'Menu']];

/** Windows float over the running game. The game never stops while they are open. */
export class Windows {
  constructor(game) { this.game = game; this.open = new Map(); this.root = $('#ui'); }
  get any() { return this.open.size > 0; }
  toggle(name) { if (this.open.has(name)) this.close(name); else this.show(name); }
  show(name) {
    if (this.open.has(name)) return; const g = this.game;
    if (['menu', 'settings', 'shortkeys', 'portal', 'quit'].includes(name)) this.closeAll(true);
    const [title, body, cls] = this[name](), w = el('section', { class: `panel window ${name} ${cls ?? ''}`, role: 'dialog', 'aria-label': title });
    const bar = el('header', { class: 'grab' }, el('h2', {}, title), el('button', { class: 'x', 'aria-label': 'Close', onclick: () => this.close(name) }, '×'));
    w.append(bar, ...[body].flat()); this.root.append(w); this.open.set(name, w); document.body.classList.toggle('windowed', true); this.drag(w, bar); (name === 'inventory' ? sfx.bag : name === 'character' ? sfx.gear : sfx.click)(); g.keys = {}; g.release();
  }
  refresh(name) { const w = this.open.get(name); if (!w) return; const [, body] = this[name](); w.replaceChildren(w.firstChild, ...[body].flat()); }
  refreshAll() { for (const n of ['inventory', 'character', 'skills']) this.refresh(n); }
  close(name, quiet) { const w = this.open.get(name); if (!w) return; if (name === 'shortkeys') this.unbind?.(); w.remove(); this.open.delete(name); document.body.classList.toggle('windowed', this.open.size > 0); this.tip?.remove(); if (name === 'skills') this.preview = this.draft = null; if (name === 'character') this.mirror = null; if (!quiet) { sfx.click(); if (!this.any) this.game.capture(); } }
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
    const draw = () => row.replaceChildren(...bars[g.ui.row].map((v, i) => el('button', { 'aria-pressed': v === id, 'aria-label': `Put on slot ${i + 1}`, onclick: () => { sfx.click(); g.ui.assign(i, v === id ? null : id); draw(); } }, g.controls.name(`slot${i + 1}`)))); draw();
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

  /** Live pictures inside open windows. Called once per frame, before the world is drawn. */
  drawViews(renderer, dt) { if (this.preview) this.stage.render(renderer, this.preview, dt); if (this.mirror?.isConnected) this.portrait.render(renderer, this.mirror, dt); }

  character() {
    const g = this.game, p = g.save.player, st = g.player.stats, note = el('p', { class: 'note' }, 'Point at an item to read its name.'), row = ([n, v]) => [el('dt', {}, n), el('dd', {}, String(v))];
    const slot = (label, id) => { const it = ITEMS[id], text = `${label}: ${it?.name ?? 'empty'}`; return el('span', { class: 'gear' + (it ? '' : ' empty'), title: text, tabindex: 0, 'aria-label': text, onmouseenter: () => { note.textContent = text; }, onfocus: () => { note.textContent = text; } }, it ? icon(it.icon) : el('small', {}, label)); };
    const right = el('div', { class: 'worn' }), below = el('div', { class: 'jewels' }), extra = el('div', { class: 'extra' }), costume = () => this.tab === 'Costume', tabs = ['Basic Info', 'Costume'].map((n) => el('button', { onclick: () => { sfx.click(); this.tab = n; draw(); } }, n));
    const draw = () => { tabs.forEach((b) => b.setAttribute('aria-pressed', String(b.textContent === (this.tab ?? 'Basic Info')))); right.replaceChildren(...EQUIP.map(([l, k]) => slot(l, costume() ? null : p.equipment[k]))); below.replaceChildren(...ACCESSORIES.map(([l, k]) => slot(l, costume() ? null : p.equipment[k]))); extra.replaceChildren(...(costume() ? [slot('Decal'), slot('Wings')] : [])); }; draw();
    this.mirror = el('canvas', { class: 'mirror', 'aria-label': 'Your character. Drag to turn.' }); this.portrait ??= new Portrait(); this.portrait.look(p.appearance);
    this.mirror.addEventListener('pointerdown', (e) => { this.mirror.setPointerCapture(e.pointerId); this.mirror.onpointermove = (m) => { this.portrait.turn += m.movementX * 0.012; }; }); this.mirror.addEventListener('pointerup', () => { this.mirror.onpointermove = null; });
    const live = [['Class', p.path ?? 'Warrior'], ['Lv.', p.level], ['EXP', p.level >= LEVEL_CAP ? 'Highest level' : `${p.xp} / ${xpToNext(p.level)}`], ['HP', `${Math.round(g.player.hp)} / ${st.hp}`], ['MP', `${Math.round(g.player.mp)} / ${st.mp}`], ['MP Recovery', st.mpRegen], ['Battle Power', battlePower(st)]];
    return ['Character', el('div', { class: 'sheet' },
      el('div', { class: 'facts' }, el('p', { class: 'plate' }, p.name), el('div', { class: 'tabs' }, tabs, el('button', { disabled: true, title: 'Opens in a later update' }, 'Title')), el('dl', { class: 'stats' }, live.flatMap(row)), STAT_GROUPS.map(([title, rows]) => [el('h3', {}, title), el('dl', { class: 'stats' }, rows.map(([n, f]) => [n, f(st)]).flatMap(row))]).flat()),
      el('div', { class: 'doll' }, el('div', { class: 'glass' }, this.mirror, extra, right), below, note))];
  }

  /** One tab per class tier. Changes are a draft until Apply is pressed. */
  skills() {
    const g = this.game, p = g.save.player, tab = (this.tier ??= 0), side = el('div', { class: 'detail' }), nodes = {}; this.draft ??= { ...p.skills }; const draft = this.draft;
    const reached = (i) => i === 0 || (i === 1 && !!p.path), branch = tab === 0 ? 'Warrior' : p.path, ids = Object.keys(SKILLS).filter((id) => SKILLS[id].branch === branch);
    const changed = () => JSON.stringify(draft) !== JSON.stringify(p.skills), redraw = () => this.refresh('skills');
    const pick = (id) => {
      const k = SKILLS[id], n = draft[id] ?? 0, why = blocked(id, draft, p.level), view = el('canvas', { class: 'view' }); this.pick = id; for (const [i, e] of Object.entries(nodes)) e.setAttribute('aria-pressed', String(i === id));
      if (k.ready) { this.stage ??= new Stage(g); this.stage.save = structuredClone(g.save); this.stage.player.body.setLook({ ...p.appearance }); this.stage.skill = id; this.stage.reset(); this.preview = view; } else this.preview = null;
      const now = Math.max(1, n), rows = [['MP cost', k.mp || 'None'], ['Cooldown', k.cooldown ? `${k.cooldown} s` : 'None'], ...(k.power ? [['Damage', `${Math.round(powerAt(id, now) * 100)}%${k.hits ? ` x ${k.hits}` : ''}`], ...(n && n < SKILL_MAX ? [['Next level', `${Math.round(powerAt(id, n + 1) * 100)}%`]] : [])] : [])];
      side.replaceChildren(...[k.ready ? view : el('div', { class: 'view none' }, 'The preview appears here once this skill is made.'), el('div', { class: 'about' }, el('strong', {}, k.name), el('span', { class: 'kind' }, `${k.type} skill, ${n ? `level ${n} of ${SKILL_MAX}` : 'not learned'}`), el('p', {}, k.text), el('dl', { class: 'stats' }, rows.map(([a, b]) => [el('dt', {}, a), el('dd', {}, String(b))]).flat()),
        el('button', { class: 'learn', disabled: !!why, onclick: () => { sfx.click(); draft[id] = n + 1; redraw(); } }, why ?? (n ? 'Raise level, 1 SP' : 'Learn, 1 SP')), p.skills[id] && k.type !== 'Passive' ? this.slotPicker(id) : null)].filter(Boolean));
    };
    const node = (id) => { const k = SKILLS[id], n = draft[id] ?? 0, has = !!p.skills[id], b = has && k.type !== 'Passive' ? this.token(id) : el('button', { class: 'token' }, icon(k.icon)); b.classList.add('node'); b.classList.toggle('shut', !n); b.classList.toggle('can', !blocked(id, draft, p.level)); b.style.gridArea = `${k.at[1] + 1} / ${k.at[0] + 1}`; b.append(el('small', {}, `${n}/${SKILL_MAX}`)); b.setAttribute('aria-label', `${k.name}, level ${n} of ${SKILL_MAX}, needs character level ${k.level}`); b.addEventListener('pointerdown', () => { if (this.pick !== id) { sfx.click(); pick(id); } }); b.addEventListener('click', () => { if (this.pick !== id) { sfx.click(); pick(id); } }); nodes[id] = b; return b; };
    const W = 136, H = 92, X = (c) => c * W + 34, Y = (r) => r * H + 40, lines = ids.filter((id) => SKILLS[id].from).map((id) => { const a = SKILLS[SKILLS[id].from].at, b = SKILLS[id].at, on = draft[SKILLS[id].from] ? 'on' : '', x0 = X(a[0]), y0 = Y(a[1]) + 30, x1 = X(b[0]), y1 = Y(b[1]) - 36, turn = a[0] === b[0] ? `M${x0} ${y0}V${y1}` : `M${x0 + (b[0] > a[0] ? 58 : -34)} ${Y(a[1])}H${x1}V${y1}`; return `<path class="${on}" d="${turn}"/><path class="tip ${on}" d="M${x1 - 6} ${y1 - 3}L${x1} ${y1 + 6}L${x1 + 6} ${y1 - 3}Z"/>`; }).join('');
    const art = el('span', { class: 'lines', 'aria-hidden': 'true' }); art.innerHTML = `<svg viewBox="0 0 ${W * 3} ${H * 4}" width="${W * 3}" height="${H * 4}">${lines}</svg>`;
    const tabs = TIERS.map((t, i) => el('button', { class: 'tier', disabled: !reached(i), 'aria-pressed': i === tab, title: reached(i) ? '' : `Opens after you reach this class at level ${t.level}`, onclick: () => { sfx.click(); this.tier = i; this.pick = null; redraw(); } }, i === 1 && p.path ? p.path : t.name, reached(i) ? null : el('small', {}, `Lv ${t.level}`)));
    const used = spUsed(draft), total = spTotal(p.level), box = (a, b) => [el('dt', {}, a), el('dd', {}, String(b))];
    const left = el('div', { class: 'tiers' }, tabs, el('dl', { class: 'sp' }, box('SP Used', used), box(branch, `${ids.reduce((s, id) => s + (draft[id] ?? 0), 0)} / ${ids.length * SKILL_MAX}`), box('SP Remaining', total - used)), el('p', { class: 'charlv' }, `Character level: ${p.level}`));
    const foot = el('footer', {}, el('button', { onclick: () => { sfx.click(); this.draft = { 'skill.cleave': 1 }; redraw(); } }, 'Reset'), el('button', { class: 'main', disabled: !changed(), onclick: () => { p.skills = { ...draft }; g.ui.dropUnlearned(); g.persist(); g.sound('level'); g.emit('learn'); redraw(); } }, 'Apply'));
    const tree = el('div', { class: 'tree' }, art, el('div', { class: 'nodes' }, ids.map(node))); pick(ids.includes(this.pick) ? this.pick : ids[0]);
    return ['Skill', el('div', { class: 'split' }, left, el('div', { class: 'trunk' }, el('p', { class: 'hint' }, 'Drag a learned skill onto the bar.'), tree, foot), side)];
  }

  menu() {
    const g = this.game, b = (t, f, cls) => el('button', { class: cls, onclick: () => { sfx.click(); f(); } }, t);
    return ['Menu', el('nav', {}, b('Character', () => { this.close('menu', true); this.show('character'); }), b('Inventory', () => { this.close('menu', true); this.show('inventory'); }), b('Skills', () => { this.close('menu', true); this.show('skills'); }), b('Shortkeys', () => this.show('shortkeys')), b('Settings', () => this.show('settings')), g.zone.name !== 'town' && g.save.tutorial_done ? b('Return to town', () => { this.closeAll(true); g.travel('town'); }) : null, b('Select character', () => { this.closeAll(true); g.toSelect(); }), b('Exit game', () => this.show('quit'))), el('p', { class: 'version' }, `Version ${__VERSION__}`)];
  }
  quit() {
    const g = this.game, b = (t, f, cls) => el('button', { class: cls, onclick: () => { sfx.click(); f(); } }, t);
    return ['Exit game', [el('p', {}, 'Are you sure you want to exit? Your progress is saved.'), el('footer', {}, b('No', () => this.show('menu')), b('Yes', () => { this.closeAll(true); g.exit(); }, 'main'))]];
  }
  portal() {
    const g = this.game, go = (name, text, to) => el('button', { disabled: !to, onclick: () => { this.closeAll(true); g.travel(to); } }, el('strong', {}, name), el('span', {}, text));
    return ['Portal', el('div', { class: 'cards' }, go('Training ground', 'Practise with Corvane.', 'train'), go('Reedmarsh', 'Opens with the first story chapter.'), go('Hollow Quarry', 'Opens with the first dungeon.'))];
  }
  /** Click a key, then press the new one. A key that is already taken trades places. */
  shortkeys() {
    const g = this.game, c = g.controls, note = el('p', { class: 'hint', 'aria-live': 'polite' }, 'Click a key, then press the new one.'), buttons = {};
    const draw = () => { for (const id in buttons) { buttons[id].textContent = c.name(id); buttons[id].classList.remove('wait'); buttons[id].setAttribute('aria-label', `${ACTIONS.find((a) => a[0] === id)[1]}: ${c.name(id)}`); } };
    const stop = () => { if (this.binding) removeEventListener('keydown', this.binding, true); this.binding = null; draw(); };
    const listen = (id, title) => {
      stop(); buttons[id].textContent = '...'; buttons[id].classList.add('wait'); note.textContent = `Press a key for "${title}". Esc cancels.`;
      this.binding = (e) => {
        e.preventDefault(); e.stopPropagation(); if (e.repeat) return; if (e.code === 'Escape') { stop(); note.textContent = 'Nothing changed.'; return; }
        const other = c.set(id, e.code); if (other === false) { note.textContent = 'That key cannot be used. Press another one.'; return; }
        g.settings.keys = { ...c.map }; this.keep(); g.ui.relabel(); stop(); sfx.click(); note.textContent = other ? `Swapped with "${ACTIONS.find((a) => a[0] === other)[1]}", now on ${c.name(other)}.` : `"${title}" is now on ${c.name(id)}.`;
      };
      addEventListener('keydown', this.binding, true);
    };
    const row = ([id, title]) => el('div', { class: 'bind' }, el('span', {}, title), (buttons[id] = el('button', { onclick: () => listen(id, title) })));
    const cols = el('div', { class: 'binds' }, el('div', {}, ACTIONS.filter((a) => !a[0].startsWith('slot')).map(row)), el('div', {}, ACTIONS.filter((a) => a[0].startsWith('slot')).map(row), FIXED.map(([k, t]) => el('div', { class: 'bind' }, el('span', {}, t), el('kbd', {}, k))))); draw(); this.unbind = stop;
    return ['Shortkeys', [cols, note, el('footer', {}, el('button', { onclick: () => { sfx.click(); stop(); c.reset(); g.settings.keys = {}; this.keep(); g.ui.relabel(); draw(); note.textContent = 'All keys are back to normal.'; } }, 'Reset all'), el('button', { onclick: () => { sfx.click(); this.show('menu'); } }, 'Back to menu'))]];
  }
  keep() { try { localStorage.setItem('oathwyrm.settings', JSON.stringify(this.game.settings)); } catch { /* storage blocked */ } }
  back() { return el('footer', {}, el('button', { onclick: () => { sfx.click(); this.show('menu'); } }, 'Back to menu')); }
  settings() {
    const g = this.game, s = g.settings, keep = () => { this.keep(); g.scaler.k = 1; g.scaler.top = 1; g.resize(); g.calm = !s.shake; g.ui.fps.hidden = !s.fps; };
    const choice = (label, key, list) => { const row = el('div', { class: 'options' }), draw = () => row.replaceChildren(...list.map(([v, t]) => el('button', { 'aria-pressed': s[key] === v, onclick: () => { sfx.click(); s[key] = v; keep(); draw(); } }, t))); draw(); return el('fieldset', {}, el('legend', {}, label), row); };
    const vol = el('input', { type: 'range', min: 0, max: 1, step: 0.05, value: s.volume, 'aria-label': 'Volume', oninput: () => { s.volume = Number(vol.value); setVolume(s.volume); this.keep(); } }), tune = el('input', { type: 'range', min: 0, max: 1, step: 0.05, value: s.music, 'aria-label': 'Music volume', oninput: () => { s.music = Number(tune.value); setMusic(s.music); this.keep(); } }), aim = el('input', { type: 'range', min: 0.4, max: 2, step: 0.1, value: s.mouse, 'aria-label': 'Mouse speed', oninput: () => { s.mouse = Number(aim.value); keep(); } });
    return ['Settings', [choice('Quality', 'quality', [['auto', 'Auto'], ['low', 'Low'], ['high', 'High'], ['ultra', 'Ultra']]), choice('Frame limit', 'cap', [[30, '30 FPS'], [60, '60 FPS']]), choice('Show FPS', 'fps', [[true, 'On'], [false, 'Off']]), choice('Character shadows', 'shadows', [[true, 'On'], [false, 'Off']]), choice('Camera shake', 'shake', [[true, 'On'], [false, 'Off']]), el('fieldset', {}, el('legend', {}, 'Mouse speed'), aim), choice('Double tap to dash', 'doubleTap', [[true, 'On'], [false, 'Off']]), el('fieldset', {}, el('legend', {}, 'Music'), tune), el('fieldset', {}, el('legend', {}, 'Effects'), vol), el('fieldset', {}, el('legend', {}, 'Full screen'), el('button', { onclick: () => g.fullscreen() }, 'Turn on or off')), g.saved === false ? el('p', { class: 'hint bad' }, 'This browser blocks saving. Progress lasts until you close the page.') : '', this.back()]];
  }
}
