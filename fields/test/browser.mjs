// 真瀏覽器驗收：用鍵盤、滑鼠、觸控事件實際操作 dist/index.html。
// node test/browser.mjs [截圖資料夾]；playwright 由環境提供。
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import assert from 'node:assert/strict';
const require = createRequire(import.meta.url); let pw;
try { pw = require('playwright'); } catch { pw = createRequire(process.execPath.replace(/bin\/node$/, 'lib/node_modules/'))('playwright'); }
const { chromium } = pw;
const out = process.argv[2] || new URL('../.shots', import.meta.url).pathname; mkdirSync(out, { recursive: true });
const url = new URL('../dist/index.html', import.meta.url).href;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const errors = [];
async function page(o = {}, opt = {}) {
  const c = await b.newContext({ viewport: { width: 720, height: 405 }, permissions: ['clipboard-read', 'clipboard-write'], ...o }), p = await c.newPage();
  p.on('pageerror', (e) => errors.push(e.message)); p.on('console', (m) => m.type() === 'error' && !/Failed to load resource/.test(m.text()) && errors.push(m.text().slice(0, 200)));
  await p.addInitScript((v) => { if (!localStorage.getItem('squad-fields.test.v1')) localStorage.setItem('squad-fields.test.v1', JSON.stringify({ opt: v })); }, { sound: false, ...opt });
  await p.goto(url, { waitUntil: 'domcontentloaded' }); await p.waitForFunction(() => window.__field?.sim, null, { timeout: 60000 }); return p;
}
const shot = (p, n) => p.screenshot({ path: `${out}/${n}.png`, timeout: 60000 });
const play = async (p, map) => { if (map) await p.click(`[data-map=${map}]`); await p.click('#btnStart'); await p.waitForFunction((m) => __field.mode === 'play' && (!m || __field.sim.id === m), map); };
/** 只看方向、按 W 前進；不改動模擬狀態。 */
async function walk(p, k, near, max = 45000) {
  await p.evaluate(([k, near]) => { window.__at = false; const t = () => { const s = __field.sim, q = s.player, to = k === 'out' ? s.exit : s.objs.find((o) => o.key === k); if (!to || Math.hypot(q.x - to.x, q.z - to.z) <= near) { window.__at = true; dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyW' })); dispatchEvent(new KeyboardEvent('keyup', { code: 'ShiftLeft' })); return; } const r = s.nav(q.r).path(q, to); let g = r?.[0]; if (r?.length > 1 && Math.hypot(q.x - g.x, q.z - g.z) < 0.4) g = r[1]; if (g) __field.view.yaw = Math.atan2(-(g.x - q.x), -(g.z - q.z)); requestAnimationFrame(t); }; t(); }, [k, near]);
  if (!(await p.evaluate(() => window.__at))) { await p.keyboard.down('ShiftLeft'); await p.keyboard.down('KeyW'); }
  await p.waitForFunction(() => window.__at, null, { timeout: max }); await p.keyboard.up('KeyW'); await p.keyboard.up('ShiftLeft');
}
const st = (p) => p.evaluate(() => { const s = __field.sim; return { mode: __field.mode, done: s.objs.map((o) => o.done), rescued: s.rescued, prompt: s.prompt?.text, x: s.player.x, z: s.player.z, yaw: __field.view.yaw, foes: s.enemies.length, stats: s.stats }; });
const results = []; const only = process.argv[3]; const run = async (name, fn) => { if (only && !name.includes(only)) return; const t = Date.now(); try { await fn(); results.push(`通過　${name}（${((Date.now() - t) / 1000).toFixed(0)} 秒）`); } catch (e) { results.push(`失敗　${name}：${e.message.split('\n')[0]}`); process.exitCode = 1; } };

await Promise.all([
  run('桌機：Iris 救 A、玩家救 B、離場、複製、重送', async () => {
    const p = await page(); await play(p, 'pump'); await walk(p, 'A', 1.8); await p.waitForTimeout(200);
    assert.ok(await p.isVisible('#order')); await shot(p, 'desk-order'); await p.keyboard.press('KeyF'); await p.waitForFunction(() => __field.sim.byId.iris.task || __field.sim.objs[0].done);
    await p.waitForFunction(() => __field.sim.objs[0].done, null, { timeout: 40000 }); assert.equal((await st(p)).stats.irisRescues, 1);
    await walk(p, 'B', 1.8); await p.keyboard.down('KeyE'); await p.waitForTimeout(500); await shot(p, 'desk-unlock'); await p.waitForFunction(() => __field.sim.objs[1].done, null, { timeout: 15000 }); await p.keyboard.up('KeyE');
    await walk(p, 'out', 1.6); await p.waitForFunction(() => __field.sim.rescued === 2, null, { timeout: 40000 }); await shot(p, 'desk-exit');
    await p.keyboard.down('KeyE'); await p.waitForFunction(() => __field.mode === 'result', null, { timeout: 8000 }); await p.keyboard.up('KeyE');
    const r = JSON.parse(await p.textContent('#rJson')); assert.deepEqual([r.mapId, r.success, r.rescued, Object.keys(r).length], ['pump', true, 2, 5]);
    await p.click('#rCopy'); assert.equal(await p.evaluate(() => navigator.clipboard.readText()), JSON.stringify(r));
    assert.match(await p.textContent('#rNotes'), /首通/); await p.click('#rResend'); assert.match(await p.textContent('#rNotes'), /不重複/); assert.equal(await p.evaluate(() => __field.ledger().rescued), 2); await shot(p, 'desk-result');
  }),
  run('手機橫向：搖桿移動、滑動視角、互動鍵、提前撤退、重試', async () => {
    const p = await page({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 }, { mech: 'heavy' }); await shot(p, 'phone-menu');
    await p.tap('#btnStart'); await p.waitForFunction(() => __field.mode === 'play'); const c = await p.context().newCDPSession(p), T = (type, pts) => c.send('Input.dispatchTouchEvent', { type, touchPoints: pts });
    const a = await st(p); await T('touchStart', [{ x: 150, y: 280, id: 1 }]); await T('touchMove', [{ x: 150, y: 220, id: 1 }]); await p.waitForTimeout(700);
    await T('touchStart', [{ x: 150, y: 220, id: 1 }, { x: 560, y: 180, id: 2 }]); await T('touchMove', [{ x: 150, y: 220, id: 1 }, { x: 480, y: 180, id: 2 }]); await p.waitForTimeout(300); await shot(p, 'phone-play');
    const m = await st(p); assert.ok(a.z - m.z > 1, `前進 ${(a.z - m.z).toFixed(1)}`); assert.ok(m.yaw - a.yaw > 0.25, '右滑轉視角'); await T('touchEnd', []); await p.waitForTimeout(300);
    assert.equal(await p.evaluate(() => __field.view.pitch), 0, '沒有強轉鏡頭'); await walk(p, 'out', 1.6); const r = await (await p.$('#tAct')).boundingBox(); assert.ok(r.width >= 100);
    await p.waitForTimeout(200); assert.match((await st(p)).prompt, /提前撤退/); await shot(p, 'phone-exit'); await T('touchStart', [{ x: r.x + 50, y: r.y + 50, id: 3 }]); await p.waitForFunction(() => __field.mode === 'result', null, { timeout: 8000 }); await T('touchEnd', []);
    const j = JSON.parse(await p.textContent('#rJson')); assert.equal(j.success, false); await shot(p, 'phone-result'); await p.tap('#rRetry'); await p.waitForFunction(() => __field.mode === 'play'); assert.notEqual(await p.evaluate(() => __field.sim.sortieId), j.sortieId);
  }),
  run('暫停、關敵人、按住拖曳轉視角、場地解鎖、四張都能進場', async () => {
    const p = await page(); assert.ok(await p.isDisabled('[data-map=scrap]')); assert.ok(await p.isDisabled('[data-map=platform]')); await play(p, 'pump');
    await p.evaluate(() => { document.exitPointerLock?.(); }); await p.waitForTimeout(200); if ((await st(p)).mode === 'play') await p.keyboard.press('KeyP');
    assert.equal((await st(p)).mode, 'pause'); await p.click('#pOpt'); await p.click('#oEnemy'); await p.click('#oBase'); await p.click('#optClose'); assert.equal((await st(p)).foes, 0); await shot(p, 'desk-pause');
    await p.evaluate(() => { Element.prototype.requestPointerLock = () => Promise.reject(new Error('blocked')); }); await p.click('#pResume'); await p.waitForFunction(() => __field.mode === 'play');
    const y = (await st(p)).yaw; await p.mouse.move(400, 200); await p.mouse.down(); await p.mouse.move(300, 200, { steps: 4 }); await p.mouse.up(); await p.waitForTimeout(200); assert.ok((await st(p)).yaw - y > 0.3, '拖曳轉視角');
    for (const m of ['works', 'farm', 'scrap']) { await p.keyboard.press('KeyP'); await p.click('#pMenu'); await play(p, m); await p.waitForTimeout(500); }
  }),
  run('廢料場（重型）：吊車、開路、掛標記、離場', async () => {
    const p = await page({}, { map: 'scrap', mech: 'heavy', base: true }); await play(p); await walk(p, 'A', 1.8); await p.keyboard.down('KeyE'); await p.waitForFunction(() => __field.sim.crane.state !== 'idle', null, { timeout: 15000 }); await p.keyboard.up('KeyE');
    await p.evaluate(() => (__field.view.yaw = -1.9)); await p.waitForFunction(() => __field.sim.crane.t > 0.35, null, { timeout: 30000 }); await shot(p, 'scrap-crane'); await p.waitForFunction(() => __field.sim.objs[0].done, null, { timeout: 30000 });
    await walk(p, 'B', 1.8); await p.keyboard.down('KeyE'); await p.waitForFunction(() => __field.sim.objs[1].done, null, { timeout: 15000 }); await p.keyboard.up('KeyE'); await walk(p, 'out', 1.6); await p.keyboard.down('KeyE'); await p.waitForFunction(() => __field.mode === 'result', null, { timeout: 8000 });
    assert.equal(JSON.parse(await p.textContent('#rJson')).success, true);
  }),
]);
await b.close(); if (errors.length) { process.exitCode = 1; console.log('頁面錯誤：', [...new Set(errors)].slice(0, 5)); }
console.log(results.join('\n'));
