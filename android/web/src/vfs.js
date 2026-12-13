// 模型檔案系統：解壓 zip（含 Shift_JIS / GBK 等舊編碼檔名偵測）、IndexedDB 保存、貼圖路徑解析。
import { inflateSync } from 'fflate';
import { MMDParser } from 'three/examples/jsm/libs/mmdparser.module.js';

const MODEL_EXT = /\.(pmx|pmd)$/i;
const MOTION_EXT = /\.vmd$/i;
const CHARSETS = ['utf-8', 'shift_jis', 'gbk', 'big5', 'euc-kr'];

// ---------------------------------------------------------------- zip

/** 讀取 zip 中央目錄，回傳 [{raw: Uint8Array 名稱位元組, utf8: bool, data: () => Uint8Array}] */
function readZipEntries(u8) {
  const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
  let eocd = -1;
  for (let i = u8.length - 22; i >= Math.max(0, u8.length - 22 - 65535); i--) {
    if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error('不是有效的 zip 檔（若是 rar / 7z 請先轉成 zip）');
  const count = dv.getUint16(eocd + 10, true);
  let p = dv.getUint32(eocd + 16, true);
  if (p === 0xffffffff) throw new Error('暫不支援 zip64 格式');
  const out = [];
  for (let n = 0; n < count; n++) {
    if (dv.getUint32(p, true) !== 0x02014b50) throw new Error('zip 中央目錄損壞');
    const flags = dv.getUint16(p + 8, true);
    const method = dv.getUint16(p + 10, true);
    const csize = dv.getUint32(p + 20, true);
    const usize = dv.getUint32(p + 24, true);
    const nlen = dv.getUint16(p + 28, true);
    const elen = dv.getUint16(p + 30, true);
    const clen = dv.getUint16(p + 32, true);
    const local = dv.getUint32(p + 42, true);
    const raw = u8.subarray(p + 46, p + 46 + nlen);
    p += 46 + nlen + elen + clen;
    if (raw.length === 0 || raw[raw.length - 1] === 0x2f || raw[raw.length - 1] === 0x5c) continue; // 資料夾
    const enc = (flags & 1) !== 0;
    out.push({
      raw, utf8: (flags & 0x800) !== 0, encrypted: enc,
      data() {
        if (enc) throw new Error('不支援加密（有密碼）的壓縮檔');
        const ln = dv.getUint16(local + 26, true), le = dv.getUint16(local + 28, true);
        const start = local + 30 + ln + le;
        const body = u8.subarray(start, start + csize);
        if (method === 0) return body.slice();
        if (method === 8) return inflateSync(body, { out: new Uint8Array(usize) });
        throw new Error('不支援的壓縮方式 ' + method + '（請用一般 zip 格式重新壓縮）');
      },
    });
  }
  return out;
}

export function normPath(p) {
  const parts = [];
  for (const s of p.replace(/\\/g, '/').split('/')) {
    if (!s || s === '.') continue;
    if (s === '..') parts.pop(); else parts.push(s);
  }
  return parts.join('/');
}
const dirname = (p) => (p.includes('/') ? p.slice(0, p.lastIndexOf('/')) : '');
const basename = (p) => p.slice(p.lastIndexOf('/') + 1);

/** 讀取 PMX/PMD 的貼圖清單（用於判斷檔名編碼、預覽名稱） */
export function readModelInfo(u8, name) {
  const parser = new MMDParser.Parser();
  const buf = u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength);
  const isPmd = /\.pmd$/i.test(name);
  const data = isPmd ? parser.parsePmd(buf, true) : parser.parsePmx(buf, true);
  let textures = [];
  if (isPmd) {
    for (const m of data.materials) {
      if (m.fileName) textures.push(...m.fileName.split('*'));
    }
    for (const t of data.toonTextures || []) textures.push(t.fileName);
  } else {
    textures = data.textures.slice();
  }
  return {
    modelName: data.metadata.modelName || data.metadata.englishModelName || '',
    textures: textures.filter(Boolean),
  };
}

function decodeNames(entries, charset) {
  const dec = new TextDecoder(charset, { fatal: true });
  const utf = new TextDecoder('utf-8');
  return entries.map((e) => normPath(e.utf8 ? utf.decode(e.raw) : dec.decode(e.raw)));
}

/** 解壓 zip 成 {path: Uint8Array}，自動挑選讓 PMX 貼圖對得上的檔名編碼 */
/** 只看 zip 的目錄與第一個模型檔的名稱（不解壓貼圖）：列出內建模型時用，省時間與記憶體 */
export function peekZip(u8, fallbackName) {
  const entries = readZipEntries(u8);
  const names = zipNames(entries);
  const pmx = names.map((n, i) => [n, i]).filter(([n]) => n && MODEL_EXT.test(n) && !n.startsWith('__MACOSX/')).sort((a, b) => (a[0] < b[0] ? -1 : 1));
  if (!pmx.length) return null;
  const variants = pmx.map(([p]) => ({ path: p, name: basename(p).replace(MODEL_EXT, '') }));
  let name = fallbackName;
  try { name = readModelInfo(entries[pmx[0][1]].data(), pmx[0][0]).modelName || fallbackName; } catch (_) { }
  return { name: name || variants[0].name, variants };
}

export function unpackZip(u8) {
  const entries = readZipEntries(u8);
  const names = zipNames(entries);
  const files = {};
  entries.forEach((e, i) => {
    const n = names[i];
    if (!n || n.startsWith('__MACOSX/') || basename(n).startsWith('._')) return;
    files[n] = e.data();
  });
  return files;
}

/** 判斷 zip 檔名的編碼並解碼 */
function zipNames(entries) {
  const ascii = entries.every((e) => e.utf8 || e.raw.every((b) => b < 0x80));
  let candidates = [];
  for (const cs of ascii ? ['utf-8'] : CHARSETS) {
    try { candidates.push({ cs, names: decodeNames(entries, cs) }); } catch (_) { /* 此編碼無法解碼 */ }
  }
  if (!candidates.length) candidates.push({ cs: 'latin1', names: decodeNames(entries, 'latin1') });

  if (candidates.length > 1) {
    // 用模型貼圖清單打分：哪個編碼解出的檔名最能對上 PMX 內的貼圖路徑
    const extOf = (e) => String.fromCharCode(...e.raw.slice(-4)).toLowerCase();
    const modelIdx = entries.findIndex((e) => extOf(e) === '.pmx' || extOf(e) === '.pmd');
    if (modelIdx >= 0) {
      let refs = [];
      try { refs = readModelInfo(entries[modelIdx].data(), 'model' + extOf(entries[modelIdx])).textures; } catch (_) { }
      let best = null;
      for (const c of candidates) {
        const set = new Set(c.names.map((n) => n.toLowerCase()));
        const bases = new Set(c.names.map((n) => basename(n).toLowerCase()));
        const dir = dirname(c.names[modelIdx]);
        let score = 0;
        for (const r of refs) {
          const full = normPath((dir ? dir + '/' : '') + r).toLowerCase();
          if (set.has(full)) score += 2; else if (bases.has(basename(normPath(r)).toLowerCase())) score += 1;
        }
        if (!best || score > best.score) best = { c, score };
      }
      candidates = [best.c];
    }
  }
  return candidates[0].names;
}

// ---------------------------------------------------------------- IndexedDB

let dbp = null;
function db() {
  if (!dbp) {
    dbp = new Promise((resolve, reject) => {
      const req = indexedDB.open('mmd-pet', 1);
      req.onupgradeneeded = () => {
        const d = req.result;
        d.createObjectStore('models', { keyPath: 'id' });
        d.createObjectStore('motions', { keyPath: 'id' });
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }
  return dbp;
}
async function tx(store, mode, fn) {
  const d = await db();
  return new Promise((resolve, reject) => {
    const t = d.transaction(store, mode);
    const s = t.objectStore(store);
    const r = fn(s);
    t.oncomplete = () => resolve(r && 'result' in r ? r.result : undefined);
    t.onerror = () => reject(t.error);
    t.onabort = () => reject(t.error || new Error('儲存空間不足或寫入失敗'));
  });
}
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

/** 模型清單（只取摘要，不含檔案內容） */
export async function listModels() {
  const all = (await tx('models', 'readonly', (s) => s.getAll())) || [];
  return all.map(({ id, name, variants, created }) => ({ id, name, variants, created, builtin: false }))
    .sort((a, b) => a.created - b.created);
}
export async function getModelFiles(id) {
  const rec = await tx('models', 'readonly', (s) => s.get(id));
  return rec ? rec.files : null;
}
export const deleteModel = (id) => tx('models', 'readwrite', (s) => s.delete(id));
export async function listMotions() {
  const all = (await tx('motions', 'readonly', (s) => s.getAll())) || [];
  return all.map(({ id, name, created }) => ({ id, name, created })).sort((a, b) => a.created - b.created);
}
export async function getMotion(id) {
  const rec = await tx('motions', 'readonly', (s) => s.get(id));
  return rec ? rec.blob : null;
}
export const deleteMotion = (id) => tx('motions', 'readwrite', (s) => s.delete(id));

/** 由檔案集合建立模型記錄 */
export function buildModelRecord(files, fallbackName) {
  const paths = Object.keys(files);
  const pmx = paths.filter((p) => MODEL_EXT.test(p)).sort();
  if (!pmx.length) return null;
  const variants = pmx.map((p) => ({ path: p, name: basename(p).replace(MODEL_EXT, '') }));
  let name = fallbackName;
  try { name = readModelInfo(files[pmx[0]], pmx[0]).modelName || fallbackName; } catch (_) { }
  const blobs = {};
  for (const p of paths) if (!MOTION_EXT.test(p)) blobs[p] = new Blob([files[p]]);
  return { id: uid(), name: name || variants[0].name, variants, created: Date.now(), files: blobs };
}

/**
 * 匯入使用者選取的檔案：zip（模型 / 動作）、散裝 pmx + 貼圖、vmd。
 * @returns {{models: string[], motions: string[]}} 新增的 id
 */
export async function importFiles(fileList, onStatus = () => { }) {
  const res = { models: [], motions: [] };
  const loose = {};
  for (const f of fileList) {
    const lower = f.name.toLowerCase();
    onStatus('讀取 ' + f.name);
    const u8 = new Uint8Array(await f.arrayBuffer());
    if (lower.endsWith('.zip')) {
      onStatus('解壓 ' + f.name);
      const files = unpackZip(u8);
      for (const p of Object.keys(files)) {
        if (MOTION_EXT.test(p)) res.motions.push(await saveMotion(new Blob([files[p]]), basename(p).replace(MOTION_EXT, '')));
      }
      const rec = buildModelRecord(files, f.name.replace(/\.zip$/i, ''));
      if (rec) { await tx('models', 'readwrite', (s) => s.put(rec)); res.models.push(rec.id); }
    } else if (MOTION_EXT.test(lower)) {
      res.motions.push(await saveMotion(new Blob([u8]), f.name.replace(MOTION_EXT, '')));
    } else {
      loose[f.name] = u8;
    }
  }
  if (Object.keys(loose).length) {
    const rec = buildModelRecord(loose, '');
    if (!rec) throw new Error('沒有找到 .pmx / .pmd 模型檔（散裝匯入需同時選取模型與貼圖）');
    await tx('models', 'readwrite', (s) => s.put(rec));
    res.models.push(rec.id);
  }
  if (!res.models.length && !res.motions.length) throw new Error('壓縮檔內沒有 .pmx / .pmd / .vmd 檔');
  return res;
}
async function saveMotion(blob, name) {
  const rec = { id: uid(), name, blob, created: Date.now() };
  await tx('motions', 'readwrite', (s) => s.put(rec));
  return rec.id;
}

// ---------------------------------------------------------------- 路徑解析

const WHITE_PNG = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/58BAAT/Av8ZtV/0AAAAAElFTkSuQmCC';
const BLACK_PNG = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==';

/**
 * 建立虛擬路徑解析器：'vfs:' 開頭的網址轉成 blob URL，大小寫 / 反斜線不敏感，找不到時以檔名比對。
 * @param {Record<string, Blob>} files
 */
export function createResolver(files) {
  const exact = new Map();
  const byLower = new Map();
  const byBase = new Map();
  const byStem = new Map();
  const stem = (p) => basename(p).toLowerCase().replace(/\.[^.]+$/, '');
  for (const p of Object.keys(files)) {
    exact.set(p, p);
    byLower.set(p.toLowerCase(), p);
    const b = basename(p).toLowerCase();
    if (!byBase.has(b)) byBase.set(b, p);
    if (!byStem.has(stem(p))) byStem.set(stem(p), p);
  }
  const urls = new Map();
  const missing = new Set();
  const urlOf = (p) => {
    if (!urls.has(p)) urls.set(p, URL.createObjectURL(files[p]));
    return urls.get(p);
  };
  return {
    missing,
    resolve(url) {
      if (!url.startsWith('vfs:')) return url;
      let rel = url.slice(4);
      try { rel = decodeURI(rel); } catch (_) { }
      rel = normPath(rel);
      // 依序：完全相符 → 忽略大小寫 → 只比對檔名 → 忽略副檔名（有些模型 .png 實為 .bmp 等）
      const hit = exact.get(rel) || byLower.get(rel.toLowerCase())
        || byBase.get(basename(rel).toLowerCase()) || byStem.get(stem(rel));
      if (hit) return urlOf(hit);
      missing.add(rel);
      return /\.spa$/i.test(rel) ? BLACK_PNG : WHITE_PNG;
    },
    dispose() { for (const u of urls.values()) URL.revokeObjectURL(u); urls.clear(); },
  };
}

export { dirname, basename };
