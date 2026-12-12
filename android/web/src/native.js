// 與 Android 原生層的橋接；在一般瀏覽器中開發時自動退回 localStorage 等替代實作。
const A = window.Android;
const KEY = 'mmdpet.settings';

export const DEFAULT_SETTINGS = {
  model: null, // {id, variant}
  v: 2, // 設定版本
  style: 'mmd', // mmd | cel | flat
  quality: 'medium', // low | medium | high
  outline: true,
  outlineScale: 1,
  physics: true,
  fps: 60,
  petFps: 30,
  petScale: 1,
  petMotion: null,
  snapScale: 2,
  petWalk: true, // 自己散步
  petGravity: false, // 放開後掉到螢幕底部
  autoActions: true, // 偶爾自己做小動作
  bubbles: true, // 對話氣泡
  hourly: false, // 整點報時
  battery: true, // 電量提醒
  sleepAfter: 5, // 閒置幾分鐘後睡覺（0 = 不睡）
  morphs: {},
};

export const native = {
  available: !!A,
  loadSettings() {
    let raw = null;
    try { raw = A ? A.loadSettings() : localStorage.getItem(KEY); } catch (_) { }
    let saved = {};
    try { saved = raw ? JSON.parse(raw) : {}; } catch (_) { }
    const s = { ...DEFAULT_SETTINGS, ...saved };
    // 1.2.0：預設渲染風格改為 MMD 原版（舊版存下的設定也改過來）
    if (!saved.v || saved.v < 2) { s.style = 'mmd'; s.v = 2; }
    return s;
  },
  saveSettings(s) {
    const j = JSON.stringify(s);
    if (A) A.saveSettings(j); else localStorage.setItem(KEY, j);
  },
  listBuiltinModels() {
    try { return A ? JSON.parse(A.listBuiltinModels()) : ['default.zip']; } catch (_) { return []; }
  },
  hasOverlayPermission: () => (A ? A.hasOverlayPermission() : false),
  requestOverlayPermission: () => A && A.requestOverlayPermission(),
  startPet: () => (A ? A.startPet() : false),
  stopPet: () => A && A.stopPet(),
  isPetRunning: () => (A ? A.isPetRunning() : false),
  openApp: () => A && A.openApp(),
  petWalk: (dx) => A && A.petWalk(dx),
  /** 要求螢幕以較高更新率執行（90 / 120Hz 螢幕） */
  setRefreshRate: (fps) => A && A.setRefreshRate && A.setRefreshRate(fps),
  toast(msg) { if (A) A.toast(String(msg)); else console.log('[toast]', msg); },
  /** 儲存 PNG（base64 不含前綴），回傳儲存位置說明 */
  savePng(dataUrl, name) {
    if (A) return A.savePng(dataUrl.split(',')[1], name);
    const a = document.createElement('a');
    a.href = dataUrl; a.download = name + '.png'; a.click();
    return '已下載';
  },
};
