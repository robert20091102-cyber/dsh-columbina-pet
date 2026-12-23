// 在真的瀏覽器裡把每個功能跑一遍。用法：node test/browser.mjs [組別...]
// 需要 playwright；截圖存在 .shots/，出錯時先看那裡。
import { createRequire } from 'node:module';
import { readFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import { zipSync } from 'three/examples/jsm/libs/fflate.module.js';
import { Document, WebIO } from '@gltf-transform/core';
import { KHRMaterialsVariants } from '@gltf-transform/extensions';
import { readGlb } from '../src/glb.js';
let chromium; try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { console.error('找不到 playwright，先執行 npm i -D playwright 和 npx playwright install chromium'); process.exit(1); }
const at = (p) => fileURLToPath(new URL(p, import.meta.url)), page0 = new URL('../dist/index.html', import.meta.url).href;
await mkdir(at('../.shots'), { recursive: true });
const pump = await readFile(at('../samples/pump-unit.glb')), rin = await readFile(at('../samples/rin.glb')), draco = await readFile(at('./fixtures/draco-ktx2.glb'));

/** 一個有變形、變體、相機、外部貼圖的小模型。 */
async function toy() {
  const d = new Document(), b = d.createBuffer(), A = (t, x) => d.createAccessor().setType(t).setArray(x).setBuffer(b), pos = new Float32Array([-1, 0, 0, 1, 0, 0, 1, 2, 0, -1, 2, 0]), V = d.createExtension(KHRMaterialsVariants), red = V.createVariant('紅'), blue = V.createVariant('藍');
  const mr = d.createMaterial('red').setBaseColorFactor([1, 0, 0, 1]), mb = d.createMaterial('blue').setBaseColorFactor([0, 0, 1, 1]);
  const p = d.createPrimitive().setMaterial(mr).setIndices(A('SCALAR', new Uint16Array([0, 1, 2, 0, 2, 3]))).setAttribute('POSITION', A('VEC3', pos)).setAttribute('NORMAL', A('VEC3', new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]))).addTarget(d.createPrimitiveTarget('bend').setAttribute('POSITION', A('VEC3', new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0]))));
  p.setExtension('KHR_materials_variants', V.createMappingList().addMapping(V.createMapping().setMaterial(mr).addVariant(red)).addMapping(V.createMapping().setMaterial(mb).addVariant(blue)));
  const m = d.createMesh('Card').addPrimitive(p).setExtras({ targetNames: ['bend'] }).setWeights([0]), cam = d.createCamera('Close').setType('perspective').setYFov(0.6).setZNear(0.1);
  d.createScene('S').addChild(d.createNode('Card').setMesh(m)).addChild(d.createNode('Close').setCamera(cam).setTranslation([0, 1, 5])); return new WebIO().registerExtensions([KHRMaterialsVariants]).writeBinary(d);
}
/** 把 GLB 拆成 .gltf、.bin 與貼圖檔。 */
function split(glb) {
  const { json, bin } = readGlb(glb), j = structuredClone(json), files = {}; j.buffers = [{ byteLength: bin.length, uri: 'scene.bin' }]; files['scene.bin'] = bin.slice();
  j.images.forEach((im, i) => { const v = j.bufferViews[im.bufferView]; im.uri = `textures/圖 ${i}.webp`.replaceAll(' ', '%20'); files[`textures/圖 ${i}.webp`] = bin.slice(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength); delete im.bufferView; }); files['scene.gltf'] = new TextEncoder().encode(JSON.stringify(j)); return files;
}
function hdr(w = 32, h = 16) { const head = new TextEncoder().encode(`#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y ${h} +X ${w}\n`), px = new Uint8Array(w * h * 4); for (let i = 0; i < w * h; i++) px.set(i < (w * h) / 2 ? [90, 140, 255, 129] : [120, 90, 60, 127], i * 4); return Buffer.concat([head, px]); }

const G = {
  async formats(p, T) {
    await T.open('ring.glb', draco); await T.ok('Draco 與 KTX2', () => { const a = glbViewer, o = a.V.meshes()[0], m = a.V.shade.original(o); return a.models[0].name === 'ring.glb' && o.geometry.attributes.position.count > 100 && !!m.map && m.map.image.width === 128; }); await T.shot('ring');
    const f = split(pump); await T.open(Object.entries(f).map(([n, b]) => [n.split('/').pop(), b])); await T.ok('glTF 連同貼圖', () => { const a = glbViewer; return a.models[0].name === 'scene.gltf' || a.models[0].name === 'scene.glb' ? a.V.meshes().length === 7 && !!a.V.meshes().map((m) => a.V.shade.original(m)).find((m) => m.map?.image.width === 1024) : a.models[0].name; });
    await T.open('pack.zip', zipSync(f)); await T.ok('ZIP', () => glbViewer.V.meshes().length === 7);
    const less = { ...f }; delete less['textures/圖 0.webp']; await T.open(Object.entries(less).map(([n, b]) => [n.split('/').pop(), b])); await T.ok('缺貼圖時仍能開啟並提示', () => glbViewer.V.meshes().length === 7 && /找不到 1 個檔案/.test(document.getElementById('toasts').textContent));
    await T.open('bad.glb', pump.subarray(0, 5000)); await T.ok('壞檔不會清掉目前的模型', () => glbViewer.V.meshes().length === 7 && /檔案不完整/.test(document.getElementById('toasts').textContent)); T.errors.length = 0;
    await T.open('sky.hdr', hdr()); await T.ok('HDR 環境光', () => glbViewer.S.env === 'custom' && glbViewer.S.bg === 'env'); await T.shot('hdr');
    await T.open('card.glb', await toy()); await T.ok('變體與相機', () => { const m = glbViewer.models[0]; return m.variants.join() === '紅,藍' && m.cameras.length === 1; });
    await p.getByRole('button', { name: '藍', exact: true }).click(); await p.waitForTimeout(100); await T.ok('切換材質變體', () => glbViewer.V.shade.original(glbViewer.V.meshes()[0]).name === 'blue'); await T.tab('anim'); await p.locator('label:text-is("bend")').waitFor(); await p.locator('.range:has(label:text-is("bend")) input[type=number]').fill('0.5'); await T.ok('表情滑桿', () => glbViewer.V.meshes()[0].morphTargetInfluences[0] === 0.5);
  },
  async recent(p, T) {
    await T.open('ring.glb', draco); await p.getByRole('button', { name: '清除最近開啟的紀錄' }).waitFor(); await p.reload(); await T.ready(); await T.ok('重新整理後打開上次的檔案', () => glbViewer.models[0].name === 'ring.glb');
    await p.getByRole('button', { name: '清除最近開啟的紀錄' }).click(); await p.waitForTimeout(100); await p.reload(); await T.ready(); await T.ok('清除後回到範例', () => glbViewer.models[0].name.includes('泵組'));
  },
  async edit(p, T) {
    await p.locator('#panel .tn .nm', { hasText: 'Pump_West' }).first().click(); await T.ok('從清單選取', () => glbViewer.sel?.name === 'Pump_West');
    await p.locator('#tr-p-y').fill('1.5'); await p.locator('#tr-p-y').press('Enter'); await T.ok('改位置', () => glbViewer.sel.position.y === 1.5); await p.locator('#nm').fill('幫浦'); await p.locator('#nm').press('Enter');
    await T.tab('mat'); await p.locator('#m-roughness-n').fill('0.25'); await p.locator('#m-color').fill('#ff0000'); await p.waitForTimeout(100);
    await T.tab('out'); const a = readGlb(await T.save(() => p.locator('#panel button.main', { hasText: '匯出' }).click(), /-edited\.glb$/)), n = a.json.nodes.find((x) => x.name === '幫浦'), m = a.json.materials.find((x) => x.name === 'M_Skid');
    T.eq('匯出含位置與名稱', n?.translation?.[1], 1.5); T.eq('匯出含材質', [m.pbrMetallicRoughness.roughnessFactor, m.pbrMetallicRoughness.baseColorFactor?.map(Math.round)], [0.25, [1, 0, 0, 1]]); T.eq('匯出沒有多包一層', a.json.scenes[0].nodes.map((i) => a.json.nodes[i].name), ['幫浦']); T.eq('貼圖都在', a.json.images.length, 6);
    for (let i = 0; i < 4; i++) await p.locator('#bUndo').click(); await T.ok('復原到原樣', () => { const o = glbViewer.V.models.getObjectByName('Pump_West'); return !!o && o.position.y === 0 && glbViewer.dirty === false; });
    const same = await T.save(() => p.locator('#panel button.main', { hasText: '匯出' }).click(), /泵組\.glb$/); T.eq('沒改過就輸出原檔', Buffer.compare(same, pump), 0);
    await T.key('0'); await T.still(); const c = await T.mid(); await p.mouse.click(c.x, c.y); await T.ok('在畫面上點選', () => glbViewer.sel?.isMesh === true); await T.key('Delete'); await T.ok('刪除', () => glbViewer.V.meshes().length === 6); await T.key('Control+z'); await T.ok('刪除後復原', () => glbViewer.V.meshes().length === 7);
    await p.mouse.click(c.x, c.y); await T.key('Shift+H'); await T.ok('單獨顯示', () => { let n = 0; glbViewer.V.models.traverseVisible((o) => { if (o.isMesh) n++; }); return n === 1; }); await T.key('Alt+h'); await T.ok('全部顯示', () => { let n = 0; glbViewer.V.models.traverseVisible((o) => { if (o.isMesh) n++; }); return n === 7; });
    await T.key('g'); await T.still(); const g = await p.evaluate(() => { const V = glbViewer.V, o = V.gizmo.object, P = o.getWorldPosition(o.position.clone()), s = V.project(P), q = V.project(P.clone().setY(P.y + V.size * 0.09)); return { s, q, y: o.position.y }; }), box = await p.locator('#view').boundingBox(); await T.shot('gizmo');
    await p.mouse.move(box.x + g.q.x, box.y + g.q.y); await p.waitForTimeout(80); await p.mouse.down(); await p.mouse.move(box.x + g.q.x, box.y + g.q.y - 60, { steps: 6 }); await p.mouse.up(); await T.ok('拖曳移動工具', (y) => glbViewer.sel.position.y > y + 0.01, g.y); await T.key('Control+z'); await T.ok('拖曳可復原', (y) => Math.abs(glbViewer.sel.position.y - y) < 1e-6, g.y);
  },
  async output(p, T) {
    await T.tab('out'); await p.locator('#set-shotSize').selectOption('1920x1080'); await p.locator('#set-shotClear').check(); const png = await T.save(() => p.getByRole('button', { name: '存成 PNG' }).click(), /\.png$/); await T.ok('透明 PNG 的角落與中央', async (b64) => { const i = new Image(); i.src = 'data:image/png;base64,' + b64; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0); return [i.width, i.height, g.getImageData(5, 5, 1, 1).data[3], g.getImageData(960, 540, 1, 1).data[3]].join() === '1920,1080,0,255'; }, png.toString('base64')); await T.file('clear.png', png);
    await T.file('sheet.jpg', await T.save(() => p.getByRole('button', { name: '存成四視圖' }).click(), /四視圖\.jpg$/)); await p.locator('#set-turnSec-n').fill('2'); await p.locator('#set-shotSize').selectOption('view'); const v = await T.save(() => p.getByRole('button', { name: '錄成影片' }).click(), /環繞\.(webm|mp4)$/); await T.file('turn.webm', v); T.true('影片有內容', v.length > 20000);
    await p.locator('#set-slimMode').selectOption('meshopt'); await p.locator('#set-slimTex').selectOption('512'); await p.locator('#sl-r').selectOption('0.5'); await p.getByRole('button', { name: '開始瘦身' }).click(); await p.getByRole('button', { name: '並排比較' }).waitFor({ timeout: 40000 }); const s = await T.save(() => p.getByRole('button', { name: '存檔', exact: true }).click(), /-slim\.glb$/), J = readGlb(s).json; T.true(`瘦身後 ${s.length}，原本 ${pump.length}`, s.length < pump.length * 0.45); T.true('使用 Meshopt', J.extensionsUsed.includes('EXT_meshopt_compression')); T.eq('材質名稱保留', J.materials.map((m) => m.name).sort(), ['M_Cream', 'M_Machine', 'M_Skid']);
    await p.getByRole('button', { name: '並排比較' }).click(); await p.waitForFunction(() => glbViewer.models.length === 2); await T.ok('Meshopt 能讀回來並排', () => glbViewer.models[1].info.tris < glbViewer.models[0].info.tris * 0.7); await T.shot('compare');
  },
  async tools(p, T) {
    const c = await T.mid(); await T.key('m'); await p.mouse.click(c.x - 120, c.y + 20); await p.mouse.move(c.x + 20, c.y); await p.mouse.click(c.x + 100, c.y + 20); await T.ok('量距離', () => glbViewer.marks.rules.length === 1 && glbViewer.marks.rules[0].a.distanceTo(glbViewer.marks.rules[0].b) > 0.1);
    await T.key('n'); await p.mouse.click(c.x, c.y); await p.locator('#pin-0').waitFor(); await p.locator('#pin-0').fill('這裡要加螺絲'); await T.ok('註記報告', () => /1\. 這裡要加螺絲\n {3}- 節點：Pump_West_\w+，材質：M_\w+\n {3}- 位置/.test(glbViewer.marks.report())); await T.shot('marks');
    await p.getByRole('button', { name: '結束加註記' }).click(); const pos0 = await p.evaluate(() => glbViewer.V.meshes().map((m) => m.position.toArray().join()).join()); await p.locator('#explode-n').fill('0.6'); await T.shot('explode'); await T.ok('分開零件', (q) => glbViewer.marks.base?.length > 1 && glbViewer.V.meshes().map((m) => m.position.toArray().join()).join() !== q, pos0); await p.locator('#explode-n').fill('0'); await T.ok('零件歸位', (q) => glbViewer.V.meshes().map((m) => m.position.toArray().join()).join() === q, pos0);
    await p.locator('.seg [data-v=x]').click(); await p.locator('#set-clipAt-n').fill('0.5'); await T.shot('clip'); await p.locator('.seg [data-v=off]').click();
    await p.locator('#view').focus(); await T.key('b'); await p.waitForTimeout(500); await T.shot('walk'); const a = await p.evaluate(() => glbViewer.V.walk.pos.toArray()); await p.keyboard.down('s'); await p.waitForFunction((q) => Math.hypot(glbViewer.V.walk.pos.x - q[0], glbViewer.V.walk.pos.z - q[2]) > 0.3, a, { timeout: 8000 }).catch(() => {}); await p.keyboard.up('s'); await T.ok('走動', (q) => Math.hypot(glbViewer.V.walk.pos.x - q[0], glbViewer.V.walk.pos.z - q[2]) > 0.3, a); await T.key('Escape'); await T.ok('離開走動', () => !glbViewer.V.walk && glbViewer.V.orbit.enabled);
    await T.key('5'); await T.key('1'); await T.still(); await T.ok('正交前視圖', () => glbViewer.V.cam.isOrthographicCamera && Math.abs(glbViewer.V.cam.position.x - glbViewer.V.orbit.target.x) < 0.01); await T.shot('ortho'); await T.key('5'); await T.key('0'); await T.still();
    await p.evaluate(() => { glbViewer.st.set('dof', 2); }); await T.shot('dof'); await T.tab('view'); await p.getByRole('button', { name: '記住目前視角' }).click(); await T.ok('視角書籤', () => glbViewer.views.length === 1 && document.querySelectorAll('.shots img').length === 1);
    await T.tab('mat'); await p.getByRole('button', { name: '查看底色貼圖' }).click(); await p.locator('dialog .sw input').check(); await p.waitForTimeout(100); await p.screenshot({ path: at('../.shots/tex.png') }); await p.getByRole('button', { name: '關閉' }).click();
  },
  async anim(p, T) {
    await p.getByRole('button', { name: 'Rin 與動作' }).click(); await p.waitForFunction(() => glbViewer.models[0]?.name === 'Rin.glb'); await T.idle(); await T.ok('動作自動播放', () => glbViewer.anim.playing && glbViewer.models[0].clips.length === 12); await T.ok('自動用小隊場地模式', () => glbViewer.S.mode === 'field'); await T.key(' '); await T.ok('空白鍵暫停', () => !glbViewer.anim.playing);
    await p.locator('#tl-clip').selectOption({ index: 3 }); const t0 = await p.evaluate(() => (glbViewer.anim.seek(0.2), glbViewer.anim.act.time)); await p.locator('#view').focus(); await T.key('ArrowRight'); await T.ok('前進一格', (t) => Math.abs(glbViewer.anim.act.time - t - 1 / 30) < 0.02, t0); await T.shot('rin');
    await T.tab('out'); await p.evaluate(() => { const a = glbViewer; a.edit(a.V.shade.original(a.V.meshes()[0]), 'x', 'roughness', 0.5); a.refresh('out'); }); const g = readGlb(await T.save(() => p.locator('#panel button.main', { hasText: '匯出' }).click(), /-edited\.glb$/)).json; T.eq('匯出後動作與骨架都在', [g.animations.length, g.skins.length > 0], [12, true]); await T.file('rin-edited.glb', T.last); await T.ok('匯出後姿勢與模式不變', () => glbViewer.S.mode === 'field' && Math.abs(glbViewer.anim.act.time - 0.23) < 0.05);
    const J = readGlb(rin), bare = structuredClone(J.json); delete bare.animations; const { writeGlb } = await import('../src/glb.js'); await T.open('bare.glb', writeGlb(bare, J.bin), true); await T.ok('沒有動作的角色', () => glbViewer.models[0].clips.length === 0 && document.getElementById('timeline').hidden);
    await T.tab('anim'); const fc = p.waitForEvent('filechooser'); await p.getByRole('button', { name: '從檔案加入動作' }).click(); await (await fc).setFiles({ name: 'rin.glb', mimeType: '', buffer: rin }); await p.waitForFunction(() => glbViewer.models[0].clips.length === 12); await T.ok('借用別的檔案的動作', () => glbViewer.anim.playing);
  },
  async phone(p, T) {
    await T.wide('手機直向'); await T.shot('phone'); await T.tab('light'); await T.shot('phone-light'); await T.tab('light'); await T.ok('再點一次收合面板', () => document.getElementById('app').classList.contains('folded')); await T.shot('phone-folded'); await T.tab('scene'); await p.getByRole('button', { name: 'Rin 與動作' }).click(); await p.waitForFunction(() => glbViewer.models[0]?.name === 'Rin.glb'); await T.idle(); await T.wide('手機加時間軸'); await T.shot('phone-anim'); await p.locator('#tools [data-k=walk]').click(); await p.waitForTimeout(300); await T.shot('phone-walk'); await T.ok('手機有走動搖桿', () => !document.getElementById('stick').hidden);
  },
  async tablet(p, T) { await T.wide('平板'); await T.shot('tablet'); for (const t of ['scene', 'view', 'light', 'mat', 'anim', 'tool', 'check', 'out']) { await T.tab(t); await T.wide('平板 ' + t); } },
  async dark(p, T) { await T.tab('check'); await T.shot('dark'); await p.locator('#bHelp').click(); await p.waitForTimeout(100); await p.screenshot({ path: at('../.shots/dark-help.png') }); },
};
const OPT = { phone: { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 }, tablet: { viewport: { width: 820, height: 1000 }, hasTouch: true }, dark: { colorScheme: 'dark' } };

const pick = process.argv.slice(2), names = Object.keys(G).filter((n) => !pick.length || pick.includes(n)); let bad = 0, good = 0;
// 每條線開自己的瀏覽器：共用一個的話，軟體繪圖會互相排隊
const launch = () => chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], env: { ...process.env, LANG: 'C.UTF-8', LC_ALL: 'C.UTF-8' } });
async function group(b, name) {
  const ctx = await b.newContext({ viewport: { width: 1000, height: 640 }, acceptDownloads: true, ...OPT[name] }), p = await ctx.newPage(), log = [], errors = [], t0 = Date.now(); p.setDefaultTimeout(40000);
  p.on('pageerror', (e) => errors.push(e.stack)); p.on('console', (m) => { if (m.type() === 'error' && !/ERR_|fonts/.test(m.text())) errors.push(m.text()); });
  const pass = (n, ok, x = '') => { log.push(`${ok ? '  ok ' : '  錯 '} ${n}${ok ? '' : ' ' + x}`); ok ? good++ : bad++; };
  const T = { errors, last: null,
    ready: async () => { await p.waitForFunction(() => globalThis.glbViewer?.ready); await p.evaluate(async () => { glbViewer.V.noAo = true; await glbViewer.ready; }); }, idle: () => p.waitForFunction(() => document.getElementById('busy').hidden),
    open: async (n, buf, force) => { const l = Array.isArray(n) ? n : [[n, buf]]; await p.locator('#fOpen').setInputFiles(l.map(([name, x]) => ({ name, mimeType: '', buffer: Buffer.from(x) }))); if (force) await p.getByRole('button', { name: '直接開啟' }).click(); await p.waitForTimeout(80); await T.idle(); },
    ok: async (n, f, a) => { const r = await p.evaluate(f, a).catch((e) => e.message); pass(n, r === true, JSON.stringify(r)); }, eq: (n, x, y) => { try { assert.deepEqual(x, y); pass(n, true); } catch { pass(n, false, `${JSON.stringify(x)} ≠ ${JSON.stringify(y)}`); } }, true: (n, v) => pass(n, !!v),
    tab: async (t) => { await p.locator(`#tabs [data-t=${t}]`).click(); }, key: async (k) => { await p.evaluate(() => document.activeElement?.blur()); await p.keyboard.press(k); await p.waitForTimeout(60); }, mid: async () => { const q = await p.locator('#view').boundingBox(); return { x: q.x + q.width / 2, y: q.y + q.height / 2 }; },
    save: async (f, re) => { const w = p.waitForEvent('download', { timeout: 40000 }); await f(); const d = await w; pass('檔名 ' + d.suggestedFilename(), re.test(d.suggestedFilename())); await T.idle(); return (T.last = await readFile(await d.path())); }, file: async (n, x) => (await import('node:fs/promises')).writeFile(at('../.shots/' + n), x),
    shot: async (n) => { await p.evaluate(() => { const V = glbViewer.V; V.scale = 1; V.resize(); V.draw(); }); await p.waitForTimeout(80); await p.screenshot({ path: at(`../.shots/${n}.png`) }); },
    still: () => p.waitForFunction(() => !glbViewer.V.fly),
    wide: (n) => T.ok(n + '沒有水平溢出', () => { const w = innerWidth, l = []; if (document.documentElement.scrollWidth > w) l.push('page'); const q = document.getElementById('panel'); if (q.scrollWidth > q.clientWidth + 1) l.push('panel'); return l.length ? l : true; }),
  };
  try { await p.goto(page0); await T.ready(); await G[name](p, T); } catch (e) { pass('中斷', false, e.message.split('\n').slice(0, 6).join(' | ') + (e.stack.match(/browser\.mjs:\d+:\d+/) || [''])[0]); await p.screenshot({ path: at(`../.shots/fail-${name}.png`) }).catch(() => {}); }
  if (errors.length) pass('沒有錯誤訊息', false, [...new Set(errors)].slice(0, 4).join('\n').slice(0, 1200)); await ctx.close(); console.log(`${name}（${((Date.now() - t0) / 1000).toFixed(1)} 秒）\n${log.join('\n')}`);
}
const q = [...names]; await Promise.all(Array.from({ length: Math.min(3, q.length) }, async () => { const b = await launch(); while (q.length) await group(b, q.shift()); await b.close(); })); console.log(`\n${good} 項通過，${bad} 項失敗`); process.exit(bad ? 1 : 0);
