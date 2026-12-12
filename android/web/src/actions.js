// 內建程序動作：只依賴 MMD 標準骨骼 / 表情名稱，任何 PMX 模型都能用。
// 大動作（手勢）改用 VMD 動作庫（motions.js），這裡只留下頭部的小動作。
// 角度單位為弧度；「左」是角色的左手（畫面右側，+X）。
// rotW 以模型空間的軸旋轉：手臂側舉 = 繞 Z（左 +、右 −），往前抬 = 繞 X 負方向。

const S = (x) => x * x * (3 - 2 * x); // smoothstep
const wave = (t, hz) => Math.sin(t * Math.PI * 2 * hz);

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
  // ------- 以下由狀態觸發，不出現在選單
  land: {
    label: '落地', dur: 0.7, hidden: true,
    pose(P, t, e) {
      const s = Math.sin(Math.min(1, t / 0.6) * Math.PI);
      P.center(-0.05 * s); P.legs(0.6 * s);
      P.rot('上半身', 0.2 * s, 0, 0);
      P.morph('困る', e); P.morph('ウィンク', 0.6 * e);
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

/** 持續狀態：被拿起、被丟出去、走路、睡覺 */
export const STATES = {
  held(P, t) {
    const k = wave(t, 1.6);
    P.rotW('左腕', 'z', 0.14 + 0.08 * k); P.rotW('右腕', 'z', -(0.14 - 0.08 * k));
    P.rotW('左足', 'x', -0.35 * k); P.rotW('右足', 'x', 0.35 * k);
    P.rotW('左ひざ', 'x', 0.4); P.rotW('右ひざ', 'x', 0.4);
    P.rot('頭', -0.1, 0, 0.08 * k);
    P.morph('びっくり', 1); P.morph('お', 0.5);
  },
  fly(P, t) {
    const k = wave(t, 3);
    P.rotW('左腕', 'z', 1.9 + 0.2 * k); P.rotW('右腕', 'z', -(1.9 - 0.2 * k));
    P.rotW('左足', 'x', -0.4 * k); P.rotW('右足', 'x', 0.4 * k);
    P.morph('びっくり', 1); P.morph('あ', 0.8);
  },
  walk(P, t) {
    const k = wave(t, 1.7);
    P.rotW('左足', 'x', -0.42 * k); P.rotW('右足', 'x', 0.42 * k);
    P.rotW('左ひざ', 'x', 0.5 * Math.max(0, k)); P.rotW('右ひざ', 'x', 0.5 * Math.max(0, -k));
    P.rotW('左足首', 'x', -0.15 * k); P.rotW('右足首', 'x', 0.15 * k);
    P.rotW('左腕', 'x', 0.3 * k); P.rotW('右腕', 'x', -0.3 * k);
    P.center(0.012 * Math.abs(k));
    P.rot('上半身', 0.05, 0.06 * k, 0);
    P.morph('にこり', 0.5);
  },
  sleep(P, t) {
    const b = wave(t, 0.2);
    P.rot('頭', 0.38, 0, 0.18);
    P.rot('首', 0.12, 0, 0.05);
    P.rot('上半身', 0.12 + 0.02 * b, 0, 0);
    P.rotW('左腕', 'x', -0.2); P.rotW('右腕', 'x', -0.2);
    P.legs(0.1);
    P.morph('まばたき', 1); P.morph('ω', 0.3);
  },
};
