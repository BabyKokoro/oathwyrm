import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { file } from './files.js';
import { buildWeapon } from './weapons.js';

const BASE = import.meta.env.BASE_URL + 'assets/';
const bodies = {};
const tex = {};
const lods = {};

export const HAIR = { chestnut: '#6b3d22', black: '#1d1819', silver: '#c4c6cc', crimson: '#6d2217', blond: '#b98d4c' };
export const SKIN = { light: '#dfae90', tan: '#cf9871', brown: '#94603f', deep: '#5a3827' };
export const CLOTH = { linen: '#d9d0ba', moss: '#4d7a5c', navy: '#40588c', wine: '#8a3446', ochre: '#b98a3a', slate: '#5c666c' };

/** The same vertices with a shorter triangle list, made by tools/make-lods.mjs. */
function lighter(geometry, indices) {
  const g = new THREE.BufferGeometry();
  for (const [k, a] of Object.entries(geometry.attributes)) g.setAttribute(k, a);
  g.setIndex(new THREE.BufferAttribute(indices, 1));
  return g;
}

export async function loadCharacters(onStep = () => {}) {
  const loader = new GLTFLoader();
  const images = new THREE.TextureLoader();
  const image = async (name, path, srgb = true) => {
    const t = await images.loadAsync(BASE + path);
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.flipY = false;
    t.anisotropy = 4;
    tex[name] = t;
    onStep();
  };
  const body = async (key) => {
    const [gltf, parts, bin] = await Promise.all([file(`char_${key}.glb`, 'arrayBuffer').then((b) => loader.parseAsync(b, BASE)), file(`lod_${key}.json`), file(`lod_${key}.bin`, 'arrayBuffer')]);
    bodies[key] = gltf; lods[key] = {};
    gltf.scene.traverse((o) => { if (parts[o.name]) lods[key][o.name] = [o.geometry, ...parts[o.name].map(([at, n]) => lighter(o.geometry, new Uint16Array(bin, at * 2, n)))]; });
    onStep();
  };
  await Promise.all([
    body('m'), body('f'),
    image('skin_m', 'skin_m.jpg'), image('skin_f', 'skin_f.jpg'),
    image('eye', 'eye.png'), image('hair', 'hair.png'), image('weave', 'weave.png'),
  ]);
  tex.weave.wrapS = tex.weave.wrapT = THREE.RepeatWrapping;
  tex.weave.repeat.set(14, 14);
  tex.hair.wrapS = THREE.RepeatWrapping;
}
export const CHARACTER_STEPS = 7;

const srgb = (hex) => new THREE.Color(hex);

/** One animated person: the player, a companion, or a townsperson. */
export class Character {
  constructor(look) {
    this.look = { body: 'm', hair: 0, hairColor: 'chestnut', skin: 'tan', cloth: 'linen', bandana: false, weapon: null, ...look };
    const gltf = bodies[this.look.body];
    this.root = new THREE.Group();
    this.model = clone(gltf.scene);
    this.root.add(this.model);
    this.parts = {};
    this.model.traverse((o) => {
      if (o.isMesh) { this.parts[o.name] = o; o.frustumCulled = false; }
      if (o.name === 'grip') this.grip = o;
      if (o.name === 'spine_03') this.back = o;
      if (o.name === 'head') this.head = o;
    });
    const L = (p) => new THREE.MeshLambertMaterial({ vertexColors: true, ...p });
    this.mats = {
      skin: L({ map: tex['skin_' + this.look.body] }),
      tank: L({ map: tex.weave, side: THREE.DoubleSide }),
      gear: L({ map: tex.weave, side: THREE.DoubleSide }),
      eyes: new THREE.MeshLambertMaterial({ map: tex.eye }),
      hair: L({ map: tex.hair, alphaTest: 0.35, side: THREE.DoubleSide }),
      bandana: L({ map: tex.weave }),
    };
    for (const [name, mesh] of Object.entries(this.parts)) mesh.material = this.mats[name.startsWith('hair') ? 'hair' : name];
    this.mixer = new THREE.AnimationMixer(this.model);
    this.actions = {};
    for (const clip of gltf.animations) this.actions[clip.name] = this.mixer.clipAction(clip);
    this.speeds = Object.fromEntries((gltf.parser.json.animations ?? []).map((a) => [a.name, a.extras?.speed ?? 0]));
    this.current = null;
    this.setLook(this.look);
    this.play('stand', 0);
    this.mixer.setTime(Math.random() * 4);
  }

  /** 0 is full detail, 1 and 2 are for people further away. */
  detail(level) {
    if (this.level === level) return;
    this.level = level;
    for (const [name, mesh] of Object.entries(this.parts)) { const l = lods[this.look.body][name]; if (l) mesh.geometry = l[level]; }
    this.parts.eyes.visible = level < 2;
  }

  /** Darken in shade: 0 is deep shade, 1 is full sun. */
  shade(sun) {
    const k = 0.5 + 0.5 * sun;
    if (Math.abs(k - (this.lit ?? 9)) < 0.01) return;
    this.lit = k;
    for (const [n, c] of Object.entries(this.base)) this.mats[n].color.copy(c).multiplyScalar(k);
    this.mats.eyes.color.setScalar(k);
  }

  setLook(change) {
    const l = Object.assign(this.look, change);
    this.mats.skin.color = srgb(SKIN[l.skin] ?? l.skin);
    this.mats.hair.color = srgb(HAIR[l.hairColor] ?? l.hairColor);
    this.mats.tank.color = srgb(CLOTH[l.cloth] ?? l.cloth);
    this.mats.bandana.color = srgb(CLOTH[l.cloth === 'linen' ? 'wine' : l.cloth] ?? l.cloth);
    this.mats.gear.color = srgb(l.trousers ?? '#ffffff');
    this.base = Object.fromEntries(['skin', 'hair', 'tank', 'bandana', 'gear'].map((n) => [n, this.mats[n].color.clone()]));
    this.lit = undefined;
    for (let i = 0; i < 3; i++) this.parts['hair' + i].visible = i === l.hair && !(l.bandana && i !== 1);
    this.parts.bandana.visible = !!l.bandana;
    if (l.weapon !== this.weaponKind) {
      this.weapon?.removeFromParent();
      this.weaponKind = l.weapon;
      this.weapon = l.weapon ? buildWeapon(l.weapon) : null;
      this.drawn = undefined;
      this.draw(false);
    }
  }

  /** Move the weapon between the hand and the back. */
  draw(on) {
    if (!this.weapon || this.drawn === on) return;
    this.drawn = on;
    const w = this.weapon;
    if (on) {
      this.grip.add(w);
      w.position.set(0, 0, 0);
      w.rotation.set(0, 0, 0);
    } else {
      this.back.add(w);
      w.position.set(-0.17, 0.24, -0.16);
      w.rotation.set(0, 0, -2.47);
    }
  }

  play(name, fade = 0.2, { once = false, speed = 1, restart = false } = {}) {
    const next = this.actions[name];
    if (!next) return null;
    if (this.current === next && !restart) { next.timeScale = speed; return next; }
    next.reset();
    next.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
    next.clampWhenFinished = once;
    next.timeScale = speed;
    next.enabled = true;
    next.setEffectiveWeight(1);
    if (this.current && this.current !== next) next.crossFadeFrom(this.current, fade, false);
    next.play();
    this.current = next;
    this.currentName = name;
    return next;
  }

  /** Blend stand, walk and run so the feet match the ground speed. */
  locomotion(speed, combat = false) {
    if (speed < 0.15) return this.play(combat ? 'ready' : 'stand', 0.25);
    const run = speed > (this.speeds.walk + this.speeds.run) * 0.5;
    const name = run ? 'run' : 'walk';
    return this.play(name, 0.22, { speed: speed / this.speeds[name] });
  }

  update(dt) { this.mixer.update(dt); }
}
