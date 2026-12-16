// 物理執行緒：在 Web Worker 裡跑 Ammo（Bullet）+ three.js 的 MMDPhysics，主執行緒只負責渲染與介面。
// 主執行緒每次送來所有骨骼的本地姿勢與模型的世界座標，這裡模擬一步後，回傳受物理控制骨骼的本地姿勢。
// 本檔在建置時會接在 ammo.wasm.js 後面，以 blob 方式啟動（不需要額外網路請求）。
import { Bone, Object3D } from 'three';
import { MMDPhysics } from 'three/examples/jsm/animation/MMDPhysics.js';
import { patchRigidBodies, PhysicsTuner, PenetrationGuard } from './physics-tune.js';

/* global Ammo */
let physics = null;
let tuner = null;
let guard = null;
let mesh = null;
let bones = [];
let driven = []; // [{index, pos}] pos=true 時連位置也由物理決定（剛體類型 1）
let lastWorld = null; // 上一步模型的世界座標：一次補算好幾步時，每一小步把模型移動一小段
const UNIT = 1 / 60;

function initAmmo(wasm) {
  const opts = {};
  if (wasm instanceof WebAssembly.Module) {
    opts.instantiateWasm = (imports, done) => {
      WebAssembly.instantiate(wasm, imports).then((inst) => done(inst, wasm));
      return {};
    };
  } else {
    opts.wasmBinary = wasm;
  }
  return Ammo(opts).then((lib) => { self.Ammo = lib; }); // MMDPhysics 透過全域 Ammo 存取
}

function build(m) {
  mesh = new Object3D();
  bones = m.parents.map(() => new Bone());
  m.parents.forEach((p, i) => (p >= 0 ? bones[p] : mesh).add(bones[i]));
  mesh.skeleton = { bones };
  setPose(m.pose, m.world);
  physics = new MMDPhysics(mesh, patchRigidBodies(m.rigidBodies, m.boneNames), m.constraints, { unitStep: 1 / 60, maxStepNum: 3 });
  tuner = new PhysicsTuner(physics, m.boneNames);
  guard = new PenetrationGuard(physics);
  const seen = new Map();
  for (const rb of m.rigidBodies) {
    if (rb.type === 0 || rb.boneIndex < 0 || rb.boneIndex >= bones.length) continue;
    seen.set(rb.boneIndex, (seen.get(rb.boneIndex) || false) || rb.type === 1);
  }
  driven = [...seen].map(([index, pos]) => ({ index, pos }));
}

function setPose(pose, world) {
  for (let i = 0, o = 0; i < bones.length; i++, o += 7) {
    const b = bones[i];
    b.position.set(pose[o], pose[o + 1], pose[o + 2]);
    b.quaternion.set(pose[o + 3], pose[o + 4], pose[o + 5], pose[o + 6]);
  }
  mesh.position.set(world[0], world[1], world[2]);
  mesh.quaternion.set(world[3], world[4], world[5], world[6]);
  mesh.updateMatrixWorld(true);
}

function result(id) {
  const out = new Float32Array(driven.length * 7);
  driven.forEach(({ index }, k) => {
    const b = bones[index];
    out.set([b.position.x, b.position.y, b.position.z, b.quaternion.x, b.quaternion.y, b.quaternion.z, b.quaternion.w], k * 7);
  });
  self.postMessage({ type: 'result', id, data: out }, [out.buffer]);
}

self.onmessage = async (e) => {
  const m = e.data;
  try {
    switch (m.type) {
      case 'init':
        await initAmmo(m.wasm);
        build(m);
        self.postMessage({ type: 'ready', driven, tuneInfo: { cloth: tuner.cloth.length, sleeves: tuner.sleeves.length } });
        break;
      case 'step': {
        if (m.wind) tuner.setWind(m.wind[0], m.wind[1], m.wind[2]);
        // 手機忙不過來時一次會送來 2～3 格的時間。MMDPhysics 會讓身體的碰撞體一次瞬移整段距離、
        // 再補算好幾小步，甩動時裙擺、頭髮容易穿過腿和身體（裙擺翻到另一邊卡住）；
        // 改成每一小步只把模型移動一小段，和順暢的時候一樣
        const n = Math.max(1, Math.min(3, Math.round(m.dt / UNIT)));
        const w = m.world, l = lastWorld;
        const far = !l || Math.abs(w[0] - l[0]) + Math.abs(w[1] - l[1]) + Math.abs(w[2] - l[2]) > 50;
        for (let i = 1; i <= n; i++) {
          const t = far ? 1 : i / n;
          const ww = t === 1 ? w : [l[0] + (w[0] - l[0]) * t, l[1] + (w[1] - l[1]) * t, l[2] + (w[2] - l[2]) * t, w[3], w[4], w[5], w[6]];
          setPose(m.pose, ww);
          tuner.follow(ww[0], ww[1], ww[2]);
          physics.update(m.dt / n);
          const before = guard.ignored.length;
          guard.check();
          if (guard.ignored.length > before) self.postMessage({ type: 'guard', pairs: guard.ignored.slice(before) });
        }
        lastWorld = w;
        result(m.id);
        break;
      }
      case 'gravity': // 重力倍率（1 = 地球；MMD 單位的 9.8 × 10）
        if (tuner) tuner.set({ gravity: m.k });
        break;
      case 'tune': // 衣物重力倍率、拖曳時袖子跟著身體
        if (tuner) tuner.set(m.opts);
        break;
      case 'reset':
        setPose(m.pose, m.world);
        physics.reset();
        if (m.warmup) physics.warmup(m.warmup);
        tuner.forget();
        guard.forget();
        tuner.follow(m.world[0], m.world[1], m.world[2]);
        lastWorld = m.world;
        result(m.id);
        break;
    }
  } catch (err) {
    self.postMessage({ type: 'error', message: String(err && err.message || err) });
  }
};
