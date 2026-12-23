import test from 'node:test';
import assert from 'node:assert/strict';
import { Bot, FIELDS } from './bot.mjs';
import { Sim } from '../src/core/sim.js';
import { dist, rectDist, circleFree, lineOfSight, solid } from '../src/core/geom.js';
import { createLedger, makeResult, newSortieId } from '../src/core/settle.js';

for (const mech of ['frame', 'heavy']) for (const map of ['works', 'farm', 'scrap']) test(`${map}／${mech}：敵人開啟仍可通關`, () => {
  const b = new Bot({ map, mech }), s = b.sim;
  b.checks.push(() => { for (const e of s.enemies) assert.ok(circleFree(s.solids, s.size, e.x, e.z, e.r - 1e-3), '敵人嵌牆'); });
  for (const o of s.objs) { assert.ok(b.go(o, 1.6)); assert.ok(b.hold(o.key, 15)); if (o.kind === 'crane') assert.ok(b.until(() => o.done, 40)); }
  const r = b.leave(); assert.equal(r.success, true); assert.equal(r.rescued, 0);
});
test('修配廠：不送電也能從南面繞到 B；送電後捲門升起才放行', () => {
  const b = new Bot({ map: 'works', enemies: false }), s = b.sim;
  assert.ok(b.go(b.obj('B'), 1.6)); assert.ok(b.hold('B')); assert.equal(s.complete, true);
  const c = new Bot({ map: 'works', enemies: false }), t = c.sim; c.go(c.obj('A'), 1.6); c.hold('A');
  assert.ok(!circleFree(t.solids, t.size, 28, 12, 0.6), '升到頂之前仍擋著'); c.wait(3); assert.ok(circleFree(t.solids, t.size, 28, 12, 1.15));
  const v = new Bot({ map: 'works', revisit: true }).sim; assert.ok(circleFree(v.solids, v.size, 28, 12, 1.15), '重訪直接開門');
});
test('溫室：A、B 順序不限，未接通前 C 不能啟動', () => {
  for (const o of ['AB', 'BA']) {
    const b = new Bot({ map: 'farm', enemies: false }); b.go(b.obj('C'), 1.6); b.wait(2, { act: true }); assert.equal(b.obj('C').done, false); assert.match(b.sim.prompt.text, /還沒/);
    for (const k of o + 'C') { assert.ok(b.go(b.obj(k), 1.6)); assert.ok(b.hold(k)); }
    assert.equal(b.sim.complete, true);
  }
});
test('廢料場：落區有人暫緩、移動中舊碰撞保留且新落區封住、完成才開路', () => {
  const b = new Bot({ map: 'scrap', enemies: true }), s = b.sim, z = s.added[0];
  b.go(b.obj('A'), 1.6); const e = s.enemies[0]; e.x = 31; e.z = 38; const u = s.squad[2]; u.x = 29; u.z = 36; u.path = e.path = null;
  b.hold('A', 12); b.tick(); assert.equal(s.crane.state, 'wait'); assert.equal(b.obj('A').done, false); assert.match(s.prompt?.text || '', /落區/);
  assert.ok(b.until(() => s.crane.state === 'moving', 12), '友軍與敵人自行讓開');
  for (const w of s.units()) assert.ok(rectDist(z, w.x, w.z) >= w.r);
  b.wait(3); assert.ok(!circleFree(s.solids, s.size, 31, 11, 0.6), '舊碰撞還在'); assert.ok(!circleFree(s.solids, s.size, 31, 38, 0.6), '新落區已封');
  assert.ok(circleFree(s.solids, s.size, 31, 20, 1.15), '中段橫向繞路');
  assert.ok(b.until(() => s.crane.state === 'done', 10)); assert.ok(circleFree(s.solids, s.size, 31, 11, 1.15));
});
test('追擊替身會分角度接近，不全擠在同一側', () => {
  const b = new Bot({ map: 'works', seed: 2 }), s = b.sim; s.stepAlly = () => {}; s.squad.forEach((u, i) => { u.x = 2 + i; u.z = 40; });
  b.go({ x: 46, z: 30 }, 1, { sprint: true }); s.player.hp = 1e6; let spread = 0, n = 0;
  for (const e of s.enemies) { e.alert = 5; e.mark = s.player; }
  b.checks.push(() => { const c = s.enemies.filter((e) => dist(e, s.player) < 8); if (c.length < 2) return; n++; const a = c.map((e) => Math.atan2(e.x - s.player.x, e.z - s.player.z)); if (Math.max(...a.flatMap((p) => a.map((q) => Math.abs(Math.atan2(Math.sin(p - q), Math.cos(p - q)))))) > 0.9) spread++; });
  b.wait(20); assert.ok(n > 200, 'n=' + n); assert.ok(spread / n > 0.6, `分散 ${(spread / n).toFixed(2)}`);
});
test('矮掩體只擋低處視線', () => {
  const low = [solid([0, 0, 4, 1], 0.95)], w = [solid([0, 0, 4, 1], 3.2)], a = { x: 2, y: 1.65, z: -2 }, b = { x: 2, y: 1.2, z: 3 };
  assert.ok(lineOfSight(low, a, b)); assert.ok(!lineOfSight(low, { ...a, y: 0.5 }, { ...b, y: 0.5 })); assert.ok(!lineOfSight(w, a, b));
});
test('月台與茶山只有資料，尚不可進場', () => {
  for (const id of ['platform', 'bamboo']) assert.throws(() => new Sim({ field: FIELDS.find((f) => f.id === id) }), /只有資料/);
});
test('結算：重送去重、首通按地點、4 補只送一次、撤退不記首通', () => {
  const L = createLedger(), R = (sortieId, mapId, success = true, mech = 'intact', rescued = 0) => makeResult({ sortieId, mapId, success, mech, rescued });
  assert.equal(L.receive(R('a', 'pump', true, 'damaged', 2)).firstClear, true);
  assert.equal(L.receive(R('a', 'pump', true, 'damaged', 2)).reason, 'duplicate'); assert.equal(L.state.rescued, 2); assert.equal(L.state.mechs.damaged, 1);
  assert.equal(L.receive(R('b', 'pump')).firstClear, false);
  assert.equal(L.receive(R('c', 'farm', false, 'lost')).firstClear, false); assert.equal(L.state.supply4From, null);
  L.receive(R('d', 'farm')); L.receive(R('e', 'works')); assert.equal(L.state.supply4From, 'farm');
  assert.equal(L.receive({ ...R('f', 'works'), extra: 1 }).accepted, false);
  assert.notEqual(newSortieId(), newSortieId());
});
