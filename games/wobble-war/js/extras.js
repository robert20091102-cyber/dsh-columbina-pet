// 歪歪大戰場 — 成就、每日挑戰、布陣分享碼
'use strict';

// ── 成就 ──
// c：戰鬥結束時的資訊 { mode, win, level, spent, stars, count, ev }；s：累計統計
const ACHS = [
  { id: 'first_win', name: '初次勝利', desc: '贏得任一場戰役關卡', test: c => c.mode === 'campaign' && c.win },
  { id: 'three_star', name: '精打細算', desc: '以三星通過任一關卡', test: c => c.stars === 3 },
  { id: 'half', name: '省錢大師', desc: '只用不到一半的預算贏得戰役關卡', test: c => c.mode === 'campaign' && c.win && c.spent <= c.level.b * 0.5 },
  { id: 'solo', name: '一夫當關', desc: '只派出一個單位贏得戰役關卡', test: c => c.mode === 'campaign' && c.win && c.count === 1 },
  { id: 'flawless', name: '完美勝利', desc: '戰役關卡中沒有任何單位陣亡而獲勝', test: c => c.mode === 'campaign' && c.win && c.ev.lost === 0 },
  { id: 'boss1', name: '屠象者', desc: '擊敗長毛象', test: () => levelWon(bossOf(WORLDS[0])) },
  { id: 'world5', name: '半壁江山', desc: '通過前五個世界', test: () => levelWon(bossOf(WORLDS[4])) },
  { id: 'toy', name: '童心未泯', desc: '解鎖玩具箱陣營', test: () => levelWon(bossOf(WORLDS[8])) },
  { id: 'all_worlds', name: '征服者', desc: `通過全部 ${WORLDS.length} 個世界`, test: () => WORLDS.every(w => levelWon(bossOf(w))) },
  { id: 'stars30', name: '星星收集者', desc: '累積 30 顆星', test: () => totalStars() >= 30 },
  { id: 'stars100', name: '星光閃耀', desc: '累積 100 顆星', test: () => totalStars() >= 100 },
  { id: 'stars_all', name: '滿天星斗', desc: '所有關卡都拿到三星', test: () => totalStars() >= TOTAL_STARS },
  { id: 'vip', name: '忠誠護衛', desc: '完成「守護國王」', test: () => levelWon(levelById('w11-4')) },
  { id: 'reinf', name: '來多少打多少', desc: '贏得一場有敵軍援軍的戰役關卡', test: c => c.mode === 'campaign' && c.win && c.level.reinf.length > 0 },
  { id: 'survive', name: '鐵壁', desc: '完成一場堅守關卡，而且沒有單位陣亡', test: c => c.mode === 'campaign' && c.win && c.level.rule && c.level.rule.survive && c.ev.lost === 0 },
  { id: 'blitz', name: '閃電戰', desc: '在限時關卡中只用一半時間就獲勝', test: c => c.mode === 'campaign' && c.win && c.level.rule && c.level.rule.time && B.time <= c.level.rule.time / 2 },
  { id: 'siege_atk', name: '破城槌', desc: '攻破一座敵方主堡', test: c => c.mode === 'campaign' && c.win && c.level.rule && !!c.level.rule.target },
  { id: 'siege_def', name: '固若金湯', desc: '守城關卡獲勝時，主堡還有一半以上的生命', test: c => c.mode === 'campaign' && c.win && B.focus[0] && B.focus[0].alive && B.focus[0].hp >= B.focus[0].maxHp / 2 },
  { id: 'swamp', name: '沼澤之王', desc: '通過黑暗沼澤', test: () => levelWon(bossOf(WORLDS.find(w => w.id === 'w12'))) },
  { id: 'kills500', name: '五百勇士', desc: '累計擊倒 500 名敵人', test: (c, s) => s.kills >= 500 },
  { id: 'kills3000', name: '千軍辟易', desc: '累計擊倒 3000 名敵人', test: (c, s) => s.kills >= 3000 },
  { id: 'falls', name: '天外飛人', desc: '累計把 20 名敵人打下懸崖', test: (c, s) => s.falls >= 20 },
  { id: 'lava', name: '熔岩浴', desc: '累計讓 10 名敵人葬身岩漿', test: (c, s) => s.lava >= 10 },
  { id: 'revive', name: '起死回生', desc: '累計復活 20 名友軍', test: (c, s) => s.revives >= 20 },
  { id: 'possess', name: '親自上陣', desc: '附身控制時累計擊倒 10 名敵人', test: (c, s) => s.possKills >= 10 },
  { id: 'highfly', name: '一飛衝天', desc: '讓任何單位被擊飛到 15 公尺高', test: c => c.ev.highFly },
  { id: 'endless5', name: '無盡之路', desc: '無盡挑戰撐過第 5 波', test: () => (SAVE.endless || 0) >= 5 },
  { id: 'endless15', name: '永不放棄', desc: '無盡挑戰撐過第 15 波', test: () => (SAVE.endless || 0) >= 15 },
  { id: 'daily', name: '每日一戰', desc: '完成一次每日挑戰', test: () => Object.keys(SAVE.daily || {}).length > 0 },
  { id: 'daily7', name: '風雨無阻', desc: '完成 7 次每日挑戰', test: () => Object.keys(SAVE.daily || {}).length >= 7 },
  { id: 'crowd', name: '人山人海', desc: '在沙盒中讓 300 個以上的單位同時開戰', test: c => c.mode === 'sandbox' && c.total >= 300 },
];

function achOnBattleEnd(c) {
  SAVE.stats = SAVE.stats || { kills: 0, falls: 0, lava: 0, revives: 0, possKills: 0, battles: 0 };
  SAVE.ach = SAVE.ach || {};
  const s = SAVE.stats;
  if (c.mode !== 'menu') {
    s.kills += c.ev.kills; s.falls += c.ev.falls; s.lava += c.ev.lava; s.revives += c.ev.revives; s.possKills += c.ev.possKills; s.battles++;
  }
  const got = [];
  for (const a of ACHS) {
    if (SAVE.ach[a.id]) continue;
    let ok = false;
    try { ok = a.test(c, s); } catch (e) { ok = false; }
    if (ok) { SAVE.ach[a.id] = Date.now(); got.push(a); }
  }
  writeSave();
  got.forEach((a, i) => setTimeout(() => { toast('成就解鎖：' + a.name); SFX.star(2); }, 1200 + i * 2200));
  return got;
}
function renderAch() {
  const have = SAVE.ach || {}, s = SAVE.stats || {};
  const n = ACHS.filter(a => have[a.id]).length;
  $('achBody').innerHTML = `<p class="fdesc">已解鎖 <b>${n}</b> / ${ACHS.length}　累計擊倒 ${s.kills || 0}・戰鬥 ${s.battles || 0} 場</p>` +
    `<div class="achGrid">${ACHS.map(a => `<div class="ach ${have[a.id] ? 'on' : ''}"><b>${have[a.id] ? '★' : '☆'} ${esc(a.name)}</b><span>${esc(a.desc)}</span></div>`).join('')}</div>`;
}

// ── 每日挑戰：用日期當種子，每天一樣 ──
function dailyKey() { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; }
function dailySpec(key) {
  let h = 0; for (const ch of key) h = (h * 31 + ch.charCodeAt(0)) | 0;
  const rnd = mulberry(h);
  const maps = MAP_IDS;
  const map = maps[Math.floor(rnd() * maps.length)];
  const wave = 3 + Math.floor(rnd() * 6);
  const wv = endlessWave(wave, FACTIONS.filter(f => !f.special).map(f => f.id));
  const rules = [
    { r: {}, t: '沒有特殊規則，自由發揮。' },
    { r: { max: 6 + Math.floor(rnd() * 6) }, t: '單位數量有限，挑選精兵。' },
    { r: { noRanged: true }, t: '今天只准近身肉搏。' },
    { r: { maxCost: [150, 200, 300, 450][Math.floor(rnd() * 4)] }, t: '只能用便宜的單位。' },
    { r: { only: ['mount', 'beast'] }, t: '騎兵與巨獸的大日子。' },
    { r: { faction: FACTIONS.filter(f => !f.special)[Math.floor(rnd() * (FACTIONS.length - 1))].id }, t: '只能使用指定陣營。' },
    { r: { survive: 45 }, t: '敵軍很強，撐過 45 秒就好。', k: 0.6 },
    { r: { time: 60 }, t: '速戰速決，60 秒內分出勝負。', k: 1.2 },
    { r: { ranged: true }, t: '今天是射擊大賽。' },
    { r: { perType: 3 }, t: '每種兵種最多 3 個，考驗搭配。' },
  ];
  const pick = rules[Math.floor(rnd() * rules.length)];
  const budget = Math.round(wv.cost * (1.05 + rnd() * 0.2) * (pick.k || 1) / 50) * 50 + 200;
  return { map, army: wv.army, enemyCost: wv.cost, budget, rule: pick.r, ruleText: pick.t, factions: wv.factions };
}
function startDaily() {
  const key = dailyKey(), sp = dailySpec(key);
  G.mode = 'daily';
  G.level = { id: 'daily', n: '每日挑戰', b: sp.budget, army: sp.army, rule: sp.rule, map: sp.map, enemyCost: sp.enemyCost, s2: Math.round(sp.budget * 0.85), s3: Math.round(sp.budget * 0.65) };
  G.budget = sp.budget;
  setupField(sp.map);
  spawnArmy(sp.army, 1);
  enterPrep();
  if (sp.rule.faction) G.faction = sp.rule.faction, renderShop();
  $('lvTitle').textContent = `每日挑戰・${key}`;
  const done = SAVE.daily && SAVE.daily[key];
  showTip(`${sp.ruleText}　地圖：${MAPS[sp.map].name}　敵軍：${sp.factions.map(f => factionById(f).name).join('、')}（總值 ${sp.enemyCost}）${done ? '　今天已完成，最佳花費 ' + done.spent : ''}`, sp.rule);
}

// ── 分享碼：把沙盒布陣編成一串文字 ──
function encodeLayout() {
  const data = { m: G.mapId, u: B.units.filter(u => u.alive).map(u => [u.def.id, u.team, Math.round(u.pos.x * 10), Math.round(u.pos.z * 10)]) };
  return 'WW1:' + btoa(unescape(encodeURIComponent(JSON.stringify(data))));
}
function decodeLayout(code) {
  code = String(code || '').trim();
  if (!code.startsWith('WW1:')) throw new Error('格式不對');
  const data = JSON.parse(decodeURIComponent(escape(atob(code.slice(4)))));
  if (!MAPS[data.m] || !Array.isArray(data.u)) throw new Error('內容不完整');
  return data;
}
function showShare() {
  show('share');
  $('shareCode').value = encodeLayout();
  $('importCode').value = '';
  $('shareMsg').textContent = '';
}
function bindExtras() {
  const on = (id, fn) => $(id).addEventListener('click', e => { SFX.init(); SFX.click(); fn(e); });
  on('btnDaily', () => { hide('menu'); startDaily(); });
  on('btnAch', () => { show('achs'); renderAch(); });
  on('shareBtn', showShare);
  on('copyCode', () => {
    const t = $('shareCode');
    t.select();
    const done = () => { $('shareMsg').textContent = '已複製，可以貼給朋友。'; };
    try { navigator.clipboard.writeText(t.value).then(done, () => { document.execCommand && document.execCommand('copy'); done(); }); }
    catch (e) { $('shareMsg').textContent = '請手動選取上面的文字複製。'; }
  });
  on('importBtn', () => {
    try {
      const d = decodeLayout($('importCode').value);
      startSandbox(d.m); $('mapSel').value = d.m;
      let n = 0;
      for (const [id, t, x, z] of d.u) if (UNITS[id] && (t === 0 || t === 1)) { B.spawn(UNITS[id], t, x / 10, z / 10).snapPose(); n++; }
      updateHUD(); hide('share'); toast(`已匯入 ${n} 個單位`);
    } catch (e) { $('shareMsg').textContent = '無法讀取這段分享碼：' + e.message; SFX.deny(); }
  });
}
