// 物理微調（Worker 與主執行緒版共用）：
// - 衣物（裙擺、披肩、袖子…）的重力 = 目前重力 × clothK，讓布料像遊戲裡一樣輕飄飄的；頭髮維持原本的重力。
// - 袖子不和前臂、手、頭髮的碰撞體碰撞：手往外張、頭髮甩動時袖子不會被卡住或撞開。
// - 拖曳桌寵（整個模型在世界中平移）時，袖子跟著身體一起平移、不產生慣性，保持原本下垂的位置；
//   其他衣物跟著 70%（仍輕輕甩動）；頭髮完全照物理甩動。
// - 空氣阻力：移動（拖動、散步）時布料與頭髮往移動的反方向飄（setWind）。
// 分類只看剛體 / 骨骼名稱與群組，其他模型也能用（找不到就不做事）。

const HAIR = /髪|髮|hair|もみあげ|アホ毛|^[左右]?F\d*_/i;
const SLEEVE = /袖|披肩|sleeve|^[左右](x|pj)_/i;
// 包住前臂的袖管（不含披肩）：保留和前臂 / 手的碰撞，袖子才會撐開、不會整個塌下來貼在手上
const SLEEVE_TUBE = /袖|披肩|sleeve|^[左右](x|pj)_/i;
const ARM_PAD = 1.35;
const LOWER_ARM = /^[左右](ひじ|手首|手捩|腕捩)$/;
const ARM_GROUP = 15;

function nameOf(rb, boneNames) {
  return rb.name + ' ' + (rb.boneIndex >= 0 && boneNames ? boneNames[rb.boneIndex] || '' : '');
}

/**
 * 建立剛體前調整碰撞群組：前臂 / 手的碰撞體移到獨立群組，袖子不和它們碰撞（其他剛體照舊）。
 * 回傳新的參數陣列（不改動原本的模型資料）。
 */
export function patchRigidBodies(rigidBodies, boneNames) {
  const used = new Set(rigidBodies.map((rb) => rb.groupIndex));
  const arms = new Set();
  if (!used.has(ARM_GROUP)) rigidBodies.forEach((rb, i) => { if (rb.type === 0 && LOWER_ARM.test(rb.name)) arms.add(i); });
  const armGroups = new Set([...arms].map((i) => rigidBodies[i].groupIndex));
  const bit = arms.size ? 1 << ARM_GROUP : 0;
  // 頭髮的群組：拖曳時頭髮照樣大幅甩動，不讓它把袖子撞開
  let hairBits = 0;
  for (const rb of rigidBodies) if (rb.type !== 0 && HAIR.test(nameOf(rb, boneNames))) hairBits |= 1 << rb.groupIndex;
  const isSleeve = (rb) => rb.type !== 0 && SLEEVE.test(nameOf(rb, boneNames));
  if (!bit && !rigidBodies.some(isSleeve)) return rigidBodies;
  return rigidBodies.map((rb, i) => {
    const p = { ...rb };
    if (arms.has(i)) {
      p.groupIndex = ARM_GROUP;
      // 前臂 / 手的碰撞體加粗一點：袖子和手之間留些空隙
      if (/手首/.test(rb.name)) { p.width = rb.width * ARM_PAD; }
      else { p.width = rb.width * 1.15; }
      return p;
    }
    if (isSleeve(rb)) {
      const tube = SLEEVE_TUBE.test(nameOf(rb, boneNames));
      if (!(hairBits & (1 << rb.groupIndex))) p.groupTarget = (rb.groupTarget & ~hairBits & ~(tube ? 0 : bit)) | (tube ? bit : 0);
    } else if (bit && [...armGroups].some((g) => rb.groupTarget & (1 << g))) p.groupTarget = rb.groupTarget | bit;
    return p;
  });
}

const CLOTH_FOLLOW = 0.7;
// 空氣阻力：加速度 = -AIR_K × 身體速度，最多到布料重力的 AIR_MAX 倍（約往後飄 50°）
const AIR_K = 4;
const AIR_MAX = 1.2;
const AIR_UP = 2.4;
const AIR_CLOTH = 0.6;
const AIR_HAIR = 0.35;
// 頭髮受到往上的風時，至少保留這個比例的重力
const HAIR_MIN_G = 0.6;

function shift(list, dx, dy, dz) {
  for (const b of list) {
    const tr = b.body.getCenterOfMassTransform();
    const o = tr.getOrigin();
    o.setValue(o.x() + dx, o.y() + dy, o.z() + dz);
    b.body.setCenterOfMassTransform(tr);
    b.body.getMotionState().setWorldTransform(tr);
  }
}

export class PhysicsTuner {
  /** physics：three.js MMDPhysics；boneNames：骨骼名稱（依索引） */
  constructor(physics, boneNames) {
    this.physics = physics;
    this.gravity = 1;
    this.clothK = 1;
    this.sleeveFollow = false;
    this.last = null;
    const dyn = physics.bodies.filter((b) => b.params.type !== 0);
    const hairGroups = new Set(dyn.filter((b) => HAIR.test(nameOf(b.params, boneNames))).map((b) => b.params.groupIndex));
    this.cloth = dyn.filter((b) => !hairGroups.has(b.params.groupIndex) && !HAIR.test(nameOf(b.params, boneNames)));
    this.sleeves = dyn.filter((b) => SLEEVE.test(nameOf(b.params, boneNames)));
    this.kinematic = physics.bodies.filter((b) => b.params.type === 0);
    const sl = new Set(this.sleeves);
    this.otherCloth = this.cloth.filter((b) => !sl.has(b));
    const cl = new Set(this.cloth);
    this.hair = dyn.filter((b) => !cl.has(b));
    this.air = [0, 0, 0]; // 目前套用的空氣阻力加速度（世界座標，給袖子的量）
  }

  /**
   * 空氣阻力：身體以速度 v（世界單位 / 秒）移動時，布料和頭髮受到反方向的「風」。
   * 物理裡袖子是跟著身體平移的（拖動時才不會卡到手），沒有這個就完全不會飄；
   * 用額外的加速度（疊在重力上）模擬：袖子全額、其他衣物 0.6、頭髮 0.35（頭髮本身已有慣性）。
   */
  setWind(vx, vy, vz) {
    const g = 98 * this.gravity * this.clothK;
    const a = [-vx * AIR_K, -vy * AIR_K, -vz * AIR_K];
    // 水平最多到布料重力的 AIR_MAX 倍；往下掉時往上托的力可以更大（AIR_UP 倍，超過重力 → 袖子明顯往上飄起）
    const h = Math.hypot(a[0], a[2]);
    if (h > g * AIR_MAX) { a[0] *= g * AIR_MAX / h; a[2] *= g * AIR_MAX / h; }
    a[1] = Math.max(-g * AIR_MAX, Math.min(g * AIR_UP, a[1]));
    const m = Math.hypot(a[0], a[1], a[2]);
    const d = Math.abs(a[0] - this.air[0]) + Math.abs(a[1] - this.air[1]) + Math.abs(a[2] - this.air[2]);
    if (d < g * 0.02 && (m > 0 || !this.air.some((x) => x))) return;
    this.air = m < g * 0.01 ? [0, 0, 0] : a;
    this.applyGravity();
  }

  set(o) {
    if (o.gravity !== undefined) this.gravity = o.gravity;
    if (o.clothK !== undefined) this.clothK = o.clothK;
    if (o.sleeveFollow !== undefined) this.sleeveFollow = o.sleeveFollow;
    this.applyGravity();
  }

  applyGravity() {
    const A = globalThis.Ammo;
    const g = -98 * this.gravity;
    const v = new A.btVector3(0, g, 0);
    this.physics.world.setGravity(v); // 會把所有剛體的重力設成世界重力
    const [ax, ay, az] = this.air;
    const set = (list, gy, k, minDown = 0) => {
      if (!list.length) return;
      // minDown：往上的風最多抵銷到只剩這個比例的重力（頭髮不會在下落時變得沒重量、整個翻到頭上）
      v.setValue(ax * k, Math.min(gy + ay * k, gy * minDown), az * k);
      for (const b of list) b.body.setGravity(v);
    };
    const windy = ax || ay || az;
    if (this.clothK !== 1 || windy) {
      set(this.sleeves, g * this.clothK, 1);
      set(this.otherCloth, g * this.clothK, AIR_CLOTH);
    }
    if (windy) set(this.hair, g, AIR_HAIR, HAIR_MIN_G);
    A.destroy(v);
    this.physics.gravity.set(0, g, 0);
  }

  /** 每一步模擬前呼叫：world = 模型目前的世界座標（x, y, z） */
  follow(x, y, z) {
    const l = this.last;
    this.last = [x, y, z];
    if (!l || !this.sleeveFollow || !this.sleeves.length) return;
    const dx = x - l[0], dy = y - l[1], dz = z - l[2];
    if (Math.abs(dx) + Math.abs(dy) + Math.abs(dz) < 1e-6) return;
    // 位移太大（例如換場景、重設）就不搬，交給 reset 處理
    if (Math.abs(dx) + Math.abs(dy) + Math.abs(dz) > 50) return;
    // 跟著身體的骨骼碰撞體也一起搬：Bullet 會用「上一個位置 → 新位置」算出運動學剛體的速度，
    // 不先搬的話拖曳的位移會變成很大的速度，經由關節再把袖子推一次（等於被拖兩倍遠）
    shift(this.kinematic, dx, dy, dz);
    shift(this.sleeves, dx, dy, dz);
    // 其他衣物（裙擺、披風）跟著 70%：仍會輕輕甩動，但不會大力撞開袖子
    shift(this.otherCloth, dx * CLOTH_FOLLOW, dy * CLOTH_FOLLOW, dz * CLOTH_FOLLOW);
  }

  forget() { this.last = null; }
}

/**
 * 卡住抽動的防護：有些剛體一直深深卡在另一個碰撞體裡（例如手垂在身側時前臂的碰撞體插進內裙、
 * 手臂上的小飾品塞在袖子的碰撞體裡），關節想把它拉回原位、碰撞又把它推出去，每一格來回彈，
 * 看起來就是飾品、裙擺不停抽動。物理引擎解不開，加多迭代次數也沒用。
 * 這裡每隔幾步檢查一次接觸：同一對剛體約 0.6 秒都深深重疊（超過較小那個的 GUARD_DEPTH 倍大小），
 * 就讓這一對不再互相碰撞（其他碰撞照舊）。
 * 另外也直接看症狀：剛體的骨骼幾乎每一步都在來回反向（抽動；正常甩動不會這樣）持續約 1 秒，
 * 而且正碰著別的剛體（一下碰到、一下彈開，不會一直深深重疊，上面的規則抓不到）：小飾品碰到什麼都處理，
 * 衣物只處理和其他衣物互碰的（衣物貼著身體的碰撞保留）。
 * 袖子和手臂的碰撞不動（袖子靠它撐開）。
 * 卡住的一方是小飾品（不是頭髮）時，不是放開碰撞，而是讓它直接跟著骨骼、不再算物理也不碰撞任何東西：
 * 飾品原本是靠袖子之類的碰撞體撐在手臂上，單純放開碰撞它會整個翻過去垂下來。
 * Bullet 只能用 16 個群組位元過濾，沒有「單獨一對」的開關：把其中一個剛體搬到沒用到的群組，
 * 原本會和它碰撞的剛體一起加上新群組位元，只有卡住的那一方不加。沒有空的群組時，只在其中一方的群組
 * 沒有身體碰撞體（純衣物 / 飾品）時讓另一方整組不碰；否則不處理。
 */
const GUARD_DEPTH = 0.2;
const GUARD_EVERY = 3; // 幾步檢查一次
const GUARD_HITS = 12; // 累計幾次檢查卡住（約 0.6 秒；沒卡住的時候每次扣 0.5）
// 身體的碰撞體：跟著標準骨骼（上半身、腳、手臂、頭…）的運動學剛體；跟著裙子之類骨骼的運動學剛體算衣物
const BODY_BONE = /^(上半身|下半身|首|頭|[左右]?(肩|腕|ひじ|手首|手|足|ひざ|足首|つま先)|センター|グルーブ|腰|胸|upper ?body|lower ?body|neck|head|chest|spine|hips?|pelvis|(left|right)? ?(shoulder|arm|elbow|wrist|hand|leg|knee|ankle|foot|toe))/i;
const SMALL = 0.013; // 小飾品：碰撞體大小不到身高的 1.3%
const CHATTER = 0.3; // 逐步反向的頻率（0～1）超過這個值算抽動
const CHATTER_CHECKS = 20; // 連續幾次檢查都在抽動（約 1 秒）

function bodySize(p) {
  if (p.shapeType === 1) return Math.max(p.width, p.height, p.depth); // 方塊：半邊長
  return p.width; // 球、膠囊：半徑
}

export class PenetrationGuard {
  constructor(physics) {
    this.physics = physics;
    this.bodies = physics.bodies;
    const A = globalThis.Ammo;
    this.byPtr = new Map(this.bodies.map((b, i) => [A.getPointer(b.body), i]));
    this.group = this.bodies.map((b) => 1 << b.params.groupIndex);
    this.mask = this.bodies.map((b) => b.params.groupTarget & 0xffff);
    let used = 0;
    for (const g of this.group) used |= g;
    this.free = [];
    for (let i = 0; i < 16; i++) if (!(used & (1 << i))) this.free.push(1 << i);
    this.hits = new Map();
    this.offends = new Map(); // 每個剛體累計卡住幾次：常常卡住的那一方搬到新群組
    this.n = 0;
    this.ignored = [];
    // 抽動偵測：每個有骨骼的物理剛體記錄上一步的骨骼旋轉、旋轉變化、反向頻率
    this.dyn = this.bodies.map((b, i) => (b.params.type !== 0 && b.bone && b.params.groupTarget ? i : -1)).filter((i) => i >= 0);
    const n = this.dyn.length;
    this.pq = new Float32Array(n * 4);
    this.pd = new Float32Array(n * 3);
    this.rev = new Float32Array(n);
    this.chat = new Uint16Array(n);
    this.primed = false;
    // 身高（所有剛體的高低差）：判斷小飾品用
    let lo = Infinity, hi = -Infinity;
    for (const b of this.bodies) {
      const y = b.body.getCenterOfMassTransform().getOrigin().y();
      lo = Math.min(lo, y); hi = Math.max(hi, y);
    }
    this.small = Math.max(0, hi - lo) * SMALL;
    this.frozen = [];
    this.trinket = this.dyn.map((i) => this.isTrinket(i));
  }

  /** 小飾品（不是頭髮、不是身體的碰撞體） */
  isTrinket(k) {
    const b = this.bodies[k], p = b.params;
    return p.type !== 0 && bodySize(p) < this.small && !HAIR.test(p.name + ' ' + (b.bone ? b.bone.name : ''));
  }

  /** 讓剛體 k 直接跟著骨骼（變成和身體碰撞體一樣的運動學剛體），並且不再碰撞任何東西 */
  freeze(k) {
    const A = globalThis.Ammo, b = this.bodies[k], body = b.body, w = this.physics.world;
    w.removeRigidBody(body);
    const zero = new A.btVector3(0, 0, 0);
    body.setLinearVelocity(zero);
    body.setAngularVelocity(zero);
    body.setMassProps(0, zero);
    body.updateInertiaTensor();
    A.destroy(zero);
    body.setCollisionFlags(body.getCollisionFlags() | 2);
    body.setActivationState(4);
    b.params = { ...b.params, type: 0 }; // MMDPhysics 對 type 0 每一步依骨骼擺放、不回寫骨骼
    this.mask[k] = 0;
    w.addRigidBody(body, this.group[k], 0);
    b.reset();
    this.frozen.push(b.params.name);
    this.ignored.push([b.params.name, '*']);
  }

  /** 每一步：更新各剛體骨骼的逐步反向頻率 */
  trackChatter() {
    const P = this.pq, D = this.pd, R = this.rev;
    for (let k = 0; k < this.dyn.length; k++) {
      const q = this.bodies[this.dyn[k]].bone.quaternion, o = k * 4, o3 = k * 3;
      if (this.primed) {
        const pw = P[o + 3], px = -P[o], py = -P[o + 1], pz = -P[o + 2];
        let x = pw * q.x + px * q.w + py * q.z - pz * q.y;
        let y = pw * q.y - px * q.z + py * q.w + pz * q.x;
        let z = pw * q.z + px * q.y - py * q.x + pz * q.w;
        if (pw * q.w - px * q.x - py * q.y - pz * q.z < 0) { x = -x; y = -y; z = -z; }
        const m = Math.hypot(x, y, z), pm = Math.hypot(D[o3], D[o3 + 1], D[o3 + 2]);
        // 和上一步的變化方向相反，而且都超過約 0.3°
        const r = m > 0.0026 && pm > 0.0026 && x * D[o3] + y * D[o3 + 1] + z * D[o3 + 2] < -0.3 * m * pm;
        R[k] = R[k] * 0.9 + (r ? 0.1 : 0);
        D[o3] = x; D[o3 + 1] = y; D[o3 + 2] = z;
      }
      P[o] = q.x; P[o + 1] = q.y; P[o + 2] = q.z; P[o + 3] = q.w;
    }
    this.primed = true;
  }

  /** 重置物理後：抽動偵測重新開始 */
  forget() { this.primed = false; this.rev.fill(0); this.chat.fill(0); this.pd.fill(0); }

  isBody(k) {
    const b = this.bodies[k];
    return b.params.type === 0 && (BODY_BONE.test(b.bone ? b.bone.name : '') || BODY_BONE.test(b.params.name));
  }

  /** 袖子和手臂的碰撞要保留（袖子靠它撐開，見 patchRigidBodies） */
  protectedPair(i, j) {
    const a = this.bodies[i], b = this.bodies[j];
    const arm = (x) => x.params.type === 0 && /腕|ひじ|手首|肩|arm|elbow|wrist/i.test(x.params.name);
    const sleeve = (x) => x.params.type !== 0 && SLEEVE.test(x.params.name + ' ' + (x.bone ? x.bone.name : ''));
    return (arm(a) && sleeve(b)) || (arm(b) && sleeve(a));
  }

  collides(i, j) { return !!(this.group[i] & this.mask[j]) && !!(this.group[j] & this.mask[i]); }

  /** 每一步模擬之後呼叫 */
  check() {
    this.trackChatter();
    if (++this.n % GUARD_EVERY) return;
    // 抽動中的剛體（剛體索引 → true）
    const chatter = new Set();
    for (let k = 0; k < this.dyn.length; k++) {
      if (this.bodies[this.dyn[k]].params.type === 0) continue; // 已經固定
      if (this.rev[k] > CHATTER) { if (++this.chat[k] >= CHATTER_CHECKS) chatter.add(this.dyn[k]); } else this.chat[k] = 0;
    }
    const A = globalThis.Ammo;
    const d = this.physics.world.getDispatcher();
    const seen = new Set();
    const due = [];
    const touching = [];
    const handled = new Set();
    for (let k = 0, n = d.getNumManifolds(); k < n; k++) {
      const m = d.getManifoldByIndexInternal(k);
      const c = m.getNumContacts();
      if (!c) continue;
      const i = this.byPtr.get(A.getPointer(m.getBody0()));
      const j = this.byPtr.get(A.getPointer(m.getBody1()));
      if (i === undefined || j === undefined) continue;
      const pi = this.bodies[i].params, pj = this.bodies[j].params;
      if (pi.type === 0 && pj.type === 0) continue;
      if (this.protectedPair(i, j)) continue;
      let depth = 0;
      for (let q = 0; q < c; q++) depth = Math.max(depth, -m.getContactPoint(q).getDistance());
      // 抽動中：小飾品碰到任何東西都處理（固定在骨骼上）；衣物只處理和衣物互碰的（例如裙片夾在兩片裙子之間來回彈），
      // 衣物貼著身體的碰撞不動
      const ci = chatter.has(i) && (this.trinket[this.dyn.indexOf(i)] || !this.isBody(j));
      const cj = chatter.has(j) && (this.trinket[this.dyn.indexOf(j)] || !this.isBody(i));
      if (depth > 0 && (ci || cj)) {
        due.push([Math.min(i, j), Math.max(i, j)]);
        handled.add(ci ? i : j);
        continue;
      }
      // 也被壓進去一些（不只是貼著）的：和卡住的那一對同群組時一起放開
      if (depth > GUARD_DEPTH * 0.5 * Math.min(bodySize(pi), bodySize(pj))) touching.push([i, j]);
      if (depth < GUARD_DEPTH * Math.min(bodySize(pi), bodySize(pj))) continue;
      const key = i < j ? i * 65536 + j : j * 65536 + i;
      seen.add(key);
      const h = (this.hits.get(key) || 0) + 1;
      this.hits.set(key, h);
      if (h >= GUARD_HITS) due.push([Math.min(i, j), Math.max(i, j)]);
    }
    // 沒卡住的那幾次慢慢扣回去（不是馬上歸零）：一下卡住、一下彈開的抽動也抓得到
    for (const [key, h] of this.hits) if (!seen.has(key)) { if (h <= 0.5) this.hits.delete(key); else this.hits.set(key, h - 0.5); }
    if (due.length) this.separate(due, touching);
    // 處理過的重新觀察；抽動中但這一刻沒碰到東西的，下次檢查再試
    for (const i of handled) this.chat[this.dyn.indexOf(i)] = 0;
  }

  separate(pairs, touching) {
    // 搬到新群組的一方：累計卡住比較多次的（一個群組位元就能解決它和好幾個剛體的卡住），
    // 一樣多時搬骨骼碰撞體（不會動的那一方），再一樣就搬比較小的（飾品）
    for (const [i, j] of pairs) for (const k of [i, j]) this.offends.set(k, (this.offends.get(k) || 0) + 1);
    const score = (k) => this.offends.get(k) * 1000 + (this.bodies[k].params.type === 0 ? 500 : 0) - Math.min(499, bodySize(this.bodies[k].params) * 100);
    const moved = new Set();
    pairs.sort((a, b) => Math.max(score(b[0]), score(b[1])) - Math.max(score(a[0]), score(a[1])));
    for (const [i, j] of pairs) {
      this.hits.delete(i * 65536 + j);
      if (!this.collides(i, j)) continue;
      // 小飾品：直接跟著骨骼（兩個都是就固定比較小的那個）
      const ti = this.isTrinket(i), tj = this.isTrinket(j);
      if (ti || tj) {
        this.freeze(ti && (!tj || bodySize(this.bodies[i].params) <= bodySize(this.bodies[j].params)) ? i : j);
        continue;
      }
      let u = score(i) >= score(j) ? i : j;
      let o = u === i ? j : i;
      if (!this.isAlone(u) && this.isAlone(o)) [u, o] = [o, u]; // 另一方已經是獨立群組：直接用它
      if (!this.isAlone(u)) {
        if (!this.free.length) {
          // 沒有空的群組了：其中一方所在的群組只有衣物 / 飾品（沒有身體的碰撞體）時，
          // 另一方整個不和那個群組碰撞（例如袖子不再碰手臂上的所有飾品）；否則不處理
          if (this.softGroup(u)) this.drop(u, o, moved);
          else if (this.softGroup(o)) this.drop(o, u, moved);
          continue;
        }
        this.isolate(u, moved);
      }
      // 只要其中一個方向不符合就不會碰撞：o 的遮罩去掉 u 的群組位元
      this.drop(u, o, moved);
      // 和 o 同群組、現在也被 u 壓進去的剛體（例如同一片裙子的其他格；只是貼著的袖子不算）一起放開：不必一格一格慢慢卡住才處理
      const g = this.group[o];
      for (const [a, b] of touching) {
        const other = a === u ? b : b === u ? a : -1;
        if (other >= 0 && this.group[other] === g && this.collides(u, other)) this.drop(u, other, moved);
      }
    }
    for (const k of moved) this.readd(k);
  }

  drop(u, o, moved) {
    this.mask[o] &= ~this.group[u];
    moved.add(o);
    this.ignored.push([this.bodies[u].params.name, this.bodies[o].params.name]);
  }

  softGroup(k) { const g = this.group[k]; return this.bodies.every((b, i) => this.group[i] !== g || b.params.type !== 0); }

  isAlone(k) { const g = this.group[k]; return this.group.every((x, i) => i === k || x !== g); }

  /** 把剛體 k 搬到一個沒用到的群組；原本會和它碰撞的剛體也加上新位元 */
  isolate(k, moved) {
    const bit = this.free.shift();
    const old = this.group[k];
    this.group[k] = bit;
    // 遮罩不變（原本不和同群組碰撞，搬走後也不會，因為它的遮罩沒有舊群組位元）
    for (let i = 0; i < this.bodies.length; i++) {
      if (i !== k && (this.mask[i] & old)) { this.mask[i] |= bit; moved.add(i); }
    }
    moved.add(k);
  }

  readd(k) {
    const w = this.physics.world, body = this.bodies[k].body;
    w.removeRigidBody(body);
    w.addRigidBody(body, this.group[k], this.mask[k]);
  }
}
