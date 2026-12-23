// 共用場景讀取器：輸入 Sim，載入同名 GLB、機關、角色，並把模擬狀態畫出來。
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import LOOKS from '../../data/looks.json';
import { load, light, sign, tag, MATS, dispose } from './assets.js';
import { U, nullTex } from './materials.js';
import { Post } from './post.js';
import { Water, Drops, Dust, sky, blob } from './fx.js';

const SIGNS = {
  pump: [['出口', 'exit', 3.62], ['北渠水量', [24, 7.5, 0.06], 2.4]], works: [['貨梯', [49, 4.55, 41.85], 1.8, Math.PI]], farm: [['出口', 'exit', 3.65]], scrap: [['出口', 'exit', 3.85]],
};
/** 畫質：比例上限、多重取樣、反射比例（0 關）、泛光、每幾格更新陰影。 */
export const TIERS = [
  { name: '低', px: 0.8, msaa: 0, refl: 0, bloom: false, shadow: 4 }, { name: '中', px: 1, msaa: 2, refl: 0, bloom: true, shadow: 3 },
  { name: '高', px: 1.35, msaa: 4, refl: 0.4, bloom: true, shadow: 2 }, { name: '最高', px: 2, msaa: 4, refl: 0.6, bloom: true, shadow: 1 },
];
const LIT = new THREE.Color(0xffa51e).multiplyScalar(5), UNLIT = new THREE.Color(0x10161a), DONE = new THREE.Color(0x3fe07a).multiplyScalar(3.4);
const DRY = [new THREE.Color(0x8c7a3a), new THREE.Color(0x6a6a34)], LUSH = [new THREE.Color(0x5fa83c), new THREE.Color(0x2f7d38)];
const ONCE = new Set(['strike', 'stagger', 'windup', 'recover']);
const smooth = (t) => t * t * (3 - 2 * t);

class Actor {
  constructor(u, g, clips, label) {
    this.u = u; this.root = clone(g.scene); this.mixer = new THREE.AnimationMixer(this.root); this.acts = {}; this.step = 0; this.h = { bastion: 2.15, nyx: 2.1 }[u.id] || 1.98;
    for (const c of clips) { const a = this.mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; } this.acts[c.name] = a; }
    if (label) { this.tag = tag(label); this.tag.position.y = this.h + 0.12; this.root.add(this.tag); }
    this.root.add(blob(u.id === 'nyx' || u.id === 'bastion' ? 1.5 : 1.15)); this.play(u.anim, 0);
  }
  play(n, fade = 0.12) { const a = this.acts[n] || this.acts.idle; if (this.cur === a) return; a.reset().setEffectiveWeight(1).play(); if (this.cur && fade) a.crossFadeFrom(this.cur, n === 'lunge' ? 0.05 : fade, false); else this.cur?.stop(); this.cur = a; }
}

export class Stage {
  constructor(renderer) { this.renderer = renderer; this.camera = new THREE.PerspectiveCamera(68, 1, 0.05, 400); this.camera.rotation.order = 'YXZ'; this.mirror = new THREE.PerspectiveCamera(); this.mirror.rotation.order = 'YXZ'; this.post = new Post(renderer); this.pm = new THREE.PMREMGenerator(renderer); this.tier = 2; this.n = 0; renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.autoUpdate = false; renderer.info.autoReset = false; }
  /** 視窗或畫質改變時重配各層畫布。 */
  resize(w, h, dpr) {
    const q = TIERS[this.tier], k = Math.min(dpr, q.px); this.renderer.setPixelRatio(k); this.renderer.setSize(w, h, false); const W = Math.max(2, Math.floor(w * k)), H = Math.max(2, Math.floor(h * k)); this.post.size(W, H, q.msaa); U.uRes.value.set(W, H);
    if (this.refl?.w !== W * q.refl || this.refl?.h !== H * q.refl) { this.refl?.rt.dispose(); this.refl = q.refl ? { w: W * q.refl, h: H * q.refl, rt: new THREE.WebGLRenderTarget(Math.ceil(W * q.refl), Math.ceil(H * q.refl), { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }) } : null; }
  }

  async open(sim) {
    const [[lm, probe], map, props, arms, anims, ...chars] = await Promise.all([light(sim.id), ...[sim.id, 'props', 'arms', 'anims', 'rin', 'bastion', 'vesper', 'iris', 'nyx', 'guard', 'worker'].map(load)]);
    if (this.scene) { dispose(this.scene); this.lights.forEach((t) => { t.dispose(); t.image.close?.(); }); } this.lights = [lm, probe]; U.uLm.value = lm; U.uProbe.value = probe;
    const C = (this.chars = Object.fromEntries(['rin', 'bastion', 'vesper', 'iris', 'nyx', 'guard', 'worker'].map((n, i) => [n, chars[i]])));
    this.clips = anims.animations; this.sim = sim; this.time = 0;
    const L = (this.look = LOOKS[sim.id]), S = (this.scene = new THREE.Scene()), [W, D] = sim.size; U.uSize.value.set(W, D); U.uWet.value = L.wet;
    S.fog = new THREE.FogExp2(L.fog[0], L.fog[1]); S.add((this.sky = sky(L)));
    // 太陽／月光只算即時陰影；反彈光已經在烘焙裡
    const sun = new THREE.DirectionalLight(L.sunCol, L.sunPow), dir = new THREE.Vector3(...L.sun).normalize().multiplyScalar(60); sun.position.set(W / 2 + dir.x, dir.y, D / 2 + dir.z); sun.target.position.set(W / 2, 0, D / 2);
    const R = Math.hypot(W, D) / 2 + 2; sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 130 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.05; sun.shadow.radius = 1.6; S.add(sun, sun.target);

    this.map = map.scene.clone(); S.add(this.map); this.node = {};
    this.map.traverse((o) => { if (o.name) this.node[o.name] ||= o; });

    // 機關：依 kind 取同一組零件，三盞閥燈逐個亮
    this.dev = sim.objs.map((o) => {
      const g = new THREE.Group(); g.position.set(o.x, 0, o.z);
      for (const c of props.scene.children) if (c.name.startsWith(o.kind + '_')) g.add(c.clone());
      const lamps = [0, 1, 2].map((i) => { const l = g.getObjectByName(`${o.kind}_lamp${i}`); l.material = MATS.lamp.clone(); return l; });
      const s = sign(o.key, { w: 0.3, h: 0.3, size: 0.8, glowing: 1.3 }); s.position.set(0, { worker: 1.68, crane: 1.78, mark: 0.45, pickup: 1.75 }[o.kind] ?? 2.05, 0.12); s.userData.own = true; const b = s.clone(); b.rotation.y = Math.PI; b.position.z = -0.12; g.add(s, b); S.add(g);
      return { o, g, lamps, spin: g.getObjectByName(o.kind + '_spin'), a: 0 };
    });
    for (const [text, at, w, ry] of SIGNS[sim.id]) {
      const m = sign(text, { w: at === 'exit' ? 2.2 : w, h: at === 'exit' ? 0.62 : 0.6, bg: at === 'exit' ? '#ff8a1f' : '#f4f5ef', glowing: at === 'exit' ? 1.5 : 0.7 });
      if (at === 'exit') { m.position.set(sim.exit.x, w + 0.26, D - 0.42); m.rotation.y = Math.PI; } else { m.position.set(...at); m.rotation.y = ry || 0; }
      m.userData.own = true; S.add(m);
    }
    this.water = sim.mission.wet ? new Water(sim.size) : null; if (this.water) S.add(this.water.mesh);
    this.drops = new Drops(); this.dust = new Dust(sim.size, L.dust); S.add(this.drops.mesh, this.dust.mesh);

    this.actors = [...sim.squad.map((u) => this.actor(u, C[u.id], `${u.mark} ${u.name}`)), ...sim.workers.map((u) => this.actor(u, C.worker))]; this.foes = []; this.syncFoes();
    // 第一人稱手臂
    this.rig = new THREE.Group(); this.rig.scale.setScalar(0.82); this.rig.position.y = -0.05; const kind = sim.mechKey; this.hands = {};
    for (const n of ['L', 'R']) { const h = arms.scene.getObjectByName(kind + n).clone(); this.hands[n] = { h, p: h.position.clone() }; this.rig.add(h); }
    if (kind === 'heavy') this.rig.add(arms.scene.getObjectByName('heavyCab').clone());
    this.rig.traverse((o) => { o.castShadow = false; o.frustumCulled = false; }); this.camera.clear(); this.camera.add(this.rig); S.add(this.camera);
    this.lush = sim.revisit ? 1 : 0; this.bob = 0; this.kneel = 0; this.brace = 0; this.work = 0; this.kick = 0;
    this.update(0, 1, { yaw: 0, pitch: 0 }); this.capture(L);
  }
  /** 從場地中央拍一張環境貼圖，給金屬與亮面反射用。 */
  capture(L) {
    const S = this.scene, hide = [...this.actors.map((a) => a.root), ...this.foes.map((a) => a.root), this.rig, this.drops.mesh, this.dust.mesh, this.water?.mesh].filter(Boolean), was = hide.map((o) => o.visible);
    if (!this.seed) { const s = new THREE.Scene(); s.add(sky(L)); this.seed = this.pm.fromScene(s, 0, 0.1, 500); }
    S.environment = this.seed.texture; hide.forEach((o) => (o.visible = false)); U.uReflOn.value = 0; U.uRefl.value = nullTex; this.renderer.shadowMap.needsUpdate = true;
    const p = this.sim.player, [W, D] = this.sim.size, e = this.pm.fromScene(S, 0.01, 0.1, 500, { position: new THREE.Vector3((p.x + W / 2) / 2, 3, (p.z + D / 2) / 2) });
    this.env?.dispose(); this.env = e; S.environment = e.texture; hide.forEach((o, i) => (o.visible = was[i])); this.renderer.shadowMap.needsUpdate = true;
    const C = this.post.mC.uniforms; C.exposure.value = L.exposure; this.post.strength = L.bloom; C.lo.value.set(L.tint[0]); C.hi.value.set(L.tint[1]);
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
    this.water?.update(dt); this.drops.update(dt); U.uT.value = T; this.dust.update(this.camera, T);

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
  render() {
    const r = this.renderer, q = TIERS[this.tier], c = this.camera, S = this.scene; r.info.reset(); c.updateMatrixWorld(); if (this.n++ % q.shadow === 0) r.shadowMap.needsUpdate = true;
    this.sky.position.copy(c.position); U.uReflOn.value = 0; U.uRefl.value = nullTex;
    if (this.refl) {
      // 地面反射：把相機鏡到地面下再拍一次（相機沒有側傾，畫面上下顛倒就是倒影）
      const m = this.mirror, h = this.water ? 0.07 : 0, hide = [this.water?.mesh, this.rig, this.dust.mesh].filter(Boolean), was = hide.map((o) => o.visible); hide.forEach((o) => (o.visible = false));
      m.position.set(c.position.x, 2 * h - c.position.y, c.position.z); const e = new THREE.Euler().setFromQuaternion(c.quaternion, 'YXZ'); m.rotation.set(-e.x, e.y, 0); m.projectionMatrix.copy(c.projectionMatrix); m.projectionMatrixInverse.copy(c.projectionMatrixInverse); m.updateMatrixWorld();
      if (c.view?.enabled && c.view.offsetY) m.projectionMatrix.elements[9] *= -1;
      this.blobs(false); r.setRenderTarget(this.refl.rt); r.render(S, m); this.blobs(true); hide.forEach((o, i) => (o.visible = was[i])); U.uRefl.value = this.refl.rt.texture; U.uReflOn.value = 1;
    }
    r.setRenderTarget(this.post.main); r.render(S, c); this.post.mC.uniforms.time.value = this.time % 10; this.post.finish(q.bloom); this.calls = r.info.render.calls; this.tris = r.info.render.triangles;
  }
  blobs(v) { for (const a of [...this.actors, ...this.foes]) { a.blob ||= a.root.getObjectByName('blob'); a.blob.visible = v; if (a.tag) { if (!v) { a.tv = a.tag.visible; a.tag.visible = false; } else a.tag.visible = a.tv; } } }
}
