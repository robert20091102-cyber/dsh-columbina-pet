// 主執行緒端的物理代理：把骨骼姿勢送到 Worker，並把最新的物理結果套回骨骼。
// 物理最多以 60Hz 更新（MMDPhysics 的最小步長），渲染可以更高；結果以「本地旋轉」套用，所以頭髮不會和頭分離。

import { Quaternion } from 'three';

const _qa = new Quaternion();
const _qb = new Quaternion();
/**
 * 物理至少累積這麼多時間才送出一步。60Hz 螢幕的幀間隔會有 ±1ms 的抖動，門檻設在 1/61 秒時
 * 約四分之一的幀會被跳過、下一幀再補兩步，頭髮看起來一頓一頓的；1/75 秒就不會。
 */
const MIN_STEP = 1 / 75;
let shared = null; // {code: blob URL, wasm: WebAssembly.Module | ArrayBuffer}

/** 準備 Worker 需要的程式碼與 wasm（只做一次）；失敗時回傳 false，由呼叫端改用主執行緒物理 */
export async function preparePhysicsWorker() {
  if (shared) return true;
  try {
    const [ammo, worker, wasmBuf] = await Promise.all([
      fetch('ammo.wasm.js').then((r) => r.text()),
      fetch('physics-worker.js').then((r) => r.text()),
      fetch('ammo.wasm.wasm').then((r) => r.arrayBuffer()),
    ]);
    let wasm = wasmBuf;
    try { wasm = await WebAssembly.compile(wasmBuf); } catch (_) { /* 退回傳送二進位 */ }
    const code = URL.createObjectURL(new Blob([ammo, '\n;\n', worker], { type: 'text/javascript' }));
    shared = { code, wasm };
    return true;
  } catch (e) {
    console.warn('physics worker unavailable', e);
    return false;
  }
}

export class PhysicsWorker {
  constructor() {
    this.worker = new Worker(shared.code);
    this.busy = false;
    this.acc = 0;
    this.latest = null;
    this.driven = [];
    this.seq = 0;
    this.dropBefore = 0; // reset 之前送出的結果作廢
    this.worker.onmessage = (e) => this.onMessage(e.data);
    this.worker.onerror = (e) => {
      console.warn('physics worker error', e.message);
      this.failed = true;
      if (this.onFail) this.onFail(new Error(e.message || 'worker error'));
    };
  }

  /** 以模型目前（原始）姿勢建立剛體 */
  init(mesh) {
    const data = mesh.geometry.userData.MMD;
    const bones = mesh.skeleton.bones;
    const index = new Map(bones.map((b, i) => [b, i]));
    return new Promise((resolve, reject) => {
      this.onReady = resolve;
      this.onFail = reject;
      this.worker.postMessage({
        type: 'init',
        wasm: shared.wasm,
        parents: bones.map((b) => (index.has(b.parent) ? index.get(b.parent) : -1)),
        boneNames: bones.map((b) => b.name),
        pose: this.packPose(mesh),
        world: this.packWorld(mesh),
        rigidBodies: data.rigidBodies,
        constraints: data.constraints,
      });
      setTimeout(() => reject(new Error('physics worker timeout')), 20000);
    });
  }

  onMessage(m) {
    if (m.type === 'ready') {
      this.driven = m.driven;
      this.tuneInfo = m.tuneInfo;
      if (this.onReady) this.onReady();
    } else if (m.type === 'result') {
      this.busy = false;
      if (m.id >= this.dropBefore) {
        // 保留上一個結果：apply() 在兩個結果之間依時間內插，渲染比物理快（90 / 120 幀）
        // 或結果有時一幀來兩個、有時一個都沒有時，頭髮、衣服仍然連續地動
        this.prev = this.latest;
        this.prevAt = this.latestAt;
        this.latest = m.data;
        this.latestAt = performance.now();
        this.latestDt = this.sentDt;
      }
    } else if (m.type === 'guard') {
      (this.guarded ||= []).push(...m.pairs); // 已經不再互相碰撞的剛體（卡住抽動）
    } else if (m.type === 'error') {
      console.warn('physics worker:', m.message);
      this.busy = false;
      if (this.onFail) this.onFail(new Error(m.message));
    }
  }

  packPose(mesh) {
    const bones = mesh.skeleton.bones;
    const a = new Float32Array(bones.length * 7);
    for (let i = 0, o = 0; i < bones.length; i++, o += 7) {
      const b = bones[i];
      a[o] = b.position.x; a[o + 1] = b.position.y; a[o + 2] = b.position.z;
      a[o + 3] = b.quaternion.x; a[o + 4] = b.quaternion.y; a[o + 5] = b.quaternion.z; a[o + 6] = b.quaternion.w;
    }
    return a;
  }

  packWorld(mesh) {
    mesh.updateWorldMatrix(true, false);
    const e = mesh.matrixWorld.elements;
    // 只有平移與 Y 軸旋轉（rig 平移 + 模型轉向），由矩陣還原四元數
    const q = mesh.getWorldQuaternion(mesh.quaternion.clone());
    return new Float32Array([e[12], e[13], e[14], q.x, q.y, q.z, q.w]);
  }

  /** 每個渲染幀呼叫：累積時間，Worker 有空時送出一步 */
  tick(mesh, dt) {
    this.acc = Math.min(this.acc + dt, 3 / 60);
    if (this.busy || this.failed || this.acc < MIN_STEP) return;
    const pose = this.packPose(mesh);
    this.busy = true;
    this.worker.postMessage({ type: 'step', id: ++this.seq, dt: this.acc, pose, world: this.packWorld(mesh), wind: this.wind }, [pose.buffer]);
    this.sentDt = this.acc;
    this.acc = 0;
  }

  setGravity(k) { this.worker.postMessage({ type: 'gravity', k }); }

  /** 身體移動速度（世界單位 / 秒），隨下一步送出：空氣阻力 */
  setWind(x, y, z) { this.wind = [x, y, z]; }

  /** {clothK, sleeveFollow}：見 physics-tune.js */
  tune(opts) { this.worker.postMessage({ type: 'tune', opts }); }

  /** 以目前姿勢重置剛體（動作切換、重新開啟物理時） */
  reset(mesh, warmup = 0, blend = 0) {
    const pose = this.packPose(mesh);
    // 平順過渡：記下目前畫面上的物理結果，新結果出來後在 blend 秒內從舊的轉過去
    this.blendFrom = blend > 0 && this.latest ? this.latest.slice() : null;
    this.blendDur = blend;
    this.blendStart = 0;
    this.dropBefore = ++this.seq;
    this.latest = null;
    this.prev = null;
    this.busy = true;
    this.acc = 0;
    this.worker.postMessage({ type: 'reset', id: this.seq, warmup, pose, world: this.packWorld(mesh) }, [pose.buffer]);
  }

  /** 把最新物理結果套到骨骼上（在 pose() 之後、渲染之前） */
  apply(mesh) {
    let r = this.latest;
    let from = this.blendFrom, w = 0;
    if (from) {
      if (!r) { r = from; } // 重置後的新結果還沒回來：先維持原樣
      else {
        const now = performance.now();
        if (!this.blendStart) this.blendStart = now;
        w = 1 - (now - this.blendStart) / 1000 / this.blendDur;
        if (w <= 0) { this.blendFrom = from = null; w = 0; }
        else w = w * w * (3 - 2 * w);
      }
    }
    if (!r) return false;
    // 上一個結果 → 最新結果的內插比例：最新結果到了之後，經過它模擬的那段時間才完全轉過去
    // （畫面上的物理大約晚一步，但每一幀都在動，不會一頓一頓的）
    let pv = null, a = 1;
    if (r === this.latest && this.prev && this.prev.length === r.length && !w) {
      const span = Math.min(3 / 60, Math.max(1 / 240, this.latestDt || 1 / 60)) * 1000;
      a = (performance.now() - this.latestAt) / span;
      if (a < 1) pv = this.prev;
    }
    const bones = mesh.skeleton.bones;
    const d = this.driven;
    // 順便統計和動畫姿勢的偏離（纏住偵測用）：每根骨骼的偏離角度、偏離 100° 以上的比例、平均角度
    let big = 0, sum = 0;
    if (!this.tangleAng || this.tangleAng.length !== d.length) this.tangleAng = new Float32Array(d.length);
    const angs = this.tangleAng;
    for (let k = 0, o = 0; k < d.length; k++, o += 7) {
      const b = bones[d[k].index];
      const q = b.quaternion;
      let x = r[o + 3], y = r[o + 4], z = r[o + 5], qw = r[o + 6];
      if (pv) {
        _qa.set(pv[o + 3], pv[o + 4], pv[o + 5], pv[o + 6]).slerp(_qb.set(x, y, z, qw), a);
        x = _qa.x; y = _qa.y; z = _qa.z; qw = _qa.w;
      }
      if (w > 0) {
        _qa.set(x, y, z, qw).slerp(_qb.set(from[o + 3], from[o + 4], from[o + 5], from[o + 6]), w);
        x = _qa.x; y = _qa.y; z = _qa.z; qw = _qa.w;
      }
      const dot = Math.abs(q.x * x + q.y * y + q.z * z + q.w * qw);
      const ang = dot >= 1 ? 0 : 2 * Math.acos(dot);
      sum += ang;
      angs[k] = ang;
      if (ang > 1.745) big++;
      if (d[k].pos) {
        if (w > 0) b.position.set(r[o] + (from[o] - r[o]) * w, r[o + 1] + (from[o + 1] - r[o + 1]) * w, r[o + 2] + (from[o + 2] - r[o + 2]) * w);
        else if (pv) b.position.set(pv[o] + (r[o] - pv[o]) * a, pv[o + 1] + (r[o + 1] - pv[o + 1]) * a, pv[o + 2] + (r[o + 2] - pv[o + 2]) * a);
        else b.position.set(r[o], r[o + 1], r[o + 2]);
      }
      q.set(x, y, z, qw);
    }
    if (d.length) this.tangle = { big: big / d.length, avg: (sum / d.length) * 57.3 };
    return true;
  }

  dispose() {
    this.worker.terminate();
  }
}

