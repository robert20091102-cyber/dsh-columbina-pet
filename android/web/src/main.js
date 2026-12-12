import { Viewer } from './viewer.js';
import { native } from './native.js';
import * as vfs from './vfs.js';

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
viewer.setSettings(viewerSettings());
window.viewer = viewer; // 除錯用

function viewerSettings() {
  return {
    style: settings.style, outline: settings.outline, outlineScale: settings.outlineScale,
    physics: settings.physics, fps: MODE === 'pet' ? settings.petFps : settings.fps,
  };
}
function save() {
  native.saveSettings(settings);
  viewer.setSettings(viewerSettings());
}
const modelKey = () => (settings.model ? settings.model.id + '|' + settings.model.variant : '');

// ------------------------------------------------------------ 物理引擎

async function initAmmo() {
  if (typeof window.Ammo !== 'function') return;
  try {
    const lib = await Promise.race([window.Ammo(), new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), 15000))]);
    window.Ammo = lib;
  } catch (e) {
    console.warn('物理引擎載入失敗', e);
    window.Ammo = undefined;
  }
}

// ------------------------------------------------------------ 模型來源

const builtinCache = new Map();
async function builtinModels() {
  const out = [];
  for (const name of native.listBuiltinModels()) {
    const id = 'builtin:' + name;
    if (!builtinCache.has(id)) {
      try {
        const res = await fetch('../models/' + encodeURIComponent(name));
        if (!res.ok) continue;
        setStatus('解壓內建模型…');
        const files = vfs.unpackZip(new Uint8Array(await res.arrayBuffer()));
        const rec = vfs.buildModelRecord(files, name.replace(/\.zip$/i, ''));
        if (!rec) continue;
        rec.id = id;
        rec.builtin = true;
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
  if (id.startsWith('builtin:')) return builtinCache.get(id)?.files || null;
  return vfs.getModelFiles(id);
}

let loadSeq = 0;
let lastLoad = null;
async function loadCurrent() {
  const seq = ++loadSeq;
  // 已選的是使用者導入的模型時，不必解壓內建模型（省記憶體，桌寵模式尤其重要）
  const imported = await vfs.listModels();
  const sel0 = settings.model;
  const models = sel0 && imported.some((m) => m.id === sel0.id) ? imported : [...(await builtinModels()), ...imported];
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

async function playStoredMotion(id, loop = true) {
  const blob = await vfs.getMotion(id);
  if (!blob) return;
  try { await viewer.playMotion(blob, { loop }); } catch (e) { native.toast('動作載入失敗：' + (e.message || e)); }
}

// ------------------------------------------------------------ 桌寵模式

function initPet() {
  const fx = $('#fx');
  const hearts = ['♡', '♪', '☆', '✧', '☾'];
  window.hostMessage = (msg) => {
    switch (msg.type) {
      case 'settings': {
        const prevKey = modelKey();
        const prevMotion = settings.petMotion;
        settings = native.loadSettings();
        viewer.setSettings(viewerSettings());
        if (modelKey() !== prevKey) loadCurrent();
        else {
          viewer.setMorphOverrides((settings.morphs || {})[modelKey()]);
          if (prevMotion !== settings.petMotion) {
            if (settings.petMotion) playStoredMotion(settings.petMotion, true); else viewer.stopMotion();
          }
        }
        break;
      }
      case 'tap': {
        const w = innerWidth, hh = innerHeight;
        viewer.tap(msg.x / w, msg.y / hh);
        const s = h('span', { class: 'heart' }, hearts[(Math.random() * hearts.length) | 0]);
        s.style.left = msg.x + 'px';
        s.style.top = Math.max(20, msg.y - 20) + 'px';
        fx.append(s);
        setTimeout(() => s.remove(), 1300);
        break;
      }
      case 'drag': viewer.drag(msg.dx, msg.dy); break;
      case 'pause': viewer.paused = true; break;
      case 'resume': viewer.paused = false; viewer.clock.getDelta(); break;
    }
  };
}

// ------------------------------------------------------------ App 介面

const STYLE_NAMES = [['mmd', 'MMD 原版'], ['cel', '三渲二'], ['flat', '平面 2D']];
const PANEL_NAMES = { 1: '眉', 2: '眼', 3: '口', 4: '其他' };

function initApp() {
  const sheet = $('#sheet');
  const tabs = $('#tabs');
  const body = $('#panel');
  let current = 'model';
  const panels = { model: '模型', style: '渲染', motion: '動作', morph: '表情', pet: '桌寵' };
  for (const [k, label] of Object.entries(panels)) {
    tabs.append(h('button', {
      'data-tab': k,
      onclick: () => {
        if (current === k && !sheet.classList.contains('collapsed')) sheet.classList.add('collapsed');
        else { sheet.classList.remove('collapsed'); current = k; render(); }
      },
    }, label));
  }
  const syncInset = () => viewer.setInset(Math.min(sheet.offsetHeight, innerHeight * 0.6));
  new ResizeObserver(syncInset).observe(sheet);
  sheet.addEventListener('transitionend', syncInset);
  window.onBack = () => {
    if (!sheet.classList.contains('collapsed')) { sheet.classList.add('collapsed'); return true; }
    return false;
  };

  const fileInput = h('input', {
    type: 'file', multiple: true, hidden: true,
    accept: '.zip,.pmx,.pmd,.vmd,.png,.jpg,.jpeg,.bmp,.tga,.spa,.sph,.dds,image/*,application/zip,application/octet-stream',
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

  async function render() {
    for (const b of tabs.children) b.classList.toggle('on', b.dataset.tab === current);
    const tab = current;
    const content = await ({ model: modelPanel, style: stylePanel, motion: motionPanel, morph: morphPanel, pet: petPanel })[tab]();
    if (tab !== current) return;
    body.replaceChildren(content);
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
    if (!models.length) list.append(h('p', { class: 'hint' }, '還沒有模型。請導入 MMD 模型壓縮檔（.zip）。'));
    return h('div', {},
      h('button', { class: 'primary wide', onclick: () => fileInput.click() }, '＋ 導入模型 / 動作'),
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
      type: 'range', min, max, step, value,
      oninput: () => { out.textContent = fmt(+input.value); onInput(+input.value, false); },
      onchange: () => onInput(+input.value, true),
    });
    return h('div', { class: 'slider' }, h('div', { class: 'row' }, h('span', {}, label), out), input);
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
      slider('描邊粗細', settings.outlineScale, 0.2, 3, 0.1, (v) => { settings.outlineScale = v; save(); }, (v) => v.toFixed(1) + '×'),
      toggle('物理（頭髮、裙擺擺動）', settings.physics, (v) => { settings.physics = v; save(); }),
      h('div', { class: 'row' }, h('span', {}, 'App 預覽幀率'),
        seg([[30, '30'], [60, '60']], settings.fps, (v) => { settings.fps = v; save(); render(); })),
      h('h3', {}, '3D → 2D 圖片'),
      h('div', { class: 'row' }, h('span', {}, '解析度'),
        seg([[1, '1×'], [2, '2×'], [3, '3×']], settings.snapScale, (v) => { settings.snapScale = v; save(); render(); })),
      h('button', { class: 'primary wide', onclick: snapshot }, '📷 輸出透明背景 PNG'));
  }

  async function motionPanel() {
    const motions = await vfs.listMotions();
    const list = h('div', { class: 'list' });
    for (const m of motions) {
      list.append(h('div', { class: 'card' },
        h('div', { class: 'row' },
          h('div', { class: 'name' }, m.name),
          h('div', {},
            h('button', { class: 'ghost', onclick: () => playStoredMotion(m.id, true) }, '▶ 播放'),
            h('button', {
              class: 'ghost danger', onclick: async () => {
                if (!confirm('刪除動作「' + m.name + '」？')) return;
                await vfs.deleteMotion(m.id);
                if (settings.petMotion === m.id) { settings.petMotion = null; save(); }
                render();
              },
            }, '刪除'))),
        toggle('桌寵待機時循環播放', settings.petMotion === m.id, (v) => { settings.petMotion = v ? m.id : null; save(); render(); })));
    }
    if (!motions.length) list.append(h('p', { class: 'hint' }, '沒有動作檔。沒有動作時角色會播放內建的待機動畫（呼吸、眨眼、看四周、點擊反應）。'));
    return h('div', {},
      h('div', { class: 'row gap' },
        h('button', { class: 'primary', onclick: () => fileInput.click() }, '＋ 導入 .vmd'),
        h('button', { onclick: () => viewer.stopMotion() }, '■ 回到待機'),
        h('button', { onclick: () => viewer.tap() }, '✦ 互動')),
      list);
  }

  function morphPanel() {
    if (!lastLoad) return h('p', { class: 'hint' }, '請先載入模型。');
    const key = lastLoad.key;
    const cur = (settings.morphs[key] = settings.morphs[key] || {});
    const wrap = h('div', {},
      h('div', { class: 'row' },
        h('p', { class: 'hint' }, '調整後會套用到 App 與桌寵（例如「Mask Off」可摘下眼罩）。'),
        h('button', { class: 'ghost', onclick: () => { settings.morphs[key] = {}; viewer.setMorphOverrides({}); save(); render(); } }, '重置')));
    const groups = {};
    for (const m of lastLoad.morphs) (groups[m.panel] = groups[m.panel] || []).push(m);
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

  function petPanel() {
    const running = native.isPetRunning();
    const perm = native.hasOverlayPermission();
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
      h('div', { class: 'row' }, h('span', {}, '桌寵幀率（越低越省電）'),
        seg([[20, '20'], [30, '30'], [60, '60']], settings.petFps, (v) => { settings.petFps = v; save(); render(); })),
      h('ul', { class: 'hint' },
        h('li', {}, '拖曳：移動桌寵（頭髮、裙擺會跟著甩）'),
        h('li', {}, '點一下：隨機表情 + 小跳'),
        h('li', {}, '長按：打開本 App'),
        h('li', {}, '通知列可隨時關閉桌寵')),
      h('p', { class: 'hint' }, '桌寵使用此處選擇的模型、渲染風格、表情與「動作」頁勾選的循環動作。'));
  }

  async function snapshot() {
    const url = viewer.snapshot(settings.snapScale);
    const name = 'mmdpet_' + new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
    const where = native.savePng(url, name);
    native.toast('已儲存：' + where);
  }

  $('#snap').onclick = snapshot;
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
  if (MODE === 'pet') initPet(); else render = initApp();
  setStatus('載入物理引擎…');
  await initAmmo();
  await loadCurrent();
  if (render) { render(); }
  if (MODE === 'app' && lastLoad && lastLoad.missing.length) console.warn('missing textures', lastLoad.missing);
})();
