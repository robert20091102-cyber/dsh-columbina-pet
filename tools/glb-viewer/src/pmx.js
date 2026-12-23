// MMD 角色（PMX、PMD）轉成 GLB。只搬資料，不依賴瀏覽器；貼圖由呼叫端解碼後傳進來。
import { Document, WebIO } from '@gltf-transform/core';
import { Parser } from 'mmd-parser/build/mmdparser.module.js';
const SCALE = 0.08; // MMD 一單位約 8 公分
const own = (u) => u.buffer.slice(u.byteOffset, u.byteOffset + u.byteLength);
export const readMmd = (bytes, isPmd) => (isPmd ? new Parser().parsePmd(own(bytes), true) : new Parser().parsePmx(own(bytes), true));
const firstTex = (s) => (s || '').split('*').find((x) => x && !/\.(sph|spa)$/i.test(x)) || null;
/** 每個材質用的底色貼圖檔名，沒有就是 null。 */
export const texturesOf = (d) => d.materials.map((m) => (d.metadata.format === 'pmd' ? firstTex(m.fileName) : d.textures[m.textureIndex] || null));

/** 把群組表情攤平成頂點位移，回傳 [{ name, map: 頂點編號 → [x, y, z] }]。材質、骨骼、UV 表情 GLB 存不了，略過。 */
function morphsOf(d) {
  const pmd = d.metadata.format === 'pmd', base = pmd ? d.morphs.find((m) => m.type === 0) : null, out = [];
  const collect = (m, k, map, depth) => {
    if (pmd ? m !== base : m.type === 1) for (const e of m.elements) { const i = pmd ? base.elements[e.index].index : e.index, p = map.get(i) || [0, 0, 0]; for (let c = 0; c < 3; c++) p[c] += e.position[c] * k; map.set(i, p); }
    else if (!pmd && m.type === 0 && depth < 4) for (const e of m.elements) if (d.morphs[e.index]) collect(d.morphs[e.index], k * e.ratio, map, depth + 1);
  };
  for (const m of d.morphs) { const map = new Map(); collect(m, 1, map, 0); if (map.size) out.push({ name: m.name || `表情 ${out.length + 1}`, map }); } return out;
}

/** images：貼圖檔名 → { bytes, mime, alphaAt(u, v) }，找不到的不要放。 */
export async function mmdToGlb(d, images = new Map()) {
  const doc = new Document(), buf = doc.createBuffer(), scene = doc.createScene(d.metadata.modelName || 'MMD'), acc = (type, arr) => doc.createAccessor().setType(type).setArray(arr).setBuffer(buf);
  doc.getRoot().getAsset().generator = 'GLB 檢視器（由 MMD 轉換）';
  const S = (v) => v * SCALE, rig = doc.createNode(d.metadata.modelName || 'MMD'), bones = d.bones.map((b) => doc.createNode(b.name)); scene.addChild(rig);
  // 骨頭：檔案存的是絕對位置，換成相對父骨頭。父子互相指向的壞資料直接接到根
  const parent = d.bones.map((b, i) => { let p = b.parentIndex, n = 0; if (!(p >= 0 && p < bones.length)) return -1; for (let q = p; q >= 0 && q < bones.length && n <= bones.length; q = d.bones[q].parentIndex, n++) if (q === i) return -1; return p; });
  d.bones.forEach((b, i) => { const p = parent[i], o = p >= 0 ? d.bones[p].position : [0, 0, 0]; bones[i].setTranslation(b.position.map((v, c) => S(v - o[c]))); (p >= 0 ? bones[p] : rig).addChild(bones[i]); });
  const ibm = new Float32Array(bones.length * 16); d.bones.forEach((b, i) => { ibm.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -S(b.position[0]), -S(b.position[1]), -S(b.position[2]), 1], i * 16); });
  let skin = null; if (bones.length) { skin = doc.createSkin(d.metadata.modelName || 'MMD').setInverseBindMatrices(acc('MAT4', ibm)); for (const b of bones) skin.addJoint(b); }
  const names = texturesOf(d), tex = new Map(), morphs = morphsOf(d), V = d.vertices, dbl = d.metadata.format === 'pmx'; let at = 0;
  for (const [mi, m] of d.materials.entries()) {
    const faces = d.faces.slice(at, at + m.faceCount); at += m.faceCount; if (!faces.length) continue;
    // 每個材質自成一個網格，只留自己的頂點和影響得到的表情，不然表情多的模型會吃掉幾百 MB
    const map = new Map(), list = [], idx = new Uint32Array(faces.length * 3); faces.forEach((f, k) => f.indices.forEach((v, c) => { let n = map.get(v); if (n == null) { n = list.length; map.set(v, n); list.push(v); } idx[k * 3 + c] = n; }));
    const N = list.length, pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), uv = new Float32Array(N * 2), jo = new Uint16Array(N * 4), we = new Float32Array(N * 4);
    list.forEach((v, i) => {
      const q = V[v]; for (let c = 0; c < 3; c++) pos[i * 3 + c] = S(q.position[c]); const l = Math.hypot(...q.normal); nor.set(l > 1e-6 ? q.normal.map((x) => x / l) : [0, 1, 0], i * 3); uv.set(q.uv, i * 2);
      let sum = 0; q.skinIndices.forEach((j, c) => { const w = Math.max(0, q.skinWeights[c] || 0); if (j >= 0 && j < bones.length && w > 0) { jo[i * 4 + c] = j; we[i * 4 + c] = w; sum += w; } }); if (sum > 0) for (let c = 0; c < 4; c++) we[i * 4 + c] /= sum; else we[i * 4] = 1;
    });
    const name = m.name || `材質 ${mi + 1}`, img = names[mi] && images.get(names[mi]), mat = doc.createMaterial(name).setRoughnessFactor(0.9).setMetallicFactor(0).setDoubleSided(dbl ? !!(m.flag & 1) : m.diffuse[3] < 1);
    // 有貼圖時 MMD 的漫射色多半壓暗過，再配環境色補回來；這裡取兩者相加當底色
    const lin = (x) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4), rgb = [0, 1, 2].map((c) => lin(Math.min(1, img ? m.diffuse[c] + m.ambient[c] : m.diffuse[c]))), a = m.diffuse[3];
    mat.setBaseColorFactor([...rgb, a]).setExtras({ mmd: true });
    if (img) { if (!tex.has(img)) tex.set(img, doc.createTexture(names[mi].split(/[\\/]/).pop()).setImage(img.bytes).setMimeType(img.mime)); mat.setBaseColorTexture(tex.get(img)); }
    let part = 0, cut = 0; if (img?.alphaAt) for (let i = 0; i < N; i++) { const x = img.alphaAt(uv[i * 2], uv[i * 2 + 1]); if (x < 0.08) cut++; else if (x < 0.92) part++; }
    if (a < 0.99 || part > N * 0.03) mat.setAlphaMode('BLEND'); else if (cut + part > 0) mat.setAlphaMode('MASK').setAlphaCutoff(0.5);
    const prim = doc.createPrimitive().setMaterial(mat).setIndices(acc('SCALAR', N < 65535 ? Uint16Array.from(idx) : idx)).setAttribute('POSITION', acc('VEC3', pos)).setAttribute('NORMAL', acc('VEC3', nor)).setAttribute('TEXCOORD_0', acc('VEC2', uv)), mesh = doc.createMesh(name).addPrimitive(prim), targets = [];
    if (skin) prim.setAttribute('JOINTS_0', acc('VEC4', jo)).setAttribute('WEIGHTS_0', acc('VEC4', we));
    for (const { name: mn, map: mm } of morphs) { let hit = false; const t = new Float32Array(N * 3); for (const [v, p] of mm) { const n = map.get(v); if (n != null) { t.set(p.map(S), n * 3); hit = true; } } if (hit) { prim.addTarget(doc.createPrimitiveTarget(mn).setAttribute('POSITION', acc('VEC3', t).setSparse(true))); targets.push(mn); } }
    if (targets.length) mesh.setExtras({ targetNames: targets }).setWeights(targets.map(() => 0));
    const node = doc.createNode(name).setMesh(mesh); if (skin) node.setSkin(skin); rig.addChild(node);
  }
  return new WebIO().writeBinary(doc);
}
