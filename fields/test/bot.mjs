// 測試用駕駛：只透過 input 操作，和玩家同一套規則。
import { readFileSync } from 'node:fs';
import { dist } from '../src/core/geom.js';
import { Nav } from '../src/core/nav.js';
import { Sim, yawTo } from '../src/core/sim.js';
export const FIELDS = JSON.parse(readFileSync(new URL('../data/fields.json', import.meta.url)));
export const field = (id) => FIELDS.find((f) => f.id === id);
export const DT = 1 / 60;
export class Bot {
  constructor(opts) { this.sim = new Sim({ seed: 3, ...opts, field: field(opts.map) }); this.log = []; this.checks = []; }
  tick(input = {}) {
    const s = this.sim; s.step(DT, { yaw: s.player.yaw, ...input });
    for (const e of s.events) this.log.push({ at: +s.time.toFixed(2), ...e });
    s.events.length = 0; for (const c of this.checks) c(s);
  }
  wait(sec, input) { for (let i = 0; i < sec * 60 && !this.sim.over; i++) this.tick(input); }
  until(fn, max = 30, input) { for (let i = 0; i < max * 60; i++) { if (fn(this.sim)) return true; if (this.sim.over) return false; this.tick(typeof input === 'function' ? input(this.sim) : input); } return false; }
  /** 走到點附近；path=false 時直接走直線（檢查示範折線用）。 */
  go(to, near = 0.4, { sprint = false, max = 60, direct = false } = {}) {
    const p = this.sim.player; let path = null, v = -1;
    for (let i = 0; i < max * 60; i++) {
      if (this.sim.over) return false;
      if (dist(p, to) <= near) { this.tick(); return true; }
      if (direct) path = [to];
      else if (v !== this.sim.terrain || i % 60 === 0 || !path?.length) { path = new Nav(this.sim.size, this.sim.solids, p.r).path(p, to); v = this.sim.terrain; }
      if (!path) return false;
      while (path.length > 1 && dist(p, path[0]) < 0.25) path.shift();
      const yaw = yawTo(p, path[0]);
      this.tick({ yaw, f: Math.min(1, dist(p, path[0]) * 3 + 0.15), sprint });
    }
    return false;
  }
  obj(k) { return this.sim.objs.find((o) => o.key === k); }
  hold(k, max = 6) { const o = this.obj(k); return this.until(() => o.done || o.busy, max, { act: true }); }
  leave() { const ok = this.go(this.sim.exit, 1.5, { sprint: true }); this.until((s) => s.over, 4, { act: true }); return ok && this.sim.result; }
}
