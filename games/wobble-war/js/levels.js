// 歪歪大戰場 — 地圖、戰役關卡、無盡模式
'use strict';

// ── 雜訊工具 ──
function hash2(x, z, s) {
  let h = (x * 374761393 + z * 668265263 + s * 982451653) | 0;
  h = (h ^ (h >>> 13)) * 1274126177 | 0;
  return ((h ^ (h >>> 16)) >>> 0) / 4294967295;
}
function vnoise(x, z, s) {
  const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi;
  const u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  const a = hash2(xi, zi, s), b = hash2(xi + 1, zi, s), c = hash2(xi, zi + 1, s), d = hash2(xi + 1, zi + 1, s);
  return (a + (b - a) * u) + ((c + (d - c) * u) - (a + (b - a) * u)) * v;
}
function fbm(x, z, s, oct) {
  let t = 0, a = 1, f = 1, n = 0;
  for (let i = 0; i < (oct || 4); i++) { t += (vnoise(x * f, z * f, s + i * 17) - 0.5) * a; n += a; a *= 0.5; f *= 2; }
  return t / n * 2;
}
function mulberry(seed) {
  return function () {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const smooth = (e0, e1, x) => { const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };

// ── 地圖 ──
// h(x,z)：地形高度；deco：裝飾物；其餘欄位是地圖特性
const MAPS = {
  grass: {
    name: '青青草原', desc: '平緩起伏的草地，最適合新手。', sky: '#9fd3ff', fog: [90, 260], ground: ['#5a9e3c', '#7db04c'], sun: 1.0,
    h: (x, z) => fbm(x * 0.025, z * 0.025, 3) * 4 + fbm(x * 0.08, z * 0.08, 9, 2) * 0.6,
    deco: [['oak', 40], ['rock', 18], ['bush', 30], ['flower', 60]],
  },
  river: {
    name: '河谷渡口', desc: '一條淺河橫過戰場中央，涉水的部隊會變慢。', sky: '#a8d8ff', fog: [90, 260], ground: ['#55993c', '#76a84a'], sun: 1.0,
    water: -0.6,
    h: (x, z) => { const r = z - Math.sin(x * 0.06) * 5; return fbm(x * 0.03, z * 0.03, 5) * 2.5 + 1.2 - 2.6 * Math.exp(-(r * r) / 30); },
    deco: [['oak', 30], ['reed', 50], ['rock', 20], ['bush', 20]],
  },
  desert: {
    name: '烈日沙漠', desc: '沙丘綿延，遮蔽物很少。', sky: '#ffe2a8', fog: [80, 240], ground: ['#d4a95e', '#e2bf7c'], sun: 1.15,
    h: (x, z) => Math.sin(x * 0.07 + Math.sin(z * 0.05) * 2) * 2.2 + fbm(x * 0.02, z * 0.02, 7) * 3,
    deco: [['cactus', 30], ['palm', 10], ['rock', 25], ['bones', 12]],
  },
  fjord: {
    name: '冰封峽灣', desc: '中央是一片結冰的湖面，站在上面會滑來滑去。', sky: '#d8ecff', fog: [70, 220], ground: ['#c6d6e2', '#e2ebf2'], sun: 0.95,
    ice: { x: 0, z: 0, r: 22 },
    h: (x, z) => { const d = Math.hypot(x, z); return d < 22 ? -0.8 : -0.8 + smooth(22, 34, d) * (2 + fbm(x * 0.03, z * 0.03, 11) * 4); },
    deco: [['pine', 50], ['icerock', 20], ['rock', 10]],
  },
  volcano: {
    name: '熔岩火山', desc: '地面上有好幾處岩漿池，掉進去的人會被燒傷。', sky: '#3a2a2a', fog: [60, 200], ground: ['#3d3430', '#5a4a40'], sun: 0.75, night: 0.4,
    lava: [{ x: -18, z: 2, r: 6 }, { x: 16, z: -2, r: 7 }, { x: 0, z: 20, r: 5 }, { x: 34, z: 22, r: 6 }, { x: -36, z: -20, r: 5 }],
    h: (x, z) => fbm(x * 0.03, z * 0.03, 13) * 3 + Math.exp(-((x * x + (z - 95) * (z - 95)) / 900)) * 30,
    deco: [['deadtree', 20], ['basalt', 30], ['rock', 15]],
  },
  bamboo: {
    name: '竹林寺院', desc: '茂密竹林圍繞的庭院，邊緣有石燈籠。', sky: '#cfe9d8', fog: [60, 220], ground: ['#6a9a48', '#8aae60'], sun: 0.95,
    h: (x, z) => fbm(x * 0.03, z * 0.03, 17) * 2.5,
    deco: [['bamboo', 90], ['lantern', 12], ['rock', 15], ['bush', 20]],
  },
  grave: {
    name: '迷霧墓地', desc: '午夜的墓地，霧氣讓視野變得很短。', sky: '#3a4060', fog: [45, 170], ground: ['#5a6e56', '#6e8066'], sun: 0.8, night: 0.6,
    h: (x, z) => fbm(x * 0.035, z * 0.035, 19) * 2.2,
    deco: [['grave', 70], ['deadtree', 25], ['pumpkin', 14], ['rock', 10]],
  },
  sky: {
    name: '天空浮島', desc: '戰場懸在雲上，被打飛出邊緣的人會直接掉下去。', sky: '#b9e2ff', fog: [120, 320], ground: ['#66a848', '#86b856'], sun: 1.1,
    hole: (x, z) => { const d = Math.hypot(x * 0.9, z * 1.15) + fbm(x * 0.05, z * 0.05, 23) * 8; return d > 50; },
    h: (x, z) => fbm(x * 0.03, z * 0.03, 29) * 2,
    deco: [['oak', 12], ['crystal', 14], ['flower', 40]], clouds: true,
  },
  toy: {
    name: '玩具房', desc: '小孩房間的地板，到處都是巨大的積木。', sky: '#ffe6f2', fog: [100, 300], ground: ['#d9a46a', '#e2b37c'], sun: 1.05, flat: true, planks: true,
    h: () => 0,
    deco: [['block', 26], ['ball', 6], ['crayon', 12]],
  },
  storm: {
    name: '雷鳴高原', desc: '強風會把箭矢吹偏，閃電隨時會劈在戰場上。', sky: '#6b7a8f', fog: [60, 220], ground: ['#6f8a58', '#8ea56a'], sun: 0.7, night: 0.3,
    wind: [5, 0], lightning: 7,
    h: (x, z) => fbm(x * 0.03, z * 0.03, 31) * 3.5,
    deco: [['rock', 40], ['deadtree', 15], ['bush', 25]], rain: true,
  },
  arena: {
    name: '英雄競技場', desc: '圓形石牆圍起的競技場，誰也跑不掉。', sky: '#b4d9ff', fog: [100, 300], ground: ['#d8c69a', '#e4d4aa'], sun: 1.05, flat: true,
    wall: 50,
    h: (x, z) => fbm(x * 0.05, z * 0.05, 37) * 0.3,
    deco: [['pillar', 0]],
  },
  swamp: {
    name: '黑暗沼澤', desc: '到處都是泥水，所有部隊在水裡都會變慢。', sky: '#7f8c6a', fog: [40, 160], ground: ['#4f5d35', '#68764a'], sun: 0.75, night: 0.25,
    water: -0.2,
    h: (x, z) => fbm(x * 0.04, z * 0.04, 41) * 2.2,
    deco: [['deadtree', 30], ['reed', 70], ['mushroom', 20]],
  },
};
const MAP_IDS = Object.keys(MAPS);

// ── 陣型 ──
function unitSpacing(u) {
  const d = UNITS[u];
  const k = d.kind === 'mach' ? 3.2 : d.kind === 'mount' ? 2.4 : d.kind === 'beast' ? 2.2 : 1.6;
  return Math.max(1.5, k * (d.kind === 'hum' ? Math.max(1, d.size * 0.9) : d.size * (d.kind === 'beast' ? 1.1 : 1)));
}
function buildArmy(spec, seed) {
  const out = [], rnd = mulberry(seed || 7);
  for (const s of spec) {
    const t = s[0], u = s[1];
    if (!UNITS[u]) { console.warn('unknown unit', u); continue; }
    const sp = unitSpacing(u);
    if (t === 'p') out.push(s[4] === undefined ? { u, x: s[2], z: s[3] } : { u, x: s[2], z: s[3], f: s[4] });
    else if (t === 'o') {
      // 環形城牆：['o', 牆, 中心x, 中心z, 半徑, 城門(可省略), 城門方位角(預設朝 -z)]
      const cx = s[2], cz = s[3], R = s[4], gate = s[5], ga = s[6] === undefined ? Math.PI : s[6];
      const n = Math.max(6, Math.round(Math.PI * 2 * R / 3.2));
      for (let i = 0; i < n; i++) {
        const a = ga + (i / n) * Math.PI * 2;
        if (gate && i === 0) { out.push({ u: gate, x: cx + Math.sin(a) * R, z: cz + Math.cos(a) * R, f: a }); continue; }
        out.push({ u, x: cx + Math.sin(a) * R, z: cz + Math.cos(a) * R, f: a });
      }
    }
    else if (t === 'l') { const n = s[2], w = (n - 1) * (s[5] || sp); for (let i = 0; i < n; i++) out.push({ u, x: s[3] - w / 2 + i * (s[5] || sp), z: s[4] }); }
    else if (t === 'b') {
      const c = s[2], r = s[3], g = s[6] || sp;
      for (let j = 0; j < r; j++) for (let i = 0; i < c; i++) out.push({ u, x: s[4] + (i - (c - 1) / 2) * g, z: s[5] + (j - (r - 1) / 2) * g });
    } else if (t === 'a') {
      const n = s[2], R = s[5];
      for (let i = 0; i < n; i++) { const a = -Math.PI * 0.4 + (n === 1 ? 0.5 : i / (n - 1)) * Math.PI * 0.8; out.push({ u, x: s[3] + Math.sin(a) * R, z: s[4] - Math.cos(a) * R }); }
    } else if (t === 'r') {
      for (let i = 0; i < s[2]; i++) out.push({ u, x: s[3] + rnd() * (s[4] - s[3]), z: s[5] + rnd() * (s[6] - s[5]) });
    }
  }
  return out;
}
function armyCost(list) { return list.reduce((a, e) => a + UNITS[e.u].cost, 0); }

// ── 戰役 ──
// 每個世界 10 關，最後一關是首領戰。e：敵軍陣型；b：預算；zone：我方布陣範圍
// rule：max 人數上限、noRanged 禁遠程、ranged 只准遠程、only 限定種類、maxCost／minCost 單價限制、ban 禁用兵種、
//       perType 每種兵種上限、faction 限定陣營、vip 護衛目標、allies 友軍、reinf 敵軍援軍、survive 堅守秒數、time 限時
const WORLDS = [
  { id: 'w1', name: '石器荒原', map: 'grass', foe: 'tribe', unlock: 'bronze', levels: [
    { n: '第一滴汗', b: 600, e: [['l', 't_club', 6, 0, 16]], tip: '先選一個兵種，再點擊藍色區域放置。按「開戰」開始。' },
    { n: '石頭雨', b: 900, e: [['l', 't_club', 4, 0, 14], ['l', 't_sling', 8, 0, 24]], tip: '遠程部隊怕被近身。快速的單位能衝進他們的陣型。' },
    { n: '長矛陣', b: 1500, e: [['b', 't_spear', 5, 2, 0, 16], ['l', 't_shaman', 2, 0, 24, 6]], tip: '巫醫會替前排回血，先處理後面的巫醫。' },
    { n: '野豬來襲', b: 2200, e: [['l', 't_boar', 4, 0, 26, 5], ['l', 't_club', 8, 0, 16]], tip: '長矛類兵種打騎兵有額外傷害。' },
    { n: '部落大會', b: 3000, e: [['b', 't_club', 6, 2, 0, 14], ['l', 't_spear', 6, 0, 19], ['l', 't_sling', 8, 0, 26], ['l', 't_shaman', 3, 0, 30, 8]] },
    { x: 7, n: '草叢伏兵', b: 1600, e: [['l', 't_spear', 6, 0, 16]], rule: { reinf: [{ t: 14, msg: '野豬騎手從側面殺出來了！', e: [['b', 't_boar', 2, 2, 34, -2, 3]] }] }, tip: '開戰後沒多久，敵軍會從左側派出援軍。留一些部隊顧好側翼。' },
    { x: 8, n: '守住營火', b: 1400, e: [['b', 't_club', 12, 3, 0, 18]], rule: { survive: 40 }, tip: '敵人數量是你的好幾倍，不用全滅他們：撐過 40 秒就算贏。' },
    { x: 9, n: '農奴起義', b: 1200, e: [['b', 't_club', 8, 2, 0, 15], ['l', 't_sling', 8, 0, 24], ['l', 't_shaman', 2, 0, 28, 10]], rule: { allies: [['b', 'i_peasant', 10, 2, 0, -14]] }, tip: '二十個農奴自願加入戰鬥，他們站在前排，不算進你的預算。' },
    { x: 10, n: '狩獵時間', b: 2600, e: [['r', 't_sling', 14, -30, 30, 16, 36], ['r', 't_boar', 3, -30, 30, 26, 36]], rule: { time: 45 }, tip: '投石手散落在整片草原上，45 秒內要全部解決。跑得快的單位很重要。' },
    { n: '長毛象出沒', b: 3800, boss: true, e: [['p', 't_mammoth', 0, 26], ['a', 't_club', 10, 0, 26, 10]], tip: '長毛象踩踏範圍很大，別把部隊擠在一起。' },
  ] },
  { id: 'w2', name: '河谷渡口', map: 'river', foe: 'bronze', unlock: 'jade', levels: [
    { n: '渡河之戰', b: 2000, e: [['l', 'b_hoplite', 8, 0, 16]], tip: '涉水時移動會變慢。方陣盾兵正面很硬，試試從側面包抄。' },
    { n: '標槍雨', b: 2600, e: [['l', 'b_hoplite', 6, 0, 14], ['l', 'b_javelin', 6, 0, 24, 2.5]] },
    { x: 7, n: '搶灘', b: 2400, zone: [-12, 12, -40, -6], e: [['l', 'b_hoplite', 6, 0, 14], ['l', 'b_javelin', 6, 0, 22, 2.5]], tip: '只有河灘中間一小塊地方能布陣，部隊會擠在一起。' },
    { n: '角鬥場', b: 2800, rule: { max: 8 }, e: [['a', 'b_glad', 6, 0, 26, 9]], tip: '本關最多只能放 8 個單位。' },
    { n: '戰車衝鋒', b: 3800, e: [['l', 'b_chariot', 3, 0, 30, 8], ['l', 'b_javelin', 6, 0, 22, 2.5]] },
    { x: 8, n: '第二梯隊', b: 3000, e: [['l', 'b_hoplite', 6, 0, 15], ['l', 'b_javelin', 4, 0, 22, 3]], rule: { reinf: [{ t: 20, msg: '青銅軍團的第二梯隊渡河了！', e: [['l', 'b_glad', 5, 0, 36, 3], ['l', 'b_hoplite', 6, 0, 40]] }] }, tip: '別把力氣全用在第一波，第二梯隊會在 20 秒後趕到。' },
    { n: '弩砲陣地', b: 4500, e: [['b', 'b_hoplite', 5, 2, 0, 15], ['l', 'b_ballista', 2, 0, 32, 14]], tip: '弩砲能一次貫穿一整排。別排成直線往前走。' },
    { x: 9, n: '守住弩砲', b: 3200, e: [['a', 'b_glad', 6, 0, 26, 12], ['l', 'b_chariot', 2, 0, 34, 12]], rule: { vip: { u: 'b_ballista', x: 0, z: -30 } }, tip: '我們的巨型弩砲會幫忙射擊，但它一被摧毀就算失敗。' },
    { x: 10, n: '方陣對方陣', b: 3600, e: [['b', 'b_hoplite', 6, 2, 0, 16], ['l', 'b_javelin', 6, 0, 26, 2.5], ['p', 'b_ballista', 0, 34]], rule: { faction: 'bronze' }, tip: '只能使用青銅軍團。誰的方陣站得比較穩？' },
    { n: '青銅巨像', b: 6000, boss: true, e: [['p', 'b_colossus', 0, 28], ['l', 'b_hoplite', 8, 0, 18], ['l', 'b_javelin', 4, 0, 32, 4]] },
  ] },
  { id: 'w3', name: '竹林寺院', map: 'bamboo', foe: 'jade', unlock: 'frost', levels: [
    { n: '竹影', b: 2400, e: [['a', 'j_ninja', 6, 0, 30, 10]], tip: '忍者會跳過前排，優先攻擊你的遠程部隊。' },
    { n: '箭如雨下', b: 3500, e: [['l', 'j_monk', 4, 0, 15, 3], ['b', 'j_repeater', 5, 2, 0, 24]] },
    { x: 7, n: '夜襲', b: 3000, e: [['l', 'j_repeater', 6, 0, 24]], rule: { reinf: [{ t: 8, msg: '忍者從你的背後出現了！', e: [['l', 'j_ninja', 6, 0, -46, 5]] }] }, tip: '正面只有連弩手？小心，忍者喜歡從背後偷襲。' },
    { n: '十八銅人', b: 3800, rule: { noRanged: true }, e: [['b', 'j_monk', 6, 2, 0, 18]], tip: '本關禁止使用遠程與器械單位。' },
    { n: '火龍出水', b: 5000, e: [['l', 'j_monk', 4, 0, 14, 3], ['l', 'j_repeater', 8, 0, 22], ['l', 'j_rocket', 2, 0, 34, 16]] },
    { x: 8, n: '木人巷', b: 2600, e: [['b', 'j_monk', 8, 3, 0, 18]], rule: { survive: 45, noRanged: true }, tip: '禁止遠程。二十四個武僧排成一條巷子，撐過 45 秒。' },
    { n: '舞獅節', b: 5500, e: [['l', 'j_lion', 4, 0, 26, 5], ['b', 'j_monk', 4, 2, 0, 16]] },
    { x: 9, n: '箭雨對決', b: 4000, e: [['b', 'j_repeater', 6, 2, 0, 22], ['l', 'j_monk', 4, 0, 14, 4]], rule: { ranged: true }, tip: '只能使用遠程單位。武僧會衝過來保護弓手。' },
    { x: 10, n: '寺院藏經閣', b: 5000, e: [['l', 'j_monk', 6, 0, 15, 3], ['a', 'j_ninja', 4, 0, 24, 10], ['l', 'j_repeater', 6, 0, 28], ['p', 'j_lion', 0, 20]], rule: { perType: 2 }, tip: '每種兵種最多只能放 2 個，要靠搭配取勝。' },
    { n: '大將軍', b: 7500, boss: true, e: [['p', 'j_general', 0, 20], ['a', 'j_ninja', 4, 0, 26, 12], ['l', 'j_repeater', 8, 0, 30], ['p', 'j_rocket', 0, 37]] },
  ] },
  { id: 'w4', name: '冰封峽灣', map: 'fjord', foe: 'frost', unlock: 'powder', levels: [
    { n: '冰上狂戰', b: 2800, e: [['l', 'f_berserk', 8, 0, 20]], tip: '湖面結冰會讓單位打滑，衝鋒的騎兵很難停下來。' },
    { n: '盾牆', b: 5000, e: [['l', 'f_shield', 10, 0, 16], ['l', 'f_axe', 6, 0, 24, 3]], tip: '盾牌能擋下正面的箭。試試範圍攻擊或從側面進攻。' },
    { x: 7, n: '薄冰', b: 3000, e: [['r', 'f_axe', 10, -18, 18, 4, 18]], rule: { time: 50 }, tip: '擲斧手站在冰面上，50 秒內要全部消滅。冰上會打滑，衝太快會停不下來。' },
    { n: '狼群', b: 4800, e: [['a', 'f_wolf', 8, 0, 30, 14]] },
    { n: '冰霜之息', b: 6500, e: [['l', 'f_shield', 10, 0, 15], ['l', 'f_frostsh', 4, 0, 26, 6]] },
    { x: 8, n: '雪崩', b: 4200, e: [['l', 'f_shield', 6, 0, 16, 2]], rule: { reinf: [{ t: 12, msg: '狂戰士從山坡上衝下來了！', e: [['b', 'f_berserk', 4, 2, -30, 34]] }, { t: 24, msg: '第二波狂戰士！', e: [['b', 'f_berserk', 4, 2, 30, 34]] }] }, tip: '兩波狂戰士會從後方山坡衝下來。' },
    { n: '掠奪艦隊', b: 7000, e: [['b', 'f_berserk', 5, 2, 0, 15], ['l', 'f_axe', 8, 0, 23], ['l', 'f_wolf', 4, 0, 31, 8]] },
    { x: 9, n: '狼嚎', b: 3600, e: [['a', 'f_wolf', 10, 0, 32, 16]], rule: { survive: 50 }, tip: '狼騎士速度很快，撐過 50 秒就算勝利。把部隊圍成一圈試試。' },
    { x: 10, n: '北境精銳', b: 7000, e: [['l', 'f_shield', 8, 0, 15], ['l', 'f_berserk', 6, 0, 19], ['l', 'f_frostsh', 3, 0, 28, 8], ['l', 'f_axe', 6, 0, 24]], rule: { minCost: 500 }, tip: '只能使用 500 金幣以上的精銳單位。' },
    { n: '霜巨人之怒', b: 8500, boss: true, e: [['l', 'f_giant', 2, 0, 28, 14], ['l', 'f_shield', 6, 0, 18, 2]] },
  ] },
  { id: 'w5', name: '雷鳴高原', map: 'storm', foe: 'powder', unlock: 'dune', levels: [
    { n: '排隊開槍', b: 3500, e: [['l', 'p_musket', 10, 0, 22]], tip: '強風會吹偏你的箭與石頭，閃電則會劈中兩軍任何一方。' },
    { n: '鼓聲隆隆', b: 5000, rule: { max: 15 }, e: [['l', 'p_musket', 12, 0, 20], ['l', 'p_drummer', 3, 0, 26, 6]], tip: '本關最多只能放 15 個單位。' },
    { x: 7, n: '砲火下前進', b: 4000, zone: [-38, 38, -40, -30], e: [['l', 'p_cannon', 3, 0, 32, 12], ['l', 'p_musket', 6, 0, 24]], tip: '只能在最後方布陣，部隊得頂著砲火走過整個戰場。' },
    { n: '砲兵陣地', b: 5500, e: [['l', 'p_musket', 6, 0, 22], ['l', 'p_cannon', 3, 0, 33, 10]] },
    { n: '驃騎突擊', b: 6500, e: [['l', 'p_hussar', 8, 0, 26, 3.5], ['l', 'p_grenade', 4, 0, 32, 4]] },
    { x: 8, n: '軍樂隊', b: 4500, e: [['l', 'p_drummer', 6, 0, 22, 3], ['l', 'p_musket', 10, 0, 26]], rule: { time: 40 }, tip: '鼓聲會讓火槍兵更強。40 秒內要擊敗全部敵人。' },
    { n: '擲彈連隊', b: 7000, e: [['l', 'p_grenade', 10, 0, 18, 2.2], ['l', 'p_musket', 6, 0, 26, 3], ['l', 'p_drummer', 2, 0, 30, 8]] },
    { x: 9, n: '驃騎包抄', b: 5500, e: [['l', 'p_musket', 8, 0, 22]], rule: { reinf: [{ t: 10, msg: '驃騎兵從兩側包抄！', e: [['b', 'p_hussar', 2, 2, -38, -10, 3], ['b', 'p_hussar', 2, 2, 38, -10, 3]] }] }, tip: '正面看起來很弱，但 10 秒後驃騎兵會從兩翼殺進來。' },
    { x: 10, n: '死守高地', b: 4500, e: [['l', 'p_grenade', 8, 0, 18, 2.5], ['l', 'p_musket', 12, 0, 24], ['l', 'p_cannon', 2, 0, 34, 14], ['l', 'p_drummer', 2, 0, 28, 10]], rule: { survive: 60 }, tip: '敵軍火力全開。撐過 60 秒就是勝利。' },
    { n: '熱氣球艦隊', b: 10000, boss: true, e: [['l', 'p_balloon', 4, 0, 24, 10], ['l', 'p_cannon', 2, 0, 36, 16], ['l', 'p_musket', 10, 0, 28]], tip: '熱氣球在高空，只有遠程單位打得到。' },
  ] },
  { id: 'w6', name: '烈日沙漠', map: 'desert', foe: 'dune', unlock: 'bone', levels: [
    { n: '彎刀風暴', b: 3000, e: [['b', 'd_scim', 8, 2, 0, 18]] },
    { n: '毒鏢', b: 4000, e: [['l', 'd_scim', 8, 0, 15], ['l', 'd_dart', 10, 0, 24]], tip: '中毒會持續扣血，治療兵種能幫上忙。' },
    { x: 7, n: '海市蜃樓', b: 3600, e: [['b', 'd_scim', 6, 2, 0, 16]], rule: { reinf: [{ t: 18, msg: '飛毯法師從沙丘後飛來了！', e: [['l', 'd_carpet', 2, 0, 40, 14]] }] }, tip: '眼前只有彎刀兵？等一下就知道那不是幻覺。' },
    { n: '駱駝商隊', b: 5000, e: [['a', 'd_camel', 6, 0, 32, 12]] },
    { x: 8, n: '綠洲爭奪', b: 5000, e: [['l', 'd_scim', 8, 0, 15], ['l', 'd_dart', 6, 0, 22], ['l', 'd_camel', 2, 0, 30, 10], ['p', 'd_fire', 0, 26]], rule: { perType: 3 }, tip: '每種兵種最多 3 個。' },
    { n: '火海', b: 6000, e: [['b', 'd_scim', 5, 2, 0, 14], ['l', 'd_fire', 8, 0, 24, 2.5]] },
    { n: '飛毯', b: 7500, e: [['l', 'd_scim', 6, 0, 15], ['l', 'd_dart', 10, 0, 22], ['l', 'd_carpet', 3, 0, 30, 8]] },
    { x: 9, n: '護送商隊', b: 4500, e: [['a', 'd_scim', 8, 0, 24, 12], ['l', 'd_dart', 6, 0, 30]], rule: { vip: { u: 'd_camel', x: 0, z: -28 } }, tip: '那頭駱駝背著全部的貨物，千萬別讓牠倒下。' },
    { x: 10, n: '烈日當空', b: 5500, e: [['l', 'd_fire', 6, 0, 24, 3], ['b', 'd_scim', 6, 2, 0, 16]], rule: { time: 45 }, tip: '太陽太毒了，45 秒內結束戰鬥。' },
    { n: '神燈巨靈', b: 9500, boss: true, e: [['p', 'd_djinn', 0, 30], ['l', 'd_carpet', 2, 0, 34, 16], ['b', 'd_scim', 5, 2, 0, 18]] },
  ] },
  { id: 'w7', name: '迷霧墓地', map: 'grave', foe: 'bone', unlock: 'steam', levels: [
    { n: '骨頭堆', b: 2500, e: [['b', 's_skel', 10, 4, 0, 20]], tip: '骷髏很脆，範圍攻擊非常有效。' },
    { n: '亡者射手', b: 3500, e: [['b', 's_skel', 10, 2, 0, 14], ['b', 's_archer', 10, 2, 0, 26]] },
    { x: 7, n: '亡者不息', b: 3000, e: [['b', 's_skel', 10, 2, 0, 18]], rule: { reinf: [{ t: 10, msg: '更多骷髏從墳墓裡爬出來！', e: [['b', 's_skel', 10, 2, 0, 34]] }, { t: 20, msg: '骷髏弓手也來了！', e: [['l', 's_archer', 12, 0, 36]] }, { t: 30, msg: '最後一波亡者！', e: [['b', 's_skel', 12, 2, 0, 34]] }] }, tip: '墓地裡的亡者會一波接一波爬出來。' },
    { n: '死靈儀式', b: 4500, e: [['b', 's_skel', 10, 2, 0, 16], ['l', 's_necro', 3, 0, 30, 10]], tip: '不處理亡靈法師，骷髏會一直冒出來。' },
    { n: '怨靈之夜', b: 5500, e: [['a', 's_wraith', 8, 0, 28, 10], ['b', 's_skel', 10, 2, 0, 16]] },
    { x: 8, n: '朝聖者', b: 3200, e: [['b', 's_skel', 10, 2, 0, 16], ['l', 's_archer', 8, 0, 24], ['l', 's_wraith', 3, 0, 30, 8]], rule: { allies: [['l', 'a_cleric', 2, 0, -30, 10]] }, tip: '兩位聖職者陪你一起戰鬥，她們會復活倒下的戰友。' },
    { n: '伯爵的晚宴', b: 7500, e: [['b', 's_skel', 10, 3, 0, 15], ['l', 's_archer', 10, 0, 26], ['l', 's_vamp', 3, 0, 32, 8]] },
    { x: 9, n: '守夜', b: 3500, e: [['b', 's_skel', 12, 2, 0, 18]], rule: { survive: 60, reinf: [{ t: 15, e: [['b', 's_skel', 12, 2, -20, 36]] }, { t: 30, e: [['b', 's_skel', 12, 2, 20, 36]] }, { t: 45, msg: '怨靈飄過來了！', e: [['l', 's_wraith', 4, 0, 36, 6]] }] }, tip: '撐到天亮（60 秒），亡者會不斷湧來。' },
    { x: 10, n: '吸血鬼獵人', b: 4500, e: [['l', 's_vamp', 3, 0, 22, 8], ['l', 's_skel', 10, 0, 16]], rule: { maxCost: 400, time: 60 }, tip: '只能用便宜的單位，60 秒內獵殺所有吸血伯爵。' },
    { n: '縫合巨像', b: 10000, boss: true, e: [['l', 's_abom', 2, 0, 26, 16], ['l', 's_necro', 2, 0, 34, 10], ['b', 's_skel', 10, 3, 0, 16]], tip: '巨像倒下時會分裂出十個骷髏兵。' },
  ] },
  { id: 'w8', name: '熔岩火山', map: 'volcano', foe: 'steam', unlock: 'arcane', levels: [
    { n: '自走炸彈', b: 4000, e: [['r', 'm_bombbot', 15, -25, 25, 18, 32]], tip: '小心岩漿池！炸彈機器人一靠近就爆炸，用遠程先處理掉它們。' },
    { x: 7, n: '炸彈雨', b: 3500, e: [['l', 'm_wrench', 6, 0, 18]], rule: { reinf: [{ t: 6, msg: '自走炸彈衝過來了！', e: [['r', 'm_bombbot', 8, -25, 25, 34, 40]] }, { t: 16, msg: '又一批炸彈！', e: [['r', 'm_bombbot', 8, -25, 25, 34, 40]] }] }, tip: '炸彈機器人會分兩批衝過來，把部隊分散開來。' },
    { n: '工匠與火焰', b: 6000, e: [['l', 'm_flame', 6, 0, 16, 3], ['l', 'm_wrench', 8, 0, 22]] },
    { n: '電塔防線', b: 6500, e: [['l', 'm_tesla', 3, 0, 30, 14], ['l', 'm_wrench', 10, 0, 22]], tip: '特斯拉線圈不會移動，在射程外用砲兵慢慢拆。' },
    { x: 8, n: '岩漿橋', b: 4500, zone: [-10, 10, -40, -6], e: [['l', 'm_flame', 4, 0, 16, 3], ['l', 'm_wrench', 8, 0, 22]], tip: '只能在中間窄窄的一條路上布陣，兩旁都是岩漿。' },
    { n: '鋼鐵洪流', b: 7500, e: [['l', 'm_tank', 2, 0, 28, 14], ['l', 'm_wrench', 6, 0, 22, 3]] },
    { n: '工會總動員', b: 10000, e: [['l', 'm_flame', 4, 0, 14, 4], ['r', 'm_bombbot', 10, -25, 25, 18, 26], ['p', 'm_tesla', 0, 32], ['p', 'm_tank', 18, 30]] },
    { x: 9, n: '拆除專家', b: 5000, e: [['l', 'm_tesla', 4, 0, 28, 12], ['l', 'm_wrench', 6, 0, 20]], rule: { time: 50 }, tip: '50 秒內拆光全部特斯拉線圈和工匠。' },
    { x: 10, n: '重裝部隊', b: 9000, e: [['l', 'm_tank', 2, 0, 30, 16], ['l', 'm_flame', 4, 0, 18, 4], ['l', 'm_wrench', 8, 0, 22]], rule: { minCost: 600 }, tip: '只能使用 600 金幣以上的重裝單位。' },
    { n: '機甲泰坦', b: 13000, boss: true, e: [['l', 'm_mech', 2, 0, 24, 18], ['p', 'm_tank', 0, 34], ['l', 'm_wrench', 8, 0, 30]] },
  ] },
  { id: 'w9', name: '天空浮島', map: 'sky', foe: 'arcane', unlock: 'toy', levels: [
    { n: '學徒考試', b: 4000, e: [['l', 'a_appr', 12, 0, 24]], tip: '浮島邊緣是懸崖！擊退力大的單位能把敵人打下去。' },
    { n: '閃現', b: 6000, e: [['l', 'a_blink', 8, 0, 18], ['l', 'a_appr', 6, 0, 26]] },
    { x: 7, n: '懸崖邊', b: 4000, rule: { max: 5 }, e: [['l', 'a_blink', 6, 0, 18, 3], ['l', 'a_appr', 6, 0, 26]], tip: '最多 5 個單位。浮島邊緣就是最好的武器。' },
    { n: '火球洗禮', b: 7000, e: [['l', 'a_elem', 6, 0, 16, 3], ['l', 'a_pyro', 5, 0, 28, 5]] },
    { x: 8, n: '傳送陣', b: 5000, e: [['l', 'a_pyro', 4, 0, 26, 5]], rule: { reinf: [{ t: 8, msg: '閃現劍士傳送到你的後方！', e: [['l', 'a_blink', 6, 0, -30, 4]] }] }, tip: '學院的傳送陣會把劍士直接送到你背後。' },
    { n: '不死的信仰', b: 8000, e: [['b', 'a_blink', 6, 2, 0, 16], ['l', 'a_cleric', 3, 0, 26, 8]], tip: '聖職者會復活倒下的敵人，優先擊殺她們。' },
    { n: '召喚之門', b: 9000, e: [['l', 'a_summon', 4, 0, 28, 6], ['l', 'a_pyro', 6, 0, 22, 4]] },
    { x: 9, n: '元素風暴', b: 5000, e: [['l', 'a_summon', 3, 0, 30, 8], ['l', 'a_pyro', 4, 0, 24, 5], ['l', 'a_elem', 6, 0, 16, 3]], rule: { survive: 50 }, tip: '召喚師會不斷叫出石元素。撐過 50 秒。' },
    { x: 10, n: '法師塔', b: 7000, e: [['l', 'a_pyro', 6, 0, 26, 4], ['l', 'a_appr', 10, 0, 20], ['l', 'a_cleric', 2, 0, 30, 10]], rule: { ranged: true }, tip: '只能使用遠程單位，跟法師們比比看誰射得準。' },
    { n: '大法師', b: 13000, boss: true, e: [['l', 'a_arch', 2, 0, 32, 16], ['l', 'a_cleric', 3, 0, 26, 8], ['l', 'a_appr', 8, 0, 20]] },
  ] },
  { id: 'w10', name: '玩具房', map: 'toy', foe: 'toy', unlock: null, levels: [
    { n: '枕頭大戰', b: 3500, e: [['b', 'y_pillow', 10, 3, 0, 18]], tip: '玩具陣營幾乎都靠擊退取勝。' },
    { n: '鴨鴨池', b: 4500, e: [['b', 'y_pillow', 5, 2, 0, 14], ['b', 'y_duck', 8, 2, 0, 24]] },
    { x: 7, n: '鴨鴨大遊行', b: 3000, e: [['b', 'y_duck', 10, 2, 0, 22]], rule: { time: 35 }, tip: '35 秒內打倒所有鴨鴨投手。' },
    { n: '拳擊擂台', b: 5000, rule: { max: 10 }, e: [['a', 'y_boxer', 10, 0, 28, 12]], tip: '本關最多只能放 10 個單位。' },
    { x: 8, n: '玩具兵團', b: 3500, e: [['b', 'y_pillow', 8, 2, 0, 16], ['l', 'y_boxer', 4, 0, 22, 4], ['l', 'y_duck', 6, 0, 28]], rule: { allies: [['l', 'y_windup', 8, 0, -12, 2.5]] }, tip: '八個發條士兵站在你的前排，他們倒下時會爆炸，好好利用。' },
    { n: '上緊發條', b: 5000, e: [['b', 'y_windup', 10, 2, 0, 18]], tip: '發條士兵死掉時會爆炸，別讓他們倒在你的部隊中間。' },
    { n: '派對時間', b: 9000, e: [['l', 'y_boxer', 10, 0, 16], ['l', 'y_duck', 10, 0, 24], ['l', 'y_confetti', 3, 0, 34, 12]] },
    { x: 9, n: '睡前故事', b: 5500, e: [['b', 'y_pillow', 10, 2, 0, 18], ['l', 'y_duck', 8, 0, 26]], rule: { reinf: [{ t: 25, msg: '泰迪熊醒來了！', e: [['p', 'y_teddy', 0, 40]] }] }, tip: '別吵醒泰迪熊……25 秒後它就會加入戰局。' },
    { x: 10, n: '積木城堡', b: 6000, e: [['l', 'y_confetti', 2, 0, 34, 14], ['l', 'y_boxer', 4, 0, 18, 4], ['l', 'y_windup', 6, 0, 22], ['l', 'y_duck', 6, 0, 28]], rule: { perType: 1 }, tip: '每種兵種只能放 1 個。湊出你的夢幻隊伍吧。' },
    { n: '泰迪熊的擁抱', b: 11000, boss: true, e: [['l', 'y_teddy', 2, 0, 26, 16], ['b', 'y_pillow', 10, 2, 0, 16], ['l', 'y_confetti', 2, 0, 36, 20]] },
  ] },
  { id: 'w12', name: '黑暗沼澤', map: 'swamp', foe: null, unlock: null, levels: [
    { n: '泥沼行軍', b: 2800, e: [['b', 's_skel', 8, 2, 0, 16], ['b', 'd_scim', 6, 2, 0, 22]], tip: '沼澤到處都是泥水，所有部隊都會走得很慢，遠程部隊能多射好幾輪。' },
    { n: '毒霧', b: 3500, e: [['l', 'd_dart', 10, 0, 24], ['l', 's_necro', 2, 0, 30, 12], ['b', 's_skel', 8, 2, 0, 16]], tip: '毒鏢手和亡靈法師聯手了。治療單位能抵銷中毒。' },
    { n: '沼澤巫師', b: 4000, e: [['l', 't_shaman', 4, 0, 26, 5], ['l', 'f_frostsh', 3, 0, 30, 8], ['b', 't_spear', 6, 2, 0, 16]], tip: '巫醫會補血，冰霜薩滿會讓你的部隊變慢。' },
    { n: '蘆葦伏兵', b: 4000, e: [['l', 'f_axe', 6, 0, 24]], rule: { reinf: [{ t: 8, msg: '忍者從左側蘆葦叢衝出！', e: [['b', 'j_ninja', 2, 3, 36, -6, 3]] }, { t: 14, msg: '狂戰士從右側蘆葦叢衝出！', e: [['b', 'f_berserk', 2, 3, -36, -6, 3]] }] }, tip: '蘆葦叢裡藏著伏兵，左右兩側都要注意。' },
    { n: '泥中巨人', b: 7000, e: [['p', 'f_giant', -10, 26], ['p', 's_abom', 10, 26], ['b', 's_skel', 10, 2, 0, 18]], tip: '兩個巨人在泥水裡走得更慢，趁機集火。' },
    { n: '沉沒的王國', b: 4000, e: [['b', 's_skel', 12, 3, 0, 20], ['l', 's_archer', 10, 0, 30], ['l', 's_wraith', 4, 0, 34, 8], ['l', 's_vamp', 2, 0, 26, 12], ['l', 's_necro', 2, 0, 36, 14]], rule: { survive: 60, allies: [['l', 'i_knight', 2, 0, -16, 4]] }, tip: '兩名騎士還在堅守這片沼澤，幫他們撐過 60 秒。' },
    { n: '鬼火', b: 5000, e: [['a', 's_wraith', 6, 0, 28, 12], ['a', 'f_wolf', 6, 0, 34, 16]], tip: '怨靈與狼騎士都很快，別讓後排被切開。' },
    { n: '雨夜砲擊', b: 6500, e: [['l', 'p_cannon', 2, -10, 34, 20], ['p', 'm_tesla', 0, 30], ['l', 'p_musket', 8, 0, 22]], rule: { time: 60 }, tip: '60 秒內拆掉所有砲台。在泥水裡衝鋒很花時間。' },
    { n: '雜牌軍', b: 6000, e: [['l', 'y_boxer', 4, 0, 16, 4], ['l', 'j_monk', 4, 0, 18, 4], ['l', 'b_javelin', 6, 0, 24], ['l', 'a_appr', 6, 0, 28], ['p', 'd_carpet', 0, 34]], rule: { perType: 2 }, tip: '每種兵種最多 2 個，對上一支什麼都有的雜牌軍。' },
    { n: '沼澤之王', b: 12000, boss: true, e: [['p', 's_abom', 0, 26], ['p', 'y_teddy', -16, 28], ['p', 'f_giant', 16, 28], ['l', 's_necro', 2, 0, 36, 14], ['b', 's_skel', 10, 2, 0, 18]], rule: { reinf: [{ t: 30, msg: '沼澤深處又爬出一群亡者！', e: [['b', 's_skel', 12, 2, 0, 38]] }] }, tip: '三個巨人、兩位亡靈法師，還有源源不絕的骷髏。' },
  ] },
  { id: 'w13', name: '烽火要塞', map: 'grass', foe: null, unlock: null, levels: [
    { n: '攻城入門', b: 2500, rule: { target: { u: 'o_keep', x: 0, z: 28 } }, e: [['o', 'o_palisade', 0, 28, 10, 'o_gate'], ['l', 'i_archer', 4, 0, 33, 3], ['l', 'i_peasant', 8, 0, 14]], tip: '打倒敵方主堡就獲勝。木柵欄會擋路，可以從城門或拆牆進去。' },
    { n: '守住村莊', b: 1800, map: 'grass', rule: { vip: { u: 'o_keep', x: 0, z: -30 }, build: ['o_palisade', 'o_barrel'], survive: 60, reinf: [{ t: 20, msg: '第二波野豬騎手衝過來了！', e: [['l', 't_boar', 4, 0, 38, 4]] }, { t: 40, msg: '長毛象來了！', e: [['p', 't_mammoth', 0, 40]] }] }, e: [['b', 't_club', 10, 2, 0, 20], ['l', 't_sling', 8, 0, 28]], tip: '保護主堡 60 秒。這關可以蓋木柵欄和炸藥桶，敵人沒事做時會直接衝向主堡。' },
    { n: '箭塔林立', b: 4500, rule: { target: { u: 'o_keep', x: 0, z: 34 } }, e: [['l', 'o_wall', 9, -16.8, 18], ['p', 'o_gate', 0, 18], ['l', 'o_wall', 9, 16.8, 18], ['l', 'o_tower', 3, 0, 24, 14], ['l', 'i_archer', 6, 0, 28, 3], ['l', 'i_knight', 3, 0, 12, 4]], tip: '一整排石牆和三座箭塔。攻城器械打建築有加成。' },
    { n: '夜半敲門', b: 3200, map: 'grave', rule: { vip: { u: 'o_keep', x: 0, z: -32 }, build: ['o_palisade', 'o_tower', 'o_barrel'], survive: 75, reinf: [{ t: 18, e: [['b', 's_skel', 12, 2, -20, 38]] }, { t: 36, e: [['b', 's_skel', 12, 2, 20, 38]] }, { t: 54, msg: '吸血伯爵親自出馬！', e: [['l', 's_vamp', 2, 0, 40, 8], ['l', 's_wraith', 4, 0, 36, 6]] }] }, e: [['b', 's_skel', 12, 2, 0, 20], ['l', 's_archer', 8, 0, 28]], tip: '亡者整夜都會來敲門。蓋箭塔和柵欄，撐過 75 秒。' },
    { n: '城門攻防', b: 5500, map: 'river', rule: { target: { u: 'o_keep', x: 0, z: 27 } }, e: [['o', 'o_wall', 0, 27, 12, 'o_gate'], ['l', 'o_tower', 2, 0, 27, 12], ['b', 'b_hoplite', 4, 2, 0, 10], ['l', 'b_javelin', 6, 0, 30, 2.5]], tip: '方陣盾兵守在城門外，標槍手躲在城牆後面。' },
    { n: '炸藥陷阱', b: 3000, map: 'fjord', rule: { vip: { u: 'o_keep', x: 0, z: -32 }, build: ['o_palisade', 'o_barrel'], survive: 60, allies: [['l', 'o_barrel', 5, 0, -18, 6]] }, e: [['b', 'f_berserk', 8, 2, 0, 18], ['l', 'f_wolf', 4, 0, 30, 6]], tip: '已經幫你埋了五個炸藥桶。狂戰士衝過來時，讓他們一起飛上天。' },
    { n: '雙層城牆', b: 7500, map: 'desert', rule: { target: { u: 'o_keep', x: 0, z: 27 } }, e: [['o', 'o_wall', 0, 27, 7, 'o_gate'], ['o', 'o_palisade', 0, 27, 13, 'o_gate'], ['l', 'o_tower', 2, 0, 27, 20], ['l', 'd_dart', 8, 0, 18], ['l', 'd_fire', 3, 0, 22, 5], ['b', 'd_scim', 6, 2, 0, 9]], tip: '外圈是木柵欄、內圈是石牆，主堡藏在最裡面。' },
    { n: '圍城', b: 4000, map: 'storm', rule: { vip: { u: 'o_keep', x: 0, z: -32 }, survive: 90, allies: [['o', 'o_palisade', 0, -32, 9, 'o_gate', 0], ['l', 'o_tower', 2, 0, -32, 10]] }, e: [['l', 'p_cannon', 2, 0, 34, 20], ['l', 'p_musket', 10, 0, 22], ['l', 'p_grenade', 4, 0, 26, 4], ['l', 'p_hussar', 4, 0, 16, 6]], tip: '敵人帶了加農砲來圍城。主堡周圍已經有柵欄和兩座箭塔，撐過 90 秒。' },
    { n: '奪旗', b: 6500, map: 'bamboo', rule: { target: { u: 'o_keep', x: 0, z: 34 }, time: 80 }, e: [['l', 'o_wall', 7, -13.8, 22], ['p', 'o_gate', 0, 22], ['l', 'o_wall', 7, 13.8, 22], ['l', 'o_tower', 4, 0, 28, 10], ['l', 'j_monk', 6, 0, 16, 3], ['l', 'j_repeater', 6, 0, 30]], tip: '80 秒內拆掉敵方主堡。' },
    { n: '烽火連天', b: 13000, boss: true, rule: { target: { u: 'o_keep', x: 0, z: 28 }, reinf: [{ t: 40, msg: '敵方援軍從側翼趕來解圍！', e: [['b', 'i_knight', 3, 2, 36, 4, 3], ['b', 'f_berserk', 3, 2, -36, 4, 3]] }] }, e: [['o', 'o_wall', 0, 28, 14, 'o_gate'], ['p', 'o_tower', -9, 22], ['p', 'o_tower', 9, 22], ['p', 'o_tower', -9, 34], ['p', 'o_tower', 9, 34], ['p', 'j_general', 0, 7], ['p', 'f_giant', 0, 36], ['l', 'i_archer', 8, 0, 34], ['l', 'p_musket', 4, 0, 19, 3], ['b', 'b_hoplite', 5, 2, 0, 10]], tip: '最大的一座要塞，有大將軍守門、冰霜巨人坐鎮。40 秒後敵方援軍還會從兩翼殺到。' },
  ] },
  { id: 'w11', name: '群英競技場', map: 'arena', foe: null, unlock: null, levels: [
    { n: '單挑', b: 3000, rule: { max: 1 }, e: [['p', 'b_colossus', 0, 20]], tip: '只能派出一個單位，跟青銅巨像一對一。' },
    { x: 7, n: '二對二', b: 6000, rule: { max: 2 }, e: [['p', 'j_general', -6, 20], ['p', 'f_giant', 6, 22]], tip: '只能派出兩個單位，對上大將軍和冰霜巨人。' },
    { n: '騎兵大會戰', b: 8000, rule: { only: ['mount', 'beast'] }, e: [['l', 'i_lancer', 4, -14, 28, 3.5], ['l', 'p_hussar', 4, 14, 28, 3.5], ['l', 'f_wolf', 4, 0, 34, 3]], tip: '只能使用騎兵與巨獸。' },
    { n: '沼澤箭雨', b: 8000, map: 'swamp', rule: { noRanged: true }, e: [['l', 'i_archer', 12, 0, 26], ['l', 'j_repeater', 10, 0, 30], ['l', 's_archer', 10, 0, 34]], tip: '禁止遠程。在泥水裡衝刺要花不少時間。' },
    { x: 8, n: '百人斬', b: 4000, e: [['b', 's_skel', 20, 5, 0, 24]], rule: { survive: 60 }, tip: '一百個骷髏兵包圍了競技場，撐過 60 秒。' },
    { n: '守護國王', b: 7000, rule: { vip: { u: 'i_king', x: 0, z: -32 } }, e: [['b', 'f_berserk', 4, 2, -16, 20], ['b', 'd_scim', 4, 2, 16, 20], ['l', 'j_ninja', 4, 0, 30, 6]], tip: '國王必須活下來，他倒下就算失敗。' },
    { n: '窮人的戰爭', b: 6000, rule: { maxCost: 200 }, e: [['p', 'm_mech', 0, 24], ['p', 'm_tank', 0, 34]], tip: '只能使用 200 金幣以下的單位。' },
    { x: 9, n: '倒數計時', b: 8000, e: [['l', 'i_knight', 4, 0, 16, 3], ['l', 'p_musket', 6, 0, 24], ['l', 'f_wolf', 4, 0, 30, 4], ['p', 'a_arch', 0, 36]], rule: { time: 40 }, tip: '40 秒內解決全部敵人，包括躲在最後面的大法師。' },
    { x: 10, n: '全明星賽', b: 12000, e: [['p', 'i_king', -16, 22], ['p', 'j_general', -6, 22], ['p', 'f_giant', 6, 24], ['p', 'd_djinn', 16, 30], ['p', 's_vamp', 0, 18], ['p', 'a_arch', 0, 36]], rule: { perType: 1 }, tip: '每種兵種只能放 1 個，對上各陣營的明星。' },
    { n: '終極亂鬥', b: 20000, boss: true, e: [['p', 'i_king', -20, 26], ['p', 'j_general', 20, 26], ['l', 'i_knight', 6, 0, 16, 3], ['l', 'f_berserk', 8, 0, 19], ['l', 'p_musket', 10, 0, 30], ['l', 'a_pyro', 3, 0, 36, 10], ['p', 'b_colossus', 0, 26]] },
  ] },
];

// 由自動對戰模擬算出的預算與星級門檻（見 tools/balance.md）
// 每關的 [預算, ★★ 門檻, ★★★ 門檻]：用自動對戰模擬找出最省錢的單一兵種解法後校準
const TUNE = {
  'w1-1': [650, 580, 500],
  'w1-2': [950, 830, 720],
  'w1-3': [1750, 1510, 1310],
  'w1-4': [2300, 2020, 1760],
  'w1-5': [3350, 2920, 2540],
  'w1-6': [3850, 3370, 2930],
  'w1-7': [1900, 1640, 1430],
  'w1-8': [3200, 2780, 2420],
  'w1-9': [1200, 1020, 770],
  'w1-10': [2750, 2390, 2080],
  'w2-1': [2000, 1600, 1100],
  'w2-2': [2600, 2210, 1850],
  'w2-3': [2800, 2400, 2090],
  'w2-4': [5500, 4810, 4180],
  'w2-5': [4500, 3830, 2660],
  'w2-6': [7550, 6580, 5720],
  'w2-7': [2450, 2130, 1850],
  'w2-8': [5650, 4930, 4290],
  'w2-9': [4150, 3610, 3140],
  'w2-10': [4850, 4260, 3700],
  'w3-1': [2550, 2170, 1870],
  'w3-2': [3500, 2080, 1430],
  'w3-3': [3800, 3290, 2860],
  'w3-4': [5000, 3520, 2420],
  'w3-5': [5500, 4680, 3740],
  'w3-6': [7500, 5200, 3580],
  'w3-7': [3000, 2550, 2150],
  'w3-8': [5400, 4730, 4110],
  'w3-9': [5500, 4810, 4180],
  'w3-10': [6100, 5310, 4620],
  'w4-1': [2800, 2380, 1760],
  'w4-2': [6050, 5290, 4600],
  'w4-3': [4800, 4080, 3520],
  'w4-4': [6900, 6010, 5230],
  'w4-5': [7000, 5950, 5150],
  'w4-6': [9650, 8420, 7320],
  'w4-7': [3000, 1760, 1210],
  'w4-8': [4950, 4300, 3740],
  'w4-9': [4950, 4300, 3740],
  'w4-10': [8500, 7410, 6440],
  'w5-1': [3500, 1410, 970],
  'w5-2': [5000, 1760, 1210],
  'w5-3': [5500, 3040, 2090],
  'w5-4': [6650, 5820, 5060],
  'w5-5': [7000, 3520, 2420],
  'w5-6': [10000, 8320, 5720],
  'w5-7': [4000, 3400, 2420],
  'w5-8': [4500, 2110, 1450],
  'w5-9': [6100, 5310, 4620],
  'w5-10': [4500, 3520, 2420],
  'w6-1': [3000, 2240, 1540],
  'w6-2': [4000, 2560, 1760],
  'w6-3': [2200, 700, 480],
  'w6-4': [6000, 2560, 1760],
  'w6-5': [7500, 4030, 2770],
  'w6-6': [9500, 4160, 2860],
  'w6-7': [3600, 3060, 2150],
  'w6-8': [5000, 4240, 2920],
  'w6-9': [2100, 670, 460],
  'w6-10': [5500, 2560, 1760],
  'w7-1': [1900, 610, 420],
  'w7-2': [3500, 2080, 1430],
  'w7-3': [4500, 1900, 1310],
  'w7-4': [5500, 2720, 1870],
  'w7-5': [7500, 5440, 3740],
  'w7-6': [10000, 8500, 6050],
  'w7-7': [3000, 1820, 1250],
  'w7-8': [3200, 1410, 970],
  'w7-9': [3500, 2240, 1540],
  'w7-10': [4500, 3830, 3250],
  'w8-1': [1800, 580, 400],
  'w8-2': [6000, 2240, 1540],
  'w8-3': [5700, 1820, 1250],
  'w8-4': [7500, 6380, 5060],
  'w8-5': [10000, 5120, 3520],
  'w8-6': [13900, 12140, 10560],
  'w8-7': [3500, 1150, 790],
  'w8-8': [4500, 2240, 1540],
  'w8-9': [5000, 4160, 2860],
  'w8-10': [9000, 7650, 5720],
  'w9-1': [3300, 1060, 730],
  'w9-2': [6000, 3520, 2420],
  'w9-3': [7000, 3200, 2200],
  'w9-4': [8000, 4160, 2860],
  'w9-5': [9000, 5200, 3580],
  'w9-6': [13000, 4160, 2860],
  'w9-7': [4000, 3200, 2200],
  'w9-8': [5000, 3040, 2090],
  'w9-9': [5000, 4250, 3520],
  'w9-10': [7250, 6320, 5500],
  'w10-1': [1900, 610, 420],
  'w10-2': [3750, 1200, 830],
  'w10-3': [3250, 1040, 720],
  'w10-4': [5000, 2020, 1390],
  'w10-5': [9000, 4160, 2860],
  'w10-6': [11000, 5120, 3520],
  'w10-7': [3000, 1200, 830],
  'w10-8': [3500, 1200, 830],
  'w10-9': [5500, 4560, 3140],
  'w10-10': [6000, 5060, 3480],
  'w11-1': [3750, 3290, 2860],
  'w11-2': [12250, 10700, 9300],
  'w11-3': [7700, 2460, 1690],
  'w11-4': [7000, 2240, 1540],
  'w11-5': [13500, 11780, 10240],
  'w11-6': [20000, 17000, 14080],
  'w11-7': [6000, 3040, 2090],
  'w11-8': [3250, 1040, 720],
  'w11-9': [11150, 9720, 8450],
  'w11-10': [13000, 11340, 9860],
  'w12-1': [2800, 1220, 840],
  'w12-2': [3500, 2980, 2150],
  'w12-3': [4000, 3200, 2200],
  'w12-4': [4000, 3400, 2860],
  'w12-5': [7000, 5460, 3750],
  'w12-6': [4000, 3360, 2310],
  'w12-7': [5000, 4160, 2860],
  'w12-8': [6500, 5120, 3520],
  'w12-9': [6000, 5100, 3980],
  'w12-10': [12000, 9600, 6600],
  'w13-1': [2500, 1220, 840],
  'w13-2': [2850, 2470, 2150],
  'w13-3': [6400, 5570, 4840],
  'w13-4': [3200, 2240, 1540],
  'w13-5': [5500, 4160, 2860],
  'w13-6': [3250, 2850, 2480],
  'w13-7': [7500, 4160, 2860],
  'w13-8': [4000, 3040, 2090],
  'w13-9': [7550, 6580, 5720],
  'w13-10': [16950, 14800, 12870]
};

// 給每關一個固定 id 並預先算好敵軍。
// 原本的關卡依出現順序編號，後來加入的關卡用 x 指定編號，這樣舊存檔的進度不會錯位。
WORLDS.forEach((w, wi) => {
  let k = 0;
  w.levels.forEach((l, li) => {
    const num = l.x || ++k, wn = Number(w.id.slice(1));
    l.id = w.id + '-' + num; l.wi = wi; l.li = li; l.map = l.map || w.map;
    const seed = (wn - 1) * 31 + (num - 1) * 7 + 1;
    l.army = buildArmy(l.e, seed);
    const r = l.rule || {};
    l.allies = r.allies ? buildArmy(r.allies, seed + 3) : [];
    l.reinf = (r.reinf || []).map((w2, i) => ({ t: w2.t, msg: w2.msg, army: buildArmy(w2.e, seed + 11 + i) })).sort((p, q) => p.t - q.t);
    l.enemyCost = armyCost(l.army.filter(e => UNITS[e.u].ai !== 'none')) + l.reinf.reduce((a, w2) => a + armyCost(w2.army), 0);
  const t = TUNE[l.id];
  if (t) { l.b = t[0]; l.s2 = t[1]; l.s3 = t[2]; }
  else { l.s2 = Math.round(l.b * 0.85 / 10) * 10; l.s3 = Math.round(l.b * 0.65 / 10) * 10; }
  });
});
const ALL_LEVELS = WORLDS.flatMap(w => w.levels);
const TOTAL_STARS = ALL_LEVELS.length * 3;
function bossOf(w) { return w.levels[w.levels.length - 1]; }
function levelById(id) { return ALL_LEVELS.find(l => l.id === id); }

const START_FACTIONS = ['tribe', 'iron'];

// ── 無盡模式：每一波敵軍隨機生成，預算逐漸增加 ──
function endlessWave(n, factionsPool) {
  const rnd = mulberry(1000 + n * 977);
  const budget = 700 + n * 520 + n * n * 30;
  const fpool = factionsPool.length ? factionsPool : FACTIONS.filter(f => !f.special).map(f => f.id);
  const fA = fpool[Math.floor(rnd() * fpool.length)], fB = fpool[Math.floor(rnd() * fpool.length)];
  const pool = factionUnits(fA).concat(factionUnits(fB)).filter(u => u.cost <= budget * 0.6);
  const army = []; let spent = 0, guard = 0;
  const groups = [];
  while (spent < budget * 0.92 && guard++ < 40) {
    const u = pool[Math.floor(rnd() * pool.length)];
    if (!u) break;
    let cnt = Math.max(1, Math.min(14, Math.floor((budget * (0.15 + rnd() * 0.25)) / u.cost)));
    if (spent + u.cost * cnt > budget) cnt = Math.floor((budget - spent) / u.cost);
    if (cnt <= 0) continue;
    groups.push({ u, cnt }); spent += u.cost * cnt;
  }
  // 近戰排前面、遠程與器械排後面
  groups.sort((a, b) => (a.u.ranged ? 1 : 0) + (a.u.kind === 'mach' ? 1 : 0) - (b.u.ranged ? 1 : 0) - (b.u.kind === 'mach' ? 1 : 0));
  let z = 12;
  for (const g of groups) {
    const sp = unitSpacing(g.u.id), cols = Math.min(g.cnt, Math.floor(60 / sp)), rows = Math.ceil(g.cnt / cols);
    let placed = 0;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols && placed < g.cnt; c++, placed++)
      army.push({ u: g.u.id, x: (c - (Math.min(cols, g.cnt - r * cols) - 1) / 2) * sp, z: Math.min(40, z + r * sp) });
    z = Math.min(38, z + rows * sp + 1);
  }
  return { army, cost: armyCost(army), budget: Math.round(armyCost(army) * 1.05 / 50) * 50 + 300, factions: [fA, fB] };
}

// ── 隨機軍隊（沙盒與主選單背景用） ──
function randomArmy(budget, side, seed, fpool) {
  const rnd = mulberry(seed);
  const pool = (fpool ? UNIT_LIST.filter(u => fpool.includes(u.f)) : UNIT_LIST).filter(u => !u.hidden && !u.struct && u.cost <= budget * 0.5);
  const out = []; let spent = 0, g = 0;
  while (spent < budget && g++ < 30) {
    const u = pool[Math.floor(rnd() * pool.length)];
    const n = Math.max(1, Math.min(10, Math.floor(budget * 0.2 / u.cost)));
    const cx = (rnd() - 0.5) * 50, cz = (12 + rnd() * 24) * side;
    for (let i = 0; i < n && spent + u.cost <= budget * 1.05; i++) {
      out.push({ u: u.id, x: cx + (i - n / 2) * unitSpacing(u.id), z: cz });
      spent += u.cost;
    }
  }
  return out;
}
