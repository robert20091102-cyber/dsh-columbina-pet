// 共用場景讀取器：輸入 Sim，載入同名 GLB、機關、角色，並把模擬狀態畫出來。
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { load, sign, tag, MATS, dispose } from './assets.js';
import { Water, Drops } from './fx.js';

const LOOK = {
  pump: { sky: 0x9fb8bd, hemi: [0xdff3f4, 0x4a5f66, 1.5], sun: [0xfff6e2, 2.3, [18, 30, -14]], fog: [40, 120], signs: [['出口', 'exit', 3.62], ['北渠水量', [24, 7.5, -0.2], 2.4]], cam: [[8, 5.6, 41], [26, 2.4, 14]] },
  works: { sky: 0xd9c7a4, hemi: [0xfff3dc, 0x7a6654, 1.6], sun: [0xffedc4, 2.2, [-16, 30, 18]], fog: [45, 130], signs: [['貨梯', [49, 4.55, 41.85], 1.8, Math.PI]], cam: [[6, 5.2, 38], [30, 1.5, 14]] },
  farm: { sky: 0xcfe9ee, hemi: [0xf4ffee, 0x8a9a74, 1.7], sun: [0xfff7dc, 2.3, [20, 34, 16]], fog: [50, 150], signs: [['出口', 'exit', 3.65]], cam: [[27, 4.6, 51], [21, 2, 20]] },
  scrap: { sky: 0xe3c9a2, hemi: [0xfff0d8, 0x8a745c, 1.55], sun: [0xffe2b0, 2.5, [-22, 26, 14]], fog: [50, 170], signs: [['出口', 'exit', 3.85]], cam: [[5, 7.5, 47], [34, 2, 12]] },
};
const LIT = new THREE.Color(0xffb52e), UNLIT = new THREE.Color(0x39434a), DONE = new THREE.Color(0x57e08a);
const DRY = [new THREE.Color(0xa08a4e), new THREE.Color(0x7a6840)], LUSH = [new THREE.Color(0x6fb24c), new THREE.Color(0x3f8f45)];
const ONCE = new Set(['strike', 'stagger', 'windup', 'recover']);
const smooth = (t) => t * t * (3 - 2 * t);

class Actor {
  constructor(u, g, clips, label) {
    this.u = u; this.root = clone(g.scene); this.mixer = new THREE.AnimationMixer(this.root); this.acts = {}; this.step = 0; this.h = { bastion: 2.15, nyx: 2.1 }[u.id] || 1.98;
    for (const c of clips) { const a = this.mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; } this.acts[c.name] = a; }
    if (label) { this.tag = tag(label); this.tag.position.y = this.h + 0.12; this.root.add(this.tag); }
    this.play(u.anim, 0);
  }
  play(n, fade = 0.12) { const a = this.acts[n] || this.acts.idle; if (this.cur === a) return; a.reset().setEffectiveWeight(1).play(); if (this.cur && fade) a.crossFadeFrom(this.cur, n === 'lunge' ? 0.05 : fade, false); else this.cur?.stop(); this.cur = a; }
}

export class Stage {
  constructor(renderer) { this.renderer = renderer; this.camera = new THREE.PerspectiveCamera(68, 1, 0.05, 400); this.camera.rotation.order = 'YXZ'; }

  async open(sim) {
    const [map, props, arms, anims, ...chars] = await Promise.all([sim.id, 'props', 'arms', 'anims', 'rin', 'bastion', 'vesper', 'iris', 'nyx', 'guard', 'worker'].map(load));
    if (this.scene) dispose(this.scene);
    const C = (this.chars = Object.fromEntries(['rin', 'bastion', 'vesper', 'iris', 'nyx', 'guard', 'worker'].map((n, i) => [n, chars[i]])));
    this.clips = anims.animations; this.sim = sim; this.time = 0;
    const L = (this.look = LOOK[sim.id]), S = (this.scene = new THREE.Scene()), [W, D] = sim.size;
    S.background = new THREE.Color(L.sky); S.fog = new THREE.Fog(L.sky, ...L.fog);
    S.add(new THREE.HemisphereLight(...L.hemi));
    const sun = new THREE.DirectionalLight(L.sun[0], L.sun[1]); sun.position.set(W / 2 + L.sun[2][0], L.sun[2][1], D / 2 + L.sun[2][2]); sun.target.position.set(W / 2, 0, D / 2);
    sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 36, bottom: -36, near: 1, far: 90 }); sun.shadow.bias = -0.001; sun.shadow.normalBias = 0.11; S.add(sun, sun.target);

    this.map = map.scene.clone(); S.add(this.map); this.node = {};
    this.map.traverse((o) => { if (o.name) this.node[o.name] ||= o; });
    this.node.shell?.traverse((o) => (o.castShadow = false));
    for (const o of this.map.children) if (o.name !== 'shell') o.traverse((q) => { if (q.material === MATS.outline) q.castShadow = false; });

    // 機關：依 kind 取同一組零件，三盞閥燈逐個亮
    this.dev = sim.objs.map((o) => {
      const g = new THREE.Group(); g.position.set(o.x, 0, o.z);
      for (const c of props.scene.children) if (c.name.startsWith(o.kind + '_')) g.add(c.clone());
      const lamps = [0, 1, 2].map((i) => { const l = g.getObjectByName(`${o.kind}_lamp${i}`); l.material = MATS.lamp.clone(); return l; });
      const s = sign(o.key, { w: 0.3, h: 0.3, size: 0.8 }); s.position.set(0, { worker: 1.68, crane: 1.78, mark: 0.45, pickup: 1.75 }[o.kind] ?? 2.05, 0.12); s.userData.own = true; const b = s.clone(); b.rotation.y = Math.PI; b.position.z = -0.12; g.add(s, b); S.add(g);
      return { o, g, lamps, spin: g.getObjectByName(o.kind + '_spin'), a: 0 };
    });
    for (const [text, at, w, ry] of L.signs) {
      const m = sign(text, { w: at === 'exit' ? 2.2 : w, h: at === 'exit' ? 0.62 : 0.6, bg: at === 'exit' ? '#ff8a1f' : '#f4f5ef' });
      if (at === 'exit') { m.position.set(sim.exit.x, w + 0.26, D - 0.42); m.rotation.y = Math.PI; } else { m.position.set(...at); m.rotation.y = ry || 0; }
      m.userData.own = true; S.add(m);
    }
    this.water = sim.mission.wet ? new Water(sim.size) : null; if (this.water) S.add(this.water.mesh);
    this.drops = new Drops(); S.add(this.drops.mesh);

    this.actors = [...sim.squad.map((u) => this.actor(u, C[u.id], `${u.mark} ${u.name}`)), ...sim.workers.map((u) => this.actor(u, C.worker))]; this.foes = []; this.syncFoes();
    // 第一人稱手臂
    this.rig = new THREE.Group(); this.rig.scale.setScalar(0.82); this.rig.position.y = -0.05; const kind = sim.mechKey; this.hands = {};
    for (const n of ['L', 'R']) { const h = arms.scene.getObjectByName(kind + n).clone(); this.hands[n] = { h, p: h.position.clone() }; this.rig.add(h); }
    if (kind === 'heavy') this.rig.add(arms.scene.getObjectByName('heavyCab').clone());
    this.rig.traverse((o) => { o.castShadow = o.receiveShadow = false; o.frustumCulled = false; }); this.camera.clear(); this.camera.add(this.rig); S.add(this.camera);
    this.lush = sim.revisit ? 1 : 0; this.bob = 0; this.kneel = 0; this.brace = 0; this.work = 0; this.kick = 0;
    this.renderer.shadowMap.needsUpdate = true; this.update(0, 1, { yaw: 0, pitch: 0 });
  }
  actor(u, g, label) { const a = new Actor(u, g, this.clips, label); this.scene.add(a.root); return a; }
  syncFoes() {
    if (this.foes.length === this.sim.enemies.length && this.foes.every((a, i) => a.u === this.sim.enemies[i])) return;
    for (const a of this.foes) this.scene.remove(a.root); this.foes = this.sim.enemies.map((e) => this.actor(e, this.chars[e.kind]));
  }

  footstep(x, z, power, dir) {
    if (this.water) { this.water.ripple(x, z, power); this.drops.burst(x, 0.08, z, Math.round(2 + power * 9), { up: 1.1 + power * 2.2, out: 0.5 + power * 1.1, dir, size: 0.028 + power * 0.028 }); }
    else if (power > 0.45) this.drops.burst(x, 0.05, z, Math.round(power * 4), { col: 0xcdbd9f, up: 0.7, out: 0.7, size: 0.05, life: 0.4, g: 2 });
    this.onStep?.(x, z, power);
  }

  update(dt, alpha, view, attract) {
    const s = this.sim, p = s.player, T = (this.time += dt); this.syncFoes();
    for (const a of [...this.actors, ...this.foes]) {
      const u = a.u, r = a.root; r.visible = u.state !== 'gone'; if (!r.visible) continue;
      const x = u.px + (u.x - u.px) * alpha, z = u.pz + (u.z - u.pz) * alpha; r.position.x = x; r.position.z = z;
      let d = Math.atan2(Math.sin(u.yaw - r.rotation.y), Math.cos(u.yaw - r.rotation.y)); r.rotation.y += d * Math.min(1, dt * 16 + (dt === 0 ? 1 : 0));
      a.play(u.anim); a.cur.timeScale = u.anim === 'run' ? Math.max(0.7, u.speed / 5.6) : u.anim === 'walk' ? Math.max(0.6, u.speed / 2.4) : 1; a.mixer.update(dt);
      const c = Math.hypot(x - this.camera.position.x, z - this.camera.position.z);
      if (!attract && c < (u.kind === 'nyx' || u.kind === 'guard' ? 0.2 : 0.75)) r.visible = false;
      if (a.tag) a.tag.visible = c < 15 && !attract;
      a.step += Math.hypot(u.x - u.px, u.z - u.pz) * (dt * 60);
      const nyx = u.kind === 'nyx', stride = u.state === 'lunge' ? 0.55 : u.anim === 'run' ? 1.15 : 0.8;
      if (a.step > stride) { a.step = 0; const y = u.yaw; this.footstep(x, z, u.state === 'lunge' ? 1 : nyx ? (u.anim === 'run' ? 0.8 : 0.4) : u.anim === 'run' ? 0.35 : 0.18, nyx ? { x: Math.sin(y) * 1.2, z: Math.cos(y) * 1.2 } : null); }
      if (u.state === 'windup' && Math.random() < dt * 6) this.footstep(x + Math.sin(u.yaw) * 0.35, z + Math.cos(u.yaw) * 0.35, 0.45, { x: Math.sin(u.yaw) * 1.6, z: Math.cos(u.yaw) * 1.6 });
    }
    for (const d of this.dev) {
      const { o } = d, k = o.done || o.busy ? 3 : o.progress * 3; d.lamps.forEach((l, i) => l.material.color.copy(o.done ? DONE : k > i + 0.02 ? LIT : UNLIT));
      const t = o.done || o.busy ? 1 : o.progress; d.a += (t - d.a) * Math.min(1, dt * 9);
      if (d.spin) { if (o.kind === 'power' || o.kind === 'crane') d.spin.rotation.x = -d.a * 1.1; else if (o.kind === 'mark') { d.spin.visible = d.a > 0.05; d.spin.scale.setScalar(Math.max(0.01, d.a)); } else if (o.kind === 'pickup') { d.spin.position.y = 0.95 + d.a * 0.35; d.spin.visible = !o.done; } else d.spin.rotation.z = -d.a * 4.2; }
    }
    const N = this.node;
    if (N.gate0) for (const g of [N.gate0, N.gate1]) g.scale.y = 1 - smooth(s.gate.t) * 0.95;
    if (N.box0) this.crane(s, dt, T);
    if (N.pipeRed) {
      const on = s.objs[2].done || s.revisit; this.lush += ((on ? 1 : 0) - this.lush) * Math.min(1, dt * 0.6);
      MATS.leafA.color.lerpColors(DRY[0], LUSH[0], this.lush); MATS.leafB.color.lerpColors(DRY[1], LUSH[1], this.lush); N.truck.visible = on;
      for (const [n, o] of [['pipeRed', s.objs[0]], ['pipeBlue', s.objs[1]]]) if (o.done && Math.random() < dt * 5) { const c = s.objs[2]; this.drops.burst(c.x + (n === 'pipeRed' ? -0.35 : 0.35), 1.2, c.z - 0.3, 2, { up: 0.8, out: 0.4, col: n === 'pipeRed' ? 0xffc2b4 : 0xbcd8ff }); }
      if (s.objs[2].done) for (let i = 0; i < 3; i++) this.drops.burst([6, 23, 40][(Math.random() * 3) | 0], 4.6, 3 + ((Math.random() * 11) | 0) * 4.3, 2, { up: 0.3, out: 2.4, size: 0.035, life: 1, g: 7 });
    }
    this.water?.update(dt); this.drops.update(dt);

    const cam = this.camera;
    if (attract) {
      const [a, b] = this.look.cam, w = Math.sin(T * 0.12) * 1.6; cam.position.set(a[0] + w, a[1] + Math.sin(T * 0.17) * 0.25, a[2] - Math.abs(w) * 0.4); cam.lookAt(b[0], b[1], b[2]); this.rig.visible = false; return;
    }
    this.rig.visible = !p.lost;
    const ks = Math.min(1, dt * 10); this.kneel += (p.kneel - this.kneel) * ks; this.brace += ((p.brace > 0 ? 1 : 0) - this.brace) * Math.min(1, dt * 18); this.work += ((s.operating || (s.exit.progress > 0)) ? 1 - this.work : -this.work) * ks;
    // 地平線恆定：只有位置與玩家自己的轉向，不加晃動也不強轉
    cam.position.set(p.px + (p.x - p.px) * alpha, p.eye - this.kneel * (p.eye - 1.05) * 0.9, p.pz + (p.z - p.pz) * alpha); cam.rotation.set(view.pitch, view.yaw, 0);
    this.bob += p.moving * dt; const sw = Math.min(1, p.moving / 4);
    if (dt && Math.floor(this.bob / 1.5) !== this.kick) { this.kick = Math.floor(this.bob / 1.5); if (p.moving > 0.5) this.footstep(p.x, p.z, s.mechKey === 'heavy' ? 0.7 : 0.4); }
    for (const [n, h] of Object.entries(this.hands)) {
      const q = n === 'L' ? -1 : 1, y = Math.sin(this.bob * 2.1 + (q > 0 ? Math.PI : 0)) * 0.012 * sw, b = this.brace, w = n === 'R' ? this.work : this.work * 0.5;
      h.h.position.set(h.p.x - q * (b * 0.1 + w * 0.07), h.p.y + y + b * 0.1 + w * 0.06 + Math.sin(T * 1.4) * 0.002, h.p.z + Math.cos(this.bob * 2.1) * 0.014 * sw * q - w * 0.12);
      h.h.rotation.set(b * 0.55 + w * 0.16 + (w ? Math.sin(T * 9) * 0.02 * w : 0), q * (b * 0.5 + w * 0.1), 0);
    }
  }
  crane(s, dt, T) {
    const N = this.node, [rx, rz, rw, rd] = s.field.remove[0], [, az, , ad] = s.field.add[0], c = s.crane, t = s.opened ? 1 : c.t;
    const up = smooth(Math.min(1, t / 0.22)) * (1 - smooth(Math.max(0, (t - 0.76) / 0.24))), go = smooth(Math.min(1, Math.max(0, (t - 0.22) / 0.54))), z0 = rz + rd / 2, z1 = az + ad / 2, z = z0 + (z1 - z0) * go, y = up * 5.2;
    for (let i = 0; i < 4; i++) { const k = (i - 1.5) / 4; N['box' + i].position.set(rx + rw / 2, y, z + k * (rd + (ad - rd) * go)); }
    // 待命時吊具先降到貨櫃上；結束後收回
    const want = c.state === 'idle' || c.state === 'done' ? 4.2 : c.state === 'wait' ? 0.02 : y + 0.02; this.sp = this.sp === undefined ? want : c.state === 'moving' ? want : this.sp + (want - this.sp) * Math.min(1, dt * 1.6);
    N.trolley.position.z = N.spreader.position.z = N.cables.position.z = z; N.spreader.position.y = this.sp; N.cables.position.y = this.sp + 3.5; N.cables.scale.y = Math.max(0.1, 10.5 - this.sp - 3.5);
    if (s.revisit || s.result?.success) N.belt.position.x = ((T * 1.2) % 4) - 0;
  }
  render() { this.renderer.render(this.scene, this.camera); }
}
