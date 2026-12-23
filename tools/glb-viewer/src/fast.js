// 大檔案加速：零件合併（減少繪製次數）、移動時的減面替身、點選用的 BVH、骨架模型的姿勢快取。
import * as THREE from 'three';
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh';
import workerJs from 'worker:./heavy.worker.js';
const triCount = (g) => (g.index?.count ?? g.attributes.position?.count ?? 0) / 3, pause = () => new Promise((r) => setTimeout(r, 0));
/** 屬性轉成一般的 Float32Array，一律複製一份，可以交給背景執行緒。 */
function floats(a) { if (a.array instanceof Float32Array && !a.isInterleavedBufferAttribute) return a.array.slice(0, a.count * a.itemSize); const n = a.itemSize, o = new Float32Array(a.count * n); for (let i = 0; i < a.count; i++) for (let c = 0; c < n; c++) o[i * n + c] = a.getComponent(i, c); return o; }
const indices = (g) => { if (g.index) return Uint32Array.from(g.index.array); const o = new Uint32Array(g.attributes.position.count); for (let i = 0; i < o.length; i++) o[i] = i; return o; };

/** 減面時要一起顧到的屬性：貼圖座標最嚴格，再來是頂點色與法線。沒有就補一欄 0。 */
function extras(g) {
  const list = [['uv', 2, 1], ['uv1', 2, 0.3], ['color', 3, 0.02], ['normal', 3, 0.015]].filter(([k]) => g.attributes[k]), stride = list.reduce((s, l) => s + l[1], 0) || 1, n = g.attributes.position.count, attr = new Float32Array(n * stride), weights = []; let at = 0;
  for (const [k, size, w] of list) { const a = g.attributes[k], raw = a.array instanceof Float32Array && !a.isInterleavedBufferAttribute, A = a.array, q = a.itemSize; for (let c = 0; c < size; c++) weights.push(w); for (let i = 0; i < n; i++) for (let c = 0; c < size; c++) attr[i * stride + at + c] = raw ? A[i * q + c] : a.getComponent(i, c); at += size; } if (!weights.length) weights.push(0); return { attr, stride, weights };
}
/** 替身最多可以偏離原本多少，以整個模型的大小為 1。衣服常常疊好幾層，太大裡層會穿出來。 */
const DRIFT = [0.0002, 0.0005];
/** 網格都交給同一個背景執行緒，一次一個，避免同時佔用太多記憶體。 */
export class Prep {
  constructor(done) { this.q = []; this.done = done; this.lod = new WeakMap(); this.seen = new WeakSet(); this.gone = new WeakSet(); this.id = 0; }
  get busy() { return this.q.length > 0; }
  /** budget：移動時整個場景希望壓到的面數。size：整個模型的大小。scale(m)：網格座標到畫面座標的倍率。 */
  plan(meshes, budget, size = 1, scale = () => 1) {
    const uses = new Map(); let total = 0; for (const m of meshes) { const g = m.geometry, n = triCount(g); if (!uses.has(g)) uses.set(g, { n, skin: false, k: 0 }); uses.get(g).k = Math.max(uses.get(g).k, scale(m)); if (m.isSkinnedMesh) uses.get(g).skin = true; total += n * (m.isInstancedMesh ? m.count : 1); } const ratio = Math.min(0.5, budget / total);
    for (const [g, u] of uses) { if (this.seen.has(g) || g.drawRange.count !== Infinity) continue; const target = total > budget && u.n > 8000 ? Math.max(400, Math.round(u.n * ratio)) : 0, bvh = !u.skin && u.n > 15000 && !g.userData.merged; if (!target && !bvh) continue; this.seen.add(g); this.q.push({ g, target, bvh, drift: size / (u.k || 1) }); } this.q.sort((a, b) => !!b.target - !!a.target); this.next();
  }
  next() {
    const j = this.q[0]; if (!j || j.id) return; j.id = ++this.id; const g = j.g; if (this.gone.has(g)) { this.q.shift(); return this.next(); }
    try { this.w ??= this.start(); const pos = floats(g.attributes.position), idx = indices(g), x = j.target ? extras(g) : {}; if (!g.boundingBox) g.computeBoundingBox(); const s = g.boundingBox.getSize(new THREE.Vector3()); j.ext = Math.max(s.x, s.y, s.z) || 1;
      const eps = DRIFT.map((d) => Math.min(0.004, (d * j.drift) / j.ext)); this.w.postMessage({ id: j.id, pos, idx, ...x, target: j.target, eps, bvh: j.bvh }, [pos.buffer, idx.buffer, ...(x.attr ? [x.attr.buffer] : [])]); } catch { this.q = []; this.done(false); }
  }
  start() { const u = URL.createObjectURL(new Blob([workerJs])), w = new Worker(u); w.onmessage = (e) => this.take(e.data); w.onerror = () => { this.q = []; this.done(false); }; return w; }
  take(r) {
    const j = this.q.shift(), g = j?.g; if (j && !this.gone.has(g)) {
      if (r.lod?.length) { if (!g.boundingSphere) g.computeBoundingSphere(); const n = g.attributes.position.count; this.lod.set(g, r.lod.map(({ idx, err }) => { const l = new THREE.BufferGeometry(); Object.assign(l.attributes, g.attributes); l.morphAttributes = g.morphAttributes; l.morphTargetsRelative = g.morphTargetsRelative; l.setIndex(new THREE.BufferAttribute(n < 65535 ? Uint16Array.from(idx) : idx, 1)); l.boundingSphere = g.boundingSphere; l.boundingBox = g.boundingBox; return { g: l, err: err * j.ext }; })); }
      if (r.bvh) g.boundsTree = MeshBVH.deserialize(r.bvh, g, { setIndex: false });
    } this.done(!!r.lod?.length); this.next();
  }
  /** 挑最省的替身，但偏移在畫面上不能超過 limit（網格座標的長度）。靠近看時沒有合格的，就用原本的網格。 */
  pick(g, limit) { const l = this.lod.get(g); if (l) for (let i = l.length - 1; i >= 0; i--) if (l[i].err <= limit) return l[i].g; return null; }
  /** 網格不用了。替身和原本的網格共用頂點，所以只清索引。 */
  drop(g) { this.gone.add(g); g.boundsTree = null; for (const { g: l } of this.lod.get(g) || []) { l.attributes = {}; l.dispose(); } this.lod.delete(g); }
}

/** 骨架或表情變形後的頂點，姿勢沒變就重複使用。點選與外框都靠它。 */
export class Poses {
  constructor() { this.ver = 0; this.map = new WeakMap(); }
  get(o) {
    let p = this.map.get(o); if (p?.ver === this.ver) return p; o.skeleton?.update(); const a = o.geometry.attributes.position, n = a.count, pos = p?.pos.length === n * 3 ? p.pos : new Float32Array(n * 3), box = new THREE.Box3(), v = new THREE.Vector3();
    for (let i = 0; i < n; i++) { o.getVertexPosition(i, v); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; box.expandByPoint(v); } p = { ver: this.ver, pos, box }; this.map.set(o, p); return p;
  }
  /** 上次算好的外框，姿勢稍微變了也照用，不重算。 */
  box(o) { return this.map.get(o)?.box || o.geometry.boundingBox; }
  /** 光線和變形後的網格相交，回傳最近（或全部）的交點。 */
  cast(ray, o, all, out) {
    const p = this.get(o), inv = new THREE.Matrix4().copy(o.matrixWorld).invert(), r = ray.ray.clone().applyMatrix4(inv); if (!r.intersectsBox(p.box)) return; const P = p.pos, I = o.geometry.index?.array, n = I ? I.length : P.length / 3, [ox, oy, oz] = r.origin.toArray(), [dx, dy, dz] = r.direction.toArray(), side = o.material.side, hits = []; let best = Infinity;
    for (let k = 0; k + 2 < n; k += 3) {
      const a = I ? I[k] : k, b = I ? I[k + 1] : k + 1, c = I ? I[k + 2] : k + 2, A = a * 3, B = b * 3, C = c * 3, ax = P[A], ay = P[A + 1], az = P[A + 2], ex = P[B] - ax, ey = P[B + 1] - ay, ez = P[B + 2] - az, fx = P[C] - ax, fy = P[C + 1] - ay, fz = P[C + 2] - az, px = dy * fz - dz * fy, py = dz * fx - dx * fz, pz = dx * fy - dy * fx, det = ex * px + ey * py + ez * pz;
      if (side === THREE.FrontSide ? det < 1e-14 : side === THREE.BackSide ? det > -1e-14 : Math.abs(det) < 1e-14) continue; const f = 1 / det, tx = ox - ax, ty = oy - ay, tz = oz - az, u = (tx * px + ty * py + tz * pz) * f; if (u < 0 || u > 1) continue; const qx = ty * ez - tz * ey, qy = tz * ex - tx * ez, qz = tx * ey - ty * ex, w = (dx * qx + dy * qy + dz * qz) * f; if (w < 0 || u + w > 1) continue; const t = (fx * qx + fy * qy + fz * qz) * f; if (t < 0) continue; if (all) hits.push([t, a, b, c]); else if (t < best) { best = t; hits[0] = [t, a, b, c]; }
    }
    for (const [t, a, b, c] of hits) { const point = r.at(t, new THREE.Vector3()).applyMatrix4(o.matrixWorld), distance = point.distanceTo(ray.ray.origin); if (distance >= ray.near && distance <= ray.far) out.push({ object: o, point, distance, face: { a, b, c } }); }
  }
}
/** 光線打到的東西，由近到遠。有 BVH 的網格走快速路徑。 */
export function cast(ray, meshes, poses, all) {
  const out = []; ray.firstHitOnly = !all; for (const o of meshes) { if (o.isSkinnedMesh || o.geometry.morphAttributes.position) poses.cast(ray, o, all, out); else if (o.geometry.boundsTree && !o.isInstancedMesh) acceleratedRaycast.call(o, ray, out); else o.raycast(ray, out); } return out.sort((a, b) => a.distance - b.distance);
}

/** 把材質相同、不會動的小零件合成一個網格來畫。只影響繪製，點選與編輯仍然用原本的物件。 */
export class Batches {
  constructor(shade) { this.g = new THREE.Group(); this.g.visible = false; this.g.matrixAutoUpdate = false; this.shade = shade; this.list = []; this.ver = 0; }
  clear() { this.ver++; for (const b of this.list) { this.drop?.(b.mesh.geometry); b.mesh.geometry.dispose(); } if (this.list.length) { this.list = []; this.g.clear(); this.dress(); } }
  /** moving：會被動作帶動的物件，不能合併。 */
  async build(meshes, moving, maxVerts) {
    this.clear(); const ver = this.ver, groups = new Map(); let saved = 0, verts = 0;
    for (const m of meshes) {
      const g = m.geometry, o = this.shade.original(m), P = g.attributes.position; if (m.isSkinnedMesh || m.isInstancedMesh || !P || P.count > 60000 || Array.isArray(o) || o.transparent || o.transmission > 0 || g.morphAttributes.position || g.drawRange.count !== Infinity || m.layers.mask !== 1 || moving(m)) continue;
      const key = o.uuid + Object.keys(g.attributes).sort().map((k) => { const a = g.attributes[k]; return `|${k}${a.itemSize}${k === 'position' || k === 'normal' || k === 'tangent' ? '' : a.array.constructor.name + a.normalized}`; }).join(''); if (!groups.has(key)) groups.set(key, []); groups.get(key).push(m);
    }
    for (const [k, l] of groups) { if (l.length < 4) groups.delete(k); else saved += l.length - 1; } if (saved < 80) return false; let t = performance.now();
    for (const l of groups.values()) { let part = [], n = 0; const flush = () => { if (part.length > 1) this.merge(part, n); part = []; n = 0; }; for (const m of l) { const c = m.geometry.attributes.position.count; if ((verts += c) > maxVerts) break; if (n + c > 1e6) flush(); part.push(m); n += c; } flush(); if (performance.now() - t > 24) { await pause(); if (ver !== this.ver) return false; t = performance.now(); } }
    this.dress(); return true;
  }
  merge(list, n) {
    const out = new THREE.BufferGeometry(), first = list[0].geometry.attributes, count = list.reduce((s, m) => s + (m.geometry.index?.count ?? m.geometry.attributes.position.count), 0), I = new Uint32Array(count), N = new THREE.Matrix3(), box = new THREE.Box3();
    for (const k in first) {
      const a = first[k], s = a.itemSize, geo = k === 'position' || k === 'normal' || k === 'tangent', T = geo ? Float32Array : a.array.constructor, B = new T(n * s); let at = 0;
      for (const m of list) {
        const q = m.geometry.attributes[k], c = q.count, raw = !q.isInterleavedBufferAttribute, src = q.array, plain = raw && !q.normalized; if (!geo) { if (raw) B.set(src.length === c * s ? src : src.subarray(0, c * s), at); else for (let i = 0; i < c; i++) for (let d = 0; d < s; d++) B[at + i * s + d] = src[(i * q.data.stride) + q.offset + d]; at += c * s; continue; }
        const e = k === 'normal' ? N.getNormalMatrix(m.matrixWorld).elements : m.matrixWorld.elements, w = k === 'normal' ? 3 : 4; for (let i = 0; i < c; i++, at += s) { const x = plain ? src[i * s] : q.getX(i), y = plain ? src[i * s + 1] : q.getY(i), z = plain ? src[i * s + 2] : q.getZ(i); let X = e[0] * x + e[w] * y + e[w * 2] * z, Y = e[1] * x + e[w + 1] * y + e[w * 2 + 1] * z, Z = e[2] * x + e[w + 2] * y + e[w * 2 + 2] * z; if (k === 'position') { X += e[12]; Y += e[13]; Z += e[14]; } else { const l = Math.hypot(X, Y, Z) || 1; X /= l; Y /= l; Z /= l; if (s > 3) B[at + 3] = q.getW(i); } B[at] = X; B[at + 1] = Y; B[at + 2] = Z; }
      } out.setAttribute(k, new THREE.BufferAttribute(B, s, !geo && a.normalized));
    }
    let v = 0, o = 0; for (const m of list) { const g = m.geometry, c = g.attributes.position.count, x = g.index?.array, l = x ? x.length : c, flip = m.matrixWorld.determinant() < 0; for (let i = 0; i < l; i++) { const j = flip ? i - (i % 3) + [0, 2, 1][i % 3] : i; I[o + i] = (x ? x[j] : j) + v; } v += c; o += l; if (!g.boundingBox) g.computeBoundingBox(); box.union(g.boundingBox.clone().applyMatrix4(m.matrixWorld)); }
    out.setIndex(new THREE.BufferAttribute(I, 1)); out.boundingBox = box; out.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); out.userData.merged = true; const mesh = new THREE.Mesh(out); mesh.matrixAutoUpdate = false; this.g.add(mesh); this.list.push({ mesh, of: list, twins: [] });
  }
  /** 顯示模式改變時，合併後的網格也要有自己的線框與描邊。 */
  dress() {
    const inside = new Set(this.list.flatMap((b) => b.of)); for (const [m, t] of this.shade.pairs) t.layers.mask = inside.has(m) ? 0 : 1;
    for (const b of this.list) { for (const t of b.twins) t.removeFromParent(); b.twins = this.shade.extras.filter(([, ok]) => ok(b.of[0])).map(([mat]) => { const t = new THREE.Mesh(b.mesh.geometry, mat); t.matrixAutoUpdate = false; this.g.add(t); return t; }); }
  }
  /** 繪製前後切換。 */
  swap(on) { if (!this.list.length) return; this.g.visible = on; const mask = on ? 0 : 1; for (const b of this.list) { if (on) { const m = b.of[0]; b.mesh.material = m.material; b.mesh.castShadow = m.castShadow; b.mesh.receiveShadow = m.receiveShadow; } for (const m of b.of) m.layers.mask = mask; } }
}
