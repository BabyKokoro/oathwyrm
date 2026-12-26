import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { file } from './files.js';
import { buildWeapon, buildSheath, WEAPONS } from './weapons.js';

const BASE = import.meta.env.BASE_URL + 'assets/';
const bodies = {};
const tex = {};
const lods = {};

export const HAIR = { chestnut: '#6b3d22', black: '#2a2224', silver: '#a7a9b2', crimson: '#6d2217', blond: '#b98d4c', ash: '#8e867c', violet: '#5f4f7d', sky: '#6f83ba' };
export const SKIN = { light: '#dfae90', tan: '#cf9871', brown: '#94603f', deep: '#5a3827' };
export const TROUSERS = { sand: '#ae9b84', cream: '#cfc3a6', brown: '#74543a', charcoal: '#4b4c51', olive: '#696e48', navy: '#3d4d70', wine: '#733944' };
const SAND = [0.42, 0.33, 0.23];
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
    gltf.scene.traverse((o) => { if (o.name.startsWith('hair')) { const i = o.geometry.index.array, n = Math.floor(i.length / 3) * 3; lods[key][o.name] = [o.geometry, lighter(o.geometry, i.slice(0, Math.floor(n * 0.21) * 3)), lighter(o.geometry, i.slice(0, Math.floor(n * 0.13) * 3))]; }
      else if (parts[o.name]) lods[key][o.name] = [o.geometry, ...parts[o.name].map(([at, n]) => lighter(o.geometry, new Uint16Array(bin, at * 2, n)))]; });
    onStep();
  };
  await Promise.all([
    body('m'), body('f'),
    image('skin_m', 'skin_m.jpg'), image('skin_f', 'skin_f.jpg'),
    image('face_m', 'face_m.jpg'), image('face_f', 'face_f.jpg'), image('eye', 'eye.png'), image('hair', 'hair.png'), image('weave', 'weave.png'), image('strap', 'strap.png'),
  ]);
  tex.weave.wrapS = tex.weave.wrapT = THREE.RepeatWrapping;
  tex.weave.repeat.set(14, 14);
  tex.hair.wrapS = tex.strap.wrapS = THREE.RepeatWrapping;
}
export const CHARACTER_STEPS = 10;

/** Height of the eyes in the resting model; source_art/game/face.py paints the face around it. */
const EYES = { m: 1.69398, f: 1.58018 };
/** Skin with its own sharp picture for the face, eyelids that close, a smile and a talking mouth. */
function skinMaterial(m, body) {
  const u = (m.userData.face = { blink: { value: 0 }, smile: { value: 0 }, talk: { value: 0 }, faceMap: { value: tex['face_' + body] }, eyeAt: { value: EYES[body] } });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 _blink; attribute vec3 _smile; attribute vec3 _talk; uniform float blink; uniform float smile; uniform float talk; varying vec3 vRest;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position; transformed += _blink * blink + _smile * smile + _talk * talk;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D faceMap; uniform float eyeAt; varying vec3 vRest;')
      .replace('#include <map_fragment>', `#include <map_fragment>
        vec2 fuv = vec2(vRest.x / 0.2 + 0.5, 1.0 - (vRest.y - eyeAt + 0.118) / 0.2);
        if (vRest.z > 0.02 && fuv.x > 0.0 && fuv.x < 1.0 && fuv.y > 0.0 && fuv.y < 1.0) diffuseColor.rgb *= mix(vec3(1.0), texture2D(faceMap, fuv).rgb, smoothstep(0.02, 0.05, vRest.z));
        float onFace = smoothstep(0.02, 0.05, vRest.z) * step(eyeAt - 0.12, vRest.y);`)
      .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
        float near = smoothstep(2.6, 0.7, length(vViewPosition)) * onFace;
        if (near > 0.0) { vec2 e = vec2(1.6 / 1024.0, 0.0); float h0 = texture2D(faceMap, fuv).g; vec3 dx = dFdx(vRest), dy = dFdy(vRest); normal = normalize(normal + near * 1.1 * mat3(viewMatrix) * vec3(h0 - texture2D(faceMap, fuv + e).g, texture2D(faceMap, fuv + e.yx).g - h0, 0.0)); }`)
      .replace('#include <opaque_fragment>', `
        vec3 sunV = normalize((viewMatrix * vec4(0.62, 0.8, 0.52, 0.0)).xyz); float nl = dot(normal, sunV), rim = 1.0 - max(dot(normal, normalize(vViewPosition)), 0.0);
        outgoingLight += diffuseColor.rgb * (vec3(0.17, 0.05, 0.03) * smoothstep(-0.35, 0.05, nl) * (1.0 - smoothstep(0.05, 0.55, nl)) + vec3(0.20, 0.17, 0.16) * rim * rim * rim);
        vec3 hv = normalize(sunV + normalize(vViewPosition)); float sp = max(dot(normal, hv), 0.0), oil = 0.55 + 0.45 * onFace * smoothstep(0.045, 0.0, abs(vRest.x));
        outgoingLight += vec3(1.0, 0.90, 0.78) * (0.085 * pow(sp, 22.0) + 0.05 * pow(sp, 90.0)) * oil * smoothstep(0.0, 0.3, nl) * dot(diffuse, vec3(0.4)) * 1.6;
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'skin';
  return m;
}
/** The eye picture is grey in the iris, so any colour works. Moving the picture turns the gaze. */
function eyeMaterial(m) {
  const u = (m.userData.eye = { gaze: { value: new THREE.Vector2() }, iris: { value: new THREE.Color('#6b8f5a') } });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec2 gaze; uniform vec3 iris;')
      .replace('#include <map_fragment>', `vec2 euv = vMapUv - gaze; vec4 et = texture2D(map, euv); float er = length(euv - 0.5) * 2.0;
        float grey = 1.0 - smoothstep(0.03, 0.10, max(et.r, max(et.g, et.b)) - min(et.r, min(et.g, et.b))), ir = 1.0 - smoothstep(0.51, 0.545, er);
        float light = smoothstep(0.80, 0.95, et.r) * ir; diffuseColor.rgb *= mix(et.rgb, mix(et.rgb * iris * 1.7, vec3(1.15), light), ir);`);
  };
  m.customProgramCacheKey = () => 'eye';
  return m;
}
export const EYE_COLORS = { hazel: '#8a6a3a', brown: '#5a3a22', green: '#5f8f58', blue: '#4f86b8', grey: '#8794a0', amber: '#b07a2a', violet: '#7a62a8' };

/** Soft band of light across the locks, the way smooth hair shines. */
function hairMaterial(m) {
  m.userData.band = { value: 99 }; // hair above a bandana is tucked under it
  m.onBeforeCompile = (s) => {
    s.uniforms.band = m.userData.band;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float band; varying vec3 vRest;')
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal *= faceDirection; // locks keep their outward direction on both sides')
      .replace('#include <map_fragment>', 'if (vRest.y - band > 0.62 * (vRest.z - 0.10) + 0.006) discard;\n#include <map_fragment>').replace('#include <opaque_fragment>', `
      vec3 upV = normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz), tg = normalize(upV - normal * dot(upV, normal) + 1e-4), hv = normalize(normalize(vViewPosition) + normalize((viewMatrix * vec4(0.62, 0.8, 0.52, 0.0)).xyz));
      float th = dot(tg, hv) + (diffuseColor.r / max(diffuse.r, 0.02) - 0.75) * 0.35, sp = sqrt(max(0.0, 1.0 - th * th));
      outgoingLight += (diffuse * 1.1 + 0.035) * pow(sp, 26.0) * smoothstep(0.35, 0.95, vColor.r) * 0.5;
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'hair';
  return m;
}
export const HAIRSTYLES = ['Swept back', 'Curtain', 'Full fringe', 'Long and sleek', 'Layered waves', 'Twin buns', 'Straight bangs'];

const srgb = (hex) => new THREE.Color(hex);

/** One animated person: the player, a companion, or a townsperson. */
export class Character {
  constructor(look) {
    this.look = { body: 'm', hair: 0, hairColor: 'chestnut', eyes: 'hazel', skin: 'tan', cloth: 'linen', bandana: false, weapon: null, ...look };
    const gltf = bodies[this.look.body];
    this.root = new THREE.Group();
    this.model = clone(gltf.scene);
    this.root.add(this.model);
    this.parts = {}; this.bones = {}; this.lean = 0; this.pitch = 0; this.hold = 0; this.lift = { l: 0, r: 0, y: 0 };
    this.model.traverse((o) => {
      if (o.isMesh) { this.parts[o.name] = o; o.frustumCulled = false; if (o.name !== 'eyes') o.layers.enable(2); } // layer 2 casts the sun shadow
      if (o.name === 'grip') this.grip = o;
      if (o.isBone || o.name === 'grip_l') this.bones[o.name] = o;
      if (o.name === 'spine_03') this.back = o;
      if (o.name === 'head') this.head = o;
    });
    const L = (p) => new THREE.MeshLambertMaterial({ vertexColors: true, ...p });
    this.mats = {
      skin: skinMaterial(L({ map: tex['skin_' + this.look.body] }), this.look.body),
      tank: L({ map: tex.weave, side: THREE.DoubleSide }),
      gear: L({ map: tex.weave, side: THREE.DoubleSide }),
      shorts: L({ map: tex.weave, side: THREE.DoubleSide }),
      strap: L({ map: tex.strap, color: new THREE.Color(1.95, 1.95, 1.95), side: THREE.DoubleSide }),
      eyes: eyeMaterial(new THREE.MeshLambertMaterial({ map: tex.eye })),
      hair: hairMaterial(L({ map: tex.hair, alphaTest: 0.42, side: THREE.DoubleSide })),
      bandana: L({ map: tex.weave }),
    };
    for (const [name, mesh] of Object.entries(this.parts)) mesh.material = this.mats[name.startsWith('hair') ? 'hair' : name];
    this.mixer = new THREE.AnimationMixer(this.model);
    this.actions = {};
    for (const clip of gltf.animations) this.actions[clip.name] = this.mixer.clipAction(clip);
    this.info = Object.fromEntries((gltf.parser.json.animations ?? []).map((a) => [a.name, a.extras ?? {}]));
    this.speeds = Object.fromEntries(Object.entries(this.info).map(([n, e]) => [n, e.speed ?? 0]));
    this.current = null; this.tops = {}; this.gone = []; this.top = null;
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
    this.mats.eyes.userData.eye.iris.value.set(EYE_COLORS[l.eyes] ?? EYE_COLORS.hazel);
    this.mats.hair.color = srgb(HAIR[l.hairColor] ?? l.hairColor);
    this.mats.tank.color = srgb(CLOTH[l.cloth] ?? l.cloth);
    this.mats.bandana.color = srgb(CLOTH[l.cloth === 'linen' ? 'wine' : l.cloth] ?? l.cloth);
    this.mats.shorts.color = TROUSERS[l.trousers] ? srgb(TROUSERS[l.trousers]) : srgb(l.trousers ?? '#ffffff').multiply(new THREE.Color(...SAND));
    this.base = Object.fromEntries(['skin', 'hair', 'tank', 'bandana', 'shorts', 'gear', 'strap'].map((n) => [n, this.mats[n].color.clone()]));
    this.lit = undefined;
    for (let i = 0; i < HAIRSTYLES.length; i++) this.parts['hair' + i].visible = i === l.hair;
    this.parts.bandana.visible = !!l.bandana;
    this.mats.hair.userData.band.value = l.bandana ? (l.body === 'f' ? 1.628 : 1.742) : 99;
    this.parts.strap.visible = !!l.weapon;
    if (l.weapon !== this.weaponKind) {
      this.weapon?.removeFromParent();
      this.weaponKind = l.weapon;
      this.weapon = l.weapon ? buildWeapon(l.weapon) : null;
      this.sheath?.removeFromParent();
      this.sheath = l.weapon ? buildSheath(l.weapon) : null;
      if (this.sheath) { this.back.add(this.sheath); this.stowAt(this.sheath); }
      this.drawn = undefined;
      this.draw(false);
    }
  }

  stowAt(o) {
    const s = this.weaponKind === 'longsword' ? 0 : 0.17; // long shafts sit lower
    if (o === this.weapon) { this.stowAt(S); o.position.copy(S.position); o.quaternion.copy(S.quaternion).multiply(FLAT); return; }
    o.position.set(-0.175 + s * 0.62, 0.4 - s * 0.78, this.look.body === 'f' ? -0.09 : -0.1); o.rotation.set(-0.05, 0, -2.47);
  }

  /** Move the weapon between the hand and the back, at once. */
  draw(on, slide = false) {
    if (!this.weapon || this.drawn === on) return;
    this.drawn = on; const w = this.weapon;
    if (slide) { w.updateWorldMatrix(true, false); M.copy(w.matrixWorld); }
    if (on) { this.grip.add(w); w.position.set(0, 0, 0); w.rotation.set(0, 0, 0); } else { this.back.add(w); this.stowAt(w); }
    this.slide = null;
    if (slide) { const to = { p: w.position.clone(), q: w.quaternion.clone() }; w.parent.updateWorldMatrix(true, false); M.premultiply(M2.copy(w.parent.matrixWorld).invert()).decompose(w.position, w.quaternion, V); this.slide = { ...to, p0: w.position.clone(), q0: w.quaternion.clone(), t: 0 }; }
  }

  /** Reach over the shoulder, then take or stow the weapon. Works while walking. */
  switchWeapon(on, speed = 1.3) {
    const a = this.actions[(on ? 'draw' : 'stow') + (this.weaponKind === 'longsword' ? '' : '_heavy')];
    a.reset(); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; a.timeScale = speed; a.play();
    const long = a.getClip().duration; this.reach = { a, on, t: 0, grab: (on ? 0.38 : long - 0.38) / speed, swap: (on ? 0.64 : long - 0.64) / speed, end: long / speed };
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

  /** Play only the upper body of a clip, over whatever the legs are doing: attacks while walking or in the air. */
  over(name, { fade = 0.1, speed = 1, at = 0 } = {}) {
    const a = this.upper(name); if (!a) return null; if (this.top && this.top.a !== a) this.gone.push({ ...this.top, end: this.top.t, out: 0.1 });
    this.gone = this.gone.filter((q) => q.a !== a); a.reset(); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; a.timeScale = speed; a.time = at; a.play(); this.top = { a, t: 0, fade, k: 0 }; return a;
  }
  /** Let the upper body go back to the legs. */
  overEnd(out = 0.18) { if (this.top) { this.gone.push({ ...this.top, end: this.top.t, out }); this.top = null; } }
  layer(dt) {
    const set = (a, k) => a.setEffectiveWeight(k >= 0.999 ? 60 : k / (1.001 - k));
    if (this.top) { const u = this.top; u.t += dt; u.k = Math.min(1, u.k + dt / u.fade); set(u.a, u.k); }
    if (this.gone.length) this.gone = this.gone.filter((u) => { u.k -= dt / u.out; if (u.k <= 0) { u.a.stop(); return false; } set(u.a, u.k); return true; });
  }
  /** The same clip without hips and legs. The turn of the hips goes into the spine, so the weapon follows the same path. */
  upper(name) {
    const key = this.look.body + name, from = this.actions[name]?.getClip(); if (!from) return null;
    TOPS[key] ??= (() => {
      const tracks = [], get = (b) => from.tracks.find((t) => t.name === b + '.quaternion'), hip = get('pelvis'), read = (t) => { const f = t.createInterpolant(new t.ValueBufferType(4)); return (x) => f.evaluate(x); };
      for (const t of from.tracks) { const bone = t.name.split('.')[0]; if (!t.name.endsWith('quaternion') || /^(pelvis|thigh|calf|foot|ball)/.test(bone)) continue; if (bone !== 'spine_01') { tracks.push(t); continue; }
        const times = hip.times.length > t.times.length ? hip.times : t.times, a = read(hip), b = read(t), out = new Float32Array(times.length * 4); times.forEach((x, i) => { q1.fromArray(a(x)); q2.fromArray(b(x)); q1.multiply(q2).toArray(out, i * 4); }); tracks.push(new THREE.QuaternionKeyframeTrack(t.name, times, out)); }
      return new THREE.AnimationClip(name + '_top', from.duration, tracks);
    })();
    return (this.tops[name] ??= this.mixer.clipAction(TOPS[key]));
  }

  /** Axe and hammer rest on the shoulder; the longsword is held low in one hand. */
  stance(name) { return this.weaponKind === 'longsword' ? name : name === 'ready' ? 'ready_heavy' : name.replace('_armed', '_heavy'); }

  /** Blend stand, walk and run so the feet match the ground speed. Walk and run stay in step with each other. */
  locomotion(speed, armed = false) {
    const way = speed < 0 ? -1 : 1; speed = Math.abs(speed); // below zero: walk backwards
    if (speed < 0.15) return this.play(armed ? this.stance('ready') : 'stand', 0.24);
    const run = speed > (this.speeds.walk + this.speeds.run) * (this.currentName?.startsWith('run') ? 0.42 : 0.5);
    const name = armed ? this.stance(run ? 'run_armed' : 'walk_armed') : run ? 'run' : 'walk', before = this.current, was = this.currentName;
    const a = this.play(name, 0.2, { speed: way * speed / this.speeds[name] });
    if (was !== name && /^(walk|run)/.test(was ?? '')) a.time = (before.time / before.getClip().duration) * a.getClip().duration;
    return a;
  }

  update(dt) {
    const r = this.reach;
    if (r) {
      r.t += dt; const k = Math.min(1, r.t / 0.09, Math.max(0, (r.end + 0.14 - r.t) / 0.16));
      r.a.setEffectiveWeight(k >= 0.999 ? 60 : k / (1.001 - k));
      if (r.t >= r.swap && this.drawn !== r.on) this.draw(r.on, true);
      if (r.t > r.end + 0.14) { r.a.stop(); this.reach = null; }
    }
    this.layer(dt); this.mixer.update(dt); if (r && this.reach) this.slideInSheath(r);
    const s = this.slide; if (s) { s.t += dt / 0.12; const k = Math.min(1, s.t); this.weapon.position.lerpVectors(s.p0, s.p, k); this.weapon.quaternion.slerpQuaternions(s.q0, s.q, k); if (k === 1) this.slide = null; }
    if (!this.level) this.live(dt);
  }

  /** Between grabbing the hilt and clearing the scabbard the weapon only moves along the scabbard, as far as the hand has come. */
  slideInSheath(r) {
    if (this.drawn || this.slide || !(r.on ? r.t > r.grab : r.t < r.grab)) { if (!this.drawn && !this.slide) this.stowAt(this.weapon); return; }
    this.grip.updateWorldMatrix(true, false); this.back.updateWorldMatrix(false, false); this.stowAt(this.weapon); const p = this.weapon.position, out = V.set(0, -1, 0).applyQuaternion(this.weapon.quaternion), hand = this.back.worldToLocal(C.setFromMatrixPosition(this.grip.matrixWorld)); p.addScaledVector(out, THREE.MathUtils.clamp(hand.sub(p).dot(out), 0, 0.6));
  }
  /** Mouth moves for about this many seconds. */
  speak(seconds) { this.speaking = seconds; }
  /** The small signs of life in a face: blinking, glances, a hint of a smile, and speech. */
  live(dt) {
    const f = (this.alive ??= { t: Math.random() * 9, blink: 1 + Math.random() * 3, shut: 0, look: 0, to: new THREE.Vector2() }), u = this.mats.skin.userData.face, eye = this.mats.eyes.userData.eye.gaze.value;
    f.t += dt; f.blink -= dt; f.look -= dt; this.speaking = Math.max(0, (this.speaking ?? 0) - dt);
    if (f.blink < 0) { f.shut = 0.17; f.blink = Math.random() < 0.15 ? 0.3 : 2.2 + Math.random() * 3.6; }
    f.shut = Math.max(0, f.shut - dt); u.blink.value = f.shut > 0 ? Math.sin(Math.min(1, f.shut / 0.17) * Math.PI) ** 0.6 : 0.05;
    if (f.look < 0) { f.look = 0.9 + Math.random() * 2.6; if (Math.random() < 0.55) f.to.set(0, 0); else f.to.set((Math.random() - 0.5) * 0.13, (Math.random() - 0.5) * 0.05); }
    eye.lerp(f.to, 1 - Math.exp(-22 * dt));
    const on = this.speaking > 0, open = on ? Math.max(0, Math.sin(f.t * 13) * 0.55 + Math.sin(f.t * 21.7) * 0.45 + 0.25) : 0; u.talk.value += (open - u.talk.value) * (1 - Math.exp(-24 * dt));
    u.smile.value += ((this.mood ?? (on ? 0.5 : 0.22)) - u.smile.value) * (1 - Math.exp(-4 * dt));
  }

  /** Small corrections after the clip: lean, feet on slopes, second hand on the weapon. Only worth it up close. */
  settle(dt, { lean = 0, pitch = 0, ground = null, air = false, legs = 0 } = {}) {
    const B = this.bones, k = 1 - Math.exp(-9 * dt);
    this.lean += (lean - this.lean) * k; this.pitch += (pitch - this.pitch) * k;
    if (Math.abs(this.lean) + Math.abs(this.pitch) > 0.004) { B.spine_01.quaternion.multiply(q1.setFromEuler(e1.set(this.pitch, 0, this.lean))); B.pelvis.quaternion.premultiply(q1.setFromEuler(e1.set(this.pitch * 0.4, 0, this.lean * 0.5))); }
    this.legs = (this.legs ?? 0) + (legs - (this.legs ?? 0)) * (1 - Math.exp(-12 * dt));
    if (Math.abs(this.legs) > 0.01) { // hips and legs turn towards the steps, the chest stays on the target
      const half = q4.setFromAxisAngle(V.set(0, 1, 0), -this.legs / 2), P = q3.copy(B.pelvis.quaternion), S1 = q2.copy(B.spine_01.quaternion);
      q1.copy(P).invert().multiply(half).multiply(P); B.spine_01.quaternion.premultiply(q1); const PS = P.clone().multiply(S1); q1.copy(PS).invert().multiply(half).multiply(PS); B.spine_02.quaternion.premultiply(q1); B.pelvis.quaternion.premultiply(half.setFromAxisAngle(V.set(0, 1, 0), this.legs));
    }
    this.root.updateWorldMatrix(true, true);
    if (ground && !air) this.plantFeet(ground, k);
    const w = this.weapon, name = this.top ? this.top.a.getClip().name : this.currentName; let want = 0;
    if (w && this.drawn && !this.reach) {
      w.localToWorld(T.set(0, WEAPONS[this.weaponKind].second, 0)); B.grip_l.getWorldPosition(A);
      want = /^(axe|hammer|air_heavy|hook|slam|cleave_axe|rise|whirl)/.test(name) ? 1 : 0;
    }
    this.hold += (want - this.hold) * (1 - Math.exp(-16 * dt));
    if (this.hold > 0.02 && w) this.gripSecond(w);
  }
  plantFeet(ground, k) {
    const B = this.bones, base = this.root.position.y, L = this.lift;
    let low = 0; const d = {};
    for (const s of ['l', 'r']) { B['foot_' + s].getWorldPosition(A); d[s] = THREE.MathUtils.clamp(ground(A.x, A.z) - base, -0.22, 0.22); L[s] += (d[s] - L[s]) * k; low = Math.min(low, L[s]); }
    if (Math.abs(L.l) + Math.abs(L.r) < 0.008) return;
    this.model.position.y = low;
    this.model.updateWorldMatrix(false, true);
    for (const s of ['l', 'r']) { const up = L[s] - low; if (up < 0.004) continue; const foot = B['foot_' + s]; foot.getWorldQuaternion(q3); foot.getWorldPosition(T); T.y += up; reach(B['thigh_' + s], B['calf_' + s], foot, T, 1); foot.parent.getWorldQuaternion(q2); foot.quaternion.copy(q2.invert().multiply(q3)); foot.updateWorldMatrix(false, true); }
  }
  gripSecond(w) {
    const B = this.bones, hand = B.hand_l, g = B.grip_l;
    w.getWorldQuaternion(q1); V.set(0, 1, 0).applyQuaternion(q1);
    const turnHand = () => { g.getWorldQuaternion(q2); C.set(0, 1, 0).applyQuaternion(q2); q3.setFromUnitVectors(C, V); hand.getWorldQuaternion(q2); q3.multiply(q2); hand.parent.getWorldQuaternion(q2); q3.premultiply(q2.invert()); hand.quaternion.slerp(q3, this.hold); hand.updateWorldMatrix(false, true); };
    turnHand();
    w.localToWorld(T.set(0, WEAPONS[this.weaponKind].second, 0)); g.getWorldPosition(A); hand.getWorldPosition(C); T.sub(A).add(C);
    reach(B.upperarm_l, B.lowerarm_l, hand, T, this.hold); turnHand();
  }
}

const S = new THREE.Object3D(), M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), TOPS = {}, FLAT = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2);
const A = new THREE.Vector3(), C = new THREE.Vector3(), T = new THREE.Vector3(), V = new THREE.Vector3(), H = new THREE.Vector3(), K = new THREE.Vector3(), D = new THREE.Vector3(), N = new THREE.Vector3(), E = new THREE.Vector3(), E2 = new THREE.Vector3();
const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), q3 = new THREE.Quaternion(), q4 = new THREE.Quaternion(), e1 = new THREE.Euler();
function swing(bone, from, to) { q4.setFromUnitVectors(from.normalize(), to.normalize()); bone.getWorldQuaternion(q2); q4.multiply(q2); bone.parent.getWorldQuaternion(q2); bone.quaternion.copy(q2.invert().multiply(q4)); bone.updateWorldMatrix(false, true); }
/** Bend a limb so its end reaches a point. The elbow or knee keeps its side. */
function reach(upper, lower, end, target, weight) {
  upper.getWorldPosition(H); lower.getWorldPosition(K); end.getWorldPosition(E);
  const a = H.distanceTo(K), b = K.distanceTo(E); N.copy(E).lerp(target, weight);
  D.copy(N).sub(H); const c = Math.min(D.length(), (a + b) * 0.998); D.normalize();
  const pole = E2.copy(K).sub(H); pole.addScaledVector(D, -pole.dot(D)); if (pole.lengthSq() < 1e-6) return; pole.normalize();
  const x = (a * a - b * b + c * c) / (2 * c), y = Math.sqrt(Math.max(0, a * a - x * x)), knee = pole.multiplyScalar(y).addScaledVector(D, x).add(H).clone();
  swing(upper, K.clone().sub(H), knee.clone().sub(H));
  lower.getWorldPosition(K); end.getWorldPosition(E); swing(lower, E.clone().sub(K), H.clone().addScaledVector(D, c).sub(K));
}
