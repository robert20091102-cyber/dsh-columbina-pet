import test from 'node:test';
import assert from 'node:assert/strict';
import { FIELDS, Bot } from './bot.mjs';
import { solid, circleFree, sweepFree, dist, WALL_H, LOW_H } from '../src/core/geom.js';
const P = ([x, z]) => ({ x, z });
const terrain = (f, opened) => [...(f.wall || []).map((r) => solid(r, WALL_H)), ...(f.low || []).map((r) => solid(r, LOW_H)), ...((opened ? f.add : f.remove) || []).map((r) => solid(r, WALL_H))];

for (const f of FIELDS) for (const [mech, r] of [['Frame', 0.65], ['重型', 1.15]]) {
  test(`${f.name}：示範折線可通行（${mech} 半徑 ${r}）`, () => {
    let opened = false;
    const A = P(f.obj[0]);
    assert.ok(circleFree(terrain(f, false), f.size, ...f.p, r), '進場點');
    for (let i = 0; i + 1 < f.route.length; i++) {
      const a = P(f.route[i]), b = P(f.route[i + 1]);
      if (dist(a, A) < 0.01) opened = true;
      assert.ok(sweepFree(terrain(f, opened), a, b, r), `第 ${i + 1} 段 ${f.route[i]} → ${f.route[i + 1]}`);
      assert.ok(circleFree(terrain(f, opened), f.size, b.x, b.z, r), `折點 ${f.route[i + 1]}`);
    }
    for (const o of f.obj) assert.ok(f.route.some((q) => dist(P(q), P(o)) <= 2), '折線經過每個目標');
  });
}
for (const map of ['pump', 'works', 'farm', 'scrap']) test(`${map}：實際駕駛照折線走完（重型，敵人關閉，隊友開啟）`, () => {
  const b = new Bot({ map, mech: 'heavy', enemies: false }), s = b.sim, f = s.field;
  b.checks.push(() => assert.ok(circleFree(s.solids, s.size, s.player.x, s.player.z, s.player.r - 1e-3), '機體沒有嵌進牆'));
  for (const q of f.route.slice(1)) {
    const o = s.objs.find((v) => dist(v, P(q)) < 0.01), near = o ? 1.9 : P(q).x === f.out[0] ? 2 : 0.5;
    assert.ok(b.go(P(q), near, { direct: true, max: 25 }), `走到 ${q}`);
    if (o) { assert.ok(b.hold(o.key), `操作 ${o.key}`); if (map === 'scrap' && o.key === 'A') assert.ok(b.until(() => o.done, 30), '吊掛完成'); }
  }
  if (map === 'pump') assert.ok(b.until(() => s.complete, 30));
  b.until(() => s.over, 3, { act: true });
  assert.equal(s.result.success, true);
});
