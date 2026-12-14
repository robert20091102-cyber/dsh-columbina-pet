// 與 Android 原生層的橋接；在一般瀏覽器中開發時自動退回 localStorage 等替代實作。
const A = window.Android;
const KEY = 'mmdpet.settings';

export const DEFAULT_SETTINGS = {
  model: null, // {id, variant}
  v: 7, // 設定版本
  style: 'mmd', // mmd | cel | flat
  quality: 'medium', // low | medium | high
  outline: true,
  outlineScale: 0.2, // 描邊粗細（預設最細）
  physics: true,
  fps: 60,
  petFps: 60, // 桌寵幀率（1.8.0 起預設 60，比較順）
  petScale: 1,
  petMotion: null, // 桌寵待機時循環播放的動作 id
  gestures: null, // 加入選單 / 自動動作的 VMD id（null = 預設：內建動作庫）
  standPose: true, // 以內建「初始站立」動作作為待機姿勢
  motionStyle: 'auto', // 動作風格：auto（哥倫比婭模型用哥倫比婭風格，其他角色用普通角色）| columbina | normal
  armPoses: {}, // 每個模型的手臂位置與跳躍幅度（key = 模型 id|variant；見 main.js armPose）
  snapScale: 2,
  layout: 'auto', // App 介面排列：auto（橫向寬螢幕時左右，否則上下）| stack（上下）| right（設定在右）| left（設定在左）
  viewPad: true, // 模型檢視區的縮放、移動按鈕
  adaptiveRes: true, // 卡頓時自動降低解析度
  petWalk: true, // 自己散步
  turnTime: 0.8, // 散步轉身所需的秒數
  walkTime: 0, // 每次散步的時長（秒，實際會在 ±25% 內隨機）；0 = 自動（隨機走一小段，約 1～4 秒）
  hideOuter: false, // 只顯示身體（隱藏外衣）
  showHead: true, // 顯示頭飾
  appReact: true, // 開啟其他 App 時有反應（需要開啟鍵盤偵測的輔助功能）
  petGravity: false, // 放開後掉到螢幕底部
  gravityScale: null, // 重力倍率（× 地球重力）；null = 自動：哥倫比婭 0.6×，其他模型 1×
  physGravity: true, // 頭髮、衣服的物理也套用重力倍率
  bounce: 0.55, // 反彈程度（0 = 不彈，0.9 = 很彈）
  wallBounce: true, // 撞到螢幕邊緣（左右、上方）反彈
  floorBounce: false, // 開啟重力時，落地反彈（1.8.1 起預設關閉）
  petThrow: true, // 可以甩出去
  walkFloat: true, // 走路時兩步之間輕輕浮起（引力較弱）
  ripples: true, // 腳尖點地時的漣漪特效
  clothGravity: null, // 衣物（裙擺、披肩、袖子）的重力 = 目前重力 × 此值，越小越輕飄；null = 自動（哥倫比婭 0.45，其他 1）
  sleeveFollow: true, // 拖曳桌寵時袖子跟著身體，不甩動、不卡到手
  imeFloat: 'above', // 鍵盤彈出時：above = 浮到鍵盤上方、top = 浮到螢幕頂端、off = 不動
  floorLift: 28, // 沒有鍵盤時（重力的地面、落地、散步的高度）：視窗底部離螢幕底部（扣掉導覽列）的距離，dp
  imeLift: 0, // 鍵盤彈出、浮到鍵盤上方時：視窗底部離鍵盤上緣的距離，dp（負值 = 腳底更貼近鍵盤）
  autoActions: true, // 偶爾自己做小動作
  bubbles: true, // 對話氣泡
  hourly: false, // 整點報時
  battery: true, // 電量提醒
  sleepAfter: 5, // 閒置幾分鐘後睡覺（0 = 不睡）
  customLines: [], // 自訂台詞：{text, when（場合，見 lines.js LINE_KINDS）, model（null = 通用；否則綁定的模型 id）, modelName}
  customOnly: false, // 有自訂台詞的場合只說自訂的
  morphs: {},
};

export const native = {
  available: !!A,
  /** android | windows | web */
  platform: A ? (A.platform || 'android') : 'web',
  loadSettings() {
    let raw = null;
    try { raw = A ? A.loadSettings() : localStorage.getItem(KEY); } catch (_) { }
    let saved = {};
    try { saved = raw ? JSON.parse(raw) : {}; } catch (_) { }
    const s = { ...DEFAULT_SETTINGS, ...saved };
    // 1.2.0：預設渲染風格改為 MMD 原版（舊版存下的設定也改過來）
    if (!saved.v || saved.v < 2) { s.style = 'mmd'; s.v = 2; }
    // 1.6.13：描邊粗細預設改為最細（0.2×）
    if (s.v < 3) { s.outlineScale = 0.2; s.v = 3; }
    // 1.8.0：桌寵幀率預設改為 60（舊的預設 30 看起來不夠順）
    if (s.v < 4) { if (s.petFps === 30) s.petFps = 60; s.v = 4; }
    // 1.8.1：落地反彈獨立成一個開關，預設關閉（撞到螢幕邊緣仍會反彈）
    if (s.v < 5) { s.floorBounce = false; s.v = 5; }
    // 1.9.0：「哥倫比婭風格姿勢」開關改成動作風格（自動 / 哥倫比婭 / 普通角色）
    if (s.v < 6) { s.motionStyle = saved.stance === false ? 'normal' : 'auto'; delete s.stance; s.v = 6; }
    // 1.9.4：手臂張開 / 前後角度、跳躍幅度改成每個模型各自設定（之前是所有角色共用，搬到目前的模型）
    if (s.v < 7) {
      const old = {};
      for (const k of ['armAngle', 'armFwd', 'jumpScale']) if (saved[k] != null) old[k] = saved[k];
      if (Object.keys(old).length && s.model) s.armPoses = { ...(s.armPoses || {}), [s.model.id + '|' + s.model.variant]: old };
      delete s.armAngle; delete s.armFwd; delete s.jumpScale;
      s.v = 7;
    }
    // 1.6.14：「shoes off」不再提供滑桿，清掉之前存下的值
    for (const k in s.morphs || {}) if (s.morphs[k]) delete s.morphs[k]['shoes off'];
    return s;
  },
  saveSettings(s) {
    const j = JSON.stringify(s);
    if (A) A.saveSettings(j); else localStorage.setItem(KEY, j);
  },
  listBuiltinModels() {
    try { return A ? JSON.parse(A.listBuiltinModels()) : ['default.zip']; } catch (_) { return []; }
  },
  /** 內建動作（assets/motions/ 底下的 .vmd 相對路徑） */
  listBuiltinMotions() {
    try {
      if (A && A.listBuiltinMotions) return JSON.parse(A.listBuiltinMotions());
      const x = new XMLHttpRequest(); // 瀏覽器開發用：build.mjs 產生的清單
      x.open('GET', '../motions/index.json', false);
      x.send();
      return x.status === 200 ? JSON.parse(x.responseText) : [];
    } catch (_) { return []; }
  },
  hasOverlayPermission: () => (A ? A.hasOverlayPermission() : false),
  requestOverlayPermission: () => A && A.requestOverlayPermission(),
  startPet: () => (A ? A.startPet() : false),
  stopPet: () => A && A.stopPet(),
  isPetRunning: () => (A ? A.isPetRunning() : false),
  openApp: () => A && A.openApp(),
  /** 手機上可以開啟的 App（自訂台詞指定 App 用）：[{pkg, label}] */
  listApps() {
    try { return A && A.listApps ? JSON.parse(A.listApps()) : []; } catch (_) { return []; }
  },
  petWalk: (dx) => A && A.petWalk(dx),
  petWalkFor: (sec, dir = 0) => A && (A.petWalkFor ? A.petWalkFor(sec, dir) : A.petWalk((dir || 1) * sec * 58)),
  /** 桌寵跳躍：視窗往上跳 heightDp（曲線與 actions.js 的 jumpCurve 相同）；回傳是否由視窗執行 */
  petHop: (heightDp, J) => !!(A && A.petHop && A.petHop(heightDp, J.up, J.top, J.fall, J.land)),
  /** 桌寵散步的速度（哥倫比婭慢步的倍數） */
  setPetWalkSpeed: (k) => A && A.setPetWalkSpeed && A.setPetWalkSpeed(k),
  petSettle: () => A && A.petSettle && A.petSettle(),
  setPetGravity: (k) => A && A.setPetGravity && A.setPetGravity(k),
  openImeHelper: () => A && A.openImeHelper && A.openImeHelper(),
  imeHelperOn: () => !!(A && A.imeHelperOn && A.imeHelperOn()),
  /** 要求螢幕以較高更新率執行（90 / 120Hz 螢幕） */
  setRefreshRate: (fps) => A && A.setRefreshRate && A.setRefreshRate(fps),
  toast(msg) {
    if (A) { A.toast(String(msg)); return; }
    // 網頁版：畫面下方的小提示
    let el = document.getElementById('webToast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'webToast';
      el.style.cssText = 'position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 80px);transform:translateX(-50%);max-width:86vw;'
        + 'padding:10px 16px;border-radius:12px;background:rgba(20,16,36,.88);color:#f3effa;font-size:14px;z-index:99;pointer-events:none;transition:opacity .3s;text-align:center';
      document.body.append(el);
    }
    el.textContent = String(msg);
    el.style.opacity = '1';
    clearTimeout(el._t);
    el._t = setTimeout(() => { el.style.opacity = '0'; }, 2600);
  },
  /** 儲存 PNG（base64 不含前綴），回傳儲存位置說明 */
  savePng(dataUrl, name) {
    if (A) return A.savePng(dataUrl.split(',')[1], name);
    const a = document.createElement('a');
    a.href = dataUrl; a.download = name + '.png'; a.click();
    return '已下載';
  },
};
