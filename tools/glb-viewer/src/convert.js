// 其他格式轉成 GLB：FBX、OBJ、DAE、STL、PLY、3MF、USDZ、3DS、PMX、PMD。轉完之後檢視、檢查、編輯、匯出都走同一條路。
import * as THREE from 'three';
import { FBXLoader } from 'three/examples/jsm/loaders/FBXLoader.js';
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader.js';
import { MTLLoader } from 'three/examples/jsm/loaders/MTLLoader.js';
import { ColladaLoader } from 'three/examples/jsm/loaders/ColladaLoader.js';
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js';
import { PLYLoader } from 'three/examples/jsm/loaders/PLYLoader.js';
import { ThreeMFLoader } from 'three/examples/jsm/loaders/3MFLoader.js';
import { TDSLoader } from 'three/examples/jsm/loaders/TDSLoader.js';
import { USDLoader } from 'three/examples/jsm/loaders/USDLoader.js';
import { TGALoader } from 'three/examples/jsm/loaders/TGALoader.js';
import { DDSLoader } from 'three/examples/jsm/loaders/DDSLoader.js';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import * as TexUtils from 'three/examples/jsm/utils/WebGLTextureUtils.js';
import { readMmd, texturesOf, mmdToGlb } from './pmx.js';
export const CONVERT = /\.(fbx|obj|dae|stl|ply|3mf|usdz|3ds|pmx|pmd)$/i;
/** 認得但讀不了的檔案，告訴使用者下一步怎麼做。 */
export const ADVICE = [[/\.(rar|7z|tar|gz)$/i, '只能讀 ZIP，請先解壓縮，或改壓成 ZIP'], [/\.(blend|max|ma|mb|c4d|skp|unitypackage|uasset|xps)$/i, '是編輯軟體的專用格式，請先匯出成 GLB 或 FBX'], [/\.vmd$/i, '是 MMD 動作檔，目前只能讀 MMD 模型']];
const own = (u) => u.buffer.slice(u.byteOffset, u.byteOffset + u.byteLength), text = (b) => new TextDecoder().decode(b);
const norm = (p) => { const out = []; for (const s of p.replace(/\\/g, '/').split('/')) if (s === '..') out.pop(); else if (s && s !== '.') out.push(s); return out.join('/'); };

/** 依模型所在資料夾找附屬檔案：先比完整路徑，再比檔名，最後比不含副檔名的主檔名。 */
export function finder(files, path) {
  const dir = path.includes('/') ? path.slice(0, path.lastIndexOf('/') + 1) : '', keys = [...files.keys()], low = keys.map((k) => norm(k).toLowerCase()), base = (k) => k.split('/').pop(), stem = (k) => base(k).replace(/\.\w+$/, '');
  const near = (l) => (l.length ? l.sort((a, b) => (low[b].startsWith(dir.toLowerCase()) ? 1 : 0) - (low[a].startsWith(dir.toLowerCase()) ? 1 : 0))[0] : -1), all = (f) => low.map((k, i) => (f(k) ? i : -1)).filter((i) => i >= 0);
  return (uri) => { let u = uri; try { u = decodeURIComponent(uri); } catch { /* 保留原字串 */ } const full = norm(dir + u).toLowerCase(), b = base(norm(u)).toLowerCase(); if (!b) return null; let i = low.indexOf(full); if (i < 0) i = near(all((k) => base(k) === b)); if (i < 0) i = near(all((k) => /\.(png|jpe?g|webp|bmp|tga|dds)$/.test(k) && stem(k) === stem(b))); return i < 0 ? null : { name: keys[i], bytes: files.get(keys[i]) }; };
}
const WHITE = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+ip1sAAAAASUVORK5CYII=';
/** 讓 three.js 的讀檔器從手上的檔案找貼圖，並等全部載完。 */
function manager(find, missing) {
  const m = new THREE.LoadingManager(), urls = new Map(); let left = 0, idle = []; const s = m.itemStart, e = m.itemEnd; m.itemStart = (u) => { left++; s(u); }; m.itemEnd = (u) => { left--; e(u); if (left <= 0) { idle.forEach((f) => f()); idle = []; } };
  m.setURLModifier((u) => { if (/^(data|blob):/.test(u)) return u; const f = find(u); if (!f) { missing.add(u.split(/[\\/]/).pop()); return WHITE; } if (!urls.has(f.name)) urls.set(f.name, URL.createObjectURL(new Blob([f.bytes]))); return urls.get(f.name); });
  m.addHandler(/\.tga$/i, new TGALoader(m)); m.addHandler(/\.dds$/i, new DDSLoader(m)); return { m, ready: async () => { await new Promise((r) => setTimeout(r, 0)); if (left > 0) await Promise.race([new Promise((r) => idle.push(r)), new Promise((r) => setTimeout(r, 30e3))]); }, done: () => urls.forEach((u) => URL.revokeObjectURL(u)) };
}
/** 舊式材質換成 PBR。光澤度換算成粗糙度，其餘照搬。 */
function standard(o, cache) {
  if (o.isMeshStandardMaterial) return o; if (cache.has(o)) return cache.get(o); const n = new THREE.MeshStandardMaterial({ name: o.name, color: o.color || 0xcccccc, metalness: 0, roughness: o.isMeshPhongMaterial ? Math.min(1, Math.max(0.25, Math.sqrt(2 / ((o.shininess || 0) + 2)))) : 0.85, side: o.side, transparent: o.transparent, opacity: o.opacity, alphaTest: o.alphaTest, vertexColors: o.vertexColors });
  for (const k of ['map', 'normalMap', 'emissiveMap', 'aoMap']) if (o[k]?.image) n[k] = o[k]; if (o.emissive) { n.emissive.copy(o.emissive); n.emissiveIntensity = o.emissiveIntensity ?? 1; } if (o.normalScale) n.normalScale.copy(o.normalScale); if (n.map && o.color && o.color.r + o.color.g + o.color.b < 0.02) n.color.set(0xffffff); if (n.opacity < 0.01) { n.opacity = 1; n.transparent = false; } cache.set(o, n); return n;
}
/** 合併完全相同的頂點。比對位元，不用字串，幾百萬面也只要幾秒。 */
export function weld(g) {
  const names = Object.keys(g.attributes), src = names.map((k) => { const a = g.attributes[k], f = new Float32Array(a.count * a.itemSize); if (a.array instanceof Float32Array && !a.isInterleavedBufferAttribute) f.set(a.array.subarray(0, f.length)); else for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) f[i * a.itemSize + c] = a.getComponent(i, c); for (let i = 0; i < f.length; i++) if (f[i] === 0) f[i] = 0; return { s: a.itemSize, f, u: new Uint32Array(f.buffer) }; }), n = g.attributes.position.count;
  let cap = 1; while (cap < n * 2) cap *= 2; const table = new Int32Array(cap).fill(-1), first = new Uint32Array(n), idx = new Uint32Array(n); let m = 0;
  for (let i = 0; i < n; i++) {
    let x = 0x9e3779b9; for (const { s, u } of src) for (let c = 0; c < s; c++) { x = Math.imul(x ^ u[i * s + c], 0x85ebca6b); x ^= x >>> 13; } x = Math.imul(x, 0xc2b2ae35); x = (x ^ (x >>> 16)) & (cap - 1);
    for (;;) { const e = table[x]; if (e < 0) { table[x] = m; first[m] = i; idx[i] = m++; break; } const j = first[e]; let same = true; for (const { s, u } of src) { for (let c = 0; c < s; c++) if (u[i * s + c] !== u[j * s + c]) { same = false; break; } if (!same) break; } if (same) { idx[i] = e; break; } x = (x + 1) & (cap - 1); }
  }
  const out = new THREE.BufferGeometry(); out.name = g.name; names.forEach((k, q) => { const { s, f } = src[q], b = new Float32Array(m * s); for (let i = 0; i < m; i++) for (let c = 0; c < s; c++) b[i * s + c] = f[first[i] * s + c]; out.setAttribute(k, new THREE.BufferAttribute(b, s)); }); out.setIndex(new THREE.BufferAttribute(m < 65535 ? Uint16Array.from(idx) : idx, 1)); out.userData = g.userData; return out;
}
function tidy(root) {
  const cache = new Map(), drop = []; let tris = 0, points = 0;
  root.traverse((o) => {
    if (o.isPoints) points++; if (!o.isMesh) { if (o.isLine || o.isPoints || o.isLight || o.isCamera) drop.push(o); return; } if (!o.geometry.attributes.position?.count) return drop.push(o);
    o.material = Array.isArray(o.material) ? o.material.map((m) => standard(m, cache)) : standard(o.material, cache); if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals();
    // 這些格式多半沒有共用頂點，合併後檔案小很多。有表情的不能只看基本形狀，所以不動
    if (!o.geometry.index && !Object.keys(o.geometry.morphAttributes).length) { const g = o.geometry.groups, n = weld(o.geometry); n.groups = g; o.geometry = n; } tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3;
  }); drop.forEach((o) => o.removeFromParent()); if (!tris) throw new Error(points ? '這是點雲，沒有面，目前不能顯示' : '檔案裡沒有模型'); return root;
}
/** 表情動作的軌道用編號，匯出器只認名稱；找不到對象的軌道會讓匯出中斷，一併拿掉。 */
function tracks(clips, root) {
  for (const c of clips) c.tracks = c.tracks.filter((t) => { const b = THREE.PropertyBinding.parseTrackName(t.name), o = THREE.PropertyBinding.findNode(root, b.nodeName); if (!o) return false; if (b.propertyName !== 'morphTargetInfluences' || b.propertyIndex === undefined) return true;
    const names = o.morphTargetDictionary || {}; if (names[b.propertyIndex] !== undefined) return true; const n = Object.keys(names).find((k) => names[k] === +b.propertyIndex); if (n === undefined) return false; t.name = `${b.nodeName}.morphTargetInfluences[${n}]`; return true; });
  return clips.filter((c) => c.tracks.length && c.duration > 0);
}
async function threeToGlb(obj, name, clips, renderer) {
  const s = new THREE.Scene(); s.name = name; s.add(obj); s.updateMatrixWorld(true); const ex = new GLTFExporter(); ex.setTextureUtils?.({ decompress: (t, m) => TexUtils.decompress(t, m, renderer) });
  return new Uint8Array(await ex.parseAsync(s, { binary: true, trs: true, onlyVisible: false, animations: clips, maxTextureSize: 4096 }));
}
/** 列印用的格式是公釐、Z 朝上。 */
const fromPrint = (o) => { const g = new THREE.Group(); g.add(o); g.rotation.x = -Math.PI / 2; g.scale.setScalar(0.001); return g; };
const plain = (geo, name) => { const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ name, color: geo.attributes.color ? 0xffffff : 0xb9bcc0, roughness: 0.6, metalness: 0, vertexColors: !!geo.attributes.color })); m.name = name; return m; };

const canvasOf = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
/** MMD 貼圖：PNG、JPEG 原封不動，BMP、TGA 重新編成 PNG，並順便讀出透明度。 */
async function mmdImage(f) {
  const ext = f.name.split('.').pop().toLowerCase(); let im; if (ext === 'tga') { const t = new TGALoader().parse(own(f.bytes)); im = canvasOf(t.width, t.height); im.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(t.data), t.width, t.height), 0, 0); if (t.flipY) { const c = canvasOf(t.width, t.height), g = c.getContext('2d'); g.scale(1, -1); g.drawImage(im, 0, -t.height); im = c; } } else { const u = URL.createObjectURL(new Blob([f.bytes])); im = new Image(); im.src = u; try { await im.decode(); } finally { URL.revokeObjectURL(u); } }
  const png = f.bytes[0] === 0x89 && f.bytes[1] === 0x50, jpg = f.bytes[0] === 0xff && f.bytes[1] === 0xd8, k = Math.min(1, 512 / Math.max(im.width, im.height)), w = Math.max(1, Math.round(im.width * k)), h = Math.max(1, Math.round(im.height * k)), out = { bytes: f.bytes, mime: jpg ? 'image/jpeg' : 'image/png' };
  if (!png && !jpg) { const c = canvasOf(im.width, im.height); c.getContext('2d').drawImage(im, 0, 0); out.bytes = new Uint8Array(await (await new Promise((r) => c.toBlob(r))).arrayBuffer()); }
  if (!jpg) { const g = canvasOf(w, h).getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data, wrap = (x, n) => Math.min(n - 1, Math.floor((x - Math.floor(x)) * n)); out.alphaAt = (u, v) => d[(wrap(v, h) * w + wrap(u, w)) * 4 + 3] / 255; } return out;
}
async function mmd(bytes, isPmd, find, missing) {
  let d; try { d = readMmd(bytes, isPmd); } catch { throw new Error('MMD 模型讀不出來，檔案可能損壞或是太舊的版本'); } const images = new Map();
  for (const n of new Set(texturesOf(d).filter(Boolean))) { const f = find(n); if (!f) { missing.add(n.split(/[\\/]/).pop()); continue; } try { images.set(n, await mmdImage(f)); } catch { missing.add(n.split(/[\\/]/).pop()); } } return mmdToGlb(d, images);
}

/** 轉成 GLB。files 是同一批選取的全部檔案，用來找貼圖。 */
export async function convert(path, bytes, files, renderer) {
  const name = path.split('/').pop().replace(/\.\w+$/, ''), ext = path.split('.').pop().toLowerCase(), missing = new Set(), find = finder(files, path); if (ext === 'pmx' || ext === 'pmd') return { bytes: await mmd(bytes, ext === 'pmd', find, missing), missing: [...missing] };
  const M = manager(find, missing); let obj, clips = [];
  try {
    if (ext === 'fbx') { let r; try { r = new FBXLoader(M.m).parse(own(bytes), ''); } catch (e) { throw new Error(/version/i.test(e.message) ? '這個 FBX 太舊（要 7.0 以上），請用 Blender 重新匯出' : 'FBX 讀不出來：' + e.message); } clips = r.animations || []; r.animations = []; const k = (r.userData.unitScaleFactor || 1) / 100; obj = new THREE.Group(); obj.name = name; obj.scale.setScalar(k); obj.add(r); }
    else if (ext === 'obj') { const src = text(bytes), L = new OBJLoader(M.m); for (const m of src.matchAll(/^mtllib\s+(.+?)\s*$/gm)) { const f = find(m[1]); if (f) { const mt = new MTLLoader(M.m).parse(text(f.bytes), ''); mt.preload(); L.setMaterials(mt); } else missing.add(m[1]); } obj = L.parse(src); }
    else if (ext === 'dae') { const r = new ColladaLoader(M.m).parse(text(bytes), ''); if (!r) throw new Error('DAE 讀不出來'); obj = r.scene; clips = r.animations || obj.animations || []; }
    else if (ext === 'stl') obj = fromPrint(plain(new STLLoader().parse(own(bytes)), name));
    else if (ext === 'ply') { const g = new PLYLoader().parse(own(bytes)); if (!g.index) throw new Error('這是點雲，沒有面，目前不能顯示'); obj = plain(g, name); if (/^comment.*blender/im.test(new TextDecoder().decode(bytes.subarray(0, 400)))) obj.rotation.x = -Math.PI / 2; } // Blender 的 PLY 是 Z 朝上，其他軟體多半是 Y
    else if (ext === '3mf') obj = fromPrint(new ThreeMFLoader(M.m).parse(own(bytes)));
    else if (ext === '3ds') { obj = new TDSLoader(M.m).parse(own(bytes), ''); obj.rotation.x = -Math.PI / 2; }
    else if (ext === 'usdz') obj = new USDLoader(M.m).parse(own(bytes));
    await M.ready(); for (const c of clips) c.name = c.name.replace(/^[^|]+\|(?=.)/, '').replace(/\|Layer0$/i, '') || c.name; obj.name ||= name; tidy(obj); return { bytes: await threeToGlb(obj, name, tracks(clips, obj), renderer), missing: [...missing] };
  } finally { M.done(); }
}
