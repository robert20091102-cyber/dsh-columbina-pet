// 主執行緒端的物理代理：把骨骼姿勢送到 Worker，並把最新的物理結果套回骨骼。
// 物理最多以 60Hz 更新（MMDPhysics 的最小步長），渲染可以更高；結果以「本地旋轉」套用，所以頭髮不會和頭分離。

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
      if (m.id >= this.dropBefore) this.latest = m.data;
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
    if (this.busy || this.failed || this.acc < 1 / 61) return;
    const pose = this.packPose(mesh);
    this.busy = true;
    this.worker.postMessage({ type: 'step', id: ++this.seq, dt: this.acc, pose, world: this.packWorld(mesh), wind: this.wind }, [pose.buffer]);
    this.acc = 0;
  }

  setGravity(k) { this.worker.postMessage({ type: 'gravity', k }); }

  /** 身體移動速度（世界單位 / 秒），隨下一步送出：空氣阻力 */
  setWind(x, y, z) { this.wind = [x, y, z]; }

  /** {clothK, sleeveFollow}：見 physics-tune.js */
  tune(opts) { this.worker.postMessage({ type: 'tune', opts }); }

  /** 以目前姿勢重置剛體（動作切換、重新開啟物理時） */
  reset(mesh, warmup = 0) {
    const pose = this.packPose(mesh);
    this.dropBefore = ++this.seq;
    this.latest = null;
    this.busy = true;
    this.acc = 0;
    this.worker.postMessage({ type: 'reset', id: this.seq, warmup, pose, world: this.packWorld(mesh) }, [pose.buffer]);
  }

  /** 把最新物理結果套到骨骼上（在 pose() 之後、渲染之前） */
  apply(mesh) {
    const r = this.latest;
    if (!r) return false;
    const bones = mesh.skeleton.bones;
    const d = this.driven;
    for (let k = 0, o = 0; k < d.length; k++, o += 7) {
      const b = bones[d[k].index];
      if (d[k].pos) b.position.set(r[o], r[o + 1], r[o + 2]);
      b.quaternion.set(r[o + 3], r[o + 4], r[o + 5], r[o + 6]);
    }
    return true;
  }

  dispose() {
    this.worker.terminate();
  }
}
