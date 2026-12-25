import * as THREE from 'three';
import { el, $ } from './ui.js';
import { Character } from './character.js';
import { makeShadow } from './fx.js';
import { MAX_CHARACTERS } from './save.js';
import { sfx } from './audio.js';

const SPOTS = [[0.9, 3.7, 0.12], [2.15, 2.9, -0.12], [-0.25, 2.7, 0.3], [3.3, 3.8, -0.35]];
const TOWN = { 'town.hearthmere': 'Hearthmere' };

/** The list of characters. All of them stand in the training ground; the chosen one steps forward. */
export function selectCharacter(game) {
  return new Promise((done) => {
    const all = game.all, zone = game.zone, group = new THREE.Group(); let at = Math.min(all.last, all.characters.length - 1), busy = false; game.scene.add(group);
    const people = all.characters.map((c, i) => {
      const [x, z, yaw] = SPOTS[i], body = new Character(c.player.appearance), shadow = makeShadow(); group.add(body.root, shadow); body.root.position.set(x, zone.height(x, z), z); body.root.rotation.y = yaw; return { body, shadow, x, z, step: 0 };
    });
    const list = el('div', { class: 'list' }), foot = el('footer', {}), panel = el('section', { class: 'panel select' }, el('h1', {}, 'Oathwyrm'), el('h2', {}, 'Your characters'), list, foot); $('#ui').append(panel);
    const leave = (r) => { if (busy) return; busy = true; panel.remove(); game.scene.remove(group); game.selecting = null; done(r); };
    const pick = (i) => { if (i === at) return; at = i; sfx.click(); draw(); };
    function draw() {
      list.replaceChildren(...Array.from({ length: MAX_CHARACTERS }, (_, i) => {
        const c = all.characters[i]; if (!c) return el('button', { class: 'card new', onclick: () => leave({ create: true }) }, el('strong', {}, 'New character'), el('span', {}, 'Empty slot'));
        return el('button', { class: 'card', 'aria-pressed': i === at, onclick: () => pick(i), ondblclick: () => leave({ play: i }) }, el('strong', {}, c.player.name), el('span', {}, `Level ${c.player.level} Warrior, ${c.tutorial_done ? TOWN[c.home_town] ?? 'Hearthmere' : 'Training ground'}`));
      }));
      foot.replaceChildren(el('button', { onclick: remove }, 'Delete'), el('button', { class: 'main', onclick: () => leave({ play: at }) }, 'Play')); $('.main', foot).focus();
    }
    function remove() {
      const c = all.characters[at].player; sfx.click();
      list.replaceChildren(el('p', {}, `Delete ${c.name}, level ${c.level}? This cannot be undone.`)); foot.replaceChildren(el('button', { onclick: () => { all.characters.splice(at, 1); all.last = 0; game.persistAll(); leave({ again: true }); } }, 'Delete for good'), el('button', { class: 'main', onclick: draw }, 'Keep'));
    }
    draw();
    game.selecting = (dt, cam) => {
      const wide = cam.aspect > 1.15;
      people.forEach((p, i) => { p.step = THREE.MathUtils.damp(p.step, i === at ? 1 : 0, 6, dt); const z = p.z + p.step * 0.75, y = zone.height(p.x, z), moving = Math.abs((i === at ? 1 : 0) - p.step) > 0.06; p.body.root.position.set(p.x, y, z); p.shadow.position.set(p.x, y + 0.03, z); p.body.locomotion(moving ? 1.3 : 0); p.body.shade(zone.sunAt(p.x, z)); p.body.update(dt); p.body.settle(dt); });
      const f = people[at], y = zone.height(1.5, 6); cam.position.lerp(new THREE.Vector3(wide ? 0.35 : 1.4, y + 1.5, wide ? 8.6 : 10), game.selectReady ? 1 - Math.exp(-4 * dt) : 1); game.selectReady = true; cam.lookAt(wide ? 0.35 + (f?.x ?? 1) * 0.12 : 1.4, y + (wide ? 1.02 : 0.1), 3);
    };
  });
}
