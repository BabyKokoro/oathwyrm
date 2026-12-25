// Makes coarser versions of the characters for people further away: node tools/make-lods.mjs
// Only new triangle lists are stored. The vertices stay shared with the full model.
import { MeshoptSimplifier } from 'meshoptimizer'; import { readFileSync, writeFileSync } from 'node:fs';
await MeshoptSimplifier.ready;
const dir = new URL('../public/assets/', import.meta.url).pathname;
for (const key of ['m', 'f']) {
  const b = readFileSync(`${dir}char_${key}.glb`), n = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), out = [], parts = {}; let at = 0;
  const read = (i) => { const a = g.accessors[i], v = g.bufferViews[a.bufferView], size = { SCALAR: 1, VEC3: 3 }[a.type], T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[a.componentType], o = (v.byteOffset ?? 0) + (a.byteOffset ?? 0); if (v.byteStride && v.byteStride !== size * T.BYTES_PER_ELEMENT) throw new Error('interleaved data is not supported'); return new T(bin.buffer.slice(bin.byteOffset + o, bin.byteOffset + o + a.count * size * T.BYTES_PER_ELEMENT)); };
  for (const node of g.nodes) {
    if (node.mesh === undefined || node.name.startsWith('hair')) continue; const p = g.meshes[node.mesh].primitives[0], xyz = read(p.attributes.POSITION), index = new Uint32Array(read(p.indices));
    parts[node.name] = [[0.24, 0.03], [0.1, 0.08]].map(([keep, error]) => { const [low] = MeshoptSimplifier.simplify(index, xyz, 3, Math.floor(index.length / 3 * keep) * 3, error, ['Permissive']); out.push(new Uint16Array(low)); const r = [at, low.length]; at += low.length; return r; });
  }
  const all = new Uint16Array(at); let o = 0; for (const a of out) { all.set(a, o); o += a.length; } writeFileSync(`${dir}lod_${key}.bin`, all); writeFileSync(`${dir}lod_${key}.json`, JSON.stringify(parts)); console.log(key, JSON.stringify(parts));
}
