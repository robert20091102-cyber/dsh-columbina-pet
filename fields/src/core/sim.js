// 場地模擬（無畫面）。固定步長呼叫 step(dt, input)，畫面只讀狀態與 events。
import { WALL_H, LOW_H, solid, dist, clamp, rectDist, circleFree, resolveCircle, lineOfSight, sweepFree } from './geom.js';
import { Nav } from './nav.js';
import { MISSIONS, MECHS, SQUAD } from './missions.js';
import { makeResult, newSortieId } from './settle.js';

export const REACH = 2, EXIT_R = 2.5, HOLD = 1, IRIS_WORK = 3;
const TARGET_Y = 1.0;
const rng = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const TAU = Math.PI * 2;
const angDiff = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));
const yawTo = (a, b) => Math.atan2(-(b.x - a.x), -(b.z - a.z)); // 0 = 面朝北

export class Sim {
  constructor({ field, mech = 'frame', enemies = true, revisit = false, sortieId, seed = 7, walk = 4, sprint = 7 }) {
    this.field = field; this.size = field.size; this.id = field.id;
    this.mission = MISSIONS[field.id];
    if (!this.mission) throw new Error(`${field.id} 目前只有資料，尚未製作`);
    this.mechKey = mech; this.revisit = revisit; this.sortieId = sortieId || newSortieId();
    this.walk = walk; this.sprint = sprint; this.rand = rng(seed);
    this.time = 0; this.events = []; this.result = null; this.over = false;
    const L = (k) => field[k] || [];
    this.base = [...L('wall').map((r) => solid(r, WALL_H, 'wall')), ...L('low').map((r) => solid(r, LOW_H, 'low'))];
    this.removable = L('remove').map((r) => solid(r, WALL_H, 'remove'));
    this.added = L('add').map((r) => solid(r, WALL_H, 'add'));
    this.gate = { state: 'closed', t: 0 }; // works
    this.crane = { state: 'idle', t: 0 }; // scrap
    // 重訪時修配廠的門本來就開著
    this.opened = revisit && this.id === 'works';
    if (this.opened) this.gate = { state: 'open', t: 1 };
    this.rebuild();

    const m = MECHS[mech], [px, pz] = field.p;
    this.player = { id: 'mech', x: px, z: pz, px, pz, vx: 0, vz: 0, yaw: 0, r: m.r, eye: m.eye, hp: m.hp, maxHp: m.hp, accel: m.accel, kneel: 0, brace: 0, moving: 0, lost: false };
    this.trail = [{ x: px, z: pz }];
    this.exit = { x: field.out[0], z: field.out[1], progress: 0 };
    this.objs = this.mission.objs.map((o, i) => ({ ...o, x: field.obj[i][0], z: field.obj[i][1], done: false, progress: 0, op: null }));
    this.workers = this.objs.filter((o) => o.kind === 'worker').map((o) => ({ id: 'worker' + o.key, kind: 'worker', obj: o, x: o.x, z: o.z + 0.62, px: o.x, pz: o.z + 0.62, r: 0.35, yaw: 0, speed: 0, state: 'locked', anim: 'locked' }));
    this.squad = SQUAD.map((s, i) => {
      const p = { x: px + s.slot[0], z: pz + s.slot[1] };
      resolveCircle(this.solids, this.size, p, 0.35);
      return { ...s, kind: 'ally', i, ...p, px: p.x, pz: p.z, r: 0.35, yaw: 0, speed: 0, anim: 'idle', t: 0, cd: 1 + i, stun: 0, task: null, act: null, queued: false };
    });
    this.byId = Object.fromEntries(this.squad.map((u) => [u.id, u]));
    this.enemies = [];
    this.setEnemies(enemies);
    this.prompt = null; this.orderPrompt = null; this.ordered = 0;
    this.stats = { blocks: 0, interrupts: 0, irisRescues: 0, selfRescues: 0 };
    this.latch = false;
  }

  // ---- 地形 ----
  rebuild(extraSolids = []) {
    this.solids = [...this.base, ...(this.opened ? this.added : this.removable), ...extraSolids];
    this.navs = {}; this.terrain = (this.terrain || 0) + 1;
    for (const u of [...(this.squad || []), ...(this.enemies || []), ...(this.workers || [])]) u.path = null;
  }
  nav(r) { return (this.navs[r] ||= new Nav(this.size, this.solids, r)); }
  emit(type, data = {}) { this.events.push({ type, ...data }); }
  units() { return [this.player, ...this.squad, ...this.enemies, ...this.workers.filter((w) => w.state !== 'gone')]; }
  get rescued() { return this.workers.filter((w) => w.state === 'safe' || w.state === 'gone').length; }
  get complete() {
    return this.objs.every((o) => o.optional || (o.kind === 'worker' ? this.workers.find((w) => w.obj === o).state !== 'locked' && this.rescued === this.workers.length : o.done));
  }
  get mechState() { const p = this.player; return p.lost ? 'lost' : p.hp < p.maxHp * 0.7 ? 'damaged' : 'intact'; }

  setEnemies(on) {
    this.enemiesOn = on;
    if (!on) { this.enemies = []; return; }
    if (this.enemies.length) return;
    this.enemies = this.field.e.map(([x, z], i) => ({
      id: this.mission.enemy + i, kind: this.mission.enemy, i, x, z, px: x, pz: z, home: { x, z }, r: this.mission.enemy === 'nyx' ? 0.35 : 0.4,
      yaw: Math.PI, speed: 0, anim: 'idle', state: 'stalk', t: 0, cd: 3, stun: 0, goal: null, think: i * 0.13, side: null,
    }));
  }

  // ---- 視線與互動 ----
  canReach(o, r = REACH) {
    const p = this.player;
    return dist(p, o) <= r && lineOfSight(this.solids, { x: p.x, y: p.eye, z: p.z }, { x: o.x, y: TARGET_Y, z: o.z });
  }
  blockedNeed(o) { return o.needs?.some((k) => !this.objs.find((q) => q.key === k).done); }
  nearestObj() {
    let best = null, bd = 9;
    for (const o of this.objs) if (!o.done && !o.busy && this.canReach(o) && dist(this.player, o) < bd) { bd = dist(this.player, o); best = o; }
    return best;
  }

  step(dt, input) {
    if (this.over) return;
    this.time += dt;
    for (const u of this.units()) { u.px = u.x; u.pz = u.z; }
    this.stepPlayer(dt, input);
    this.stepInteract(dt, input);
    this.stepTerrain(dt);
    for (const u of this.squad) this.stepAlly(u, dt);
    for (const w of this.workers) this.stepWorker(w, dt);
    for (const e of this.enemies) (e.kind === 'nyx' ? this.stepNyx(e, dt) : this.stepGuard(e, dt));
    this.separate(dt);
    if (this.player.lost) this.stepLost(dt);
  }

  stepPlayer(dt, input) {
    const p = this.player;
    p.yaw = input.yaw ?? p.yaw;
    let f = input.f || 0, s = input.s || 0;
    const m = Math.hypot(f, s); if (m > 1) { f /= m; s /= m; }
    let sp = input.sprint ? this.sprint : this.walk;
    if (this.operating) sp *= 0.35;
    if (p.lost) sp = 0;
    const sn = Math.sin(p.yaw), cs = Math.cos(p.yaw);
    const tx = (-sn * f + cs * s) * sp, tz = (-cs * f - sn * s) * sp;
    const k = p.accel * dt, dx = tx - p.vx, dz = tz - p.vz, dl = Math.hypot(dx, dz);
    if (dl <= k) { p.vx = tx; p.vz = tz; } else { p.vx += (dx / dl) * k; p.vz += (dz / dl) * k; }
    p.x += p.vx * dt; p.z += p.vz * dt;
    // 機關本體很細，只讓機體繞開，不列入場地碰撞資料
    for (const o of this.objs) if (!o.done || o.kind !== 'worker') {
      const ox = p.x - o.x, oz = p.z - o.z, d = Math.hypot(ox, oz), min = p.r + 0.3;
      if (d < min && d > 1e-4) { p.x = o.x + (ox / d) * min; p.z = o.z + (oz / d) * min; }
    }
    // 敵人擋得住機體，隊友擋不住
    for (const e of this.enemies) {
      const ox = p.x - e.x, oz = p.z - e.z, d = Math.hypot(ox, oz), min = p.r + e.r;
      if (e.state !== 'lunge' && d < min && d > 1e-4) { const push = (min - d) * 0.5; p.x += (ox / d) * push; p.z += (oz / d) * push; }
    }
    resolveCircle(this.solids, this.size, p, p.r);
    p.moving = Math.hypot(p.x - p.px, p.z - p.pz) / dt;
    p.brace = Math.max(0, p.brace - dt);
    const last = this.trail[this.trail.length - 1];
    if (dist(last, p) > 0.4) { this.trail.push({ x: p.x, z: p.z }); if (this.trail.length > 90) this.trail.shift(); }
  }

  stepInteract(dt, input) {
    const p = this.player, hold = !!input.act && !p.lost;
    if (!hold) this.latch = false;
    const down = hold && !this.latch;
    let prompt = null; this.orderPrompt = null; this.operating = null;
    const o = p.lost ? null : this.nearestObj();
    for (const q of this.objs) if (q !== o && q.op === 'player') { q.op = null; q.progress = 0; }
    if (o) {
      const verb = this.revisit && o.revisitVerb ? o.revisitVerb : o.verb;
      if (this.blockedNeed(o)) prompt = { text: o.wait };
      else {
        const irisBusy = this.byId.iris.task === o;
        prompt = { text: irisBusy && o.op !== 'player' ? `Iris 正在處理${o.name}` : `長按 1 秒，${verb}`, act: true };
        if (this.mission.iris && o.kind === 'worker' && !irisBusy) this.orderPrompt = { text: '交給 Iris' };
        if (down) {
          if (o.op !== 'player') { o.op = 'player'; o.progress = 0; }
          this.operating = o; o.progress = Math.min(1, o.progress + dt / HOLD);
          if (o.progress >= 1) { this.latch = true; this.finish(o, 'player'); }
        } else if (o.op === 'player') { o.op = null; o.progress = 0; }
        if (input.order && this.orderPrompt && !o.done) this.orderIris(o);
      }
    }
    const ex = this.exit, near = !p.lost && dist(p, ex) <= EXIT_R;
    if (near && !this.operating) {
      const waiting = this.workers.some((w) => w.state === 'run');
      prompt = { text: this.complete ? '長按 1 秒，帶隊離場' : waiting ? '工人還在路上｜長按 1 秒會提前撤退' : '目標未完成｜長按 1 秒提前撤退', act: true, warn: !this.complete };
      ex.progress = down ? Math.min(1, ex.progress + dt / HOLD) : 0;
      if (ex.progress >= 1) { this.latch = true; this.settle(this.complete); }
    } else ex.progress = 0;
    if (this.id === 'scrap' && this.crane.state === 'wait' && !prompt?.act) prompt = { text: '吊車待命：南側落區有人，請先退開' };
    p.kneel = clamp(p.kneel + (this.operating ? dt * 4 : -dt * 4), 0, 1);
    this.prompt = prompt;
  }

  orderIris(o) {
    const iris = this.byId.iris;
    if (iris.task === o) return;
    if (iris.task) this.cancelIris();
    iris.task = o; iris.path = null; o.progress = 0; this.ordered = this.time;
    this.emit('order', { obj: o });
  }
  cancelIris() { const i = this.byId.iris; if (i.task?.op === 'iris') { i.task.op = null; i.task.progress = 0; } i.task = null; i.path = null; }

  finish(o, by) {
    if (this.byId.iris.task === o) this.cancelIris();
    o.op = null; o.progress = 1; o.by = by;
    if (o.kind === 'crane') { o.busy = true; this.crane = { state: 'wait', t: 0 }; this.emit('craneArmed'); return; }
    o.done = true;
    this.emit('done', { obj: o, by });
    if (o.kind === 'worker') {
      const w = this.workers.find((v) => v.obj === o);
      w.state = 'run'; w.path = null; this.stats[by === 'iris' ? 'irisRescues' : 'selfRescues']++;
    }
    if (o.kind === 'power' && this.gate.state === 'closed') { this.gate = { state: 'moving', t: 0 }; this.emit('gate'); }
  }

  stepTerrain(dt) {
    const g = this.gate;
    if (g.state === 'moving') { g.t = Math.min(1, g.t + dt / 2.6); if (g.t >= 1) { g.state = 'open'; this.opened = true; this.rebuild(); this.emit('terrain'); } }
    const c = this.crane;
    if (c.state === 'wait') {
      const zone = this.added[0];
      // 落區清空才起吊；起吊同一刻封住新落區，舊碰撞保留到吊掛完成
      if (this.units().every((u) => rectDist(zone, u.x, u.z) >= u.r + 0.05)) { c.state = 'moving'; c.t = 0; this.rebuild(this.added); this.emit('craneMove'); }
    } else if (c.state === 'moving') {
      c.t = Math.min(1, c.t + dt / 7);
      if (c.t >= 1) {
        c.state = 'done'; this.opened = true; this.rebuild();
        const o = this.objs[0]; o.busy = false; o.done = true;
        this.emit('terrain'); this.emit('done', { obj: o, by: 'player' });
      }
    }
  }
  /** 吊車待命時，落區附近的單位要先讓開。 */
  evict(u) {
    if (this.crane.state !== 'wait') return null;
    const z = this.added[0]; if (rectDist(z, u.x, u.z) >= u.r + 0.4) return null;
    const m = u.r + 0.9, c = [{ x: z.x - m, z: u.z }, { x: z.x + z.w + m, z: u.z }, { x: u.x, z: z.z - m }, { x: u.x, z: z.z + z.d + m }]
      .filter((q) => this.nav(u.r).isFree(q.x, q.z));
    return c.sort((a, b) => dist(a, u) - dist(b, u))[0] || null;
  }

  settle(success) {
    if (this.over) return;
    this.over = true;
    this.result = makeResult({ sortieId: this.sortieId, mapId: this.id, success, mech: this.mechState, rescued: this.rescued });
    this.emit('settled', { result: this.result });
  }
  damage(n) {
    const p = this.player; if (p.lost) return;
    p.hp = Math.max(0, p.hp - n); this.emit('hurt', { hp: p.hp });
    if (p.hp === 0) { p.lost = true; this.lostT = 0; this.cancelOps(); this.emit('lost'); }
  }
  cancelOps() { for (const o of this.objs) if (!o.done && o.op === 'player') { o.op = null; o.progress = 0; } this.operating = null; }
  /** 機體損失：目標已完成則小隊自行撤離並通關；否則失敗結算。 */
  stepLost(dt) { this.lostT += dt; if (this.lostT > 2.2) this.settle(this.complete); }

  // ---- 移動 ----
  drive(u, goal, speed, dt, extra, stopAt = 0.15) {
    u.replan = (u.replan || 0) - dt;
    if (!goal) { u.speed = 0; return true; }
    if (!u.path || u.replan <= 0 || !u.goalAt || dist(u.goalAt, goal) > 0.7) {
      u.path = this.nav(u.r).path(u, goal, extra); u.goalAt = { x: goal.x, z: goal.z }; u.replan = 0.7 + this.rand() * 0.3;
    }
    const P = u.path;
    if (!P || !P.length) { u.speed = 0; return dist(u, goal) < 0.6; }
    while (P.length > 1 && dist(u, P[0]) < 0.3) P.shift();
    const q = P[0], d = dist(u, q);
    if (P.length === 1 && d <= stopAt) { u.speed = 0; return true; }
    const v = P.length === 1 ? Math.min(speed, Math.max(0.6, d * 5)) : speed, k = Math.min(d, v * dt);
    if (d > 1e-5) { u.x += ((q.x - u.x) / d) * k; u.z += ((q.z - u.z) / d) * k; this.turn(u, yawTo(u, q), dt * 12); }
    u.speed = v;
    resolveCircle(this.solids, this.size, u, u.r);
    return false;
  }
  turn(u, yaw, k) { u.yaw += angDiff(yaw, u.yaw) * Math.min(1, k); }

  separate(dt) {
    const p = this.player, mv = this.squad;
    for (let i = 0; i < mv.length; i++) for (let j = i + 1; j < mv.length; j++) {
      const a = mv[i], b = mv[j], dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz), min = 0.8;
      if (d >= min) continue;
      const nx = d > 1e-3 ? dx / d : 1, nz = d > 1e-3 ? dz / d : 0, k = Math.min((min - d) / 2, 2.5 * dt);
      if (a.act !== 'work') { a.x -= nx * k; a.z -= nz * k; }
      if (b.act !== 'work') { b.x += nx * k; b.z += nz * k; }
    }
    // 機體永遠走得過去：隊友被輕推開，推不開就讓機體穿過
    for (const u of [...mv, ...this.workers.filter((w) => w.state === 'run')]) {
      const dx = u.x - p.x, dz = u.z - p.z, d = Math.hypot(dx, dz), min = p.r + u.r + 0.1;
      if (d < min && d > 1e-3 && u.act !== 'work') { const k = Math.min(min - d, 5 * dt); u.x += (dx / d) * k; u.z += (dz / d) * k; }
      resolveCircle(this.solids, this.size, u, u.r);
    }
    for (let i = 0; i < this.enemies.length; i++) {
      const e = this.enemies[i]; if (e.state === 'lunge') continue;
      const dx = e.x - p.x, dz = e.z - p.z, d = Math.hypot(dx, dz), min = p.r + e.r;
      if (d < min && d > 1e-3) { e.x += (dx / d) * (min - d); e.z += (dz / d) * (min - d); }
      for (let j = i + 1; j < this.enemies.length; j++) {
        const b = this.enemies[j], ex = b.x - e.x, ez = b.z - e.z, q = Math.hypot(ex, ez);
        if (q < 1 && q > 1e-3) { const k = Math.min((1 - q) / 2, 2 * dt); e.x -= (ex / q) * k; e.z -= (ez / q) * k; b.x += (ex / q) * k; b.z += (ez / q) * k; }
      }
      resolveCircle(this.solids, this.size, e, e.r);
    }
    resolveCircle(this.solids, this.size, p, p.r);
  }

  // ---- 隊友 ----
  slotGoal(u) {
    const p = this.player, sn = Math.sin(p.yaw), cs = Math.cos(p.yaw), nav = this.nav(u.r);
    // 站位以行進方向為準；靠近玩家時縮小隊形，讓機體轉頭時不必全隊大搬家
    if (u.fy === undefined) u.fy = p.yaw;
    if (p.moving > 1.2) u.fy += angDiff(Math.atan2(-p.vx, -p.vz), u.fy) * 0.06;
    const s = Math.sin(u.fy), c = Math.cos(u.fy);
    for (const k of [1, 0.65]) {
      const g = { x: p.x + (c * u.slot[0] + s * u.slot[1]) * k, z: p.z + (-s * u.slot[0] + c * u.slot[1]) * k };
      if (nav.isFree(g.x, g.z) && sweepFree(this.solids, p, g, u.r)) { u.queued = false; return g; }
    }
    u.queued = true;
    // 窄路：沿玩家走過的路排成一列
    let need = p.r + 1.1 + u.i * 1.25, i = this.trail.length - 1, cur = p;
    for (; i >= 0; i--) { const q = this.trail[i], d = dist(cur, q); if (need <= d) return q; need -= d; cur = q; }
    return nav.at(nav.cell({ x: p.x + sn * 2, z: p.z + cs * 2 }));
  }
  /** 隊友站在玩家正前方的路上就往旁邊讓。 */
  sidestep(u) {
    const p = this.player, v = Math.hypot(p.vx, p.vz); if (v < 0.8) return null;
    const nx = p.vx / v, nz = p.vz / v, dx = u.x - p.x, dz = u.z - p.z, a = dx * nx + dz * nz, l = dx * -nz + dz * nx;
    if (a < 0 || a > 3.2 || Math.abs(l) > p.r + 0.6) return null;
    for (const side of l >= 0 ? [1, -1] : [-1, 1]) {
      const w = side * (p.r + 1), g = { x: p.x + nx * (a + 0.4) - nz * w, z: p.z + nz * (a + 0.4) + nx * w };
      if (this.nav(u.r).isFree(g.x, g.z) && sweepFree(this.solids, u, g, u.r)) return g;
    }
    return null;
  }

  stepAlly(u, dt) {
    const p = this.player;
    u.cd = Math.max(0, u.cd - dt); u.t += dt;
    if (u.stun > 0) { u.stun -= dt; u.anim = 'stagger'; u.speed = 0; return; }
    if (u.strike > 0) { u.strike -= dt; u.anim = 'strike'; u.speed = 0; return; }
    u.act = null;
    const out = this.evict(u);
    if (out) { this.drive(u, out, 5, dt); u.anim = 'run'; return; }
    if (u.id === 'iris' && u.task) return this.irisWork(u, dt);

    const threat = this.threat(u);
    let goal = null, hurry = false;
    if (threat && dist(threat, p) < 11) {
      const e = threat, nav = this.nav(u.r);
      if (u.role === 'slash' || u.role === 'flank') {
        // Rin 斜 45 度切入，Vesper 取正側面；不從正面排隊
        const base = Math.atan2(p.x - e.x, p.z - e.z), a = base + (u.role === 'slash' ? -Math.PI / 4 : Math.PI / 2), R = u.role === 'slash' ? 1.5 : 2.4;
        const g = { x: e.x + Math.sin(a) * R, z: e.z + Math.cos(a) * R };
        const open = e.kind !== 'nyx' || e.state === 'recover' || e.state === 'stagger';
        if (u.cd <= 0 && open && nav.isFree(g.x, g.z)) { goal = g; hurry = true; }
        if (u.cd <= 0 && open && dist(u, e) < R + 0.7 && lineOfSight(this.solids, { ...u, y: 1.2 }, { ...e, y: 1.2 })) {
          u.strike = 0.5; u.cd = e.kind === 'nyx' ? 4.5 : 10; u.yaw = yawTo(u, e); u.anim = 'strike'; this.emit('slash', { by: u.id, x: e.x, z: e.z });
          if (e.kind === 'nyx') { e.cd = Math.max(e.cd, 2.5); this.setState(e, 'retreat'); } else { e.stun = 1.2; e.state = 'stagger'; }
          return;
        }
      } else if (u.role === 'shield') {
        // Bastion 站在威脅與後排之間，玩家要走時讓開
        const back = this.byId.iris.task ? this.byId.iris : p, d = Math.max(1e-3, dist(e, back)), R = back === p ? p.r + 1.6 : 1.7;
        // 盾很重：每 3 秒才換一次掩護角度，留給 Nyx 繞、也留給玩家補
        if (!u.cover || u.cover.of !== back || this.time > u.cover.until) u.cover = { of: back, until: this.time + 3, nx: (e.x - back.x) / d, nz: (e.z - back.z) / d };
        const g = { x: back.x + u.cover.nx * R, z: back.z + u.cover.nz * R };
        // Nyx 起手後他不再補位，那一刀留給玩家切
        if (e.kind === 'nyx' && (e.state === 'windup' || e.state === 'lunge')) goal = { x: u.x, z: u.z };
        else if (nav.isFree(g.x, g.z)) { goal = g; hurry = true; }
        if (goal) u.act = 'guard';
      }
    }
    if (u.role === 'medic' && !goal) {
      const o = this.objs.filter((q) => !q.done && q.kind === 'worker' && dist(q, p) < 9).sort((a, b) => dist(a, p) - dist(b, p))[0];
      if (o) goal = this.beside(o, u, 1.7);
    }
    const dodge = this.sidestep(u);
    if (dodge) { goal = dodge; hurry = true; u.act = null; }
    goal ||= this.slotGoal(u);
    const d = dist(u, goal), sp = hurry ? 5.8 : d > 5 ? 7.6 : d > 1.6 ? Math.max(4.4, Math.min(7.4, p.moving * 1.15)) : 2.6;
    // 到位後不抖動
    if (u.rest && d < 0.9 && !hurry) { u.speed = 0; } else { u.rest = this.drive(u, goal, sp, dt, null, 0.25); }
    if (u.speed === 0) { const e = threat && dist(threat, u) < 12 ? threat : null; this.turn(u, e ? yawTo(u, e) : p.yaw, dt * 4); u.anim = u.act === 'guard' ? 'guard' : 'idle'; } else u.anim = u.speed > 3.4 ? 'run' : 'walk';
  }
  threat(u) {
    let b = null, bd = 13;
    for (const e of this.enemies) { const d = dist(e, u); if (d < bd && (e.kind !== 'guard' || e.alert)) { bd = d; b = e; } }
    return b;
  }
  /** 目標旁一個站得下、又不壓到機體的位置。 */
  beside(o, u, R = 0.95) {
    const nav = this.nav(u.r), base = Math.atan2(u.x - o.x, u.z - o.z);
    let best = null, bs = 1e9;
    for (let k = 0; k < 12; k++) {
      const a = base + (k / 12) * TAU, g = { x: o.x + Math.sin(a) * R, z: o.z + Math.cos(a) * R };
      if (!nav.isFree(g.x, g.z)) continue;
      const s = dist(g, u) + (this.workers.some((w) => w.state === 'locked' && dist(w, g) < 0.6) ? 5 : 0) + (dist(g, this.player) < this.player.r + u.r + 0.1 ? 5 : 0);
      if (s < bs) { bs = s; best = g; }
    }
    return best || { x: o.x, z: o.z };
  }
  irisWork(u, dt) {
    const o = u.task;
    if (o.done || o.op === 'player') { u.anim = 'idle'; if (o.done) u.task = null; return; }
    if (dist(u, o) > 1.35) {
      if (o.op === 'iris') { o.op = null; o.progress = 0; }
      if (!u.spot || u.spotFor !== o || !u.path) { u.spot = this.beside(o, u); u.spotFor = o; }
      this.drive(u, u.spot, 5.6, dt); u.anim = 'run'; return;
    }
    u.act = 'work'; u.speed = 0; u.anim = 'work'; u.path = null; this.turn(u, yawTo(u, o), dt * 10);
    if (o.op !== 'iris') { o.op = 'iris'; o.progress = 0; }
    o.progress = Math.min(1, o.progress + dt / IRIS_WORK);
    if (o.progress >= 1) this.finish(o, 'iris');
  }

  // ---- 工人 ----
  stepWorker(w, dt) {
    if (w.state === 'locked') return;
    if (w.state === 'run') {
      this.drive(w, this.exit, 4.6, dt); w.anim = 'run';
      if (dist(w, this.exit) < 1.4) { w.state = 'safe'; w.t = 0; this.emit('safe', { worker: w }); }
    } else if (w.state === 'safe') { w.t += dt; w.speed = 0; w.anim = 'idle'; if (w.t > 1.2) w.state = 'gone'; }
  }

  // ---- 敵人共用 ----
  setState(e, s) { e.state = s; e.t = 0; e.path = null; e.goal = null; }
  operator() {
    const i = this.byId.iris;
    if (i.task) return { unit: i, obj: i.task, busy: i.act === 'work' && i.stun <= 0 };
    if (this.operating) return { unit: this.player, obj: this.operating, busy: true };
    return null;
  }
  interrupt(op) {
    if (!op || op.obj.done) return;
    op.obj.progress = 0; op.obj.op = null; this.stats.interrupts++;
    if (op.unit === this.player) this.operating = null; // 按著不放就從頭重算
    this.emit('interrupt', { obj: op.obj, by: op.unit.id });
  }
  hitMember(u, dmg) {
    if (u === this.player) { this.damage(dmg); u.brace = 0.5; } else { u.stun = 1.1; u.strike = 0; }
    this.emit('hit', { target: u.id, x: u.x, z: u.z });
  }
  crowd(q, but) { let s = 0; for (const u of [this.player, ...this.squad]) if (u !== but) s += Math.max(0, 3.5 - dist(u, q)); return s; }

  // ---- Nyx ----
  /** 線段上有沒有機體或 Bastion 擋著。 */
  laneBlocked(a, b, mark) {
    const L = dist(a, b) || 1, nx = (b.x - a.x) / L, nz = (b.z - a.z) / L;
    // 沿突進線首次碰到圓的距離；身體要比目標先被碰到才算擋住
    const entry = (u, r) => {
      const dx = u.x - a.x, dz = u.z - a.z, t = dx * nx + dz * nz, h = Math.abs(dx * nz - dz * nx);
      return h >= r || t < 0 ? Infinity : t - Math.sqrt(r * r - h * h);
    };
    const goal = L - 0.85;
    return [this.player, this.byId.bastion].some((u) => u !== mark && !u.lost && entry(u, u.r + 0.45) < goal);
  }
  stepNyx(e, dt) {
    const p = this.player; e.t += dt; e.cd = Math.max(0, e.cd - dt); e.think -= dt;
    const op = this.operator(), out = this.evict(e);
    if (out) { this.drive(e, out, 6, dt); e.anim = 'run'; return; }
    switch (e.state) {
      case 'stalk': {
        // 玩家一靠近還鎖著的工人，她就先繞到有角度的位置等
        const bait = op ? null : this.objs.find((o) => !o.done && o.kind === 'worker' && dist(o, p) < 8);
        const mark = op ? op.unit : bait && e.t < 9 ? this.byId.iris : this.looseMember(e);
        const go = op ? op.busy && op.obj.progress > 0.04 : e.t > (bait ? 9 : 7);
        const at = op ? (op.busy ? op.unit : op.obj) : bait && e.t < 9 ? bait : mark, d = dist(e, at);
        if (go && e.cd <= 0 && d > 3 && d < 9.2 && sweepFree(this.solids, e, at, e.r) && !this.laneBlocked(e, at, mark)) {
          this.setState(e, 'windup'); e.mark = mark; e.op = op; this.emit('windup', { x: e.x, z: e.z }); return;
        }
        if (e.think <= 0) { e.think = 0.45; e.goal = this.nyxGoal(e, op || bait, at, mark); }
        const run = op || bait || dist(e, p) < 7;
        // 平時沿外側走，繞開玩家近身範圍
        const arrived = this.drive(e, e.goal, run ? 6.6 : 3.4, dt, (x, z) => { const q = Math.hypot(x - p.x, z - p.z); return q < 6 ? (6 - q) * 1.2 : 0; }, 0.4);
        e.anim = arrived ? 'stalk' : run ? 'run' : 'walk';
        if (arrived) this.turn(e, yawTo(e, at), dt * 8);
        break;
      }
      case 'windup': {
        // 拔刀、壓低、後腳蹬水：0.8 秒可讀的起手
        e.speed = 0; e.anim = 'windup'; this.turn(e, yawTo(e, e.mark), dt * 14);
        if (e.t >= 0.8) {
          const d = dist(e, e.mark) || 1; e.dir = { x: (e.mark.x - e.x) / d, z: (e.mark.z - e.z) / d };
          e.left = Math.min(d + 1.2, 10.5); this.setState(e, 'lunge'); this.emit('lunge', { x: e.x, z: e.z });
        }
        break;
      }
      case 'lunge': {
        e.anim = 'lunge'; e.speed = 13;
        const s = Math.min(e.left, 13 * dt); e.x += e.dir.x * s; e.z += e.dir.z * s; e.left -= s;
        const wall = resolveCircle(this.solids, this.size, e, e.r), b = this.byId.bastion;
        const body = !p.lost && dist(e, p) < p.r + e.r + 0.05 ? p : e.mark !== b && dist(e, b) < b.r + e.r + 0.05 ? b : null;
        const gap = (u) => dist(e, u) - u.r;
        if (body && body !== e.mark && gap(body) <= gap(e.mark)) {
          if (body === p) { this.stats.blocks++; p.brace = 0.7; this.damage(12); }
          e.side = Math.atan2(e.x - e.mark.x, e.z - e.mark.z);
          this.emit('blocked', { by: body.id, x: e.x, z: e.z }); this.setState(e, 'stagger'); e.cd = 6; return;
        }
        if (dist(e, e.mark) < e.mark.r + e.r + 0.15) {
          const now = this.operator();
          if (now && now.unit === e.mark && (now.busy || now.obj.progress > 0)) this.interrupt(now);
          this.hitMember(e.mark, 12); e.side = Math.atan2(e.x - e.mark.x, e.z - e.mark.z);
          this.setState(e, 'recover'); e.cd = 3; return;
        }
        if (wall || e.left <= 0) { this.setState(e, 'recover'); e.cd = 2.6; }
        break;
      }
      case 'stagger': e.anim = 'stagger'; e.speed = 0; if (e.t > 0.9) this.setState(e, 'retreat'); break;
      case 'recover': e.anim = 'recover'; e.speed = 0; if (e.t > 0.55) this.setState(e, 'retreat'); break;
      case 'retreat': {
        e.goal ||= this.farPoint(e); e.anim = 'run';
        if (this.drive(e, e.goal, 6.8, dt, null, 0.5) || e.t > 4) this.setState(e, 'stalk');
        break;
      }
    }
  }
  looseMember(e) {
    // 沒人作業時，挑離其他人最遠的一位騷擾；機體也算
    return [this.player, ...this.squad].filter((u) => !u.lost).sort((a, b) => this.crowd(a, a) + dist(a, e) * 0.15 - this.crowd(b, b) - dist(b, e) * 0.15)[0];
  }
  nyxGoal(e, op, at, mark) {
    const nav = this.nav(e.r), p = this.player;
    const f = nav.flood(e, (x, z) => { const q = Math.hypot(x - p.x, z - p.z); return q < 6 ? (6 - q) * 1.2 : 0; });
    let best = null, bs = 1e9;
    const radii = op || e.t > 5.5 ? [4.5, 6, 7.5] : [9, 11.5, 14];
    for (const R of radii) for (let k = 0; k < 16; k++) {
      const a = (k / 16) * TAU, q = { x: at.x + Math.sin(a) * R, z: at.z + Math.cos(a) * R };
      if (!nav.isFree(q.x, q.z)) continue;
      let s = nav.cost(f, q); if (s === Infinity) continue;
      if (radii[0] < 9) {
        if (!sweepFree(this.solids, q, at, e.r)) continue; // 不能隔牆突進
        if (this.laneBlocked(q, at, mark)) s += 14;
        s += this.crowd(q, mark) * 2;
        const land = { x: at.x - Math.sin(a) * 1, z: at.z - Math.cos(a) * 1 }; // 落點也避開人群
        s += this.crowd(land, mark) * 0.8;
        if (e.side !== null && Math.abs(angDiff(a, e.side)) < 0.7) s += 6; // 剛被擋過就換一側
      } else {
        const seen = lineOfSight(this.solids, { x: p.x, y: p.eye, z: p.z }, { ...q, y: 1.2 });
        s += (seen ? 8 : 0) + this.crowd(q) * 3;
      }
      if (s < bs) { bs = s; best = q; }
    }
    return best || this.farPoint(e);
  }
  farPoint(e) {
    const nav = this.nav(e.r), f = nav.flood(e), p = this.player; let best = null, bs = 1e9;
    for (let k = 0; k < 40; k++) {
      const q = { x: this.rand() * this.size[0], z: this.rand() * this.size[1] };
      if (!nav.isFree(q.x, q.z)) continue;
      const c = nav.cost(f, q); if (c > 26) continue;
      const seen = lineOfSight(this.solids, { x: p.x, y: p.eye, z: p.z }, { ...q, y: 1.2 });
      const s = Math.abs(c - 11) + (seen ? 7 : 0) + this.crowd(q) * 3 + Math.max(0, 8 - dist(q, p)) * 2;
      if (s < bs) { bs = s; best = q; }
    }
    return best || e.home;
  }

  // ---- 其他地圖的追擊替身 ----
  stepGuard(e, dt) {
    const p = this.player; e.t += dt; e.cd = Math.max(0, e.cd - dt); e.think -= dt;
    const out = this.evict(e);
    if (out) { this.drive(e, out, 5, dt); e.anim = 'run'; return; }
    if (e.state === 'stagger') { e.stun -= dt; e.anim = 'stagger'; e.speed = 0; if (e.stun <= 0) { this.setState(e, 'back'); e.cd = 2; } return; }
    const team = [p, ...this.squad].filter((u) => !u.lost);
    const seen = team.filter((u) => dist(u, e) < 13 && lineOfSight(this.solids, { x: e.x, y: 1.6, z: e.z }, { x: u.x, y: u === p ? p.eye : 1.4, z: u.z }));
    if (seen.length) { const first = !e.alert; e.alert = 5; const w = (u) => dist(u, e) * (u === p ? 0.6 : 1) * (u === e.mark ? 0.7 : 1);
      if (e.state !== 'windup' && e.state !== 'strike') e.mark = seen.sort((x, y) => w(x) - w(y))[0]; // 出手途中不換目標
      // 發現目標時通知附近同伴，從不同側包過來
      if (first) { this.emit('alert', { x: e.x, z: e.z }); for (const m of this.enemies) if (m !== e && !m.alert && dist(m, e) < 24) { m.alert = 7; m.mark = e.mark; } } }
    else if (e.alert) { e.alert = Math.max(0, e.alert - dt); if (!e.alert) { e.mark = null; this.setState(e, 'stalk'); } }
    if (e.mark && dist(e.home, e) > 24) { e.alert = 0; e.mark = null; }

    if (e.state === 'windup') {
      e.speed = 0; e.anim = 'windup'; if (e.t < 0.35 && e.mark) this.turn(e, yawTo(e, e.mark), dt * 10);
      if (e.t >= 0.65) {
        this.setState(e, 'strike');
        const u = e.mark;
        if (u && dist(u, e) < 1.75 + u.r && Math.abs(angDiff(yawTo(e, u), e.yaw)) < 0.8 && lineOfSight(this.solids, { ...e, y: 1.2 }, { x: u.x, y: 1.2, z: u.z })) {
          const op = this.operator(); if (op && op.unit === u && op.busy) this.interrupt(op);
          this.hitMember(u, 10);
        }
      }
      return;
    }
    if (e.state === 'strike') { e.anim = 'strike'; e.speed = 0; if (e.t > 0.45) { this.setState(e, 'back'); e.cd = 1.6 + this.rand(); } return; }
    if (!e.mark) {
      // 守在自己的位置附近小幅巡邏
      if (e.think <= 0) { e.think = 3 + this.rand() * 2; const a = this.rand() * TAU, q = { x: e.home.x + Math.sin(a) * 2.2, z: e.home.z + Math.cos(a) * 2.2 }; e.goal = this.nav(e.r).isFree(q.x, q.z) ? q : e.home; }
      const there = this.drive(e, e.goal || e.home, dist(e, e.home) > 5 ? 3.6 : 1.4, dt); e.anim = there ? 'idle' : 'walk';
      return;
    }
    const u = e.mark, d = dist(e, u);
    if (e.state === 'back') {
      e.goal ||= this.standoff(e, u, 5.5, 7.5);
      const there = this.drive(e, e.goal, 3.8, dt); e.anim = there ? 'stalk' : 'walk';
      if (there) this.turn(e, yawTo(e, u), dt * 6);
      if (e.cd <= 0) this.setState(e, 'stalk');
      return;
    }
    if (d < 1.25 + u.r && e.cd <= 0 && lineOfSight(this.solids, { ...e, y: 1.2 }, { x: u.x, y: 1.2, z: u.z })) { this.setState(e, 'windup'); return; }
    if (e.think <= 0) { e.think = 0.5; e.goal = d > 3.7 ? this.standoff(e, u, 2.4, 3) : { x: u.x, z: u.z }; }
    // 避開同伴正在走的路，自然分成兩翼
    const mates = this.enemies.filter((q) => q !== e && q.path && q.mark);
    this.drive(e, e.goal, 4.7, dt, d > 5 && mates.length ? (x, z) => { let c = 0; for (const m of mates) { if (Math.hypot(m.x - x, m.z - z) < 2.5) c += 2; for (let i = 0; i < m.path.length; i += 3) if (Math.hypot(m.path[i].x - x, m.path[i].z - z) < 1.6) { c += 1.5; break; } } return c; } : null, 0.3);
    e.anim = 'run';
  }
  /** 全隊考量的站位：離人群遠、和同伴拉開角度、看得到目標。 */
  standoff(e, u, r0, r1) {
    const nav = this.nav(e.r), f = nav.flood(e); let best = null, bs = 1e9;
    for (const R of [r0, r1]) for (let k = 0; k < 14; k++) {
      const a = (k / 14) * TAU, q = { x: u.x + Math.sin(a) * R, z: u.z + Math.cos(a) * R };
      if (!nav.isFree(q.x, q.z) || !sweepFree(this.solids, q, u, 0.2)) continue;
      let s = nav.cost(f, q) + this.crowd(q, u) * 1.5;
      for (const m of this.enemies) if (m !== e && m.mark) { const g = m.goal || m, w = Math.abs(angDiff(a, Math.atan2(g.x - u.x, g.z - u.z))); if (w < 1.3) s += (1.3 - w) * 7; }
      if (s < bs) { bs = s; best = q; }
    }
    return best || { x: u.x, z: u.z };
  }
}
export { yawTo, angDiff, circleFree };
