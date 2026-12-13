// 哥倫比婭風格的姿勢工具：以兩節 IK 把手放到指定位置（模型空間），
// 以及參考遊戲內待機的站姿：雙手自然垂在身體兩側、稍微離開身體，手指放鬆微彎。
import * as THREE from 'three';

const _s = new THREE.Vector3();
const _e = new THREE.Vector3();
const _w = new THREE.Vector3();
const _t = new THREE.Vector3();
const _d = new THREE.Vector3();
const _n = new THREE.Vector3();
const _e2 = new THREE.Vector3();
const _a = new THREE.Vector3();
const _b = new THREE.Vector3();
const _pq = new THREE.Quaternion();
const _mq = new THREE.Quaternion();
const _dq = new THREE.Quaternion();
const _iq = new THREE.Quaternion();
const _id = new THREE.Quaternion();

/** 骨骼在模型空間（mesh local）的位置 */
export function localPos(mesh, bone, out) {
  bone.getWorldPosition(out);
  return mesh.worldToLocal(out);
}

/** 讓骨骼的子方向 from 轉到 to（皆為模型空間向量），以 w 混合 */
function rotateBone(mesh, bone, from, to, w) {
  _dq.setFromUnitVectors(_a.copy(from).normalize(), _b.copy(to).normalize());
  // 部分權重：只轉 w 的比例（slerpQuaternions(_id, _dq) 會先把 _dq 覆寫成 _id，以前權重 < 1 時完全不轉、到 1 才一次跳過去）
  if (w < 1) _dq.slerp(_id, 1 - w);
  bone.parent.getWorldQuaternion(_pq);
  mesh.getWorldQuaternion(_mq);
  _pq.premultiply(_mq.invert()); // 父骨骼在模型空間的旋轉
  bone.quaternion.premultiply(_iq.copy(_pq).invert().multiply(_dq).multiply(_pq));
  bone.updateMatrixWorld(true);
}

/**
 * 兩節 IK：把 end（手腕）放到 target，mid（手肘）往 pole 的方向彎。
 * target / pole 為模型空間座標；w 為權重（0..1）。
 */
export function solveLimb(mesh, upper, mid, end, target, pole, w = 1) {
  if (!upper || !mid || !end || w <= 0) return;
  upper.parent.updateWorldMatrix(true, true);
  localPos(mesh, upper, _s);
  localPos(mesh, mid, _e);
  localPos(mesh, end, _w);
  const a = _s.distanceTo(_e);
  const b = _e.distanceTo(_w);
  _t.copy(target);
  _d.subVectors(_t, _s);
  let c = _d.length();
  if (c < 1e-6) return;
  _d.divideScalar(c);
  c = THREE.MathUtils.clamp(c, Math.abs(a - b) + 1e-3, a + b - 1e-3);
  _t.copy(_s).addScaledVector(_d, c);
  const cosA = THREE.MathUtils.clamp((a * a + c * c - b * b) / (2 * a * c), -1, 1);
  const sinA = Math.sqrt(1 - cosA * cosA);
  // 手肘方向：pole 去掉沿 d 的分量
  _n.subVectors(pole, _s);
  _n.addScaledVector(_d, -_n.dot(_d));
  if (_n.lengthSq() < 1e-8) _n.set(0, -1, 0);
  _n.normalize();
  _e2.copy(_s).addScaledVector(_d, cosA * a).addScaledVector(_n, sinA * a);
  rotateBone(mesh, upper, _a.subVectors(_e, _s), _b.subVectors(_e2, _s), w);
  localPos(mesh, mid, _e);
  localPos(mesh, end, _w);
  rotateBone(mesh, mid, _a.subVectors(_w, _e), _b.subVectors(_t, _e), w);
}

/**
 * 量測模型的錨點（模型空間）：脖子、肩膀、身高，用來把「相對身高」的目標換成座標。
 * 需在基準姿勢、mesh.rotation = 0 時呼叫。
 */
export function measure(viewer) {
  const B = viewer.boneByName;
  const mesh = viewer.mesh;
  mesh.updateMatrixWorld(true);
  const neck = B['首'] || B['頭'];
  if (!neck || !B['左腕'] || !B['右腕'] || !B['左手首'] || !B['右手首']) return null;
  const toe = B['左つま先'] || B['左足先EX'] || B['左足首'];
  const sh = localPos(mesh, B['左腕'], new THREE.Vector3());
  const el = localPos(mesh, B['左ひじ'], new THREE.Vector3());
  const wr = localPos(mesh, B['左手首'], new THREE.Vector3());
  const out = {
    H: viewer.modelHeight,
    neck: localPos(mesh, neck, new THREE.Vector3()),
    toeY: toe ? localPos(mesh, toe, new THREE.Vector3()).y : 0,
    shoulder: sh, // 左肩（右肩以 x 鏡像）
    arm: sh.distanceTo(el) + el.distanceTo(wr),
    upper: sh.distanceTo(el),
    fore: el.distanceTo(wr),
  };
  return out;
}

/** 以「相對身高」描述的位置 → 模型空間座標（x：角色左 +；y：相對脖子；z：往前 +） */
export function anchorTarget(anchor, x, y, z, out = new THREE.Vector3()) {
  const { H, neck } = anchor;
  return out.set(neck.x + x * H, neck.y + y * H, neck.z + z * H);
}

const _tg = new THREE.Vector3();
const _pl = new THREE.Vector3();
/** 把一隻手放到相對位置；elbow 為手肘方向（相對身高，左右會自動鏡像） */
export function reach(viewer, side, pos, elbow = [0.32, -0.25, -0.12], w = 1) {
  const a = viewer.anchor;
  if (!a || w <= 0) return;
  const B = viewer.boneByName;
  const p = side === '左' ? '左' : '右';
  const sx = p === '左' ? 1 : -1;
  const upper = B[p + '腕'];
  anchorTarget(a, sx * pos[0], pos[1], pos[2], _tg);
  const s = localPos(viewer.mesh, upper, _pl.set(0, 0, 0));
  _pl.set(s.x + sx * elbow[0] * a.H, s.y + elbow[1] * a.H, s.z + elbow[2] * a.H);
  solveLimb(viewer.mesh, upper, B[p + 'ひじ'], B[p + '手首'], _tg, _pl, w);
}

const _hd = new THREE.Vector3();
const _hw = new THREE.Vector3();
const _hf = new THREE.Vector3();
/** 轉動手腕讓手指朝向 dir（相對方向，左右自動鏡像） */
export function aimHand(viewer, side, dir, w = 1) {
  const B = viewer.boneByName;
  const wrist = B[side + '手首'];
  const finger = B[side + '中指１'] || B[side + '人指１'];
  if (!wrist || !finger || w <= 0) return;
  const sx = side === '左' ? 1 : -1;
  wrist.updateMatrixWorld(true);
  localPos(viewer.mesh, wrist, _hw);
  localPos(viewer.mesh, finger, _hf);
  _hd.set(sx * dir[0], dir[1], dir[2]);
  rotateBone(viewer.mesh, wrist, _hf.sub(_hw), _hd, w);
}

const _sp = new THREE.Vector3();
const _sl = new THREE.Vector3();
/**
 * 手臂往外張開：angle 為手臂離開垂直方向的角度（0 = 垂在身側），fwd 為往前（+）/往後（−）的角度，
 * reachK 為手伸直的程度（<1 手肘微彎），bend 為手肘彎曲的方向（相對：外、下、前）。
 */
export function spreadArm(viewer, side, angle, fwd = 0, reachK = 0.96, bend = [0.3, 0, -1], w = 1) {
  const a = viewer.anchor;
  const B = viewer.boneByName;
  if (!a || !a.shoulder || w <= 0) return;
  const sx = side === '左' ? 1 : -1;
  const upper = B[side + '腕'];
  if (!upper) return;
  const s = localPos(viewer.mesh, upper, _sl);
  const L = a.arm * reachK;
  const c = Math.cos(angle);
  _sp.set(s.x + sx * Math.sin(angle) * Math.cos(fwd) * L, s.y - c * Math.cos(fwd) * L, s.z + Math.sin(fwd) * L);
  _pl.set(s.x + sx * bend[0] * a.H, s.y + bend[1] * a.H, s.z + bend[2] * a.H * 0.3);
  solveLimb(viewer.mesh, upper, B[side + 'ひじ'], B[side + '手首'], _sp, _pl, w);
}

/**
 * 待機基準姿勢的雙手（所有角色共用，依一般角色的錄影與參考圖）：雙手自然下垂在身體兩側、稍微離開身體，
 * 手臂幾乎伸直、手肘微彎（約 14°，朝正後方），前臂不另外扭轉，手指放鬆微彎（curlFingers）。
 * angle：肩→手腕離開垂直的角度；fwd：往前；reach：肩→手腕距離 / 手臂全長；
 * bend：手肘彎曲方向（相對：外、下、前；負 x = 手肘往身體內側收、負 z = 朝後）。
 * 每個模型可在設定調整（viewer.armPose，見 handsFor）。
 */
export const BASE_HANDS = { angle: 0.244, fwd: 0.14, reach: 0.992, bend: [0.05, 0, -1], curl: 1 };
/** 舊名稱 */
export const SIDE_HANDS = BASE_HANDS;
/**
 * 每個模型的手臂與跳躍設定（角度為度；elbowIn：手肘往內收 0–100%；jumpScale：跳躍幅度倍數）。
 * 哥倫比婭預設手肘稍微往內收（手腕以下仍順著前臂，不往外翻）。
 */
export const DEFAULT_ARM = { armAngle: 14, armFwd: 8, armBend: 14, elbowIn: 0, jumpScale: 1 };
export const COLUMBINA_ARM = { ...DEFAULT_ARM, elbowIn: 35 };
const RAD = Math.PI / 180;
/** 手肘彎曲 flexDeg 度時，肩→手腕的距離占手臂全長的比例（依這個模型上臂、前臂的長度） */
export function reachFor(anchor, flexDeg) {
  const u = anchor && anchor.upper ? anchor.upper : 1;
  const f = anchor && anchor.fore ? anchor.fore : 1;
  const c = Math.cos(Math.max(0, flexDeg) * RAD);
  return Math.sqrt(u * u + f * f + 2 * u * f * c) / (u + f);
}
let _hv = null, _hp = null, _ha = null, _hh = BASE_HANDS;
/** 套用這個模型的設定（viewer.armPose）後的基準手部姿勢 */
export function handsFor(viewer) {
  const p = viewer && viewer.armPose;
  if (!p) return BASE_HANDS;
  if (_hv === viewer && _hp === p && _ha === viewer.anchor) return _hh;
  _hv = viewer; _hp = p; _ha = viewer.anchor;
  _hh = {
    ...BASE_HANDS,
    angle: (p.armAngle ?? DEFAULT_ARM.armAngle) * RAD,
    fwd: (p.armFwd ?? DEFAULT_ARM.armFwd) * RAD,
    reach: reachFor(viewer.anchor, p.armBend ?? DEFAULT_ARM.armBend),
    bend: [0.05 - 0.6 * (p.elbowIn ?? 0) / 100, 0, -1],
  };
  return _hh;
}
export function sideHands(viewer, w = 1) {
  const h = handsFor(viewer);
  for (const side of ['右', '左']) spreadArm(viewer, side, h.angle, h.fwd, h.reach, h.bend, w);
  curlFingers(viewer, h.curl);
}

const _ta = new THREE.Vector3();
const _tb = new THREE.Vector3();
const _tq = new THREE.Quaternion();
/** 前臂扭轉（手捩）：正值讓掌心轉向前方（左右自動鏡像） */
export function twistForearm(viewer, side, angle, w = 1) {
  const B = viewer.boneByName;
  const bone = B[side + '手捩'] || B[side + '手首'];
  const el = B[side + 'ひじ'];
  const wr = B[side + '手首'];
  if (!bone || !el || !wr || !angle || w <= 0) return;
  viewer.mesh.updateMatrixWorld(true);
  localPos(viewer.mesh, el, _ta);
  localPos(viewer.mesh, wr, _tb);
  _tb.sub(_ta).normalize();
  _tq.setFromAxisAngle(_tb, (side === '左' ? 1 : -1) * angle * w);
  bone.parent.getWorldQuaternion(_pq);
  viewer.mesh.getWorldQuaternion(_mq);
  _pq.premultiply(_mq.invert());
  bone.quaternion.premultiply(_iq.copy(_pq).invert().multiply(_tq).multiply(_pq));
  bone.updateMatrixWorld(true);
}

const _cq = new THREE.Quaternion();
const _zx = new THREE.Vector3(0, 0, 1);
const _yx = new THREE.Vector3(0, 1, 0);
/**
 * 放鬆的手指（參考遊戲錄影與一般人手自然下垂的樣子）：
 * - 每根手指由根部往指尖微彎（第二節最彎），食指最直、越往小指越彎；
 * - 手指稍微呈扇形散開（食指往拇指側、小指往外），不會四指併成一片；
 * - 拇指放鬆地靠在食指旁、稍微往掌心收。
 * MMD 標準骨骼的初始姿勢手指沿 ±X、掌心朝下：彎曲繞本地 Z 軸（左手負、右手正），
 * 散開繞本地 Y 軸。k = 整體彎曲程度（1 = 放鬆），spread = 散開程度。
 */
export const RELAXED_FINGERS = {
  curl: { 人指: [0.22, 0.38, 0.22], 中指: [0.28, 0.46, 0.26], 薬指: [0.33, 0.52, 0.3], 小指: [0.4, 0.56, 0.32] },
  fan: { 人指: 0.07, 中指: 0.015, 薬指: -0.04, 小指: -0.1 },
  thumb: { bend: [0.1, 0.2, 0.3], toward: 0.22 },
};
export function curlFingers(viewer, k = 1, spread = 1) {
  const B = viewer.boneByName;
  const F = RELAXED_FINGERS;
  for (const side of ['左', '右']) {
    const sign = side === '左' ? -1 : 1;
    for (const [f, angles] of Object.entries(F.curl)) {
      angles.forEach((a, i) => {
        // 骨骼名稱通常是全形數字（左人指１），也有模型用半形
        const b = B[side + f + '１２３'[i]] || B[side + f + (i + 1)];
        if (!b) return;
        if (i === 0 && spread) b.quaternion.multiply(_cq.setFromAxisAngle(_yx, sign * F.fan[f] * spread));
        b.quaternion.multiply(_cq.setFromAxisAngle(_zx, sign * a * k));
      });
    }
    ['０', '１', '２'].forEach((d, i) => {
      const t = B[side + '親指' + d] || B[side + '親指' + i];
      if (!t) return;
      if (i === 1 && spread) t.quaternion.multiply(_cq.setFromAxisAngle(_yx, sign * F.thumb.toward * spread));
      t.quaternion.multiply(_cq.setFromAxisAngle(_zx, sign * F.thumb.bend[i] * k));
    });
  }
}
