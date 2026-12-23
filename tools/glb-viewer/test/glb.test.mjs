// 檔案層測試，不需要瀏覽器：npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { readGlb, writeGlb, pack, imageSize, analyse, review } from '../src/glb.js';
const file = (p) => readFileSync(new URL(p, import.meta.url)), pump = file('./fixtures/pump-unit.glb'), rin = file('./fixtures/rin.glb'), info = (b) => { const { json, bin } = readGlb(b); return analyse(json, bin, b.length); };
const tri = (extra = {}) => ({ asset: { version: '2.0' }, buffers: [{ byteLength: 36 }], bufferViews: [{ buffer: 0, byteLength: 36 }], accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [0, 0, 0], max: [1, 1, 0] }], meshes: [{ name: 'T', primitives: [{ attributes: { POSITION: 0 } }] }], nodes: [{ mesh: 0, name: 'T' }], scenes: [{ nodes: [0] }], ...extra });
const pts = (...a) => new Uint8Array(new Float32Array(a).buffer);

test('讀寫 GLB 不改變內容', () => { const a = readGlb(pump), b = readGlb(writeGlb(a.json, a.bin)); assert.deepEqual(b.json, a.json); assert.equal(Buffer.compare(b.bin, a.bin), 0); });
test('不是 GLB、舊版與截斷的檔案會說明原因', () => {
  assert.throws(() => readGlb(new Uint8Array(40)), /不是 GLB/); assert.throws(() => readGlb(pump.subarray(0, 9000)), /不完整/);
  const old = Uint8Array.from(pump.subarray(0, 64)); old[4] = 1; assert.throws(() => readGlb(old), /第 1 版/);
});
test('外部檔案收進同一個 GLB', () => {
  const j = tri({ images: [{ uri: 'tex/a%20b.png' }, { uri: 'gone.png' }], textures: [{ source: 0 }], buffers: [{ byteLength: 36, uri: 'a.bin' }] }), png = Uint8Array.from(Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8Dwn4GBgQEADgMCAXxTjswAAAAASUVORK5CYII=', 'base64')), bin = pts(0, 0, 0, 1, 0, 0, 0, 1, 0);
  const r = pack(j, new Uint8Array(0), new Map([['x/a.bin', bin], ['x/tex/a b.png', png]])), o = readGlb(r.bytes); assert.deepEqual(r.missing, ['gone.png']); assert.ok(o.json.images.every((i) => i.uri === undefined && i.bufferView != null));
  const v = o.json.bufferViews[o.json.images[0].bufferView]; assert.equal(Buffer.compare(o.bin.subarray(v.byteOffset, v.byteOffset + v.byteLength), png), 0); assert.equal(j.images[0].uri, 'tex/a%20b.png', '不改動輸入');
});
test('從檔頭讀貼圖尺寸', () => { const { json, bin } = readGlb(pump); for (const im of json.images) { const v = json.bufferViews[im.bufferView], s = imageSize(bin.subarray(v.byteOffset, v.byteOffset + v.byteLength)); assert.deepEqual([s.type, s.w, s.h], ['WebP', 1024, 1024]); } assert.equal(imageSize(new Uint8Array(40)), null); });
test('統計靜態模型', () => { const a = info(pump); assert.deepEqual([a.tris, a.draws, a.materials, a.textures, a.clips], [36646, 7, 3, 6, 0]); assert.equal(a.bytes.mesh + a.bytes.image + a.bytes.anim + a.bytes.other, a.total); });
test('統計角色與動作', () => { const a = info(rin); assert.equal(a.clips, 12); assert.ok(a.joints > 0 && a.bytes.anim > 0); });
test('頂點色 Alpha 造成的透明會提出警告', () => assert.ok(review(info(rin), 'character').some((r) => /頂點色 Alpha/.test(r.title))));
test('超出標準、零面積與沒有法線', () => {
  const b = writeGlb(tri(), pts(0, 0, 0, 1, 0, 0, 2, 0, 0)), a = info(b), t = review(a, 'desktop').map((r) => r.title).join(); assert.equal(a.degenerate, 1); assert.match(t, /零面積/); assert.match(t, /沒有法線/);
  const big = review({ ...info(pump), tris: 9e6 }, 'mobile'); assert.equal(big[0].level, 'bad'); assert.match(big[0].title, /9,000,000/);
});
test('尺寸單位異常', () => { const a = info(pump); assert.ok(review(a, 'desktop', [900, 1, 1]).some((r) => /900 公尺/.test(r.title))); assert.ok(review(a, 'desktop', [0.01, 0.01, 0.01]).some((r) => /2 公分/.test(r.title))); });
