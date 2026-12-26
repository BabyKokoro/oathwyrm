import * as THREE from 'three';

const V = () => new THREE.Vector3();

/** Soft round shadow under each person. */
const shadowTexture = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 31);
  g.addColorStop(0, 'rgba(8,12,10,.62)'); g.addColorStop(0.55, 'rgba(8,12,10,.34)'); g.addColorStop(1, 'rgba(8,12,10,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
})();
const shadowGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
export function makeShadow() {
  const m = new THREE.Mesh(shadowGeo, new THREE.MeshBasicMaterial({ map: shadowTexture, transparent: true, depthWrite: false }));
  m.scale.set(1.15, 1, 0.8);
  m.rotation.y = -0.7;
  m.renderOrder = 1;
  return m;
}

/** Light that also covers what is behind it, so effects stay visible in full daylight. */
const GLOW = { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
/** Ribbon that follows the weapon during a swing. */
export class Trail {
  constructor(scene, segments = 40) {
    this.n = segments;
    this.points = [];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(segments * 6), 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('fade', new THREE.BufferAttribute(new Float32Array(segments * 4), 2).setUsage(THREE.DynamicDrawUsage));
    const idx = [];
    for (let i = 0; i < segments - 1; i++) { const o = i * 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
    g.setIndex(idx);
    this.material = new THREE.ShaderMaterial({
      ...GLOW,
      uniforms: { color: { value: new THREE.Color('#d9f5e6') }, power: { value: 1 } },
      vertexShader: 'attribute vec2 fade; varying vec2 f; void main(){ f = fade; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform vec3 color; uniform float power; varying vec2 f;
        void main(){ float edge = pow(f.y, 1.5) * (1.0 - smoothstep(0.95, 1.0, f.y)), rim = smoothstep(0.72, 0.93, f.y);
          float a = clamp(pow(f.x, 1.35) * edge * power * (0.72 + 0.28 * sin(f.y * 46.0 + f.x * 5.0)), 0.0, 1.0); gl_FragColor = vec4(mix(color, vec3(1.0), rim * f.x) * a * 1.15, a * 0.6); }`,
    });
    this.mesh = new THREE.Mesh(g, this.material);
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
    scene.add(this.mesh);
  }
  start(color, power = 1) { this.points.length = 0; this.material.uniforms.color.value.set(color); this.material.uniforms.power.value = power; this.on = true; }
  stop() { this.on = false; }
  update(dt, base, tip) {
    if (this.on) this.points.unshift({ a: base.clone(), b: tip.clone(), t: 0 });
    for (const p of this.points) p.t += dt;
    const life = this.life ?? 0.2;
    this.points = this.points.filter((p) => p.t < life).slice(0, this.n);
    const m = this.points.length;
    this.mesh.visible = m > 2;
    if (!this.mesh.visible) return;
    const pos = this.mesh.geometry.attributes.position, fade = this.mesh.geometry.attributes.fade;
    for (let i = 0; i < this.n; i++) {
      const p = this.points[Math.min(i, m - 1)], k = i < m ? 1 - p.t / life : 0;
      pos.setXYZ(i * 2, p.a.x, p.a.y, p.a.z); pos.setXYZ(i * 2 + 1, p.b.x, p.b.y, p.b.z);
      fade.setXY(i * 2, k, 0); fade.setXY(i * 2 + 1, k, 1);
    }
    pos.needsUpdate = fade.needsUpdate = true;
  }
}


const NOISE = `float h(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
  float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }`;
const VERT = 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }';

/** Expanding blade of light, and the shock that runs over the ground under it. */
export class Crescents {
  constructor(scene) {
    this.scene = scene; this.live = [];
    const seg = 48, p = [], uv = [], idx = [];
    for (let i = 0; i <= seg; i++) {
      const s = i / seg, a = (0.5 - s) * 3.3, w = Math.pow(Math.sin(s * Math.PI), 0.7);
      for (const [r, v, y] of [[1 - 0.62 * w, 0, 0.34 * w], [1 - 0.22 * w, 0.6, 0.12 * w], [1, 1, 0]]) { p.push(Math.sin(a) * r, y, Math.cos(a) * r); uv.push(s, v); }
      if (i < seg) { const o = i * 3; for (const k of [0, 1]) idx.push(o + k, o + k + 1, o + k + 3, o + k + 1, o + k + 4, o + k + 3); }
    }
    this.geo = new THREE.BufferGeometry();
    this.geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); this.geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); this.geo.setIndex(idx);
    this.disc = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
  }
  clear() { for (const m of this.live) { m.removeFromParent(); m.material.dispose(); } this.live = []; }
  add(geo, shader, color, size, speed, grow) {
    const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ ...GLOW, uniforms: { t: { value: 0 }, color: { value: new THREE.Color(color) }, seed: { value: Math.random() * 50 } }, vertexShader: VERT, fragmentShader: `uniform float t, seed; uniform vec3 color; varying vec2 u; ${NOISE} ${shader}` }));
    m.userData = { t: 0, size, speed, grow }; m.scale.setScalar(size * (1 - grow)); m.renderOrder = 5; this.scene.add(m); this.live.push(m); return m;
  }
  spawn(pos, yaw, color, size = 2.6, tilt = 0) {
    const m = this.add(this.geo, `void main(){
      float head = smoothstep(0.0, 0.16, t * 4.2 - u.x); float tail = 1.0 - smoothstep(0.0, 1.0, (t - 0.22) * 1.9 + (u.y < 0.9 ? 0.25 * (1.0 - u.y) : 0.0));
      float s = n(vec2(u.x * 16.0 - t * 9.0 + seed, u.y * 3.0)) * 0.6 + n(vec2(u.x * 42.0 - t * 16.0, u.y * 7.0 + seed)) * 0.4;
      float body = pow(u.y, 1.7) * smoothstep(0.18, 0.72, s + u.y * 0.45); float rim = smoothstep(0.80, 0.97, u.y);
      float a = clamp(head * tail * (body * 0.85 + rim), 0.0, 1.0) * smoothstep(0.0, 0.14, u.x) * smoothstep(0.0, 0.14, 1.0 - u.x);
      vec3 c = mix(color, vec3(1.0), clamp(rim * 0.95 + body * 0.25, 0.0, 1.0)); gl_FragColor = vec4(c * a * 1.25, a * 0.72); }`, color, size, 2.5, 0.42);
    m.position.copy(pos); m.rotation.set(0, yaw, 0); m.rotateZ(tilt); return m;
  }
  /** Ring over the ground; heavy weapons also break it open for a moment. */
  shock(pos, color, size, cracks = 0) {
    const m = this.add(this.disc, `void main(){ vec2 q = (u - 0.5) * 2.0; float r = length(q), a = atan(q.y, q.x), e = 1.0 - pow(1.0 - t, 3.0);
      float ring = smoothstep(e - 0.26, e - 0.02, r) * (1.0 - smoothstep(e - 0.02, e + 0.015, r)) * (0.55 + 0.75 * n(vec2(a * 5.0, r * 9.0 + seed)));
      float br = abs(fract(a * 1.432 + n(vec2(r * 7.0, seed)) * 0.34) - 0.5) * r; float cr = ${cracks.toFixed(1)} * (1.0 - smoothstep(0.0, 0.035 * (1.0 - r), br)) * step(r, e) * (1.0 - smoothstep(0.45, 0.8, r));
      float f = 1.0 - smoothstep(0.35, 1.0, t); float A = clamp(ring * f * f + cr * (1.0 - t), 0.0, 1.0); vec3 c = mix(color, vec3(1.0), ring * 0.4) * (1.0 - cr * 0.15); gl_FragColor = vec4(c * A, A * (0.45 + 0.4 * cr)); }`, color, size, cracks ? 1.35 : 2.1, 0);
    m.position.copy(pos); m.position.y += 0.05; return m;
  }
  update(dt) {
    this.live = this.live.filter((m) => {
      const d = m.userData; d.t += dt * d.speed; m.material.uniforms.t.value = d.t; m.scale.setScalar(d.size * (1 - d.grow * (1 - Math.min(1, d.t)) ** 3));
      if (d.t < 1) return true;
      m.removeFromParent(); m.material.dispose(); return false;
    });
  }
}

/** Small pooled particles for dust, straw and sparks. */
export class Particles {
  constructor(scene, max = 260) {
    this.max = max; this.items = []; const g = new THREE.BufferGeometry();
    this.pos = new THREE.BufferAttribute(new Float32Array(max * 3), 3); this.col = new THREE.BufferAttribute(new Float32Array(max * 4), 4); this.size = new THREE.BufferAttribute(new Float32Array(max), 1);
    g.setAttribute('position', this.pos); g.setAttribute('tint', this.col); g.setAttribute('size', this.size);
    this.points = new THREE.Points(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { scale: { value: 500 } },
      vertexShader: 'attribute vec4 tint; attribute float size; uniform float scale; varying vec4 c; void main(){ c = tint; vec4 p = modelViewMatrix * vec4(position,1.0); gl_PointSize = size * scale / -p.z; gl_Position = projectionMatrix * p; }',
      fragmentShader: 'varying vec4 c; void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(c.rgb, c.a * (1.0 - smoothstep(0.35, 1.0, d))); }',
    }));
    this.points.frustumCulled = false; scene.add(this.points);
  }
  clear() { this.items = []; }
  burst(at, n, { color = '#d8c08a', speed = 2.4, up = 1.6, size = 0.05, life = 0.6, gravity = 7, grow = 0, alpha = 1 } = {}) {
    const c = new THREE.Color(color);
    for (let i = 0; i < n; i++) {
      const a = Math.random() * 6.283, r = speed * (0.35 + Math.random() * 0.65);
      this.items.push({ p: at.clone(), v: new THREE.Vector3(Math.cos(a) * r, up * (0.3 + Math.random()), Math.sin(a) * r), c: c.clone().multiplyScalar(0.75 + Math.random() * 0.4), s: size * (0.6 + Math.random() * 0.8), t: 0, life: life * (0.6 + Math.random() * 0.6), gravity, grow, alpha });
    }
    if (this.items.length > this.max) this.items.splice(0, this.items.length - this.max);
  }
  update(dt) {
    this.items = this.items.filter((q) => (q.t += dt) < q.life);
    for (let i = 0; i < this.max; i++) {
      const q = this.items[i];
      if (!q) { this.size.setX(i, 0); this.col.setW(i, 0); continue; }
      q.v.y -= q.gravity * dt; q.p.addScaledVector(q.v, dt);
      const k = q.t / q.life;
      this.pos.setXYZ(i, q.p.x, q.p.y, q.p.z); this.col.setXYZW(i, q.c.r, q.c.g, q.c.b, q.alpha * (1 - k)); this.size.setX(i, q.s * (1 + q.grow * k));
    }
    this.pos.needsUpdate = this.col.needsUpdate = this.size.needsUpdate = true;
  }
}

/** Ring on the ground that shows where to go. */
export class Marker {
  constructor(scene) {
    this.group = new THREE.Group();
    const mat = () => new THREE.MeshBasicMaterial({ color: '#ffd27a', transparent: true, opacity: 0.75, depthWrite: false, side: THREE.DoubleSide });
    this.ring = new THREE.Mesh(new THREE.RingGeometry(0.62, 0.74, 40).rotateX(-Math.PI / 2), mat());
    this.gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.17), mat());
    this.gem.scale.y = 1.6;
    this.group.add(this.ring, this.gem); this.group.visible = false; scene.add(this.group);
  }
  show(x, y, z, high = 2.35) { this.group.visible = true; this.group.position.set(x, y + 0.05, z); this.high = high; }
  hide() { this.group.visible = false; }
  update(t) { this.gem.position.y = this.high + Math.sin(t * 2.4) * 0.09; this.gem.rotation.y = t * 1.6; const s = 1 + Math.sin(t * 2.4) * 0.07; this.ring.scale.set(s, 1, s); }
}

/** Golden arrow on the ground beside the player. It points along the real path, around houses. */
export class Pointer {
  constructor(scene) {
    const s = new THREE.Shape(); s.moveTo(0, 0.3); s.lineTo(0.2, -0.04); s.lineTo(0.075, -0.015); s.lineTo(0.05, -0.24); s.lineTo(-0.05, -0.24); s.lineTo(-0.075, -0.015); s.lineTo(-0.2, -0.04); s.closePath();
    const g = new THREE.ShapeGeometry(s).rotateX(Math.PI / 2);
    this.mesh = new THREE.Group();
    const edge = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#2b1d08', transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false })), face = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#f2a93b', toneMapped: false, transparent: true, opacity: 0.95, side: THREE.DoubleSide, depthWrite: false }));
    edge.scale.setScalar(1.22); edge.position.y = -0.004; edge.renderOrder = 2; face.renderOrder = 3; this.mesh.add(edge, face); this.mesh.visible = false; scene.add(this.mesh);
    this.yaw = 0; this.wait = 0;
  }
  update(dt, t, player, goal, nav, height) {
    const d = goal ? Math.hypot(goal.x - player.x, goal.z - player.z) : 0; this.mesh.visible = !!goal && d > 3.4; this.distance = d; if (!this.mesh.visible) return;
    if (!this.field || this.nav !== nav || Math.hypot(this.field.x - goal.x, this.field.z - goal.z) > 0.8) { this.nav = nav; this.field = nav.field(goal.x, goal.z); this.wait = 0; }
    if ((this.wait -= dt) <= 0) { this.wait = 0.12; const r = nav.ahead(this.field, player.x, player.z); this.to = r.to; this.length = r.metres; }
    const want = Math.atan2(this.to.x - player.x, this.to.z - player.z), k = 1 - Math.exp(-8 * dt); this.yaw += Math.atan2(Math.sin(want - this.yaw), Math.cos(want - this.yaw)) * k;
    const r = 1.18 + Math.sin(t * 3.4) * 0.07, x = player.x + Math.sin(this.yaw) * r, z = player.z + Math.cos(this.yaw) * r;
    this.mesh.position.set(x, height(x, z) + 0.07, z); this.mesh.rotation.y = this.yaw;
  }
}

/** Swirling light that fills a gate. */
export function makePortal(width, height) {
  const s = new THREE.Shape(), w = width / 2, h = height - w; s.moveTo(-w, 0); s.lineTo(-w, h); s.absarc(0, h, w, Math.PI, 0, true); s.lineTo(w, 0); s.closePath();
  const g = new THREE.ShapeGeometry(s, 20), m = new THREE.ShaderMaterial({ ...GLOW, uniforms: { t: { value: 0 }, size: { value: new THREE.Vector2(w, height) } }, vertexShader: 'varying vec2 p; void main(){ p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float t; uniform vec2 size; varying vec2 p; ${NOISE}
      void main(){ vec2 q = vec2(p.x / size.x, (p.y - size.y * 0.46) / (size.y * 0.5)); float r = length(q);
        float an = 2.8 * (1.0 - r) + t * 0.5; vec2 k = mat2(cos(an), -sin(an), sin(an), cos(an)) * q; float s = n(k * 3.2 + t * 0.25) * 0.62 + n(k * 7.5 - t * 0.45) * 0.38;
        float rim = smoothstep(0.72, 1.02, r); vec3 c = mix(vec3(0.03, 0.17, 0.16), vec3(0.18, 0.78, 0.60), smoothstep(0.3, 0.85, s)); c = mix(c, vec3(0.75, 1.0, 0.88), smoothstep(0.72, 0.95, s) * 0.8 + rim * 0.35);
        gl_FragColor = vec4(c, 0.94); }` });
  const mesh = new THREE.Mesh(g, m); m.side = THREE.DoubleSide; mesh.onBeforeRender = () => { m.uniforms.t.value = performance.now() / 1000; }; return mesh;
}
