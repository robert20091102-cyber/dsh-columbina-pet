// 提供網頁需要的 window.Android 介面（與 Android 版 Bridge.kt 相同的方法），
// 桌寵視窗另外把滑鼠事件轉給主程序（拖曳、甩出去、點一下、長按 / 右鍵選單）。
const { contextBridge, ipcRenderer } = require('electron');

const call = (name, ...args) => ipcRenderer.sendSync('android', name, args);
const METHODS = ['loadSettings', 'saveSettings', 'listBuiltinModels', 'listBuiltinMotions', 'hasOverlayPermission',
  'requestOverlayPermission', 'startPet', 'stopPet', 'isPetRunning', 'openApp', 'petWalk', 'petWalkFor', 'petHop',
  'setPetWalkSpeed', 'petSettle', 'setPetGravity', 'openImeHelper', 'imeHelperOn', 'setRefreshRate', 'savePng'];
const Android = { platform: 'windows' };
for (const m of METHODS) Android[m] = (...args) => call(m, ...args);

// 提示訊息：畫面下方的小字（Android 是系統 Toast）
Android.toast = (msg) => {
  let el = document.getElementById('webToast');
  if (!el) {
    el = document.createElement('div');
    el.id = 'webToast';
    el.style.cssText = 'position:fixed;left:50%;bottom:80px;transform:translateX(-50%);max-width:86vw;padding:10px 16px;border-radius:12px;'
      + 'background:rgba(20,16,36,.88);color:#f3effa;font-size:14px;z-index:99;pointer-events:none;transition:opacity .3s;text-align:center';
    document.body.append(el);
  }
  el.textContent = String(msg);
  el.style.opacity = '1';
  clearTimeout(el._t);
  el._t = setTimeout(() => { el.style.opacity = '0'; }, 2600);
};
contextBridge.exposeInMainWorld('Android', Android);

// ---- 桌寵視窗：滑鼠事件交給主程序（網頁本身不處理點擊，和 Android 的懸浮窗一樣）
if (new URLSearchParams(location.search).get('mode') === 'pet') {
  const fwd = (type, e) => ipcRenderer.send('pet-pointer', { type, sx: e.screenX, sy: e.screenY, cx: e.clientX, cy: e.clientY, button: e.button });
  window.addEventListener('pointerdown', (e) => {
    e.preventDefault(); e.stopPropagation();
    if (e.button === 0) { try { document.documentElement.setPointerCapture(e.pointerId); } catch (_) { } }
    fwd('down', e);
  }, true);
  window.addEventListener('pointermove', (e) => { if (e.buttons & 1) { e.preventDefault(); fwd('move', e); } }, true);
  window.addEventListener('pointerup', (e) => { e.preventDefault(); e.stopPropagation(); if (e.button === 0) fwd('up', e); }, true);
  window.addEventListener('pointercancel', (e) => fwd('cancel', e), true);
  window.addEventListener('lostpointercapture', (e) => fwd('cancel', e), true);
  for (const t of ['click', 'dblclick', 'contextmenu', 'mousedown', 'mouseup', 'auxclick']) {
    window.addEventListener(t, (e) => { e.preventDefault(); e.stopPropagation(); }, true);
  }
  window.addEventListener('dragstart', (e) => e.preventDefault(), true);
}
