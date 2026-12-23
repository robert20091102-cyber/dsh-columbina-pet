// 瘦身：合併重複、減面、縮貼圖、量化、壓縮。用 glTF Transform，在瀏覽器裡完成。Draco 檔由呼叫端先解開再傳進來。
import { WebIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, weld, simplify, quantize, reorder } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import { blobOf } from './out.js';

async function shrink(tex, max, webp, isData) {
  const src = tex.getImage(); if (!src || tex.getMimeType() === 'image/ktx2') return; const bmp = await new Promise((ok, no) => { const u = URL.createObjectURL(new Blob([src], { type: tex.getMimeType() })), im = new Image(); im.onload = () => { URL.revokeObjectURL(u); ok(im); }; im.onerror = no; im.src = u; });
  const k = Math.min(1, max / Math.max(bmp.width, bmp.height)); if (k === 1 && !webp) return; const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(bmp.width * k)); c.height = Math.max(1, Math.round(bmp.height * k)); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(bmp, 0, 0, c.width, c.height);
  const type = webp ? 'image/webp' : tex.getMimeType(), b = await blobOf(c, type, isData ? 0.94 : 0.86); if (b.type !== type) return; if (k === 1 && b.size >= src.byteLength) return; tex.setImage(new Uint8Array(await b.arrayBuffer())).setMimeType(type); if (tex.getURI()) tex.setURI('');
}
export async function slim(bytes, { ratio, texture, webp, mode }, step) {
  step('讀取檔案'); const io = new WebIO().registerExtensions(ALL_EXTENSIONS); await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]); const deps = { 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder };
  io.registerDependencies(deps);
  const doc = await io.readBinary(bytes); doc.setLogger({ debug() {}, info() {}, warn() {}, error: console.error }); for (const e of doc.getRoot().listExtensionsUsed()) if (/draco|meshopt/.test(e.extensionName)) e.dispose();
  step('合併重複資料'); await doc.transform(dedup({ keepUniqueNames: true }), weld(), prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }));
  if (ratio < 1) { step('減面'); await doc.transform(simplify({ simplifier: MeshoptSimplifier, ratio, error: ratio < 0.3 ? 0.02 : 0.005, lockBorder: false })); }
  const data = new Set(); for (const m of doc.getRoot().listMaterials()) for (const t of [m.getNormalTexture(), m.getMetallicRoughnessTexture(), m.getOcclusionTexture()]) if (t) data.add(t);
  const T = doc.getRoot().listTextures(); let i = 0; for (const t of T) { step(`貼圖 ${++i} / ${T.length}`); await shrink(t, texture || 1e9, webp, data.has(t)); } if (webp && T.some((t) => t.getMimeType() === 'image/webp')) doc.createExtension(ALL_EXTENSIONS.find((E) => E.EXTENSION_NAME === 'EXT_texture_webp')).setRequired(true);
  if (mode !== 'none') { step('壓縮網格'); if (mode === 'meshopt') { await doc.transform(reorder({ encoder: MeshoptEncoder, target: 'size' })); } await doc.transform(quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeTexcoord: 14, quantizeColor: 12 })); if (mode === 'meshopt') doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE }); }
  step('寫出檔案'); return io.writeBinary(doc);
}
