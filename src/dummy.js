import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

function part(g, hex, wobble = 0) {
  g = g.index ? g.toNonIndexed() : g; const c = new THREE.Color(hex), n = g.attributes.position.count, a = new Float32Array(n * 3), p = g.attributes.position;
  for (let i = 0; i < n; i++) { const k = 0.86 + 0.2 * Math.abs(Math.sin(p.getY(i) * 31 + p.getX(i) * 47)) * (wobble ? 1 : 0.5); a.set([c.r * k, c.g * k, c.b * k], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g;
}
let geo;
const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
function body() {
  const t = (g, x, y, z = 0) => g.translate(x, y, z), S = '#c9a55c', R = '#6f4c2a', C = '#9c7c4a';
  return mergeGeometries([
    part(t(new THREE.CylinderGeometry(0.05, 0.06, 1.0, 7), 0, 0.5), R), part(t(new THREE.CylinderGeometry(0.21, 0.17, 0.62, 12, 3), 0, 1.08), S, 1),
    part(t(new THREE.SphereGeometry(0.21, 12, 7).scale(1, 0.55, 1), 0, 1.38), S, 1), part(t(new THREE.CylinderGeometry(0.045, 0.045, 1.15, 7).rotateZ(Math.PI / 2), 0, 1.28), R),
    part(t(new THREE.CylinderGeometry(0.085, 0.06, 0.3, 9).rotateZ(Math.PI / 2), 0.38, 1.28), S, 1), part(t(new THREE.CylinderGeometry(0.06, 0.085, 0.3, 9).rotateZ(Math.PI / 2), -0.38, 1.28), S, 1),
    part(t(new THREE.SphereGeometry(0.15, 12, 9).scale(1, 1.12, 1), 0, 1.66), '#b89a68', 1), part(t(new THREE.CylinderGeometry(0.1, 0.1, 0.05, 10), 0, 1.51), R),
    part(t(new THREE.TorusGeometry(0.2, 0.018, 5, 14).rotateX(Math.PI / 2), 0, 1.0), C), part(t(new THREE.TorusGeometry(0.21, 0.018, 5, 14).rotateX(Math.PI / 2), 0, 1.2), C),
    part(t(new THREE.CylinderGeometry(0.2, 0.2, 0.02, 14).rotateX(Math.PI / 2), 0, 1.1, 0.19), '#8c2f28'), part(t(new THREE.CylinderGeometry(0.12, 0.12, 0.022, 14).rotateX(Math.PI / 2), 0, 1.1, 0.197), '#e6d7b4'), part(t(new THREE.CylinderGeometry(0.05, 0.05, 0.024, 12).rotateX(Math.PI / 2), 0, 1.1, 0.203), '#8c2f28'),
    part(t(new THREE.BoxGeometry(0.7, 0.07, 0.1), 0, 0.035), R), part(t(new THREE.BoxGeometry(0.1, 0.07, 0.7), 0, 0.035), R),
  ]);
}
/** Straw training dummy that leans when it is hit. */
export class Dummy {
  constructor(zone, x, z, toward) {
    geo ??= body();
    this.root = new THREE.Mesh(geo, mat); this.pos = new THREE.Vector3(x, zone.height(x, z), z);
    this.root.position.copy(this.pos); this.root.rotation.y = Math.atan2(toward.x - x, toward.z - z); this.base = this.root.quaternion.clone();
    const a = this.root.rotation.y; this.stand = { x: x + Math.sin(a) * 1.35, z: z + Math.cos(a) * 1.35 };
    this.lean = new THREE.Vector2(); this.v = new THREE.Vector2();
  }
  hit(from, power) { const d = new THREE.Vector2(this.pos.x - from.x, this.pos.z - from.z).normalize(); this.v.addScaledVector(d, power); }
  update(dt) {
    if (this.v.lengthSq() + this.lean.lengthSq() < 1e-6) return;
    dt = Math.min(dt, 0.033); this.v.addScaledVector(this.lean, -190 * dt).multiplyScalar(Math.exp(-5.5 * dt)); this.lean.addScaledVector(this.v, dt); this.lean.clampLength(0, 0.42);
    this.root.quaternion.setFromEuler(new THREE.Euler(this.lean.y, 0, -this.lean.x)).multiply(this.base);
  }
}
