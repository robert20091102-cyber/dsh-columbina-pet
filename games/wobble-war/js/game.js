// 歪歪大戰場 — 遊戲流程、介面、鏡頭與輸入
'use strict';

const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ── 存檔 ──
const SAVE_KEY = 'wobblewar.save.v1';
let SAVE = { lv: {}, endless: 0, slots: [], set: { shadow: true, vol: 0.6, hp: true, num: true, shake: true, quality: 1, cheat: false } };
function loadSave(data) {
  try {
    const raw = data || JSON.parse(localStorage.getItem(SAVE_KEY) || 'null');
    if (raw && raw.lv) { SAVE = Object.assign(SAVE, raw); SAVE.set = Object.assign({ shadow: true, vol: 0.6, hp: true, num: true, shake: true, quality: 1, cheat: false }, raw.set || {}); }
  } catch (e) { /* 沒有存檔也能玩 */ }
}
function writeSave() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(SAVE)); } catch (e) { } }

function levelWon(l) { return SAVE.lv[l.id] && SAVE.lv[l.id].s > 0; }
function worldUnlocked(wi) { return SAVE.set.cheat || wi === 0 || levelWon(bossOf(WORLDS[wi - 1])); }
function levelUnlocked(wi, li) { return worldUnlocked(wi) && (SAVE.set.cheat || li === 0 || levelWon(WORLDS[wi].levels[li - 1])); }
function unlockedFactions() {
  if (SAVE.set.cheat) return FACTIONS.filter(f => !f.special).map(f => f.id);
  const out = START_FACTIONS.slice();
  WORLDS.forEach(w => { if (w.unlock && levelWon(bossOf(w))) out.push(w.unlock); });
  return FACTIONS.map(f => f.id).filter(id => out.includes(id));
}
function totalStars() { return Object.values(SAVE.lv).reduce((a, v) => a + (v.s || 0), 0); }

// ── 狀態 ──
const G = {
  mode: 'menu',        // menu | campaign | sandbox | endless
  phase: 'menu',       // menu | prep | battle | result
  level: null, wave: 1, budget: 0, mapId: 'grass',
  sel: null, team: 0, brush: 1, erase: false,
  undo: [], speed: 1, paused: false, camMode: 'free', follow: null,
  resultT: -1, ghosts: [], zoneMesh: [], lastPaint: null, faction: 'tribe',
};

// ── 圖示：用一個小型離屏渲染器把每個兵種拍成照片 ──
const Icons = (() => {
  let r = null, scene, cam;
  const cache = {};
  function setup() {
    const c = document.createElement('canvas'); c.width = c.height = 128;
    r = new THREE.WebGLRenderer({ canvas: c, antialias: true, alpha: true, preserveDrawingBuffer: true });
    scene = new THREE.Scene();
    scene.add(new THREE.HemisphereLight(0xffffff, 0x666655, 0.9));
    const l = new THREE.DirectionalLight(0xffffff, 0.7); l.position.set(3, 6, 5); scene.add(l);
    cam = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  }
  function get(def, team) {
    const key = def.id + team;
    if (cache[key]) return cache[key];
    if (!r) setup();
    const saveScene = W.scene, saveMap = W.map;
    W.scene = scene; W.map = null;
    const u = new Unit(def, team || 0, 0, 0, {});
    u.face = 0.6;
    u.snapPose(); u.render();
    W.scene = saveScene; W.map = saveMap;
    const h = u.height * (def.kind === 'mach' ? def.size : 1) * (def.kind === 'beast' ? 1.1 : 1);
    const dist = Math.max(2.2, h * 1.9 + (def.kind === 'mach' ? 3 : 0) + (def.kind === 'mount' ? 1.5 : 0));
    const cy = def.fly && def.kind === 'mach' ? def.fly + 2 : h * 0.5 + (def.fly || 0);
    cam.position.set(dist * 0.35, cy + dist * 0.25, dist);
    cam.lookAt(0, cy, 0);
    r.render(scene, cam);
    cache[key] = r.domElement.toDataURL();
    u.dispose();
    return cache[key];
  }
  return { get };
})();

// ── 鏡頭 ──
const Cam = {
  t: new V3(0, 0, -10), yaw: Math.PI, pitch: 0.55, dist: 60, vt: new V3(), keys: {},
  set(t, yaw, pitch, dist) { this.t.copy(t); this.yaw = yaw; this.pitch = pitch; this.dist = dist; },
  update(dt) {
    const k = this.keys, spd = (this.dist * 0.6 + 10) * dt;
    const fx = -Math.sin(this.yaw), fz = -Math.cos(this.yaw), rx = -fz, rz = fx;
    let mx = 0, mz = 0;
    if (k.KeyW || k.ArrowUp) { mx += fx; mz += fz; }
    if (k.KeyS || k.ArrowDown) { mx -= fx; mz -= fz; }
    if (k.KeyA || k.ArrowLeft) { mx -= rx; mz -= rz; }
    if (k.KeyD || k.ArrowRight) { mx += rx; mz += rz; }
    if (k.KeyQ) this.yaw += dt * 1.6;
    if (k.KeyE) this.yaw -= dt * 1.6;
    if (k.KeyR) this.dist = Math.max(4, this.dist - dt * 40);
    if (k.KeyF) this.dist = Math.min(150, this.dist + dt * 40);
    if ((mx || mz) && !G.possess) { this.t.x += mx * spd; this.t.z += mz * spd; if (G.camMode === 'follow') G.camMode = 'free'; }
    if (G.possess) {
      const u = G.possess;
      if (!u.alive) { setPossess(null); toast('你操控的單位倒下了'); }
      else { const c = u.chestPos(_a); this.t.lerp(c, Math.min(1, dt * 10)); this.dist += (Math.max(5, u.height * 2.6) - this.dist) * Math.min(1, dt * 3); }
    } else if (G.camMode === 'follow' && G.follow) {
      if (!G.follow.alive) { const n = nearestAlive(G.follow.pos, G.follow.team) || nearestAlive(G.follow.pos, 1 - G.follow.team); G.follow = n; }
      if (G.follow) { const c = G.follow.chestPos(_a); this.t.lerp(c, Math.min(1, dt * 5)); }
    } else if (G.camMode === 'cine' || G.phase === 'menu') {
      const c = armyCenter();
      if (c) this.t.lerp(c, Math.min(1, dt * 0.8));
      this.yaw += dt * 0.12;
    }
    this.t.x = Math.max(-110, Math.min(110, this.t.x)); this.t.z = Math.max(-100, Math.min(100, this.t.z));
    const gy = H(this.t.x, this.t.z);
    if (G.camMode !== 'follow') this.t.y += (Math.max(gy, -5) + 1 - this.t.y) * Math.min(1, dt * 4);
    const cp = Math.cos(this.pitch);
    const c = W.camera.position;
    c.set(this.t.x + Math.sin(this.yaw) * cp * this.dist, this.t.y + Math.sin(this.pitch) * this.dist, this.t.z + Math.cos(this.yaw) * cp * this.dist);
    const cg = H(c.x, c.z) + 1.2;
    if (c.y < cg) c.y = cg;
    if (B.shake > 0 && SAVE.set.shake) { const s = B.shake * 0.6; c.x += (Math.random() - 0.5) * s; c.y += (Math.random() - 0.5) * s; c.z += (Math.random() - 0.5) * s; }
    W.camera.lookAt(this.t);
  },
};
function armyCenter() {
  let x = 0, y = 0, z = 0, n = 0;
  for (const u of B.units) if (u.alive) { x += u.pos.x; y += u.pos.y; z += u.pos.z; n++; }
  return n ? _b.set(x / n, y / n, z / n) : null;
}
function nearestAlive(p, team) {
  let best = null, bd = 1e9;
  for (const u of B.alive[team] || []) { const d = u.pos.distanceToSquared(p); if (d < bd) { bd = d; best = u; } }
  return best;
}

// ── 部署區 ──
function zoneOf(team) {
  const z = G.level && G.level.zone;
  if (z) return team === 0 ? z : [z[0], z[1], -z[3], -z[2]];
  return team === 0 ? [-38, 38, -40, -6] : [-38, 38, 6, 40];
}
function inZone(team, x, z) {
  const r = zoneOf(team);
  if (x < r[0] || x > r[1] || z < r[2] || z > r[3]) return false;
  if (W.map.hole && W.map.hole(x, z)) return false;
  if (W.wall && Math.hypot(x, z) > W.wall - 2) return false;
  if (inLava(x, z)) return false;
  return true;
}
function buildZones() {
  G.zoneMesh.forEach(m => W.scene.remove(m)); G.zoneMesh = [];
  const teams = G.mode === 'sandbox' ? [0, 1] : [0];
  for (const t of teams) {
    const r = zoneOf(t), nx = 38, nz = 17;
    const geo = new THREE.PlaneGeometry(r[1] - r[0], r[3] - r[2], nx, nz);
    geo.rotateX(-Math.PI / 2);
    const p = geo.attributes.position, cx = (r[0] + r[1]) / 2, cz = (r[2] + r[3]) / 2;
    const col = new Float32Array(p.count * 3), tc = new THREE.Color(TEAM_COLORS[t]);
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i) + cx, z = p.getZ(i) + cz, ok = inZone(t, x, z);
      p.setXYZ(i, x, ok ? H(x, z) + 0.12 : -60, z);
      const gx = Math.abs(((x - r[0]) % 4) - 2) > 1.85 || Math.abs(((z - r[2]) % 4) - 2) > 1.85;
      const c = gx ? 1.25 : 1;
      col[i * 3] = tc.r * c; col[i * 3 + 1] = tc.g * c; col[i * 3 + 2] = tc.b * c;
    }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.22, depthWrite: false }));
    m.renderOrder = 2;
    W.scene.add(m); G.zoneMesh.push(m);
  }
}
function hideZones(v) { G.zoneMesh.forEach(m => m.visible = !v); }

// ── 戰場設置 ──
function setupField(mapId) {
  if (G.possess) setPossess(null);
  B.reset();
  if (W.mapId !== mapId) buildMap(mapId);
  G.mapId = mapId;
  G.undo = []; G.follow = null; G.camMode = 'free'; G.resultT = -1; G.speed = 1; G.paused = false;
}
function spawnArmy(list, team, opt) {
  for (const e of list) {
    const x = e.x, z = team === 1 ? e.z : -e.z;
    const o = e.f === undefined ? opt : Object.assign({}, opt, { face: team === 1 ? e.f : Math.PI - e.f });
    B.spawn(UNITS[e.u], team, x, z, o);
  }
}

function startLevel(level) {
  G.mode = 'campaign'; G.level = level; G.budget = level.b;
  setupField(level.map);
  spawnArmy(level.army, 1);
  spawnLevelExtras(level);
  enterPrep();
  const w = WORLDS[level.wi];
  $('lvTitle').textContent = `${w.name} ${level.li + 1}：${level.n}`;
  showTip((level.tip ? level.tip : (level.boss ? '首領關卡！' : '')) + `（敵軍總值 ${level.enemyCost}）`, level.rule);
}
// 關卡附帶的友軍（不能移除、不算預算）與護衛目標
function spawnLevelExtras(level) {
  const r = level.rule || {};
  const add = (id, x, z, opt) => { const u = B.spawn(UNITS[id], 0, x, z, opt); B.stats[0].spent -= u.def.cost; u.fixed = true; return u; };
  if (r.vip) { const u = add(r.vip.u, r.vip.x, r.vip.z, { vip: true }); if (u.def.struct) B.focus[0] = u; }
  for (const e of level.allies || []) add(e.u, e.x, e.z, e.f === undefined ? undefined : { face: e.f });
  // 攻城：敵方的主堡，打倒就獲勝
  if (r.target) { const u = B.spawn(UNITS[r.target.u], 1, r.target.x, r.target.z); u.objective = true; B.objective = u; B.focus[1] = u; }
}
// 開戰時啟動援軍、時間限制與堅守秒數
function armLevel(level) {
  const r = (level && level.rule) || {};
  B.reinf = ((level && level.reinf) || []).map(w => ({ t: w.t, msg: w.msg, army: w.army }));
  B.timeLimit = r.time || 0;
  B.survive = r.survive || 0;
  B.onEvent = (k, w) => { if (k === 'reinf' && G.phase === 'battle') { toast(w.msg || '敵軍援軍抵達！'); SFX.horn(); B.shake = Math.max(B.shake, 0.3); } };
}
function vipName(level) { const v = level && level.rule && level.rule.vip; return v ? UNITS[v.u].name : '國王'; }
function startEndless(n) {
  G.mode = 'endless'; G.wave = n;
  const wv = endlessWave(n, unlockedFactions());
  G.level = { id: 'endless', n: '第 ' + n + ' 波', b: wv.budget, army: wv.army };
  G.budget = wv.budget;
  const maps = ['grass', 'river', 'desert', 'fjord', 'bamboo', 'grave', 'storm', 'swamp', 'arena', 'sky', 'volcano', 'toy'];
  setupField(maps[(n - 1) % maps.length]);
  spawnArmy(wv.army, 1);
  enterPrep();
  $('lvTitle').textContent = `無盡挑戰・第 ${n} 波`;
  showTip(`敵軍：${wv.factions.map(f => factionById(f).name).join('、')}。最佳紀錄：第 ${SAVE.endless || 0} 波`);
}
function startSandbox(mapId) {
  G.mode = 'sandbox'; G.level = null; G.budget = Infinity;
  setupField(mapId || G.mapId || 'grass');
  enterPrep();
  $('lvTitle').textContent = '沙盒・' + MAPS[G.mapId].name;
  showTip('兩邊都可以自由放置。上方切換隊伍，右鍵移除單位。');
}

function enterPrep() {
  G.phase = 'prep';
  show('hud');
  document.body.classList.add('prep'); document.body.classList.remove('battle');
  $('mapSel').style.display = G.mode === 'sandbox' ? '' : 'none';
  $('teamSw').style.display = G.mode === 'sandbox' ? '' : 'none';
  $('sbTools').style.display = G.mode === 'sandbox' ? '' : 'none';
  G.team = 0;
  updateTeamBtn();
  buildZones();
  const facs = availableFactions();
  if (!facs.includes(G.faction)) G.faction = facs[0];
  renderShop();
  if (innerWidth < 820 && innerHeight > innerWidth) Cam.set(new V3(0, 0, -14), Math.PI, 0.9, 92);
  else Cam.set(new V3(0, 0, -8), Math.PI, 0.62, 62);
  for (const u of B.units) u.snapPose();
  updateHUD();
}
function availableFactions() {
  const r = G.level && G.level.rule;
  if (r && r.faction) return r.build ? [r.faction, 'fort'] : [r.faction];
  const u = unlockedFactions();
  if ((r && r.build) || G.mode === 'sandbox') return u.concat('fort');
  return u;
}

function startBattle() {
  if (G.phase !== 'prep') return;
  if (B.alive[0].filter(u => !u.fixed).length === 0 && G.mode !== 'sandbox') { toast('請先放置至少一個單位'); SFX.deny(); return; }
  if (B.alive[0].length === 0 || B.alive[1].length === 0) { toast('兩邊都需要有單位'); SFX.deny(); return; }
  SFX.init(); SFX.horn();
  clearGhosts();
  hideZones(true);
  G.phase = 'battle';
  B.running = true;
  armLevel(G.mode === 'campaign' || G.mode === 'daily' ? G.level : null);
  document.body.classList.remove('prep'); document.body.classList.add('battle');
  $('tip').classList.add('hidden');
  const c = armyCenter();
  if (c) { Cam.t.copy(c); Cam.dist = Math.min(Cam.dist, 48); }
  G.battleSnapshot = B.units.map(u => ({ u: u.def.id, t: u.team, x: u.pos.x, z: u.pos.z, f: u.face, fixed: u.fixed, vip: u.vip, obj: u.objective }));
  setSpeed(1);
}
function restartBattle() {
  // 回到部署畫面，保留雙方原本的布陣
  const snap = G.battleSnapshot;
  if (!snap) return;
  setupField(G.mapId);
  for (const s of snap) {
    const u = B.spawn(UNITS[s.u], s.t, s.x, s.z, { vip: s.vip, face: s.f });
    if (s.fixed) { u.fixed = true; B.stats[0].spent -= u.def.cost; }
    if (s.vip && u.def.struct) B.focus[0] = u;
    if (s.obj) { u.objective = true; B.objective = u; B.focus[1] = u; }
  }
  hide('result');
  enterPrep();
}

function endBattle(res) {
  G.phase = 'result';
  const win = res === 0;
  const st = B.stats;
  let stars = 0, extra = '';
  if (G.mode === 'campaign') {
    const L = G.level, spent = st[0].spent;
    if (win) { stars = 1; if (spent <= L.s2) stars = 2; if (spent <= L.s3) stars = 3; }
    const prev = SAVE.lv[L.id] || { s: 0, spent: Infinity };
    const wasWon = prev.s > 0;
    if (win) {
      SAVE.lv[L.id] = { s: Math.max(prev.s, stars), spent: Math.min(prev.spent || Infinity, spent) };
      writeSave();
      const w = WORLDS[L.wi];
      if (L === bossOf(w) && !wasWon) {
        if (w.unlock) extra = `解鎖新陣營：<b>${esc(factionById(w.unlock).name)}</b>！`;
        if (WORLDS[L.wi + 1]) extra += ` 新世界開放：<b>${esc(WORLDS[L.wi + 1].name)}</b>`;
      }
    }
  } else if (G.mode === 'daily') {
    const key = dailyKey();
    SAVE.daily = SAVE.daily || {};
    if (win) { const prev = SAVE.daily[key]; SAVE.daily[key] = { spent: Math.min(prev ? prev.spent : Infinity, st[0].spent) }; writeSave(); extra = `今日挑戰完成！花費 ${st[0].spent}，明天會有新的挑戰。`; }
    else extra = '再調整一下布陣試試看。';
  } else if (G.mode === 'endless') {
    if (win) { SAVE.endless = Math.max(SAVE.endless || 0, G.wave); writeSave(); extra = `撐過第 ${G.wave} 波！最佳紀錄：第 ${SAVE.endless} 波`; }
    else extra = `止步於第 ${G.wave} 波。最佳紀錄：第 ${SAVE.endless || 0} 波`;
  }
  if (G.mode === 'sandbox') { win ? SFX.win() : SFX.win(); }
  else win ? SFX.win() : SFX.lose();
  achOnBattleEnd({ mode: G.mode, win, level: G.level, spent: st[0].spent, stars, count: B.units.filter(u => u.team === 0 && !u.summoned && !u.fixed).length, total: st[0].startCount + st[1].startCount, ev: B.ev });
  // 最有價值單位
  let mvp = null;
  const mvpTeam = G.mode === 'sandbox' ? (res === 1 ? 1 : 0) : 0;
  for (const u of B.units) if (u.team === mvpTeam && !u.fixed) if (!mvp || u.kills * 100 + u.dmgDone > mvp.kills * 100 + mvp.dmgDone) mvp = u;
  const title = G.mode === 'sandbox' ? (res === 0 ? '藍軍勝利' : '紅軍勝利') : win ? (B.objective && !B.objective.alive ? '攻破' + B.objective.def.name + '！' : B.survive && B.alive[1].some(u => u.def.ai !== 'none') ? '守住了！' : '勝利！') : B.vipDead ? vipName(G.level) + '倒下了…' : B.timedOut ? '時間到！' : '戰敗';
  $('resTitle').textContent = title;
  $('resTitle').className = win || (G.mode === 'sandbox' && res === 0) ? 'win' : 'lose';
  $('resStars').innerHTML = G.mode === 'campaign' ? [0, 1, 2].map(i => `<span class="star ${i < stars ? 'on' : ''}" style="animation-delay:${0.3 + i * 0.25}s">★</span>`).join('') : '';
  if (G.mode === 'campaign') stars && [0, 1, 2].slice(0, stars).forEach(i => setTimeout(() => SFX.star(i), 300 + i * 250));
  const row = (k, a, b) => `<tr><th>${k}</th><td>${a}</td><td>${b}</td></tr>`;
  const surv = t => B.alive[t].filter(u => !u.summoned).length + ' / ' + st[t].startCount;
  $('resStats').innerHTML = `<table><tr><th></th><td class="b">藍軍</td><td class="r">紅軍</td></tr>` +
    row('投入金幣', st[0].spent, st[1].spent) + row('損失金幣', st[0].lost, st[1].lost) + row('擊殺數', st[0].kills, st[1].kills) +
    row('總傷害', Math.round(st[0].dmg), Math.round(st[1].dmg)) + row('倖存', surv(0), surv(1)) + `</table>` +
    (G.mode === 'campaign' ? `<p class="small">★★ 需花費 ≤ ${G.level.s2}，★★★ 需花費 ≤ ${G.level.s3}</p>` : '') +
    (mvp ? `<p class="mvp">最有價值：<b>${esc(TEAM_NAMES[mvp.team])}・${esc(mvp.def.name)}</b>　擊殺 ${mvp.kills}、傷害 ${Math.round(mvp.dmgDone)}</p>` : '') +
    (extra ? `<p class="extra">${extra}</p>` : '') + `<p class="small">戰鬥時間 ${Math.floor(B.time / 60)}:${String(Math.floor(B.time % 60)).padStart(2, '0')}</p>`;
  const next = $('resNext');
  next.style.display = 'none';
  if (G.mode === 'campaign' && win) {
    const L = G.level, w = WORLDS[L.wi];
    const nl = w.levels[L.li + 1] || (WORLDS[L.wi + 1] && WORLDS[L.wi + 1].levels[0]);
    if (nl) { next.style.display = ''; next.textContent = '下一關'; next.onclick = () => { hide('result'); startLevel(nl); }; }
  }
  if (G.mode === 'endless' && win) { next.style.display = ''; next.textContent = '下一波'; next.onclick = () => { hide('result'); startEndless(G.wave + 1); }; }
  $('resRetry').textContent = G.mode === 'endless' && !win ? '從第 1 波重來' : '重新部署';
  $('resRetry').onclick = () => { hide('result'); if (G.mode === 'endless' && !win) startEndless(1); else restartBattle(); };
  show('result');
}

// ── 商店／兵種卡 ──
function renderShop() {
  const facs = availableFactions();
  const rule = (G.level && G.level.rule) || {};
  $('facTabs').innerHTML = facs.map(f => { const F = factionById(f); return `<button class="ftab ${f === G.faction ? 'on' : ''}" data-f="${f}" style="--fc:${F.color}">${esc(F.name)}</button>`; }).join('');
  const units = factionUnits(G.faction);
  $('cards').innerHTML = units.map(u => {
    const bad = !unitAllowed(u, rule);
    return `<button class="card ${G.sel === u ? 'on' : ''} ${bad ? 'bad' : ''}" data-u="${u.id}" title="${esc(u.name)}">
      <img alt="" data-icon="${u.id}"><span class="nm">${esc(u.name)}</span><span class="cost">${u.cost}</span></button>`;
  }).join('');
  // 逐一產生圖示，避免一次卡住
  const imgs = [...document.querySelectorAll('#cards img[data-icon]')];
  let i = 0;
  const step = () => { if (i >= imgs.length) return; const im = imgs[i++]; if (im.isConnected) im.src = Icons.get(UNITS[im.dataset.icon], G.team); requestAnimationFrame(step); };
  step();
}
function unitAllowed(u, rule) {
  // 工事只有在允許建造的關卡（或沙盒）才能放
  if (u.f === 'fort') return G.mode === 'sandbox' || !!(rule && rule.build && rule.build.includes(u.id));
  if (!rule) return true;
  if (rule.noRanged && (u.ranged || u.kind === 'mach')) return false;
  if (rule.only && !rule.only.includes(u.kind)) return false;
  if (rule.maxCost && u.cost > rule.maxCost) return false;
  if (rule.faction && u.f !== rule.faction) return false;
  if (rule.ranged && !u.ranged) return false;
  if (rule.minCost && u.cost < rule.minCost) return false;
  if (rule.ban && rule.ban.includes(u.id)) return false;
  return true;
}
function selectUnit(u) {
  G.sel = G.sel === u ? null : u; G.erase = false;
  $('eraseBtn').classList.remove('on');
  renderShop();
  clearGhosts();
  showInfo(G.sel);
}
function showInfo(u) {
  const el = $('info');
  if (!u) { el.classList.add('hidden'); return; }
  el.classList.remove('hidden');
  const bar = (k, v, max, t) => `<div class="stat"><span>${k}</span><i><b style="width:${Math.min(100, v / max * 100)}%"></b></i><em>${t !== undefined ? t : Math.round(v)}</em></div>`;
  const dps = u.cone ? u.cone.dps : u.dps;
  el.innerHTML = `<div class="ihead"><img src="${Icons.get(u, G.team)}" alt=""><div><h3>${esc(u.name)}</h3><p class="fac" style="color:${factionById(u.f).color}">${esc(factionById(u.f).name)}・${u.cost} 金幣</p></div></div>
    <p class="desc">${esc(u.desc)}</p>
    ${bar('生命', u.hp, 4200)}${bar('每秒傷害', dps, 120, dps.toFixed(0))}${bar('射程', u.range, 60, u.range)}${bar('速度', u.spd, 11, u.spd)}${bar('擊退', u.kb, 34)}${bar('護甲', u.armor * 100, 50, Math.round(u.armor * 100) + '%')}
    <div class="traits">${unitTraits(u).map(t => `<span>${esc(t)}</span>`).join('')}</div>`;
}
function showTip(text, rule) {
  const el = $('tip');
  const rs = [];
  if (rule) {
    if (rule.max) rs.push(`最多 ${rule.max} 個單位`);
    if (rule.noRanged) rs.push('禁止遠程與器械');
    if (rule.only) rs.push('只能用騎兵與巨獸');
    if (rule.maxCost) rs.push(`單價上限 ${rule.maxCost}`);
    if (rule.vip) rs.push('保護' + UNITS[rule.vip.u].name);
    if (rule.faction) rs.push('只能用' + factionById(rule.faction).name);
    if (rule.ranged) rs.push('只能用遠程單位');
    if (rule.minCost) rs.push(`單價至少 ${rule.minCost}`);
    if (rule.ban) rs.push('禁用' + rule.ban.map(id => UNITS[id].name).join('、'));
    if (rule.perType) rs.push(`每種兵種最多 ${rule.perType} 個`);
    if (rule.survive) rs.push(`撐過 ${rule.survive} 秒就算勝利`);
    if (rule.time) rs.push(`${rule.time} 秒內消滅敵軍`);
    if (rule.reinf) rs.push(`敵軍會有 ${rule.reinf.length} 波援軍`);
    if (rule.allies) rs.push('有友軍助陣');
    if (rule.target) rs.push(`打倒敵方${UNITS[rule.target.u].name}就獲勝`);
    if (rule.build) rs.push('可以建造工事：' + rule.build.map(id => UNITS[id].name).join('、'));
  }
  if (!text && !rs.length) { el.classList.add('hidden'); return; }
  el.innerHTML = (rs.length ? `<b>規則：${esc(rs.join('、'))}</b><br>` : '') + esc(text || '');
  el.classList.remove('hidden');
}

// ── 放置 ──
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2();
function pickGround(cx, cy) {
  const rect = W.renderer.domElement.getBoundingClientRect();
  mouse.set((cx - rect.left) / rect.width * 2 - 1, -(cy - rect.top) / rect.height * 2 + 1);
  ray.setFromCamera(mouse, W.camera);
  const hit = ray.intersectObject(W.terrain, false)[0];
  return hit ? hit.point : null;
}
function pickUnit(cx, cy) {
  const rect = W.renderer.domElement.getBoundingClientRect();
  mouse.set((cx - rect.left) / rect.width * 2 - 1, -(cy - rect.top) / rect.height * 2 + 1);
  ray.setFromCamera(mouse, W.camera);
  let best = null, bd = 1e9;
  for (const u of B.units) {
    if (!u.alive) continue;
    const c = u.chestPos(_a);
    const d = ray.ray.distanceSqToPoint(c), lim = (u.r + 0.6) ** 2;
    if (d < lim) { const cd = c.distanceToSquared(W.camera.position); if (cd < bd) { bd = cd; best = u; } }
  }
  return best;
}
function brushPoints(p, def) {
  const sp = unitSpacing(def.id);
  const pts = [];
  const rx = -1; // 橫排沿 X 軸
  if (G.brush === 1) pts.push([p.x, p.z]);
  else if (G.brush === 5) for (let i = -2; i <= 2; i++) pts.push([p.x + i * sp, p.z]);
  else for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) pts.push([p.x + i * sp, p.z + j * sp]);
  return pts;
}
function canPlace(def, x, z, team, pending) {
  if (!inZone(team, x, z)) return false;
  const r = (def.kind === 'mach' ? 1.1 : def.kind === 'mount' ? 0.8 : def.kind === 'beast' ? 0.75 : 0.42) * def.size;
  for (const u of B.units) {
    if (!u.alive) continue;
    const rr = (u.r + r) * 0.85;
    if ((u.pos.x - x) ** 2 + (u.pos.z - z) ** 2 < rr * rr) return false;
  }
  if (pending) for (const q of pending) if ((q[0] - x) ** 2 + (q[1] - z) ** 2 < (r * 1.6) ** 2) return false;
  for (const c of W.colliders) if ((c.x - x) ** 2 + (c.z - z) ** 2 < (c.r + r * 0.8) ** 2) return false;
  return true;
}
function spentOf(team) { return B.units.filter(u => u.team === team && !u.fixed && !u.summoned).reduce((a, u) => a + u.def.cost, 0); }
function countOf(team) { return B.units.filter(u => u.team === team && !u.fixed && !u.summoned && !u.def.struct).length; }
function tryPlace(p, silent) {
  const def = G.sel;
  if (!def || !p) return 0;
  const rule = (G.level && G.level.rule) || {};
  const team = G.team;
  if (!unitAllowed(def, rule)) { if (!silent) { toast('本關規則不允許這個兵種'); SFX.deny(); } return 0; }
  const pts = brushPoints(p, def), placed = [], ok = [];
  for (const q of pts) if (canPlace(def, q[0], q[1], team, ok)) ok.push(q);
  for (const q of ok) {
    if (G.mode !== 'sandbox' && spentOf(0) + def.cost > G.budget) { if (!placed.length && !silent) { toast('預算不足'); SFX.deny(); } break; }
    if (rule.perType && B.units.filter(x => x.team === 0 && !x.fixed && x.def === def).length >= rule.perType) { if (!placed.length && !silent) { toast(`每種兵種最多 ${rule.perType} 個`); SFX.deny(); } break; }
    if (rule.max && countOf(0) >= rule.max) { if (!placed.length && !silent) { toast(`本關最多 ${rule.max} 個單位`); SFX.deny(); } break; }
    const u = B.spawn(def, team, q[0], q[1]);
    // 自己蓋的城牆會自動轉成「背對主堡」，排一排就是一道圍牆
    const keep = B.focus[team];
    if (def.struct && keep) u.face = Math.atan2(q[0] - keep.pos.x, q[1] - keep.pos.z);
    u.snapPose();
    placed.push(u);
    FX.emit(q[0], H(q[0], q[1]) + 0.1, q[1], 6, { color: '#ffffff', speed: 2, up: true, life: 0.4, size: 0.3 });
  }
  if (placed.length) { G.undo.push(placed); SFX.init(); SFX.place(); updateHUD(); }
  return placed.length;
}
function eraseAt(cx, cy) {
  const u = pickUnit(cx, cy);
  if (u && !u.fixed && (G.mode === 'sandbox' || u.team === 0)) {
    B.remove(u); SFX.remove(); updateHUD();
    G.undo.forEach(g => { const i = g.indexOf(u); if (i >= 0) g.splice(i, 1); });
    return true;
  }
  return false;
}
function undo() {
  const g = G.undo.pop();
  if (!g) return;
  g.forEach(u => { if (B.units.includes(u)) B.remove(u); });
  SFX.remove(); updateHUD();
}
function clearTeam(team) {
  for (const u of B.units.slice()) if (u.team === team && !u.fixed) B.remove(u);
  G.undo = []; updateHUD();
}
function clearGhosts() { G.ghosts.forEach(g => g.dispose()); G.ghosts = []; }
function updateGhosts(p) {
  if (G.phase !== 'prep' || !G.sel || G.erase || !p) { clearGhosts(); return; }
  const def = G.sel, pts = brushPoints(p, def);
  if (G.ghosts.length !== pts.length || (G.ghosts[0] && (G.ghosts[0].def !== def || G.ghosts[0].team !== G.team))) {
    clearGhosts();
    G.ghosts = pts.map(q => new Unit(def, G.team, q[0], q[1], { ghost: true }));
  }
  const ok = [];
  pts.forEach((q, i) => {
    const g = G.ghosts[i];
    const good = canPlace(def, q[0], q[1], G.team, ok);
    if (good) ok.push(q);
    g.pos.set(q[0], H(q[0], q[1]) + (def.fly || 0), q[1]);
    g.face = G.team === 0 ? 0 : Math.PI;
    g.setMaterial(good ? W.matGhost : W.matGhostBad);
    g.snapPose();
  });
}

// ── 輸入 ──
const ptr = { down: false, btn: 0, x: 0, y: 0, sx: 0, sy: 0, moved: false, touches: new Map(), pinch: 0 };
function initInput() {
  const cv = W.renderer.domElement;
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('pointerdown', e => {
    SFX.init();
    cv.setPointerCapture(e.pointerId);
    ptr.touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
    ptr.down = true; ptr.btn = e.button; ptr.x = ptr.sx = e.clientX; ptr.y = ptr.sy = e.clientY; ptr.moved = false;
    ptr.shift = e.shiftKey;
    if (ptr.touches.size === 2) { const [a, b] = [...ptr.touches.values()]; ptr.pinch = Math.hypot(a.x - b.x, a.y - b.y); ptr.mid = [(a.x + b.x) / 2, (a.y + b.y) / 2]; }
    if (G.phase === 'prep' && e.button === 0 && !e.shiftKey && ptr.touches.size === 1) {
      if (G.erase) eraseAt(e.clientX, e.clientY);
      else if (G.sel) { const p = pickGround(e.clientX, e.clientY); if (tryPlace(p)) G.lastPaint = p.clone(); else G.lastPaint = p ? p.clone() : null; }
    }
    if (G.phase === 'prep' && e.button === 2) eraseAt(e.clientX, e.clientY);
  });
  cv.addEventListener('pointermove', e => {
    const t = ptr.touches.get(e.pointerId);
    if (t) { t.x = e.clientX; t.y = e.clientY; }
    const dx = e.clientX - ptr.x, dy = e.clientY - ptr.y;
    ptr.x = e.clientX; ptr.y = e.clientY;
    if (Math.abs(e.clientX - ptr.sx) + Math.abs(e.clientY - ptr.sy) > 6) ptr.moved = true;
    if (ptr.touches.size === 2) {
      const [a, b] = [...ptr.touches.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y), mid = [(a.x + b.x) / 2, (a.y + b.y) / 2];
      if (ptr.pinch) Cam.dist = Math.max(4, Math.min(150, Cam.dist * ptr.pinch / d));
      panBy(mid[0] - ptr.mid[0], mid[1] - ptr.mid[1]);
      ptr.pinch = d; ptr.mid = mid;
      return;
    }
    const placing = G.phase === 'prep' && (G.sel || G.erase) && ptr.btn === 0 && !ptr.shift;
    if (ptr.down && !placing) {
      if (ptr.btn === 1 || (ptr.btn === 0 && ptr.shift)) panBy(dx, dy);
      else { Cam.yaw -= dx * 0.006; Cam.pitch = Math.max(0.08, Math.min(1.45, Cam.pitch + dy * 0.005)); if (G.camMode === 'cine') G.camMode = 'free'; }
    }
    if (G.phase === 'prep') {
      const p = pickGround(e.clientX, e.clientY);
      updateGhosts(p);
      if (ptr.down && placing && p) {
        if (G.erase) eraseAt(e.clientX, e.clientY);
        else if (!G.lastPaint || G.lastPaint.distanceTo(p) > unitSpacing(G.sel.id) * (G.brush === 1 ? 1 : G.brush === 5 ? 1 : 3)) { if (tryPlace(p, true)) G.lastPaint = p.clone(); }
      }
    }
  });
  const up = e => {
    ptr.touches.delete(e.pointerId);
    if (ptr.touches.size < 2) ptr.pinch = 0;
    if (!ptr.touches.size) ptr.down = false;
    if (G.possess && e.button === 0 && !ptr.moved) { G.wantAttack = true; G.lastPaint = null; return; }
    if (G.phase === 'battle' && !ptr.moved && e.button === 0) {
      const u = pickUnit(e.clientX, e.clientY);
      if (u) { G.follow = u; G.camMode = 'follow'; Cam.dist = Math.max(8, u.height * 4); updateCamBtns(); }
    }
    G.lastPaint = null;
  };
  cv.addEventListener('pointerup', up);
  cv.addEventListener('pointercancel', up);
  cv.addEventListener('pointerleave', () => { if (G.phase === 'prep' && !ptr.down) clearGhosts(); });
  cv.addEventListener('wheel', e => { e.preventDefault(); Cam.dist = Math.max(4, Math.min(150, Cam.dist * Math.exp(e.deltaY * 0.001))); }, { passive: false });
  addEventListener('keydown', e => {
    if (['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return;
    Cam.keys[e.code] = true;
    if (e.code === 'Space') { e.preventDefault(); if (G.possess) G.wantAttack = true; else if (G.phase === 'prep') startBattle(); else if (G.phase === 'battle') togglePause(); }
    if (e.code === 'KeyG' && G.phase === 'battle') togglePossess();
    if (e.code === 'Escape' && G.possess) setPossess(null);
    if (e.code === 'KeyT' && G.phase === 'battle') setSpeed(G.speed === 0.25 ? 1 : 0.25);
    if (e.code === 'KeyZ' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); undo(); }
    if (e.code === 'KeyH') { SAVE.set.hp = !SAVE.set.hp; writeSave(); }
    if (e.code === 'KeyC' && G.phase === 'battle') cycleCam();
    if (e.code === 'Escape') {
      const open = ['share', 'achs', 'slots', 'help', 'settings', 'codex', 'campaign'].find(id => !$(id).classList.contains('hidden'));
      if (open) { const btn = document.querySelector(`[data-close="${open}"]`); if (btn) btn.click(); }
      else if (G.sel) selectUnit(null);
    }
    if (e.code === 'Digit1') setBrush(1); if (e.code === 'Digit2') setBrush(5); if (e.code === 'Digit3') setBrush(9);
    if (e.code === 'Tab' && G.mode === 'sandbox' && G.phase === 'prep') { e.preventDefault(); toggleTeam(); }
  });
  addEventListener('keyup', e => { Cam.keys[e.code] = false; });
  addEventListener('blur', () => { Cam.keys = {}; });
}
function panBy(dx, dy) {
  const k = Cam.dist * 0.0018, c = Math.cos(Cam.yaw), sn = Math.sin(Cam.yaw);
  Cam.t.x += (-c * dx - sn * dy) * k;
  Cam.t.z += (sn * dx - c * dy) * k;
  if (G.camMode === 'follow') G.camMode = 'free';
}

// ── 介面工具 ──
function show(id) { $(id).classList.remove('hidden'); }
function hide(id) { $(id).classList.add('hidden'); }
let toastT = 0;
function toast(t) { const el = $('toast'); el.textContent = t; el.classList.add('on'); toastT = 2; }
function setSpeed(s) {
  G.speed = s; G.paused = s === 0;
  document.querySelectorAll('[data-speed]').forEach(b => b.classList.toggle('on', +b.dataset.speed === s));
}
function togglePause() { if (G.paused) setSpeed(G.prevSpeed || 1); else { G.prevSpeed = G.speed; setSpeed(0); } }
function setPossess(u) {
  if (u && u.def.struct) { toast('建築不能附身'); return; }
  if (G.possess) G.possess.possessed = false;
  G.possess = u;
  if (u) { u.possessed = true; G.follow = u; G.camMode = 'follow'; Cam.pitch = 0.3; Cam.yaw = u.face + Math.PI; toast('附身控制：WASD 移動、左鍵／空白鍵攻擊、拖曳轉向、G 或 Esc 離開'); }
  $('possBtn').classList.toggle('on', !!u);
  updateCamBtns();
}
function togglePossess() {
  if (G.possess) return setPossess(null);
  let u = G.follow && G.follow.alive ? G.follow : null;
  if (!u || (G.mode !== 'sandbox' && u.team !== 0)) u = nearestAlive(Cam.t, 0);
  if (u) setPossess(u);
}
function cycleCam() {
  if (G.possess) setPossess(null); G.camMode = G.camMode === 'free' ? 'cine' : G.camMode === 'cine' ? 'follow' : 'free'; if (G.camMode === 'follow' && !G.follow) { G.follow = B.alive[0][0] || B.alive[1][0]; } updateCamBtns(); }
function updateCamBtns() { $('camBtn').textContent = { free: '鏡頭：自由', cine: '鏡頭：電影', follow: '鏡頭：跟隨' }[G.camMode]; }
function setBrush(n) { G.brush = n; document.querySelectorAll('[data-brush]').forEach(b => b.classList.toggle('on', +b.dataset.brush === n)); clearGhosts(); }
function toggleTeam() { G.team = 1 - G.team; updateTeamBtn(); renderShop(); clearGhosts(); if (G.sel) showInfo(G.sel); }
function updateTeamBtn() { const b = $('teamSw'); b.textContent = '放置：' + TEAM_NAMES[G.team]; b.style.background = TEAM_COLORS[G.team]; }

function updateHUD() {
  const s0 = spentOf(0), s1 = spentOf(1);
  if (G.mode === 'sandbox') $('budget').innerHTML = `<span class="b">${s0}</span> 對 <span class="r">${s1}</span>`;
  else $('budget').innerHTML = `<b>${s0}</b> / ${G.budget}`;
  const pct = G.mode === 'sandbox' ? 0 : Math.min(100, s0 / G.budget * 100);
  $('budgetBar').style.width = pct + '%';
  $('budgetBar').style.background = pct > 85 ? '#e0453d' : pct > 65 ? '#ffb000' : '#3dbb6a';
  const rule = G.level && G.level.rule;
  $('unitCount').textContent = `${countOf(0)}${rule && rule.max ? ' / ' + rule.max : ''} 個單位`;
  if (G.mode === 'campaign' && G.level) {
    const L = G.level;
    $('starHint').textContent = s0 <= L.s3 ? '★★★' : s0 <= L.s2 ? '★★☆' : '★☆☆';
    $('starHint').title = `★★ ≤ ${L.s2}、★★★ ≤ ${L.s3}`;
  } else $('starHint').textContent = '';
}
function updateBattleHUD() {
  const a = B.alive[0].length, b = B.alive[1].length, t = a + b || 1;
  $('cntA').textContent = a; $('cntB').textContent = b;
  $('cntBarA').style.width = (a / t * 100) + '%';
  const mmss = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
  const lim = B.survive || B.timeLimit;
  $('timer').textContent = lim ? (B.survive ? '堅守 ' : '剩 ') + mmss(Math.max(0, lim - B.time)) : mmss(B.time);
  $('timer').classList.toggle('warn', !!B.timeLimit && B.timeLimit - B.time < 10);
}

// ── 主選單、戰役選單、圖鑑、設定 ──
function showMenu() {
  G.mode = 'menu'; G.phase = 'menu';
  ['hud', 'campaign', 'codex', 'settings', 'help', 'result', 'slots', 'achs', 'share'].forEach(hide);
  show('menu');
  document.body.classList.remove('prep', 'battle');
  clearGhosts();
  G.zoneMesh.forEach(m => W.scene.remove(m)); G.zoneMesh = [];
  demoBattle();
  $('menuStars').textContent = `★ ${totalStars()} / ${TOTAL_STARS}`;
}
let demoSeed = 1;
function demoBattle() {
  const maps = ['grass', 'desert', 'bamboo', 'fjord', 'grave', 'toy', 'arena', 'sky'];
  const m = maps[demoSeed % maps.length];
  G.level = null;
  setupField(m);
  spawnArmy(randomArmy(5000, 1, demoSeed * 13), 0);
  spawnArmy(randomArmy(5000, 1, demoSeed * 29 + 7), 1);
  B.running = true;
  Cam.set(new V3(0, 0, 0), demoSeed * 1.3, 0.38, 46);
  demoSeed++;
}

const RULE_TAGS = { max: '限人數', noRanged: '禁遠程', only: '限騎兵', maxCost: '限單價', vip: '護衛', faction: '限陣營', ranged: '限遠程', minCost: '精兵', ban: '禁用', perType: '每種限量', survive: '堅守', time: '限時', reinf: '援軍', allies: '友軍', target: '攻城', build: '築城' };
let campWorld = 0;
function showCampaign() {
  hide('menu'); show('campaign');
  // 自動跳到最新開放的世界
  if (!SAVE.set.cheat) { campWorld = 0; WORLDS.forEach((w, i) => { if (worldUnlocked(i)) campWorld = i; }); }
  renderCampaign();
}
function renderCampaign() {
  $('worldList').innerHTML = WORLDS.map((w, i) => {
    const ok = worldUnlocked(i), st = w.levels.reduce((a, l) => a + ((SAVE.lv[l.id] && SAVE.lv[l.id].s) || 0), 0);
    const fac = w.foe ? factionById(w.foe) : null;
    return `<button class="world ${i === campWorld ? 'on' : ''} ${ok ? '' : 'lock'}" data-w="${i}" style="--fc:${fac ? fac.color : '#c8a050'}">
      <span class="wn">${i + 1}. ${esc(w.name)}</span><span class="ws">${ok ? '★ ' + st + '/' + w.levels.length * 3 : '未開放'}</span></button>`;
  }).join('');
  const w = WORLDS[campWorld], ok = worldUnlocked(campWorld);
  const m = MAPS[w.map];
  $('worldInfo').innerHTML = `<h2>${esc(w.name)}</h2><p>地圖：${esc(m.name)}　${esc(m.desc)}</p>` +
    (w.foe ? `<p>敵方陣營：<b style="color:${factionById(w.foe).color}">${esc(factionById(w.foe).name)}</b>${w.unlock ? `　通關獎勵：解鎖 <b>${esc(factionById(w.unlock).name)}</b>` : ''}</p>` : '<p>混合陣營的特別挑戰。</p>');
  $('levelGrid').innerHTML = w.levels.map((l, i) => {
    const lok = levelUnlocked(campWorld, i), s = (SAVE.lv[l.id] && SAVE.lv[l.id].s) || 0;
    const rs = l.rule ? Object.keys(l.rule).map(k => RULE_TAGS[k]).filter(Boolean).join(' ') : '';
    return `<button class="lvl ${lok ? '' : 'lock'} ${l.boss ? 'boss' : ''}" data-l="${i}" ${lok ? '' : 'disabled'}>
      <span class="ln">${i + 1}</span><span class="lt">${esc(l.n)}</span>
      <span class="lb">預算 ${l.b}・★★★ ≤ ${l.s3}${rs ? '・' + esc(rs) : ''}</span>
      <span class="ls">${[0, 1, 2].map(k => `<i class="${k < s ? 'on' : ''}">★</i>`).join('')}</span>
      ${l.boss ? '<span class="tag">首領</span>' : ''}${MAPS[l.map] !== MAPS[w.map] ? `<span class="tag m">${esc(MAPS[l.map].name)}</span>` : ''}</button>`;
  }).join('');
  if (!ok) $('levelGrid').innerHTML = `<p class="lockmsg">先打倒「${esc(WORLDS[campWorld - 1].name)}」的首領才能進入這個世界。</p>`;
}

let codexFac = 'tribe';
function showCodex() {
  hide('menu'); show('codex');
  renderCodex();
}
function renderCodex() {
  const un = unlockedFactions();
  $('codexTabs').innerHTML = FACTIONS.map(f => `<button class="ftab ${f.id === codexFac ? 'on' : ''}" data-cf="${f.id}" style="--fc:${f.color}">${esc(f.name)}${un.includes(f.id) || f.special ? '' : ' 🔒'}</button>`).join('');
  const F = factionById(codexFac);
  const us = UNIT_LIST.filter(u => u.f === codexFac);
  $('codexBody').innerHTML = `<p class="fdesc">${esc(F.desc)}${un.includes(codexFac) ? '' : '<br><b>尚未解鎖：在戰役中擊敗對應世界的首領來解鎖。</b>'}</p>` + us.map(u => `
    <div class="centry"><img data-icon="${u.id}" alt=""><div><h4>${esc(u.name)} <small>${u.hidden ? '召喚限定' : u.cost + ' 金幣'}</small></h4><p>${esc(u.desc)}</p>
      <p class="nums">生命 ${u.hp}・${u.cone ? '每秒 ' + u.cone.dps : '傷害 ' + u.dmg + (u.multi > 1 ? '×' + u.multi : '')}・攻速 ${u.rate}s・射程 ${u.range}・速度 ${u.spd}${u.armor ? '・護甲 ' + Math.round(u.armor * 100) + '%' : ''}</p>
      <div class="traits">${unitTraits(u).map(t => `<span>${esc(t)}</span>`).join('')}</div></div></div>`).join('');
  const imgs = [...document.querySelectorAll('#codexBody img[data-icon]')];
  let i = 0;
  const step = () => { if (i >= imgs.length) return; const im = imgs[i++]; im.src = Icons.get(UNITS[im.dataset.icon], 0); requestAnimationFrame(step); };
  step();
}

function showSettings() {
  show('settings');
  const s = SAVE.set;
  $('setShadow').checked = s.shadow; $('setHp').checked = s.hp; $('setNum').checked = s.num; $('setShake').checked = s.shake;
  $('setVol').value = s.vol; $('setQuality').value = String(s.quality); $('setCheat').checked = s.cheat;
}
function applySettings() {
  const s = SAVE.set;
  setShadows(s.shadow);
  SFX.setVolume(s.vol); SFX.enabled = s.vol > 0;
  W.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2) * (s.quality === 0 ? 0.6 : s.quality === 2 ? 1 : 0.85));
  resize();
}

// 沙盒存讀檔
function showSlots(mode) {
  show('slots');
  $('slotTitle').textContent = mode === 'save' ? '儲存布陣' : '讀取布陣';
  const slots = SAVE.slots || [];
  $('slotList').innerHTML = [0, 1, 2, 3, 4, 5].map(i => {
    const s = slots[i];
    return `<button class="slot" data-slot="${i}" data-mode="${mode}">${s ? `<b>欄位 ${i + 1}</b>・${esc(MAPS[s.map].name)}・${s.units.length} 個單位<br><small>${esc(s.date)}</small>` : `<b>欄位 ${i + 1}</b>・空`}</button>`;
  }).join('');
}
function slotAction(i, mode) {
  SAVE.slots = SAVE.slots || [];
  if (mode === 'save') {
    const d = new Date();
    SAVE.slots[i] = { map: G.mapId, date: `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()} ${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`, units: B.units.filter(u => u.alive).map(u => [u.def.id, u.team, +u.pos.x.toFixed(2), +u.pos.z.toFixed(2)]) };
    writeSave(); toast('已儲存到欄位 ' + (i + 1));
  } else {
    const s = SAVE.slots[i];
    if (!s) { SFX.deny(); return; }
    startSandbox(s.map);
    for (const [id, t, x, z] of s.units) if (UNITS[id]) B.spawn(UNITS[id], t, x, z).snapPose();
    $('mapSel').value = s.map;
    updateHUD(); toast('已讀取欄位 ' + (i + 1));
  }
  hide('slots');
}

// ── 覆蓋層：血條與傷害數字 ──
let ov, octx;
const _p = new V3();
function drawOverlay(dt) {
  const w = ov.width, h = ov.height, dpr = ov._dpr;
  octx.clearRect(0, 0, w, h);
  if (G.phase === 'menu') return;
  const cam = W.camera;
  if (SAVE.set.hp && G.phase !== 'menu') {
    for (const u of B.units) {
      if (!u.alive || u.ghost) continue;
      const show = u.hp < u.maxHp || u === G.follow || u.vip;
      if (!show) continue;
      _p.copy(u.pos); _p.y += u.height * (u.def.kind === 'mach' ? u.s : 1) + 0.4;
      if (u.def.mach === 'balloon') _p.y += 5;
      _p.project(cam);
      if (_p.z > 1) continue;
      const x = (_p.x + 1) / 2 * w, y = (1 - _p.y) / 2 * h;
      const bw = Math.max(18, Math.min(70, 40 * Math.sqrt(u.maxHp / 200))) * dpr * Math.min(1.2, 40 / Cam.dist + 0.4), bh = 4 * dpr;
      octx.fillStyle = 'rgba(0,0,0,0.55)'; octx.fillRect(x - bw / 2 - 1, y - 1, bw + 2, bh + 2);
      octx.fillStyle = u.team === 0 ? '#5d9bff' : '#ff6a5a';
      octx.fillRect(x - bw / 2, y, bw * Math.max(0, u.hp / u.maxHp), bh);
      if (u.vip) { octx.fillStyle = '#ffd23f'; octx.font = `bold ${14 * dpr}px sans-serif`; octx.textAlign = 'center'; octx.fillText('♛', x, y - 4 * dpr); }
    }
  }
  // 部署時標出敵軍援軍會從哪裡出現
  if (G.phase === 'prep' && G.mode === 'campaign' && G.level && G.level.reinf.length) {
    G.level.reinf.forEach(r => {
      let cx = 0, cz = 0; for (const e of r.army) { cx += e.x; cz += e.z; } cx /= r.army.length; cz /= r.army.length;
      _p.set(cx, H(cx, cz) + 1.5, cz); _p.project(cam);
      if (_p.z > 1) return;
      const x = (_p.x + 1) / 2 * w, y = (1 - _p.y) / 2 * h, t = `⚑ 援軍 ${r.t} 秒・${r.army.length} 人`;
      octx.font = `bold ${13 * dpr}px sans-serif`; octx.textAlign = 'center';
      const tw = octx.measureText(t).width + 14 * dpr;
      octx.fillStyle = 'rgba(224,69,61,0.92)'; octx.fillRect(x - tw / 2, y - 12 * dpr, tw, 22 * dpr);
      octx.fillStyle = '#fff'; octx.fillText(t, x, y + 4 * dpr);
    });
  }
  if (G.follow && G.follow.alive && G.camMode === 'follow') {
    const u = G.follow;
    _p.copy(u.pos); _p.y += u.height + 1.2; _p.project(cam);
    if (_p.z < 1) { const x = (_p.x + 1) / 2 * w, y = (1 - _p.y) / 2 * h; octx.fillStyle = '#fff'; octx.strokeStyle = '#20232a'; octx.lineWidth = 3 * dpr; octx.font = `900 ${13 * dpr}px "Noto Sans TC",sans-serif`; octx.textAlign = 'center'; const t = `${u.def.name}・擊殺 ${u.kills}`; octx.strokeText(t, x, y - 8 * dpr); octx.fillText(t, x, y - 8 * dpr); }
  }
  for (let i = B.floaters.length - 1; i >= 0; i--) {
    const f = B.floaters[i];
    f.t += dt; f.y += dt * 1.5;
    if (f.t > 0.9) { B.floaters.splice(i, 1); continue; }
    if (!SAVE.set.num) continue;
    _p.set(f.x, f.y, f.z).project(cam);
    if (_p.z > 1) continue;
    const x = (_p.x + 1) / 2 * w, y = (1 - _p.y) / 2 * h;
    octx.globalAlpha = 1 - (f.t / 0.9) ** 2;
    octx.font = `900 ${(f.big ? 20 : 13) * dpr}px "Noto Sans TC",sans-serif`;
    octx.textAlign = 'center'; octx.lineWidth = 3 * dpr; octx.strokeStyle = 'rgba(20,20,30,0.8)';
    octx.strokeText(f.text, x, y); octx.fillStyle = f.color; octx.fillText(f.text, x, y);
    octx.globalAlpha = 1;
  }
}

// ── 主迴圈 ──
let last = performance.now(), acc = 0, fpsT = 0, frames = 0;
function loop(now) {
  requestAnimationFrame(loop);
  let dt = Math.min(0.1, (now - last) / 1000); last = now;
  frames++; fpsT += dt; if (fpsT > 1) { $('fps').textContent = frames + ' fps'; frames = 0; fpsT = 0; }
  if (toastT > 0) { toastT -= dt; if (toastT <= 0) $('toast').classList.remove('on'); }
  const STEP = 1 / 60;
  if (G.phase === 'battle' || G.phase === 'result' || G.phase === 'menu') {
    const sp = G.phase === 'result' ? 0.5 : G.phase === 'menu' ? 1 : (G.paused ? 0 : G.speed);
    acc += dt * sp;
    let n = 0;
    while (acc >= STEP && n < 8) { B.step(STEP); acc -= STEP; n++; }
    if (n >= 8) acc = 0;
    if (G.phase === 'battle') {
      updateBattleHUD();
      const r = B.result();
      if (r !== -1) { if (G.resultT < 0) G.resultT = 2.2; }
      if (G.resultT > 0) { G.resultT -= dt; if (G.resultT <= 0) endBattle(B.result() === -1 ? r : B.result()); }
    }
    if (G.phase === 'menu') {
      if (B.result() !== -1) { G.menuEnd = (G.menuEnd || 0) + dt; if (G.menuEnd > 4) { G.menuEnd = 0; demoBattle(); } }
    }
  } else if (G.phase === 'prep') {
    for (const u of B.units) { u.moving = 0; u.ph += dt * 0.5; u.animate(dt); }
  }
  FX.update(G.paused && G.phase === 'battle' ? 0 : dt * (G.phase === 'battle' ? Math.max(0.25, G.speed) : 1));
  B.render(dt);
  for (const g of G.ghosts) g.render();
  if (B.flashSky > 0) { B.flashSky -= dt; W.scene.background.set(B.flashSky > 0 ? '#e8f0ff' : W.map.sky); }
  Cam.update(dt);
  W.renderer.render(W.scene, W.camera);
  drawOverlay(dt);
}
function resize() {
  const w = innerWidth, h = innerHeight;
  W.renderer.setSize(w, h, false);
  W.camera.aspect = w / h; W.camera.updateProjectionMatrix();
  const dpr = Math.min(2, devicePixelRatio || 1);
  ov.width = w * dpr; ov.height = h * dpr; ov._dpr = dpr;
}

// ── 綁定介面事件 ──
function bindUI() {
  bindExtras();
  const on = (id, fn) => $(id).addEventListener('click', e => { SFX.init(); SFX.click(); fn(e); });
  on('btnCampaign', showCampaign);
  on('btnSandbox', () => { hide('menu'); startSandbox('grass'); $('mapSel').value = 'grass'; });
  on('btnEndless', () => { hide('menu'); startEndless(1); });
  on('btnCodex', showCodex);
  on('btnSettings', showSettings);
  on('btnHelp', () => show('help'));
  document.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', () => { SFX.click(); hide(b.dataset.close); if (b.dataset.close === 'campaign' || b.dataset.close === 'codex') show('menu'); }));
  $('worldList').addEventListener('click', e => { const b = e.target.closest('[data-w]'); if (b) { SFX.click(); campWorld = +b.dataset.w; renderCampaign(); } });
  $('levelGrid').addEventListener('click', e => { const b = e.target.closest('[data-l]'); if (b && !b.disabled) { SFX.init(); SFX.click(); hide('campaign'); startLevel(WORLDS[campWorld].levels[+b.dataset.l]); } });
  $('codexTabs').addEventListener('click', e => { const b = e.target.closest('[data-cf]'); if (b) { SFX.click(); codexFac = b.dataset.cf; renderCodex(); } });
  $('facTabs').addEventListener('click', e => { const b = e.target.closest('[data-f]'); if (b) { SFX.click(); G.faction = b.dataset.f; renderShop(); } });
  $('cards').addEventListener('click', e => { const b = e.target.closest('[data-u]'); if (b) { SFX.init(); SFX.click(); selectUnit(UNITS[b.dataset.u]); } });
  on('startBtn', startBattle);
  $('tip').addEventListener('click', () => hide('tip'));
  on('undoBtn', undo);
  on('clearBtn', () => { clearTeam(G.mode === 'sandbox' ? G.team : 0); });
  on('eraseBtn', () => { G.erase = !G.erase; $('eraseBtn').classList.toggle('on', G.erase); if (G.erase) { G.sel = null; renderShop(); showInfo(null); clearGhosts(); } });
  document.querySelectorAll('[data-brush]').forEach(b => b.addEventListener('click', () => { SFX.click(); setBrush(+b.dataset.brush); }));
  document.querySelectorAll('[data-speed]').forEach(b => b.addEventListener('click', () => { SFX.click(); setSpeed(+b.dataset.speed); }));
  on('teamSw', toggleTeam);
  on('randBtn', () => { clearTeam(G.team); const army = randomArmy(4000 + Math.random() * 6000, 1, Math.floor(Math.random() * 1e6), unlockedFactions()); for (const e of army) { const z = G.team === 0 ? -e.z : e.z; if (inZone(G.team, e.x, z)) B.spawn(UNITS[e.u], G.team, e.x, z).snapPose(); } updateHUD(); });
  on('saveBtn', () => showSlots('save'));
  on('loadBtn', () => showSlots('load'));
  $('slotList').addEventListener('click', e => { const b = e.target.closest('[data-slot]'); if (b) slotAction(+b.dataset.slot, b.dataset.mode); });
  $('mapSel').innerHTML = MAP_IDS.map(id => `<option value="${id}">${esc(MAPS[id].name)}</option>`).join('');
  $('mapSel').addEventListener('change', e => {
    const keep = B.units.filter(u => u.alive).map(u => [u.def.id, u.team, u.pos.x, u.pos.z]);
    startSandbox(e.target.value);
    for (const [id, t, x, z] of keep) if (inZone(t, x, z)) B.spawn(UNITS[id], t, x, z).snapPose();
    updateHUD();
  });
  on('camBtn', cycleCam);
  on('possBtn', togglePossess);
  on('hpBtn', () => { SAVE.set.hp = !SAVE.set.hp; writeSave(); });
  on('retryBtn', restartBattle);
  on('quitBtn', () => { if (G.mode === 'campaign') { showMenu(); hide('menu'); showCampaign(); } else showMenu(); });
  on('backBtn', () => { if (G.mode === 'campaign') { showMenu(); hide('menu'); showCampaign(); } else showMenu(); });
  on('resMenu', () => { hide('result'); if (G.mode === 'campaign') { showMenu(); hide('menu'); showCampaign(); } else showMenu(); });
  on('resView', () => { hide('result'); G.phase = 'battle'; G.resultT = 1e9; setSpeed(1); $('viewBack').classList.remove('hidden'); });
  on('viewBack', () => { $('viewBack').classList.add('hidden'); G.resultT = -1; endBattle(B.result()); });
  // 設定
  const st = () => {
    const s = SAVE.set;
    s.shadow = $('setShadow').checked; s.hp = $('setHp').checked; s.num = $('setNum').checked; s.shake = $('setShake').checked;
    s.vol = +$('setVol').value; s.quality = +$('setQuality').value;
    const cheat = $('setCheat').checked; if (cheat !== s.cheat) { s.cheat = cheat; if (G.phase === 'prep') renderShop(); }
    writeSave(); applySettings();
  };
  ['setShadow', 'setHp', 'setNum', 'setShake', 'setVol', 'setQuality', 'setCheat'].forEach(id => $(id).addEventListener('change', st));
  $('setVol').addEventListener('input', st);
  let resetArm = 0;
  on('resetBtn', () => {
    if (Date.now() - resetArm > 3000) { resetArm = Date.now(); $('resetBtn').textContent = '再按一次確認清除'; return; }
    SAVE.lv = {}; SAVE.endless = 0; writeSave(); $('resetBtn').textContent = '已清除進度'; $('menuStars').textContent = `★ 0 / ${WORLDS.length * 18}`;
  });
}

function boot(hotData) {
  loadSave(hotData && hotData.save);
  const cv = $('gl');
  initWorld(cv);
  ov = $('ov'); octx = ov.getContext('2d');
  W.matDead = new THREE.MeshLambertMaterial({ vertexColors: true, color: 0x6a6a6a });
  W.matGlow = new THREE.MeshBasicMaterial({ vertexColors: true });
  addEventListener('resize', resize);
  resize();
  applySettings();
  bindUI();
  initInput();
  showMenu();
  $('loading').classList.add('hidden');
  requestAnimationFrame(loop);
  window.claude?.hot?.snapshot?.(() => ({ save: SAVE }));
}
if (window.claude?.hot?.ready) window.claude.hot.ready(boot); else boot(window.claude?.hot?.data ?? null);
