// 歪歪大戰場 — 單位：彈簧骨架、布娃娃物理、AI 與戰鬥
'use strict';

const GRAV = 20;
const J = { PELVIS: 0, CHEST: 1, HEAD: 2, HANDL: 3, HANDR: 4, FOOTL: 5, FOOTR: 6 };
// 彈簧強度與阻尼（越低越晃）
const SPR_K = [650, 320, 170, 230, 230, 520, 520];
const SPR_C = [34, 15, 8, 10, 10, 30, 30];
// 布娃娃的距離約束 [a, b, 長度, 硬度]
const RAG_LINKS = [[0, 1, 0.55, 1], [1, 2, 0.45, 1], [1, 3, 0.72, 0.9], [1, 4, 0.72, 0.9], [0, 5, 0.86, 1], [0, 6, 0.86, 1], [0, 2, 1.0, 0.6], [5, 6, 0.3, 0.2], [3, 0, 0.9, 0.15], [4, 0, 0.9, 0.15]];
const JOINT_R = [0.22, 0.25, 0.25, 0.1, 0.1, 0.1, 0.1];

const _a = new V3(), _b = new V3(), _d = new V3(), _U = new V3(), _X = new V3(), _Y = new V3(), _Z = new V3(), _R = new V3(), _F = new V3(), _m = new THREE.Matrix4();
let UID = 1;

class Unit {
  constructor(def, team, x, z, opt) {
    opt = opt || {};
    this.id = UID++;
    this.def = def; this.team = team;
    this.s = def.size;
    this.maxHp = def.hp; this.hp = def.hp;
    this.mass = def.mass * (def.kind === 'hum' ? def.size * def.size : 1);
    this.r = (def.kind === 'mach' ? 1.1 : def.kind === 'mount' ? 0.8 : def.kind === 'beast' ? 0.75 : 0.42) * def.size;
    if (def.mach === 'bombbot') this.r = 0.5;
    if (def.mach === 'tank') this.r = 2.0;
    if (def.mach === 'balloon') this.r = 1.6;
    if (def.r) this.r = def.r;
    this.height = def.kind === 'mach' ? 1.5 : def.kind === 'mount' ? 2.6 : def.kind === 'beast' ? 2.2 * def.size : 1.95 * def.size;
    this.pos = new V3(x, 0, z);
    this.pos.y = H(x, z) + (def.fly || 0);
    this.vel = new V3();
    this.face = opt.face !== undefined ? opt.face : team === 0 ? 0 : Math.PI;
    this.alive = true; this.ghost = !!opt.ghost; this.summoned = !!opt.summoned; this.vip = !!opt.vip;
    this.rag = false; this.stun = 0; this.sleep = 0; this.deadT = 0;
    this.cd = Math.random() * def.rate * 0.6 + 0.2;
    this.atkT = -1; this.atkHit = false; this.atkDur = Math.min(0.55, Math.max(0.18, def.rate * 0.55));
    this.target = null; this.retarget = 0;
    this.ph = Math.random() * 6.28; this.moving = 0;
    this.buffT = 0; this.bDmg = 1; this.bSpd = 1; this.bRate = 1;
    this.slowT = 0; this.burnT = 0; this.burnDps = 0; this.poisonT = 0; this.poisonDps = 0;
    this.abil = { heal: 1, summon: def.summon ? def.summon.cd * 0.5 : 0, jump: 1, blink: 1, revive: 2, repair: 1, cone: 0, blades: 0, crush: 0, trample: 0 };
    this.summons = 0;
    this.kills = 0; this.dmgDone = 0; this.airborne = false; this.lastHitBy = null;
    this.flash = 0; this.wobble = 0; this.deathFx = 0; this.mountTip = 0; this.recoil = 0;
    // 骨架點
    this.P = []; this.Pv = [];
    for (let i = 0; i < 7; i++) { this.P.push(new V3()); this.Pv.push(new V3()); }
    this.buildMeshes();
    this.poseTargets(this.P, 0);
  }

  get kind() { return this.def.kind; }
  get hasSkel() { return this.def.kind === 'hum' || this.def.kind === 'mount'; }

  buildMeshes() {
    const d = this.def, t = this.team, mat = this.ghost ? W.matGhost : W.matV;
    this.meshes = [];
    const mk = (geo, parent) => {
      const m = new THREE.Mesh(geo, mat);
      m.castShadow = !this.ghost; m.receiveShadow = false;
      if (!parent) { m.matrixAutoUpdate = false; W.scene.add(m); } else parent.add(m);
      this.meshes.push(m); return m;
    };
    if (d.kind === 'hum' || d.kind === 'mount') {
      const g = Models.humanoid(d, t);
      this.mTorso = mk(g.torso); this.mHead = mk(g.head); this.mArmL = mk(g.armL); this.mArmR = mk(g.armR);
      if (g.leg) { this.mLegL = mk(g.leg); this.mLegR = mk(g.leg); }
      this.thrust = g.thrust;
    }
    if (d.kind === 'mount' || d.kind === 'beast') {
      const g = Models.mount(d.mount || d.beast, d, t);
      this.mg = g;
      this.mGroup = new THREE.Group(); W.scene.add(this.mGroup);
      const body = new THREE.Mesh(g.body, mat); body.castShadow = !this.ghost; this.mGroup.add(body); this.meshes.push(body);
      this.mLegs = g.legPos.map(p => {
        const piv = new THREE.Group(); piv.position.set(p[0], p[1], p[2]); this.mGroup.add(piv);
        const l = new THREE.Mesh(g.leg, mat); l.rotation.x = Math.PI; l.castShadow = !this.ghost; piv.add(l); this.meshes.push(l);
        return piv;
      });
      this.mGroup.scale.setScalar(d.size);
    }
    if (d.kind === 'mach') {
      const g = Models.machine(d, t);
      this.xg = g; this.height = g.h;
      this.mGroup = new THREE.Group(); W.scene.add(this.mGroup);
      if (g.body) { const b = new THREE.Mesh(g.body, mat); b.castShadow = !this.ghost; this.mGroup.add(b); this.meshes.push(b); }
      if (g.part) {
        this.mPart = new THREE.Mesh(g.part, mat); this.mPart.castShadow = !this.ghost;
        this.mPart.position.set(g.partPos[0], g.partPos[1], g.partPos[2]);
        if (d.mach === 'catapult') this.mPart.rotation.x = -0.15;
        if (d.mach === 'rocketcart') this.mPart.rotation.x = -0.45;
        this.mGroup.add(this.mPart); this.meshes.push(this.mPart);
      }
      this.mGroup.scale.setScalar(d.size);
    }
    if (d.mountProp === 'carpet') {
      this.mCarpet = new THREE.Mesh(Models.carpet(t), mat); this.mCarpet.castShadow = !this.ghost;
      W.scene.add(this.mCarpet); this.meshes.push(this.mCarpet);
    }
  }

  setMaterial(mat) { for (const m of this.meshes) m.material = mat; }
  dispose() {
    for (const m of this.meshes) { if (m.parent) m.parent.remove(m); }
    if (this.mGroup) W.scene.remove(this.mGroup);
    this.meshes = [];
  }

  fwd(out) { return out.set(Math.sin(this.face), 0, Math.cos(this.face)); }
  right(out) { return out.set(Math.cos(this.face), 0, -Math.sin(this.face)); }
  chestPos(out) {
    if (this.hasSkel) return out.copy(this.P[1]);
    return out.copy(this.pos).setY(this.pos.y + this.height * this.s * 0.5);
  }
  canFly() { return this.def.fly > 0; }
  altitude() { return this.pos.y - H(this.pos.x, this.pos.z); }

  // ── 姿勢：回傳每個骨架點在世界座標中的目標位置 ──
  poseTargets(out, dt) {
    const d = this.def, s = this.s, m = this.moving;
    const R = this.right(_R), F = this.fwd(_F);
    let bx = this.pos.x, by = this.pos.y, bz = this.pos.z;
    const L = (i, x, y, z) => out[i].set(bx + R.x * x * s + F.x * z * s, by + y * s, bz + R.z * x * s + F.z * z * s);
    const ph = this.ph, stride = 0.32 * m, bob = Math.abs(Math.sin(ph)) * 0.05 * m;
    const lean = 0.1 * m;
    if (d.kind === 'mount') {
      // 騎手坐在坐騎背上
      const g = this.mg, ms = d.size, sx = g.saddle[0] * ms, sy = g.saddle[1] * ms, sz = g.saddle[2] * ms;
      const pitch = this.mountPitch || 0;
      bx = this.pos.x + F.x * sz; by = this.pos.y + sy + Math.abs(Math.sin(ph)) * 0.08 * m + pitch * sz; bz = this.pos.z + F.z * sz;
      L(0, 0, 0.02, 0); L(1, 0, 0.57, 0.08 + lean * 0.5); L(2, 0, 1.02, 0.12);
      L(5, 0.4, -(sy - g.feet * ms) / s, 0.15); L(6, -0.4, -(sy - g.feet * ms) / s, 0.15);
      by = this.pos.y + sy - 0.88 * s;
    } else {
      const fly = d.fly ? Math.sin(this.ph * 0.3 + this.id) * 0.15 : 0;
      by += fly;
      if (d.mountProp === 'carpet') { L(0, 0, 0.45, 0); L(1, 0, 1.0, 0.05); L(2, 0, 1.45, 0.08); L(5, 0.25, 0.15, 0.4); L(6, -0.25, 0.15, 0.4); by -= 0.43 * s; }
      else {
        L(0, 0, 0.88 + bob, lean * 0.3);
        L(1, Math.sin(ph) * 0.03 * m, 1.43 + bob, 0.07 + lean);
        L(2, 0, 1.88 + bob, 0.1 + lean * 1.2);
        if (d.legs) {
          L(5, 0.14, Math.max(0, Math.sin(ph)) * 0.2 * m, Math.cos(ph) * stride);
          L(6, -0.14, Math.max(0, -Math.sin(ph)) * 0.2 * m, -Math.cos(ph) * stride);
        } else { L(5, 0.1, 0.25, -0.1); L(6, -0.1, 0.25, -0.1); }
      }
    }
    // 手部姿勢
    const sw = Math.cos(ph) * 0.22 * m;
    let hR = [0.32, 0.95, 0.12 - sw], hL = [-0.32, 0.95, 0.12 + sw];
    const k = this.atkT >= 0 ? this.atkT / this.atkDur : -1;
    const w = d.w, ai = d.ai;
    const gunLike = ['musket', 'crossbow', 'blowpipe', 'flamer', 'wand'].includes(w);
    const thrower = d.ranged && !gunLike && w !== 'bow' && !['staff', 'skullstaff', 'book', 'none'].includes(w) || (d.ranged && w === 'none' && d.kind === 'hum' && d.proj !== 'tornado');
    const caster = d.ranged && ['staff', 'skullstaff', 'book', 'wand'].includes(w) || d.proj === 'tornado';
    const engaged = this.target && this.target.alive && this.distTo(this.target) < d.range + 6;
    if (d.ai === 'melee' || d.ai === 'support') {
      if (d.shield) hL = [-0.2, 1.15, 0.4];
      if (engaged) hR = this.thrust ? [0.28, 1.1, 0.25] : [0.3, 1.15, 0.3];
      if (w === 'glove' || w === 'fist') { hR = [0.22, 1.35, 0.3]; hL = [-0.22, 1.35, 0.3]; }
      if (w === 'drum') { const tt = this.ph * 2; hR = [0.12, 1.1 + Math.max(0, Math.sin(tt)) * 0.15, 0.4]; hL = [-0.12, 1.1 + Math.max(0, -Math.sin(tt)) * 0.15, 0.4]; }
      if (d.cone && engaged) { hR = [0.12, 1.25, 0.55]; hL = [-0.08, 1.2, 0.35]; }
      if (d.bear) { hR = [0.55, 1.2, 0.3]; hL = [-0.55, 1.2, 0.3]; }
      if (k >= 0) {
        if (d.whirl) { const a = k * 6.283; hR = [Math.cos(a) * 0.9, 1.25, Math.sin(a) * 0.9 + 0.2]; }
        else if (this.thrust) hR = k < 0.5 ? [0.3, 1.15, -0.35] : [0.12, 1.25, 1.15];
        else if (w === 'glove' || w === 'fist') { const right = (this.id + Math.floor(this.cd * 10)) % 2; const p = k < 0.4 ? [0.22, 1.35, 0.0] : [0.1, 1.4, 0.95]; if (right) hR = p; else hL = [-p[0], p[1], p[2]]; }
        else if (d.bear) { const p = k < 0.5 ? 0.9 : 0.15; hR = [p, 1.3, 0.55]; hL = [-p, 1.3, 0.55]; }
        else hR = k < 0.55 ? [0.25, 2.05, -0.25] : [0.15, 0.85, 0.8];
        if (w === 'dualaxe') hL = k < 0.55 ? [-0.25, 2.0, -0.2] : [-0.15, 0.9, 0.75];
      }
      if (ai === 'support' && this.healPulse > 0) { hR = [0.3, 2.0, 0.25]; hL = [-0.3, 2.0, 0.25]; }
    } else if (d.ranged) {
      if (w === 'bow') {
        if (engaged) { const draw = this.cd < 0.6 ? 1 : 0.2; hL = [-0.05, 1.45, 0.65]; hR = [0.03, 1.45, 0.45 - draw * 0.35]; }
      } else if (gunLike) {
        if (engaged) { hR = [0.12, 1.3, 0.35]; hL = [-0.06, 1.32, 0.6]; }
        if (k >= 0 && k < 0.3) hR[2] -= 0.15;
      } else if (caster) {
        if (k >= 0 || (engaged && this.cd < 0.4)) { hR = [0.3, 2.15, 0.35]; if (w === 'book') hL = [-0.2, 1.3, 0.45]; }
        if (d.proj === 'tornado') { hL = [-0.5, 2.0, 0.3]; hR = [0.5, 2.0, 0.3]; }
      } else if (thrower) {
        if (k >= 0) hR = k < 0.5 ? [0.3, 1.9, -0.45] : [0.2, 1.7, 0.7];
        else if (engaged) hR = [0.32, 1.5, -0.1];
      }
    }
    if (this.stunRecover > 0) { const r = this.stunRecover; hR[1] += r * 0.6; hL[1] += r * 0.6; }
    L(4, hR[0], hR[1], hR[2]); L(3, hL[0], hL[1], hL[2]);
    return out;
  }

  distTo(o) { const dx = o.pos.x - this.pos.x, dz = o.pos.z - this.pos.z; return Math.sqrt(dx * dx + dz * dz) - o.r; }

  // ── 布娃娃 ──
  enterRag(stun) {
    if (!this.hasSkel || this.def.kind === 'mount') return false;
    this.rag = true;
    this.stun = Math.max(this.stun, stun);
    this.sleep = 0;
    return true;
  }
  ragStep(dt) {
    const s = this.s, P = this.P, V = this.Pv;
    const prev = Unit._prev || (Unit._prev = [0, 1, 2, 3, 4, 5, 6].map(() => new V3()));
    for (let i = 0; i < 7; i++) {
      prev[i].copy(P[i]);
      V[i].y -= GRAV * dt;
      P[i].addScaledVector(V[i], dt);
    }
    for (let it = 0; it < 3; it++) {
      for (const [a, b, len, k] of RAG_LINKS) {
        _d.subVectors(P[b], P[a]);
        const dist = _d.length() || 0.001, L = len * s;
        if (a === 5 && dist > L) continue; // 雙腳只限制最小距離
        const diff = (dist - L) / dist * 0.5 * k;
        const wa = a === 2 ? 0.7 : 1, wb = b === 2 ? 0.7 : 1;
        P[a].addScaledVector(_d, diff * wa); P[b].addScaledVector(_d, -diff * wb);
      }
    }
    let ground = false, maxV = 0;
    for (let i = 0; i < 7; i++) {
      const gy = H(P[i].x, P[i].z) + JOINT_R[i] * s;
      V[i].subVectors(P[i], prev[i]).multiplyScalar(1 / dt);
      if (P[i].y < gy) {
        P[i].y = gy; ground = true;
        if (V[i].y < 0) V[i].y *= -0.25;
        V[i].x *= 0.86; V[i].z *= 0.86;
      }
      V[i].multiplyScalar(0.995);
      const sp = V[i].lengthSq(); if (sp > maxV) maxV = sp;
    }
    if (this.def.kind === 'hum') {
      this.pos.set(P[0].x, Math.min(P[0].y, H(P[0].x, P[0].z)), P[0].z);
      this.vel.copy(V[0]);
    }
    this.ragGround = ground;
    this.ragSpeed = Math.sqrt(maxV);
  }
  impulse(ix, iy, iz, force) {
    if (this.ghost) return;
    const m = this.mass, k = 1 / m;
    const dvx = ix * k, dvy = iy * k, dvz = iz * k;
    const mag = Math.sqrt(dvx * dvx + dvy * dvy + dvz * dvz);
    if (this.rag) {
      for (let i = 0; i < 7; i++) { const f = i === 0 || i === 1 ? 1 : 0.7 + Math.random() * 0.6; this.Pv[i].x += dvx * f; this.Pv[i].y += dvy * f; this.Pv[i].z += dvz * f; }
      this.sleep = 0; this.stun = Math.max(this.stun, mag * 0.08);
      return;
    }
    if (this.def.kind === 'mach' && this.def.spd === 0) return;
    if (mag > 5.5 && this.alive && this.enterRag(Math.min(3, 0.4 + mag * 0.07))) {
      for (let i = 0; i < 7; i++) { const f = 0.8 + Math.random() * 0.4; this.Pv[i].x += dvx * f; this.Pv[i].y += dvy * f + (i === 2 ? 1 : 0); this.Pv[i].z += dvz * f; }
      return;
    }
    this.vel.x += dvx * 0.7; this.vel.z += dvz * 0.7;
    if (this.def.kind !== 'mach' || this.def.fly) this.vel.y += Math.max(0, dvy) * 0.4;
    this.wobble = Math.min(1, this.wobble + mag * 0.1);
    for (let i = 0; i < 7; i++) { this.Pv[i].x += dvx * 1.5; this.Pv[i].z += dvz * 1.5; }
  }

  // ── 每一幀的更新 ──
  update(dt, B) {
    const d = this.def;
    if (!this.alive) { this.updateDead(dt); return; }
    if (this.flash > 0) this.flash -= dt;
    if (this.buffT > 0) { this.buffT -= dt; if (this.buffT <= 0) { this.bDmg = 1; this.bSpd = 1; this.bRate = 1; } }
    if (this.healPulse > 0) this.healPulse -= dt;
    if (this.stunRecover > 0) this.stunRecover -= dt * 1.5;
    // 狀態效果
    if (this.slowT > 0) this.slowT -= dt;
    if (this.burnT > 0) { this.burnT -= dt; B.damage(this, this.burnDps * dt, null, { dot: 1 }); if (Math.random() < dt * 14) FX.emit(this.pos.x, this.pos.y + this.height * 0.5, this.pos.z, 1, { color: '#ff8a1a', speed: 1, life: 0.5, size: 0.35, g: -4 }); }
    if (this.poisonT > 0) { this.poisonT -= dt; B.damage(this, this.poisonDps * dt, null, { dot: 1 }); if (Math.random() < dt * 6) FX.emit(this.pos.x, this.pos.y + this.height * 0.7, this.pos.z, 1, { color: '#7aff6a', speed: 0.6, life: 0.6, size: 0.2, g: -2 }); }
    if (!this.alive) return;
    // 環境
    const gy = H(this.pos.x, this.pos.z);
    if (inLava(this.pos.x, this.pos.z) && this.pos.y < gy + 0.6 && !d.fly) {
      B.damage(this, 45 * dt, this.lastHitBy, { dot: 1, cause: 'lava' }); this.burnT = Math.max(this.burnT, 1.5); this.burnDps = Math.max(this.burnDps, 8);
      if (Math.random() < dt * 3) this.impulse(0, 6 * this.mass, 0);
      if (!this.alive) return;
    }
    if (this.pos.y < -12) { B.kill(this, this.lastHitBy, 'fall'); return; }
    if (this.rag) {
      this.ragStep(dt);
      this.stun -= dt;
      if (this.stun <= 0 && this.ragGround && this.ragSpeed < 2.5) {
        this.rag = false; this.vel.set(0, 0, 0);
        this.pos.y = H(this.pos.x, this.pos.z) + (d.fly || 0) * 0.3;
        this.stunRecover = 1;
      }
      if (this.P[0].y < -12) B.kill(this, this.lastHitBy, 'fall');
      if (this.P[0].y - H(this.P[0].x, this.P[0].z) > 15) B.ev.highFly = true;
      return;
    }
    this.think(dt, B);
    this.physics(dt, B);
    this.animate(dt);
  }

  speedMul() {
    let m = this.bSpd;
    if (this.slowT > 0) m *= 0.45;
    if (this.def.rage) m *= 1 + (1 - this.hp / this.maxHp) * 0.8;
    if (inWater(this.pos.x, this.pos.z, this.pos.y) && !this.def.fly) m *= this.def.kind === 'beast' && this.s > 2 ? 0.8 : 0.5;
    if (this.stunRecover > 0) m *= 0.3;
    return m;
  }
  rateMul() {
    let m = this.bRate;
    if (this.slowT > 0) m *= 0.7;
    if (this.def.rage) m *= 1 + (1 - this.hp / this.maxHp) * 1.2;
    return m;
  }

  canTarget(e) {
    if (!e.alive) return false;
    if (this.def.ranged || this.def.ai === 'bomber') return true;
    // 近戰打不到高空單位
    return e.altitude() < 2.2 + this.def.range + this.s;
  }

  findTarget(B) {
    const foes = B.alive[1 - this.team];
    // best：最近的會打人的敵人；bestS：最近的被動建築（城牆、城門、主堡…）
    let best = null, bd = 1e9, bestS = null, bs = 1e9, bestPref = null, bpd = 1e9;
    for (const e of foes) {
      if (!this.canTarget(e)) continue;
      const dx = e.pos.x - this.pos.x, dz = e.pos.z - this.pos.z, dd = dx * dx + dz * dz;
      if (e.def.ai === 'none') { if (dd < bs) { bs = dd; bestS = e; } continue; }
      if (dd < bd) { bd = dd; best = e; }
      if (this.def.prefer === 'ranged' && e.def.ranged && dd < bpd) { bpd = dd; bestPref = e; }
    }
    if (bestPref && bpd < 45 * 45) return bestPref;
    const reach = (this.def.ranged ? this.def.range : this.def.range + 2.5) + this.r;
    // 被城牆擋住、附近又沒有敵兵可打時，就先拆牆
    if (bestS && Math.sqrt(bs) - bestS.r < reach && (!best || Math.sqrt(bd) - best.r > reach)) return bestS;
    // 攻防關卡：附近沒有敵兵時，直接衝向對方的主堡
    const F = B.focus && B.focus[1 - this.team];
    if (F && F.alive && (!best || bd > 100)) return F;
    return best || bestS;
  }

  // 玩家附身控制：WASD 移動、攻擊鍵出手
  thinkPlayer(dt, B) {
    const d = this.def, k = Cam.keys, yaw = Cam.yaw;
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
    let mx = 0, mz = 0;
    if (k.KeyW || k.ArrowUp) { mx += fx; mz += fz; }
    if (k.KeyS || k.ArrowDown) { mx -= fx; mz -= fz; }
    if (k.KeyA || k.ArrowLeft) { mx -= rx; mz -= rz; }
    if (k.KeyD || k.ArrowRight) { mx += rx; mz += rz; }
    const ml = Math.hypot(mx, mz), spd = d.spd * this.speedMul() * 1.15;
    if (ml > 0) this.desire.set(mx / ml * spd, 0, mz / ml * spd);
    this.faceTo(fx, fz, dt * 2);
    // 鎖定前方最近的敵人
    let best = null, bd = 1e9;
    for (const e of B.alive[1 - this.team]) {
      if (!this.canTarget(e)) continue;
      const dx = e.pos.x - this.pos.x, dz = e.pos.z - this.pos.z, dl = Math.hypot(dx, dz) || 1;
      if ((dx * fx + dz * fz) / dl < 0.6) continue;
      const lim = d.ranged ? d.range * 1.3 : d.range + 4;
      if (dl - e.r < lim && dl < bd) { bd = dl; best = e; }
    }
    this.target = best;
    if (G.wantAttack && this.cd <= 0 && this.atkT < 0) {
      G.wantAttack = false;
      if (d.ranged) {
        const T = best || { alive: true, r: 0.5, vel: new V3(), pos: new V3(this.pos.x + fx * d.range * 0.8, 0, this.pos.z + fz * d.range * 0.8), chestPos(o) { return o.copy(this.pos).setY(H(this.pos.x, this.pos.z) + 1); } };
        if (d.proj === 'lightning' && !best) return;
        this.cd = d.rate; this.atkT = 0; this.atkHit = true; this.atkTarget = best;
        B.fire(this, T);
      } else if (d.cone) { this.cd = d.rate; B.flame(this, best || this); }
      else if (d.explode) B.explodeUnit(this);
      else { this.cd = d.rate; this.atkT = 0; this.atkHit = false; this.atkTarget = best; SFX.swing(); }
    }
  }

  think(dt, B) {
    const d = this.def;
    if (this.possessed) {
      this.desire = this.desire || new V3(); this.desire.set(0, 0, 0);
      if (this.cd > 0) this.cd -= dt * this.rateMul();
      if (this.atkT >= 0) {
        this.atkT += dt * Math.max(1, this.rateMul());
        if (!this.atkHit && this.atkT >= this.atkDur * 0.6) { this.atkHit = true; B.strike(this, this.atkTarget); }
        if (this.atkT >= this.atkDur) this.atkT = -1;
      }
      this.abilities(dt, B);
      if (!this.airborne) this.thinkPlayer(dt, B);
      return;
    }
    // 不會攻擊的建築：什麼都不做
    if (d.ai === 'none') { this.desire = this.desire || new V3(); this.desire.set(0, 0, 0); return; }
    this.retarget -= dt;
    if (!this.target || !this.target.alive || this.retarget <= 0) {
      this.target = this.findTarget(B);
      this.retarget = 0.4 + Math.random() * 0.4;
    }
    this.desire = this.desire || new V3();
    this.desire.set(0, 0, 0);
    const T = this.target;
    const spd = d.spd * this.speedMul();
    if (this.cd > 0) this.cd -= dt * this.rateMul();
    // 攻擊動作進行中
    if (this.atkT >= 0) {
      this.atkT += dt * Math.max(1, this.rateMul());
      if (!this.atkHit && this.atkT >= this.atkDur * 0.6) { this.atkHit = true; B.strike(this, this.atkTarget); }
      if (this.atkT >= this.atkDur) this.atkT = -1;
    }
    this.abilities(dt, B);
    if (this.airborne) return;
    if (d.ai === 'support') return this.thinkSupport(dt, B, spd);
    if (!T) { this.moving = Math.max(0, this.moving - dt * 3); return; }
    const dx = T.pos.x - this.pos.x, dz = T.pos.z - this.pos.z;
    const dist = Math.sqrt(dx * dx + dz * dz), reach = dist - T.r - this.r * 0.5;
    this.faceTo(dx, dz, dt);
    if (d.ai === 'bomber') {
      if (dist > 1.2) this.desire.set(dx / dist * spd, 0, dz / dist * spd);
      if (dist < 2.8 && this.cd <= 0) { B.fire(this, T); this.cd = d.rate; }
      return;
    }
    if (d.ranged) {
      if (reach > d.range * 0.95) this.desire.set(dx / dist * spd, 0, dz / dist * spd);
      else if (this.cd <= 0 && this.atkT < 0) {
        this.cd = d.rate; this.atkT = 0; this.atkHit = true; this.atkTarget = T;
        B.fire(this, T);
      }
      return;
    }
    // 近戰
    if (d.cone) {
      if (reach > d.cone.range * 0.85) this.desire.set(dx / dist * spd, 0, dz / dist * spd);
      else if (this.cd <= 0) { this.cd = d.rate; B.flame(this, T); }
      if (reach > d.cone.range * 0.5) this.desire.set(dx / dist * spd * 0.6, 0, dz / dist * spd * 0.6);
      return;
    }
    if (d.explode) {
      this.desire.set(dx / dist * spd, 0, dz / dist * spd);
      if (reach < d.range) B.explodeUnit(this);
      return;
    }
    if (reach > d.range) {
      this.desire.set(dx / dist * spd, 0, dz / dist * spd);
    } else if (this.cd <= 0 && this.atkT < 0) {
      this.cd = d.rate; this.atkT = 0; this.atkHit = false; this.atkTarget = T;
      if (!d.whirl) SFX.swing();
    }
    // 已在攻擊範圍內：稍微貼近
    if (reach < d.range && reach > d.range * 0.5) this.desire.set(dx / dist * spd * 0.25, 0, dz / dist * spd * 0.25);
  }

  thinkSupport(dt, B, spd) {
    // 跟在受傷友軍附近，避開敵人
    const allies = B.alive[this.team];
    let goal = null, gd = 1e9, cx = 0, cz = 0, n = 0, fighters = 0;
    for (const a of allies) {
      if (a === this) continue;
      cx += a.pos.x; cz += a.pos.z; n++;
      if (a.def.ai !== 'support') fighters++;
      if (a.hp < a.maxHp * 0.95) { const dd = (a.pos.x - this.pos.x) ** 2 + (a.pos.z - this.pos.z) ** 2; if (dd < gd) { gd = dd; goal = a; } }
    }
    let tx, tz;
    if (goal) { tx = goal.pos.x; tz = goal.pos.z; }
    else if (n) { tx = cx / n; tz = cz / n; }
    else if (this.target) { tx = this.target.pos.x; tz = this.target.pos.z; }
    else return;
    const T = this.target;
    let ex = 0, ez = 0;
    if (T) {
      const dx = T.pos.x - this.pos.x, dz = T.pos.z - this.pos.z, dist = Math.hypot(dx, dz);
      // 身邊還有戰鬥部隊時才會躲開敵人；只剩輔助兵時就挺身應戰，避免無止境的風箏
      if (dist < 6 && fighters) { ex = -dx / dist; ez = -dz / dist; }
      if (dist - T.r < this.def.range && this.cd <= 0 && this.atkT < 0) { this.cd = this.def.rate; this.atkT = 0; this.atkHit = false; this.atkTarget = T; }
      this.faceTo(dx, dz, dt);
    }
    const dx = tx - this.pos.x, dz = tz - this.pos.z, dist = Math.hypot(dx, dz);
    if (dist > 3.5) this.desire.set(dx / dist * spd, 0, dz / dist * spd);
    if (ex || ez) this.desire.set(ex * spd, 0, ez * spd);
  }

  faceTo(dx, dz, dt) {
    const want = Math.atan2(dx, dz);
    let diff = want - this.face;
    while (diff > Math.PI) diff -= Math.PI * 2;
    while (diff < -Math.PI) diff += Math.PI * 2;
    const turn = (this.def.kind === 'mach' ? 1.5 : this.def.kind === 'hum' ? 8 : 4) / Math.sqrt(this.s);
    this.face += Math.max(-turn * dt, Math.min(turn * dt, diff));
  }

  abilities(dt, B) {
    const d = this.def, A = this.abil;
    if (d.heal) {
      A.heal -= dt;
      if (A.heal <= 0) {
        A.heal = d.heal.cd;
        let any = false;
        for (const a of B.alive[this.team]) {
          if (a.hp < a.maxHp && a.def.kind !== 'mach' && this.pos.distanceToSquared(a.pos) < d.heal.r * d.heal.r) {
            a.hp = Math.min(a.maxHp, a.hp + d.heal.amt); any = true;
            FX.emit(a.pos.x, a.pos.y + a.height * 0.6, a.pos.z, 4, { color: '#7aff9a', speed: 1.2, life: 0.8, size: 0.3, g: -3 });
          }
        }
        if (any) { this.healPulse = 0.5; SFX.heal(); FX.ring(this.pos.x, this.pos.y + 0.1, this.pos.z, d.heal.r * 0.7); }
      }
    }
    if (d.repair) {
      A.repair -= dt;
      if (A.repair <= 0) {
        A.repair = d.repair.cd;
        for (const a of B.alive[this.team]) if (a.def.kind === 'mach' && a.hp < a.maxHp && this.pos.distanceToSquared(a.pos) < d.repair.r * d.repair.r) {
          a.hp = Math.min(a.maxHp, a.hp + d.repair.amt);
          FX.emit(a.pos.x, a.pos.y + 1.5, a.pos.z, 6, { color: '#ffd23f', speed: 2, life: 0.5, size: 0.2 });
        }
      }
    }
    if (d.aura && (A.aura = (A.aura || 0) - dt) <= 0) {
      A.aura = 0.5;
      for (const a of B.alive[this.team]) if (this.pos.distanceToSquared(a.pos) < d.aura.r * d.aura.r) {
        a.buffT = 0.7; a.bDmg = Math.max(a.bDmg, d.aura.dmg || 1); a.bSpd = Math.max(a.bSpd, d.aura.spd || 1); a.bRate = Math.max(a.bRate, d.aura.rate || 1);
      }
      if (d.w === 'drum') SFX.drum();
    }
    if (d.summon) {
      A.summon -= dt;
      if (A.summon <= 0 && this.summons < 12) {
        A.summon = d.summon.cd;
        const F = this.fwd(_F);
        for (let i = 0; i < d.summon.n; i++) {
          const a = Math.random() * 6.28, rr = 1.5 + Math.random() * 1.5;
          const u = B.spawn(UNITS[d.summon.u], this.team, this.pos.x + F.x * 2 + Math.cos(a) * rr, this.pos.z + F.z * 2 + Math.sin(a) * rr, { summoned: true });
          u.owner = this; this.summons++;
          for (const p of u.P) p.y -= 1.7 * u.s; // 從地面冒出來
          FX.emit(u.pos.x, H(u.pos.x, u.pos.z) + 0.2, u.pos.z, 12, { color: d.f === 'bone' ? '#7a6a4a' : '#9a9a9a', speed: 3, up: true, life: 0.8, size: 0.4 });
        }
        SFX.magic();
      }
    }
    if (d.revive) {
      A.revive -= dt;
      if (A.revive <= 0) {
        A.revive = 0.5;
        let best = null, bd = d.revive.r * d.revive.r;
        for (const c of B.corpses) {
          if (c.team !== this.team || c.def.kind !== 'hum' || c.noRevive || c.deadT > 30) continue;
          const dd = c.pos.distanceToSquared(this.pos);
          if (dd < bd) { bd = dd; best = c; }
        }
        if (best) { B.revive(best); A.revive = d.revive.cd; this.healPulse = 0.8; }
      }
    }
    if (d.jump && this.target && !this.airborne) {
      A.jump -= dt;
      const T = this.target, dist = this.distTo(T);
      if (A.jump <= 0 && dist > 4 && dist < d.jump.r) {
        A.jump = d.jump.cd;
        const tx = T.pos.x + T.vel.x * 0.6, tz = T.pos.z + T.vel.z * 0.6;
        const dx = tx - this.pos.x, dz = tz - this.pos.z, hd = Math.hypot(dx, dz) - 1;
        const tt = 0.65 + hd * 0.02;
        this.vel.set(dx / (hd + 1) * hd / tt, GRAV * tt / 2, dz / (hd + 1) * hd / tt);
        this.airborne = true; this.pos.y += 0.1;
        SFX.swing();
      }
    }
    if (d.blink && this.target) {
      A.blink -= dt;
      const T = this.target, dist = this.distTo(T);
      if (A.blink <= 0 && dist > 3 && dist < 28) {
        A.blink = d.blink.cd;
        FX.emit(this.pos.x, this.pos.y + 1, this.pos.z, 20, { color: d.f === 'bone' ? '#4a2a5a' : '#c08aff', speed: 3, life: 0.6, size: 0.4, g: 0 });
        const tf = T.fwd(_F);
        const nx = T.pos.x - tf.x * (T.r + 1.2), nz = T.pos.z - tf.z * (T.r + 1.2);
        const ox = this.pos.x, oz = this.pos.z;
        this.pos.set(nx, H(nx, nz), nz);
        for (let i = 0; i < 7; i++) this.P[i].add(_a.set(nx - ox, 0, nz - oz));
        this.face = Math.atan2(T.pos.x - nx, T.pos.z - nz);
        FX.emit(nx, this.pos.y + 1, nz, 20, { color: d.f === 'bone' ? '#4a2a5a' : '#c08aff', speed: 3, life: 0.6, size: 0.4, g: 0 });
        SFX.magic();
        this.cd = Math.min(this.cd, 0.1);
      }
    }
    if (d.blades) {
      A.blades -= dt;
      if (A.blades <= 0 && this.vel.lengthSq() > 9) {
        A.blades = 0.3;
        B.forEachEnemyNear(this, this.pos.x, this.pos.z, d.blades + this.r, e => {
          B.damage(e, d.dmg * 0.35, this, {});
          const dx = e.pos.x - this.pos.x, dz = e.pos.z - this.pos.z, dl = Math.hypot(dx, dz) || 1;
          e.impulse(dx / dl * 5 * e.mass, 3 * e.mass, dz / dl * 5 * e.mass);
        });
      }
    }
  }

  physics(dt, B) {
    const d = this.def;
    const gy = H(this.pos.x, this.pos.z);
    const ice = onIce(this.pos.x, this.pos.z) && !d.fly;
    const grounded = d.fly ? true : this.pos.y <= gy + 0.05;
    if (this.airborne && this.pos.y <= gy + 0.02 && this.vel.y <= 0) { this.airborne = false; if (d.jump) B.landStrike(this); }
    // 戰場邊界：跑得太遠的單位會被往回趕，避免一路被追到地圖外面無限拖延
    const out = Math.max(Math.abs(this.pos.x), Math.abs(this.pos.z)) - 62;
    if (out > 0 && !this.possessed) {
      const l = Math.hypot(this.pos.x, this.pos.z) || 1, sp = Math.max(d.spd, 2);
      this.desire.set(-this.pos.x / l * sp, 0, -this.pos.z / l * sp);
    }
    if (grounded && !this.airborne) {
      const acc = (ice ? 1.2 : d.kind === 'mach' ? 4 : d.kind === 'hum' ? 14 : 6) * dt;
      const k = Math.min(1, acc);
      this.vel.x += (this.desire.x - this.vel.x) * k;
      this.vel.z += (this.desire.z - this.vel.z) * k;
    }
    if (d.fly) {
      const ty = gy + d.fly * (this.stunRecover > 0 ? 0.4 : 1);
      this.vel.y += ((ty - this.pos.y) * 6 - this.vel.y * 3) * dt;
    } else if (this.pos.y > gy + 0.01 || this.vel.y > 0) this.vel.y -= GRAV * dt;
    this.pos.addScaledVector(this.vel, dt);
    const ng = H(this.pos.x, this.pos.z);
    if (!d.fly && this.pos.y < ng) {
      if (ng - this.pos.y > 1.5 && ng > -10) { this.pos.x -= this.vel.x * dt; this.pos.z -= this.vel.z * dt; } // 太陡就擋住
      this.pos.y = Math.max(this.pos.y, H(this.pos.x, this.pos.z));
      if (this.vel.y < 0) this.vel.y = 0;
    }
    if (d.fly && this.pos.y < ng + 0.3) { this.pos.y = ng + 0.3; this.vel.y = Math.max(0, this.vel.y); }
    // 障礙物
    for (const c of W.colliders) {
      const dx = this.pos.x - c.x, dz = this.pos.z - c.z, rr = c.r + this.r;
      if (Math.abs(dx) > rr || Math.abs(dz) > rr) continue;
      const dd = dx * dx + dz * dz;
      if (dd < rr * rr && !(d.fly && this.altitude() > 3)) { const dl = Math.sqrt(dd) || 0.01; this.pos.x = c.x + dx / dl * rr; this.pos.z = c.z + dz / dl * rr; }
    }
    if (W.wall) { const dl = Math.hypot(this.pos.x, this.pos.z), lim = W.wall - this.r; if (dl > lim) { this.pos.x *= lim / dl; this.pos.z *= lim / dl; } }
    const LIM = 115;
    this.pos.x = Math.max(-LIM, Math.min(LIM, this.pos.x)); this.pos.z = Math.max(-100, Math.min(100, this.pos.z));
    const hs = Math.hypot(this.vel.x, this.vel.z);
    this.moving += ((hs > 0.4 ? Math.min(1, hs / Math.max(1, d.spd)) : 0) - this.moving) * Math.min(1, dt * 6);
    this.ph += hs * dt * 2.4 / Math.sqrt(this.s) + dt * 0.5;
  }

  // 彈簧把骨架點拉向姿勢目標
  animate(dt) {
    if (!this.hasSkel) return;
    const T = Unit._tgt || (Unit._tgt = [0, 1, 2, 3, 4, 5, 6].map(() => new V3()));
    this.poseTargets(T, dt);
    const P = this.P, V = this.Pv;
    const soft = 1 / Math.sqrt(this.s);
    // 固定小步長積分，低幀率時彈簧才不會爆掉
    const n = Math.max(1, Math.ceil(dt / (1 / 60) - 0.01)), h = dt / n;
    for (let it = 0; it < n; it++) {
      for (let i = 0; i < 7; i++) {
        const k = SPR_K[i] * soft, c = SPR_C[i] * Math.sqrt(soft);
        V[i].x += ((T[i].x - P[i].x) * k - V[i].x * c) * h;
        V[i].y += ((T[i].y - P[i].y) * k - V[i].y * c) * h;
        V[i].z += ((T[i].z - P[i].z) * k - V[i].z * c) * h;
        P[i].addScaledVector(V[i], h);
      }
    }
    for (let i = 0; i < 7; i++) {
      // 離目標太遠就直接拉回（例如瞬移後）
      const dd = P[i].distanceToSquared(T[i]);
      if (dd > 9 * this.s * this.s) { P[i].lerp(T[i], 0.5); V[i].set(0, 0, 0); }
    }
    if (this.def.legs) for (const i of [5, 6]) { const gy = H(P[i].x, P[i].z) + 0.05; if (P[i].y < gy && this.def.kind === 'hum' && !this.def.fly) P[i].y = gy; }
  }

  updateDead(dt) {
    this.deadT += dt;
    if (this.hasSkel && this.def.kind === 'hum' || (this.def.kind === 'mount' && this.deadT < 8)) {
      if (this.sleep < 1.5) {
        this.ragStep(dt);
        if (this.ragSpeed < 0.4) this.sleep += dt; else this.sleep = 0;
      }
    }
    if (this.mGroup) {
      // 坐騎、野獸、器械倒下
      this.mountTip = Math.min(1, this.mountTip + dt * 2);
      if (this.def.kind !== 'mach' || this.def.fly) {
        const gy = H(this.pos.x, this.pos.z);
        if (this.def.fly) { this.vel.y -= GRAV * dt * 0.5; this.pos.addScaledVector(this.vel, dt); if (this.pos.y < gy) { if (!this.crashed) { this.crashed = 1; FX.explosion(this.pos.x, gy, this.pos.z, 2.5); SFX.boom(); } this.pos.y = gy; this.vel.set(0, 0, 0); } }
        else { this.pos.addScaledVector(this.vel, dt); this.vel.multiplyScalar(Math.max(0, 1 - dt * 3)); this.pos.y = Math.max(gy, this.pos.y - dt * 4); }
      }
    }
  }

  // ── 把骨架點畫成網格 ──
  render() {
    const d = this.def, s = this.s;
    const R = this.right(_R), F = this.fwd(_F);
    if (this.hasSkel) {
      const P = this.P;
      // 身體
      this.orient(this.mTorso, P[0], P[1], R, s);
      this.orient(this.mHead, P[2], _a.copy(P[2]).add(_b.subVectors(P[2], P[1])), R, s, P[2]);
      // 手臂：從肩膀到手
      const up = _U.subVectors(P[1], P[0]).normalize();
      const shR = _a.copy(P[1]).addScaledVector(R, 0.3 * s).addScaledVector(up, -0.05 * s);
      this.orient(this.mArmR, shR, P[4], R, s);
      const shL = _a.copy(P[1]).addScaledVector(R, -0.3 * s).addScaledVector(up, -0.05 * s);
      this.orient(this.mArmL, shL, P[3], R, s);
      if (this.mLegL) {
        const hipR = _a.copy(P[0]).addScaledVector(R, 0.14 * s).addScaledVector(up, -0.05 * s);
        this.orient(this.mLegR, hipR, P[6], R, s);
        const hipL = _a.copy(P[0]).addScaledVector(R, -0.14 * s).addScaledVector(up, -0.05 * s);
        this.orient(this.mLegL, hipL, P[5], R, s);
      }
    }
    if (this.mGroup) {
      const g = this.mGroup;
      g.position.copy(this.pos);
      g.rotation.set(0, this.face, 0);
      if (d.kind === 'mach' && d.fly) g.position.y += Math.sin(this.ph * 0.5) * 0.3;
      if (!this.alive && d.struct) { g.scale.set(d.size, d.size * Math.max(0.25, 1 - this.deadT * 0.8), d.size); }
      if (!this.alive) { g.rotation.z = this.mountTip * (this.id % 2 ? 1.4 : -1.4) * (d.kind === 'mach' ? 0.35 : 1); g.position.y -= this.mountTip * 0.3; }
      if (this.mLegs && this.alive) {
        const ph = this.ph * (d.kind === 'beast' && this.s > 2 ? 1 : 1.3), m = this.moving;
        this.mLegs.forEach((l, i) => { l.rotation.x = Math.sin(ph + (i === 0 || i === 3 ? 0 : Math.PI)) * 0.6 * m; });
        const atk = this.atkT >= 0 ? Math.sin(this.atkT / this.atkDur * Math.PI) : 0;
        this.mountPitch = d.kind === 'beast' ? atk * 0.25 : Math.sin(ph * 2) * 0.04 * m;
        g.rotation.x = this.mountPitch;
        g.position.y += Math.abs(Math.sin(ph)) * 0.08 * m * this.s;
      }
      if (this.mPart) {
        const p = this.mPart;
        if (d.mach === 'catapult') p.rotation.x = this.recoil > 0 ? -0.15 + Math.min(1, (0.6 - this.recoil) * 8) * 1.8 * (this.recoil > 0.3 ? 1 : this.recoil / 0.3) : -0.15;
        else if (d.mach === 'cannon' || d.mach === 'tank') { p.position.z = this.xg.partPos[2] - Math.max(0, this.recoil) * 0.8; }
        else if (d.mach === 'tesla') p.scale.setScalar(1 + Math.sin(this.ph * 6) * 0.08 + Math.max(0, this.recoil) * 0.8);
        else if (d.mach === 'balloon') p.rotation.z = Math.sin(this.ph * 0.4) * 0.05;
        if (d.mach === 'tank' && this.target && this.target.alive) {
          const want = Math.atan2(this.target.pos.x - this.pos.x, this.target.pos.z - this.pos.z) - this.face;
          p.rotation.y += (Math.atan2(Math.sin(want), Math.cos(want)) - p.rotation.y) * 0.1;
        }
      }
    }
    if (this.mCarpet) {
      const P0 = this.P[0];
      this.mCarpet.position.set(P0.x, P0.y - 0.35 * s, P0.z);
      this.mCarpet.rotation.set(Math.sin(this.ph) * 0.06, this.face, Math.cos(this.ph * 0.7) * 0.06);
      this.mCarpet.updateMatrix();
      if (!this.alive) this.mCarpet.visible = this.deadT < 0.2 ? true : false;
    }
  }
  // 把網格放在 a 點、+Y 指向 b 點，並以 R 為側向參考
  orient(mesh, a, b, R, s, pos) {
    _Y.subVectors(b, a);
    const len = _Y.length();
    if (len < 1e-5) _Y.set(0, 1, 0); else _Y.multiplyScalar(1 / len);
    _X.copy(R).addScaledVector(_Y, -R.dot(_Y));
    if (_X.lengthSq() < 1e-4) _X.set(0, 0, 1).addScaledVector(_Y, -_Y.z);
    _X.normalize();
    _Z.crossVectors(_X, _Y);
    _m.makeBasis(_X, _Y, _Z);
    _m.scale(_d.set(s, s, s));
    _m.setPosition(pos || a);
    mesh.matrix.copy(_m);
    mesh.matrixWorldNeedsUpdate = true;
  }

  // 依照目前的骨架點把網格擺好（給預覽、復活等用）
  snapPose() {
    this.poseTargets(this.P, 0);
    for (const v of this.Pv) v.set(0, 0, 0);
    this.render();
  }
}
