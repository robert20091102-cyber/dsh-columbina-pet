import { Viewer } from './viewer.js';
import { native } from './native.js';
import * as vfs from './vfs.js';
import { MENU_ACTIONS, JUMP } from './actions.js';
import { NORMAL_JUMP, NORMAL_WALK_SPEED } from './normal-motion.js';
import { DEFAULT_ARM, COLUMBINA_ARM } from './stance.js';
import * as mot from './motions.js';
import { LINES, LINE_KINDS, APP_KIND_NAMES, customLinesFor, customAppLines, appTargetName, greeting, pick, appReaction } from './lines.js';

const params = new URLSearchParams(location.search);
const MODE = params.get('mode') === 'pet' ? 'pet' : 'app';
document.body.classList.add('mode-' + MODE);

const $ = (s, el = document) => el.querySelector(s);
const h = (tag, attrs = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else if (v !== false && v != null) el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat()) if (c != null && c !== false) el.append(c.nodeType ? c : document.createTextNode(c));
  return el;
};

let settings = native.loadSettings();
const statusEl = $('#status');
const setStatus = (t) => { statusEl.textContent = t || ''; statusEl.hidden = !t; };
const viewer = new Viewer($('#view'), { mode: MODE, onStatus: setStatus });
// 桌寵模式的跳躍由視窗本身往上跳（不會被視窗邊緣切到，頭髮裙子的物理也會跟著飄）
if (MODE === 'pet') {
  viewer.onHop = () => {
    const J = viewer.stanceStyle ? JUMP : NORMAL_JUMP; // 普通角色跳得較快、較高
    return native.petHop(Math.round(viewer.canvas.clientHeight / 1.1 * J.height * viewer.jumpK), J); // 跳躍幅度：每個模型各自設定
  };
}

/** 目前模型套用的動作風格：columbina | normal（「自動」時哥倫比婭模型用哥倫比婭風格，其他角色用普通角色） */
function motionStyle() {
  const s = settings.motionStyle || 'auto';
  if (s === 'columbina' || s === 'normal') return s;
  return viewer.isColumbina ? 'columbina' : 'normal';
}
viewer.setSettings(viewerSettings());
window.viewer = viewer;

/** 目前模型的手臂與跳躍設定（每個模型各自儲存；沒設定過的用預設值，哥倫比婭的手肘預設稍微往內收） */
function armPose() {
  const base = viewer.isColumbina ? COLUMBINA_ARM : DEFAULT_ARM;
  return { ...base, ...((settings.armPoses || {})[modelKey()] || {}) };
}
function setArmPose(patch) {
  const all = { ...(settings.armPoses || {}) };
  if (patch) all[modelKey()] = { ...(all[modelKey()] || {}), ...patch }; else delete all[modelKey()];
  settings.armPoses = all;
} // 除錯用

function viewerSettings() {
  return {
    style: settings.style, outline: settings.outline, outlineScale: settings.outlineScale,
    physics: settings.physics, fps: MODE === 'pet' ? settings.petFps : settings.fps, quality: settings.quality,
    adaptive: settings.adaptiveRes !== false,
  };
}
function save() {
  native.saveSettings(settings);
  viewer.setSettings(viewerSettings());
}
const modelKey = () => (settings.model ? settings.model.id + '|' + settings.model.variant : '');

// ------------------------------------------------------------ 模型來源

const builtinCache = new Map(); // id → {name, variants}（只有清單，不含檔案）
const builtinMissing = new Set();
let builtinLoaded = null; // 目前載入的內建模型 {id, files}：一次只解壓一個，省記憶體
let builtinBytes = null; // 剛列清單時抓到的 zip（接著就要載入同一個時不必再抓一次）
const fetchBuiltin = async (name) => {
  if (builtinBytes && builtinBytes.name === name) { const u8 = builtinBytes.u8; builtinBytes = null; return u8; }
  const res = await fetch('../models/' + encodeURIComponent(name));
  return res.ok ? new Uint8Array(await res.arrayBuffer()) : null;
};
async function builtinModels(onlyId = null) {
  const out = [];
  for (const name of native.listBuiltinModels()) {
    const id = 'builtin:' + name;
    if (onlyId && id !== onlyId) continue;
    if (builtinMissing.has(id)) continue;
    if (!builtinCache.has(id)) {
      try {
        const u8 = await fetchBuiltin(name);
        if (!u8) { builtinMissing.add(id); continue; } // 網頁版沒有內建模型，之後不再重抓
        if (onlyId) builtinBytes = { name, u8 };
        const base = name.replace(/\.zip$/i, '');
        const rec = vfs.peekZip(u8, base);
        if (!rec) { builtinMissing.add(id); continue; }
        // 檔名是中文（例如「桑多涅.zip」）時用檔名當顯示名稱：模型內的名稱常是英文或代號
        if (/[^\x00-\x7f]/.test(base)) rec.name = base;
        builtinCache.set(id, rec);
      } catch (e) { console.warn(e); continue; }
    }
    const r = builtinCache.get(id);
    out.push({ id, name: r.name, variants: r.variants, builtin: true });
  }
  return out;
}
async function allModels() {
  return [...(await builtinModels()), ...(await vfs.listModels())];
}
async function modelFiles(id) {
  if (id.startsWith('builtin:')) {
    if (builtinLoaded && builtinLoaded.id === id) return builtinLoaded.files;
    builtinLoaded = null;
    setStatus('解壓內建模型…');
    const u8 = await fetchBuiltin(id.slice(8));
    if (!u8) return null;
    const rec = vfs.buildModelRecord(vfs.unpackZip(u8), '');
    if (!rec) return null;
    builtinLoaded = { id, files: rec.files };
    return rec.files;
  }
  return vfs.getModelFiles(id);
}

let loadSeq = 0;
let lastLoad = null;
async function loadCurrent() {
  const seq = ++loadSeq;
  // 已選的是使用者導入的模型時，不必解壓內建模型（省記憶體，桌寵模式尤其重要）
  const imported = await vfs.listModels();
  const sel0 = settings.model;
  let models = sel0 && imported.some((m) => m.id === sel0.id) ? imported : null;
  // 已選的是內建模型時只讀那一個的清單（其他內建模型等到 App 的模型頁才列出）
  if (!models && sel0 && sel0.id.startsWith('builtin:')) {
    const one = await builtinModels(sel0.id);
    if (one.length) models = [...one, ...imported];
  }
  if (!models) models = [...(await builtinModels()), ...imported];
  if (seq !== loadSeq) return;
  let sel = settings.model;
  let m = sel && models.find((x) => x.id === sel.id);
  if (!m && models.length) {
    m = models[0];
    sel = settings.model = { id: m.id, variant: m.variants[0].path };
    if (MODE === 'app') save();
  }
  if (!m) { setStatus(MODE === 'app' ? '' : '尚未導入模型'); viewer.unload(); lastLoad = null; return null; }
  if (!m.variants.some((v) => v.path === sel.variant)) sel.variant = m.variants[0].path;
  const key = sel.id + '|' + sel.variant;
  if (lastLoad && lastLoad.key === key) return lastLoad;
  setStatus('載入 ' + m.name + '…');
  try {
    const files = await modelFiles(m.id);
    if (seq !== loadSeq) return null;
    const info = await viewer.load(files, sel.variant);
    viewer.setMorphOverrides((settings.morphs || {})[key]);
    lastLoad = { key, model: m, ...info };
    if (info.missing.length) console.warn('找不到貼圖', info.missing);
    applyPhysicsSettings();
    viewer.setOuterHidden(settings.hideOuter);
    viewer.setHeadShown(settings.showHead !== false);
    await applyStandPose();
    if (MODE === 'pet' && settings.petMotion) playStoredMotion(settings.petMotion, true);
    return lastLoad;
  } catch (e) {
    console.error(e);
    setStatus('');
    native.toast('模型載入失敗：' + (e.message || e));
    lastLoad = null;
    return null;
  } finally {
    if (seq === loadSeq) setStatus('');
  }
}

// ------------------------------------------------------------ 動作庫

let builtinMotionCache = null;
let importedMotionCache = [];
/** 內建動作（assets/motions/） */
function builtinMotionList() {
  if (!builtinMotionCache) builtinMotionCache = mot.builtinMotions(native.listBuiltinMotions());
  return builtinMotionCache;
}
/** 全部動作：內建 + 使用者導入 */
async function allMotions() {
  const imported = (await vfs.listMotions()).map((m) => ({ ...m, ...mot.describeMotion(m.name), gesture: true, builtin: false }));
  importedMotionCache = imported;
  return [...builtinMotionList(), ...imported];
}
async function motionBlob(id) {
  if (id.startsWith('builtin:')) {
    const res = await fetch('../motions/' + id.slice(8).split('/').map(encodeURIComponent).join('/'));
    return res.ok ? res.blob() : null;
  }
  return vfs.getMotion(id);
}
/** 加入選單 / 自動動作的手勢 id */
function gestureIds() {
  // 網頁版沒有內建動作：使用者導入、檔名認得的動作也預設加入選單
  return settings.gestures || mot.defaultGestures([...builtinMotionList(), ...importedMotionCache]);
}
async function gestureList() {
  const all = await allMotions();
  const ids = gestureIds();
  return ids.map((id) => all.find((m) => m.id === id)).filter(Boolean);
}

async function playStoredMotion(id, loop = true) {
  try {
    const blob = await motionBlob(id);
    if (!blob) return;
    await viewer.playMotion(blob, { loop, key: id });
  } catch (e) { native.toast('動作載入失敗：' + (e.message || e)); }
}

/** 播放一次性手勢；回傳該動作資訊（失敗回傳 null） */
async function playGesture(m, onEnd) {
  if (!viewer.mesh) return null;
  try {
    const blob = await motionBlob(m.id);
    const clip = blob && (await viewer.loadClip(blob, m.id));
    if (!clip) return null;
    const meta = m.meta || {};
    return viewer.playGesture(clip, { expr: meta.expr, eyes: meta.eyes, key: m.id, onEnd, upperOnly: !!m.meta && viewer.stanceStyle }) ? m : null;
  } catch (e) {
    console.warn(e);
    native.toast('動作載入失敗：' + (e.message || e));
    return null;
  }
}

/** 以內建「初始站立」作為待機姿勢 */
/** 目前生效的重力倍率：使用者沒設定時，哥倫比婭（引力較弱）0.6×，其他模型 1× */
function gravityScale() {
  if (settings.gravityScale != null) return settings.gravityScale;
  return viewer.isColumbina ? 0.6 : 1;
}
/** 衣物的重力倍率：使用者沒設定時，哥倫比婭的衣服像遊戲裡一樣輕飄（0.45×），其他模型照原本 */
function clothGravity() {
  if (settings.clothGravity != null) return settings.clothGravity;
  return viewer.isColumbina ? 0.45 : 1;
}
/** 重力、漣漪、走路浮空等設定套用到模型與桌寵視窗 */
function applyPhysicsSettings() {
  const g = gravityScale();
  viewer.setGravity(settings.physGravity !== false ? g : 1);
  viewer.ripples.enabled = settings.ripples !== false;
  viewer.walkFloat = settings.walkFloat !== false;
  viewer.turnTime = +settings.turnTime || 0.8;
  viewer.setPhysTune({ clothK: clothGravity(), sleeveFollow: settings.sleeveFollow !== false });
  if (MODE === 'pet') native.setPetGravity(g);
}

async function applyStandPose() {
  const style = motionStyle() === 'columbina';
  // 桌寵散步的速度跟著步伐（普通角色走得比較快）
  native.setPetWalkSpeed(style ? 1 : NORMAL_WALK_SPEED);
  if (viewer.stanceStyle !== style) { viewer.stanceStyle = style; viewer.standClip = undefined; }
  // 這個模型的手臂位置與跳躍幅度（走路、待機等程序動作，VMD 動作不受影響）
  const arm = armPose();
  if (JSON.stringify(viewer.armPose) !== JSON.stringify(arm)) {
    const sameHands = viewer.armPose && ['armAngle', 'armFwd', 'armBend', 'elbowIn'].every((k) => viewer.armPose[k] === arm[k]);
    viewer.armPose = arm;
    if (!sameHands) viewer.standClip = undefined;
  }
  let clip = null;
  if (settings.standPose) {
    const list = builtinMotionList().length ? builtinMotionList() : await allMotions();
    const m = mot.STAND_POSES.map((n) => list.find((x) => x.name === n)).find(Boolean);
    if (m) {
      try { const blob = await motionBlob(m.id); clip = blob && (await viewer.loadClip(blob, m.id)); } catch (e) { console.warn(e); }
    }
  }
  if (viewer.standClip !== clip) viewer.setStandPose(clip);
}

/** 內建動作的出處說明（目前不在 App 中顯示，之後另行處理） */
function motionCredits() {
  const folders = new Set(builtinMotionList().map((m) => m.folder));
  return [...folders].map((f) => mot.CREDITS[f]).filter(Boolean);
}

// ------------------------------------------------------------ 桌寵模式

function initPet() {
  const fx = $('#fx');
  const bubbleEl = $('#bubble');
  const menuEl = $('#menu');
  const hearts = ['♡', '♪', '☆', '✧', '☾'];
  let lastInteract = Date.now();
  let lonelySaid = false;
  let nextAuto = Date.now() + 20000 + Math.random() * 30000;
  let nextWalk = Date.now() + 15000 + Math.random() * 30000;
  let nextChat = Date.now() + 45000 + Math.random() * 60000;
  let lastHour = new Date().getHours();
  let bubbleTimer = 0;

  const sleeping = () => viewer.state && viewer.state.name === 'sleep';
  const busy = () => viewer.state && viewer.state.name !== 'sleep';

  function say(text, ms = 3200) {
    if (!settings.bubbles || !text) return;
    bubbleEl.textContent = text;
    bubbleEl.classList.add('show');
    clearTimeout(bubbleTimer);
    bubbleTimer = setTimeout(() => bubbleEl.classList.remove('show'), ms);
  }
  /**
   * 挑一句台詞：這個場合有自訂台詞時，六成機率說自訂的（開了「只說自訂台詞」就一定說自訂的），
   * 否則說內建的。builtin 可以是陣列或單一句。
   */
  function line(kind, builtin) {
    const mine = customLinesFor(settings.customLines, kind, settings.model && settings.model.id);
    const base = Array.isArray(builtin) ? builtin : builtin ? [builtin] : [];
    if (mine.length && (settings.customOnly || !base.length || Math.random() < 0.6)) return pick(mine);
    return base.length ? pick(base) : '';
  }
  function particle(text, x, y, cls = 'heart') {
    const s = h('span', { class: cls }, text);
    s.style.left = x + 'px';
    s.style.top = y + 'px';
    fx.append(s);
    setTimeout(() => s.remove(), 1800);
  }
  function wakeUp() {
    if (!sleeping()) return false;
    viewer.setState(null);
    viewer.play('wake');
    say(line('wake', LINES.wake));
    return true;
  }
  function touched() {
    lastInteract = Date.now();
    lonelySaid = false;
  }
  function doAction(key) {
    if (viewer.play(key)) say(LINES.action[key]);
  }
  let gestures = [];
  const refreshGestures = async () => { gestures = await gestureList(); buildMenu(); };
  /** 隨機動作：VMD 手勢 + 歪頭 */
  async function randomAction(talk = 1) {
    if (viewer.state && viewer.state.name === 'walk') { viewer.tap(); return; }
    const pool = [...gestures.map((g) => ({ g })), ...MENU_ACTIONS.map((a) => ({ a }))];
    const it = pick(pool);
    if (!it) return;
    if (it.a) { if (viewer.play(it.a.key) && Math.random() < talk) say(LINES.action[it.a.key]); return; }
    await doGesture(it.g, talk);
  }
  async function doGesture(g, talk = 1) {
    const ok = await playGesture(g);
    if (ok && g.meta && g.meta.line && Math.random() < talk) setTimeout(() => say(pick(g.meta.line)), 500);
  }
  const gestureByKey = (k) => gestures.find((g) => g.meta && g.meta.key === k);

  /** 散步：有設定時長就走那麼久（±25%，碰到螢幕邊緣轉身）；自動則隨機走 autoDp 的距離 */
  function startWalk(autoDp) {
    const sec = +settings.walkTime || 0;
    if (sec > 0) native.petWalkFor(sec * (0.75 + Math.random() * 0.5), 0);
    else native.petWalk((Math.random() < 0.5 ? -1 : 1) * autoDp);
  }

  // ---- 長按選單
  let menuItems = [];
  function buildMenu() {
    menuItems = [
      ...MENU_ACTIONS.map((a) => ({ icon: a.icon, label: a.label, run: () => doAction(a.key) })),
      ...gestures.slice(0, 11).map((g) => ({ icon: g.icon, label: g.label, run: () => doGesture(g) })),
      { icon: '🚶', label: '散步', run: () => startWalk(100 + Math.random() * 120) },
      { icon: '💤', label: '睡覺', run: () => { viewer.setState('sleep'); say(line('sleep', LINES.sleep)); } },
      { icon: '🔄', label: '重置動作', run: () => { viewer.resetMotion(); native.petSettle(); } },
      { icon: '⚙', label: '打開 App', run: () => native.openApp() },
      { icon: '✕', label: '關閉桌寵', run: () => native.stopPet() },
    ];
    menuEl.replaceChildren(...menuItems.map((it, i) => h('button', { 'data-i': i }, h('b', {}, it.icon), it.label)));
  }
  buildMenu();
  refreshGestures();
  const menuOpen = () => menuEl.classList.contains('show');
  const closeMenu = () => menuEl.classList.remove('show');

  // Windows 版：主程序問「滑鼠下面是不是角色」（選單、對話氣泡也算），不是的話點擊會穿透到後面的視窗
  window.__petHit = async (x, y) => {
    const el = document.elementFromPoint(x, y);
    if (el && el.closest('#menu.show, #bubble.show')) return true;
    return viewer.probeAlpha(x, y);
  };
  window.hostMessage = (msg) => {
    switch (msg.type) {
      case 'settings': {
        const prevKey = modelKey();
        const prevMotion = settings.petMotion;
        const prevGest = JSON.stringify(settings.gestures);
        const standKey = () => [settings.standPose, settings.motionStyle, JSON.stringify((settings.armPoses || {})[modelKey()])].join('|');
        const prevStand = standKey();
        settings = native.loadSettings();
        viewer.setSettings(viewerSettings());
        if (modelKey() !== prevKey) loadCurrent();
        else {
          viewer.setMorphOverrides((settings.morphs || {})[modelKey()]);
          if (prevMotion !== settings.petMotion) {
            if (settings.petMotion) playStoredMotion(settings.petMotion, true); else viewer.stopMotion();
          }
          if (prevStand !== standKey()) applyStandPose();
        }
        if (prevGest !== JSON.stringify(settings.gestures)) refreshGestures();
        applyPhysicsSettings();
        viewer.setOuterHidden(settings.hideOuter);
        viewer.setHeadShown(settings.showHead !== false);
        break;
      }
      case 'tap': {
        touched();
        if (menuOpen()) {
          const el = document.elementFromPoint(msg.x, msg.y);
          const btn = el && el.closest('button');
          closeMenu();
          if (btn) menuItems[+btn.dataset.i].run();
          break;
        }
        if (wakeUp()) break;
        if (viewer.top) { say(line('tap', LINES.tap)); break; }
        if (viewer.hitHead(msg.x, msg.y)) {
          if (viewer.play('pat')) say(line('pat', LINES.pat));
          particle('♡', msg.x, Math.max(16, msg.y - 24));
          break;
        }
        particle(hearts[(Math.random() * hearts.length) | 0], msg.x, Math.max(16, msg.y - 20));
        if (Math.random() < 0.45) {
          viewer.tap(msg.x / innerWidth, msg.y / innerHeight);
          if (Math.random() < 0.6) say(line('tap', LINES.tap));
        } else {
          randomAction(0.7);
        }
        break;
      }
      case 'longpress': touched(); wakeUp(); menuEl.classList.add('show'); break;
      case 'dragStart':
        touched(); closeMenu();
        if (sleeping()) say(line('wake', LINES.wake));
        viewer.setState('held');
        if (Math.random() < 0.3) say(line('held', LINES.held), 2000);
        break;
      case 'drag': viewer.drag(msg.dx, msg.dy); break;
      case 'offset': { // 視窗卡在螢幕邊緣時，模型在視窗裡往外移（對話氣泡跟著移，但留在視窗內）
        viewer.setViewShift(msg.x, msg.y);
        const bw = bubbleEl.offsetWidth || 0;
        const mx = Math.max(0, (innerWidth - bw) / 2 - 2);
        bubbleEl.style.marginLeft = Math.max(-mx, Math.min(mx, msg.x)) + 'px';
        bubbleEl.style.marginTop = Math.max(0, Math.min(innerHeight * 0.5, msg.y)) + 'px';
        break;
      }
      case 'dragEnd': if (viewer.state && viewer.state.name === 'held') viewer.setState(null); break;
      case 'fly': viewer.setState('fly'); say(line('thrown', LINES.thrown), 1500); break;
      case 'flyEnd': viewer.setState(null); break;
      // 鍵盤彈出 / 收起：輕輕飄上去（或飄回原位）
      case 'float': if (!viewer.state || viewer.state.name === 'walk' || viewer.state.name === 'sleep') viewer.setState('float'); break;
      case 'floatEnd': if (viewer.state && viewer.state.name === 'float') viewer.setState(null); break;
      case 'land':
        viewer.setState(null); viewer.play('land');
        if (Math.random() < 0.5) {
          say(line('land', LINES.land));
          const g = gestureByKey('gloomy');
          if (g && Math.random() < 0.5) setTimeout(() => { if (!viewer.busy) playGesture(g); }, 800);
        }
        break;
      case 'walk':
        viewer.setState('walk', { dir: msg.dir });
        if (Math.random() < 0.25) say(line('walk', LINES.walk), 2000);
        break;
      case 'walkTurn': if (viewer.state && viewer.state.name === 'walk') viewer.state.dir = msg.dir; break; // 走到螢幕邊緣轉身
      case 'walkEnd': if (viewer.state && viewer.state.name === 'walk') viewer.setState(null); break;
      case 'battery': {
        if (!settings.battery) break;
        const f = LINES.battery[msg.event];
        if (f) {
          wakeUp(); say(f(msg.level), 4500);
          const g = gestureByKey(msg.event === 'full' ? 'heart' : msg.event === 'low' ? 'gloomy' : '');
          if (g && !viewer.busy) playGesture(g);
        }
        break;
      }
      case 'appOpen': reactToApp(msg); break;
      case 'pause': viewer.paused = true; break;
      case 'resume': viewer.paused = false; viewer.clock.getDelta(); break;
    }
  };

  // ---- 開啟其他 App 時的反應（輔助功能服務只告訴我們 App 名稱與類型）
  let nextAppReact = 0;
  function reactToApp(m) {
    if (settings.appReact === false || viewer.paused || !viewer.mesh || menuOpen()) return;
    const now = Date.now();
    touched(); // 使用者正在用手機：不算閒置
    // 自訂台詞：指定這個 App 的一定說（間隔只要 5 秒）；指定這類 App 的優先（約七成五），沒指定 App 的照一般規則（約六成）
    const mine = customAppLines(settings.customLines, m, settings.model && settings.model.id);
    if (now < nextAppReact - (mine.byPkg.length ? 15000 : 0) || sleeping() || busy() || viewer.action || viewer.top) return;
    let r = appReaction(m);
    if (mine.byPkg.length) r = { act: (r && r.act) || 'tap', line: pick(mine.byPkg) };
    else if (mine.byKind.length || mine.any.length) {
      const pool = [...mine.byKind, ...mine.any];
      const k = mine.byKind.length ? 0.75 : 0.6;
      if (!r) { if (mine.byKind.length || Math.random() < 0.4) r = { act: 'tap', line: pick(pool) }; }
      else if (settings.customOnly || Math.random() < k) r = { ...r, line: pick(pool) };
    }
    if (!r) return;
    nextAppReact = now + 20000; // 連續切換 App 時不要一直說話
    say(r.line, 3500);
    if (r.act === 'jump') viewer.play('jump');
    else if (r.act && r.act.startsWith('gesture:')) {
      const g = gestureByKey(r.act.slice(8));
      if (g) playGesture(g); else viewer.tap(0.5, 0.35);
    } else viewer.tap(0.5, 0.35);
  }

  // ---- 自主行為：每秒檢查一次
  setInterval(() => {
    if (viewer.paused || !viewer.mesh || menuOpen()) return;
    const now = Date.now();
    const hr = new Date().getHours();
    if (hr !== lastHour) {
      lastHour = hr;
      if (settings.hourly) { wakeUp(); say(LINES.hourly(hr), 4500); }
    }
    if (busy() || viewer.action || viewer.top) return;
    if (sleeping()) {
      if (Math.random() < 0.4) particle('z', innerWidth * (0.6 + Math.random() * 0.15), innerHeight * 0.12, 'zzz');
      return;
    }
    const idleMs = now - lastInteract;
    if (settings.sleepAfter > 0 && idleMs > settings.sleepAfter * 60000) {
      viewer.setState('sleep');
      say(line('sleep', LINES.sleep));
      return;
    }
    if (!lonelySaid && idleMs > 3 * 60000 && Math.random() < 0.02) { lonelySaid = true; say(line('lonely', LINES.lonely)); }
    // 隨機閒聊：只有設定了「隨機閒聊」的自訂台詞才會說（大約每 1～3 分鐘一句）
    if (now > nextChat) {
      nextChat = now + 60000 + Math.random() * 120000;
      if (settings.bubbles && customLinesFor(settings.customLines, 'chat', settings.model && settings.model.id).length) { say(line('chat'), 4000); return; }
    }
    if (settings.petWalk && now > nextWalk) {
      nextWalk = now + 25000 + Math.random() * 45000;
      startWalk((60 + Math.random() * 180) * (viewer.stanceStyle ? 1 : 1.6));
      return;
    }
    if (settings.autoActions && now > nextAuto) {
      nextAuto = now + 25000 + Math.random() * 50000;
      randomAction(0.4);
    }
  }, 1000);

  return () => say(line('greet', greeting()));
}

// ------------------------------------------------------------ App 介面

const STYLE_NAMES = [['mmd', 'MMD 原版'], ['cel', '三渲二'], ['flat', '平面 2D']];
const PANEL_NAMES = { 1: '眉', 2: '眼', 3: '口', 4: '其他' };
/** 不在「表情」頁顯示的表情：摘眼罩改用「模型」頁的開關，脫鞋不提供 */
const HIDDEN_MORPH_RE = /^(mask|shoes) ?off$/i;

/**
 * 防誤觸的滑桿：手指要左右拖動才會調整（以拖動的距離改變數值，不會跳到點下去的位置），
 * 上下滑動則照常捲動面板；點一下不會改變數值。
 */
function guardRange(input) {
  const wrap = h('div', { class: 'range' }, input);
  let st = null;
  const end = (commit) => {
    if (st && st.drag && commit) input.dispatchEvent(new Event('change'));
    st = null;
    wrap.classList.remove('drag');
  };
  wrap.addEventListener('pointerdown', (e) => {
    if (e.button > 0) return;
    st = { id: e.pointerId, x: e.clientX, y: e.clientY, v: +input.value, drag: false };
  });
  wrap.addEventListener('pointermove', (e) => {
    if (!st || e.pointerId !== st.id) return;
    const dx = e.clientX - st.x, dy = e.clientY - st.y;
    if (!st.drag) {
      if (Math.abs(dy) > 8 && Math.abs(dy) >= Math.abs(dx)) { st = null; return; } // 上下：交給面板捲動
      if (Math.abs(dx) < 8 || Math.abs(dx) < Math.abs(dy) * 1.3) return;
      st.drag = true; st.x = e.clientX;
      wrap.classList.add('drag');
      try { wrap.setPointerCapture(e.pointerId); } catch (_) { }
    }
    const min = +input.min, max = +input.max, step = +input.step || 1;
    const w = input.getBoundingClientRect().width || 1;
    let v = st.v + ((e.clientX - st.x) / w) * (max - min);
    v = Math.min(max, Math.max(min, Math.round((v - min) / step) * step + min));
    v = +v.toFixed(6);
    if (+input.value !== v) { input.value = v; input.dispatchEvent(new Event('input')); }
  });
  wrap.addEventListener('pointerup', () => end(true));
  wrap.addEventListener('pointercancel', () => end(true));
  return wrap;
}

/** 面板右側的捲動滾輪：拖動滑塊（或點軌道）捲動設定面板，手指不必碰到設定內容 */
function initScroller(panel) {
  const track = $('#scroller'), thumb = $('#thumb');
  if (!track || !thumb) return;
  const update = () => {
    const H = panel.scrollHeight, h0 = panel.clientHeight, th = track.clientHeight;
    const scrollable = H > h0 + 2;
    track.classList.toggle('off', !scrollable);
    if (!scrollable) return;
    const size = Math.max(40, th * h0 / H);
    thumb.style.height = size + 'px';
    thumb.style.transform = `translateY(${(th - size) * panel.scrollTop / (H - h0)}px)`;
  };
  panel.addEventListener('scroll', update, { passive: true });
  new ResizeObserver(update).observe(panel);
  new MutationObserver(() => requestAnimationFrame(update)).observe(panel, { childList: true, subtree: true });
  let drag = null;
  const scrollTo = (clientY) => {
    const r = track.getBoundingClientRect();
    const size = thumb.offsetHeight;
    const k = Math.min(1, Math.max(0, (clientY - r.top - drag.grab) / Math.max(1, r.height - size)));
    panel.scrollTop = k * (panel.scrollHeight - panel.clientHeight);
  };
  track.addEventListener('pointerdown', (e) => {
    const tr = thumb.getBoundingClientRect();
    const onThumb = e.clientY >= tr.top && e.clientY <= tr.bottom;
    // 按在滑塊上：保持按住的位置；按在軌道上：滑塊中心移到手指處
    drag = { grab: onThumb ? e.clientY - tr.top : thumb.offsetHeight / 2 };
    track.classList.add('drag');
    try { track.setPointerCapture(e.pointerId); } catch (_) { }
    scrollTo(e.clientY);
    e.preventDefault();
  });
  track.addEventListener('pointermove', (e) => { if (drag) scrollTo(e.clientY); });
  const stop = () => { drag = null; track.classList.remove('drag'); };
  track.addEventListener('pointerup', stop);
  track.addEventListener('pointercancel', stop);
  update();
}

function initApp() {
  const sheet = $('#sheet');
  const tabs = $('#tabs');
  const body = $('#panel');
  let current = 'model';
  const panels = { model: '模型', style: '渲染', motion: '動作', morph: '表情', pet: '桌寵' };
  if (!native.available) delete panels.pet; // 網頁版（iOS 等）不能懸浮在其他 App 上，沒有桌寵
  for (const [k, label] of Object.entries(panels)) {
    tabs.append(h('button', {
      'data-tab': k,
      onclick: () => {
        if (current === k && !sheet.classList.contains('collapsed')) sheet.classList.add('collapsed');
        else { sheet.classList.remove('collapsed'); current = k; render(); }
      },
    }, label));
  }
  // ---- 介面排列：上下（設定面板蓋在畫面下方）或左右（設定面板在一側，模型檢視在另一側）
  let side = null; // null | 'right' | 'left'
  const syncInset = () => {
    const ins = side ? 0 : Math.min(sheet.offsetHeight, innerHeight * 0.6);
    viewer.setInset(ins);
    document.body.style.setProperty('--inset', ins + 'px');
    document.body.style.setProperty('--side-w', side ? sheet.offsetWidth + 'px' : '0px');
  };
  const applyLayout = () => {
    const l = settings.layout || 'auto';
    side = l === 'right' || l === 'left' ? l : l === 'auto' && innerWidth >= 700 && innerWidth > innerHeight * 1.15 ? 'right' : null;
    document.body.classList.toggle('side', !!side);
    document.body.classList.toggle('side-right', side === 'right');
    document.body.classList.toggle('side-left', side === 'left');
    syncInset();
  };
  applyLayout();
  window.addEventListener('resize', applyLayout);
  new ResizeObserver(syncInset).observe(sheet);
  sheet.addEventListener('transitionend', syncInset);

  // ---- 縮放與移動按鈕（按住會連續動作）
  const pad = $('#viewctl');
  const padBtn = (label, title, fn) => {
    if (!fn) return h('button', { class: 'blank', tabindex: -1 });
    const b = h('button', { title }, label);
    let t1 = 0, t2 = 0;
    const stop = () => { clearTimeout(t1); clearInterval(t2); };
    b.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      stop();
      fn(1);
      t1 = setTimeout(() => { t2 = setInterval(() => fn(0.35), 40); }, 320);
      try { b.setPointerCapture(e.pointerId); } catch (_) { }
    });
    for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(ev, stop);
    return b;
  };
  const PAN = 0.06;
  pad.append(
    padBtn('＋', '放大', (k) => viewer.zoomView(Math.pow(0.88, k))),
    padBtn('▲', '模型往上', (k) => viewer.panView(0, PAN * k)),
    padBtn('－', '縮小', (k) => viewer.zoomView(Math.pow(1 / 0.88, k))),
    padBtn('◀', '模型往左', (k) => viewer.panView(-PAN * k, 0)),
    padBtn('⟲', '重置視角', () => { viewer.controls.userMoved = false; viewer.frameCamera(true); }),
    padBtn('▶', '模型往右', (k) => viewer.panView(PAN * k, 0)),
    padBtn(),
    padBtn('▼', '模型往下', (k) => viewer.panView(0, -PAN * k)),
    padBtn());
  pad.hidden = settings.viewPad === false;
  window.onBack = () => {
    if (!sheet.classList.contains('collapsed')) { sheet.classList.add('collapsed'); return true; }
    return false;
  };

  const fileInput = h('input', {
    type: 'file', multiple: true, hidden: true,
    // iOS（網頁版）不認得 .pmx / .vmd 的檔案類型，限制類型會讓它們在選檔畫面變灰，所以不限制
    accept: native.available ? '.zip,.pmx,.pmd,.vmd,.png,.jpg,.jpeg,.bmp,.tga,.spa,.sph,.dds,image/*,application/zip,application/octet-stream' : null,
    onchange: async () => {
      const files = [...fileInput.files];
      fileInput.value = '';
      if (!files.length) return;
      try {
        const res = await vfs.importFiles(files, setStatus);
        setStatus('');
        native.toast(`已導入 ${res.models.length} 個模型、${res.motions.length} 個動作`);
        if (res.models.length) {
          const recs = await vfs.listModels();
          const m = recs.find((r) => r.id === res.models[0]);
          settings.model = { id: m.id, variant: m.variants[0].path };
          save();
          await loadCurrent();
          reportMissing();
        } else if (res.motions.length) {
          await applyStandPose(); // 網頁版：導入「少女初始站立」後立刻當作站姿
        }
        render();
      } catch (e) {
        setStatus('');
        console.error(e);
        alert('導入失敗：' + (e.message || e));
      }
    },
  });
  document.body.append(fileInput);

  function reportMissing() {
    if (lastLoad && lastLoad.missing.length) {
      native.toast('有 ' + lastLoad.missing.length + ' 張貼圖找不到，以白色代替：' + lastLoad.missing.slice(0, 3).join('、'));
    }
  }

  initScroller(body);

  async function render() {
    for (const b of tabs.children) b.classList.toggle('on', b.dataset.tab === current);
    const tab = current;
    const content = await ({ model: modelPanel, style: stylePanel, motion: motionPanel, morph: morphPanel, pet: petPanel })[tab]();
    if (tab !== current) return;
    body.replaceChildren(content, h('p', { class: 'author' }, '作者：傻逼陳'));
  }
  window.renderPanel = render;

  async function modelPanel() {
    const models = await allModels();
    const list = h('div', { class: 'list' });
    for (const m of models) {
      const active = settings.model && settings.model.id === m.id;
      list.append(h('div', { class: 'card' + (active ? ' on' : '') },
        h('div', { class: 'row' },
          h('div', { class: 'name' }, m.name, m.builtin ? h('small', {}, ' 內建') : null),
          m.builtin ? null : h('button', {
            class: 'ghost danger', onclick: async () => {
              if (!confirm('刪除模型「' + m.name + '」？')) return;
              await vfs.deleteModel(m.id);
              if (active) { settings.model = null; lastLoad = null; save(); await loadCurrent(); }
              render();
            },
          }, '刪除')),
        h('div', { class: 'chips' }, m.variants.map((v) => h('button', {
          class: 'chip' + (active && settings.model.variant === v.path ? ' on' : ''),
          onclick: async () => {
            settings.model = { id: m.id, variant: v.path };
            save();
            render();
            await loadCurrent();
            reportMissing();
            render();
          },
        }, v.name)))));
    }
    if (!models.length) list.append(h('p', { class: 'hint' }, native.available
      ? '還沒有模型。請導入 MMD 模型壓縮檔（.zip）。'
      : '網頁版沒有內建模型：按上面的「導入」，從「檔案」選擇模型壓縮檔（.zip）。動作 .vmd 可以多選一起導入，或選整個動作庫的 .zip；檔名認得的動作（例如「少女初始站立」）會自動套用。導入一次就會記住。'));
    const outerHint = h('p', { class: 'hint' }, '方便觀察被袖子、衣服遮住的手腳動作；只是不顯示，頭髮與衣服的物理照常計算。' + (native.available ? '桌寵也會套用。' : ''));
    const outerToggle = toggle('只顯示身體（隱藏袖子、披肩、裙擺）', !!settings.hideOuter, (v) => {
      settings.hideOuter = v; save();
      const n = viewer.setOuterHidden(v);
      if (v && viewer.mesh && !n) outerHint.textContent = '這個模型找不到可以隱藏的衣物材質。';
    });
    // 頭飾：翅膀頭飾、側邊髮夾等（與「只顯示身體」分開控制）
    const headToggle = viewer.mesh && viewer.setHeadShown(settings.showHead !== false)
      ? toggle('顯示頭飾', settings.showHead !== false, (v) => { settings.showHead = v; save(); viewer.setHeadShown(v); })
      : null;
    // 眼罩：用模型自帶的「Mask Off」表情切換（與「表情」頁的滑桿同步，每個模型分開記）
    const maskMorph = lastLoad && lastLoad.morphs.find((m) => /^mask ?off$|眼罩|面罩/i.test(m.name));
    const maskToggle = maskMorph ? toggle('保留眼罩', !((settings.morphs[lastLoad.key] || {})[maskMorph.name] > 0.5), (v) => {
      const cur = (settings.morphs[lastLoad.key] = settings.morphs[lastLoad.key] || {});
      if (v) delete cur[maskMorph.name]; else cur[maskMorph.name] = 1;
      viewer.setMorphOverrides(cur); save();
    }) : null;
    return h('div', {},
      h('button', { class: 'primary wide', onclick: () => fileInput.click() }, '＋ 導入模型 / 動作'),
      outerToggle, outerHint, headToggle, maskToggle,
      h('p', { class: 'hint' }, '支援：.zip（內含 .pmx / .pmd 與貼圖資料夾）、直接多選 .pmx + 貼圖、.vmd 動作檔。rar / 7z 請先轉成 zip。'),
      list);
  }

  function seg(options, value, onPick) {
    return h('div', { class: 'seg' }, options.map(([v, label]) =>
      h('button', { class: v === value ? 'on' : '', onclick: () => onPick(v) }, label)));
  }
  function toggle(label, value, onChange) {
    const input = h('input', { type: 'checkbox', checked: value, onchange: () => onChange(input.checked) });
    return h('label', { class: 'toggle' }, h('span', {}, label), input);
  }
  function slider(label, value, min, max, step, onInput, fmt = (v) => v) {
    const out = h('span', { class: 'val' }, fmt(value));
    const input = h('input', {
      type: 'range', min, max, step, value, tabindex: -1,
      oninput: () => { out.textContent = fmt(+input.value); onInput(+input.value, false); },
      onchange: () => onInput(+input.value, true),
    });
    return h('div', { class: 'slider' }, h('div', { class: 'row' }, h('span', {}, label), out), guardRange(input));
  }

  function stylePanel() {
    return h('div', {},
      h('h3', {}, '渲染風格'),
      seg(STYLE_NAMES, settings.style, (v) => { settings.style = v; save(); render(); }),
      h('p', { class: 'hint' }, {
        mmd: '使用模型自帶的 toon 貼圖，接近 MikuMikuDance 原版效果。',
        cel: '三渲二：硬邊兩階明暗 + 加粗描邊，接近動畫賽璐珞上色。',
        flat: '平面 2D：不受光、近正交鏡頭、粗描邊，像紙片立繪 / 貼紙。',
      }[settings.style]),
      toggle('描邊', settings.outline, (v) => { settings.outline = v; save(); }),
      slider('描邊粗細', settings.outlineScale ?? 0.2, 0.2, 3, 0.1, (v) => { settings.outlineScale = v; save(); }, (v) => v.toFixed(1) + '×'),
      toggle('物理（頭髮、裙擺擺動）', settings.physics, (v) => { settings.physics = v; save(); }),
      h('h3', {}, '效能'),
      h('div', { class: 'row' }, h('span', {}, '畫質'),
        seg([['low', '流暢'], ['medium', '標準'], ['high', '高清']], settings.quality, (v) => { settings.quality = v; save(); render(); })),
      h('div', { class: 'row' }, h('span', {}, 'App 最高幀率'),
        seg([[30, '30'], [60, '60'], [90, '90'], [120, '120']], settings.fps, (v) => { settings.fps = v; save(); native.setRefreshRate(v); render(); })),
      h('p', { class: 'hint' }, '90 / 120 需要手機螢幕支援高更新率。物理在背景執行緒計算，不會拖慢操作；仍覺得卡可以把畫質調成「流暢」。'),
      toggle('卡頓時自動降低解析度', settings.adaptiveRes !== false, (v) => { settings.adaptiveRes = v; save(); viewer.setSettings(viewerSettings()); }),
      h('h3', {}, '介面'),
      h('div', { class: 'row' }, h('span', {}, '模型檢視與設定的排列')),
      seg([['auto', '自動'], ['stack', '上下'], ['right', '設定在右'], ['left', '設定在左']], settings.layout || 'auto', (v) => {
        settings.layout = v; save(); applyLayout(); render();
      }),
      h('p', { class: 'hint' }, '「上下」：設定面板在畫面下方；「設定在右 / 在左」：左右排列，模型檢視在另一邊。「自動」：橫向的寬螢幕（平板橫放、電腦）左右排列，手機直向上下排列。左右排列時點目前的分頁可以把設定收成一條窄欄。'),
      toggle('顯示縮放與移動按鈕（模型檢視區左下角）', settings.viewPad !== false, (v) => { settings.viewPad = v; save(); pad.hidden = !v; }),
      h('h3', {}, '3D → 2D 圖片'),
      h('div', { class: 'row' }, h('span', {}, '解析度'),
        seg([[1, '1×'], [2, '2×'], [3, '3×']], settings.snapScale, (v) => { settings.snapScale = v; save(); render(); })),
      h('button', { class: 'primary wide', onclick: snapshot }, '📷 輸出透明背景 PNG'));
  }

  async function motionPanel() {
    const all = await allMotions();
    const gIds = gestureIds();
    const gestures = gIds.map((id) => all.find((m) => m.id === id)).filter(Boolean);
    const setGestures = (ids) => { settings.gestures = ids; save(); render(); };
    const sleepBtn = () => viewer.state && viewer.state.name === 'sleep' ? viewer.setState(null) : viewer.setState('sleep');
    const oneShot = (m) => { viewer.stopMotion(); playGesture(m); };

    const row = (m) => {
      const inMenu = gIds.includes(m.id);
      const looping = settings.petMotion === m.id;
      return h('div', { class: 'card' + (looping ? ' on' : '') },
        h('div', { class: 'row' },
          h('div', { class: 'name' }, m.icon + ' ' + m.label, m.builtin ? null : h('small', {}, ' 導入'),
            m.meta && m.label !== m.name ? h('div', { class: 'sub' }, m.name) : null),
          h('div', { class: 'acts' },
            h('button', { class: 'ghost', title: '播放一次', onclick: () => oneShot(m) }, '▶'),
            h('button', {
              class: 'ghost' + (inMenu ? ' lit' : ''), title: '加入桌寵選單 / 隨機動作',
              onclick: () => setGestures(inMenu ? gIds.filter((x) => x !== m.id) : [...gIds, m.id]),
            }, inMenu ? '★' : '☆'),
            h('button', {
              class: 'ghost' + (looping ? ' lit' : ''), title: '桌寵待機時循環播放',
              onclick: () => {
                settings.petMotion = looping ? null : m.id; save();
                if (settings.petMotion) playStoredMotion(m.id, true); else viewer.stopMotion();
                render();
              },
            }, '↻'),
            m.builtin ? null : h('button', {
              class: 'ghost danger', onclick: async () => {
                if (!confirm('刪除動作「' + m.name + '」？')) return;
                await vfs.deleteMotion(m.id);
                if (settings.petMotion === m.id) settings.petMotion = null;
                if (settings.gestures) settings.gestures = settings.gestures.filter((x) => x !== m.id);
                save(); render();
              },
            }, '✕'))));
    };

    const known = all.filter((m) => m.meta);
    const others = all.filter((m) => m.builtin && !m.meta);
    const imported = all.filter((m) => !m.builtin && !m.meta);
    const hasStand = all.some((m) => mot.STAND_POSES.includes(m.name));

    return h('div', {},
      h('h3', {}, '動作'),
      h('div', { class: 'grid' },
        MENU_ACTIONS.map((a) => h('button', { onclick: () => { viewer.stopMotion(); viewer.setState(null); viewer.play(a.key); } }, h('b', {}, a.icon), a.label)),
        gestures.map((m) => h('button', { onclick: () => oneShot(m) }, h('b', {}, m.icon), m.label)),
        h('button', { onclick: () => { viewer.stopMotion(); viewer.setState(viewer.state && viewer.state.name === 'walk' ? null : 'walk', { dir: 1 }); } }, h('b', {}, '🚶'), '走路'),
        h('button', { onclick: () => { viewer.stopMotion(); sleepBtn(); } }, h('b', {}, '💤'), '睡覺'),
        h('button', { onclick: () => viewer.resetMotion() }, h('b', {}, '🔄'), '重置動作')),
      h('p', { class: 'hint' }, '在預覽畫面點角色也能互動：點頭部是摸頭，點身體會隨機反應。桌寵的長按選單與隨機動作使用標 ★ 的動作。'),
      h('div', { class: 'row' }, h('span', {}, '動作風格'),
        seg([['auto', '自動'], ['columbina', '哥倫比婭'], ['normal', '普通角色']], settings.motionStyle || 'auto',
          async (v) => { settings.motionStyle = v; save(); await applyStandPose(); render(); })),
      h('p', { class: 'hint' }, '哥倫比婭：雙手垂在兩側、踮腳、慢步飄著走、輕輕跳。普通角色：三七步站姿、腳踩地正常走路並擺手、蹲下起跳與落地緩衝。'
        + '「自動」時哥倫比婭模型用哥倫比婭風格，其他角色用普通角色（目前：' + (motionStyle() === 'columbina' ? '哥倫比婭' : '普通角色') + '）。'),
      armPanel(),
      hasStand ? toggle('以「少女初始站立」作為基準站姿', settings.standPose, async (v) => { settings.standPose = v; save(); await applyStandPose(); }) : null,
      h('h3', {}, '動作庫'),
      h('div', { class: 'row gap' },
        h('button', { class: 'primary', onclick: () => fileInput.click() }, '＋ 導入 .vmd'),
        h('button', { onclick: () => viewer.resetMotion() }, '■ 回到待機')),
      h('p', { class: 'hint' }, '▶ 播放一次　☆ 加入桌寵選單　↻ 桌寵待機時循環播放'),
      h('div', { class: 'list' }, known.map(row), imported.map(row)),
      !known.length && !imported.length ? h('p', { class: 'hint' }, '還沒有 .vmd 動作檔。') : null,
      others.length ? h('details', {},
        h('summary', {}, `其他內建動作（${others.length}，為其他體型設計，可能不自然）`),
        h('div', { class: 'list' }, others.map(row))) : null);
  }

  /** 這個模型的手臂位置與跳躍幅度（每個模型各自儲存） */
  function armPanel() {
    const arm = armPose();
    const mname = (lastLoad && lastLoad.model && lastLoad.model.name) || '目前的角色';
    const set = (key, apply = true) => async (v, done) => {
      setArmPose({ [key]: v });
      if (!done) return;
      save();
      if (apply) await applyStandPose(); else viewer.armPose = armPose();
    };
    const deg = (v) => v + '°';
    return h('div', {},
      h('h3', {}, '手臂與跳躍（' + mname + '）'),
      slider('雙手往兩側張開', arm.armAngle, 4, 40, 1, set('armAngle'), deg),
      slider('雙手往前 / 往後', arm.armFwd, -20, 30, 1, set('armFwd'), (v) => (v > 0 ? '往前 ' + v + '°' : v < 0 ? '往後 ' + -v + '°' : '正下方')),
      slider('手肘彎曲', arm.armBend, 0, 60, 1, set('armBend'), (v) => (v ? v + '°' : '伸直')),
      slider('手肘往內收', arm.elbowIn, 0, 100, 5, set('elbowIn'), (v) => (v ? v + '%' : '不內收')),
      slider('跳躍幅度', arm.jumpScale, 0.3, 2, 0.1, set('jumpScale', false), (v) => Math.round(v * 100) + '%'),
      h('div', { class: 'row gap' },
        h('button', { onclick: async () => { setArmPose(null); save(); await applyStandPose(); render(); } }, '恢復這個角色的預設值')),
      h('p', { class: 'hint' }, '每個角色各自儲存。待機、走路、跳躍等內建動作時的手臂位置（預設：張開 14°、往前 8°、手肘微彎 14°'
        + (viewer.isColumbina ? '、哥倫比婭手肘往內收 ' + COLUMBINA_ARM.elbowIn + '%' : '') + '）；播放 .vmd 動作時不受影響。'),
      h('p', { class: 'hint' }, '滑桿要按住後左右拖動才會調整，點一下或上下滑動都不會改到數值；也可以拖右側的滾輪捲動面板。'));
  }

  function morphPanel() {
    if (!lastLoad) return h('p', { class: 'hint' }, '請先載入模型。');
    const key = lastLoad.key;
    const cur = (settings.morphs[key] = settings.morphs[key] || {});
    const wrap = h('div', {},
      h('div', { class: 'row' },
        h('p', { class: 'hint' }, '調整後會套用到 App 與桌寵（眼罩在「模型」頁用開關切換）。'),
        h('button', { class: 'ghost', onclick: () => {
          // 眼罩由「模型」頁的開關管，重置表情時保留
          const keep = Object.fromEntries(Object.entries(cur).filter(([n]) => HIDDEN_MORPH_RE.test(n)));
          settings.morphs[key] = keep; viewer.setMorphOverrides(keep); save(); render();
        } }, '重置')));
    const groups = {};
    for (const m of lastLoad.morphs) if (!HIDDEN_MORPH_RE.test(m.name)) (groups[m.panel] = groups[m.panel] || []).push(m);
    for (const p of [4, 2, 3, 1, 0]) {
      if (!groups[p]) continue;
      const d = h('details', { open: p === 4 }, h('summary', {}, (PANEL_NAMES[p] || '其他') + `（${groups[p].length}）`));
      for (const m of groups[p]) {
        d.append(slider(m.name, cur[m.name] || 0, 0, 1, 0.05, (v, done) => {
          if (v > 0) cur[m.name] = v; else delete cur[m.name];
          viewer.setMorphOverrides(cur);
          if (done) save();
        }, (v) => Math.round(v * 100) + '%'));
      }
      wrap.append(d);
    }
    return wrap;
  }

  /** 自訂台詞：場合 + 對象（通用 / 只給目前的角色） */
  function customLinesSection() {
    const list = settings.customLines || [];
    const mid = settings.model && settings.model.id;
    const mname = (lastLoad && lastLoad.model && lastLoad.model.name) || '目前的角色';
    const kindName = Object.fromEntries(LINE_KINDS);
    const text = h('input', { type: 'text', class: 'text', maxlength: 80, placeholder: '輸入台詞，例如：今天也辛苦了～', enterkeyhint: 'done' });
    const kinds = native.platform === 'windows' ? LINE_KINDS.filter(([k]) => k !== 'app') : LINE_KINDS; // Windows 版不知道開了哪個 App
    const when = h('select', {}, kinds.map(([k, label]) => h('option', { value: k }, label)));
    // 「開啟其他 App」：任何 App / 某類 App / 指定的 App
    const appSel = h('select', {},
      h('option', { value: '' }, '任何 App'),
      h('optgroup', { label: 'App 類型' }, APP_KIND_NAMES.map(([k, label]) => h('option', { value: 'kind:' + k }, label))),
      h('option', { value: 'pick' }, '指定某個 App…'));
    let apps = null;
    const pkgSel = h('select', {});
    const appRow = h('div', { class: 'row' }, appSel);
    const pkgRow = h('div', { class: 'row' }, pkgSel);
    const syncApp = () => {
      const isApp = when.value === 'app';
      appRow.hidden = !isApp;
      pkgRow.hidden = !isApp || appSel.value !== 'pick';
      if (!pkgRow.hidden && !apps) {
        apps = native.listApps();
        pkgSel.replaceChildren(...(apps.length ? apps.map((a) => h('option', { value: a.pkg }, a.label)) : [h('option', { value: '' }, '（找不到可選的 App）')]));
      }
    };
    when.addEventListener('change', syncApp);
    appSel.addEventListener('change', syncApp);
    syncApp();
    const scope = h('select', {},
      h('option', { value: '' }, '通用（所有角色）'),
      mid ? h('option', { value: mid }, '只給「' + mname + '」') : null);
    const add = () => {
      const t = text.value.trim();
      if (!t) { text.focus(); return; }
      let app = null;
      if (when.value === 'app') {
        if (appSel.value.startsWith('kind:')) app = { kind: appSel.value.slice(5) };
        else if (appSel.value === 'pick') {
          const a = (apps || []).find((x) => x.pkg === pkgSel.value);
          if (!a) { native.toast('請先選擇 App'); return; }
          app = { pkg: a.pkg, label: a.label };
        }
      }
      settings.customLines = [...list, { text: t, when: when.value, model: scope.value || null, modelName: scope.value ? mname : '', ...(app ? { app } : {}) }];
      save();
      native.toast('已加入：' + t);
      render();
    };
    text.addEventListener('keydown', (e) => { if (e.key === 'Enter') add(); });
    const who = (c) => (!c.model ? '通用' : '「' + (c.modelName || '某個角色') + '」' + (c.model === mid ? '' : '（不是目前的角色）'));
    // 依場合排列，方便找
    const order = LINE_KINDS.map(([k]) => k);
    const sorted = list.map((c, i) => ({ c, i })).sort((a, b) => order.indexOf(a.c.when) - order.indexOf(b.c.when) || a.i - b.i);
    return h('div', {},
      h('h3', {}, '自訂台詞'),
      text,
      h('div', { class: 'row' }, when, scope),
      appRow,
      pkgRow,
      h('button', { class: 'primary wide', onclick: add }, '＋ 加入台詞'),
      h('p', { class: 'hint' }, '「通用」每個角色都會說；「只給某角色」只有使用那個模型時才會說（同一個模型的不同版本共用）。有自訂台詞的場合，大約六成會說你寫的；「隨機閒聊」只說自訂台詞，大約每 1～3 分鐘一句。'
        + (native.platform === 'windows' ? '' : '「開啟其他 App」可以指定 App 類型（例如遊戲、影片、回到桌面）或某個 App：指定某個 App 的台詞打開它時一定會說，指定類型的比沒指定的優先（需要開啟「鍵盤偵測」輔助功能）。')),
      toggle('有自訂台詞的場合只說自訂的', !!settings.customOnly, (v) => { settings.customOnly = v; save(); }),
      list.length ? h('div', { class: 'list' }, sorted.map(({ c, i }) => h('div', { class: 'card row' },
        h('div', {}, h('div', { class: 'name' }, c.text), h('div', { class: 'sub' }, (kindName[c.when] || c.when) + (c.when === 'app' && c.app ? '：' + appTargetName(c.app) : '') + '・' + who(c))),
        h('div', { class: 'acts' }, h('button', {
          class: 'ghost danger', title: '刪除',
          onclick: () => { settings.customLines = list.filter((_, j) => j !== i); save(); render(); },
        }, '✕'))))) : h('p', { class: 'hint' }, '還沒有自訂台詞。'));
  }

  function petPanel() {
    const running = native.isPetRunning();
    const perm = native.hasOverlayPermission();
    const win = native.platform === 'windows'; // Windows 版沒有鍵盤偵測、輔助功能，桌寵也不會在開啟設定時隱藏
    return h('div', {},
      h('button', {
        class: 'primary wide big', onclick: () => {
          if (running) native.stopPet();
          else if (!native.available) alert('桌寵需要在 Android App 中執行');
          else if (!native.hasOverlayPermission()) { native.requestOverlayPermission(); }
          else native.startPet();
          setTimeout(render, 600);
        },
      }, running ? '關閉桌寵' : '啟動桌寵'),
      native.available && !perm ? h('p', { class: 'hint warn' }, '需要「顯示在其他應用程式上層」權限，點上方按鈕後在系統設定中開啟，再回到這裡。') : null,
      slider('桌寵大小', settings.petScale, 0.5, 2.5, 0.1, (v, done) => { settings.petScale = v; if (done) save(); }, (v) => v.toFixed(1) + '×'),
      h('div', { class: 'row' }, h('span', {}, '桌寵幀率（越高越順，越低越省電）'),
        seg([[20, '20'], [30, '30'], [60, '60'], [90, '90'], [120, '120']], settings.petFps, (v) => { settings.petFps = v; save(); render(); })),
      h('p', { class: 'hint' }, win ? '桌寵會一直浮在所有視窗上方；系統匣圖示可以隨時顯示 / 隱藏桌寵、開啟設定或結束。' : '打開本 App 時桌寵會暫時隱藏以節省效能，回到桌面就會出現。'),
      h('h3', {}, '位置高度'),
      slider('沒有鍵盤時：離螢幕底部', settings.floorLift ?? 28, 0, 400, 2, (v, done) => { settings.floorLift = v; if (done) save(); }, (v) => v + ' dp'),
      win ? null : slider('鍵盤彈出時：離鍵盤上緣', settings.imeLift ?? 0, -40, 300, 2, (v, done) => { settings.imeLift = v; if (done) save(); }, (v) => (v > 0 ? v + ' dp' : v < 0 ? '往下壓 ' + -v + ' dp' : '貼齊')),
      h('p', { class: 'hint' }, win ? '「離螢幕底部」是開啟重力時的地面、落地與散步的高度（從工作列上緣算起，預設 28）。'
        : '「離螢幕底部」是開啟重力時的地面、落地與散步的高度（預設 28 dp）；調整後回到桌面，桌寵會飄到新的高度。'
        + '「離鍵盤上緣」用在鍵盤彈出時「浮到鍵盤上方」（預設貼齊）。角色腳下本來就留有約 20 dp 給漣漪特效，想讓腳底更貼近鍵盤可以調成負值。'),
      h('div', { class: 'row' }, h('span', {}, ''), h('button', { onclick: () => { settings.floorLift = 28; settings.imeLift = 0; save(); render(); } }, '恢復預設高度')),
      h('h3', {}, '互動與行為'),
      toggle('自己散步', settings.petWalk, (v) => { settings.petWalk = v; save(); }),
      slider('每次散步的時間', +settings.walkTime || 0, 0, 60, 1, (v, done) => { settings.walkTime = v; if (done) save(); }, (v) => (v ? '約 ' + v + ' 秒' : '自動（短短走幾步）')),
      h('p', { class: 'hint' }, '自己散步與長按選單的「散步」都會走這麼久（每次在 ±25% 內隨機），走到螢幕邊緣會轉身往回走；點她或拖曳隨時可以讓她停下。'),
      slider('轉身時間（越短轉得越快）', +settings.turnTime || 0.8, 0.2, 2.5, 0.1, (v, done) => { settings.turnTime = v; viewer.turnTime = v; if (done) save(); }, (v) => '約 ' + v.toFixed(1) + ' 秒'),
      h('p', { class: 'hint' }, '開始散步、走到螢幕邊緣往回走、停下來轉回正面時的轉身速度（預設 0.8 秒）。轉身時會先放慢、轉好了再慢慢加速，不會一下子衝出去。'),
      toggle('偶爾自己做小動作', settings.autoActions, (v) => { settings.autoActions = v; save(); }),
      toggle('對話氣泡', settings.bubbles, (v) => { settings.bubbles = v; save(); }),
      toggle('整點報時', settings.hourly, (v) => { settings.hourly = v; save(); }),
      toggle('電量提醒（低電量、充電、充滿）', settings.battery, (v) => { settings.battery = v; save(); }),
      slider('閒置多久後睡覺', settings.sleepAfter, 0, 30, 1, (v, done) => { settings.sleepAfter = v; if (done) save(); }, (v) => (v ? v + ' 分鐘' : '不睡覺')),
      customLinesSection(),
      h('h3', {}, '重力與物理'),
      toggle('重力（放開後掉到螢幕底部）', settings.petGravity, (v) => { settings.petGravity = v; save(); }),
      slider('重力強度', gravityScale(), 0.1, 2, 0.05, (v, done) => {
        settings.gravityScale = v;
        if (done) { save(); applyPhysicsSettings(); }
      }, (v) => v.toFixed(2) + '× 地球重力'),
      h('div', { class: 'row' },
        h('span', { class: 'hint' }, '自動：哥倫比婭 0.6×（她受到的引力較弱），其他模型 1×' + (settings.gravityScale == null ? '（目前：自動）' : '')),
        h('button', { onclick: () => { settings.gravityScale = null; save(); applyPhysicsSettings(); render(); } }, '自動')),
      toggle('頭髮、衣服也套用重力強度', settings.physGravity !== false, (v) => { settings.physGravity = v; save(); applyPhysicsSettings(); }),
      slider('衣物輕飄（裙擺、披肩、袖子的重力）', clothGravity(), 0.1, 1, 0.05, (v, done) => {
        settings.clothGravity = v;
        if (done) { save(); applyPhysicsSettings(); }
      }, (v) => (v >= 1 ? '與頭髮相同' : '× ' + v.toFixed(2))),
      toggle('拖動時袖子保持原位（不甩動、不卡到手）', settings.sleeveFollow !== false, (v) => { settings.sleeveFollow = v; save(); applyPhysicsSettings(); }),
      slider('反彈程度', settings.bounce ?? 0.55, 0, 0.9, 0.05, (v, done) => { settings.bounce = v; if (done) save(); }, (v) => (v ? Math.round(v * 100) + '%' : '不反彈')),
      toggle('撞到螢幕邊緣反彈', settings.wallBounce !== false, (v) => { settings.wallBounce = v; save(); }),
      toggle('落地反彈（開啟重力時）', !!settings.floorBounce, (v) => { settings.floorBounce = v; save(); }),
      toggle('可以甩出去', settings.petThrow !== false, (v) => { settings.petThrow = v; save(); }),
      toggle('走路時浮空（只有腳尖點地時碰到地面）', settings.walkFloat !== false, (v) => { settings.walkFloat = v; save(); applyPhysicsSettings(); }),
      toggle('腳尖點地的漣漪特效', settings.ripples !== false, (v) => { settings.ripples = v; save(); applyPhysicsSettings(); }),
      ...(win ? [] : [
        h('h3', {}, '鍵盤'),
        h('div', { class: 'row' }, h('span', {}, '打字時鍵盤彈出'),
          seg([['above', '浮到鍵盤上方'], ['top', '浮到頂端'], ['off', '不動']], settings.imeFloat || 'above', (v) => { settings.imeFloat = v; save(); render(); })),
        h('p', { class: 'hint' }, '鍵盤收起後會回到原本的位置。若偵測不到鍵盤，可開啟下方的輔助功能偵測（只用來判斷鍵盤是否出現，不會讀取任何內容）。'),
        native.available ? h('button', { onclick: () => native.openImeHelper() }, native.imeHelperOn() ? '鍵盤偵測（輔助功能）：已開啟' : '開啟鍵盤偵測（輔助功能）') : null,
        toggle('開啟其他 App 時有反應（說句話、做個小動作）', settings.appReact !== false, (v) => { settings.appReact = v; save(); }),
        h('p', { class: 'hint' }, '需要開啟上面的「鍵盤偵測」輔助功能：它也會告訴桌寵目前切換到哪個 App（只有 App 名稱與類型，不讀取畫面內容；本 App 沒有網路權限，資料不會離開手機）。')]),
      h('h3', {}, '操作方式'),
      h('ul', { class: 'hint' },
        h('li', {}, '點頭部：摸頭；點身體：隨機表情或動作；睡著時點一下會叫醒她'),
        h('li', {}, '拖曳：拿起來移動（頭髮、裙擺會甩動），用力甩出去會飛起來、撞牆反彈'),
        h('li', {}, (win ? '長按或按右鍵' : '長按') + '：開啟選單（揮手、跳舞、轉圈、睡覺、散步、打開 App、關閉）'),
        h('li', {}, win ? '只有點在角色身上才算，透明的地方點下去會穿透到後面的視窗' : '通知列也可以隨時關閉桌寵')),
      h('p', { class: 'hint' }, '桌寵使用此處選擇的模型、渲染風格、表情與「動作」頁勾選的循環動作。'));
  }

  async function snapshot() {
    const url = viewer.snapshot(settings.snapScale);
    const name = 'mmdpet_' + new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
    const where = native.savePng(url, name);
    native.toast('已儲存：' + where);
  }

  $('#snap').onclick = snapshot;
  native.setRefreshRate(settings.fps);
  // 在預覽畫面點角色（沒有拖動）也能互動
  let down = null;
  $('#view').addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: Date.now() }; });
  $('#view').addEventListener('pointerup', (e) => {
    if (!down || Date.now() - down.t > 400 || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8) return;
    if (viewer.state && viewer.state.name === 'sleep') { viewer.setState(null); viewer.play('wake'); return; }
    if (viewer.top) return;
    const vr = e.currentTarget.getBoundingClientRect(); // 左右排列時畫布不在畫面左上角
    if (viewer.hitHead(e.clientX - vr.left, e.clientY - vr.top)) viewer.play('pat');
    else if (Math.random() < 0.6) viewer.tap();
    else gestureList().then((g) => { const m = pick(g); if (m && !viewer.busy) playGesture(m); else viewer.play('tilt'); });
  });
  // 暫停動作：姿勢、表情、物理停在當下，仍可轉動、縮放視角；點任何動作會自動繼續
  const pauseBtn = $('#pause');
  const syncPause = (on) => {
    pauseBtn.textContent = on ? '▶' : '⏸';
    pauseBtn.title = on ? '繼續動作' : '暫停動作';
    pauseBtn.classList.toggle('lit', on);
  };
  viewer.onPauseChange = syncPause;
  pauseBtn.onclick = () => viewer.setMotionPaused(!viewer.motionPaused);
  syncPause(viewer.motionPaused);
  $('#reset').onclick = () => { viewer.controls.userMoved = false; viewer.frameCamera(true); };
  viewer.controls.addEventListener('start', () => { viewer.controls.userMoved = true; });
  // App 退到背景而桌寵在執行時，釋放 App 內的模型以節省記憶體，回到前景再載入
  let hideTimer = 0;
  document.addEventListener('visibilitychange', () => {
    clearTimeout(hideTimer);
    if (document.hidden) {
      hideTimer = setTimeout(() => {
        if (native.isPetRunning() && viewer.mesh) { viewer.unload(); lastLoad = null; }
      }, 15000);
    } else {
      if (!viewer.mesh) loadCurrent().then(render); else render();
    }
  });
  render();
  return render;
}

// ------------------------------------------------------------ 啟動

(async () => {
  let render = null;
  let greet = null;
  if (MODE === 'pet') greet = initPet(); else render = initApp();
  await loadCurrent();
  if (render) render();
  if (greet && lastLoad) setTimeout(greet, 800);
  if (MODE === 'app' && lastLoad && lastLoad.missing.length) console.warn('missing textures', lastLoad.missing);
})();
