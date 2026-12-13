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
