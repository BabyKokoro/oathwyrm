import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { ITEMS } from './data.js';

const tint = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3), k = new THREE.Color(c); for (let i = 0; i < n; i++) k.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
const bottle = (c) => mergeGeometries([tint(new THREE.SphereGeometry(0.062, 14, 10).scale(1, 0.95, 1).translate(0, 0.06, 0), c), tint(new THREE.CylinderGeometry(0.02, 0.026, 0.055, 10).translate(0, 0.135, 0), '#d7e4e0'), tint(new THREE.CylinderGeometry(0.023, 0.02, 0.026, 8).translate(0, 0.172, 0), '#8a5a33')]);
const shapes = {}, body = new THREE.MeshLambertMaterial({ vertexColors: true }), ring = new THREE.RingGeometry(0.19, 0.235, 28).rotateX(-Math.PI / 2), beam = new THREE.CylinderGeometry(0.03, 0.075, 0.9, 10, 1, true).translate(0, 0.45, 0);
const glow = (k) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: { value: 0 } }, vertexShader: 'varying float h; void main(){ h = position.y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: `varying float h; uniform float t; void main(){ gl_FragColor = vec4(1.0, 0.82, 0.42, ${k} * (0.75 + 0.25 * sin(t * 3.4))); }` });
const beamGlow = glow('0.42 * pow(max(0.0, 1.0 - h / 0.9), 1.6)'), ringGlow = glow('0.75');

/** Something that lies on the ground until somebody picks it up. */
export class Drop {
  constructor(game, id, x, z, from) {
    this.id = id; this.name = ITEMS[id].name; this.zone = game.zone; this.pos = new THREE.Vector3(x, game.zone.height(x, z), z); this.from = from?.clone(); this.t = 0;
    shapes[id] ??= bottle(ITEMS[id].mana ? '#3f78d0' : '#c93a3a'); this.group = new THREE.Group(); this.item = new THREE.Mesh(shapes[id], body); this.halo = new THREE.Group(); this.halo.add(new THREE.Mesh(beam, beamGlow), new THREE.Mesh(ring, ringGlow)); this.group.add(this.item, this.halo); this.update(0);
  }
  update(dt) {
    this.t += dt; const k = this.from ? Math.min(1, this.t / 0.55) : 1, p = this.group.position; beamGlow.uniforms.t.value = ringGlow.uniforms.t.value = this.t;
    if (k < 1) { p.lerpVectors(this.from, this.pos, k); p.y += Math.sin(k * Math.PI) * 0.7; this.item.rotation.set(this.t * 9, this.t * 5, 0); this.halo.visible = false; } else { p.copy(this.pos); p.y += 0.025; this.item.rotation.set(0, this.t * 0.8, 0.12); this.halo.visible = true; }
  }
}
