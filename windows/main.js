// MMD 桌寵 Windows 版：Electron 主程序
// 網頁部分（android/web 建置出來的 assets/web）與 Android 版完全相同，
// 這裡提供網頁需要的 window.Android 介面（見 preload.js），並負責桌寵視窗的移動：
// 拖曳、甩出去、重力落地、散步、跳躍（移植自 Android 的 PetService.kt）。
const { app, BrowserWindow, ipcMain, protocol, net, screen, Tray, Menu, nativeImage, shell } = require('electron');
const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');

const ASSETS = path.join(__dirname, 'assets');
const ORIGIN = 'app://bundle';
const APP_URL = ORIGIN + '/assets/web/index.html';
const PET_URL = APP_URL + '?mode=pet';
const BASE_W = 170;
const BASE_H = 290;
const FLOOR_LIFT = 28;
const TWEEN_DUR = 0.9;

if (!app.requestSingleInstanceLock()) { app.quit(); process.exit(0); }

protocol.registerSchemesAsPrivileged([{
  scheme: 'app',
  privileges: { standard: true, secure: true, supportFetchAPI: true, corsEnabled: true, stream: true, codeCache: true },
}]);

// ------------------------------------------------------------ 設定（存在使用者資料夾的 JSON）

const userDir = () => app.getPath('userData');
const settingsFile = () => path.join(userDir(), 'settings.json');
const stateFile = () => path.join(userDir(), 'window.json');
let settingsJson = '';
let settings = {};
function readJson(f, def) { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (_) { return def; } }
function loadSettingsFile() {
  try { settingsJson = fs.readFileSync(settingsFile(), 'utf8'); } catch (_) { settingsJson = ''; }
  try { settings = settingsJson ? JSON.parse(settingsJson) : {}; } catch (_) { settings = {}; }
}
let winState = {};
function saveWinState() {
  try { fs.mkdirSync(userDir(), { recursive: true }); fs.writeFileSync(stateFile(), JSON.stringify(winState)); } catch (_) { }
}

// ------------------------------------------------------------ 視窗

let appWin = null;
let petWin = null;
let tray = null;
let quitting = false;

function openApp() {
  if (appWin && !appWin.isDestroyed()) { appWin.show(); appWin.focus(); return; }
  appWin = new BrowserWindow({
    width: 1080, height: 720, minWidth: 360, minHeight: 520,
    title: 'MMD 桌寵', icon: iconPath(), backgroundColor: '#1b1530', autoHideMenuBar: true,
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: false, backgroundThrottling: true },
  });
  appWin.setMenuBarVisibility(false);
  appWin.loadURL(APP_URL);
  appWin.on('closed', () => { appWin = null; });
}

const opt = (k, d) => (settings[k] ?? d);
const scale = () => Math.min(3, Math.max(0.3, +opt('petScale', 1) || 1));
const petSize = () => ({ w: Math.round(BASE_W * scale()), h: Math.round(BASE_H * scale()) });

function startPet() {
  if (petWin && !petWin.isDestroyed()) { petWin.showInactive(); return true; }
  const { w, h } = petSize();
  const wa = screen.getPrimaryDisplay().workArea;
  let x = winState.x, y = winState.y;
  if (x == null || !screen.getAllDisplays().some((d) => inside(d.workArea, x + w / 2, y + h / 2))) {
    x = wa.x + wa.width - w - 8;
    y = wa.y + wa.height - h - FLOOR_LIFT;
  }
  petWin = new BrowserWindow({
    x: Math.round(x), y: Math.round(y), width: w, height: h,
    transparent: true, frame: false, resizable: false, movable: false, minimizable: false, maximizable: false,
    fullscreenable: false, skipTaskbar: true, hasShadow: false, alwaysOnTop: true, focusable: false, show: false,
    backgroundColor: '#00000000', icon: iconPath(),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: false, backgroundThrottling: false },
  });
  petWin.setAlwaysOnTop(true, 'screen-saver');
  petWin.setVisibleOnAllWorkspaces(true);
  pos.x = Math.round(x); pos.y = Math.round(y);
  hit = false;
  petWin.setIgnoreMouseEvents(true, { forward: true }); // 透明的地方點下去穿透到後面的視窗（網頁回報滑鼠在角色上時才接收）
  petWin.loadURL(PET_URL);
  petWin.once('ready-to-show', () => { petWin.showInactive(); if (opt('petGravity', false)) setTimeout(() => startFly(0, 0), 600); });
  petWin.on('closed', () => { petWin = null; stopMotion(); updateTray(); });
  winState.running = true; saveWinState();
  updateTray();
  return true;
}

function stopPet() {
  winState.running = false; saveWinState();
  if (petWin && !petWin.isDestroyed()) petWin.close();
  updateTray();
}

const inside = (r, x, y) => x >= r.x && x < r.x + r.width && y >= r.y && y < r.y + r.height;

function send(msg) {
  if (!petWin || petWin.isDestroyed()) return;
  petWin.webContents.executeJavaScript(`window.hostMessage && window.hostMessage(${JSON.stringify(msg)})`, false).catch(() => { });
}

// ------------------------------------------------------------ 視窗位置與運動（PetService.kt 的移植）

const pos = { x: 0, y: 0 };
function moveTo(x, y) {
  const nx = Math.round(x), ny = Math.round(y);
  if (nx === pos.x && ny === pos.y) return;
  const dx = nx - pos.x, dy = ny - pos.y;
  pos.x = nx; pos.y = ny;
  if (petWin && !petWin.isDestroyed()) {
    const { w, h } = petSize();
    petWin.setBounds({ x: nx, y: ny, width: w, height: h });
  }
  send({ type: 'drag', dx, dy });
}

/** 桌寵目前所在的螢幕工作區（扣掉工作列） */
function area() {
  const { w, h } = petSize();
  return screen.getDisplayNearestPoint({ x: Math.round(pos.x + w / 2), y: Math.round(pos.y + h / 2) }).workArea;
}
/** 地面：工作列上方，再往上 floorLift（「桌寵」頁的「離螢幕底部」） */
function floorY() {
  const wa = area();
  return wa.y + wa.height - petSize().h - Math.max(0, +opt('floorLift', FLOOR_LIFT) || 0);
}
function clampPos() {
  const wa = area(), { w, h } = petSize();
  pos.x = Math.min(Math.max(pos.x, wa.x - w / 2), wa.x + wa.width - w / 2);
  pos.y = Math.min(Math.max(pos.y, wa.y - h / 3), wa.y + wa.height - h / 2);
}

let mode = 'none';
let fx = 0, fy = 0, vx = 0, vy = 0;
let walkTarget = 0, walkDir = 1, walkLeft = -1, walkSpeedK = 1, walkStopping = false;
/** 散步轉身所需秒數（設定「轉身時間」）：起步加速、停下減速都用這麼久 */
const walkRamp = () => Math.min(2.5, Math.max(0.25, +opt('turnTime', 0.8) || 0.8));
let hopT = 0, hopBaseY = 0, hopHeight = 0, hopUp = 0.1, hopTop = 0.7, hopFall = 0.9, hopLand = 1.65;
let tweenFrom = 0, tweenTo = 0, tweenT = 0;
let gravityScale = 1;
let touching = false;
let timer = null;
let last = 0;

function startMotion(m) {
  mode = m;
  fx = pos.x; fy = pos.y;
  last = 0;
  if (!timer) timer = setInterval(step, 1000 / 60);
}
function stopMotion() {
  if (mode === 'walk') send({ type: 'walkEnd' });
  mode = 'none';
  if (timer) { clearInterval(timer); timer = null; }
}

function startFly(velX, velY) {
  if (touching) return;
  stopMotion();
  const throwable = opt('petThrow', true) !== false;
  vx = throwable ? velX : 0; vy = throwable ? velY : 0;
  const gravity = !!opt('petGravity', false);
  if (!gravity && Math.hypot(vx, vy) < 50) return;
  if (gravity && Math.abs(pos.y - floorY()) < 2 && Math.hypot(vx, vy) < 50) return;
  startMotion('fly');
  send({ type: 'fly' });
}

function walkBy(dx) {
  if (touching || mode !== 'none' || !dx) return;
  const wa = area(), { w } = petSize();
  walkTarget = Math.min(Math.max(pos.x + dx, wa.x), wa.x + wa.width - w);
  if (Math.abs(walkTarget - pos.x) < 10) return;
  walkDir = Math.sign(walkTarget - pos.x);
  walkLeft = -1;
  startMotion('walk');
  vx = 0; walkStopping = false;
  send({ type: 'walk', dir: walkDir });
}

function walkFor(sec, dir) {
  if (touching || mode !== 'none' || !(sec > 0)) return;
  const wa = area(), { w } = petSize();
  const lo = wa.x, hi = wa.x + wa.width - w;
  let d = dir ? Math.sign(dir) : (Math.random() < 0.5 ? -1 : 1);
  if (d > 0 && pos.x >= hi - 10) d = -1; else if (d < 0 && pos.x <= lo + 10) d = 1;
  walkDir = d;
  walkLeft = Math.min(sec, 600);
  startMotion('walk');
  vx = 0; walkStopping = false;
  send({ type: 'walk', dir: walkDir });
}

function settle() {
  if (touching) return;
  if (mode !== 'none') stopMotion();
  if (opt('petGravity', false) && pos.y < floorY() - 2) startFly(0, 0);
}

const canHop = () => !touching && mode === 'none' && !!petWin;
function hop(height, up, top, fall, land) {
  if (!canHop() || !(height > 0)) return;
  if (up >= 0 && top > up && fall >= top && land > fall) { hopUp = up; hopTop = top; hopFall = fall; hopLand = land; }
  hopT = 0;
  hopHeight = height;
  startMotion('hop');
  hopBaseY = fy;
}

function tween(y) {
  if (Math.abs(y - pos.y) < 2) return;
  startMotion('tween');
  tweenFrom = fy; tweenTo = y; tweenT = 0;
  send({ type: 'float' });
}

const smooth = (x) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
function hopCurve(t) {
  if (t < hopUp) return 0;
  if (t < hopTop) return smooth((t - hopUp) / (hopTop - hopUp));
  if (t < hopFall) return 1;
  if (t < hopLand) return 1 - smooth((t - hopFall) / (hopLand - hopFall));
  return 0;
}

function step() {
  if (mode === 'none') return;
  const now = performance.now();
  const dt = last ? Math.min(0.05, Math.max(0, (now - last) / 1000)) : 1 / 60;
  last = now;
  const wa = area(), { w, h } = petSize();
  const gravity = !!opt('petGravity', false);
  const bounce = Math.min(0.95, Math.max(0, +opt('bounce', 0.55)));
  let finished = null;
  if (mode === 'fly') {
    if (gravity) {
      const g = 9.81 * (h / 1.1) / 1.6 * gravityScale; // 角色身高約 1.6 公尺
      vy += g * dt;
      vx *= Math.exp(-dt * 0.8);
    } else {
      const f = Math.exp(-dt * 3); vx *= f; vy *= f;
    }
    fx += vx * dt; fy += vy * dt;
    const wb = opt('wallBounce', true) !== false ? bounce : 0;
    const minX = wa.x - w * 0.25, maxX = wa.x + wa.width - w * 0.75;
    if (fx < minX) { fx = minX; vx = -vx * wb; }
    if (fx > maxX) { fx = maxX; vx = -vx * wb; }
    if (fy < wa.y - h * 0.25) { fy = wa.y - h * 0.25; vy = -vy * wb; }
    if (gravity) {
      const floor = floorY();
      if (fy >= floor) {
        fy = floor;
        if (opt('floorBounce', false) && bounce > 0 && vy * bounce > 120) { vy = -vy * bounce; vx *= 0.75; } else finished = 'land';
      }
    } else {
      const maxY = wa.y + wa.height - h * 0.5;
      if (fy > maxY) { fy = maxY; vy = -vy * wb; }
      if (Math.hypot(vx, vy) < 40) finished = 'flyEnd';
    }
  } else if (mode === 'walk') {
    // 起步慢慢加速、到螢幕邊緣（或目的地、時間到）前慢慢減速，停下來轉身後再加速（與 Android 版相同）
    const full = 58 * scale() * walkSpeedK;
    const acc = full / walkRamp();
    const lo = wa.x, hi = wa.x + wa.width - w;
    const stopAt = walkLeft >= 0 ? (walkDir > 0 ? Math.max(lo, hi) : Math.min(lo, hi)) : walkTarget;
    const dist = walkDir > 0 ? stopAt - fx : fx - stopAt;
    const brake = walkStopping || dist <= vx * vx / (2 * acc) + 0.5;
    const want = brake ? 0 : walkDir * full;
    vx = vx < want ? Math.min(want, vx + acc * dt) : Math.max(want, vx - acc * dt);
    fx += vx * dt;
    if ((walkDir > 0 && fx > stopAt) || (walkDir < 0 && fx < stopAt)) { fx = stopAt; vx = 0; }
    if (walkLeft >= 0) {
      walkLeft -= dt;
      if (walkLeft <= 0) walkStopping = true;
    }
    if (brake && Math.abs(vx) < 1) {
      vx = 0;
      if (walkStopping || walkLeft < 0) finished = 'walkEnd';
      else { walkDir = -walkDir; send({ type: 'walkTurn', dir: walkDir }); }
    }
    if (gravity) fy = floorY();
  } else if (mode === 'tween') {
    tweenT += dt / TWEEN_DUR;
    fy = tweenFrom + (tweenTo - tweenFrom) * smooth(tweenT);
    if (tweenT >= 1) { fy = tweenTo; finished = 'floatEnd'; }
  } else if (mode === 'hop') {
    hopT += dt;
    fy = hopBaseY - hopHeight * hopCurve(hopT);
    if (hopT >= hopLand) { fy = hopBaseY; finished = 'hopEnd'; }
  }
  moveTo(fx, fy);
  if (finished) {
    mode = 'none';
    clearInterval(timer); timer = null;
    winState.x = pos.x; winState.y = pos.y; saveWinState();
    send({ type: finished });
  }
}

// ------------------------------------------------------------ 滑鼠（preload.js 轉送）：點一下、拖曳、甩出去、長按 / 右鍵選單

let hit = false; // 滑鼠是否在角色上（不在時視窗讓滑鼠穿透）
const drag = { downX: 0, downY: 0, startX: 0, startY: 0, dragging: false, long: false, samples: [], timer: null };

/** 每 0.1 秒看滑鼠是不是在角色上：在的話視窗接收滑鼠，不在的話點擊穿透到後面的視窗 */
let hitBusy = false;
function setHit(h) {
  if (h === hit || !petWin || petWin.isDestroyed()) return;
  hit = h;
  petWin.setIgnoreMouseEvents(!h, { forward: true });
}
setInterval(() => {
  if (!petWin || petWin.isDestroyed() || touching || hitBusy) return;
  const c = screen.getCursorScreenPoint(), b = petWin.getBounds();
  if (!inside(b, c.x, c.y)) { setHit(false); return; }
  hitBusy = true;
  petWin.webContents.executeJavaScript(`window.__petHit ? window.__petHit(${c.x - b.x}, ${c.y - b.y}) : true`, false)
    .then((h) => { if (h !== null && !touching) setHit(!!h); })
    .catch(() => { })
    .finally(() => { hitBusy = false; });
}, 100);

ipcMain.on('pet-pointer', (e, ev) => {
  if (!petWin || e.sender !== petWin.webContents) return;
  const { type, sx, sy, cx, cy, button } = ev;
  if (type === 'down') {
    if (button === 2) { send({ type: 'longpress' }); return; } // 右鍵：直接開選單
    touching = true;
    stopMotion(); // 飛行中可以接住
    Object.assign(drag, { downX: sx, downY: sy, startX: pos.x, startY: pos.y, dragging: false, long: false, samples: [[performance.now(), sx, sy]] });
    clearTimeout(drag.timer);
    drag.timer = setTimeout(() => { drag.long = true; send({ type: 'longpress' }); }, 600);
  } else if (type === 'move' && touching) {
    const dx = sx - drag.downX, dy = sy - drag.downY;
    drag.samples.push([performance.now(), sx, sy]);
    if (drag.samples.length > 12) drag.samples.shift();
    if (!drag.dragging && !drag.long && Math.hypot(dx, dy) > 5) {
      drag.dragging = true;
      clearTimeout(drag.timer);
      send({ type: 'dragStart' });
    }
    if (drag.dragging) {
      const ox = pos.x, oy = pos.y;
      pos.x = drag.startX + dx; pos.y = drag.startY + dy;
      clampPos();
      const nx = pos.x, ny = pos.y;
      pos.x = ox; pos.y = oy;
      moveTo(nx, ny);
    }
  } else if ((type === 'up' || type === 'cancel') && touching) {
    clearTimeout(drag.timer);
    touching = false;
    if (drag.dragging) {
      send({ type: 'dragEnd' });
      winState.x = pos.x; winState.y = pos.y; saveWinState();
      if (type === 'up') {
        // 最近 0.1 秒的平均速度（px/s）
        const now = performance.now();
        const s = drag.samples.filter((p) => now - p[0] < 100);
        let velX = 0, velY = 0;
        if (s.length >= 2) {
          const a = s[0], b = s[s.length - 1], t = Math.max(0.016, (b[0] - a[0]) / 1000);
          velX = (b[1] - a[1]) / t; velY = (b[2] - a[2]) / t;
          const sp = Math.hypot(velX, velY);
          if (sp > 6000) { velX *= 6000 / sp; velY *= 6000 / sp; }
        }
        if (opt('petGravity', false) || Math.hypot(velX, velY) > 900) startFly(velX, velY);
      }
    } else if (type === 'up' && !drag.long) {
      send({ type: 'tap', x: cx, y: cy });
    }
    drag.dragging = false;
  }
});

// ------------------------------------------------------------ window.Android 介面（preload.js 以同步 IPC 呼叫）

function listFiles(dir, ext, rel = '') {
  let out = [];
  let ents = [];
  try { ents = fs.readdirSync(path.join(dir, rel), { withFileTypes: true }); } catch (_) { return out; }
  for (const e of ents) {
    const r = rel ? rel + '/' + e.name : e.name;
    if (e.isDirectory()) out = out.concat(listFiles(dir, ext, r));
    else if (e.name.toLowerCase().endsWith(ext)) out.push(r);
  }
  return out;
}

function onSettingsSaved(json) {
  const old = settings;
  settingsJson = json;
  try { settings = JSON.parse(json); } catch (_) { settings = {}; }
  try { fs.mkdirSync(userDir(), { recursive: true }); fs.writeFileSync(settingsFile(), json); } catch (_) { }
  if (!petWin || petWin.isDestroyed()) return;
  // 大小改變：以腳底中心為基準縮放
  const oldW = Math.round(BASE_W * Math.min(3, Math.max(0.3, +old.petScale || 1)));
  const oldH = Math.round(BASE_H * Math.min(3, Math.max(0.3, +old.petScale || 1)));
  const { w, h } = petSize();
  if (w !== oldW || h !== oldH) {
    const cx = pos.x + oldW / 2, bottom = pos.y + oldH;
    pos.x = Math.round(cx - w / 2); pos.y = Math.round(bottom - h);
    clampPos();
    petWin.setBounds({ x: Math.round(pos.x), y: Math.round(pos.y), width: w, height: h });
  }
  if (opt('petGravity', false) && !old.petGravity) startFly(0, 0);
  if ((+settings.floorLift || 0) !== (+old.floorLift || 0) && (opt('petGravity', false) || Math.abs(pos.y - floorYFor(old)) < 12)) tween(floorY());
  send({ type: 'settings' });
}
function floorYFor(s) {
  const wa = area();
  const hh = Math.round(BASE_H * Math.min(3, Math.max(0.3, +s.petScale || 1)));
  return wa.y + wa.height - hh - Math.max(0, +(s.floorLift ?? FLOOR_LIFT) || 0);
}

const api = {
  loadSettings: () => settingsJson,
  saveSettings: (json) => { onSettingsSaved(String(json)); return true; },
  listBuiltinModels: () => JSON.stringify(listFiles(path.join(ASSETS, 'models'), '.zip').filter((f) => !f.includes('/')).sort()),
  listBuiltinMotions: () => JSON.stringify(listFiles(path.join(ASSETS, 'motions'), '.vmd').sort()),
  hasOverlayPermission: () => true,
  requestOverlayPermission: () => true,
  startPet: () => startPet(),
  stopPet: () => { stopPet(); return true; },
  isPetRunning: () => !!(petWin && !petWin.isDestroyed()),
  openApp: () => { openApp(); return true; },
  petWalk: (dx) => { walkBy(+dx); return true; },
  petWalkFor: (sec, dir) => { walkFor(+sec, +dir); return true; },
  petHop: (height, up, top, fall, land) => { if (!canHop()) return false; setImmediate(() => hop(+height, +up, +top, +fall, +land)); return true; },
  setPetWalkSpeed: (k) => { walkSpeedK = Math.min(5, Math.max(0.2, +k || 1)); return true; },
  petSettle: () => { settle(); return true; },
  setPetGravity: (k) => { gravityScale = Math.min(3, Math.max(0.05, +k || 1)); return true; },
  openImeHelper: () => true,
  imeHelperOn: () => false,
  setRefreshRate: () => true,
  savePng: (base64, name) => {
    const dir = path.join(app.getPath('pictures'), 'MMDPet');
    const safe = String(name).replace(/[^\w.-]/g, '_') + '.png';
    try {
      fs.mkdirSync(dir, { recursive: true });
      fs.writeFileSync(path.join(dir, safe), Buffer.from(String(base64), 'base64'));
      shell.showItemInFolder(path.join(dir, safe));
      return path.join(dir, safe);
    } catch (e) { return '儲存失敗：' + e.message; }
  },
};

ipcMain.on('android', (e, name, args) => {
  const f = api[name];
  try { e.returnValue = f ? f(...(args || [])) : false; } catch (err) { console.error(name, err); e.returnValue = false; }
});

// ------------------------------------------------------------ 系統匣、開機自動啟動

function iconPath() {
  const p = path.join(__dirname, 'icon.png');
  return fs.existsSync(p) ? p : undefined;
}

function updateTray() {
  if (!tray) return;
  const running = !!(petWin && !petWin.isDestroyed());
  const login = app.getLoginItemSettings().openAtLogin;
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: '設定…', click: openApp },
    { label: running ? '隱藏桌寵' : '顯示桌寵', click: () => (running ? stopPet() : startPet()) },
    { label: '桌寵回到螢幕右下角', enabled: running, click: resetPosition },
    { type: 'separator' },
    { label: '開機時自動啟動', type: 'checkbox', checked: login, click: (m) => { app.setLoginItemSettings({ openAtLogin: m.checked, args: ['--hidden'] }); } },
    { type: 'separator' },
    { label: '結束', click: () => { quitting = true; app.quit(); } },
  ]));
}

function resetPosition() {
  if (!petWin) return;
  stopMotion();
  const wa = screen.getPrimaryDisplay().workArea, { w } = petSize();
  pos.x = wa.x + wa.width - w - 8; pos.y = wa.y + wa.height - petSize().h - (+opt('floorLift', FLOOR_LIFT) || 0);
  petWin.setBounds({ x: Math.round(pos.x), y: Math.round(pos.y), ...(({ w: width, h: height }) => ({ width, height }))(petSize()) });
  winState.x = pos.x; winState.y = pos.y; saveWinState();
}

// ------------------------------------------------------------ 啟動

app.on('second-instance', () => openApp());
app.on('window-all-closed', () => { /* 留在系統匣 */ });
app.on('before-quit', () => { quitting = true; });

app.whenReady().then(() => {
  protocol.handle('app', (req) => {
    const u = new URL(req.url);
    const rel = decodeURIComponent(u.pathname).replace(/^\/+/, '');
    const file = path.normalize(path.join(__dirname, rel));
    if (!file.startsWith(ASSETS + path.sep)) return new Response('not found', { status: 404 });
    if (!fs.existsSync(file)) return new Response('not found', { status: 404 });
    if (file.endsWith('.wasm')) return new Response(fs.readFileSync(file), { headers: { 'content-type': 'application/wasm' } });
    return net.fetch(pathToFileURL(file).toString());
  });
  loadSettingsFile();
  winState = readJson(stateFile(), {});
  const icon = iconPath();
  tray = new Tray(icon ? nativeImage.createFromPath(icon).resize({ width: 16, height: 16 }) : nativeImage.createEmpty());
  tray.setToolTip('MMD 桌寵');
  tray.on('click', openApp);
  updateTray();
  const hidden = process.argv.includes('--hidden');
  if (winState.running !== false) startPet();
  if (!hidden && (!winState.opened || winState.running === false)) openApp();
  winState.opened = true; saveWinState();
});

// 開發測試用：MMDPET_TEST=測試腳本路徑 時載入（一般使用不會執行）
if (process.env.MMDPET_TEST) {
  app.whenReady().then(() => require(path.resolve(process.env.MMDPET_TEST))({
    api, send, pos, startPet, stopPet, openApp, settle, walkFor, startFly, floorY, area,
    pet: () => petWin, app: () => appWin, state: () => ({ mode, hit, touching, pos: { ...pos } }),
    pointer: (ev) => ipcMain.emit('pet-pointer', { sender: petWin.webContents }, ev),
  }));
}
