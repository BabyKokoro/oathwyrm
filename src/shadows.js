import * as THREE from 'three';

const SLOTS = 8, COLS = 4, ROWS = 2, SIZE = 256, HALF = 1.65, ACROSS = 10, ALONG = 16;

/**
 * Shadows with the real outline of a person and the weapon.
 * Each of the nearest people is drawn once from the direction of the sun into a small picture. A soft patch that follows the ground then shows that picture.
 */
export class SunShadows {
  constructor(scene, sun) {
    this.sun = sun.clone().normalize(); this.rt = new THREE.WebGLRenderTarget(COLS * SIZE, ROWS * SIZE, { depthBuffer: false, generateMipmaps: false });
    this.stage = new THREE.Scene(); this.stage.matrixWorldAutoUpdate = false; this.stage.overrideMaterial = new THREE.MeshBasicMaterial({ color: '#ffffff', side: THREE.DoubleSide, depthTest: false });
    this.eye = new THREE.OrthographicCamera(-HALF, HALF, HALF, -HALF, 0.1, 16); this.eye.layers.set(2);
    const flat = new THREE.Vector2(-this.sun.x, -this.sun.z); this.per = flat.length() / this.sun.y; flat.normalize(); this.way = flat;
    const index = []; for (let a = 0; a < ALONG; a++) for (let c = 0; c < ACROSS; c++) { const o = a * (ACROSS + 1) + c; index.push(o, o + 1, o + ACROSS + 1, o + 1, o + ACROSS + 2, o + ACROSS + 1); }
    this.patches = Array.from({ length: SLOTS }, (_, i) => {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((ACROSS + 1) * (ALONG + 1) * 3), 3).setUsage(THREE.DynamicDrawUsage)); g.setIndex(index);
      const m = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide,
        uniforms: { map: { value: this.rt.texture }, sight: { value: new THREE.Matrix4() }, slot: { value: new THREE.Vector2(i % COLS, Math.floor(i / COLS)) }, feet: { value: new THREE.Vector3() }, strength: { value: 0.5 } },
        vertexShader: 'uniform mat4 sight; uniform vec3 feet; varying vec2 at; varying float away; void main(){ vec4 q = sight * vec4(position, 1.0); at = q.xy * 0.5 + 0.5; away = length(position.xz - feet.xz); gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }',
        fragmentShader: `uniform sampler2D map; uniform vec2 slot; uniform float strength; varying vec2 at; varying float away;
          float look(vec2 p){ p = clamp(p, 0.006, 0.994); return texture2D(map, (slot + p) / vec2(${COLS}.0, ${ROWS}.0)).r; }
          void main(){ if (at.x < 0.0 || at.x > 1.0 || at.y < 0.0 || at.y > 1.0) discard; float r = mix(0.9, 3.0, clamp(away / 2.2, 0.0, 1.0)) / ${SIZE}.0;
            float s = look(at) * 2.0; s += look(at + vec2(r, 0.0)) + look(at - vec2(r, 0.0)) + look(at + vec2(0.0, r)) + look(at - vec2(0.0, r)); s += 0.7 * (look(at + r) + look(at - r) + look(at + vec2(r, -r)) + look(at + vec2(-r, r))); s /= 8.8;
            gl_FragColor = vec4(0.02, 0.035, 0.07, s * strength * (1.0 - 0.28 * clamp(away / 3.0, 0.0, 1.0))); }`,
      });
      const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.visible = false; mesh.renderOrder = 2; scene.add(mesh); return mesh;
    });
  }
  /** Everyone close enough to deserve a real shadow, nearest first. */
  people(g) {
    if (g.mode === 'create' && g.hero) return [{ group: g.hero.group, pos: g.hero.group.position, blob: g.hero.group.children[1] }];
    if (g.mode !== 'play' || !g.player) return [];
    const eye = g.camera.position, near = g.people.filter((p) => !p.away && p.group.visible).map((p) => ({ group: p.group, pos: p.pos, blob: p.shadow, d: p.pos.distanceTo(eye) })).filter((p) => p.d < 19).sort((a, b) => a.d - b.d).slice(0, SLOTS - 1);
    return [{ group: g.player.group, pos: g.player.pos, blob: g.player.shadow }, ...near];
  }
  render(g) {
    const list = g.settings.shadows ? this.people(g) : [], r = g.renderer; for (const b of this.blobs ?? []) b.material.color.setScalar(1), (b.scale.set(1.15, 1, 0.8)); this.blobs = [];
    this.patches.forEach((m, i) => { m.visible = i < list.length; }); if (!list.length) return;
    const old = r.getRenderTarget(), clear = r.getClearColor(new THREE.Color()), alpha = r.getClearAlpha(), auto = r.autoClear; r.setRenderTarget(this.rt); r.setClearColor('#000000', 1); r.autoClear = false; this.rt.scissorTest = false; this.rt.viewport.set(0, 0, COLS * SIZE, ROWS * SIZE); r.setRenderTarget(this.rt); r.clear();
    list.forEach((p, i) => {
      const u = this.patches[i].material.uniforms, c = this.centre ??= new THREE.Vector3(); c.copy(p.pos); c.y += 1.05;
      this.eye.position.copy(c).addScaledVector(this.sun, 7); this.eye.lookAt(c); this.eye.updateMatrixWorld(true); u.sight.value.multiplyMatrices(this.eye.projectionMatrix, this.eye.matrixWorldInverse);
      this.rt.viewport.set((i % COLS) * SIZE, Math.floor(i / COLS) * SIZE, SIZE, SIZE); this.rt.scissor.copy(this.rt.viewport); this.rt.scissorTest = true; r.setRenderTarget(this.rt);
      const seen = p.group.visible; p.group.visible = true; const body = p.group.children[0], shown = body.visible; body.visible = true; p.group.updateMatrixWorld(true); this.stage.children = [p.group]; r.render(this.stage, this.eye); p.group.visible = seen; body.visible = shown;
      this.lay(this.patches[i].geometry, p.pos, g.zone); u.feet.value.copy(p.pos); u.strength.value = 0.74 * g.zone.sunAt(p.pos.x, p.pos.z); this.patches[i].visible = u.strength.value > 0.03;
      if (p.blob) { p.blob.scale.set(0.72, 1, 0.52); this.blobs.push(p.blob); }
    });
    this.stage.children = []; r.setRenderTarget(old); r.setClearColor(clear, alpha); r.autoClear = auto;
  }
  /** Spread the patch over the ground, starting a little behind the feet. */
  lay(geometry, at, zone) {
    const a = geometry.attributes.position, w = this.way, up = Math.max(0, at.y - zone.height(at.x, at.z)) * this.per; let k = 0;
    for (let i = 0; i <= ALONG; i++) for (let j = 0; j <= ACROSS; j++) { const s = -0.75 + up + (3.55 * i) / ALONG, c = (j / ACROSS - 0.5) * 2.9, x = at.x + w.x * s - w.y * c, z = at.z + w.y * s + w.x * c; a.setXYZ(k++, x, zone.height(x, z) + 0.03, z); }
    a.needsUpdate = true;
  }
}
