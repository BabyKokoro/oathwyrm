/** Path finding on a half-metre grid. People prefer the paved path and walk around walls and props. */
export class Nav {
  constructor(zone) {
    const { bounds: [x0, x1, z0, z1] } = zone.info;
    this.x0 = x0; this.z0 = z0; this.s = 0.5;
    this.w = Math.round((x1 - x0) / this.s) + 1; this.h = Math.round((z1 - z0) / this.s) + 1;
    this.cost = new Float32Array(this.w * this.h).fill(2.6);
    for (let i = 0; i < this.cost.length; i++) this.cost[i] = 2.6 - 1.6 * Math.min(1, zone.pavedAt(x0 + (i % this.w) * this.s, z0 + Math.floor(i / this.w) * this.s) * 1.6);
    const q = { x: 0, z: 0 };
    for (let i = 0; i < this.cost.length; i++) {
      q.x = x0 + (i % this.w) * this.s; q.z = z0 + Math.floor(i / this.w) * this.s;
      const x = q.x, z = q.z;
      if (zone.collide(q, 0.42) || q.x !== x || q.z !== z) this.cost[i] = 0; // a wall, a prop, or the edge of the map
    }
    this.g = new Float32Array(this.cost.length); this.from = new Int32Array(this.cost.length);
  }
  cell(x, z) {
    const i = Math.max(0, Math.min(this.w - 1, Math.round((x - this.x0) / this.s))), j = Math.max(0, Math.min(this.h - 1, Math.round((z - this.z0) / this.s)));
    return j * this.w + i;
  }
  open(x, z) { return this.cost[this.cell(x, z)] > 0; }
  nearestOpen(k) {
    if (this.cost[k] > 0) return k;
    const x = k % this.w, y = Math.floor(k / this.w);
    for (let r = 1; r < 9; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) {
      if (Math.max(Math.abs(i), Math.abs(j)) !== r || x + i < 0 || y + j < 0 || x + i >= this.w || y + j >= this.h) continue;
      const n = (y + j) * this.w + x + i; if (this.cost[n] > 0) return n;
    }
    return k;
  }
  /** The way to one goal from everywhere, worked out once. Used by the arrow at the player's feet. */
  field(x, z) {
    const { w, h, cost } = this, goal = this.nearestOpen(this.cell(x, z)), next = new Int32Array(cost.length).fill(-1), g = new Float32Array(cost.length).fill(Infinity), rings = [[goal]]; g[goal] = 0; next[goal] = goal;
    for (let r = 0; r < rings.length; r++) for (const k of rings[r] ?? []) {
      if (Math.floor(g[k] * 2) < r) continue; const a = k % w, b = Math.floor(k / w);
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
        if ((!i && !j) || a + i < 0 || b + j < 0 || a + i >= w || b + j >= h) continue; const n = k + j * w + i; if (!cost[n] || (i && j && (!cost[k + i] || !cost[k + j * w]))) continue;
        const v = Math.fround(g[k] + cost[n] * (i && j ? 1.414 : 1)); if (v < g[n]) { g[n] = v; next[n] = k; (rings[Math.floor(v * 2)] ??= []).push(n); }
      }
    }
    return { x, z, next };
  }
  /** Follow a field: a point a few steps ahead, and the metres left. */
  ahead(field, x, z, reach = 2.4) {
    let k = this.nearestOpen(this.cell(x, z)), d = 0, to = null; const s = this.s, at = (c) => ({ x: this.x0 + (c % this.w) * s, z: this.z0 + Math.floor(c / this.w) * s });
    for (let i = 0; i < 1200 && field.next[k] >= 0 && field.next[k] !== k; i++) { const n = field.next[k]; d += (Math.abs(n - k) === 1 || Math.abs(n - k) === this.w ? 1 : 1.414) * s; k = n; if (!to && d >= reach) to = at(k); }
    return { to: to ?? { x: field.x, z: field.z }, metres: d };
  }
  /** Returns a list of {x, z} points, or null when there is no way. */
  path(ax, az, bx, bz) {
    const { w, h, cost, g, from } = this, start = this.nearestOpen(this.cell(ax, az)), goal = this.nearestOpen(this.cell(bx, bz));
    g.fill(Infinity); from.fill(-1); g[start] = 0;
    const gx = goal % w, gy = Math.floor(goal / w), heap = [[0, start]];
    const push = (e) => { let i = heap.push(e) - 1; while (i && heap[(i - 1) >> 1][0] > heap[i][0]) { const u = (i - 1) >> 1; [heap[u], heap[i]] = [heap[i], heap[u]]; i = u; } };
    const pop = () => {
      const top = heap[0], last = heap.pop();
      if (heap.length) { heap[0] = last; let i = 0; for (;;) { let m = i; const l = i * 2 + 1; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (l + 1 < heap.length && heap[l + 1][0] < heap[m][0]) m = l + 1; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } }
      return top[1];
    };
    const done = new Uint8Array(cost.length);
    while (heap.length) {
      const k = pop(); if (done[k]) continue; done[k] = 1; if (k === goal) break;
      const x = k % w, y = Math.floor(k / w);
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
        if ((!i && !j) || x + i < 0 || y + j < 0 || x + i >= w || y + j >= h) continue;
        const n = k + j * w + i; if (!cost[n] || done[n]) continue;
        if (i && j && (!cost[k + i] || !cost[k + j * w])) continue;
        const v = g[k] + cost[n] * (i && j ? 1.414 : 1);
        if (v < g[n]) { g[n] = v; from[n] = k; push([v + Math.hypot(x + i - gx, y + j - gy), n]); }
      }
    }
    if (goal !== start && from[goal] < 0) return null;
    const pts = []; for (let k = goal; k >= 0; k = from[k]) pts.unshift({ x: this.x0 + (k % w) * this.s, z: this.z0 + Math.floor(k / w) * this.s });
    const out = []; let i = 0;
    while (i < pts.length - 1) { let j = Math.min(pts.length - 1, i + 14); while (j > i + 1 && !this.clear(pts[i], pts[j])) j--; out.push(pts[j]); i = j; }
    return out;
  }
  clear(a, b) {
    const d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(d / 0.25); let paved = this.cost[this.cell(a.x, a.z)];
    for (let i = 1; i <= n; i++) { const c = this.cost[this.cell(a.x + (b.x - a.x) * i / n, a.z + (b.z - a.z) * i / n)]; if (!c || c > paved + 0.7) return false; paved = Math.max(paved, c); }
    return true;
  }
}
