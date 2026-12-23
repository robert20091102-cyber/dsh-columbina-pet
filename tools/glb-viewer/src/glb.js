// GLB 檔案層的工具：拆檔、組檔、讀貼圖尺寸、健康檢查。不依賴瀏覽器，可直接用 Node 測試。
const MAGIC = 0x46546c67, JSON_CHUNK = 0x4e4f534a, BIN_CHUNK = 0x004e4942;
const pad4 = (n) => (n + 3) & ~3;
export const toBytes = (b) => (b instanceof Uint8Array ? b : new Uint8Array(b));

export function readGlb(input) {
  const u = toBytes(input), dv = new DataView(u.buffer, u.byteOffset, u.byteLength);
  if (u.length < 20 || dv.getUint32(0, true) !== MAGIC) throw new Error('這不是 GLB 檔案');
  if (dv.getUint32(4, true) !== 2) throw new Error('只支援 glTF 2.0，這個檔案是第 ' + dv.getUint32(4, true) + ' 版');
  let json = null, bin = new Uint8Array(0);
  for (let o = 12; o + 8 <= u.length;) {
    const len = dv.getUint32(o, true), type = dv.getUint32(o + 4, true), end = o + 8 + len;
    if (end > u.length) throw new Error('檔案不完整，可能沒有下載完');
    const part = u.subarray(o + 8, end);
    if (type === JSON_CHUNK) json = JSON.parse(new TextDecoder().decode(part)); else if (type === BIN_CHUNK && !bin.length) bin = part;
    o = end;
  }
  if (!json) throw new Error('GLB 裡沒有場景資料');
  return { json, bin };
}

export function writeGlb(json, bin = new Uint8Array(0)) {
  const j = new TextEncoder().encode(JSON.stringify(json)), jl = pad4(j.length), bl = pad4(bin.length), total = 12 + 8 + jl + (bl ? 8 + bl : 0);
  const out = new Uint8Array(total), dv = new DataView(out.buffer);
  dv.setUint32(0, MAGIC, true); dv.setUint32(4, 2, true); dv.setUint32(8, total, true);
  dv.setUint32(12, jl, true); dv.setUint32(16, JSON_CHUNK, true); out.fill(0x20, 20, 20 + jl); out.set(j, 20);
  if (bl) { dv.setUint32(20 + jl, bl, true); dv.setUint32(24 + jl, BIN_CHUNK, true); out.set(bin, 28 + jl); }
  return out;
}

const dataUri = (uri) => {
  const m = /^data:([^;,]*)(;base64)?,(.*)$/s.exec(uri); if (!m) return null;
  const s = m[2] ? atob(m[3]) : decodeURIComponent(m[3]); return { mime: m[1], bytes: Uint8Array.from(s, (c) => c.charCodeAt(0)) };
};
const mimeOf = (name) => ({ png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', ktx2: 'image/ktx2', avif: 'image/avif' })[name.split('.').pop().toLowerCase()] || 'image/png';

/** 把外部 .bin 與貼圖全部收進單一 GLB。files 是「路徑 → 位元組」。 */
export function pack(src, bin, files = new Map()) {
  const json = structuredClone(src), missing = [];
  const find = (uri) => {
    const d = dataUri(uri); if (d) return d;
    let want = uri; try { want = decodeURIComponent(uri); } catch { /* 保留原字串 */ }
    want = want.replace(/^\.\//, '').replace(/\\/g, '/'); const base = want.split('/').pop().toLowerCase();
    for (const [k, v] of files) if (k === want || k.endsWith('/' + want)) return { bytes: v, mime: mimeOf(k) };
    for (const [k, v] of files) if (k.split('/').pop().toLowerCase() === base) return { bytes: v, mime: mimeOf(k) };
    missing.push(want); return null;
  };
  const parts = []; let size = 0;
  const push = (b) => { const at = size; parts.push([at, b]); size = pad4(size + b.length); return at; };
  const base = (json.buffers || []).map((b, i) => { const d = b.uri ? find(b.uri) : i === 0 ? { bytes: bin } : null; return push(d ? d.bytes : new Uint8Array(b.byteLength)); });
  json.bufferViews = json.bufferViews || [];
  for (const v of json.bufferViews) {
    v.byteOffset = (v.byteOffset || 0) + (base[v.buffer] || 0); v.buffer = 0;
    const mc = v.extensions?.EXT_meshopt_compression || v.extensions?.KHR_meshopt_compression; if (mc) { mc.byteOffset = (mc.byteOffset || 0) + (base[mc.buffer] || 0); mc.buffer = 0; }
  }
  for (const im of json.images || []) if (im.uri) {
    const d = find(im.uri); if (!d) continue;
    if (!im.name) im.name = im.uri.startsWith('data:') ? undefined : im.uri.split('/').pop();
    im.bufferView = json.bufferViews.push({ buffer: 0, byteOffset: push(d.bytes), byteLength: d.bytes.length }) - 1; im.mimeType = d.mime || im.mimeType; delete im.uri;
  }
  for (const im of json.images || []) if (im.uri) { // 找不到的貼圖換成 1×1 桃紅，讓模型仍然打得開
    const px = dataUri('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8Dwn4GBgQEADgMCAXxTjswAAAAASUVORK5CYII=').bytes;
    im.name = im.name || im.uri.split('/').pop(); im.bufferView = json.bufferViews.push({ buffer: 0, byteOffset: push(px), byteLength: px.length }) - 1; im.mimeType = 'image/png'; delete im.uri;
  }
  const out = new Uint8Array(size); for (const [at, b] of parts) out.set(b, at);
  if (size) json.buffers = [{ byteLength: size }]; if (!json.bufferViews.length) delete json.bufferViews;
  return { bytes: writeGlb(json, out), missing: [...new Set(missing)] };
}

/** 從檔頭讀貼圖尺寸，不解碼整張圖。 */
export function imageSize(b) {
  if (!b || b.length < 30) return null; const dv = new DataView(b.buffer, b.byteOffset, b.byteLength), tag = (o, n) => String.fromCharCode(...b.subarray(o, o + n));
  if (dv.getUint32(0) === 0x89504e47) return { type: 'PNG', w: dv.getUint32(16), h: dv.getUint32(20) };
  if (tag(0, 4) === 'RIFF' && tag(8, 4) === 'WEBP') {
    const k = tag(12, 4);
    if (k === 'VP8X') return { type: 'WebP', w: 1 + (b[24] | (b[25] << 8) | (b[26] << 16)), h: 1 + (b[27] | (b[28] << 8) | (b[29] << 16)) };
    if (k === 'VP8L') { const n = dv.getUint32(21, true); return { type: 'WebP', w: (n & 0x3fff) + 1, h: ((n >> 14) & 0x3fff) + 1 }; }
    return { type: 'WebP', w: dv.getUint16(26, true) & 0x3fff, h: dv.getUint16(28, true) & 0x3fff };
  }
  if (b[0] === 0xab && tag(1, 6) === 'KTX 20') return { type: 'KTX2', w: dv.getUint32(20, true), h: dv.getUint32(24, true) };
  if (b[0] === 0xff && b[1] === 0xd8) for (let o = 2; o + 9 < b.length;) {
    if (b[o] !== 0xff) { o++; continue; } const m = b[o + 1];
    if (m === 0xff) { o++; continue; } if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { type: 'JPEG', w: dv.getUint16(o + 7), h: dv.getUint16(o + 5) };
    o += 2 + (m === 0x01 || (m >= 0xd0 && m <= 0xd9) ? 0 : dv.getUint16(o + 2));
  }
  return null;
}

/** 大圖只抽樣，同長度又同抽樣值就當成同一張。 */
const hash = (b) => { let h = 0x811c9dc5; const step = Math.max(1, Math.floor(b.length / 4e5)); for (let i = 0; i < b.length; i += step) h = Math.imul(h ^ b[i], 0x01000193); return (h >>> 0) + ':' + b.length; };
const COMP = { 5120: [1, Int8Array], 5121: [1, Uint8Array], 5122: [2, Int16Array], 5123: [2, Uint16Array], 5125: [4, Uint32Array], 5126: [4, Float32Array] };
const NUM = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
/** 讀一般（未壓縮）存取器；壓縮過或稀疏的回傳 null。 */
function readAccessor(json, bin, i) {
  const a = json.accessors?.[i]; if (!a || a.sparse || a.bufferView == null) return null; const v = json.bufferViews[a.bufferView]; if (v.buffer || v.extensions) return null;
  const [sz, T] = COMP[a.componentType], n = NUM[a.type], stride = v.byteStride || sz * n, off = bin.byteOffset + (v.byteOffset || 0) + (a.byteOffset || 0);
  if (stride === sz * n && off % sz === 0) return new T(bin.buffer, off, a.count * n);
  const out = new T(a.count * n), dv = new DataView(bin.buffer), get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
  for (let k = 0; k < a.count; k++) for (let c = 0; c < n; c++) out[k * n + c] = dv[get](off + k * stride + c * sz, true); return out;
}
export const SUPPORTED = new Set(['KHR_draco_mesh_compression', 'KHR_texture_basisu', 'KHR_mesh_quantization', 'KHR_texture_transform', 'KHR_materials_variants', 'KHR_materials_unlit', 'KHR_materials_emissive_strength', 'KHR_materials_clearcoat', 'KHR_materials_transmission', 'KHR_materials_volume', 'KHR_materials_ior', 'KHR_materials_specular', 'KHR_materials_sheen', 'KHR_materials_iridescence', 'KHR_materials_anisotropy', 'KHR_materials_dispersion', 'KHR_lights_punctual', 'KHR_animation_pointer', 'EXT_meshopt_compression', 'KHR_meshopt_compression', 'EXT_mesh_gpu_instancing', 'EXT_texture_webp', 'EXT_texture_avif', 'EXT_materials_bump']);
export const BUDGETS = {
  mobile: { label: '手機網頁', tris: 150e3, draws: 80, tex: 1024, vram: 96, bytes: 8 },
  desktop: { label: '電腦網頁', tris: 800e3, draws: 250, tex: 2048, vram: 400, bytes: 30 },
  character: { label: '單一角色', tris: 40e3, draws: 8, tex: 2048, vram: 64, bytes: 8 },
};

/** 統計整個檔案。結果與預算無關，換預算時不用重算。 */
export function analyse(json, bin, byteLength) {
  const acc = json.accessors || [], view = (i) => json.bufferViews?.[i], usedViews = { mesh: new Set(), anim: new Set(), image: new Set() };
  const viewBytes = (set) => [...set].reduce((s, i) => { const v = view(i); return s + ((v?.extensions?.EXT_meshopt_compression || v?.extensions?.KHR_meshopt_compression)?.byteLength ?? v?.byteLength ?? 0); }, 0);
  const uses = new Array(json.meshes?.length || 0).fill(0), hosts = uses.slice(); (json.nodes || []).forEach((n) => { if (n.mesh != null) hosts[n.mesh]++; if (n.mesh != null) uses[n.mesh] += n.extensions?.EXT_mesh_gpu_instancing ? acc[Object.values(n.extensions.EXT_mesh_gpu_instancing.attributes)[0]]?.count || 1 : 1; });
  const flags = { noNormal: [], noUv: [], unindexed: [], degenerate: [], noTangent: [], fat: [] }, matUsed = new Set(), ghost = new Set();
  const texSlots = (m) => { const out = [], walk = (o, k) => { if (o && typeof o === 'object') { if (/Texture$/.test(k) && o.index != null) out.push([k, o.index]); for (const q in o) walk(o[q], q); } }; walk(m, ''); return out; };
  let degenerate = 0, checked = 0;
  const meshes = (json.meshes || []).map((m, mi) => {
    let tris = 0, verts = 0;
    for (const p of m.primitives) {
      const A = p.attributes, pos = acc[A.POSITION], n = p.indices != null ? acc[p.indices].count : pos?.count || 0, mode = p.mode ?? 4, mat = json.materials?.[p.material], slots = mat ? texSlots(mat) : [];
      tris += mode === 4 ? n / 3 : mode === 5 || mode === 6 ? Math.max(0, n - 2) : 0; verts += pos?.count || 0; if (p.material != null) matUsed.add(p.material);
      p.extensions?.KHR_materials_variants?.mappings?.forEach((x) => matUsed.add(x.material));
      if (A.NORMAL == null && !mat?.extensions?.KHR_materials_unlit) flags.noNormal.push(mi); if (slots.length && A.TEXCOORD_0 == null) flags.noUv.push(mi); if (p.indices == null && mode === 4 && n > 300) flags.unindexed.push(mi);
      if (mat?.normalTexture && A.TANGENT == null) flags.noTangent.push(mi); if (mat?.alphaMode === 'BLEND' && !mat.pbrMetallicRoughness?.baseColorTexture && (mat.pbrMetallicRoughness?.baseColorFactor?.[3] ?? 1) === 1 && acc[A.COLOR_0]?.type === 'VEC4') ghost.add(mat.name || `material_${p.material}`); if (A.JOINTS_1 != null) flags.fat.push(mi);
      for (const i of [...Object.values(A), p.indices, ...(p.targets || []).flatMap((t) => Object.values(t))]) if (acc[i]?.bufferView != null) usedViews.mesh.add(acc[i].bufferView);
      const dr = p.extensions?.KHR_draco_mesh_compression; if (dr) usedViews.mesh.add(dr.bufferView);
      if (mode === 4 && !dr && n < 3e6) {
        const P = readAccessor(json, bin, A.POSITION), I = p.indices != null ? readAccessor(json, bin, p.indices) : null;
        if (P && (p.indices == null || I)) { let bad = 0; for (let k = 0; k + 2 < n; k += 3) { const a = (I ? I[k] : k) * 3, b = (I ? I[k + 1] : k + 1) * 3, c = (I ? I[k + 2] : k + 2) * 3, x = P[b] - P[a], y = P[b + 1] - P[a + 1], z = P[b + 2] - P[a + 2], u = P[c] - P[a], v = P[c + 1] - P[a + 1], w = P[c + 2] - P[a + 2]; if ((y * w - z * v) ** 2 + (z * u - x * w) ** 2 + (x * v - y * u) ** 2 === 0) bad++; } checked += n / 3; degenerate += bad; if (bad > n / 3 / 50) flags.degenerate.push(mi); }
      }
    }
    return { index: mi, name: m.name || `mesh_${mi}`, tris: Math.round(tris), verts, uses: uses[mi], prims: m.primitives.length };
  });
  const seen = new Map(), texUse = new Map(); (json.materials || []).forEach((m, i) => texSlots(m).forEach(([slot, t]) => { const tx = json.textures?.[t], src = tx?.extensions?.KHR_texture_basisu?.source ?? tx?.extensions?.EXT_texture_webp?.source ?? tx?.extensions?.EXT_texture_avif?.source ?? tx?.source; if (src != null) texUse.set(src, [...(texUse.get(src) || []), { slot, material: m.name || `material_${i}`, used: matUsed.has(i) }]); }));
  const images = (json.images || []).map((im, i) => {
    const v = im.bufferView != null ? view(im.bufferView) : null, b = v ? bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength) : null, s = imageSize(b), h = b ? hash(b) : 'none' + i, same = seen.get(h); if (v) usedViews.image.add(im.bufferView); if (same == null) seen.set(h, i);
    return { index: i, name: im.name || `image_${i}`, type: s?.type || im.mimeType || '未知', w: s?.w || 0, h: s?.h || 0, bytes: v?.byteLength || 0, vram: s ? Math.round(s.w * s.h * (s.type === 'KTX2' ? 1 : 4) * 4 / 3) : 0, sameAs: same ?? null, uses: texUse.get(i) || [] };
  });
  for (const a of json.animations || []) for (const s of a.samplers) for (const i of [s.input, s.output]) if (acc[i]?.bufferView != null) usedViews.anim.add(acc[i].bufferView);
  const bytes = { mesh: viewBytes(usedViews.mesh), image: viewBytes(usedViews.image), anim: viewBytes(usedViews.anim) }; bytes.other = Math.max(0, byteLength - bytes.mesh - bytes.image - bytes.anim);
  const names = (json.nodes || []).map((n) => n.name).filter(Boolean), once = new Set(), dup = [...new Set(names.filter((n) => once.has(n) || !once.add(n)))];
  return {
    bytes, total: byteLength, meshes, images, flags, generator: json.asset?.generator || '', copyright: json.asset?.copyright || '',
    tris: meshes.reduce((s, m) => s + m.tris * m.uses, 0), verts: meshes.reduce((s, m) => s + m.verts, 0), draws: meshes.reduce((s, m) => s + m.prims * (m.uses ? Math.min(m.uses, hosts[m.index]) : 0), 0), vram: images.reduce((s, m) => s + m.vram, 0),
    nodes: json.nodes?.length || 0, materials: json.materials?.length || 0, textures: images.length, skins: json.skins?.length || 0, joints: Math.max(0, ...(json.skins || []).map((s) => s.joints.length)), clips: json.animations?.length || 0,
    extensions: json.extensionsUsed || [], unsupported: (json.extensionsRequired || []).filter((e) => !SUPPORTED.has(e)), ignored: (json.extensionsUsed || []).filter((e) => !SUPPORTED.has(e)),
    unusedMaterials: (json.materials || []).map((m, i) => [m.name || `material_${i}`, i]).filter(([, i]) => !matUsed.has(i)).map(([n]) => n), unusedMeshes: meshes.filter((m) => !m.uses).map((m) => m.name), unnamed: (json.nodes || []).filter((n) => !n.name).length, dup, degenerate, checked: Math.round(checked),
    scaled: (json.nodes || []).filter((n) => n.scale && n.mesh != null && (Math.abs(n.scale[0] - n.scale[1]) > 1e-3 * Math.abs(n.scale[0]) || Math.abs(n.scale[1] - n.scale[2]) > 1e-3 * Math.abs(n.scale[1]))).map((n) => n.name || '未命名'),
    mirrored: (json.nodes || []).filter((n) => n.scale && n.scale[0] * n.scale[1] * n.scale[2] < 0).map((n) => n.name || '未命名'), ghost: [...ghost], blend: (json.materials || []).filter((m) => m.alphaMode === 'BLEND').length,
  };
}

const fmt = (n) => Math.round(n).toLocaleString('en-US'), MB = (n) => (n / 1048576).toFixed(n < 1048576 * 10 ? 1 : 0) + ' MB';
/** 依預算給出問題清單：level 為 bad、warn、info；mesh 是可以點選定位的網格編號。 */
export function review(a, budget, size) {
  const B = BUDGETS[budget], out = [], add = (level, title, why, mesh) => out.push({ level, title, why, mesh }), uniq = (l) => [...new Set(l)], nm = (l) => { const u = uniq(l).map((i) => a.meshes[i].name); return u.slice(0, 3).join('、') + (u.length > 3 ? ` 等 ${u.length} 個` : ''); };
  const over = (v, max, title, why) => { if (v > max) add(v > max * 2 ? 'bad' : 'warn', title, why); };
  if (a.unsupported.length) add('bad', '有必要的擴充無法讀取', a.unsupported.join('、') + '，畫面可能缺東西');
  over(a.tris, B.tris, `三角面 ${fmt(a.tris)}`, `${B.label}建議在 ${fmt(B.tris)} 以內，可以到「輸出」減面`);
  over(a.draws, B.draws, `繪製呼叫 ${fmt(a.draws)} 次`, `建議在 ${B.draws} 次以內，把同材質的網格合併`);
  over(a.vram / 1048576, B.vram, `貼圖約占顯示記憶體 ${MB(a.vram)}`, `建議在 ${B.vram} MB 以內，縮小貼圖最有效`);
  over(a.total / 1048576, B.bytes, `檔案 ${MB(a.total)}`, `建議在 ${B.bytes} MB 以內，可以到「輸出」瘦身`);
  const big = a.images.filter((i) => Math.max(i.w, i.h) > B.tex); if (big.length) add('warn', `${big.length} 張貼圖超過 ${B.tex} px`, big.slice(0, 3).map((i) => `${i.name} ${i.w}×${i.h}`).join('、'));
  if (a.flags.noNormal.length) add('warn', '有網格沒有法線', nm(a.flags.noNormal) + '，會呈現平面著色', a.flags.noNormal[0]);
  if (a.flags.noUv.length) add('bad', '有貼圖卻沒有 UV', nm(a.flags.noUv), a.flags.noUv[0]);
  if (a.ghost.length) add('warn', '頂點色 Alpha 會讓模型變透明', a.ghost.slice(0, 4).join('、') + ' 標成半透明，又帶有頂點色 Alpha。如果 Alpha 是拿來記錄別的資料，一般檢視器會顯示錯誤');
  if (a.degenerate) add(a.flags.degenerate.length ? 'warn' : 'info', `${fmt(a.degenerate)} 個零面積三角形`, a.flags.degenerate.length ? nm(a.flags.degenerate) + ' 比例偏高，建議在 Blender 合併重疊頂點' : `占 ${(a.degenerate / a.checked * 100).toFixed(2)}%，影響很小`, a.flags.degenerate[0]);
  if (a.mirrored.length) add('warn', '有節點用負縮放鏡像', a.mirrored.slice(0, 3).join('、') + '，面向可能相反');
  if (a.scaled.length) add('info', '有節點用非等比縮放', a.scaled.slice(0, 3).join('、') + '，掛骨架或物理時容易變形');
  const same = a.images.filter((i) => i.sameAs != null); if (same.length) add('warn', `${same.length} 張重複貼圖`, `共浪費 ${MB(same.reduce((s, i) => s + i.bytes, 0))}，瘦身時會自動合併`);
  if (a.unusedMaterials.length) add('info', `${a.unusedMaterials.length} 個材質沒有用到`, a.unusedMaterials.slice(0, 4).join('、'));
  if (a.unusedMeshes.length) add('info', `${a.unusedMeshes.length} 個網格沒有放進場景`, a.unusedMeshes.slice(0, 4).join('、'));
  if (a.flags.unindexed.length) add('info', '有網格沒有共用頂點', nm(a.flags.unindexed) + '，瘦身時會自動合併', a.flags.unindexed[0]);
  if (a.flags.fat.length) add('info', '有頂點受超過 4 根骨頭影響', nm(a.flags.fat) + '，多出的權重會被忽略', a.flags.fat[0]);
  if (a.flags.noTangent.length) add('info', '有法線貼圖但沒有切線', '畫面會自動推算，和烘焙軟體可能有些微差異');
  if (a.joints > 128) add('warn', `骨架有 ${a.joints} 根骨頭`, '部分手機超過 128 根會出問題');
  if (a.blend > 4) add('info', `${a.blend} 個材質使用半透明`, '半透明過多會有排序錯誤，也比較慢');
  if (a.dup.length) add('info', '有重複的節點名稱', a.dup.slice(0, 4).join('、') + '，用名稱找物件時會找錯');
  if (a.unnamed) add('info', `${a.unnamed} 個節點沒有名稱`, '程式要控制它們時會不好找');
  if (a.ignored.length) add('info', '有擴充會被略過', a.ignored.join('、'));
  if (size && Math.max(...size) > 500) add('warn', `尺寸 ${Math.max(...size).toFixed(0)} 公尺`, '可能是以公分匯出，單位沒有換算');
  if (size && Math.max(...size) < 0.02) add('warn', '整個模型小於 2 公分', '可能是單位沒有換算');
  const rank = { bad: 0, warn: 1, info: 2 }; return out.sort((x, y) => rank[x.level] - rank[y.level]);
}
