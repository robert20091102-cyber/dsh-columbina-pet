// 與 Android 原生層的橋接；在一般瀏覽器中開發時自動退回 localStorage 等替代實作。
const A = window.Android;
const KEY = 'mmdpet.settings';

export const DEFAULT_SETTINGS = {
  model: null, // {id, variant}
  style: 'cel', // mmd | cel | flat
  outline: true,
  outlineScale: 1,
  physics: true,
  fps: 60,
  petFps: 30,
  petScale: 1,
  petMotion: null,
  snapScale: 2,
  morphs: {},
};

export const native = {
  available: !!A,
  loadSettings() {
    let raw = null;
    try { raw = A ? A.loadSettings() : localStorage.getItem(KEY); } catch (_) { }
    try { return { ...DEFAULT_SETTINGS, ...(raw ? JSON.parse(raw) : {}) }; } catch (_) { return { ...DEFAULT_SETTINGS }; }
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
  toast(msg) { if (A) A.toast(String(msg)); else console.log('[toast]', msg); },
  /** 儲存 PNG（base64 不含前綴），回傳儲存位置說明 */
  savePng(dataUrl, name) {
    if (A) return A.savePng(dataUrl.split(',')[1], name);
    const a = document.createElement('a');
    a.href = dataUrl; a.download = name + '.png'; a.click();
    return '已下載';
  },
};
