// 讀檔：GLB、glTF 資料夾、VRM、ZIP。先統一成單一 GLB，再交給 three.js 解析。
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { unzipSync } from 'three/examples/jsm/libs/fflate.module.js';
import dracoJs from 'text:three/examples/jsm/libs/draco/gltf/draco_wasm_wrapper.js';
import dracoWasm from 'three/examples/jsm/libs/draco/gltf/draco_decoder.wasm';
import basisJs from 'text:three/examples/jsm/libs/basis/basis_transcoder.js';
import basisWasm from 'three/examples/jsm/libs/basis/basis_transcoder.wasm';
import { readGlb, pack, analyse, imageSize } from './glb.js';
import { shrunk } from './shade.js';
import { convert, CONVERT, ADVICE } from './convert.js';
import { readMmd, texturesOf } from './pmx.js';
const own = (u) => u.buffer.slice(u.byteOffset, u.byteOffset + u.byteLength);

// 解碼器已經內嵌，不走網路
class Draco extends DRACOLoader { constructor() { super(); this.setDecoderPath({ js: 'js', wasm: 'wasm' }); } _loadLibrary(u) { return Promise.resolve(u === 'js' ? dracoJs : own(dracoWasm)); } }
class Ktx2 extends KTX2Loader {
  init() {
    if (!this.transcoderPending) this.transcoderPending = Promise.resolve().then(() => {
      const fn = KTX2Loader.BasisWorker.toString(), K = KTX2Loader, body = ['EngineFormat', 'EngineType', 'TranscoderFormat', 'BasisFormat'].map((k) => `let _${k}=${JSON.stringify(K[k])}`).join(';\n') + `;\n${basisJs}\n${fn.substring(fn.indexOf('{') + 1, fn.lastIndexOf('}'))}`;
      this.workerSourceURL = URL.createObjectURL(new Blob([body])); this.transcoderBinary = own(basisWasm);
      this.workerPool.setWorkerCreator(() => { const w = new Worker(this.workerSourceURL), b = this.transcoderBinary.slice(0); w.postMessage({ type: 'init', config: this.workerConfig, transcoderBinary: b }, [b]); return w; });
    });
    return this.transcoderPending;
  }
}
let loader, plan = null, vram = 1200, maxTex = 8192, active = 0; const waiting = [];
/** 同時最多解三張圖，免得記憶體瞬間爆量。 */
async function turn(f) { if (active >= 3) await new Promise((r) => waiting.push(r)); active++; try { return await f(); } finally { active--; waiting.shift()?.(); } }
/** 貼圖太多太大時，找出放得進顯示記憶體的最大邊長。只影響顯示，匯出仍是原尺寸。 */
function planTextures(json, bin) {
  const size = (json.images || []).map((im) => { const v = json.bufferViews?.[im.bufferView]; return v ? imageSize(bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength)) : null; }), use = (m) => size.reduce((s, i) => { if (!i || i.type === 'KTX2') return s; const k = Math.min(1, m / Math.max(i.w, i.h)); return s + i.w * k * i.h * k * 4 * 4 / 3; }, 0) / 1048576;
  let max = maxTex; while (max > 1024 && use(max) > vram) max /= 2; return { size, max, cut: size.some((i) => i && i.type !== 'KTX2' && Math.max(i.w, i.h) > max) };
}
/** 在背景解碼貼圖，並視需要縮小。解不開時退回瀏覽器一般的讀圖方式。 */
function bitmaps(p) {
  const plain = p.loadImageSource.bind(p), P = plan; p.loadImageSource = (i, l) => {
    const def = p.json.images[i], s = P?.size[i]; if (p.sourceCache[i]) return p.sourceCache[i].then((t) => t.clone()); if (l.isKTX2Loader || def.bufferView === undefined || !s || !globalThis.createImageBitmap) return plain(i, l);
    const run = p.getDependency('bufferView', def.bufferView).then((b) => turn(async () => {
      const blob = new Blob([b], { type: def.mimeType }), k = Math.min(1, P.max / Math.max(s.w, s.h)), o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; if (k < 1) Object.assign(o, { resizeWidth: Math.max(1, Math.round(s.w * k)), resizeHeight: Math.max(1, Math.round(s.h * k)), resizeQuality: 'high' });
      const t = new THREE.Texture(await createImageBitmap(blob, o)); t.needsUpdate = true; t.userData.mimeType = def.mimeType; if (def.extras) Object.assign(t.userData, def.extras); if (k < 1) shrunk.set(t.source, { blob, w: s.w, h: s.h }); return t;
    })).catch(() => { delete p.sourceCache[i]; return plain(i, l); }); p.sourceCache[i] = run; return run;
  };
}
export function setupLoader(renderer, low) {
  vram = low ? 260 : 1400; maxTex = Math.min(8192, renderer.capabilities.maxTextureSize); // 有些環境不准開背景執行緒，先試過能用才交給它，不然讀檔會一直等不到回應
  try { const u = URL.createObjectURL(new Blob(['postMessage(1)'])), w = new Worker(u), end = () => { w.terminate(); URL.revokeObjectURL(u); }; w.onmessage = () => { end(); MeshoptDecoder.useWorkers?.(2); }; w.onerror = end; } catch { /* 在原地解 */ }
  loader = new GLTFLoader(); loader.setDRACOLoader(new Draco()).setKTX2Loader(new Ktx2().detectSupport(renderer)).setMeshoptDecoder(MeshoptDecoder);
  loader.register((p) => { p.textureLoader = new THREE.TextureLoader(p.options.manager); bitmaps(p); return { name: 'VIEWER_image_elements' }; }); // 用 <img> 解圖，嚴格的安全設定下也能讀
}
/** 解析單一 GLB，回傳場景、動作、變體與檔案統計。 */
export async function parse(bytes) {
  const { json, bin } = readGlb(bytes), whole = bytes.byteOffset === 0 && bytes.byteLength === bytes.buffer.byteLength; plan = planTextures(json, bin); const cut = plan.cut ? plan.max : 0, g = await loader.parseAsync(whole ? bytes.buffer : own(bytes), ''), info = analyse(json, bin, bytes.length), root = g.scene || g.scenes[0]; if (!root) throw new Error('檔案裡沒有場景');
  if (g.scenes.length > 1) for (const s of g.scenes) if (s !== root) { s.visible = false; root.add(s); }
  const thumbs = info.images.map((im) => { const v = json.images[im.index].bufferView; if (v == null || im.type === 'KTX2') return null; const w = json.bufferViews[v]; return new Blob([bin.subarray(w.byteOffset || 0, (w.byteOffset || 0) + w.byteLength)], { type: json.images[im.index].mimeType || 'image/png' }); });
  return { root, clips: g.animations, cameras: g.cameras, json, info, thumbs, cut, parser: g.userData?.gltfExtensions?.KHR_materials_variants ? g.parser : null, variants: g.userData?.gltfExtensions?.KHR_materials_variants?.variants?.map((v) => v.name) || [] };
}

async function walkEntry(e, path, out) { if (e.isFile) { const f = await new Promise((ok, no) => e.file(ok, no)); out.push([path + f.name, f]); } else if (e.isDirectory) { const r = e.createReader(); for (;;) { const l = await new Promise((ok, no) => r.readEntries(ok, no)); if (!l.length) break; for (const c of l) await walkEntry(c, path + e.name + '/', out); } } }
export async function filesFromDrop(dt) { const out = [], es = [...dt.items].map((i) => i.webkitGetAsEntry?.()).filter(Boolean), plain = [...dt.files]; if (es.length) for (const e of es) await walkEntry(e, '', out); return out.length ? out : plain.map((f) => [f.name, f]); }
export const filesFromInput = (l) => [...l].map((f) => [f.webkitRelativePath || f.name, f]);

const isGlb = (b) => b.length > 12 && b[0] === 0x67 && b[1] === 0x6c && b[2] === 0x54 && b[3] === 0x46;
/** ZIP 裡的舊式中日文檔名（Shift_JIS、GBK、Big5）。MMD 模型用貼圖清單驗證，其他的挑看起來最不像亂碼的。 */
function unzip(b) {
  const raw = Object.entries(unzipSync(b)).filter(([k]) => !k.endsWith('/') && !k.endsWith('\\') && !k.startsWith('__MACOSX')); if (raw.every(([k]) => /^[\x00-\x7f]*$/.test(k) || /[^\x00-\xff]/.test(k))) return raw;
  const legacy = (k) => /[\x80-\xff]/.test(k) && !/[^\x00-\xff]/.test(k), as = (k, cs) => (legacy(k) ? new TextDecoder(cs, { fatal: true }).decode(Uint8Array.from(k, (c) => c.charCodeAt(0))) : k), mmd = raw.find(([k]) => /\.pm[xd]$/i.test(k)); let refs = [];
  if (mmd) try { refs = texturesOf(readMmd(mmd[1], /pmd$/i.test(mmd[0]))).filter(Boolean).map((t) => t.split(/[\\/]/).pop().toLowerCase()); } catch { /* 之後載入時會說明 */ }
  let best = null; for (const cs of ['utf-8', 'shift_jis', 'gbk', 'big5', 'euc-kr']) try { const names = raw.map(([k]) => as(k, cs)), set = new Set(names.map((n) => n.split(/[\\/]/).pop().toLowerCase())), all = names.join(''), score = refs.filter((r) => set.has(r)).length * 100 - (all.match(/[\uff61-\uff9f\ue000-\uf8ff\u0080-\u00a0]/g) || []).length + (cs === 'utf-8' ? 50 : 0); if (!best || score > best.score) best = { names, score }; } catch { /* 這個編碼解不開 */ }
  return raw.map(([k, v], i) => [best ? best.names[i] : k, v]);
}
/** 把一批檔案分成模型、環境光、圖片、不認得的。模型等到要開時才轉換，因為一包裡可能有很多個。 */
export async function sort(list, renderer) {
  const map = new Map(), res = { models: [], hdr: [], images: [], other: [], packed: false };
  for (const [name, f] of list) { const b = f instanceof Uint8Array ? f : new Uint8Array(await f.arrayBuffer()); if (/\.zip$/i.test(name) && !isGlb(b)) { res.packed = true; for (const [k, v] of unzip(b)) map.set(k.replace(/\\/g, '/'), v); } else map.set(name, b); }
  const base = (k) => k.split('/').pop(), add = (k, load) => res.models.push({ name: base(k), path: k, load }), none = (b) => ({ bytes: b, missing: [] });
  for (const [k, b] of map) {
    // 最近開啟的檔案保留原檔名（例如 .fbx），內容已經是轉好的 GLB，所以先看內容再看副檔名
    if (isGlb(b)) add(k, async () => { const { json, bin } = readGlb(b), ext = json.buffers?.some((x) => x.uri) || json.images?.some((x) => x.uri); return ext ? pack(json, bin, map) : none(b); });
    else if (/\.(glb|vrm)$/i.test(k)) add(k, async () => none((readGlb(b), b)));
    else if (/\.gltf$/i.test(k)) add(k, async () => pack(JSON.parse(new TextDecoder().decode(b)), null, map));
    else if (CONVERT.test(k)) add(k, () => convert(k, b, map, renderer));
    else if (/\.hdr$/i.test(k)) res.hdr.push([base(k), b]); else if (/\.(png|jpe?g|webp)$/i.test(k)) res.images.push([base(k), b]); else res.other.push([base(k), b]);
  }
  if (res.models.length) res.images = []; const a = !res.models.length && res.other.map(([n]) => [n, ADVICE.find(([re]) => re.test(n))]).find(([, x]) => x); res.advice = a ? `${a[0]} ${a[1][1]}` : ''; return res;
}
export function parseHdr(bytes) { const d = new HDRLoader().setDataType(THREE.HalfFloatType).parse(own(bytes)), t = new THREE.DataTexture(d.data, d.width, d.height, THREE.RGBAFormat, d.type); t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.LinearSRGBColorSpace; t.flipY = true; t.needsUpdate = true; return t; }
export function imageTexture(bytes, srgb) { return new Promise((ok, no) => { const u = URL.createObjectURL(new Blob([bytes])), im = new Image(); im.onload = () => { URL.revokeObjectURL(u); const t = new THREE.Texture(im); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; im.onerror = () => no(new Error('圖片讀不出來')); im.src = u; }); }

/** 最近開啟：存在這台裝置的瀏覽器裡，不會上傳。 */
const DB = () => new Promise((ok, no) => { const r = indexedDB.open('glb-viewer', 1); r.onupgradeneeded = () => r.result.createObjectStore('recent', { keyPath: 'name' }); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const run = async (mode, f) => { const d = await DB(); return new Promise((ok, no) => { const q = f(d.transaction('recent', mode).objectStore('recent')); q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error); }); };
export const recent = {
  async list() { try { return (await run('readonly', (s) => s.getAll())).sort((a, b) => b.at - a.at); } catch { return []; } },
  async add(name, blob) { try { if (blob.size > 150e6) return; await run('readwrite', (s) => s.put({ name, bytes: blob, size: blob.size, at: Date.now() })); let sum = 0, i = 0; for (const r of await this.list()) if ((sum += r.size) > 400e6 || ++i > 8) await run('readwrite', (s) => s.delete(r.name)); } catch { /* 存不下就算了 */ } },
  async clear() { try { await run('readwrite', (s) => s.clear()); } catch { /* 同上 */ } },
};
