// 進入點：狀態、開檔、工具列與快速鍵。各分頁的內容在 panels.js。
import * as THREE from 'three';
import { $, h, icon, btn, toast, History, Store, select, bind, len, num, bytes } from './ui.js';
import { Viewer, visibleUp } from './viewer.js';
import { ENVS } from './env.js';
import { MODES, looksLikeField } from './shade.js';
import { readGlb } from './glb.js';
import { setupLoader, parse, sort, filesFromDrop, filesFromInput, parseHdr, imageTexture, recent } from './load.js';
import { save, shot } from './out.js';
import { Anim } from './anim.js';
import { Marks } from './marks.js';
import { panels, TABS } from './panels.js';
import { isApp, inbox } from './native.js';

const E0 = ENVS.studio;
export const DEFAULTS = {
  mode: 'pbr', wireOver: false, clayNormal: true, toonSteps: 3, ink: 3, uvRepeat: 1, env: 'studio', envInt: 1, envRot: 0, bg: 'grad', bgA: E0.back[0], bgB: E0.back[1], bgBlur: 0.3, exposure: 1, tone: 'neutral',
  sun: true, sunAz: E0.sun[0], sunEl: E0.sun[1], sunColor: E0.sun[2], sunInt: E0.sun[3], shadow: true, shadowSoft: 4, ground: true, ao: 1, bloom: E0.bloom, dof: 0, sat: 1, con: 1, vig: 0.12, grain: 0,
  fov: 35, spin: false, spinSpeed: 1.2, grid: true, axes: false, bounds: false, skeleton: false, human: false, hud: true, clip: 'off', clipAt: 0.5, clipFlip: false, eye: 1.6, walkSpeed: 2.6, flyMode: false, walls: true, snap: true,
  budget: 'desktop', fps: 30, speed: 1, loop: 'repeat', fade: 0.25, rotOnly: false, tab: 'scene', shotSize: 'view', shotClear: false, shotLabels: false, turnSec: 6, slimRatio: 1, slimTex: '1024', slimWebp: true, slimMode: 'quantize',
};

const st = new Store(DEFAULTS, 'glb-viewer.v1'); Object.assign(st.v, { clip: 'off', spin: false, dof: 0, wireOver: false, mode: 'pbr' }); if (st.v.env === 'custom') st.v.env = 'studio';
const S = st.v;
/** 全部分頁共用的狀態。 */
export const app = { st, S, models: [], sel: null, mat: null, tool: 'pick', gizmo: null, dirty: false, views: [] };
globalThis.glbViewer = app; // 方便在主控台檢查，也供自動測試使用

let V; try { V = app.V = new Viewer($('view'), S); } catch (e) { document.body.replaceChildren(h('p', { style: 'padding:32px;font-size:18px' }, '這個瀏覽器沒有開啟 WebGL，無法顯示 3D。請開啟硬體加速，或改用新版 Chrome、Edge、Safari。')); throw e; }
setupLoader(V.r, V.low);
app.hist = new History(() => { $('bUndo').disabled = !app.hist.i; $('bRedo').disabled = app.hist.i >= app.hist.l.length; app.dirty = app.hist.i > 0; });
app.anim = new Anim(app); app.marks = new Marks(app);

// ---- 設定改變時只更新需要的部分 ----
const has = (ks, l) => ks.some((k) => l.includes(k)), MODE_KEYS = ['mode', 'wireOver', 'clayNormal', 'toonSteps', 'ink', 'uvRepeat'], AID = ['grid', 'axes', 'bounds', 'skeleton', 'human', 'bgA', 'bg', 'env'];
st.apply = (ks) => { if (has(ks, MODE_KEYS)) V.applyMode(); else V.light(); if (has(ks, AID)) V.drawAids(); if (ks.some((k) => k.startsWith('clip'))) V.applyClip(); if (ks.includes('fov')) V.lens(); if (ks.includes('mode')) app.refresh('view'); app.anim.setting(ks); V.touch(2); };
app.setEnv = (k) => { const E = ENVS[k]; if (E) st.many({ env: k, sunAz: E.sun[0], sunEl: E.sun[1], sunColor: E.sun[2], sunInt: E.sun[3], bgA: E.back[0], bgB: E.back[1], bloom: E.bloom, sun: true }); else st.set('env', k); app.refresh('light'); };

// ---- 分頁 ----
app.refresh = (...tabs) => { if (!tabs.length || tabs.includes(S.tab)) app.draw(); };
app.draw = () => { const p = $('panel'), y = p.scrollTop, f = document.activeElement?.id; st.bag?.forEach((x) => x()); st.bag = []; p.replaceChildren(...panels[S.tab](app).flat().filter(Boolean)); p.scrollTop = y; if (f && p.contains($(f))) $(f).focus({ preventScroll: true }); };
app.tab = (t) => { const same = S.tab === t; $('app').classList.toggle('folded', same && innerWidth <= 760 && !$('app').classList.contains('folded')); st.set('tab', t); for (const b of $('tabs').children) b.setAttribute('aria-selected', String(b.dataset.t === t)); if (!same) { $('panel').scrollTop = 0; app.draw(); $('panel').scrollTop = 0; } };
app.tab2 = (t) => { $('app').classList.remove('folded'); if (S.tab === t) app.draw(); else app.tab(t); };
$('tabs').append(...TABS.map(([k, t, ic]) => h('button', { role: 'tab', 'data-t': k, 'aria-selected': String(S.tab === k), 'aria-controls': 'panel', onclick: () => app.tab(k) }, icon(ic), t)));

// ---- 開檔 ----
const busy = (t) => { $('busy').hidden = !t; if (t) $('busyText').textContent = t; return new Promise((r) => setTimeout(r, 30)); };
app.busy = busy; app.fail = (e) => { console.error(e); toast(e?.message || '沒有成功', 'bad'); };
app.ask = (title, text, yes) => new Promise((ok) => { const d = $('dlg'); d.replaceChildren(h('h2', null, title), h('p', null, text), h('div', { class: 'row' }, btn('取消', () => d.close('no')), btn(yes, () => d.close('yes'), 'main'))); d.returnValue = 'no'; d.onclose = () => ok(d.returnValue === 'yes'); d.showModal(); });
/** 一包裡有好幾個模型時，讓使用者挑。 */
app.choose = (l) => new Promise((ok) => { const d = $('dlg'); let got = []; const pick = (x) => () => { got = x; d.close(); }; d.replaceChildren(h('h2', null, `裡面有 ${l.length} 個模型`), h('div', { class: 'list', style: 'max-height:52vh;overflow:auto' }, l.map((m) => h('button', { style: 'justify-content:flex-start;text-align:start;white-space:normal;overflow-wrap:anywhere;flex:none', onclick: pick([m]) }, m.name))), h('div', { class: 'row' }, btn('取消', pick([])), l.length <= 6 && btn('全部並排', pick(l)))); d.onclose = () => ok(got); d.showModal(); });
const freeTex = (m) => { for (const k in m) if (m[k]?.isTexture) m[k].dispose(); m.dispose(); };
app.remove = (m) => { app.anim.drop(m); app.models.splice(app.models.indexOf(m), 1); V.models.remove(m.root); const mats = new Set(); m.root.traverse((o) => { if (o.isMesh) { mats.add(V.shade.original(o)); V.prep.drop(o.geometry); o.geometry.dispose(); o.skeleton?.dispose(); } }); mats.forEach(freeTex); app.hist.clear(); app.marks.clear(m); if (app.sel && !V.models.getObjectById(app.sel.id)) app.select(null); changed(); };
function changed(fit) {
  const ms = V.meshes(); V.flip = ms.length > 0 && (app.models.every((m) => m.back) || (ms.some((o) => o.isSkinnedMesh) && looksLikeField(ms.map((o) => V.shade.original(o)))));
  V.applyMode(); V.measureScene(); V.applyClip(); app.anim.refresh(); app.marks.load(); $('title').textContent = app.models.length > 1 ? `${app.models.length} 個模型` : app.models[0]?.name || 'GLB 檢視器';
  if (fit) V.fit(V.box, V.dir(0.62, 0.34, 0.8), true); hud(); app.draw(); blank();
}
app.changed = changed;
/** 會被動作帶著走的節點，底下的零件不能合併。 */
V.moving = (o) => { const m = app.modelOf(o); if (!m) return true; if (m.animated?.n !== m.clips.length) { m.animated = new Set(); m.animated.n = m.clips.length; for (const c of m.clips) for (const t of c.tracks) m.animated.add(THREE.PropertyBinding.parseTrackName(t.name).nodeName); } if (!m.animated.size) return false; for (let p = o; p && p !== V.models; p = p.parent) if (m.animated.has(p.name) || m.animated.has(p.uuid)) return true; return false; };
V.canBatch = () => !app.marks.k;
const step = (t) => { $('busyText').textContent = t; };
async function add(name, data, { replace, quiet, noRecent } = {}) {
  // 手機開大檔時先放掉舊模型，兩份同時在記憶體裡容易被系統關掉
  const clear = () => { for (const m of [...app.models]) app.remove(m); }, tight = replace && V.low && app.models.reduce((n, m) => n + m.size, data.length) > 60e6; if (tight) { readGlb(data); clear(); }
  const p = await parse(data); if (replace) clear();
  const m = { id: Math.random().toString(36).slice(2), name, blob: new Blob([data]), size: data.length, ...p }; m.root.name ||= name.replace(/\.\w+$/, ''); m.root.userData.model = undefined;
  m.root.traverse((o) => { if (o.isMesh) { V.shade.setOriginal(o, o.material); for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'aoMap']) if (o.material[k]) o.material[k].anisotropy = Math.min(8, V.r.capabilities.getMaxAnisotropy()); } });
  V.busy = true; try { await V.warm(m.root, step);
  if (app.models.length) { const a = V.boxOf(V.models), b = V.boxOf(m.root, new THREE.Box3()); m.dx = a.max.x - b.min.x + Math.max(0.15, (b.max.x - b.min.x) * 0.15); m.root.position.x += m.dx; }
  app.models.push(m); V.models.add(m.root);
  const all = V.meshes(), mats = all.map((o) => V.shade.original(o)), anime = mats.some((x) => x.userData.mmd) || p.json.extensions?.VRM || p.json.extensions?.VRMC_vrm, want = looksLikeField(mats) ? 'field' : anime ? 'toon' : 'pbr'; m.back = !!p.json.extensions?.VRM && !p.json.extensions?.VRMC_vrm;
  for (const x of mats) if (x.userData.mmd && x.transparent) x.depthWrite = true; // MMD 的半透明材質會寫入深度，頭髮才不會前後錯亂
  if (S.mode === 'pbr' || S.mode === app.auto) { app.auto = want; if (S.mode !== want) st.many({ mode: want }); if (want !== 'pbr') toast(want === 'field' ? '依專案的材質名稱顯示' : '動漫角色用三渲二顯示', '', ['看原始材質', () => st.set('mode', 'pbr')]); } if (!noRecent) recent.add(name, m.blob).then(() => app.refresh('scene')); app.hist.clear(); app.anim.add(m); changed(true); step('準備顯示'); await V.batch(); V.prepare(true); await V.compile(); } finally { V.busy = false; V.touch(3); } if (p.cut) toast(`貼圖很大，先以 ${p.cut} px 顯示，匯出仍是原尺寸`);
  const donors = app.models.filter((x) => x !== m); if (!quiet && m.clips.length && donors.length) { const to = donors.find((d) => !d.clips.length && app.anim.match(d, m.clips) > 0.8); if (to) toast(`${name} 的動作可以套到 ${to.name}`, '', ['套用', () => { app.anim.adopt(to, m.clips); app.remove(m); }]); }
  return m;
}
app.addBytes = add;
app.open = async (list, how = 'replace') => {
  if (!list.length) return; if (how === 'replace' && app.dirty && app.models.length && !(await app.ask('還沒匯出修改', '開啟新模型後，目前的修改會消失。', '直接開啟'))) return; await busy('讀取檔案'); let first = how === 'replace', got = 0;
  try {
    const r = await sort(list, V.r), missing = []; if (r.models.length > 1 && (r.packed || r.models.some((x) => x.path.includes('/')))) { busy(); r.models = await app.choose(r.models); if (!r.models.length) return; }
    for (const f of r.models) { await busy(`載入 ${f.name}`); try { try { localStorage.setItem('glb-viewer.opening', '1'); } catch { /* 沒有儲存空間 */ } const g = await f.load(); missing.push(...g.missing); await add(f.name, g.bytes, { replace: first }); first = false; got++; } catch (e) { app.fail(new Error(`${f.name}：${e.message}`)); } }
    for (const [n, b] of r.hdr) { V.env.addHdr(parseHdr(b)); app.setEnv('custom'); st.set('bg', 'env'); toast(`已換上環境光 ${n}`); got++; }
    if (r.images.length && !r.models.length) { if (app.mat) { await app.setTexture(app.mat, 'map', r.images[0][1]); got++; } else toast('先點選模型上的材質，再拖入圖片換貼圖'); }
    if (missing.length) toast(`找不到 ${missing.length} 個檔案：${missing.slice(0, 3).join('、')}。請把模型和貼圖一起選，或壓成 ZIP 再開`, 'bad'); if (r.advice) toast(r.advice, 'bad'); else if (!got && !r.images.length && !r.models.length) toast('沒有找到看得懂的 3D 檔案', 'bad');
  } catch (e) { app.fail(e); } finally { try { localStorage.removeItem('glb-viewer.opening'); } catch { /* 同上 */ } busy(); }
};
app.pickFile = (accept, on) => { const f = $('fOne'); f.accept = accept; f.value = ''; f.onchange = () => f.files[0] && on(f.files[0]); f.click(); };
let how = 'replace'; app.browse = (w = 'replace') => { how = w; $('fOpen').value = ''; $('fOpen').click(); }; $('fOpen').onchange = (e) => app.open(filesFromInput(e.target.files), how);
{ // 拖放
  let depth = 0; const D = $('drop'), end = () => { depth = 0; D.hidden = true; }, isFile = (e) => [...(e.dataTransfer?.types || [])].includes('Files');
  addEventListener('dragenter', (e) => { if (isFile(e)) { depth++; D.hidden = false; D.children[1].hidden = !app.models.length; } }); addEventListener('dragleave', () => { if (--depth <= 0) end(); });
  addEventListener('dragover', (e) => { if (!isFile(e)) return; e.preventDefault(); const t = e.target.closest?.('[data-how]'); for (const c of D.children) c.classList.toggle('over', c === t); });
  addEventListener('drop', async (e) => { if (!isFile(e)) return; e.preventDefault(); const w = e.target.closest?.('[data-how]')?.dataset.how || 'replace'; end(); try { app.open(await filesFromDrop(e.dataTransfer), w); } catch (x) { app.fail(x); } });
}

// ---- 選取與變形 ----
app.modelOf = (o) => { while (o && o.parent !== V.models) o = o.parent; return app.models.find((m) => m.root === o); };
app.select = (o, mat) => {
  app.sel = o; const ms = o ? V.meshes(o) : []; app.mat = mat || (ms.length ? V.shade.original(o.isMesh ? o : ms[0]) : null); V.shade.highlight(o && !app.models.some((m) => m.root === o) ? ms : []); if (S.clip !== 'off') V.applyClip(); app.selBox();
  if (app.gizmo && o) V.gizmo.attach(o); else V.gizmo.detach(); V.touch(2); app.refresh('scene', 'mat');
};
app.selBox = () => { const o = app.sel; V.selBox.visible = !!o; if (o) { V.boxOf(o, V.selBox.box); if (V.selBox.box.isEmpty()) V.selBox.visible = false; } V.touch(); };
V.focusBox = () => { if (!app.sel) return null; const b = V.boxOf(app.sel, new THREE.Box3()); return b.isEmpty() ? null : b; };
app.focus = () => V.fit(V.focusBox() || V.box);
const trs = (o) => ({ p: o.position.clone(), q: o.quaternion.clone(), s: o.scale.clone() }), put = (o, t) => { o.position.copy(t.p); o.quaternion.copy(t.q); o.scale.copy(t.s); V.measureScene(); app.selBox(); app.refresh('scene'); };
app.transform = (o, label, fn, key) => { app.marks.explode(0); const a = trs(o); fn(o); const b = trs(o); put(o, b); app.hist.push(label, () => put(o, b), () => put(o, a), key && key + o.id); };
{ let from; V.gizmo.addEventListener('mouseDown', () => { from = trs(app.sel); }); V.gizmo.addEventListener('mouseUp', () => { const o = app.sel, a = from, b = trs(o); app.hist.push('變形', () => put(o, b), () => put(o, a)); put(o, b); }); V.gizmo.addEventListener('objectChange', () => { if (V.batches.list.length) V.unbatch(); if (app.sel?.isBone) V.poses.ver++; app.selBox(); }); }
app.show = (list, on, label) => { const was = list.map((o) => o.visible), set = (f) => { list.forEach((o, i) => { o.visible = f(i); }); app.selBox(); V.measureScene(); app.refresh('scene'); }; app.hist.run(label, () => set(() => on), () => set((i) => was[i])); };
app.isolate = (o) => { if (!o) return; const hide = [], keep = new Set(); for (let p = o; p && p !== V.models; p = p.parent) keep.add(p); const walk = (n) => { for (const c of n.children) { if (c === o || c.isBone) continue; if (keep.has(c)) walk(c); else if (c.visible) hide.push(c); } }; walk(V.models); if (hide.length) app.show(hide, false, '單獨顯示'); app.focus(); };
app.showAll = () => { const l = []; V.models.traverse((o) => { if (!o.visible) l.push(o); }); if (l.length) app.show(l, true, '全部顯示'); };
app.del = (o) => { const m = app.modelOf(o); if (!m) return; if (m.root === o) return app.remove(m); const p = o.parent, i = p.children.indexOf(o), sync = () => { V.applyMode(); V.measureScene(); app.select(null); }; app.hist.run('刪除物件', () => { p.remove(o); sync(); }, () => { p.add(o); p.children.splice(p.children.indexOf(o), 1); p.children.splice(i, 0, o); sync(); }); toast(`已刪除 ${o.name || '物件'}`, '', ['復原', () => app.undo()]); };

// ---- 材質 ----
app.edit = (mat, label, key, val) => { const old = mat[key], cp = (v) => (v?.isColor || v?.isVector2 ? v.clone() : v), a = cp(old), set = (v) => { if (old?.isColor || old?.isVector2) mat[key].copy(v); else mat[key] = v; if (key === 'alphaTest' || !(typeof v === 'number' || v?.isColor || v?.isVector2)) mat.needsUpdate = true; if (key === 'transparent' && V.batches.list.length) V.unbatch(); if (S.mode !== 'pbr') V.applyMode(); V.touch(3); }; const b = cp(val); app.hist.run(label, () => { set(b); }, () => { set(a); app.refresh('mat'); }, key + mat.uuid); };
app.setTexture = async (mat, key, data) => { const srgb = key === 'map' || key === 'emissiveMap', t = data ? await imageTexture(data, srgb) : null; if (t && mat[key]) { t.repeat.copy(mat[key].repeat); t.offset.copy(mat[key].offset); t.channel = mat[key].channel; t.wrapS = mat[key].wrapS; t.wrapT = mat[key].wrapT; } if (key === 'emissiveMap' && t && !mat.emissive.getHex()) mat.emissive.set(0xffffff); app.edit(mat, '換貼圖', key, t); if (key === 'roughnessMap') mat.metalnessMap = t; app.refresh('mat'); toast(t ? '已換上貼圖' : '已移除貼圖'); };

// ---- 工具列 ----
app.undo = () => { const l = app.hist.undo(); if (l) toast('已復原：' + l); }; app.redo = () => { const l = app.hist.redo(); if (l) toast('已重做：' + l); };
app.setTool = (t) => { app.tool = t; app.gizmo = { move: 'translate', rot: 'rotate', size: 'scale' }[t] || null; if (app.gizmo) { app.marks.explode(0); V.gizmo.setMode(app.gizmo); if (app.sel) V.gizmo.attach(app.sel); else toast('先點選一個物件'); } else V.gizmo.detach(); if (t === 'walk') { V.startWalk(); walkUi(true); } else if (V.walk) { V.stopWalk(); walkUi(false); } app.marks.cancel(); $('view').classList.toggle('pick', t === 'rule' || t === 'pin'); for (const b of $('tools').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.k === t)); if (t === 'rule') toast('點兩個位置量距離'); if (t === 'pin') toast('點模型上的位置加註記'); V.touch(2); };
const TOOLS = [['pick', '選取', 'V'], ['move', '移動', 'G'], ['rot', '旋轉', 'R'], ['size', '縮放', 'S'], null, ['rule', '量距離', 'M'], ['pin', '加註記', 'N'], null, ['walk', '走進場景', 'B']];
$('tools').append(...TOOLS.map((t) => (t ? h('button', { class: 'ic', 'data-k': t[0], 'aria-label': t[1], title: `${t[1]} ${t[2]}`, 'aria-pressed': String(t[0] === 'pick'), onclick: () => app.setTool(app.tool === t[0] ? 'pick' : t[0]) }, icon(t[0])) : h('hr'))));
const orthoB = h('button', { 'aria-pressed': 'false', title: '正交投影 5', onclick: () => app.ortho() }, '正交'); app.ortho = () => { V.setOrtho(!V.cam.isOrthographicCamera); orthoB.setAttribute('aria-pressed', String(!!V.cam.isOrthographicCamera)); V.light(); };
$('views').append(...[['iso', '斜', '0'], ['front', '前', '1'], ['right', '右', '3'], ['back', '後', '4'], ['left', '左', '6'], ['top', '上', '7']].map(([k, t, q]) => h('button', { title: `${t}視圖 ${q}`, 'aria-label': t + '視圖', onclick: () => V.view(k) }, t)), h('button', { title: '對焦 F', 'aria-label': '對焦', onclick: () => app.focus() }, icon('aim')), orthoB);
$('bOpen').append(icon('open'), h('span', null, '開啟檔案')); $('bOpen').onclick = () => app.browse(); $('bOpen').setAttribute('aria-label', '開啟檔案');
for (const [id, ic, f] of [['bUndo', 'undo', app.undo], ['bRedo', 'redo', app.redo], ['bShot', 'cam', () => quickShot()], ['bHelp', 'help', () => help()]]) { $(id).append(icon(ic)); $(id).onclick = f; }
const modeSel = select('', MODES, { value: S.mode, on: (v) => st.set('mode', v), id: 'modeTop' }); modeSel.setAttribute('aria-label', '顯示模式'); $('modeSlot').append(modeSel); st.sub('mode', (v) => { modeSel.value = v; });
app.stem = () => (app.models[0]?.name || 'model').replace(/\.\w+$/, '');
const quickShot = async () => { try { const t = await save(app.stem() + '.png', await shot(V, { w: Math.round(V.w * V.maxDpr), h: Math.round(V.h * V.maxDpr), overlay: false })); if (t) toast(t); } catch (e) { app.fail(e); } };

const KEYS = [['拖曳', '旋轉'], ['右鍵拖曳或雙指', '平移'], ['滾輪或雙指縮放', '拉近拉遠'], ['點一下', '選取物件'], ['點兩下', '對焦到點擊處'], ['F', '對焦選取的物件'], ['0 1 3 4 6 7', '斜、前、右、後、左、上'], ['5', '正交投影'], ['V G R S', '選取、移動、旋轉、縮放'], ['M', '量距離'], ['N', '加註記'], ['B', '走進場景，WASD 走動'], ['H', '隱藏'], ['Shift H', '單獨顯示'], ['Alt H', '全部顯示'], ['Delete', '刪除'], ['Z', '線框疊加'], ['空白鍵', '播放動作'], ['← →', '前後一格'], ['P', '截圖'], ['Ctrl Z', '復原'], ['Esc', '取消']];
const help = () => { const d = $('dlg'); d.onclose = null; d.replaceChildren(h('h2', null, '操作說明'), h('p', { class: 'note' }, '把模型、ZIP 或整個資料夾拖進畫面就能開啟。支援 GLB、glTF、VRM、FBX、PMX、PMD、OBJ、DAE、STL、PLY、3MF、USDZ、3DS。模型有另外的貼圖時，請一起選。拖入 HDR 會換環境光，先選材質再拖入圖片會換底色貼圖。檔案只在這台裝置處理，不會上傳。'), h('div', { class: 'keys', style: 'margin-top:14px' }, KEYS.map(([k, t]) => h('div', null, h('span', null, t), h('kbd', null, k)))), h('div', { class: 'row' }, btn('關閉', () => d.close(), 'main'))); d.showModal(); };

// ---- 滑鼠與觸控 ----
{
  const c = $('view'); let down = null, look = null; const stick = $('stick'); const pts = new Set();
  c.addEventListener('pointerdown', (e) => { pts.add(e.pointerId); V.input = performance.now(); c.focus({ preventScroll: true }); down = pts.size === 1 && e.button === 0 ? { x: e.clientX, y: e.clientY, t: performance.now() } : null; V.hold = true; if (V.walk) { look = { id: e.pointerId, x: e.clientX, y: e.clientY }; c.setPointerCapture(e.pointerId); } });
  c.addEventListener('pointermove', (e) => { V.input = performance.now(); if (V.walk && look?.id === e.pointerId) { V.walk.yaw -= (e.clientX - look.x) * 0.0042; V.walk.pitch = Math.max(-1.5, Math.min(1.5, V.walk.pitch - (e.clientY - look.y) * 0.0042)); look.x = e.clientX; look.y = e.clientY; V.look(); } else if (app.tool === 'rule' && !pts.size) app.marks.hover(e); });
  const up = (e) => { pts.delete(e.pointerId); V.hold = pts.size > 0; if (look?.id === e.pointerId) look = null; }; c.addEventListener('pointercancel', (e) => { up(e); down = null; });
  c.addEventListener('pointerup', (e) => { up(e); const d = down; down = null; if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 6 || performance.now() - d.t > 600 || V.gizmo.dragging || V.walk) return; const hit = V.hit(V.ndc(e)); if (app.tool === 'rule' || app.tool === 'pin') return app.marks.click(hit, V.ndc(e)); if (V.gizmo.axis) return; if (hit) app.select(hit.object); else if (app.sel) app.select(null); });
  c.addEventListener('dblclick', (e) => { const hit = V.hit(V.ndc(e)); if (!hit) return; if (V.walk) { V.walk.pos.copy(hit.point).y += S.eye; V.walk.goal = V.walk.pos.y; V.touch(3); return; } if (app.tool === 'rule' || app.tool === 'pin') return; V.focus = hit.point.clone(); const d = V.cam.position.clone().sub(hit.point); V.go({ pos: hit.point.clone().addScaledVector(d, 0.6), target: hit.point.clone() }); });
  c.addEventListener('contextmenu', (e) => e.preventDefault());
  const st2 = (e) => { const b = stick.getBoundingClientRect(), x = (e.clientX - b.left - b.width / 2) / (b.width / 2), y = (e.clientY - b.top - b.height / 2) / (b.height / 2), l = Math.max(1, Math.hypot(x, y)); if (V.walk) { V.walk.stick.x = x / l; V.walk.stick.y = y / l; } stick.firstChild.style.transform = `translate(${(x / l) * 40}px,${(y / l) * 40}px)`; V.look(); };
  stick.addEventListener('pointerdown', (e) => { stick.setPointerCapture(e.pointerId); st2(e); }); stick.addEventListener('pointermove', (e) => stick.hasPointerCapture(e.pointerId) && st2(e)); for (const n of ['pointerup', 'pointercancel']) stick.addEventListener(n, () => { if (V.walk) V.walk.stick.x = V.walk.stick.y = 0; stick.firstChild.style.transform = ''; });
}
function walkUi(on) { $('walkbar').hidden = !on; $('views').hidden = on; $('stick').hidden = !(on && matchMedia('(pointer:coarse)').matches); if (on) $('walkbar').replaceChildren(h('span', null, matchMedia('(pointer:coarse)').matches ? '搖桿走動，拖曳轉頭，點兩下瞬間移動' : 'WASD 走動，拖曳轉頭，Shift 加速，點兩下瞬間移動'), btn('離開', () => app.setTool('pick'))); }

const typing = (e) => e.target.closest?.('input:not([type=range],[type=checkbox]),textarea,select,dialog');
addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && !typing(e)) { const k = e.key.toLowerCase(); if (k === 'z' || k === 'y') { e.preventDefault(); (k === 'y' || e.shiftKey ? app.redo : app.undo)(); } if (k === 'o') { e.preventDefault(); app.browse(); } return; }
  if (typing(e) || e.metaKey) return; const k = e.key.toLowerCase();
  if (V.walk) { if (k === 'escape' || k === 'b') return app.setTool('pick'); V.walk.keys.add({ arrowup: 'w', arrowdown: 's', arrowleft: 'a', arrowright: 'd' }[k] || k); if (/^(arrow|[wasdqe ]$)/.test(k)) e.preventDefault(); V.touch(); return; }
  const f = { f: app.focus, 0: () => V.view('iso'), 1: () => V.view('front'), 3: () => V.view('right'), 4: () => V.view('back'), 6: () => V.view('left'), 7: () => V.view('top'), 5: app.ortho, v: () => app.setTool('pick'), g: () => app.setTool('move'), r: () => app.setTool('rot'), s: () => app.setTool('size'), m: () => app.setTool('rule'), n: () => app.setTool('pin'), b: () => app.setTool('walk'), z: () => st.set('wireOver', !S.wireOver), p: quickShot, '?': help, delete: () => app.sel && app.del(app.sel),
    h: () => (e.altKey ? app.showAll() : e.shiftKey ? app.isolate(app.sel) : app.sel && app.show([app.sel], false, '隱藏')), ' ': () => { if (e.target.closest('button,input,a')) return false; app.anim.toggle(); }, arrowleft: () => (e.target.closest('input,nav') ? false : app.anim.step(-1)), arrowright: () => (e.target.closest('input,nav') ? false : app.anim.step(1)), escape: () => { if (app.marks.cancel()) return; if (app.tool !== 'pick') app.setTool('pick'); else app.select(null); } }[k]; if (f && f() !== false) e.preventDefault();
});
addEventListener('keyup', (e) => { const k = e.key.toLowerCase(); V.walk?.keys.delete({ arrowup: 'w', arrowdown: 's', arrowleft: 'a', arrowright: 'd' }[k] || k); }); addEventListener('blur', () => V.walk?.keys.clear());

// ---- 左上資訊與開場 ----
function hud() { const b = V.box, s = b.getSize(new THREE.Vector3()), t = app.models.reduce((n, m) => n + m.info.tris, 0); $('hud').textContent = S.hud && app.models.length ? `${num(t)} 面\n${len(s.x)} × ${len(s.y)} × ${len(s.z)}\n${bytes(app.models.reduce((n, m) => n + m.size, 0))}` : ''; }
app.hud = hud; st.sub('hud', () => app.models.length && hud(), []); V.after.add(() => app.marks.place());
$('app').addEventListener('touchmove', (e) => { if (e.target === $('view')) e.preventDefault(); }, { passive: false });
/** 還沒有模型時的開場畫面：開檔按鈕和最近開過的檔案。 */
function blank() {
  const on = !app.models.length, E = $('empty'); E.hidden = !on; $('stage').classList.toggle('none', on); if (!on) return; const L = h('div', { class: 'list' });
  E.replaceChildren(h('h2', null, '開啟 3D 模型'), btn('選擇檔案', () => app.browse(), 'main', 'open'), h('p', null, 'GLB、VRM、FBX、MMD、OBJ、STL、ZIP 等格式。有另外的貼圖時，請一起選。'), L); app.recents(L);
}
app.reopen = async (r) => app.open([[r.name, new Uint8Array(await r.bytes.arrayBuffer())]]);
app.blank = blank;
app.recents = (L) => recent.list().then((l) => { L.replaceChildren(...(l.length ? [h('h3', null, '最近開啟')] : []), ...l.slice(0, 5).map((r) => h('button', { style: 'justify-content:space-between', onclick: () => app.reopen(r) }, h('span', { style: 'overflow:hidden;text-overflow:ellipsis' }, r.name), h('small', null, bytes(r.size))))); return l; });
app.ready = (async () => {
  let crashed = false; try { crashed = !!localStorage.getItem('glb-viewer.opening'); localStorage.removeItem('glb-viewer.opening'); } catch { /* 沒有儲存空間 */ } changed();
  try { const sent = await inbox(); if (sent.length) await app.open(sent); else if (crashed) toast('上次的檔案沒有開成功，可能是記憶體不夠', 'bad'); } catch (e) { app.fail(e); }
})();

// ---- Android App：返回鍵與「用其他 App 開啟」 ----
if (isApp) {
  /** 回傳 true 表示網頁已經處理，App 不必離開。 */
  app.back = () => { const d = $('dlg'); if (d.open) { d.close('no'); return true; } if (app.marks.cancel()) return true; if (app.tool !== 'pick') { app.setTool('pick'); return true; } if (app.sel) { app.select(null); return true; } return false; };
  app.receive = async () => { await app.ready; try { const l = await inbox(); if (l.length) await app.open(l); } catch (e) { app.fail(e); } };
}
