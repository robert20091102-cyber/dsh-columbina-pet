// 內建程序動作：只依賴 MMD 標準骨骼 / 表情名稱，任何 PMX 模型都能用。
// 角度單位為弧度；「左」是角色的左手（畫面右側，+X）。
// rotW 以模型空間的軸旋轉：手臂側舉 = 繞 Z（左 +、右 −），往前抬 = 繞 X 負方向。

const S = (x) => x * x * (3 - 2 * x); // smoothstep
const wave = (t, hz) => Math.sin(t * Math.PI * 2 * hz);

/** 名稱 → {label, icon, dur, loop?, pose(P, t, e)}；e 為 0..1 的淡入淡出權重 */
export const ACTIONS = {
  wave: {
    label: '揮手', icon: '👋', dur: 3.2,
    pose(P, t, e) {
      P.rotW('右腕', 'z', -1.75 * e);
      P.rotW('右ひじ', 'z', -(0.9 + 0.35 * wave(t, 1.6)) * e);
      P.rotW('右手首', 'z', -0.2 * wave(t, 1.6) * e);
      P.rot('頭', 0, -0.12 * e, -0.12 * e);
      P.rot('上半身', 0, 0, 0.05 * e);
      P.morph('にこり', e); P.morph('あ', 0.4 * e);
    },
  },
  nod: {
    label: '點頭', icon: '🙂', dur: 1.8,
    pose(P, t, e) {
      const n = Math.max(0, wave(t, 1.4)) * e;
      P.rot('頭', 0.32 * n, 0, 0);
      P.rot('首', 0.12 * n, 0, 0);
      P.morph('にこり', e);
    },
  },
  tilt: {
    label: '歪頭', icon: '❓', dur: 2.4,
    pose(P, t, e) {
      P.rot('頭', 0.05 * e, 0.1 * e, 0.32 * e);
      P.rot('首', 0, 0, 0.12 * e);
      P.rot('上半身', 0, 0, 0.06 * e);
      P.morph('困る', 0.6 * e); P.morph('ω', 0.6 * e);
    },
  },
  bow: {
    label: '鞠躬', icon: '🙇', dur: 2.6,
    pose(P, t, e) {
      P.rot('上半身', 0.55 * e, 0, 0);
      P.rot('頭', 0.25 * e, 0, 0);
      P.rotW('左腕', 'x', -0.35 * e); P.rotW('右腕', 'x', -0.35 * e);
      P.rotW('左腕', 'z', -0.12 * e); P.rotW('右腕', 'z', 0.12 * e);
      P.morph('なごみ', e);
    },
  },
  jump: {
    label: '跳躍', icon: '⤴', dur: 1.1,
    pose(P, t, e) {
      // 下蹲 → 起跳 → 落地
      const crouch = t < 0.25 ? Math.sin((t / 0.25) * Math.PI) : t > 0.85 ? Math.sin(((t - 0.85) / 0.25) * Math.PI) * 0.6 : 0;
      const air = t >= 0.25 && t <= 0.85 ? Math.sin(((t - 0.25) / 0.6) * Math.PI) : 0;
      P.center(-0.05 * crouch + 0.16 * air);
      P.legs(0.5 * crouch);
      P.rotW('左腕', 'z', 0.9 * air); P.rotW('右腕', 'z', -0.9 * air);
      P.rot('頭', -0.15 * air, 0, 0);
      P.morph('笑い', e); P.morph('あ', 0.6 * air);
    },
  },
  spin: {
    label: '轉圈', icon: '🌀', dur: 1.6,
    pose(P, t, e) {
      const p = Math.min(1, t / 1.3);
      P.yaw(Math.PI * 2 * S(p));
      P.center(0.05 * Math.sin(p * Math.PI));
      P.rotW('左腕', 'z', 0.7 * Math.sin(p * Math.PI)); P.rotW('右腕', 'z', -0.7 * Math.sin(p * Math.PI));
      P.morph('笑い', e);
    },
  },
  stretch: {
    label: '伸懶腰', icon: '🙆', dur: 3.4,
    pose(P, t, e) {
      P.rotW('左腕', 'z', 2.6 * e); P.rotW('右腕', 'z', -2.6 * e);
      P.rotW('左ひじ', 'z', 0.25 * e); P.rotW('右ひじ', 'z', -0.25 * e);
      P.rot('上半身', -0.14 * e, 0, 0.04 * wave(t, 0.5) * e);
      P.rot('頭', -0.28 * e, 0, 0);
      P.center(0.012 * e);
      P.morph('まばたき', e); P.morph('あ', 0.8 * e);
    },
  },
  shy: {
    label: '害羞', icon: '😳', dur: 3,
    pose(P, t, e) {
      P.rot('頭', 0.25 * e, -0.3 * e, -0.08 * e);
      P.rot('上半身', 0.08 * e, -0.15 * e, 0.03 * wave(t, 0.8) * e);
      P.rotW('左腕', 'x', -0.6 * e); P.rotW('右腕', 'x', -0.6 * e);
      P.rotW('左ひじ', 'y', 0.6 * e); P.rotW('右ひじ', 'y', -0.6 * e);
      P.morph('恥ずかしい', e); P.morph('困る', 0.5 * e); P.morph('なごみ', 0.7 * e);
    },
  },
  dance: {
    label: '跳舞', icon: '💃', dur: 4.8,
    pose(P, t, e) {
      const b = wave(t, 1.25);
      P.center(0.02 * Math.abs(b) * e);
      P.rot('上半身', 0, 0.15 * b * e, 0.12 * b * e);
      P.rot('下半身', 0, -0.1 * b * e, -0.06 * b * e);
      P.rot('頭', 0, 0.1 * b * e, -0.15 * b * e);
      P.rotW('左腕', 'z', (1.3 + 0.5 * b) * e); P.rotW('右腕', 'z', -(1.3 - 0.5 * b) * e);
      P.rotW('左ひじ', 'z', 0.6 * e); P.rotW('右ひじ', 'z', -0.6 * e);
      P.morph('笑い', e); P.morph('あ', 0.5 * Math.max(0, b) * e);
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
      P.rotW('右腕', 'x', -1.2 * e); P.rotW('右ひじ', 'y', -1.4 * e); // 揉眼睛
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
    P.rotW('左腕', 'z', 0.9 + 0.25 * k); P.rotW('右腕', 'z', -(0.9 - 0.25 * k));
    P.rotW('左足', 'x', -0.35 * k); P.rotW('右足', 'x', 0.35 * k);
    P.rotW('左ひざ', 'x', 0.4); P.rotW('右ひざ', 'x', 0.4);
    P.rot('頭', -0.1, 0, 0.08 * k);
    P.morph('びっくり', 1); P.morph('お', 0.5);
  },
  fly(P, t) {
    const k = wave(t, 3);
    P.rotW('左腕', 'z', 2.3 + 0.2 * k); P.rotW('右腕', 'z', -(2.3 - 0.2 * k));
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
