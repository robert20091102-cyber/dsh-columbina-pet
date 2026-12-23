import * as THREE from 'three';
import FIELDS from '../data/fields.json';
import { Sim } from './core/sim.js';
import { MISSIONS, MECHS, DATA_ONLY } from './core/missions.js';
import { createLedger } from './core/settle.js';
import { Stage } from './view/stage.js';
import { Sound } from './view/fx.js';

const $ = (id) => document.getElementById(id), KEY = 'squad-fields.test.v1', DT = 1 / 60;
// 只存測試設定與替身帳本，不碰任何經營存檔
const saved = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })();
const opt = Object.assign({ map: 'pump', mech: 'frame', enemy: true, base: false, sound: true, visit: 'auto', walk: 4, sprint: 7, sens: 1, fov: 68, quality: 'auto' }, saved.opt);
let ledger = createLedger(saved.ledger);
const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ opt, ledger: ledger.state })); } catch { /* 無法儲存時照常遊玩 */ } };
const field = (id) => FIELDS.find((f) => f.id === id);
const isOpen = (id) => MISSIONS[id] && (!MISSIONS[id].lockedUntilBase || opt.base || ledger.state.baseUnlocked);
if (!isOpen(opt.map)) opt.map = 'pump';

const renderer = new THREE.WebGLRenderer({ canvas: $('view'), antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const stage = new Stage(renderer), sound = new Sound();
let sim = null, mode = 'menu', acc = 0, last = 0, probe = { t: 0, n: 0, hold: 0 };
const startTier = () => { stage.tier = opt.quality === 'auto' ? (matchMedia('(pointer:coarse)').matches ? 2 : 3) : +opt.quality; }; startTier();
const view = { yaw: 0, pitch: 0 }, keys = new Set(), touch = { f: 0, s: 0, run: false, act: false, order: false };
let order = false, drag = null, locked = false;

function resize() { const w = innerWidth, h = innerHeight; stage.resize(w, h, devicePixelRatio || 1); stage.camera.aspect = w / h; stage.camera.fov = opt.fov; const side = mode === 'menu' && w > 760 ? $('menu').offsetWidth / 2 : 0; if (side) stage.camera.setViewOffset(w, h, -side, 0, w, h); else stage.camera.clearViewOffset(); stage.camera.updateProjectionMatrix(); }
addEventListener('resize', resize);
const show = (id, on) => { $(id).hidden = !on; };
const setMode = (m) => { mode = m; document.body.classList.toggle('menu', m === 'menu'); document.body.classList.toggle('play', m === 'play'); show('menu', m === 'menu'); show('pause', m === 'pause'); show('result', m === 'result'); if (m !== 'play') { release(); if (document.pointerLockElement) document.exitPointerLock(); } resize(); };
function release() { keys.clear(); Object.assign(touch, { f: 0, s: 0, act: false, order: false }); stick.id = look.id = null; $('stick').classList.remove('on'); order = false; drag = null; }

// ---------- 進場／結算 ----------
let opening = 0;
async function open(map, attract = false) {
  const n = ++opening, again = opt.visit === 'again' || (opt.visit === 'auto' && !!ledger.state.cleared[map]); show('loading', true);
  const next = new Sim({ field: field(map), mech: opt.mech, enemies: opt.enemy, revisit: again, walk: opt.walk, sprint: opt.sprint, seed: (Math.random() * 1e9) | 0 });
  await stage.open(next); if (n !== opening) return; sim = next; stage.onStep = stepSound; view.yaw = view.pitch = 0; acc = 0; toastT = 0;
  show('loading', false); if (attract) return;
  $('place').textContent = field(map).name; $('chips').replaceChildren(...sim.objs.map((o) => { const i = document.createElement('i'); i.textContent = o.key; if (o.optional) i.className = 'opt'; return i; }));
  setMode('play'); toast(MISSIONS[map].goal, 5);
}
async function start() { sound.on = opt.sound; sound.start(); grab(); await open(opt.map); }
function grab() { if (document.body.classList.contains('tapping')) return; try { const p = $('view').requestPointerLock?.(); p?.catch?.(() => {}); } catch { /* 改用按住拖曳 */ } }

function settle(r) {
  setMode('result'); $('rTitle').textContent = r.success ? '完成，全隊離場' : '這趟先撤回來了'; $('rTitle').classList.toggle('no', !r.success);
  const mech = { intact: '機體完好', damaged: '機體受損', lost: '機體留在現場' }[r.mech]; $('rLine').textContent = `${field(r.mapId).name}｜${mech}${r.mapId === 'pump' ? `｜救回 ${r.rescued} 人` : ''}`;
  $('rJson').textContent = JSON.stringify(r); $('rCopy').textContent = '複製結果'; receive(r);
  window.dispatchEvent(new CustomEvent('field:settled', { detail: r }));
}
function receive(r) { const a = ledger.receive(JSON.parse(JSON.stringify(r))); $('rNotes').replaceChildren(...a.notes.map((t) => { const li = document.createElement('li'); li.textContent = t; if (!a.accepted) li.className = 'no'; return li; })); save(); return a; }

// ---------- 聲音 ----------
function ear(x, z) { const p = sim.player, dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz); return { v: 1 / (1 + d * d * 0.025), pan: d < 0.3 ? 0 : ((dx * Math.cos(view.yaw) - dz * Math.sin(view.yaw)) / d) * 0.85 }; }
function stepSound(x, z, k) { if (mode !== 'play') return; const e = ear(x, z), wet = sim.mission.wet; sound.hiss(wet ? 1500 + k * 900 : 420, wet ? 0.13 + k * 0.1 : 0.07, (wet ? 0.22 : 0.16) * k * e.v, e.pan); if (k >= 0.7 && !wet) sound.tone(70, 40, 0.1, 0.1 * e.v, e.pan); }
let toastT = 0; const toast = (t, s = 2.4) => { $('toast').textContent = t; $('toast').classList.add('on'); toastT = s; };
function react(e) {
  const at = e.x !== undefined ? ear(e.x, e.z) : { v: 1, pan: 0 }, D = stage.drops;
  switch (e.type) {
    case 'blocked': D.burst(e.x, 1.1, e.z, 22, { col: 0xffe9a8, up: 2.6, out: 3.4, size: 0.04, life: 0.45 }); sound.tone(1900, 700, 0.22, 0.2 * at.v, at.pan, 'triangle'); sound.hiss(3200, 0.16, 0.3 * at.v, at.pan); break;
    case 'lunge': sound.hiss(2600, 0.3, 0.3 * at.v, at.pan, 0.5); break;
    case 'slash': case 'hit': D.burst(e.x, 1.1, e.z, 8, { col: 0xffffff, up: 1.4, out: 2, size: 0.035, life: 0.3 }); sound.hiss(1800, 0.12, 0.2 * at.v, at.pan); break;
    case 'interrupt': toast(e.by === 'iris' ? 'Iris 被打斷，重新開鎖' : '被打斷了，重新來'); break;
    case 'order': toast('Iris：我來開鎖，幫我看著她。'); break;
    case 'done': sound.tone(520, 780, 0.16, 0.12); if (e.obj.kind === 'worker') toast(sim.objs.every((o) => o.done) ? '兩位工人都脫困了，出口見' : `${e.obj.name} 往出口跑了`); else if (e.obj.kind === 'crane') toast('北路通了'); break;
    case 'gate': sound.hiss(240, 2.4, 0.4); sound.tone(90, 60, 2.3, 0.1, 0, 'sawtooth'); break;
    case 'craneMove': sound.tone(110, 85, 6.5, 0.07, 0, 'sawtooth'); break;
    case 'safe': toast(`已接到${e.worker.obj.name}`); break;
    case 'lost': toast(sim.complete ? '機體斷線，小隊自行撤離' : '機體斷線，小隊撤退'); break;
    case 'settled': settle(e.result); break;
  }
}

// ---------- 迴圈 ----------
/** 自動畫質：每 1.5 秒看平均每格時間，太慢降一級；不動玩法。 */
function adapt(dt) {
  if (opt.quality !== 'auto' || dt >= 0.1 && !probe.n) return; probe.t += dt; probe.n++; if (probe.t < 1.5) return; const ms = (probe.t / probe.n) * 1000; probe.t = probe.n = 0; if (probe.hold-- > 0) return;
  if (ms > 24 && stage.tier > 0) { stage.tier--; probe.hold = 1; resize(); }
}
function input() {
  const k = (...c) => c.some((x) => keys.has(x)), i = { yaw: view.yaw, f: (k('KeyW', 'ArrowUp') ? 1 : 0) - (k('KeyS', 'ArrowDown') ? 1 : 0) + touch.f, s: (k('KeyD', 'ArrowRight') ? 1 : 0) - (k('KeyA', 'ArrowLeft') ? 1 : 0) + touch.s, sprint: k('ShiftLeft', 'ShiftRight') || touch.run, act: k('KeyE') || touch.act, order: order || touch.order };
  order = touch.order = false; return i;
}
function frame(t) {
  requestAnimationFrame(frame); const dt = Math.min(0.1, (t - last) / 1000 || 0); last = t; if (!sim) return;
  if (mode === 'play') {
    acc += dt; let first = true;
    while (acc >= DT && mode === 'play') { const i = first ? input() : { ...input(), order: false }; first = false; sim.step(DT, i); acc -= DT; const ev = sim.events.splice(0); for (const e of ev) react(e); }
    if (toastT > 0 && (toastT -= dt) <= 0) $('toast').classList.remove('on');
    hud();
    adapt(dt);
  }
  stage.update(mode === 'pause' ? 0 : dt, mode === 'play' ? acc / DT : 1, view, mode === 'menu'); stage.render();
}
let sig = '';
function hud() {
  const p = sim.player, o = sim.objs.find((q) => q.op), pr = sim.prompt, prog = sim.exit.progress || (o ? o.progress : 0);
  $('pbar').style.transform = `scaleX(${prog})`; $('ring').style.strokeDasharray = `${prog * 100} 100`;
  const s = JSON.stringify([pr, sim.orderPrompt, Math.round(p.hp), sim.objs.map((q) => [q.done, q.op, q.busy]), sim.rescued]); if (s === sig) return; sig = s;
  $('prompt').className = pr ? 'on' + (pr.warn ? ' warn' : '') : ''; if (pr) { $('ptext').textContent = pr.text; if (pr.act) { const k = document.createElement('kbd'); k.textContent = 'E'; $('ptext').prepend(k); } }
  $('tAct').classList.toggle('can', !!pr?.act); $('order').classList.toggle('on', !!sim.orderPrompt); $('tOrder').classList.toggle('on', !!sim.orderPrompt);
  [...$('chips').children].forEach((c, i) => { const q = sim.objs[i], w = sim.workers.find((v) => v.obj === q), fin = q.done && (!w || w.state === 'safe' || w.state === 'gone'); c.className = [q.optional && 'opt', fin ? 'done' : (q.done || q.op === 'iris' || q.busy) && 'run'].filter(Boolean).join(' '); });
  $('mechbar').firstElementChild.style.width = (p.hp / p.maxHp) * 100 + '%'; $('mechtxt').textContent = { intact: '機體完好', damaged: '機體受損', lost: '斷線' }[sim.mechState];
}

// ---------- 輸入 ----------
const turn = (dx, dy, k) => { view.yaw -= dx * k * opt.sens; view.pitch = Math.max(-1.35, Math.min(1.35, view.pitch - dy * k * opt.sens)); };
const pause = () => { if (mode === 'play') { $('pauseGoal').textContent = MISSIONS[sim.id].goal; setMode('pause'); } };
const resume = () => { if (mode === 'pause') { setMode('play'); last = performance.now(); grab(); } };
addEventListener('keydown', (e) => {
  if (e.code === 'KeyP' || e.code === 'Escape') { if (!$('options').hidden) closeOpt(); else if (mode === 'play') pause(); else if (e.code === 'KeyP') resume(); return; }
  if (mode !== 'play') return; if (!e.repeat && e.code === 'KeyF') order = true; keys.add(e.code); if (/^(Arrow|Space|Key[WASDEF])/.test(e.code) && !e.ctrlKey && !e.metaKey) e.preventDefault();
});
addEventListener('keyup', (e) => keys.delete(e.code)); addEventListener('blur', () => { release(); });
document.addEventListener('visibilitychange', () => document.hidden && pause());
document.addEventListener('pointerlockchange', () => { const was = locked; locked = document.pointerLockElement === $('view'); if (was && !locked && mode === 'play') pause(); });
document.addEventListener('mousemove', (e) => { if (mode === 'play' && locked) turn(e.movementX, e.movementY, 0.0022); });
const stick = { id: null, x: 0, y: 0 }, look = { id: null, x: 0, y: 0 }, cv = $('view');
const finger = (on) => document.body.classList.toggle('tapping', on); finger(matchMedia('(pointer:coarse)').matches);
addEventListener('pointerdown', (e) => { if (e.pointerType !== 'pen') finger(e.pointerType === 'touch'); }, true);
cv.addEventListener('pointerdown', (e) => {
  if (mode !== 'play') return; e.preventDefault();
  if (e.pointerType === 'mouse') { if (!locked) { drag = { x: e.clientX, y: e.clientY }; cv.setPointerCapture(e.pointerId); grab(); } return; }
  if (e.clientX < innerWidth * 0.45 && stick.id === null) { Object.assign(stick, { id: e.pointerId, x: e.clientX, y: e.clientY }); const s = $('stick'); s.style.left = e.clientX + 'px'; s.style.top = e.clientY + 'px'; s.firstElementChild.style.transform = ''; s.classList.add('on'); }
  else if (look.id === null) Object.assign(look, { id: e.pointerId, x: e.clientX, y: e.clientY }); cv.setPointerCapture(e.pointerId);
});
cv.addEventListener('pointermove', (e) => {
  if (mode !== 'play') return;
  if (drag && e.pointerType === 'mouse' && !locked) { turn(e.clientX - drag.x, e.clientY - drag.y, 0.0042); drag = { x: e.clientX, y: e.clientY }; }
  if (e.pointerId === stick.id) { let dx = e.clientX - stick.x, dy = e.clientY - stick.y; const d = Math.hypot(dx, dy), m = 56, k = d > m ? m / d : 1; dx *= k; dy *= k; $('stick').firstElementChild.style.transform = `translate(${dx}px,${dy}px)`; const dead = d < 8 ? 0 : 1; touch.s = (dx / m) * dead; touch.f = (-dy / m) * dead; }
  if (e.pointerId === look.id) { turn(e.clientX - look.x, e.clientY - look.y, 0.0055); look.x = e.clientX; look.y = e.clientY; }
});
const lift = (e) => { if (e.pointerType === 'mouse') drag = null; if (e.pointerId === stick.id) { stick.id = null; touch.f = touch.s = 0; $('stick').classList.remove('on'); } if (e.pointerId === look.id) look.id = null; };
cv.addEventListener('pointerup', lift); cv.addEventListener('pointercancel', lift); cv.addEventListener('contextmenu', (e) => e.preventDefault());
const hold = (el, on, off) => { el.addEventListener('pointerdown', (e) => { e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch { /* 合成事件 */ } on(); }); for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(t, off); el.addEventListener('contextmenu', (e) => e.preventDefault()); };
hold($('tAct'), () => (touch.act = true), () => (touch.act = false)); hold($('tOrder'), () => (touch.order = true), () => {});
hold($('tRun'), () => { touch.run = !touch.run; $('tRun').setAttribute('aria-pressed', touch.run); $('stick').classList.toggle('run', touch.run); }, () => {});

// ---------- 選單 ----------
function menu() {
  $('maps').replaceChildren(...FIELDS.map((f) => {
    const b = document.createElement('button'), sm = document.createElement('small'), on = isOpen(f.id); b.textContent = f.name; b.dataset.map = f.id; b.disabled = !on; b.className = f.id === opt.map ? 'on' : ''; b.setAttribute('aria-pressed', f.id === opt.map);
    sm.textContent = DATA_ONLY.includes(f.id) ? '只有資料，尚未製作' : !on ? '等軍事基地解鎖' : ledger.state.cleared[f.id] ? '已首通' : `${f.size[0]} × ${f.size[1]} 公尺`; b.append(sm); b.onclick = () => { opt.map = f.id; save(); menu(); open(f.id, true); }; return b;
  }));
  const m = MISSIONS[opt.map], b = document.createElement('b'); b.textContent = m.goal; $('brief').replaceChildren(b, m.brief);
  $('mechs').replaceChildren(...Object.entries(MECHS).map(([k, v]) => { const e = document.createElement('button'), s = document.createElement('small'); e.textContent = v.name; e.dataset.mech = k; e.className = k === opt.mech ? 'on' : ''; e.setAttribute('aria-pressed', k === opt.mech); s.textContent = k === 'frame' ? '靈活，窄處好轉身' : '較寬較高，更耐撞'; e.append(s); e.onclick = () => { opt.mech = k; save(); menu(); }; return e; }));
}
const toMenu = () => { setMode('menu'); if (!isOpen(opt.map)) opt.map = 'pump'; menu(); open(opt.map, true); };
const O = { oEnemy: 'enemy', oBase: 'base', oSound: 'sound', oVisit: 'visit', oWalk: 'walk', oSprint: 'sprint', oSens: 'sens', oFov: 'fov', oQual: 'quality' };
function syncOpt() { for (const [id, k] of Object.entries(O)) { const e = $(id); if (e.type === 'checkbox') e.checked = opt[k]; else e.value = opt[k]; } $('vWalk').textContent = opt.walk + ' 公尺／秒'; $('vSprint').textContent = opt.sprint + ' 公尺／秒'; $('vSens').textContent = opt.sens; $('vFov').textContent = opt.fov + '°'; }
for (const [id, k] of Object.entries(O)) $(id).addEventListener('input', (e) => {
  const t = e.target; opt[k] = t.type === 'checkbox' ? t.checked : t.type === 'range' ? +t.value : t.value; syncOpt(); save(); sound.on = opt.sound; if (k === 'fov') resize(); if (k === 'quality') { startTier(); resize(); }
  if (sim && mode === 'pause') { sim.walk = opt.walk; sim.sprint = opt.sprint; if (k === 'enemy') sim.setEnemies(opt.enemy); } if (mode === 'menu') menu();
});
const openOpt = () => { syncOpt(); show('options', true); }, closeOpt = () => show('options', false);
$('btnStart').onclick = start; $('btnOpt').onclick = $('pOpt').onclick = openOpt; $('optClose').onclick = closeOpt;
$('optReset').onclick = () => { ledger = createLedger(); save(); menu(); $('optReset').textContent = '已清除'; setTimeout(() => ($('optReset').textContent = '清除測試紀錄'), 1500); };
$('btnPause').onclick = pause; $('pResume').onclick = resume; $('pRetry').onclick = $('rRetry').onclick = start; $('pMenu').onclick = $('rMenu').onclick = toMenu;
$('rResend').onclick = () => receive(sim.result);
$('rCopy').onclick = async () => { let ok = true; try { await navigator.clipboard.writeText($('rJson').textContent); } catch { const r = document.createRange(); r.selectNodeContents($('rJson')); const s = getSelection(); s.removeAllRanges(); s.addRange(r); ok = false; try { ok = document.execCommand('copy'); } catch { /* 保留選取給玩家手動複製 */ } } $('rCopy').textContent = ok ? '已複製' : '已選取，請手動複製'; };

resize(); menu(); syncOpt(); open(opt.map, true).then(() => requestAnimationFrame(frame));
// 給自動驗收用的唯讀窗口
window.__field = { get sim() { return sim; }, get mode() { return mode; }, view, stage, ledger: () => ledger.state };
