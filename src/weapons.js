import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const WOOD = new THREE.Color('#a9773f');
const DARK = new THREE.Color('#6d4524');
const ROPE = new THREE.Color('#c0a878');

function paint(geo, color, grain = 0.12) {
  const g = geo.index ? geo.toNonIndexed() : geo;
  const n = g.attributes.position.count;
  const c = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const y = g.attributes.position.getY(i), x = g.attributes.position.getX(i);
    const k = 1 - grain + grain * Math.sin(x * 260 + Math.sin(y * 9) * 2);
    c[i * 3] = color.r * k; c[i * 3 + 1] = color.g * k; c[i * 3 + 2] = color.b * k;
  }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  g.deleteAttribute('uv');
  g.computeVertexNormals();
  return g;
}
const at = (g, x = 0, y = 0, z = 0) => g.translate(x, y, z);
const cyl = (r0, r1, h, n = 8) => new THREE.CylinderGeometry(r0, r1, h, n);

function blade(length, width, thick) {
  const s = new THREE.Shape();
  s.moveTo(-width, 0); s.lineTo(-width * 0.86, length * 0.9); s.quadraticCurveTo(-width * 0.5, length * 0.98, 0, length);
  s.quadraticCurveTo(width * 0.5, length * 0.98, width * 0.86, length * 0.9); s.lineTo(width, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: true, bevelSize: 0.005, bevelThickness: 0.006, bevelSegments: 1, curveSegments: 4 });
  return g.translate(0, 0, -thick / 2);
}

const recipes = {
  // Wooden longsword
  longsword: () => [
    paint(at(blade(0.86, 0.026, 0.012), 0, 0.13, 0), WOOD),
    paint(at(new THREE.BoxGeometry(0.21, 0.03, 0.032), 0, 0.115, 0), DARK),
    paint(cyl(0.0155, 0.0175, 0.30), ROPE, 0.2).translate(0, -0.045, 0),
    paint(at(new THREE.SphereGeometry(0.026, 8, 6), 0, -0.205, 0), DARK),
  ],
  axe: () => {
    const s = new THREE.Shape();
    s.moveTo(0.012, -0.045); s.quadraticCurveTo(0.1, -0.06, 0.19, -0.16); s.quadraticCurveTo(0.245, 0, 0.19, 0.16);
    s.quadraticCurveTo(0.1, 0.06, 0.012, 0.045);
    const head = new THREE.ExtrudeGeometry(s, { depth: 0.022, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 1, curveSegments: 6 }).translate(0, 0.72, -0.011);
    return [
      paint(cyl(0.016, 0.018, 1.25), DARK).translate(0, 0.27, 0),
      paint(head, WOOD),
      paint(at(new THREE.BoxGeometry(0.075, 0.11, 0.06), -0.01, 0.72, 0), WOOD),
      paint(cyl(0.022, 0.022, 0.05), ROPE, 0.25).translate(0, 0.64, 0),
      paint(cyl(0.022, 0.022, 0.05), ROPE, 0.25).translate(0, 0.8, 0),
    ];
  },
  hammer: () => [
    paint(cyl(0.017, 0.019, 1.2), DARK).translate(0, 0.25, 0),
    paint(cyl(0.085, 0.085, 0.27, 12).rotateZ(Math.PI / 2).translate(0, 0.76, 0), WOOD),
    paint(cyl(0.091, 0.091, 0.022, 12).rotateZ(Math.PI / 2).translate(0.1, 0.76, 0), ROPE, 0.25),
    paint(cyl(0.091, 0.091, 0.022, 12).rotateZ(Math.PI / 2).translate(-0.1, 0.76, 0), ROPE, 0.25),
  ],
};
const LEATHER = new THREE.Color('#5a3a20'), STITCH = new THREE.Color('#8d6a42');
const sheaths = {
  // A plain leather scabbard for the sword, two loops for shafts
  longsword: () => [
    paint(at(new THREE.BoxGeometry(0.068, 0.85, 0.03), 0, 0.575, 0), LEATHER, 0.08), paint(at(new THREE.BoxGeometry(0.076, 0.05, 0.037), 0, 0.17, 0), STITCH, 0.1),
    paint(at(new THREE.BoxGeometry(0.076, 0.03, 0.037), 0, 0.45, 0), STITCH, 0.1), paint(at(new THREE.BoxGeometry(0.076, 0.03, 0.037), 0, 0.75, 0), STITCH, 0.1),
    paint(at(new THREE.BoxGeometry(0.074, 0.06, 0.036), 0, 0.98, 0), STITCH, 0.1), paint(at(new THREE.ConeGeometry(0.052, 0.06, 4).rotateY(Math.PI / 4).scale(1, 1, 0.48), 0, 1.04, 0), STITCH, 0.1),
  ],
  axe: () => [0.1, 0.42].map((y) => paint(new THREE.TorusGeometry(0.03, 0.009, 6, 12).rotateX(Math.PI / 2).translate(0, y, 0), LEATHER, 0.1)),
};
sheaths.hammer = sheaths.axe;
export function buildSheath(kind) { cache['sheath_' + kind] ??= mergeGeometries(sheaths[kind]()); const m = new THREE.Mesh(cache['sheath_' + kind], material); m.name = 'sheath'; m.layers.enable(2); return m; }
const cache = {};
const material = new THREE.MeshLambertMaterial({ vertexColors: true });

/** Attacks in order. The last one always ends with a turn. */
export const COMBO = { longsword: ['sword1', 'sword2', 'thrust', 'sword3', 'sword4'], axe: ['axe1', 'axe2', 'axe_chop', 'axe3'], hammer: ['hammer1', 'hammer2', 'hammer3'] };
export const WEAPONS = {
  longsword: { name: 'Wooden longsword', reach: 2.3, damage: 10, tip: 0.98, second: -0.105, pace: 1.22, paralyze: 2, stagger: 4 },
  axe: { name: 'Wooden great axe', reach: 2.5, damage: 13, tip: 0.85, second: -0.25, pace: 1.04, paralyze: 3, stagger: 8 },
  hammer: { name: 'Wooden great hammer', reach: 2.4, damage: 15, tip: 0.85, second: -0.25, pace: 0.94, paralyze: 6, stagger: 14 },
};

export function buildWeapon(kind) {
  cache[kind] ??= mergeGeometries(recipes[kind]()).rotateY(-Math.PI / 2); // the edge, or the face of the hammer, points along the knuckles
  const m = new THREE.Mesh(cache[kind], material);
  m.name = 'weapon'; m.layers.enable(2);
  return m;
}
