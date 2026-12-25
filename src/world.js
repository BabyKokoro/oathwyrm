import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { file } from './files.js';

const BASE = import.meta.env.BASE_URL + 'assets/';
const RANGE = 3.2; // brightest baked light value, see source_art/game/zone.py

export const SUN_DIR = new THREE.Vector3(0.62, 0.8, 0.52).normalize();
const loader = new GLTFLoader();
const images = new THREE.TextureLoader();
const shared = {};

async function texture(name, repeat = true, srgb = true) {
  if (!shared[name]) {
    const t = await images.loadAsync(BASE + name);
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.flipY = false;
    t.anisotropy = 4;
    shared[name] = t;
  }
  return shared[name];
}

const wind = { value: 0 };

/** Light is baked into vertex colours, so these materials cost almost nothing. */
function baked(opts) {
  const m = new THREE.MeshBasicMaterial({ vertexColors: true, ...opts });
  m.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>',
      `diffuseColor.rgb *= vColor.rgb * vColor.rgb * ${RANGE.toFixed(2)};`);
  };
  m.customProgramCacheKey = () => 'baked';
  return m;
}

function groundMaterial(grass, flag, light, path, tile) {
  const m = new THREE.MeshBasicMaterial({ map: grass });
  m.onBeforeCompile = (s) => {
    s.uniforms.flagMap = { value: flag };
    s.uniforms.lightTex = { value: light }; s.uniforms.pathTex = { value: path };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vWorld; varying vec2 vLight;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWorld = position.xz; vLight = uv;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D flagMap; uniform sampler2D lightTex; uniform sampler2D pathTex; varying vec2 vWorld; varying vec2 vLight;')
      .replace('#include <map_fragment>', `
        vec3 g = texture2D(map, vWorld / 3.7).rgb;
        g *= 0.72 + 0.56 * texture2D(map, vWorld / 23.0).g / 0.13;
        vec3 f = texture2D(flagMap, vWorld / ${tile.toFixed(1)}).rgb;
        float h = dot(f, vec3(0.6));
        float k = smoothstep(0.34, 0.62, texture2D(pathTex, vLight).r + (h - 0.17) * 0.75);
        vec3 li = pow(texture2D(lightTex, vLight).rgb, vec3(2.2)) * ${RANGE.toFixed(2)};
        diffuseColor.rgb = mix(g, f, k) * li;`);
  };
  return m;
}

function tuftGeometry() {
  const p = [], uv = [], idx = [];
  for (let i = 0; i < 2; i++) {
    const a = i * Math.PI / 2 + 0.4, c = Math.cos(a) * 0.3, s = Math.sin(a) * 0.3, o = p.length / 3;
    p.push(-c, 0, -s, c, 0, s, c, 0.42, s, -c, 0.42, -s);
    uv.push(0, 1, 1, 1, 1, 0, 0, 0);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}

/** Rough land beyond the walls: the same grass, lit per vertex and fading into the distance. */
function meadowMaterial(grass) {
  const m = new THREE.MeshBasicMaterial({ vertexColors: true, map: grass });
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWorld;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWorld = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWorld;')
      .replace('#include <map_fragment>', 'vec3 g = texture2D(map, vWorld.xz / 3.7).rgb; g *= 0.72 + 0.56 * texture2D(map, vWorld.xz / 23.0).g / 0.13; diffuseColor.rgb = g;')
      .replace('#include <color_fragment>', `diffuseColor.rgb *= vColor.rgb * vColor.rgb * ${RANGE.toFixed(2)}; float far = smoothstep(60.0, 190.0, distance(vWorld.xz, cameraPosition.xz)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.20, 0.27, 0.27), far * 0.75);`);
  };
  m.customProgramCacheKey = () => 'meadow';
  return m;
}

/** One walkable place: ground, buildings, plants, collisions and named spots. */
export class Zone {
  constructor(name) { this.name = name; this.group = new THREE.Group(); }

  async load(onStep = () => {}) {
    const step = (p) => p.then((r) => { onStep(); return r; });
    const names = ['plaster', 'timber', 'plank', 'stone', 'roof', 'rock', 'flag', 'grass'];
    const [gltf, info, light, path, grassBin, leaves, tuft, ...maps] = await Promise.all([
      step(file(`zone_${this.name}.glb`, 'arrayBuffer').then((b) => loader.parseAsync(b, BASE))),
      step(file(`zone_${this.name}.json`)),
      step(texture(`light_${this.name}.jpg`, false, false)),
      step(texture(`path_${this.name}.jpg`, false, false)),
      step(file(`grass_${this.name}.bin`, 'arrayBuffer')),
      step(texture('leaves.png', false)), step(texture('tuft.png', false)),
      ...names.map((n) => step(texture(n + '.jpg'))),
    ]);
    const map = Object.fromEntries(names.map((n, i) => [n, maps[i]]));
    this.info = info;
    this.leafMaterial = this.swaying(baked({ map: leaves, alphaTest: 0.42, side: THREE.DoubleSide }), 0.05, 'leaf');
    const shades = {};
    for (const o of [...gltf.scene.children]) {
      const kind = o.name.replace(/_c\d+$/, '');
      if (kind === 'ground') o.material = groundMaterial(map.grass, map.flag, light, path, 3.2);
      else if (kind === 'meadow') o.material = meadowMaterial(map.grass);
      else if (kind === 'leaves') o.material = this.leafMaterial;
      else o.material = shades[kind] ??= map[kind] ? baked({ map: map[kind], side: kind === 'roof' ? THREE.DoubleSide : THREE.FrontSide }) : baked({});
      o.matrixAutoUpdate = false;
      this.group.add(o);
    }
    this.addGrass(new Float32Array(grassBin), tuft);
    this.readLight(light.image); this.pathGrid = pixels(path.image, 512);
    return this;
  }

  swaying(material, amount, key) {
    const base = material.onBeforeCompile;
    material.onBeforeCompile = (s, r) => {
      base?.(s, r);
      s.uniforms.wind = wind;
      const world = key === 'leaf' ? 'position' : '(instanceMatrix * vec4(transformed, 1.0)).xyz';
      const lift = key === 'leaf' ? '1.0' : '(1.0 - uv.y)';
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float wind;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          vec3 sw = ${world}; float sk = ${lift} * ${amount.toFixed(3)};
          transformed.x += sin(wind * 1.7 + sw.x * 0.9 + sw.z * 0.6) * sk;
          transformed.z += cos(wind * 1.3 + sw.x * 0.5 - sw.z * 0.8) * sk;`);
    };
    material.customProgramCacheKey = () => 'sway-' + key;
    return material;
  }

  addGrass(data, tuft) {
    const n = data.length / 8, chunk = 15, cells = new Map();
    for (let i = 0; i < n; i++) {
      if (data[i * 8 + 6] < 0.09) continue; // grown inside a rock or crate, so no light reached it
      const k = Math.floor(data[i * 8] / chunk) + ',' + Math.floor(data[i * 8 + 2] / chunk);
      if (!cells.has(k)) cells.set(k, []);
      cells.get(k).push(i);
    }
    const geo = tuftGeometry();
    const mat = this.swaying(new THREE.MeshBasicMaterial({ map: tuft, alphaTest: 0.38, side: THREE.DoubleSide }), 0.06, 'tuft');
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color();
    this.grass = [];
    for (const list of cells.values()) {
      const mesh = new THREE.InstancedMesh(geo, mat, list.length);
      list.forEach((i, j) => {
        const o = i * 8, s = data[o + 4];
        m.compose(new THREE.Vector3(data[o], data[o + 1], data[o + 2]), q.setFromAxisAngle(up, data[o + 3]), new THREE.Vector3(s, s, s));
        mesh.setMatrixAt(j, m);
        mesh.setColorAt(j, c.setRGB(data[o + 5], data[o + 6], data[o + 7]));
      });
      mesh.computeBoundingSphere();
      this.grass.push(mesh);
      this.group.add(mesh);
    }
  }

  /** Keep a small copy of the baked light so characters darken in the shade. */
  readLight(image) { this.lightGrid = pixels(image, 512).map((v) => v ** 2.2 * RANGE); }

  /** 1 in full sun, about 0 in deep shade. */
  sunAt(x, z) {
    const [x0, x1, z0, z1] = this.info.bounds;
    const i = Math.floor((x - x0) / (x1 - x0) * 512), j = Math.floor((z - z0) / (z1 - z0) * 512);
    if (i < 0 || j < 0 || i > 511 || j > 511) return 1;
    return THREE.MathUtils.clamp((this.lightGrid[j * 512 + i] - 0.55) / 1.5, 0, 1);
  }

  /** 1 on paving, 0 on grass. */
  pavedAt(x, z) { const [x0, x1, z0, z1] = this.info.bounds, i = Math.floor((x - x0) / (x1 - x0) * 512), j = Math.floor((z - z0) / (z1 - z0) * 512); return i < 0 || j < 0 || i > 511 || j > 511 ? 0 : this.pathGrid[j * 512 + i]; }

  /** Height of the drawn triangle under a point, so feet and ground always agree. */
  height(x, z) {
    const { bounds: [x0, , z0], step, nx, nz, heights } = this.info;
    const fx = THREE.MathUtils.clamp((x - x0) / step, 0, nx - 1.001), fz = THREE.MathUtils.clamp((z - z0) / step, 0, nz - 1.001);
    const i = Math.floor(fx), j = Math.floor(fz), a = fx - i, b = fz - j, h = (u, v) => heights[v * nx + u];
    const p = h(i + 1, j), q = h(i, j + 1);
    if (a + b < 1) { const o = h(i, j); return o + a * (p - o) + b * (q - o); }
    const o = h(i + 1, j + 1); return o + (1 - a) * (q - o) + (1 - b) * (p - o);
  }

  /** Push a point out of walls, trees and props. Returns true when it touched something. */
  collide(p, radius) {
    let hit = false;
    for (const c of this.info.colliders) {
      const dx = p.x - c.x, dz = p.z - c.z;
      if (c.t === 'circle') {
        const r = c.r + radius, d = Math.hypot(dx, dz);
        if (d < r) { const k = d > 1e-4 ? r / d : 0; p.x = c.x + (k ? dx * k : r); p.z = c.z + dz * k; hit = true; }
      } else {
        const cs = Math.cos(c.r), sn = Math.sin(c.r), u = dx * cs + dz * sn, v = -dx * sn + dz * cs;
        const ox = c.hx + radius - Math.abs(u), oz = c.hy + radius - Math.abs(v);
        if (ox > 0 && oz > 0) {
          let nu = u, nv = v;
          if (ox < oz) nu = Math.sign(u || 1) * (c.hx + radius); else nv = Math.sign(v || 1) * (c.hy + radius);
          p.x = c.x + nu * cs - nv * sn; p.z = c.z + nu * sn + nv * cs; hit = true;
        }
      }
    }
    const [x0, x1, z0, z1] = this.info.bounds;
    p.x = THREE.MathUtils.clamp(p.x, x0 + 2, x1 - 2);
    p.z = THREE.MathUtils.clamp(p.z, z0 + 2, z1 - 2);
    return hit;
  }

  /** Distance to the first wall along a ray on the ground plane, used by the camera. */
  clearance(from, dir, max) {
    const p = new THREE.Vector3();
    for (let d = 0.4; d < max; d += 0.2) {
      p.copy(from).addScaledVector(dir, d);
      for (const c of this.info.colliders) {
        if (c.t === 'circle' || c.hy < 0.6 || c.hx < 1.5) continue;
        const dx = p.x - c.x, dz = p.z - c.z, cs = Math.cos(c.r), sn = Math.sin(c.r);
        if (Math.abs(dx * cs + dz * sn) < c.hx + 0.3 && Math.abs(-dx * sn + dz * cs) < c.hy + 0.3 && p.y < 6.5) return Math.max(0.9, d - 0.3);
      }
    }
    return max;
  }

  update(t, camera) {
    wind.value = t;
    for (const g of this.grass) g.visible = g.boundingSphere.center.distanceTo(camera.position) < this.grassRange;
  }
  grassRange = 42;
}
export const ZONE_STEPS = 15;

function pixels(image, size) {
  const c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(image, 0, 0, size, size);
  const d = x.getImageData(0, 0, size, size).data, out = new Float32Array(size * size); for (let i = 0; i < out.length; i++) out[i] = d[i * 4] / 255; return out;
}

/** Painted mountains and sky, plus a moving lake surface. */
export class Backdrop {
  async load(onStep = () => {}) {
    const [sky, ripple] = await Promise.all([
      images.loadAsync(BASE + 'sky.jpg').then((t) => { onStep(); return t; }),
      texture('water.jpg', true, false).then((t) => { onStep(); return t; }),
    ]);
    sky.colorSpace = THREE.SRGBColorSpace;
    sky.wrapS = THREE.RepeatWrapping;
    const D = Math.PI / 180;
    // The picture covers 12 degrees below the horizon to 60 above it.
    const geo = new THREE.SphereGeometry(400, 48, 16, 0, Math.PI * 2, 30 * D, 72 * D);
    const p = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      const y = Math.asin(p.getY(i) / 400) / D;
      uv.setXY(i, 1.25 - uv.getX(i), (y + 12) / 72); // north, where the lake is, sits in the middle of the picture
    }
    this.sky = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: sky, side: THREE.BackSide, depthWrite: false, fog: false }));
    this.sky.renderOrder = -10;
    const cap = new THREE.Mesh(new THREE.SphereGeometry(398, 24, 6, 0, Math.PI * 2, 0, 32 * D), new THREE.MeshBasicMaterial({ color: '#3f6fb0', side: THREE.BackSide, depthWrite: false }));
    cap.renderOrder = -11;
    this.sky.add(cap);
    ripple.repeat.set(1, 1);
    const water = new THREE.MeshBasicMaterial({ transparent: true });
    water.onBeforeCompile = (s) => {
      s.uniforms.wind = wind;
      s.uniforms.ripple = { value: ripple };
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float wind; uniform sampler2D ripple; varying vec3 vW;')
        .replace('#include <map_fragment>', `
          float a = texture2D(ripple, vW.xz / 9.0 + vec2(wind * 0.012, wind * 0.02)).r;
          float b = texture2D(ripple, vW.xz / 5.0 - vec2(wind * 0.02, wind * 0.008)).r;
          float w = a + b - 1.0;
          float far = clamp((length(vW.xz - cameraPosition.xz) - 12.0) / 60.0, 0.0, 1.0);
          vec3 deep = vec3(0.045, 0.125, 0.14), sky = vec3(0.30, 0.42, 0.50);
          diffuseColor.rgb = mix(deep, sky, 0.30 + 0.45 * far + w * 0.55) + smoothstep(0.42, 0.62, w) * 0.22;
          diffuseColor.a = 1.0 - smoothstep(0.55, 1.0, far) ;`);
    };
    this.water = new THREE.Mesh(new THREE.PlaneGeometry(260, 130).rotateX(-Math.PI / 2), water);
    this.water.position.set(0, -0.75, -103);
    return this;
  }
  /** Water starts at the quay of a zone, or stays away when it has none. */
  shore(info) { this.water.visible = info.shore !== undefined; if (info.shore !== undefined) this.water.position.z = -info.shore - 65.3; }
  update(camera) { this.sky.position.set(camera.position.x, 0, camera.position.z); }
}
export const BACKDROP_STEPS = 2;
