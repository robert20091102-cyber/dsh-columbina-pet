// 歪歪大戰場 — 戰鬥系統：碰撞、傷害、投射物、範圍效果
'use strict';

const PROJ = {
  // g：重力；wind：受風影響；spin：旋轉；stick：插在地上
  arrow: { g: 12, wind: 1, stick: 1, snd: 'bow' }, bolt: { g: 4, stick: 1, snd: 'bow' }, javelin: { g: 12, wind: 0.6, stick: 1, snd: 'throw' },
  dart: { g: 8, wind: 1, snd: 'throw' }, rock: { g: 14, wind: 0.5, spin: 1, snd: 'throw' }, boulder: { g: 14, spin: 1, snd: 'boom' },
  axe: { g: 12, wind: 0.5, spin: 2, snd: 'throw' }, bullet: { g: 2, snd: 'gun' }, grenade: { g: 14, spin: 1, snd: 'throw' },
  cannonball: { g: 10, snd: 'boom' }, bomb: { g: GRAV, snd: null }, rocket: { g: 5, wobble: 1, snd: 'zap', trail: '#ffb030' },
  firebottle: { g: 14, spin: 1, snd: 'throw' }, frost: { g: 7, spin: 1, snd: 'magic', trail: '#bfefff' },
  missile: { g: 0, snd: 'magic', trail: '#c08aff' }, fireball: { g: 3, snd: 'magic', trail: '#ff8a1a' }, meteor: { g: 0, spin: 0.5, snd: 'magic', trail: '#ff6a1a' },
  duck: { g: 16, wind: 0.5, spin: 1, snd: 'throw' }, confetti: { g: 12, spin: 1, snd: 'boom', trail: '#ff5ca8' },
};
const HIGH_ARC = { boulder: 1, grenade: 0, firebottle: 0 };

const B = {
  units: [], alive: [[], []], corpses: [], proj: [], zones: [], floaters: [],
  grid: new Map(), time: 0, over: false, shake: 0, stats: null, hazardT: 5, running: false,

  reset() {
    for (const u of this.units) u.dispose();
    for (const p of this.proj) if (p.mesh) W.scene.remove(p.mesh);
    for (const z of this.zones) if (z.mesh) W.scene.remove(z.mesh);
    this.units = []; this.alive = [[], []]; this.corpses = []; this.proj = []; this.zones = []; this.floaters = [];
    this.time = 0; this.over = false; this.shake = 0; this.hazardT = 6; this.vipDead = false; this.running = false;
    // 關卡機制：敵軍援軍、時間限制、堅守秒數
    this.reinf = []; this.timeLimit = 0; this.survive = 0; this.timedOut = false; this.onEvent = null;
    // 攻防關卡：focus[隊伍] 是該隊的主堡（對手沒事做時會衝過去）；objective 是攻城時要打倒的目標
    this.focus = [null, null]; this.objective = null;
    this.stats = [0, 1].map(() => ({ spent: 0, lost: 0, kills: 0, dmg: 0, count: 0, startCount: 0 }));
    this.ev = { kills: 0, falls: 0, lava: 0, revives: 0, possKills: 0, lost: 0, highFly: false };
    FX.clear();
  },
  spawn(def, team, x, z, opt) {
    const u = new Unit(def, team, x, z, opt);
    this.units.push(u);
    this.alive[team].push(u);
    if (!(opt && opt.summoned)) { this.stats[team].spent += def.cost; this.stats[team].startCount++; }
    return u;
  },
  arrive(r) {
    for (const e of r.army) {
      const u = this.spawn(UNITS[e.u], 1, e.x, e.z);
      u.snapPose();
      FX.emit(e.x, H(e.x, e.z) + 0.2, e.z, 5, { color: '#d8c8a8', speed: 3, up: true, life: 0.6, size: 0.5 });
    }
    if (this.onEvent) this.onEvent('reinf', r);
  },
  remove(u) {
    u.dispose();
    this.units.splice(this.units.indexOf(u), 1);
    const a = this.alive[u.team]; const i = a.indexOf(u); if (i >= 0) a.splice(i, 1);
    if (!u.summoned) { this.stats[u.team].spent -= u.def.cost; this.stats[u.team].startCount--; }
  },

  // ── 空間格子 ──
  rebuildGrid() {
    const g = this.grid;
    for (const arr of g.values()) arr.length = 0;
    for (const u of this.units) {
      if (!u.alive) continue;
      const k = ((Math.floor(u.pos.x / 4) + 64) << 8) | (Math.floor(u.pos.z / 4) + 64);
      let a = g.get(k); if (!a) { a = []; g.set(k, a); }
      a.push(u);
    }
  },
  near(x, z, r, fn) {
    const x0 = Math.floor((x - r) / 4), x1 = Math.floor((x + r) / 4), z0 = Math.floor((z - r) / 4), z1 = Math.floor((z + r) / 4);
    for (let i = x0; i <= x1; i++) for (let j = z0; j <= z1; j++) {
      const a = this.grid.get(((i + 64) << 8) | (j + 64));
      if (a) for (let k = 0; k < a.length; k++) fn(a[k]);
    }
  },
  forEachEnemyNear(u, x, z, r, fn) {
    this.near(x, z, r + 2.5, e => { if (e.team !== u.team && e.alive && (e.pos.x - x) ** 2 + (e.pos.z - z) ** 2 < (r + e.r) ** 2) fn(e); });
  },

  step(dt) {
    if (!this.running) return;
    this.time += dt;
    // 援軍到了時間就出現；敵軍被提早清光時，下一波立刻趕到
    while (this.reinf.length && (this.time >= this.reinf[0].t || this.alive[1].every(u => u.def.ai === 'none'))) this.arrive(this.reinf.shift());
    this.rebuildGrid();
    // 先保存清單，因為更新途中可能有單位死亡或被召喚
    const list = this.units.slice();
    for (const u of list) u.update(dt, this);
    this.alive[0] = this.units.filter(u => u.alive && u.team === 0);
    this.alive[1] = this.units.filter(u => u.alive && u.team === 1);
    this.collide(dt);
    this.updateProj(dt);
    this.updateZones(dt);
    this.hazards(dt);
    this.cleanupCorpses();
    if (this.shake > 0) this.shake = Math.max(0, this.shake - dt * 2.5);
  },

  collide(dt) {
    const done = new Set();
    for (const a of this.units) {
      if (!a.alive || a.rag) continue;
      const fa = a.def.fly && a.altitude() > 2.5;
      this.near(a.pos.x, a.pos.z, a.r + 2.2, b => {
        if (b === a || !b.alive || b.rag || b.id < a.id) return;
        if (fa !== (b.def.fly && b.altitude() > 2.5)) return;
        const dx = b.pos.x - a.pos.x, dz = b.pos.z - a.pos.z, rr = a.r + b.r;
        const dd = dx * dx + dz * dz;
        if (dd >= rr * rr) return;
        const dist = Math.sqrt(dd) || 0.01, ov = rr - dist, nx = dx / dist, nz = dz / dist;
        const ma = a.def.spd === 0 ? 1e4 : a.mass, mb = b.def.spd === 0 ? 1e4 : b.mass, wa = mb / (ma + mb), wb = ma / (ma + mb);
        a.pos.x -= nx * ov * wa; a.pos.z -= nz * ov * wa;
        b.pos.x += nx * ov * wb; b.pos.z += nz * ov * wb;
        if (a.team !== b.team) { this.trample(a, b, nx, nz); this.trample(b, a, -nx, -nz); }
      });
    }
  },
  trample(a, b, nx, nz) {
    const d = a.def;
    const sp = Math.hypot(a.vel.x, a.vel.z);
    if (d.charge && sp > d.spd * 0.55 && a.abil.trample <= this.time) {
      a.abil.trample = this.time + 0.25;
      const I = Math.min(30, sp * a.mass * 0.25) * (1 + d.charge * 0.4);
      b.impulse(nx * I, I * 0.45, nz * I);
      this.damage(b, d.dmg * 0.35 * d.charge, a, { melee: 1 });
      SFX.hit(true);
    } else if (d.crush || (a.mass >= 20 && b.mass < 3)) {
      if (a.abil.crush <= this.time) {
        a.abil.crush = this.time + 0.3;
        this.damage(b, d.crush ? 10 : 4, a, { melee: 1 });
        b.impulse(nx * 3 * b.mass, 1.5 * b.mass, nz * 3 * b.mass);
      }
    }
  },

  // ── 傷害 ──
  damage(u, amt, src, opt) {
    if (!u.alive || amt <= 0) return 0;
    opt = opt || {};
    const d = u.def;
    if (!opt.dot && !opt.aoe && d.dodge && Math.random() < d.dodge) { this.floater(u, '閃', '#9ee6ff'); return 0; }
    if (src && d.shield && !opt.dot && !opt.aoe) {
      const dx = src.pos.x - u.pos.x, dz = src.pos.z - u.pos.z, dl = Math.hypot(dx, dz) || 1;
      if ((Math.sin(u.face) * dx + Math.cos(u.face) * dz) / dl > 0.3) { amt *= opt.proj ? 0.3 : 0.55; SFX.clank(); }
    }
    if (src && src.def.bonus && src.def.bonus[d.kind]) amt *= src.def.bonus[d.kind];
    if (d.struct && src && src.def && src.def.siege) amt *= src.def.siege;
    if (!opt.dot) amt *= 1 - d.armor;
    if (u.vip) amt *= 0.8;
    u.hp -= amt;
    u.flash = 0.12;
    if (src && src.alive !== undefined) {
      src.dmgDone += amt;
      this.stats[src.team].dmg += amt;
      if (src.def.lifesteal && src.alive) src.hp = Math.min(src.maxHp, src.hp + amt * src.def.lifesteal);
    }
    if (!opt.dot) {
      if (amt >= 4) this.floater(u, Math.round(amt), u.team === 0 ? '#ffd0c8' : '#ffffff', amt > 80);
      if (src && src.def.slow) u.slowT = Math.max(u.slowT, src.def.slow);
      if (opt.slow) u.slowT = Math.max(u.slowT, opt.slow);
      const burn = opt.burn || (src && !opt.aoe && src.def.burn && !src.def.cone ? src.def.burn : null);
      if (burn) { u.burnT = Math.max(u.burnT, burn.t); u.burnDps = Math.max(u.burnDps, burn.dps); }
      const poi = opt.poison || (src && src.def.poison);
      if (poi) { u.poisonT = Math.max(u.poisonT, poi.t); u.poisonDps = Math.max(u.poisonDps, poi.dps); }
      u.lastHitBy = src;
    }
    if (u.hp <= 0) this.kill(u, src || u.lastHitBy, opt.cause);
    return amt;
  },
  floater(u, text, color, big) {
    if (this.floaters.length > 120) return;
    this.floaters.push({ x: u.pos.x + (Math.random() - 0.5) * 0.6, y: u.pos.y + u.height + 0.3, z: u.pos.z, text: String(text), color, t: 0, big });
  },
  kill(u, src, cause) {
    if (!u.alive) return;
    u.alive = false; u.hp = 0; u.deadT = 0; u.sleep = 0;
    const st = this.stats[u.team];
    if (!u.summoned) st.lost += u.def.cost;
    if (src && src !== u && src.team !== u.team) { src.kills++; this.stats[src.team].kills++; }
    if (u.vip) this.vipDead = true;
    const ev = this.ev;
    if (u.team === 1) { ev.kills++; if (cause === 'fall') ev.falls++; if (cause === 'lava') ev.lava++; if (src && src.possessed) ev.possKills++; }
    else if (!u.summoned) ev.lost++;
    const d = u.def;
    if (u.hasSkel) {
      u.rag = true;
      if (d.kind === 'mount') for (let i = 0; i < 7; i++) u.Pv[i].add(_a.set((Math.random() - 0.5) * 4, 3, (Math.random() - 0.5) * 4));
      if (src && src.pos) { const dx = u.pos.x - src.pos.x, dz = u.pos.z - src.pos.z, dl = Math.hypot(dx, dz) || 1; for (let i = 0; i < 7; i++) u.Pv[i].add(_a.set(dx / dl * 2, 1.5, dz / dl * 2)); }
    }
    if (u.mGroup && d.kind === 'mach') u.setMaterial(W.matDead);
    if (d.kind === 'mach' && cause !== 'explode') { FX.explosion(u.pos.x, u.pos.y + 0.5, u.pos.z, 1.5); SFX.boom(false); }
    else if (cause !== 'explode') SFX.death();
    if (d.kind === 'beast') SFX.roar();
    if (d.deathBomb) { const e = d.deathBomb; this.explode(u.pos.x, u.pos.y + 0.5, u.pos.z, e.r, e.dmg, e.kb, u.team, u, {}); }
    if (d.split) {
      for (let i = 0; i < d.split.n; i++) {
        const a = i / d.split.n * 6.283;
        const s = this.spawn(UNITS[d.split.u], u.team, u.pos.x + Math.cos(a) * 2, u.pos.z + Math.sin(a) * 2, { summoned: true });
        s.impulse(Math.cos(a) * 6 * s.mass, 8 * s.mass, Math.sin(a) * 6 * s.mass);
      }
      FX.emit(u.pos.x, u.pos.y + 2, u.pos.z, 40, { color: '#9fae8a', speed: 6, life: 1, size: 0.5 });
    }
    if (u.owner) u.owner.summons--;
    this.corpses.push(u);
  },
  revive(c) {
    const i = this.corpses.indexOf(c); if (i >= 0) this.corpses.splice(i, 1);
    c.alive = true; c.hp = c.maxHp * 0.5; c.rag = true; c.stun = 0.5; c.sleep = 0; c.deadT = 0; c.target = null;
    c.burnT = 0; c.poisonT = 0; c.noRevive = true;
    for (const v of c.Pv) v.y += 4;
    this.alive[c.team].push(c);
    if (!c.summoned) this.stats[c.team].lost -= c.def.cost;
    if (c.team === 0) { this.ev.revives++; if (!c.summoned) this.ev.lost--; }
    FX.emit(c.pos.x, c.pos.y + 0.5, c.pos.z, 30, { color: '#ffe07a', speed: 2, up: true, life: 1.2, size: 0.4, g: -4 });
    FX.flash(c.pos.x, c.pos.y + 1, c.pos.z, 1.6, 0xffe07a);
    SFX.heal();
  },
  cleanupCorpses() {
    if (this.corpses.length > 350) {
      const c = this.corpses.shift();
      c.dispose();
      this.units.splice(this.units.indexOf(c), 1);
    }
  },

  // 近戰命中
  strike(u, T) {
    const d = u.def;
    if (!u.alive) return;
    const F = u.fwd(_F);
    const sp = Math.hypot(u.vel.x, u.vel.z);
    let dmg = d.dmg * u.bDmg;
    let kb = d.kb;
    if (d.charge) { const k = Math.min(1, sp / d.spd); dmg *= 1 + d.charge * k; kb *= 1 + k * 0.8; }
    const hits = [];
    if (d.whirl) this.forEachEnemyNear(u, u.pos.x, u.pos.z, d.whirl, e => hits.push(e));
    else if (d.arc) this.forEachEnemyNear(u, u.pos.x + F.x * d.range * 0.5, u.pos.z + F.z * d.range * 0.5, d.range * 0.9, e => { if (hits.length < 5) hits.push(e); });
    else if (T && T.alive && u.distTo(T) < d.range + 1.2) hits.push(T);
    else if (u.possessed) this.forEachEnemyNear(u, u.pos.x + F.x * d.range * 0.6, u.pos.z + F.z * d.range * 0.6, d.range * 0.8, e => { if (!hits.length) hits.push(e); });
    let heavy = u.s > 2 || kb > 12;
    for (const e of hits) {
      const dx = e.pos.x - u.pos.x, dz = e.pos.z - u.pos.z, dl = Math.hypot(dx, dz) || 1;
      const done = this.damage(e, dmg, u, { melee: 1 });
      if (done > 0 || !e.alive) {
        const I = kb * (d.w === 'pillow' ? 1.2 : 1);
        e.impulse(dx / dl * I, I * 0.45, dz / dl * I);
        if (e.def.armor >= 0.3) SFX.clank();
      }
    }
    if (hits.length) SFX.hit(heavy);
    if (d.stomp) {
      const x = u.pos.x + F.x * d.range * 0.7, z = u.pos.z + F.z * d.range * 0.7, y = H(x, z);
      this.explode(x, y, z, d.stomp, dmg * 0.45, kb * 0.6, u.team, u, { stomp: 1, noFx: 1, friendly: 0 });
      FX.emit(x, y + 0.2, z, 25, { color: '#b8a888', speed: d.stomp * 2, up: true, life: 0.9, size: 0.7 });
      FX.ring(x, y + 0.1, z, d.stomp);
      this.shake = Math.max(this.shake, 0.35);
    }
    if (d.whirl) FX.ring(u.pos.x, u.pos.y + 1, u.pos.z, d.whirl);
  },
  landStrike(u) {
    const T = u.target;
    if (T && T.alive && u.distTo(T) < 3) { this.damage(T, u.def.dmg * 1.5, u, { melee: 1 }); SFX.hit(false); }
    FX.emit(u.pos.x, u.pos.y + 0.1, u.pos.z, 8, { color: '#c8b89a', speed: 2, up: true, life: 0.5, size: 0.35 });
  },
  flame(u, T) {
    const d = u.def, F = u.fwd(_F), c = d.cone;
    const ox = u.P[4].x, oy = u.P[4].y, oz = u.P[4].z;
    for (let i = 0; i < 3; i++) FX.emit(ox + F.x * 0.5, oy, oz + F.z * 0.5, 1, { color: Math.random() > 0.5 ? '#ff8a1a' : '#ffd23f', vx: F.x * c.range * 1.8, vz: F.z * c.range * 1.8, vy: 0.5, speed: 1.5, life: 0.5, size: 0.6, grow: 2, g: -2, drag: 1 });
    this.forEachEnemyNear(u, u.pos.x + F.x * c.range * 0.5, u.pos.z + F.z * c.range * 0.5, c.range * 0.6, e => {
      const dx = e.pos.x - u.pos.x, dz = e.pos.z - u.pos.z, dl = Math.hypot(dx, dz) || 1;
      if ((dx * F.x + dz * F.z) / dl < 0.75) return;
      this.damage(e, c.dps * d.rate * u.bDmg, u, { aoe: 1, burn: d.burn });
    });
    if (Math.random() < 0.3) SFX.swing();
  },
  explodeUnit(u) {
    const e = u.def.explode;
    this.explode(u.pos.x, u.pos.y + 0.5, u.pos.z, e.r, e.dmg, e.kb, u.team, u, {});
    this.kill(u, u, 'explode');
    u.setMaterial(W.matDead);
  },

  // 範圍爆炸：敵人全額，友軍三成傷害；擊退所有人（包括屍體）
  explode(x, y, z, r, dmg, kb, team, src, opt) {
    opt = opt || {};
    const friendly = opt.friendly !== undefined ? opt.friendly : 0.3;
    for (const e of this.units) {
      const dx = e.pos.x - x, dz = e.pos.z - z, dy = (e.pos.y + 0.5) - y;
      const dd = dx * dx + dz * dz + dy * dy * 0.3;
      const R = r + e.r;
      if (dd > R * R) continue;
      const dist = Math.sqrt(dd), f = 1 - (dist / R) * 0.6, dl = Math.hypot(dx, dz) || 1;
      if (e.alive) {
        const ally = e.team === team;
        if (!ally || friendly > 0) this.damage(e, dmg * f * (ally ? friendly : 1), src, { aoe: 1, burn: opt.burn, slow: opt.slow });
      }
      if (e.team !== team || kb > 15 || friendly > 0) {
        const I = kb * f * (e.team === team ? 0.6 : 1);
        e.impulse(dx / dl * I * Math.max(1, e.mass * 0.15), I * 0.7 * Math.max(1, e.mass * 0.15), dz / dl * I * Math.max(1, e.mass * 0.15));
      }
    }
    if (!opt.noFx) {
      FX.explosion(x, y, z, r, opt.kind);
      if (opt.kind !== 'frost' && opt.kind !== 'magic') SFX.boom(r > 3.5);
      this.shake = Math.max(this.shake, Math.min(1, r * 0.12));
    }
  },

  // ── 遠程攻擊 ──
  muzzle(u, out) {
    const d = u.def, F = u.fwd(_F);
    if (u.hasSkel) return out.copy(u.P[4]).addScaledVector(F, 0.3);
    if (d.mach === 'balloon') return out.copy(u.pos).setY(u.pos.y - 1);
    if (d.kind === 'mach') return out.copy(u.pos).addScaledVector(F, 1.2 * u.s).setY(u.pos.y + u.height * 0.75);
    return out.copy(u.pos).addScaledVector(F, u.r).setY(u.pos.y + u.height * 0.7);
  },
  fire(u, T) {
    const d = u.def, type = d.proj;
    u.recoil = 0.6;
    const o = this.muzzle(u, new V3());
    const tp = T.chestPos(new V3());
    if (type === 'lightning') return this.chain(u, T, o);
    if (type === 'tornado') {
      const dx = tp.x - u.pos.x, dz = tp.z - u.pos.z, dl = Math.hypot(dx, dz) || 1;
      const m = new THREE.Mesh(Models.proj('tornado'), W.matTornado || (W.matTornado = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.6 })));
      W.scene.add(m);
      this.zones.push({ type: 'tornado', x: u.pos.x + dx / dl * 3, z: u.pos.z + dz / dl * 3, vx: dx / dl * d.pspd, vz: dz / dl * d.pspd, t: 5, r: 3.2, team: u.team, src: u, mesh: m, hitCd: new Map() });
      SFX.roar();
      return;
    }
    if (type === 'meteor') {
      const lx = tp.x + T.vel.x * 1.4, lz = tp.z + T.vel.z * 1.4, ly = H(lx, lz);
      const sx = lx - (lx - u.pos.x) * 0.25 + (Math.random() - 0.5) * 6, sz = lz - (lz - u.pos.z) * 0.25, sy = ly + 45;
      const t = 1.5;
      this.addProj(u, type, new V3(sx, sy, sz), new V3((lx - sx) / t, (ly - sy) / t, (lz - sz) / t));
      SFX.magic();
      return;
    }
    if (type === 'bomb') { this.addProj(u, type, o, new V3(u.vel.x, -1, u.vel.z)); return; }
    const sp = PROJ[type];
    const n = d.multi || 1;
    for (let i = 0; i < n; i++) {
      // 預判目標位置並算出拋物線
      let v = d.pspd * (0.95 + Math.random() * 0.1);
      const g = sp.g;
      let px = tp.x, py = tp.y, pz = tp.z;
      for (let it = 0; it < 2; it++) {
        const dx = px - o.x, dz = pz - o.z, dist = Math.hypot(dx, dz);
        const tt = dist / v;
        px = tp.x + T.vel.x * tt * 0.8; pz = tp.z + T.vel.z * tt * 0.8;
      }
      const dx = px - o.x, dz = pz - o.z, dy = py - o.y, dist = Math.hypot(dx, dz) || 0.1;
      let ang;
      if (g < 0.5 || d.homing) ang = Math.atan2(dy, dist);
      else {
        const v2 = v * v, disc = v2 * v2 - g * (g * dist * dist + 2 * dy * v2);
        if (disc < 0) { v = Math.sqrt(g * (dy + Math.hypot(dist, dy))) * 1.02; ang = Math.atan2(v * v, g * dist); }
        else ang = Math.atan((v2 + (d.high ? 1 : -1) * Math.sqrt(disc)) / (g * dist));
      }
      const spread = d.acc * (1 + Math.min(1, dist / 40));
      const yaw = Math.atan2(dx, dz) + (Math.random() - 0.5) * 2 * spread;
      ang += (Math.random() - 0.5) * 2 * spread * 0.6;
      // 強風會讓弓箭手稍微修正，但修不完全
      const vel = new V3(Math.sin(yaw) * Math.cos(ang) * v, Math.sin(ang) * v, Math.cos(yaw) * Math.cos(ang) * v);
      const p = this.addProj(u, type, o.clone().add(_a.set((Math.random() - 0.5) * 0.3 * (n > 1), (Math.random() - 0.5) * 0.3 * (n > 1), 0)), vel);
      if (d.homing) p.homing = T;
      if (n > 1) p.delay = i * 0.06;
    }
    const s = sp.snd;
    if (s) SFX[s](d.kind === 'mach');
  },
  addProj(u, type, pos, vel) {
    const d = u.def;
    const mesh = new THREE.Mesh(Models.proj(type), type === 'missile' || type === 'fireball' || type === 'meteor' || type === 'frost' ? W.matGlow : W.matV);
    mesh.castShadow = type === 'boulder' || type === 'meteor' || type === 'cannonball';
    mesh.position.copy(pos);
    if (type === 'meteor') mesh.scale.setScalar(1.2);
    W.scene.add(mesh);
    const p = { type, team: u.team, src: u, pos, vel, dmg: d.dmg * u.bDmg, aoe: d.aoe, kb: d.kb, pierce: d.pierce || 0, hits: new Set(), life: 8, mesh, bounces: type === 'duck' ? 5 : 0, rolling: false, delay: 0, stuck: 0, spin: new V3(Math.random() * 10, Math.random() * 10, 0) };
    this.proj.push(p);
    return p;
  },
  chain(u, T, o) {
    const d = u.def;
    let cur = T, from = o, dmg = d.dmg * u.bDmg;
    const hit = new Set();
    for (let i = 0; i < (d.chain || 1) && cur; i++) {
      hit.add(cur);
      const to = cur.chestPos(new V3());
      FX.bolt(from, to, 0.07, 0xbfe0ff);
      this.damage(cur, dmg, u, { proj: 1 });
      cur.impulse((Math.random() - 0.5) * 2, 2 * cur.mass, (Math.random() - 0.5) * 2);
      dmg *= 0.85; from = to;
      let next = null, nd = 81;
      this.near(to.x, to.z, 9, e => { if (e.team !== u.team && e.alive && !hit.has(e)) { const dd = (e.pos.x - to.x) ** 2 + (e.pos.z - to.z) ** 2; if (dd < nd) { nd = dd; next = e; } } });
      cur = next;
    }
    SFX.zap();
  },
  hitTest(u, x, y, z, rad) {
    if (u.rag || (!u.alive)) { const p = u.P[0], rr = 0.6 * u.s + rad; return (p.x - x) ** 2 + (p.y - y) ** 2 + (p.z - z) ** 2 < rr * rr; }
    const dx = u.pos.x - x, dz = u.pos.z - z, rr = u.r * 1.1 + rad;
    if (dx * dx + dz * dz > rr * rr) return false;
    let y0 = u.pos.y - 0.2, y1 = u.pos.y + u.height * (u.def.kind === 'mach' ? u.s : 1);
    if (u.def.mach === 'balloon') { y0 = u.pos.y - 1.8; y1 = u.pos.y + 6.5; }
    return y > y0 && y < y1;
  },
  updateProj(dt) {
    const wind = W.wind;
    for (let i = this.proj.length - 1; i >= 0; i--) {
      const p = this.proj[i];
      const sp = PROJ[p.type];
      if (p.delay > 0) { p.delay -= dt; p.mesh.visible = false; continue; }
      p.mesh.visible = true;
      p.life -= dt;
      if (p.stuck) { if (p.life <= 0) { W.scene.remove(p.mesh); this.proj.splice(i, 1); } continue; }
      if (p.life <= 0) { W.scene.remove(p.mesh); this.proj.splice(i, 1); continue; }
      // 運動
      if (p.rolling) {
        p.vel.multiplyScalar(Math.max(0, 1 - dt * 0.9));
        p.pos.addScaledVector(p.vel, dt);
        const gy = H(p.pos.x, p.pos.z);
        p.pos.y = gy + 0.32;
        const sp2 = p.vel.length();
        p.mesh.position.copy(p.pos); p.mesh.rotation.x += sp2 * dt * 3;
        if (sp2 < 2 || gy < -20) { p.life = Math.min(p.life, 1.5); if (sp2 < 0.5) { W.scene.remove(p.mesh); this.proj.splice(i, 1); } continue; }
        this.near(p.pos.x, p.pos.z, 3, e => {
          if (!e.alive || p.hits.has(e) || !this.hitTest(e, p.pos.x, p.pos.y, p.pos.z, 0.4)) return;
          p.hits.add(e);
          const f = sp2 / 20;
          this.damage(e, p.dmg * 0.6 * f, p.src, { aoe: 1 });
          e.impulse(p.vel.x * 0.6, 4 + sp2 * 0.3, p.vel.z * 0.6);
          p.vel.multiplyScalar(0.85);
        });
        continue;
      }
      p.vel.y -= sp.g * dt;
      if (sp.wind) { p.vel.x += wind[0] * sp.wind * dt; p.vel.z += wind[1] * sp.wind * dt; }
      if (p.homing) {
        if (p.homing.alive) {
          const t = p.homing.chestPos(_b);
          _d.subVectors(t, p.pos).normalize().multiplyScalar(p.vel.length());
          p.vel.lerp(_d, Math.min(1, dt * 4));
        } else p.homing = null;
      }
      if (sp.wobble) { p.vel.x += (Math.random() - 0.5) * 20 * dt; p.vel.y += (Math.random() - 0.5) * 20 * dt; p.vel.z += (Math.random() - 0.5) * 20 * dt; }
      const ox = p.pos.x, oy = p.pos.y, oz = p.pos.z;
      p.pos.addScaledVector(p.vel, dt);
      const len = Math.hypot(p.pos.x - ox, p.pos.y - oy, p.pos.z - oz);
      const steps = Math.max(1, Math.ceil(len / 0.5));
      let done = false;
      const rad = p.type === 'boulder' || p.type === 'meteor' ? 0.6 : p.type === 'cannonball' ? 0.35 : 0.15;
      for (let s = 1; s <= steps && !done; s++) {
        const k = s / steps, x = ox + (p.pos.x - ox) * k, y = oy + (p.pos.y - oy) * k, z = oz + (p.pos.z - oz) * k;
        // 命中單位
        if (p.type !== 'meteor' && p.type !== 'bomb') this.near(x, z, 3, e => {
          if (done || !e.alive || e.team === p.team || p.hits.has(e) || !this.hitTest(e, x, y, z, rad)) return;
          p.hits.add(e);
          if (p.aoe) { p.pos.set(x, y, z); this.projBoom(p); done = true; return; }
          // 盾牌擋箭：有機會把箭彈開
          if (e.def.shield && Math.random() < 0.6) {
            const dl = Math.hypot(p.vel.x, p.vel.z) || 1;
            if ((Math.sin(e.face) * -p.vel.x + Math.cos(e.face) * -p.vel.z) / dl > 0.3) {
              SFX.clank(); p.vel.set(-p.vel.x * 0.2 + (Math.random() - 0.5) * 4, 5, -p.vel.z * 0.2); p.pierce = -1; p.hits.add(e); p.life = Math.min(p.life, 1.5); done = true; return;
            }
          }
          const vl = p.vel.length() || 1;
          const dealt = this.damage(e, p.dmg, p.src, { proj: 1 });
          if (p.kb && dealt > 0) e.impulse(p.vel.x / vl * p.kb, p.kb * 0.35, p.vel.z / vl * p.kb);
          else e.impulse(p.vel.x / vl * 0.8, 0, p.vel.z / vl * 0.8);
          SFX.hit(false);
          if (p.type === 'duck') { SFX.squeak(); p.vel.y = Math.abs(p.vel.y) * 0.5 + 4; p.vel.x *= -0.4; p.vel.z *= -0.4; return; }
          if (p.pierce-- <= 0) { done = true; W.scene.remove(p.mesh); this.proj.splice(i, 1); }
        });
        if (done) break;
        // 命中地面
        const gy = H(x, z);
        if (y <= gy) {
          p.pos.set(x, gy, z);
          if (p.type === 'duck' && p.bounces-- > 0) {
            p.vel.y = Math.abs(p.vel.y) * 0.65 + 2; p.vel.x *= 0.8; p.vel.z *= 0.8; p.pos.y = gy + 0.05; p.hits.clear(); SFX.squeak();
            break;
          }
          if (p.type === 'cannonball') { this.projBoom(p); p.rolling = true; p.vel.y = 0; p.vel.multiplyScalar(0.7); p.life = 6; done = true; break; }
          if (p.aoe) { this.projBoom(p); done = true; W.scene.remove(p.mesh); this.proj.splice(i, 1); break; }
          if (sp.stick && this.proj.length < 400) { p.stuck = 1; p.life = 5; p.pos.y = gy + 0.1; done = true; }
          else { done = true; W.scene.remove(p.mesh); this.proj.splice(i, 1); }
          FX.emit(x, gy + 0.1, z, 3, { color: '#c8b89a', speed: 1.5, life: 0.4, size: 0.25 });
          break;
        }
      }
      if (this.proj[i] !== p) continue;
      // 外觀
      p.mesh.position.copy(p.pos);
      if (sp.spin) { p.mesh.rotation.x += p.spin.x * dt * sp.spin; p.mesh.rotation.y += p.spin.y * dt * sp.spin; }
      else if (!p.stuck || p.stuck === 1) { _a.copy(p.pos).add(p.vel); p.mesh.lookAt(_a); if (p.stuck) p.stuck = 2; }
      if (sp.trail && Math.random() < 0.8) FX.emit(p.pos.x, p.pos.y, p.pos.z, 1, { color: sp.trail, speed: 0.4, life: p.type === 'meteor' ? 0.8 : 0.4, size: p.type === 'meteor' ? 1.6 : 0.35, g: -1, ground: false });
    }
  },
  projBoom(p) {
    const d = p.src.def;
    const kind = { frost: 'frost', missile: 'magic', confetti: 'confetti' }[p.type];
    const opt = { kind, slow: p.type === 'frost' ? d.slow : 0, burn: d.burn };
    this.explode(p.pos.x, p.pos.y + 0.3, p.pos.z, p.aoe || 1, p.dmg, p.kb || 4, p.team, p.src, opt);
    if (p.type === 'firebottle') this.zones.push({ type: 'fire', x: p.pos.x, z: p.pos.z, r: p.aoe * 0.9, t: 4, team: p.team, src: p.src, burn: d.burn });
    if (p.type === 'meteor') { this.zones.push({ type: 'fire', x: p.pos.x, z: p.pos.z, r: 3, t: 3, team: p.team, src: p.src, burn: { dps: 12, t: 2 } }); this.shake = 1; }
  },

  updateZones(dt) {
    for (let i = this.zones.length - 1; i >= 0; i--) {
      const z = this.zones[i];
      z.t -= dt;
      if (z.t <= 0) { if (z.mesh) W.scene.remove(z.mesh); this.zones.splice(i, 1); continue; }
      if (z.type === 'fire') {
        if (Math.random() < dt * 30) { const a = Math.random() * 6.28, r = Math.random() * z.r; FX.emit(z.x + Math.cos(a) * r, H(z.x, z.z) + 0.2, z.z + Math.sin(a) * r, 1, { color: Math.random() > 0.4 ? '#ff7a1a' : '#ffd23f', speed: 0.6, life: 0.7, size: 0.6, g: -3 }); }
        this.near(z.x, z.z, z.r + 2, e => {
          if (e.alive && e.team !== z.team && (e.pos.x - z.x) ** 2 + (e.pos.z - z.z) ** 2 < z.r * z.r && e.altitude() < 1.5) {
            e.burnT = Math.max(e.burnT, z.burn ? z.burn.t : 2); e.burnDps = Math.max(e.burnDps, z.burn ? z.burn.dps : 10);
          }
        });
      } else if (z.type === 'tornado') {
        z.x += z.vx * dt; z.z += z.vz * dt;
        const gy = H(z.x, z.z);
        z.mesh.position.set(z.x, gy, z.z); z.mesh.rotation.y += dt * 12; z.mesh.scale.setScalar(Math.min(1, (5 - z.t) * 3) * 1.6);
        if (Math.random() < 0.7) FX.emit(z.x, gy + 0.3, z.z, 2, { color: '#c8b89a', speed: 3, up: true, life: 0.8, size: 0.5, g: -4 });
        for (const e of this.units) {
          const dx = e.pos.x - z.x, dz = e.pos.z - z.z, dd = dx * dx + dz * dz;
          if (dd > (z.r + e.r) ** 2 || (e.alive && e.team === z.team)) continue;
          const dl = Math.sqrt(dd) || 0.1;
          // 旋轉並往上捲
          const w = Math.min(12, 30 / Math.max(1, e.mass * 0.5));
          e.impulse((-dz / dl * w - dx / dl * w * 0.3) * e.mass * dt * 3, w * e.mass * dt * 4, (dx / dl * w - dz / dl * w * 0.3) * e.mass * dt * 3);
          if (e.alive && (z.hitCd.get(e) || 0) <= this.time) { z.hitCd.set(e, this.time + 0.5); this.damage(e, z.src.def.dmg, z.src, { aoe: 1 }); }
        }
      }
    }
  },

  hazards(dt) {
    const m = W.map;
    if (m.lightning) {
      this.hazardT -= dt;
      if (this.hazardT <= 0) {
        this.hazardT = m.lightning * (0.6 + Math.random() * 0.8);
        const all = this.units.filter(u => u.alive);
        if (all.length) {
          const t = all[Math.floor(Math.random() * all.length)];
          const x = t.pos.x + (Math.random() - 0.5) * 6, z = t.pos.z + (Math.random() - 0.5) * 6, y = H(x, z);
          FX.bolt(new V3(x + (Math.random() - 0.5) * 10, y + 60, z + (Math.random() - 0.5) * 10), new V3(x, y, z), 0.35, 0xffffff);
          this.explode(x, y, z, 3, 60, 12, -1, null, { noFx: 1 });
          FX.explosion(x, y, z, 2.5, 'magic');
          SFX.thunder();
          this.shake = 0.6;
          this.flashSky = 0.25;
        }
      }
    }
  },

  render(dt) {
    for (const u of this.units) {
      if (!u.alive && u.sleep >= 1.5 && u.mountTip >= 1 && u.renderedSleep) continue;
      if (u.recoil > 0) u.recoil -= dt;
      u.render();
      if (!u.alive && u.sleep >= 1.5) u.renderedSleep = 1;
    }
  },

  result() {
    // 不會攻擊的建築不算兵力：只剩城牆的一方就算輸了
    const live = t => { let n = 0; for (const u of this.alive[t]) if (u.def.ai !== 'none') n++; return n; };
    const a0 = live(0), a1 = live(1);
    if (this.vipDead) return 1;
    if (this.objective && !this.objective.alive) return 0;
    if (a0 === 0 && a1 === 0) return 1;
    if (a0 === 0) return 1;
    if (a1 === 0 && !this.reinf.length) return 0;
    if (this.survive && this.time >= this.survive) return 0;
    if (this.timeLimit && this.time >= this.timeLimit) { this.timedOut = true; return 1; }
    if (a1 === 0) return -1;
    if (this.time > 240) {
      const v = t => this.alive[t].reduce((s, u) => s + u.def.cost * u.hp / u.maxHp, 0);
      return v(0) > v(1) ? 0 : 1;
    }
    return -1;
  },
};
