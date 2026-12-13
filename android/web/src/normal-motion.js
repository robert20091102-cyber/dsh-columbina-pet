// 普通角色動作模組：給哥倫比婭以外的角色用（或在設定裡手動選「普通角色」）。
// 依遊戲內一般角色的錄影逐格比對：
// - 待機：重心放在右腳、左膝放鬆微彎（三七步），雙手放鬆垂在身體兩側、手肘微彎，輕輕呼吸。
// - 走路：約 0.54 秒一步（兩步一個週期約 1.08 秒），腳跟著地 → 全腳掌 → 腳尖蹬地，腳一直踩在地上（不浮空）；
//   雙手和同側的腳相反地前後擺：往前約 20°（手肘同時彎起約 25°）、往後約 12°（手臂幾乎伸直）；
//   骨盆跟著腳前後轉一點，上半身反方向轉。
// - 跳躍：先微蹲、雙手往後 → 蹬地時雙手往前上方擺 → 最高點雙膝收起、手在胸前 → 下落時雙腳伸直 →
//   落地深蹲、上半身前傾緩衝，再站起來（全長約 1.25 秒，騰空約 0.45 秒）。
// - 下落（被甩出去）：一腳伸直、一腳膝蓋彎起，雙手往前外側張開保持平衡；落地時蹲低緩衝。
// 角度單位為弧度；「左」是角色的左手。P 的介面見 viewer.js makePoser()。

import { BASE_HANDS } from './stance.js';

const S = (x) => x * x * (3 - 2 * x);
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const wave = (t, hz) => Math.sin(t * Math.PI * 2 * hz);

/** 待機時雙手的位置（spreadArm 的參數，與哥倫比婭共用，見 stance.BASE_HANDS）；實際張開角度用 P.hands（可在設定調整） */
export const NORMAL_HANDS = BASE_HANDS;

/** 走路時兩腳的左右位置（大腿往外轉的角度）：in = 平常（負值往內收），clear = 擺動腳往外繞 */
export const NORMAL_FEET = { in: -0.03, clear: 0.05 };

/** 每一步的時間（秒） */
export const NORMAL_WALK_STEP = 0.54;
/**
 * 散步時視窗的移動速度（相對哥倫比婭慢步的倍數）：步幅約 0.27 身高 / 0.54 秒，
 * 支撐腳在地上不會打滑（見測試：支撐腳腳尖相對身體往後的速度）
 */
export const NORMAL_WALK_SPEED = 2.3;

/**
 * 走路的單腳關鍵格：[相位, 大腿往前, 膝蓋彎, 腳踝往下]；一個週期 = 兩步，這隻腳在相位 0 腳跟著地。
 *   0.00 腳跟著地（腳在前方、膝蓋幾乎伸直、腳尖翹起）
 *   0.10 承重：膝蓋微彎吸收衝擊
 *   0.10–0.45 支撐：身體從腳上方經過，腳往身後移
 *   0.50 另一腳著地；這隻腳腳跟抬起、腳尖蹬地
 *   0.58–0.80 擺動：膝蓋彎到約 50°，小腿收起往前帶
 *   0.85–1.00 小腿往前伸直，準備著地
 */
const NORMAL_WALK_KEYS = [
  [0.00, 0.36, 0.04, -0.12],
  [0.10, 0.30, 0.22, 0.02],
  [0.25, 0.10, 0.10, 0.00],
  [0.40, -0.12, 0.06, -0.04],
  [0.50, -0.24, 0.18, 0.12],
  [0.58, -0.22, 0.45, 0.35],
  [0.66, -0.06, 0.90, 0.30],
  [0.75, 0.18, 0.85, 0.12],
  [0.85, 0.34, 0.40, 0.00],
  [0.93, 0.38, 0.08, -0.10],
];

/** 循環關鍵格內插（Catmull-Rom） */
export function cyclicKeys(K, p) {
  const n = K.length;
  p -= Math.floor(p);
  let i = n - 1;
  while (i > 0 && K[i][0] > p) i--;
  const at = (j) => K[((j % n) + n) % n];
  const t0 = K[i][0], t1 = i + 1 < n ? K[i + 1][0] : 1;
  const u = (p - t0) / (t1 - t0);
  const out = [];
  for (let c = 1; c < K[0].length; c++) {
    const p0 = at(i - 1)[c], p1 = at(i)[c], p2 = at(i + 1)[c], p3 = at(i + 2)[c];
    out.push(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u));
  }
  return out;
}

/** 非循環關鍵格（平滑內插，超出範圍取頭尾）：K = [[t, a, b, ...], ...] */
function keys(K, t) {
  if (t <= K[0][0]) return K[0].slice(1);
  for (let i = 0; i < K.length - 1; i++) {
    if (t < K[i + 1][0]) {
      const u = S((t - K[i][0]) / (K[i + 1][0] - K[i][0]));
      return K[i].slice(1).map((v, c) => v + (K[i + 1][c + 1] - v) * u);
    }
  }
  return K[K.length - 1].slice(1);
}

/**
 * 走路擺手（普通角色與哥倫比婭共用，依一般角色的錄影）：c = cos(相位)，1 = 手在最前面、-1 = 最後面。
 * 往前、往後的角度不同（往前大）；手肘在往前擺時彎起、稍微晚於手臂（像雙擺），往後時伸直。
 * hands：基準的手臂位置（angle, fwd, reach, bend）；
 * amp：{fwd, back, flex, lag（手肘落後的相位，預設 0.06）, inward（往前時往內收的角度，預設 0.04）}。
 */
export function swingArm(P, side, phase, hands, amp) {
  const c = Math.cos(phase * Math.PI * 2);
  const swing = c > 0 ? c * amp.fwd : c * amp.back;
  const late = Math.cos((phase - (amp.lag ?? 0.06)) * Math.PI * 2);
  const flex = amp.flex * S(clamp01((late + 0.2) / 1.2));
  // 往前擺時手稍微往身體中間收（一般走路的手不是正前正後，而是略斜）
  P.spread(side, hands.angle - (amp.inward ?? 0.04) * Math.max(0, c), hands.fwd + swing, hands.reach - flex, hands.bend);
  return { c, swing, late };
}

/** 普通角色走路擺手的幅度 */
export const NORMAL_ARM_SWING = { fwd: 0.35, back: 0.21, flex: 0.1 };

/** 普通角色的待機腿部：三七步（重心在右腳），雙腳踩平在地上 */
export function normalLegs(P, t) {
  const s = Math.sin(t * 0.45) * 0.01; // 重心慢慢晃
  P.restLegs();
  P.rotW('左足', 'x', -0.06); P.rotW('左ひざ', 'x', 0.16); P.rotW('左足首', 'x', -0.04);
  P.rotW('左足', 'z', 0.05 + s); P.rotW('右足', 'z', -0.02 + s);
  P.rotW('左足', 'y', -0.12); P.rotW('右足', 'y', 0.06);
  P.rotW('下半身', 'z', 0.025 - s);
  P.rot('上半身', 0, 0, -0.02);
  P.floor(0);
}

/** 普通角色待機的雙手（加在基準姿勢上，隨呼吸輕輕動） */
export function normalArms(P, t) {
  const b = Math.sin(t * Math.PI * 2 / 3.6);
  const H = P.hands;
  P.spread('左', H.angle + 0.01 * b, H.fwd, H.reach, H.bend);
  P.spread('右', H.angle + 0.01 * b, H.fwd + 0.02, H.reach - 0.01, H.bend);
}

/** 跳躍時間軸（秒）；PetService.kt 的 hopCurve 用同樣的四個時間點（由網頁傳過去） */
export const NORMAL_JUMP = { dur: 1.25, up: 0.14, top: 0.34, fall: 0.42, land: 0.62, height: 0.14 };
export function normalJumpCurve(t) {
  const J = NORMAL_JUMP;
  if (t < J.up) return 0;
  if (t < J.top) return S((t - J.up) / (J.top - J.up));
  if (t < J.fall) return 1;
  if (t < J.land) return 1 - S((t - J.fall) / (J.land - J.fall));
  return 0;
}

// 跳躍的雙手：[時間, 張開角度, 往前角度, 伸直程度]
const JUMP_ARMS = [
  [0.00, NORMAL_HANDS.angle, NORMAL_HANDS.fwd, NORMAL_HANDS.reach],
  [0.12, 0.22, -0.45, 0.96], // 預備：雙手往後
  [0.24, 0.28, 0.75, 0.78], // 蹬地：往前上方擺
  [0.40, 0.30, 0.65, 0.74], // 最高點：手在胸前
  [0.58, 0.48, 0.45, 0.86], // 下落：往前外側張開
  [0.72, 0.24, 0.40, 0.88], // 落地：往前下方
  [1.15, NORMAL_HANDS.angle, NORMAL_HANDS.fwd, NORMAL_HANDS.reach],
];
// 跳躍的腿：[時間, 蹲（0..1）, 收膝（0..1）, 腳尖繃直]
const JUMP_LEGS = [
  [0.00, 0, 0, 0],
  [0.12, 0.45, 0, 0],
  [0.19, 0, 0, 0.45], // 蹬地伸直、腳尖往下
  [0.32, 0, 1, 0.35], // 收膝
  [0.42, 0, 0.9, 0.3],
  [0.56, 0, 0.15, 0.25], // 雙腳往下伸
  [0.62, 0.1, 0, 0.05], // 著地
  [0.74, 0.8, 0, 0], // 深蹲緩衝
  [0.88, 0.62, 0, 0],
  [1.2, 0, 0, 0],
];

function jumpPose(P, t, e) {
  const J = NORMAL_JUMP;
  const w0 = P.w;
  P.w = w0 * e;
  // 動作幅度（設定「跳躍幅度」）：蹲、收膝、手的擺動都跟著放大縮小，高度另外在 P.air 套用
  const a = P.jumpPose;
  const [crouch, tuck, point] = keys(JUMP_LEGS, t).map((x) => x * a);
  const air = clamp01((t - (J.up - 0.03)) / 0.06) * (1 - clamp01((t - (J.land - 0.02)) / 0.05));
  P.legs(crouch);
  // 收膝：兩腳大腿往前、小腿往後折（左腳多收一點，比較自然）
  P.rotW('左足', 'x', -0.6 * tuck); P.rotW('左ひざ', 'x', 1.35 * tuck);
  P.rotW('右足', 'x', -0.45 * tuck); P.rotW('右ひざ', 'x', 1.15 * tuck);
  // 下落時右膝留一點彎
  const fallK = a * clamp01((t - J.fall) / 0.1) * (1 - clamp01((t - J.land) / 0.08));
  P.rotW('右ひざ', 'x', 0.35 * fallK); P.rotW('右足', 'x', -0.1 * fallK);
  for (const side of ['左', '右']) P.rotW(side + '足首', 'x', point);
  P.air(normalJumpCurve(t), J.height);
  // 在地上時腳踩地（蹲下時身體往下）
  if (air < 1) { const w1 = P.w; P.w = w1 * (1 - air); P.floor(0); P.w = w1; }
  // 手：相對待機位置的擺動乘上幅度，再套用使用者調整的張開 / 前後角度
  const B = NORMAL_HANDS, H = P.hands;
  const [ang, fwd, reach] = keys(JUMP_ARMS, t);
  for (const side of ['左', '右']) {
    P.spread(side, H.angle + (ang - B.angle) * a, H.fwd + (fwd - B.fwd) * a, B.reach + (reach - B.reach) * a, B.bend);
  }
  // 上半身：預備、落地時前傾
  P.rot('上半身', 0.25 * crouch + 0.05 * tuck, 0, 0);
  P.rot('頭', -0.2 * crouch, 0, 0);
  P.w = w0;
}

export const NORMAL_STATES = {
  walk(P, t) {
    const ph = t / (NORMAL_WALK_STEP * 2);
    P.restLegs();
    for (const [side, off, sx] of [['左', 0, 1], ['右', 0.5, -1]]) {
      const [th, kn, an] = cyclicKeys(NORMAL_WALK_KEYS, ph + off);
      const p = ph + off - Math.floor(ph + off);
      const swing = p > 0.54 && p < 0.9 ? Math.sin(((p - 0.54) / 0.36) * Math.PI) : 0;
      P.rotW(side + '足', 'x', -th);
      // 兩腳貼近、幾乎踩在同一直線上；擺動腳經過支撐腳時往外繞一點，不會穿過彼此
      P.rotW(side + '足', 'z', sx * (NORMAL_FEET.in + NORMAL_FEET.clear * swing));
      P.rotW(side + 'ひざ', 'x', kn);
      P.rotW(side + '足首', 'x', an);
    }
    // 骨盆跟著前腳轉、上半身反方向；左右輕輕擺
    const c = Math.cos(ph * Math.PI * 2);
    P.rot('下半身', 0, 0.07 * c, 0.02 * Math.sin(ph * Math.PI * 4));
    P.rot('上半身', 0.03, -0.09 * c, 0);
    P.floor(0);
    // 手和同側的腳相反：右腳往前（相位 0.5 著地）時左手在最前面
    swingArm(P, '左', ph - 0.5, P.hands, NORMAL_ARM_SWING);
    swingArm(P, '右', ph, P.hands, NORMAL_ARM_SWING);
    P.morph('にこり', 0.2);
  },
  // 下落 / 被甩出去：一腳伸直、一腳膝蓋彎起，雙手往前外側張開
  fly(P, t) {
    const k = wave(t, 0.9);
    P.restLegs();
    P.rotW('左足', 'x', -0.08); P.rotW('左ひざ', 'x', 0.12);
    P.rotW('右足', 'x', 0.05 - 0.04 * k); P.rotW('右ひざ', 'x', 0.75 + 0.08 * k);
    P.rotW('左足首', 'x', 0.3); P.rotW('右足首', 'x', 0.35);
    for (const side of ['左', '右']) P.spread(side, 0.5 + 0.03 * k, 0.35, 0.86, NORMAL_HANDS.bend);
    P.rot('上半身', -0.04, 0, 0);
    P.rot('頭', 0.05, 0, 0);
    P.morph('お', 0.3);
  },
};

export const NORMAL_ACTIONS = {
  jump: {
    label: '跳躍', icon: '🪽', dur: NORMAL_JUMP.dur, hop: true,
    pose(P, t, e) {
      jumpPose(P, t, e);
      P.morph('にこり', 0.4 * e);
    },
  },
  // 被甩出去後落地：蹲低緩衝、上半身前傾，雙手從張開的樣子往前下方收回，再站起來
  land: {
    label: '落地', dur: 1.0, hidden: true,
    pose(P, t, e) {
      const down = S(clamp01(t / 0.12));
      const up = S(clamp01((t - 0.25) / 0.65));
      const k = 0.5 * down * (1 - up);
      P.w = 1;
      P.legs(k);
      P.floor(0);
      const from = P.fromState === 'fly' ? 1 : 0;
      const open = from * (1 - S(clamp01(t / 0.3)));
      const H = P.hands;
      for (const side of ['左', '右']) {
        P.spread(side, H.angle + 0.34 * open + 0.08 * k, H.fwd + 0.3 * open + 0.5 * k, H.reach - 0.1 * k, H.bend);
      }
      P.rot('上半身', 0.45 * k, 0, 0);
      P.rot('頭', -0.3 * k, 0, 0);
      P.morph('困る', 0.4 * e);
    },
  },
};
