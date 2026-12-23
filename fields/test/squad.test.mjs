import test from 'node:test';
import assert from 'node:assert/strict';
import { Bot, field } from './bot.mjs';
import { dist, circleFree } from '../src/core/geom.js';

for (const [map, mech] of [['pump', 'heavy'], ['works', 'heavy'], ['farm', 'heavy'], ['farm', 'frame'], ['scrap', 'heavy']]) test(`${map}／${mech}：隊友不堵路、不卡牆、跟得上`, () => {
  const run = (withSquad) => {
    const b = new Bot({ map, mech, enemies: false }), s = b.sim; let far = 0, n = 0;
    if (!withSquad) s.squad.forEach((u) => { u.x = u.z = -50; }), (s.stepAlly = () => {}), (s.separate = () => {});
    else b.checks.push(() => { for (const u of s.squad) { assert.ok(circleFree(s.solids, s.size, u.x, u.z, u.r - 1e-3), u.id + ' 嵌牆'); n++; if (dist(u, s.player) > 14) far++; } });
    const f = field(map), pts = [...f.obj, f.out, f.obj[0], f.p]; // 含折返，會迎面遇到排隊的隊友
    for (const [x, z] of pts) assert.ok(b.go({ x, z }, 1.8, { max: 40 }));
    if (withSquad) { assert.ok(far / n < 0.02, `落後比例 ${(far / n).toFixed(3)}`); b.wait(3); for (const u of s.squad) assert.ok(dist(u, s.player) < 9, u.id + ' 歸隊'); }
    return s.time - (withSquad ? 3 : 0);
  };
  const solo = run(false), team = run(true);
  assert.ok(team < solo * 1.05 + 0.5, `有隊友 ${team.toFixed(1)}s／單獨 ${solo.toFixed(1)}s`);
});
test('開場隊形：左右各 4 公尺、後方 2.5 公尺左右各 2 公尺', () => {
  const s = new Bot({ map: 'pump' }).sim, [x, z] = s.field.p;
  assert.deepEqual(s.squad.map((u) => [u.x - x, u.z - z]), [[-4, 0], [4, 0], [-2, 2.5], [2, 2.5]]);
});
