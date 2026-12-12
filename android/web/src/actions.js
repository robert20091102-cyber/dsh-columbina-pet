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
  // 參考遊戲內的待機小動作：雙手往兩側展開（袖子像翅膀），單腳往後勾、踮腳轉一圈
  twirl: {
    label: '旋舞', icon: '🌙', dur: 3.9,
    pose(P, t, e) {
      const open = S(Math.min(1, t / 0.7)) * S(Math.min(1, Math.max(0, (3.9 - t) / 0.9)));
      const spin = S(Math.min(1, Math.max(0, (t - 0.5) / 2.6)));
      const w0 = P.w;
      P.w = w0 * open;
      P.reach('左', [0.28, -0.2, 0.08], [0.32, -0.1, -0.12]); P.aim('左', [1, 0.05, 0.45]);
      P.reach('右', [0.28, -0.2, 0.08], [0.32, -0.1, -0.12]); P.aim('右', [1, 0.05, 0.45]);
      P.rotW('右足', 'x', -0.15); P.rotW('右ひざ', 'x', 0.9); P.rotW('右足首', 'x', 0.4);
      P.rot('頭', -0.08, 0, 0.1);
      P.w = w0;
      P.yaw(Math.PI * 2 * spin);
      P.morph('にこり', 0.7 * e); P.morph('ω', 0.3 * e);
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

/**
 * 哥倫比婭的待機腿部姿勢（參考遊戲內）：左腳伸直踮腳支撐，右腳膝蓋往內微彎、
 * 腳跟抬起，腳尖輕點在左腳踝旁；lift 為踮腳後身體要抬高的量（身高比例）。
 */
export function legStance(P, t, lift = 0) {
  const s = Math.sin(t * 0.8) * 0.035; // 重心輕輕晃動
  P.rotW('左足首', 'x', 0.32);
  P.rotW('左ひざ', 'x', 0.04);
  P.rotW('左足', 'z', 0.03);
  P.rotW('右足', 'x', -0.3 - s);
  P.rotW('右足', 'z', 0.2);
  P.rotW('右足', 'y', 0.25); // 膝蓋朝內
  P.rotW('右ひざ', 'x', 0.62 + s * 2);
  P.rotW('右足首', 'x', 0.75);
  P.rotW('下半身', 'z', -0.03);
  P.center(lift);
}

/** 持續狀態：被拿起、被丟出去、走路、睡覺 */
export const STATES = {
  // 被拿起來：雙手仍在胸前，兩腳踮著、交替輕輕晃
  held(P, t) {
    const k = wave(t, 1.3);
    P.rotW('左足', 'x', -0.12 - 0.16 * k); P.rotW('右足', 'x', -0.12 + 0.16 * k);
    P.rotW('左ひざ', 'x', 0.35 + 0.15 * k); P.rotW('右ひざ', 'x', 0.35 - 0.15 * k);
    P.rotW('左足首', 'x', 0.6); P.rotW('右足首', 'x', 0.6);
    P.rot('頭', 0.12, 0, 0.06 * k);
    P.rot('上半身', 0.04, 0, 0);
    P.morph('びっくり', 0.7); P.morph('お', 0.35);
  },
  // 被甩出去 / 掉落：參考遊戲內跳躍下落——雙膝往後彎、腳尖繃直，雙手往兩側張開（袖子展開）
  fly(P, t) {
    const k = wave(t, 2.2);
    P.rotW('左足', 'x', -0.3); P.rotW('右足', 'x', -0.15);
    P.rotW('左ひざ', 'x', 1.15 + 0.1 * k); P.rotW('右ひざ', 'x', 1.4 - 0.1 * k);
    P.rotW('左足首', 'x', 0.7); P.rotW('右足首', 'x', 0.7);
    P.reach('左', [0.22, -0.26, 0.07], [0.3, -0.12, -0.12]); P.aim('左', [0.9, -0.5, 0.3]);
    P.reach('右', [0.22, -0.26, 0.07], [0.3, -0.12, -0.12]); P.aim('右', [0.9, -0.5, 0.3]);
    P.rot('上半身', -0.08, 0, 0);
    P.rot('頭', -0.06, 0, 0);
    P.morph('びっくり', 0.8); P.morph('あ', 0.6);
  },
  // 走路：參考遊戲內——踮著腳尖、輕盈的小步，雙腳落在同一直線上，後腳往後勾起；
  // 雙手留在胸前不擺動，身體隨步伐輕輕扭轉
  walk(P, t) {
    const f = 1.45; // 每秒步伐週期
    const ph = t * Math.PI * 2 * f;
    for (const [side, off, sx] of [['左', 0, 1], ['右', Math.PI, -1]]) {
      const p = ph + off;
      const fwd = Math.sin(p); // 1 = 往前
      const swing = Math.max(0, Math.cos(p - 0.5)); // 擺盪期（腳離地往前）
      P.rotW(side + '足', 'x', -0.36 * fwd - 0.12 * swing);
      P.rotW(side + '足', 'z', -sx * 0.06); // 往中線收，兩腳踩在同一直線
      P.rotW(side + 'ひざ', 'x', 0.15 + 1.05 * swing * swing);
      P.rotW(side + '足首', 'x', 0.45 + 0.35 * swing);
    }
    const bob = Math.abs(Math.cos(ph));
    P.center(0.008 + 0.006 * bob);
    P.rot('下半身', 0, 0.09 * Math.sin(ph), 0);
    P.rot('上半身', 0.03, -0.06 * Math.sin(ph), 0.015 * Math.cos(ph));
    P.rot('頭', 0, 0.03 * Math.sin(ph), 0);
    P.morph('にこり', 0.4);
  },
  sleep(P, t) {
    const b = wave(t, 0.2);
    P.rot('頭', 0.38, 0, 0.18);
    P.rot('首', 0.12, 0, 0.05);
    P.rot('上半身', 0.1 + 0.02 * b, 0, 0);
    P.morph('まばたき', 1); P.morph('ω', 0.3);
  },
};
