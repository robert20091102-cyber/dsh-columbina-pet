// 輸出：截圖、四視圖、環繞影片、修改後的 GLB、存檔。
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import * as TexUtils from 'three/examples/jsm/utils/WebGLTextureUtils.js';
import { zipSync } from 'three/examples/jsm/libs/fflate.module.js';
import { isApp, saveNative, share } from './native.js';
import { toast } from './ui.js';
import { shrunk } from './shade.js';
const hosted = !!globalThis.claude?.use, cap = hosted ? globalThis.claude.use('downloads') : null;
const REASON = { declined: '已取消存檔', rate_limited: '上一個存檔視窗還開著，稍等再試', too_large: '檔案太大，這裡存不了', host_unavailable: '這個 App 不能存檔，請改用電腦的瀏覽器開啟' };
/** 存檔。放在 claude.ai 上時走平台的存檔功能，它不收 .glb，所以改包成 .zip。 */
export async function save(filename, blob) {
  if (isApp) { const id = await saveNative(filename, blob); toast(`已存到「下載」：${filename}`, '', ['分享', () => share(id)]); return ''; }
  if (!hosted) { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = filename; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60e3); return '已存成 ' + filename; }
  const d = await cap; if (!d) throw new Error('目前這個檢視方式不能存檔'); let name = filename, data = blob;
  if (/\.glb$/.test(name)) { data = new Blob([zipSync({ [filename]: new Uint8Array(await blob.arrayBuffer()) }, { level: 0 })]); name += '.zip'; }
  try { await d.save({ filename: name, data }); return '已存成 ' + name; } catch (e) { throw new Error(REASON[e.code] || '存檔沒有成功'); }
}
const blobOf = (c, type = 'image/png', q) => new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(new Error('圖片產生失敗，請改用較小的尺寸'))), type, q));

/** 以指定尺寸重畫一張，畫完還原。labels 會把標註一起畫上去。 */
function render(V, w, h, { clear, overlay }, paint) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), old = [V.scale, V.q]; V.best(); V.resize(w, h, 1);
  try { V.draw(clear, overlay); g.drawImage(V.canvas, 0, 0, w, h); paint?.(g, w, h); } finally { [V.scale, V.q] = old; V.resize(); } return c;
}
export async function shot(V, { w, h, clear, overlay }, labels) {
  const max = V.r.capabilities.maxTextureSize; if (Math.max(w, h) > max) throw new Error(`這台裝置最大只能輸出 ${max} px`);
  return blobOf(render(V, w, h, { clear, overlay }, overlay ? labels : null));
}
export async function sheet(V, size, names) {
  const c = document.createElement('canvas'); c.width = size * 2; c.height = size * 2; const g = c.getContext('2d'), keep = { p: V.cam.position.clone(), t: V.orbit.target.clone(), z: V.cam.zoom, oh: V.orthoH }; let i = 0;
  const w0 = V.w, h0 = V.h; for (const [n, d] of names) { V.w = size; V.h = size; V.fit(V.box, V.dir(...d), true); g.drawImage(render(V, size, size, { overlay: false }), (i % 2) * size, (i >> 1) * size); g.font = `700 ${size / 26}px "Noto Sans TC",sans-serif`; const x = (i % 2) * size + size / 30, y = (i >> 1) * size + size / 15; g.lineWidth = size / 160; g.strokeStyle = 'rgba(0,0,0,.55)'; g.strokeText(n, x, y); g.fillStyle = '#fff'; g.fillText(n, x, y); i++; }
  V.w = w0; V.h = h0; V.cam.position.copy(keep.p); V.orbit.target.copy(keep.t); V.cam.zoom = keep.z; V.orthoH = keep.oh; V.lens(); V.orbit.update(); V.touch(3); return blobOf(c, 'image/jpeg', 0.93);
}
/** 環繞一圈並錄成影片。逐格定時送出，畫面慢的裝置影片也不會變快。 */
export async function turntable(V, { seconds, size, step, signal }) {
  const type = ['video/mp4;codecs=avc1.640028', 'video/webm;codecs=vp9', 'video/webm'].find((t) => globalThis.MediaRecorder?.isTypeSupported(t)); if (!type) throw new Error('這個瀏覽器不能錄影，請改用 Chrome 或 Edge');
  const [w, h] = size, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), st = c.captureStream(30), rec = new MediaRecorder(st, { mimeType: type, videoBitsPerSecond: 16e6 }), parts = []; rec.ondataavailable = (e) => e.data.size && parts.push(e.data);
  const p0 = V.cam.position.clone(), T = V.orbit.target.clone(), off = p0.clone().sub(T), up = new THREE.Vector3(0, 1, 0), done = new Promise((ok) => { rec.onstop = ok; }); V.busy = true; V.best(); V.resize(w, h, 1); const t0 = performance.now(); let prev = 0; rec.start();
  try { for (;;) { const t = (performance.now() - t0) / 1000; if (t >= seconds || signal.aborted) break; V.cam.position.copy(off).applyAxisAngle(up, (t / seconds) * Math.PI * 2).add(T); V.cam.lookAt(T); for (const f of V.before) if (f(t - prev)) V.posed(); prev = t; V.draw(false, false); g.drawImage(V.canvas, 0, 0); step(t / seconds); await new Promise(requestAnimationFrame); } } finally { rec.stop(); await done; st.getTracks().forEach((x) => x.stop()); V.busy = false; V.cam.position.copy(p0); V.resize(); V.orbit.update(); }
  if (signal.aborted) throw new Error('已取消錄影'); return { blob: new Blob(parts, { type: type.split(';')[0] }), ext: type.includes('mp4') ? 'mp4' : 'webm' };
}
/** 匯出目前的模型。呼叫端要先還原原始材質與爆炸圖位移。 */
export async function exportGlb(V, root, clips) {
  const ex = new GLTFExporter(); ex.setTextureUtils?.({ decompress: (t, m) => TexUtils.decompress(t, m, V.r) });
  // 載入時多出來的外層群組不寫進檔案，不然每匯出一次就會多包一層
  root.updateMatrix(); const plain = root.matrix.equals(new THREE.Matrix4()) && !root.isMesh, kids = [...root.children], top = plain ? new THREE.Scene() : root, keep = root.userData;
  if (plain) { top.name = root.name; for (const k of kids) k.parent = top; top.children = kids; } root.userData = {};
  // 顯示時縮小過的貼圖，匯出前換回原尺寸
  const swapped = new Map(); root.traverse((o) => { if (o.isMesh) for (const m of [o.material].flat()) for (const k in m) if (m[k]?.isTexture && shrunk.has(m[k].source)) swapped.set(m[k].source, m[k].source.data); });
  try { for (const s of swapped.keys()) s.data = await createImageBitmap(shrunk.get(s).blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); return new Uint8Array(await ex.parseAsync(top, { binary: true, trs: true, animations: clips, onlyVisible: false, maxTextureSize: 8192 })); } finally { for (const [s, d] of swapped) { if (s.data !== d) s.data.close?.(); s.data = d; } root.userData = keep; if (plain) for (const k of kids) k.parent = root; }
}
export { blobOf };
