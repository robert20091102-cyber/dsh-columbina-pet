// 測試用：把 GLB 的第一套骨架與網格寫成 PMX 2.0（左手座標、日文名稱、反斜線貼圖路徑），用來驗證讀檔。
import { WebIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
const K = 1 / 0.08;
class W {
  constructor() { this.p = []; }
  b(...v) { this.p.push(Buffer.from(v)); return this; }
  i(v) { const b = Buffer.alloc(4); b.writeInt32LE(v); this.p.push(b); return this; }
  s(v) { const b = Buffer.alloc(2); b.writeInt16LE(v); this.p.push(b); return this; }
  f(...v) { const b = Buffer.alloc(4 * v.length); v.forEach((x, i) => b.writeFloatLE(x, i * 4)); this.p.push(b); return this; }
  t(v) { const b = Buffer.from(v, 'utf16le'); this.i(b.length); this.p.push(b); return this; }
}
/** tex：每個材質的貼圖路徑（可為 null）。morph：是否加一個把頭部往上拉的表情。 */
export async function makePmx(glb, { tex = [], name = '少女', turn = false } = {}) {
  const doc = await new WebIO().registerExtensions(ALL_EXTENSIONS).readBinary(new Uint8Array(glb)), r = doc.getRoot(), skin = r.listSkins()[0], joints = skin?.listJoints() || [], V = [], F = [], M = [], s = turn ? -1 : 1;
  const mul = (m, p) => [0, 1, 2].map((c) => m[c] * p[0] + m[c + 4] * p[1] + m[c + 8] * p[2] + m[c + 12]);
  for (const n of r.listNodes()) { const me = n.getMesh(); if (!me) continue; for (const p of me.listPrimitives()) {
    const A = (k) => p.getAttribute(k), P = A('POSITION'), N = A('NORMAL'), U = A('TEXCOORD_0'), J = A('JOINTS_0'), We = A('WEIGHTS_0'), base = V.length, w = n.getSkin() ? null : n.getWorldMatrix(), idx = p.getIndices().getArray();
    for (let i = 0; i < P.getCount(); i++) { let q = P.getElement(i, []); if (w) q = mul(w, q); const o = N ? N.getElement(i, []) : [0, 1, 0]; V.push({ p: [q[0] * s, q[1], q[2] * s], n: [o[0] * s, o[1], o[2] * s], u: U ? U.getElement(i, []) : [0, 0], j: J && skin ? J.getElement(i, []) : [0, 0, 0, 0], w: J && skin ? We.getElement(i, []) : [1, 0, 0, 0] }); }
    for (let i = 0; i < idx.length; i += 3) F.push(base + idx[i], base + idx[i + 2], base + idx[i + 1]); M.push({ name: p.getMaterial()?.getName() || 'mat', c: p.getMaterial()?.getBaseColorFactor() || [1, 1, 1, 1], n: idx.length });
  } }
  const o = new W(); o.p.push(Buffer.from('PMX ')); o.f(2).b(8, 0, 0, 4, 1, 1, 2, 2, 1).t(name).t('Girl').t('').t(''); o.i(V.length);
  for (const v of V) o.f(v.p[0] * K, v.p[1] * K, -v.p[2] * K, v.n[0], v.n[1], -v.n[2], ...v.u).b(2).s(v.j[0]).s(v.j[1]).s(v.j[2]).s(v.j[3]).f(...v.w).f(1);
  o.i(F.length); for (const i of F) o.i(i); const T = [...new Set(tex.filter(Boolean))]; o.i(T.length); T.forEach((t) => o.t(t)); o.i(M.length);
  const g = (x) => (x <= 0.0031308 ? x * 12.92 : 1.055 * x ** (1 / 2.4) - 0.055);
  M.forEach((m, i) => o.t(`材質${m.name}`).t(m.name).f(...m.c.slice(0, 3).map(g), m.c[3]).f(0, 0, 0).f(5).f(0, 0, 0).b(0).f(0, 0, 0, 1).f(1).b(tex[i] ? T.indexOf(tex[i]) : 255).b(255).b(0).b(1).b(0).t('').i(m.n));
  const B = joints.length ? joints : [null]; o.i(B.length); B.forEach((j) => { const p = j ? j.getWorldTranslation() : [0, 0, 0], par = j ? joints.indexOf(j.getParentNode()) : -1; o.t(j ? `骨${j.getName()}` : 'センター').t('').f(p[0] * s * K, p[1] * K, -p[2] * s * K).s(par).i(0).s(0x001e).f(0, 0, 0); });
  const top = Math.max(...V.map((v) => v.p[1])), hit = V.map((v, i) => [v, i]).filter(([v]) => v.p[1] > top * 0.8); o.i(2); o.t('あ').t('a').b(3).b(1).i(hit.length); for (const [, i] of hit) o.i(i).f(0, 2, 0); o.t('全部').t('all').b(4).b(0).i(1).s(0).f(0.5);
  o.i(0).i(0).i(0); return Buffer.concat(o.p);
}
