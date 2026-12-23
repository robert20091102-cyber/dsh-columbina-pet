// 平面幾何：矩形一律為 [西北角 x, z, 寬, 深]，y 向上，單位公尺。
export const WALL_H = 3.2;
export const LOW_H = 0.95;

export const solid = (r, h, kind) => ({ x: r[0], z: r[1], w: r[2], d: r[3], h, kind });
export const dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

/** 圓心到矩形的最近距離（在內部為 0）。 */
export function rectDist(s, x, z) {
  const dx = Math.max(s.x - x, 0, x - s.x - s.w);
  const dz = Math.max(s.z - z, 0, z - s.z - s.d);
  return Math.hypot(dx, dz);
}

export function circleFree(solids, size, x, z, r) {
  if (x < r || z < r || x > size[0] - r || z > size[1] - r) return false;
  for (const s of solids) if (rectDist(s, x, z) < r - 1e-6) return false;
  return true;
}

/** 把圓推出所有實體與場地邊界。回傳是否碰到東西。 */
export function resolveCircle(solids, size, p, r) {
  let hit = false;
  for (let pass = 0; pass < 3; pass++) {
    let moved = false;
    for (const s of solids) {
      const cx = clamp(p.x, s.x, s.x + s.w), cz = clamp(p.z, s.z, s.z + s.d);
      const dx = p.x - cx, dz = p.z - cz, d = Math.hypot(dx, dz);
      if (d >= r) continue;
      moved = hit = true;
      if (d > 1e-6) {
        p.x = cx + (dx / d) * r; p.z = cz + (dz / d) * r;
      } else {
        const out = [p.x - s.x, s.x + s.w - p.x, p.z - s.z, s.z + s.d - p.z];
        const i = out.indexOf(Math.min(...out));
        if (i === 0) p.x = s.x - r; else if (i === 1) p.x = s.x + s.w + r;
        else if (i === 2) p.z = s.z - r; else p.z = s.z + s.d + r;
      }
    }
    const bx = clamp(p.x, r, size[0] - r), bz = clamp(p.z, r, size[1] - r);
    if (bx !== p.x || bz !== p.z) { hit = true; p.x = bx; p.z = bz; }
    if (!moved) break;
  }
  return hit;
}

function slab(o, d, lo, hi, t) {
  if (Math.abs(d) < 1e-9) return o > lo && o < hi;
  let a = (lo - o) / d, b = (hi - o) / d;
  if (a > b) [a, b] = [b, a];
  if (a > t[0]) t[0] = a;
  if (b < t[1]) t[1] = b;
  return t[0] < t[1];
}

/** 視線：兩端含高度，矮掩體只擋低於 0.95 公尺的線。 */
export function lineOfSight(solids, a, b) {
  const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
  for (const s of solids) {
    const t = [0, 1];
    if (slab(a.x, dx, s.x, s.x + s.w, t) && slab(a.z, dz, s.z, s.z + s.d, t) && slab(a.y, dy, 0, s.h, t)) return false;
  }
  return true;
}

function pointSeg(px, pz, a, b) {
  const dx = b.x - a.x, dz = b.z - a.z, l = dx * dx + dz * dz;
  const t = l ? clamp(((px - a.x) * dx + (pz - a.z) * dz) / l, 0, 1) : 0;
  return Math.hypot(px - a.x - dx * t, pz - a.z - dz * t);
}
export const distToSegment = (p, a, b) => pointSeg(p.x, p.z, a, b);

/** 半徑 r 的圓沿線段移動是否完全不碰實體（精確圓掃掠）。 */
export function sweepFree(solids, a, b, r) {
  for (const s of solids) {
    const t = [0, 1];
    if (slab(a.x, b.x - a.x, s.x, s.x + s.w, t) && slab(a.z, b.z - a.z, s.z, s.z + s.d, t)) return false;
    if (rectDist(s, a.x, a.z) < r - 1e-6 || rectDist(s, b.x, b.z) < r - 1e-6) return false;
    for (const [cx, cz] of [[s.x, s.z], [s.x + s.w, s.z], [s.x, s.z + s.d], [s.x + s.w, s.z + s.d]])
      if (pointSeg(cx, cz, a, b) < r - 1e-6) return false;
  }
  return true;
}
