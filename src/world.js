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
    t.anisotropy = 8;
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
      .replace('#include <map_fragment>', `float away = distance(vWorld.xz, cameraPosition.xz); vec2 q = mat2(0.8, -0.6, 0.6, 0.8) * vWorld.xz;
        vec3 near = texture2D(map, vWorld.xz / 3.7).rgb, wide = texture2D(map, q / 17.0).rgb, broad = texture2D(map, vWorld.xz / 71.0).rgb;
        vec3 g = mix(near * (0.55 + wide.g / 0.29), wide * 1.05, smoothstep(14.0, 52.0, away)); g = mix(g, broad * 1.1, 0.55 * smoothstep(50.0, 150.0, away)); g *= 0.62 + 0.76 * broad.g / 0.13 * 0.5;
        float dry = smoothstep(0.10, 0.19, texture2D(map, q / 47.0).g); g = mix(g, g * vec3(1.45, 1.18, 0.62), 0.55 * dry); float bank = 1.0 - smoothstep(-0.55, 0.25, vWorld.y); g = mix(g, vec3(0.20, 0.165, 0.105) * (0.6 + near.g * 3.0), bank);
        diffuseColor.rgb = g;`)
      .replace('#include <color_fragment>', `diffuseColor.rgb *= vColor.rgb * vColor.rgb * ${RANGE.toFixed(2)}; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.30, 0.42, 0.52), smoothstep(70.0, 260.0, away) * 0.55);`);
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
    this.addGrass(new Float32Array(grassBin), tuft); const land = this.group.children.find((o) => o.name.startsWith('meadow')); if (land) this.addWoods(land.geometry, await step(texture('trees.webp', false)));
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

  /** Woods on the land nobody can reach: two crossed pictures per tree, all in one draw call. */
  addWoods(geometry, map) {
    const at = geometry.attributes.position, list = [], [x0, x1, z0, z1] = this.info.bounds, shore = this.info.shore; let seed = 11; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const noise = (x, z) => Math.sin(x * 0.061 + 1.3) * Math.cos(z * 0.053 - 0.7) + 0.6 * Math.sin(x * 0.023 - z * 0.031 + 2) + 0.35 * Math.sin(x * 0.17 + z * 0.13);
    for (let i = 0; i < at.count; i++) for (let k = 0; k < 3; k++) {
      const x = at.getX(i) + (rnd() - 0.5) * 7, z = at.getZ(i) + (rnd() - 0.5) * 7, y = at.getY(i), out = Math.max(x0 - x, x - x1, z0 - z, z - z1);
      if (out < 9 || y < 0.15 || (shore !== undefined && z < -shore + 2 && Math.abs(x) < 46) || noise(x, z) + rnd() * 0.9 < 0.42) continue; list.push([x, y, z, rnd() < 0.5 ? Math.floor(rnd() * 2) : 2 + Math.floor(rnd() * 2), 6.5 + rnd() * 5.5, rnd() * 3.14, 0.78 + rnd() * 0.4]);
    }
    const p = [], n = [], idx = []; for (let k = 0; k < 2; k++) { const a = k * Math.PI / 2, c = Math.cos(a) * 0.5, s = Math.sin(a) * 0.5, o = p.length / 3; p.push(-c, 0, -s, c, 0, s, c, 1, s, -c, 1, -s); n.push(0, 1, 1, 1, 1, 0, 0, 0); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(n, 2)); g.setIndex(idx); g.setAttribute('kind', new THREE.InstancedBufferAttribute(new Float32Array(list.map((t) => t[3])), 1));
    const m = new THREE.MeshBasicMaterial({ map, alphaTest: 0.4, side: THREE.DoubleSide });
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float kind; varying float vAway;').replace('#include <uv_vertex>', 'vMapUv = vec2((uv.x + kind) / 4.0, uv.y);').replace('#include <project_vertex>', '#include <project_vertex>\nvAway = length(mvPosition.xyz);');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAway;').replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight * 1.9, vec3(0.16, 0.25, 0.30), smoothstep(40.0, 260.0, vAway) * 0.55);\n#include <opaque_fragment>');
    };
    const mesh = new THREE.InstancedMesh(g, m, list.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color();
    list.forEach(([x, y, z, , h, a, tone], i) => { M.compose(new THREE.Vector3(x, y - 0.15, z), q.setFromAxisAngle(up, a), new THREE.Vector3(h, h, h)); mesh.setMatrixAt(i, M); mesh.setColorAt(i, c.setRGB(tone, tone * (0.94 + 0.1 * Math.sin(i)), tone * 0.9)); });
    mesh.computeBoundingSphere(); mesh.name = 'woods'; this.woods = mesh; this.group.add(mesh);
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
export const ZONE_STEPS = 16;

function pixels(image, size) {
  const c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(image, 0, 0, size, size);
  const d = x.getImageData(0, 0, size, size).data, out = new Float32Array(size * size); for (let i = 0; i < out.length; i++) out[i] = d[i * 4] / 255; return out;
}

/** Two pictures around the world: a sharp one for the horizon (-4 to 24 degrees) and a softer one for the sky above. Used by the sky and by the lake that mirrors it. */
const SKY = /* glsl */`
  uniform sampler2D horizon; uniform sampler2D clouds;
  vec3 skyAt(vec3 d, float blur) {
    float lat = degrees(asin(clamp(d.y, -1.0, 1.0))), u = fract(atan(d.x, -d.z) / 6.2831853 + 0.5);
    vec2 du = vec2(1.0 / 8192.0, 0.0) * blur;
    vec3 c = textureGrad(clouds, vec2(u, clamp((lat + 6.0) / 90.0, 0.002, 0.998)), du, du.yx * 4.0).rgb, h = textureGrad(horizon, vec2(u, clamp((lat + 4.0) / 28.0, 0.002, 0.998)), du, du.yx * 12.0).rgb;
    return mix(h, c, smoothstep(19.0, 23.5, lat));
  }`;

/** Mountains, sky, and a lake that mirrors both. */
export class Backdrop {
  async load(onStep = () => {}) {
    const wrap = (t) => { t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 4; onStep(); return t; };
    const [horizon, clouds, ripple] = await Promise.all([images.loadAsync(BASE + 'horizon.jpg').then(wrap), images.loadAsync(BASE + 'clouds.jpg').then(wrap), texture('water.jpg', true, false).then((t) => { onStep(); return t; })]);
    const pictures = { horizon: { value: horizon }, clouds: { value: clouds } };
    const above = new THREE.MeshBasicMaterial({ side: THREE.BackSide, depthWrite: false, fog: false });
    above.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, pictures);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vDir;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvDir = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vDir;' + SKY).replace('#include <map_fragment>', 'diffuseColor.rgb = skyAt(normalize(vDir), 1.0);');
    };
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), above); this.sky.renderOrder = -10;
    const water = new THREE.MeshBasicMaterial({ transparent: true });
    water.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, pictures); s.uniforms.wind = wind; s.uniforms.ripple = { value: ripple }; s.uniforms.sunDir = { value: SUN_DIR }; s.uniforms.shoreZ = (this.shoreZ = { value: -42 });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        uniform float wind; uniform sampler2D ripple; uniform vec3 sunDir; uniform float shoreZ; varying vec3 vW;${SKY}
        vec2 slope(vec2 p, float e, float blur) { return vec2(texture2D(ripple, p + vec2(e, 0.0), blur).r - texture2D(ripple, p - vec2(e, 0.0), blur).r, texture2D(ripple, p + vec2(0.0, e), blur).r - texture2D(ripple, p - vec2(0.0, e), blur).r); }`)
        .replace('#include <map_fragment>', `
          vec3 ray = vW - cameraPosition; float away = length(ray); ray /= away; float calm = 1.0 / (1.0 + away * 0.030);
          vec2 sl = slope(vW.xz / 26.0 + vec2(wind * 0.006, wind * 0.010), 0.03, 3.0) * 0.55 + slope(vW.zx / 9.0 + vec2(-wind * 0.012, wind * 0.008), 0.02, 2.0) * 0.42 + slope(vW.xz / 3.1 - vec2(wind * 0.020, wind * 0.016), 0.012, 1.0) * 0.20 * smoothstep(34.0, 6.0, away);
          vec3 nor = normalize(vec3(-sl.x * 0.62 * calm, 1.0, -sl.y * 0.62 * calm)), ref = reflect(ray, nor); ref.y = abs(ref.y);
          float facing = max(dot(-ray, nor), 0.0), fres = 0.03 + 0.97 * pow(1.0 - facing, 4.0);
          float shallow = smoothstep(9.0, 0.0, shoreZ - vW.z), bed = texture2D(ripple, vW.xz / 2.3 + sl * 0.25).r;
          vec3 body = mix(vec3(0.012, 0.075, 0.095), vec3(0.055, 0.195, 0.185), smoothstep(0.0, 1.0, shallow + 0.22 * facing)); body += vec3(0.05, 0.09, 0.07) * shallow * bed;
          vec3 mirror = skyAt(ref, 6.0) * vec3(0.90, 0.96, 1.0);
          vec3 col = mix(body, mirror, clamp(fres * 0.96 + 0.05, 0.0, 1.0));
          float glint = pow(max(dot(ref, sunDir), 0.0), 240.0), sheen = pow(max(dot(ref, sunDir), 0.0), 26.0); col += vec3(1.0, 0.86, 0.62) * (glint * 2.2 + sheen * 0.10);
          float lap = shoreZ - vW.z - 0.35 - 0.22 * sin(wind * 0.9 + vW.x * 0.55) - bed * 0.55; col = mix(col, vec3(0.86, 0.93, 0.94), smoothstep(0.38, 0.05, abs(lap)) * 0.55);
          diffuseColor.rgb = col; diffuseColor.a = 1.0 - smoothstep(110.0, 165.0, away);`);
    };
    this.water = new THREE.Mesh(new THREE.PlaneGeometry(420, 190).rotateX(-Math.PI / 2), water); this.water.position.set(0, -0.75, -103);
    return this;
  }
  /** Water starts at the quay of a zone, or stays away when it has none. */
  shore(info) { this.water.visible = info.shore !== undefined; if (info.shore !== undefined) { this.water.position.z = -info.shore - 95.3; this.edge = -info.shore; if (this.shoreZ) this.shoreZ.value = this.edge; } }
  update(camera) { this.sky.position.set(camera.position.x, 0, camera.position.z); if (this.shoreZ && this.edge !== undefined) this.shoreZ.value = this.edge; }
}
export const BACKDROP_STEPS = 3;
