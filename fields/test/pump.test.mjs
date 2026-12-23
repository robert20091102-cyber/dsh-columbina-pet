import test from 'node:test';
import assert from 'node:assert/strict';
import { Bot } from './bot.mjs';
import { dist, circleFree, sweepFree } from '../src/core/geom.js';
import { yawTo } from '../src/core/sim.js';

for (const mech of ['frame', 'heavy']) for (const order of ['AB', 'BA']) test(`泵站 ${mech} 先 ${order[0]} 後 ${order[1]}，親自鬆鎖`, () => {
  const b = new Bot({ map: 'pump', mech });
  for (const k of order) { assert.ok(b.go(b.obj(k), 1.6)); assert.ok(b.hold(k, 15)); }
  assert.ok(b.until((s) => s.complete, 40), '兩位工人自己跑到出口');
  const r = b.leave();
  assert.deepEqual(Object.keys(r), ['sortieId', 'mapId', 'success', 'mech', 'rescued']);
  assert.equal(r.success, true); assert.equal(r.rescued, 2); assert.equal(r.mapId, 'pump');
});

const guardIris = (b, k, help) => {
  const s = b.sim, p = s.player;
  assert.ok(b.go(b.obj(k), 1.7, { sprint: true }));
  b.tick({ order: true }); assert.equal(s.byId.iris.task, b.obj(k));
  return b.until(() => b.obj(k).done, 60, () => {
    const e = s.enemies[0], m = s.byId.iris;
    if (!help || !(e.state === 'lunge' || (e.state === 'windup' && e.t > 0.3))) return {};
    const d = dist(e, m), n = Math.min(d, 1.8), g = { x: m.x + ((e.x - m.x) / d) * n, z: m.z + ((e.z - m.z) / d) * n };
    return dist(p, g) < 0.25 ? {} : { yaw: yawTo(p, g), f: 1, sprint: true };
  });
};
test('玩家切進路線擋下 Nyx，Iris 完成救人；擋下後 Nyx 退回外側', () => {
  let won = 0;
  for (let seed = 1; seed <= 6; seed++) {
    const b = new Bot({ map: 'pump', seed }); b.wait(seed * 0.7);
    assert.ok(guardIris(b, 'A', true));
    if (b.sim.stats.blocks && !b.sim.stats.interrupts) {
      won++; assert.equal(b.sim.stats.irisRescues, 1);
      const at = b.log.find((e) => e.type === 'blocked'); b.wait(2.4); const e = b.sim.enemies[0];
      assert.ok(Math.hypot(e.x - at.x, e.z - at.z) > 4, 'Nyx 已繞開');
    }
  }
  assert.ok(won >= 2, `成功攔截 ${won} 次`);
});
test('沒人護時 Nyx 碰到 Iris 只重置該次進度，之後仍能完成', () => {
  let hit = 0;
  for (let seed = 1; seed <= 8; seed++) {
    const b = new Bot({ map: 'pump', seed }); b.wait(seed * 0.9);
    let last = 0; const o = b.obj('A');
    b.checks.push((s) => { if (b.log.at(-1)?.type === 'hit' && s.stats.interrupts && !hit) { assert.ok(o.progress < 0.05); hit = 1; } last = o.progress; });
    assert.ok(guardIris(b, 'A', false)); assert.ok(b.obj('A').done);
  }
  assert.ok(hit, '至少發生一次中斷');
});
test('Nyx 不穿牆、不隔牆突進', () => {
  for (let seed = 1; seed <= 4; seed++) {
    const b = new Bot({ map: 'pump', seed }), s = b.sim, e = s.enemies[0];
    b.checks.push(() => {
      assert.ok(circleFree(s.solids, s.size, e.x, e.z, e.r - 1e-3));
      assert.ok(sweepFree(s.solids, { x: e.px, z: e.pz }, e, 0.05));
      if (e.state === 'windup' && e.t < 0.02) assert.ok(sweepFree(s.solids, e, e.mark, 0.3), '起手時路線無牆');
    });
    for (const k of ['A', 'B']) guardIris(b, k, false);
  }
});
test('不能隔牆操作，也要在 2 公尺內', () => {
  const b = new Bot({ map: 'pump', enemies: false }), s = b.sim, o = b.obj('A');
  s.objs[0].x = 9; s.objs[0].z = 20; // 牆 [5,21,8,5] 正北側
  s.player.x = 9; s.player.z = 21.9; // 牆內另一側（只測視線判定）
  assert.ok(dist(s.player, o) < 2); assert.equal(s.canReach(o), false);
  s.player.z = 18.5; assert.equal(s.canReach(o), true);
  s.player.z = 17.9; assert.equal(s.canReach(o), false);
});
test('提前撤退：未完成、只結算機損與救援', () => {
  const b = new Bot({ map: 'pump' });
  assert.ok(b.go(b.obj('A'), 1.6)); b.hold('A', 12); assert.ok(b.until((s) => s.rescued === 1, 40));
  const r = b.leave(); assert.equal(r.success, false); assert.equal(r.rescued, 1);
});
test('撤離需要長按滿 1 秒，且在 2.5 公尺內', () => {
  const b = new Bot({ map: 'pump', enemies: false }), s = b.sim;
  b.go(s.exit, 3.2); b.wait(1.5, { act: true }); assert.equal(s.over, false);
  b.go(s.exit, 1); b.wait(0.9, { act: true }); assert.equal(s.over, false);
  b.tick(); b.wait(0.9, { act: true }); assert.equal(s.over, false, '放開就重算');
  b.wait(0.2, { act: true }); assert.equal(s.over, true);
});
test('機體損失：目標完成後損失仍通關；未完成則失敗', () => {
  const b = new Bot({ map: 'pump' }); b.sim.damage(999); b.wait(3);
  assert.deepEqual([b.sim.result.success, b.sim.result.mech, b.sim.result.rescued], [false, 'lost', 0]);
  const c = new Bot({ map: 'pump', enemies: false }); for (const k of 'AB') { c.go(c.obj(k), 1.6); c.hold(k); }
  c.until((s) => s.complete, 40); c.sim.damage(999); c.wait(3);
  assert.deepEqual([c.sim.result.success, c.sim.result.mech, c.sim.result.rescued], [true, 'lost', 2]);
});
