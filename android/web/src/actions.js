// 內建程序動作：只依賴 MMD 標準骨骼 / 表情名稱，任何 PMX 模型都能用。
// 大動作（手勢）改用 VMD 動作庫（motions.js），這裡只留下頭部的小動作。
// 角度單位為弧度；「左」是角色的左手（畫面右側，+X）。
// rotW 以模型空間的軸旋轉：手臂側舉 = 繞 Z（左 +、右 −），往前抬 = 繞 X 負方向。

import { SIDE_HANDS } from './stance.js';
import { swingArm } from './normal-motion.js';

const S = (x) => x * x * (3 - 2 * x); // smoothstep
const wave = (t, hz) => Math.sin(t * Math.PI * 2 * hz);

/**
 * 雙臂往兩側張開（angle：在待機角度之外再多張開的角度，fwd：往前 + / 往後 −），
 * 手肘、手腕的形狀與待機相同（見 stance.SIDE_HANDS），手指順著前臂往外。
 */
function armsOpen(P, angle, fwd = 0) {
  if (P.w <= 0.001 || (angle <= 0.001 && Math.abs(fwd) <= 0.001)) return;
  const a = SIDE_HANDS.angle + Math.max(0, angle);
  // 張開角度很小時權重也跟著變小：從待機的手勢平順接過來，不會在門檻上一下子切換
  const w0 = P.w;
  P.w = w0 * Math.min(1, (Math.max(0, angle) + Math.abs(fwd)) / 0.06);
  for (const side of ['左', '右']) {
    P.spread(side, a, SIDE_HANDS.fwd + fwd, SIDE_HANDS.reach);
    P.aim(side, [Math.sin(a + 0.1), -Math.cos(a + 0.1), 0.1]);
  }
  P.w = w0;
}

/** 跳躍的時間軸（秒）與高度曲線（0..1）；PetService.kt 的 hopCurve 必須與此相同 */
export const JUMP = { dur: 2.05, up: 0.1, top: 0.7, fall: 0.9, land: 1.65, height: 0.12 };
export function jumpCurve(t) {
  const J = JUMP;
  if (t < J.up) return 0;
  if (t < J.top) return S((t - J.up) / (J.top - J.up));
  if (t < J.fall) return 1;
  if (t < J.land) return 1 - S((t - J.fall) / (J.land - J.fall));
  return 0;
}

function jumpPose(P, t, e) {
  const J = JUMP;
  const w0 = P.w;
  const k = (a, b) => S(Math.min(1, Math.max(0, (t - a) / (b - a))));
  const air = k(J.up - 0.06, J.up + 0.12) * (1 - k(J.land - 0.06, J.land + 0.04));
  // 起跳前一點點的預備（膝蓋微彎），落地後的緩衝
  const prep = Math.sin(Math.min(1, t / J.up) * Math.PI) * 0.18;
  const lt = (t - J.land) / (J.dur - J.land);
  const give = lt > 0 ? Math.sin(Math.min(1, lt * 1.4) * Math.PI) * 0.22 : 0;
  P.w = w0 * e;
  P.legs(prep + give);
  P.air(jumpCurve(t));
  // 起跳、落地時腳尖碰到地面 → 漣漪
  if (t >= J.up && P.once('up')) P.ripple(1);
  if (t >= J.land && P.once('land')) P.ripple(1);
  // 空中：腳尖繃直；最高點右膝往上收（大腿往前、小腿往後折，腳尖靠近左膝）
  const tuck = k(J.up + 0.15, J.top + 0.05) * (1 - k(J.fall - 0.05, J.fall + 0.35));
  P.w = w0 * e * air;
  for (const side of ['左', '右']) P.rotW(side + '足首', 'x', 0.45);
  P.rotW('右足', 'x', -0.75 * tuck);
  P.rotW('右ひざ', 'x', 1.45 * tuck);
  P.rotW('右足', 'z', 0.12 * tuck);
  // 下落時左膝微彎、兩腳交錯
  const fallK = k(J.fall + 0.2, J.land - 0.15) * (1 - k(J.land - 0.15, J.land));
  P.rotW('左ひざ', 'x', 0.25 * fallK); P.rotW('左足', 'x', -0.1 * fallK);
  // 手臂：起跳時往後下方，最高點張開約 40°，下落時張得更開（滑翔），落地後放下
  const back = k(J.up - 0.08, J.up + 0.14) * (1 - k(J.up + 0.18, J.top));
  const open = k(J.up + 0.1, J.top + 0.15) * 0.3 + k(J.fall - 0.05, J.fall + 0.35) * 0.12
    - k(J.land - 0.4, J.land + 0.05) * 0.25 - k(J.land, J.dur - 0.05) * 0.17;
  P.w = w0 * e;
  armsOpen(P, Math.max(0, open) + 0.12 * back, -0.35 * back);
  P.rot('上半身', -0.06 * air, 0, 0);
  P.rot('頭', -0.1 * k(J.up, J.top) * (1 - k(J.fall, J.land)), 0, 0);
  P.w = w0;
}

/** 名稱 → {label, icon, dur, loop?, pose(P, t, e)}；e 為 0..1 的淡入淡出權重 */
export const ACTIONS = {
  tilt: {
    label: '歪頭', icon: '❓', dur: 2.4,
    pose(P, t, e) {
      P.rot('頭', 0.05 * e, 0.1 * e, 0.32 * e);
      P.rot('首', 0, 0, 0.12 * e);
      P.rot('上半身', 0, 0, 0.06 * e);
      P.morph('困る', 0.6 * e); P.morph('ω', 0.6 * e);
    },
  },
  // 跳躍（參考遊戲內）：不蹲低、輕輕往上飄起，雙腳併攏腳尖繃直；最高點雙手往兩側張開（掌心朝下），
  // 右膝往上收；下落時雙腳伸直併攏、雙手張得更開像在滑翔，最後踮著腳尖輕輕落地。
  jump: {
    label: '跳躍', icon: '🪽', dur: JUMP.dur, hop: true,
    pose(P, t, e) {
      jumpPose(P, t, e);
      P.morph('にこり', 0.5 * e); P.morph('ω', 0.2 * e);
    },
  },
  // ------- 以下由狀態觸發，不出現在選單
  // 被丟出去後落地：和跳躍的落地一樣，踮腳輕輕著地、膝蓋微彎緩衝，張開的雙手慢慢放下
  land: {
    label: '落地', dur: 0.9, hidden: true,
    pose(P, t, e) {
      if (P.once('ripple')) P.ripple(1);
      const k = Math.min(1, t / 0.8);
      const give = Math.sin(k * Math.PI) * (1 - k * 0.5);
      P.legs(0.22 * give); P.center(-0.012 * give);
      // 手從下落時「目前」張開的程度開始慢慢放下（下落很短、手還沒全開時也連貫）
      const from = P.fromState === 'fly' && P.from != null ? P.from : P.fromState ? 0 : 1;
      const open = from * (1 - S(Math.min(1, t / 0.75)));
      P.w = S(Math.min(1, t / 0.2)); // 前 0.2 秒從下落時（還在淡出）的手勢接過來
      armsOpen(P, 0.4 * open, -0.05 * open);
      P.w = 1;
      P.rot('上半身', 0.05 * give, 0, 0);
      P.morph('困る', 0.5 * e); P.morph('ω', 0.4 * e);
    },
  },
  pat: {
    label: '摸頭', dur: 2.2, hidden: true,
    pose(P, t, e) {
      P.rot('頭', 0.12 * e, 0, 0.08 * wave(t, 1.2) * e);
      P.rot('上半身', 0, 0, 0.03 * wave(t, 1.2) * e);
      P.morph('なごみ', e); P.morph('にこり', e); P.morph('ω', 0.7 * e);
    },
  },
  wake: {
    label: '醒來', dur: 2.6, hidden: true,
    pose(P, t, e) {
      P.rot('頭', 0.1 * e, 0, 0.1 * e);
      P.morph('まばたき', 0.7 * e); P.morph('あ', 0.6 * Math.max(0, wave(t, 0.5)) * e);
    },
  },
};

export const MENU_ACTIONS = Object.entries(ACTIONS).filter(([, a]) => !a.hidden).map(([k, a]) => ({ key: k, label: a.label, icon: a.icon }));

/**
 * 哥倫比婭的待機腿部姿勢（參考遊戲內）：雙腳伸直、約與腰同寬，兩腳都踮著腳尖（腳跟抬起）。
 * lift 為踮腳後身體要抬高的量（身高比例）。
 */
export function legStance(P, t, lift = 0) {
  const s = Math.sin(t * 0.7) * 0.012; // 重心輕輕晃動
  // 「少女初始站立」的腿左右不對稱（左腳往外又往前、兩腳腳尖內八），再踮腳就像扭到腳：
  // 先把腿放回中立，再擺出左右對稱的站姿——雙腳伸直約與腰同寬、腳尖朝前稍微往外、踮腳
  P.restLegs();
  for (const side of ['左', '右']) {
    P.rotW(side + '足首', 'x', TIPTOE);
    P.rotW(side + 'ひざ', 'x', 0.03);
  }
  P.rotW('左足', 'z', STANCE_SPREAD + s); P.rotW('右足', 'z', -STANCE_SPREAD + s);
  P.rotW('左足', 'y', -STANCE_TOE_IN); P.rotW('右足', 'y', STANCE_TOE_IN);
  P.rotW('下半身', 'z', -s);
  P.center(lift);
}
/** 站姿：雙腳往外張開的角度、腳尖往內收的角度（中立時腳尖約外八 13°，收成約 7°） */
const STANCE_SPREAD = 0.03;
const STANCE_TOE_IN = 0.25;
/** 踮腳的腳踝角度（弧度） */
export const TIPTOE = 0.5;

/**
 * 走路的單腳關鍵格（參考遊戲內側面錄影逐格比對）：[相位, 大腿往前, 膝蓋彎, 腳踝繃]
 * 一個週期 = 兩步，這隻腳在相位 0 點地。
 *   0.00 兩腳在身體正下方交叉，這隻腳尖點地（漣漪）
 *   0.00–0.25 蹬地後往後抬起：膝蓋彎到約 45°、腳底朝上，浮在身後
 *   0.25–0.50 從身後慢慢往前擺：大腿先往前、膝蓋彎到約 60°，小腿收在身體下方，
 *             另一腳點地時剛好交叉擦過地面
 *   0.50–0.60 往前伸直，腳尖朝前下方
 *   0.60–1.00 前腳：幾乎伸直浮在前方，最後慢慢收回身體正下方準備點地
 */
const WALK_KEYS = [
  [0.00, -0.02, 0.14, 0.55], // 點地
  [0.05, -0.10, 0.45, 0.75], // 蹬地，腳跟抬起
  [0.11, -0.12, 0.70, 0.86], // 往後抬起
  [0.20, -0.08, 0.80, 0.90], // 後腳：膝蓋彎、腳底朝上
  [0.26, -0.03, 0.84, 0.92],
  [0.31, 0.07, 1.00, 0.95], // 開始往前擺：大腿往前、膝蓋彎更多
  [0.36, 0.21, 1.10, 0.96], // 膝蓋往前，小腿收在身體下方
  [0.41, 0.30, 1.02, 0.92],
  [0.46, 0.30, 0.78, 0.86], // 小腿往前放下
  [0.50, 0.21, 0.44, 0.74], // 另一腳點地時兩腳交叉，這隻腳尖擦過地面
  [0.55, 0.25, 0.14, 0.62], // 往前伸
  [0.61, 0.30, 0.07, 0.58], // 前腳：伸直、腳尖朝前下方，浮在空中
  [0.72, 0.30, 0.07, 0.57],
  [0.81, 0.26, 0.09, 0.56],
  [0.90, 0.17, 0.11, 0.55], // 身體往前飄過，前腳慢慢收回
  [0.95, 0.08, 0.12, 0.55],
];
/** 走路時兩步之間身體浮起的高度（身高比例），依遊戲錄影側面估計 */
export const WALK_FLOAT = 0.045;
/**
 * 一步之中身體離地的高度曲線（0..1，u = 這一步的進度，0 = 點地）：
 * 蹬地後很快升起（約 0.3 步到最高），之後慢慢飄落，最後貼著地面滑到下一次點地。
 */
export function walkLift(u) {
  const r = Math.min(1, u / 0.3);
  return (1 - (1 - r) * (1 - r)) * S(Math.min(1, (1 - u) / 0.62));
}
/** 走路時兩腳的左右位置（大腿往外轉的角度）：in = 平常（負值往內收），clear = 擺動腳經過站立腳時往外繞 */
export const WALK_FEET = { in: -0.012, clear: 0.045 };
/** 每一步的時間（秒）：她走得很慢、像在飄，約 1.22 秒一步 */
export const WALK_STEP = 1.22;
function walkKey(p) {
  const K = WALK_KEYS;
  const n = K.length;
  p -= Math.floor(p);
  let i = n - 1;
  while (i > 0 && K[i][0] > p) i--;
  const at = (j) => K[((j % n) + n) % n];
  const t0 = K[i][0], t1 = i + 1 < n ? K[i + 1][0] : 1;
  const u = (p - t0) / (t1 - t0);
  const out = [0, 0, 0];
  for (let c = 1; c <= 3; c++) {
    // Catmull-Rom（循環）
    const p0 = at(i - 1)[c], p1 = at(i)[c], p2 = at(i + 1)[c], p3 = at(i + 2)[c];
    out[c - 1] = 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
  }
  return out;
}

/**
 * 走路時的擺手：以普通角色走路的擺手為範本（swingArm：往前大、往後小，手肘在往前擺時彎起、
 * 稍微晚於手臂像雙擺，往前時手往身體中間收一點），換成哥倫比婭的節奏——兩步擺一個來回（約 2.44 秒，
 * 普通角色約 1.08 秒），幅度依她的遊戲錄影稍微收小（往前約 17°、往後約 10°，比例和普通角色相同）。
 * 雙手的基準維持她待機時垂在兩側的樣子（SIDE_HANDS）；手腕放鬆，手指大致順著前臂、
 * 稍微落後於手臂的擺動（往前擺時指尖還朝後一點，反之亦然）。
 * 相位：右腳往前伸（左腳在身後）時左手在最前面。
 */
export const WALK_ARM = { fwd: 0.3, back: 0.18, flex: 0.07, lag: 0.07, inward: 0.05, follow: 0.75 };
function walkArms(P, ph) {
  const A = WALK_ARM;
  const H = SIDE_HANDS;
  for (const [side, off] of [['左', 0.25], ['右', 0.75]]) {
    const { late } = swingArm(P, side, ph - off, H, A);
    const hand = (late > 0 ? late * A.fwd : late * A.back) * A.follow;
    const ax = H.aim[0], ay = H.aim[1] * Math.cos(hand) + H.aim[2] * Math.sin(hand), az = H.aim[2] * Math.cos(hand) - H.aim[1] * Math.sin(hand);
    P.aim(side, [ax, ay, az]);
  }
}

/** 持續狀態：被拿起、被丟出去、走路、睡覺 */
export const STATES = {
  // 被拿起來：雙手自然垂下，兩腳踮著、交替輕輕晃
  held(P, t) {
    const k = wave(t, 1.1);
    P.rotW('左足', 'x', -0.1 - 0.12 * k); P.rotW('右足', 'x', -0.1 + 0.12 * k);
    P.rotW('左ひざ', 'x', 0.3 + 0.12 * k); P.rotW('右ひざ', 'x', 0.3 - 0.12 * k);
    P.rotW('左足首', 'x', 0.7); P.rotW('右足首', 'x', 0.7);
    armsOpen(P, 0.04 + 0.03 * k, 0);
    P.rot('頭', 0.12, 0, 0.06 * k);
    P.rot('上半身', 0.04, 0, 0);
    P.morph('びっくり', 0.6); P.morph('お', 0.3);
  },
  // 被甩出去 / 掉落：參考遊戲內的下落——雙腳伸直併攏、腳尖繃直（一腳膝蓋微彎），
  // 雙手往兩側張開、掌心朝下，像在滑翔
  fly(P, t) {
    const k = wave(t, 0.9);
    P.rotW('左足首', 'x', 0.5); P.rotW('右足首', 'x', 0.5);
    P.rotW('右足', 'x', -0.12 - 0.04 * k); P.rotW('右ひざ', 'x', 0.3 + 0.08 * k);
    P.rotW('左足', 'z', -0.03); P.rotW('右足', 'z', 0.05);
    armsOpen(P, 0.4 + 0.04 * k, -0.05);
    P.rot('上半身', -0.06, 0, 0);
    P.rot('頭', -0.08, 0, 0);
    P.morph('お', 0.3);
  },
  // 飄浮（鍵盤彈出時往上飄）：腳尖繃直、雙腳併攏一腳微彎，雙手稍微張開，身體輕輕起伏
  float(P, t) {
    const k = wave(t, 0.8);
    P.rotW('左足首', 'x', 0.45); P.rotW('右足首', 'x', 0.45);
    P.rotW('右足', 'x', -0.1); P.rotW('右ひざ', 'x', 0.35 + 0.06 * k);
    armsOpen(P, 0.18 + 0.03 * k, -0.04);
    P.rot('上半身', -0.03, 0, 0);
    P.morph('にこり', 0.3);
  },
  // 走路：參考遊戲內逐格分析——約 1.22 秒一步（很慢、像在飄），永遠踮著腳尖，
  // 雙腳落在同一直線上（模特兒步），上半身挺直幾乎不晃，雙手垂在兩側、和腳相反地輕輕前後擺（walkArms）
  walk(P, t) {
    const ph = t / (WALK_STEP * 2);
    // 待機站姿（VMD）的兩腳一前一後、右膝微彎：走路時先把腿放回中立，左右兩步才會一樣大
    P.restLegs();
    for (const [side, off, sx] of [['左', 0, 1], ['右', 0.5, -1]]) {
      const [th, kn, an] = walkKey(ph + off);
      const p = ph + off - Math.floor(ph + off);
      const swing = p > 0.26 && p < 0.54 ? Math.sin(((p - 0.26) / 0.28) * Math.PI) : 0;
      P.rotW(side + '足', 'x', -th);
      // 兩腳貼近、幾乎落在同一直線上（腿放回中立後兩腳稍微往內收），
      // 擺動腳往外繞一點經過站立腳，不會交疊穿過彼此
      P.rotW(side + '足', 'z', sx * (WALK_FEET.in + WALK_FEET.clear * swing));
      P.rotW(side + '足', 'y', sx * 0.06 * swing);
      P.rotW(side + 'ひざ', 'x', kn);
      P.rotW(side + '足首', 'x', an);
    }
    // 她受到的引力較弱：只有每一步兩腳交叉點地的瞬間碰到地面（地上出現漣漪），
    // 蹬一下就浮起來、慢慢飄落到下一次點地；頭髮、裙擺的物理會跟著起伏
    const u = ph * 2 - Math.floor(ph * 2);
    P.floor((P.float ?? 1) * WALK_FLOAT * walkLift(u));
    const step = Math.floor(ph * 2);
    // 漣漪出現在這一刻真正碰到地面的腳尖（兩腳中最低的那隻：剛從身體下方經過、點地的腳）
    if (P.walkStep !== step) { P.walkStep = step; P.ripple(0.9); }
    P.rot('下半身', 0, 0.05 * Math.sin(ph * Math.PI * 2), 0);
    P.rot('上半身', 0.02, -0.03 * Math.sin(ph * Math.PI * 2), 0);
    walkArms(P, ph);
    P.morph('にこり', 0.3);
  },
  sleep(P, t) {
    const b = wave(t, 0.2);
    P.rot('頭', 0.38, 0, 0.18);
    P.rot('首', 0.12, 0, 0.05);
    P.rot('上半身', 0.1 + 0.02 * b, 0, 0);
    P.morph('まばたき', 1); P.morph('ω', 0.3);
  },
};
