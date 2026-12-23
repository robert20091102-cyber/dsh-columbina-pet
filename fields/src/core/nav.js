import { circleFree, sweepFree } from './geom.js';

const CELL = 0.5;
const DIRS = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.4142], [1, -1, 1.4142], [-1, 1, 1.4142], [-1, -1, 1.4142]];

/** 依角色半徑建立的可走格。地形改變時整份重建。 */
export class Nav {
  constructor(size, solids, r) {
    this.size = size; this.solids = solids; this.r = r;
    this.nx = Math.floor(size[0] / CELL) + 1;
    this.nz = Math.floor(size[1] / CELL) + 1;
    this.free = new Uint8Array(this.nx * this.nz);
    for (let j = 0; j < this.nz; j++) for (let i = 0; i < this.nx; i++)
      this.free[j * this.nx + i] = circleFree(solids, size, i * CELL, j * CELL, r + 0.04) ? 1 : 0;
  }
  at(c) { return { x: (c % this.nx) * CELL, z: Math.floor(c / this.nx) * CELL }; }
  isFree(x, z) { return circleFree(this.solids, this.size, x, z, this.r); }

  cell(p) {
    const ci = Math.round(p.x / CELL), cj = Math.round(p.z / CELL);
    let best = -1, bd = 1e9;
    for (let ring = 0; ring < 14; ring++) {
      for (let j = cj - ring; j <= cj + ring; j++) for (let i = ci - ring; i <= ci + ring; i++) {
        if (Math.max(Math.abs(i - ci), Math.abs(j - cj)) !== ring) continue;
        if (i < 0 || j < 0 || i >= this.nx || j >= this.nz) continue;
        const c = j * this.nx + i;
        if (!this.free[c]) continue;
        const d = Math.hypot(i * CELL - p.x, j * CELL - p.z);
        if (d < bd) { bd = d; best = c; }
      }
      if (best >= 0 && bd <= ring * CELL) break;
    }
    return best;
  }

  /** 從 from 展開的距離場；extra(x,z) 為額外代價（避開玩家、避開隊友已占的路）。stop 給定時提早結束。 */
  flood(from, extra, stop = -1) {
    const n = this.nx * this.nz, d = new Float32Array(n).fill(Infinity), par = new Int32Array(n).fill(-1);
    const start = this.cell(from);
    const f = { nav: this, d, par, start, from };
    if (start < 0) return f;
    const heapC = [start], heapK = [0]; d[start] = 0;
    const goal = stop >= 0 ? this.at(stop) : null;
    const h = (c) => (goal ? Math.hypot((c % this.nx) * CELL - goal.x, Math.floor(c / this.nx) * CELL - goal.z) : 0);
    const push = (c, k) => {
      let i = heapC.length; heapC.push(c); heapK.push(k);
      while (i) { const p = (i - 1) >> 1; if (heapK[p] <= k) break; heapC[i] = heapC[p]; heapK[i] = heapK[p]; i = p; }
      heapC[i] = c; heapK[i] = k;
    };
    const done = new Uint8Array(n);
    while (heapC.length) {
      const c = heapC[0], lc = heapC.pop(), lk = heapK.pop();
      if (heapC.length) {
        let i = 0; const m = heapC.length;
        for (;;) {
          let k = i * 2 + 1; if (k >= m) break;
          if (k + 1 < m && heapK[k + 1] < heapK[k]) k++;
          if (heapK[k] >= lk) break;
          heapC[i] = heapC[k]; heapK[i] = heapK[k]; i = k;
        }
        heapC[i] = lc; heapK[i] = lk;
      }
      if (done[c]) continue; done[c] = 1;
      if (c === stop) break;
      const i = c % this.nx, j = (c / this.nx) | 0;
      for (const [dx, dz, w] of DIRS) {
        const a = i + dx, b = j + dz;
        if (a < 0 || b < 0 || a >= this.nx || b >= this.nz) continue;
        const e = b * this.nx + a;
        if (!this.free[e] || done[e]) continue;
        if (dx && dz && (!this.free[j * this.nx + a] || !this.free[b * this.nx + i])) continue;
        const nd = d[c] + w * CELL * (1 + (extra ? extra(a * CELL, b * CELL) : 0));
        if (nd < d[e]) { d[e] = nd; par[e] = c; push(e, nd + h(e)); }
      }
    }
    return f;
  }
  cost(f, p) { const c = this.cell(p); return c < 0 ? Infinity : f.d[c]; }

  trace(f, to, straight = true) {
    const end = this.cell(to);
    if (end < 0 || f.start < 0 || f.d[end] === Infinity) return null;
    const cells = [];
    for (let c = end; c >= 0; c = f.par[c]) cells.push(this.at(c));
    cells.reverse();
    if (this.isFree(to.x, to.z)) cells.push({ x: to.x, z: to.z });
    if (!straight) return cells;
    const out = []; let cur = f.from, i = 0;
    while (i < cells.length) {
      let k = Math.min(cells.length - 1, i + 40);
      while (k > i && !sweepFree(this.solids, cur, cells[k], this.r)) k--;
      out.push(cells[k]); cur = cells[k]; i = k + 1;
    }
    return out;
  }
  path(from, to, extra) {
    if (!extra && this.isFree(to.x, to.z) && sweepFree(this.solids, from, to, this.r)) return [{ x: to.x, z: to.z }];
    const end = this.cell(to);
    if (end < 0) return null;
    // 有額外代價時不拉直，避免把繞路又拉回直線
    return this.trace(this.flood(from, extra, end), to, !extra);
  }
}
export const pathLength = (from, path) => {
  let l = 0, p = from;
  for (const q of path) { l += Math.hypot(q.x - p.x, q.z - p.z); p = q; }
  return l;
};
