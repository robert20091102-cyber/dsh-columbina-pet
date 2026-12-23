// Android App 的接口：存檔、複製、從別的 App 開啟檔案、返回鍵。一般網頁沒有 GlbApp，這裡全部略過。
const app = globalThis.GlbApp || null;
export const isApp = !!app;
const CHUNK = 3 * 256 * 1024; // 3 的倍數，各段的 base64 才能直接相接
const b64 = (blob) => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result.slice(r.result.indexOf(',') + 1)); r.onerror = () => no(r.error); r.readAsDataURL(blob); });
/** WebView 不會處理 blob 下載，所以分段交給 App 寫進「下載」資料夾。回傳可分享的代號。 */
export async function saveNative(name, blob) {
  const id = app.saveBegin(name); if (id < 0) throw new Error('沒辦法寫入「下載」資料夾，可能是空間不足');
  try { for (let o = 0; o < blob.size; o += CHUNK) if (!app.saveChunk(id, await b64(blob.slice(o, o + CHUNK)))) throw new Error('存檔中斷，可能是空間不足'); if (!app.saveEnd(id)) throw new Error('存檔沒有成功'); } catch (e) { app.saveAbort(id); throw e; }
  return id;
}
export const share = (id) => app.share(id);
export const copyNative = (t) => app.copy(t);
/** 讀取別的 App 傳來的檔案，格式和拖放相同：[[檔名, 位元組], ...] */
export async function inbox() { if (!app) return []; const out = []; for (const f of JSON.parse(app.takeInbox())) { const r = await fetch(f.url); if (!r.ok) throw new Error(`讀不到 ${f.name}`); out.push([f.name, new Uint8Array(await r.arrayBuffer())]); } return out; }
