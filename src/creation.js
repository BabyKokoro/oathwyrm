import { el, $ } from './ui.js';
import { EYE_COLORS, HAIR, HAIRSTYLES, SKIN, CLOTH, TROUSERS } from './character.js';
import { WEAPONS } from './weapons.js';
import { validName } from './save.js';
import { sfx } from './audio.js';

const STEPS = ['Name', 'Class', 'Look', 'Town'];
const WEAPON_TEXT = { longsword: 'Quick, linked cuts. Leads to Oathblade at level 15.', axe: 'Wide, heavy arcs. Leads to Warbreaker at level 15.', hammer: 'Slow blows that shake the ground. Leads to Warbreaker at level 15.' };
const TOWNS = [['Hearthmere', 'A lake town built around an old oath stone.', true], ['Frostgate', 'A fortress in the snow passes.', false], ['Saltreach', 'A harbour of traders and storm watchers.', false]];

/** Name, class, look, and town. The 3D figure on the right updates at once. */
export function createCharacter(game, canLeave = false) {
  return new Promise((done) => {
    const look = { body: 'm', hair: 1, hairColor: 'chestnut', eyes: 'hazel', skin: 'tan', cloth: 'linen', trousers: 'sand', bandana: false, weapon: 'longsword' };
    let whole = false, step = 0, name = '', town = 'town.hearthmere';
    const panel = el('section', { class: 'panel create' }); $('#ui').append(panel);
    const set = (c, pose) => { Object.assign(look, c); game.preview(look, pose); };
    const swatches = (label, map, key) => el('fieldset', {}, el('legend', {}, label), el('div', { class: 'swatches' }, Object.entries(map).map(([k, hex]) => el('button', { type: 'button', class: 'swatch', style: `--c:${hex}`, title: k, 'aria-label': `${label} ${k}`, 'aria-pressed': look[key] === k, onclick: () => { sfx.click(); whole = key === 'trousers' || key === 'cloth'; set({ [key]: k }); draw(); } }))));
    const options = (label, list, value, pick) => el('fieldset', {}, el('legend', {}, label), el('div', { class: 'options' }, list.map(([k, t]) => el('button', { type: 'button', 'aria-pressed': value === k, onclick: () => { sfx.click(); pick(k); draw(); } }, t))));
    const go = (d) => { sfx.click(); step += d; if (step === STEPS.length) { panel.remove(); done({ name, look, town }); return; } draw(); };
    const foot = (next, ok = true) => el('footer', {}, !step && canLeave ? el('button', { type: 'button', onclick: () => { sfx.click(); panel.remove(); done(null); } }, 'Back to characters') : null, step ? el('button', { type: 'button', onclick: () => go(-1) }, 'Back') : null, el('button', { type: 'button', class: 'main', disabled: !ok, onclick: () => go(1) }, next));
    function draw() {
      const head = el('ol', { class: 'steps' }, STEPS.map((s, i) => el('li', { 'aria-current': i === step ? 'step' : null, class: i < step ? 'done' : '' }, s)));
      const pages = [
        () => {
          const hint = el('p', { class: 'hint' }, '3 to 16 letters or numbers.'), input = el('input', { id: 'nick', maxlength: 16, autocomplete: 'off', spellcheck: 'false', value: name });
          const form = el('form', { onsubmit: (e) => { e.preventDefault(); if (validName(name)) go(1); } }, el('label', { for: 'nick' }, 'Nickname'), input, hint, foot('Choose class', validName(name)));
          input.addEventListener('input', () => { name = input.value; const ok = validName(name); $('.main', form).disabled = !ok; hint.classList.toggle('bad', !ok && name.length > 0); hint.textContent = !name || ok ? '3 to 16 letters or numbers.' : /[^A-Za-z0-9]/.test(name) ? 'Use only letters A to Z and numbers.' : 'Too short. Use at least 3 characters.'; });
          $('.main', form).type = 'submit'; setTimeout(() => input.focus()); return [el('h2', {}, 'What should people call you?'), form];
        },
        () => [el('h2', {}, 'Warrior'), el('p', {}, 'Stands at the front and answers with heavy steel. New warriors start with wood.'),
          el('fieldset', {}, el('legend', {}, 'First weapon'), el('div', { class: 'cards' }, Object.entries(WEAPONS).map(([k, w]) => el('button', { type: 'button', 'aria-pressed': look.weapon === k, onclick: () => { sfx.click(); set({ weapon: k }, 'ready'); draw(); } }, el('strong', {}, w.name), el('span', {}, WEAPON_TEXT[k]))))), el('p', { class: 'hint' }, 'More classes arrive in later updates.'), foot('Customise look')],
        () => [el('h2', {}, 'Your look'),
          options('Body', [['m', 'Male'], ['f', 'Female']], look.body, (k) => set({ body: k, hair: k === 'f' ? 4 : 1 })), options('Hair', HAIRSTYLES.map((h, i) => [i, h]), look.hair, (k) => set({ hair: k })),
          swatches('Hair colour', HAIR, 'hairColor'), swatches('Eyes', EYE_COLORS, 'eyes'), swatches('Skin', SKIN, 'skin'), swatches('Shirt', CLOTH, 'cloth'), swatches('Trousers', TROUSERS, 'trousers'), options('Headwear', [[false, 'None'], [true, 'Bandana']], look.bandana, (k) => set({ bandana: k })), foot('Choose town')],
        () => [el('h2', {}, 'Where does your story begin?'), el('div', { class: 'cards' }, TOWNS.map(([t, d, open]) => el('button', { type: 'button', disabled: !open, 'aria-pressed': open }, el('strong', {}, t), el('span', {}, open ? d : `${d} Opens in a later update.`)))), foot('Begin')],
      ];
      panel.replaceChildren(head, ...pages[step]()); game.previewPose(step === 1 ? 'ready' : 'stand'); game.closer = step === 2 && !whole; // step back to show the clothes
    }
    game.preview(look); draw();
  });
}
