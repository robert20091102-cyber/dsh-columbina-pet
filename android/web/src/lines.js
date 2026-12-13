// 桌寵的對話氣泡台詞（原創通用台詞，非遊戲內台詞）。
const pick = (arr) => arr[(Math.random() * arr.length) | 0];

export function greeting(date = new Date()) {
  const hr = date.getHours();
  if (hr < 5) return pick(['這麼晚了，還不睡嗎？', '夜深了…要早點休息喔']);
  if (hr < 11) return pick(['早安～今天也要加油喔', '早安，睡得好嗎？']);
  if (hr < 14) return pick(['午安～吃過飯了嗎？', '中午了，休息一下吧']);
  if (hr < 18) return pick(['下午好～', '下午也一起努力吧']);
  if (hr < 23) return pick(['晚上好～', '今天辛苦了']);
  return pick(['很晚了，早點睡吧', '還在忙嗎？別太累了']);
}

/** 自訂台詞可以選的場合（key 對應下面 LINES 的分類；chat、app、greet 另外處理） */
export const LINE_KINDS = [
  ['tap', '點一下'],
  ['pat', '摸頭'],
  ['chat', '隨機閒聊'],
  ['greet', '打招呼（開啟桌寵時）'],
  ['held', '被拿起來'],
  ['thrown', '被甩出去'],
  ['land', '落地'],
  ['walk', '散步'],
  ['sleep', '要睡覺時'],
  ['wake', '被吵醒'],
  ['lonely', '很久沒理她'],
  ['app', '開啟其他 App'],
];

/** 自訂台詞中，這個場合、這個角色能用的（通用 + 綁定此角色）；「開啟其他 App」只算沒指定 App 的 */
export function customLinesFor(list, kind, modelId) {
  return (list || []).filter((c) => c && c.text && c.when === kind && (!c.model || c.model === modelId) && !(kind === 'app' && c.app)).map((c) => c.text);
}

/** 「開啟其他 App」的台詞可以指定 App 類型（c.app = {kind}）或某個 App（c.app = {pkg, label}） */
export const APP_KIND_NAMES = [
  ['home', '回到桌面'],
  ['genshin', '原神'],
  ['game', '遊戲'],
  ['chat', '聊天通訊'],
  ['video', '影片'],
  ['music', '音樂'],
  ['social', '社群'],
  ['browser', '瀏覽器'],
  ['shop', '購物'],
  ['mail', '郵件'],
  ['maps', '地圖、交通'],
  ['camera', '相機'],
  ['photos', '相簿'],
  ['note', '工作、筆記、行事曆'],
  ['news', '新聞'],
  ['settings', '系統設定'],
];

/** 依套件名稱與 Android 的 App 類型判斷是哪一類 App（null = 其他） */
export function appKindOf({ pkg = '', cat = -1, home = false }) {
  if (home) return 'home';
  return (APP_KINDS.find(([, re]) => re.test(pkg)) || [BY_CAT[cat]])[0] || null;
}

/** 這次開啟的 App 可以用的自訂台詞：指定這個 App 的、指定這類 App 的、沒指定的（回到桌面不算「開啟 App」） */
export function customAppLines(list, m, modelId) {
  const ok = (c) => c && c.text && c.when === 'app' && (!c.model || c.model === modelId);
  const kind = appKindOf(m);
  const all = (list || []).filter(ok);
  return {
    byPkg: all.filter((c) => c.app && c.app.pkg && c.app.pkg === m.pkg).map((c) => c.text),
    byKind: all.filter((c) => c.app && c.app.kind && c.app.kind === kind).map((c) => c.text),
    any: m.home ? [] : all.filter((c) => !c.app).map((c) => c.text),
  };
}

/** 自訂台詞指定的 App 說明（列表顯示用） */
export function appTargetName(app) {
  if (!app) return '任何 App';
  if (app.pkg) return '「' + (app.label || app.pkg) + '」';
  const k = APP_KIND_NAMES.find(([key]) => key === app.kind);
  return k ? (app.kind === 'home' ? k[1] : k[1] + '類 App') : '某類 App';
}

export const LINES = {
  tap: ['嗯？', '怎麼了？', '有什麼事嗎？', '要陪我玩嗎？', '♪～', '在這裡喔'],
  pat: ['嘿嘿…', '再摸一下也可以喔', '好舒服～', '……（瞇眼）'],
  held: ['要帶我去哪裡？', '哇，好高！', '輕一點喔…'],
  thrown: ['哇啊——！', '呀——！', '飛起來了！'],
  land: ['嗚…好暈…', '安全著陸！', '下次輕一點嘛…'],
  wake: ['唔…早安…', '我、我沒有睡著喔', '……嗯？'],
  lonely: ['好無聊…陪我玩嘛', '在忙嗎？', '……（看著你）'],
  sleep: ['Zzz…', '有點睏了…'],
  walk: ['去那邊看看～', '散步散步～', '♪'],
  action: { tilt: '咦？', jump: '嘿咻～' }, // VMD 手勢的台詞在 motions.js
  battery: {
    low: (n) => `電量只剩 ${n}% 了，記得充電喔`,
    connected: () => pick(['開始充電了～', '補充能量中…']),
    disconnected: () => pick(['充好了嗎？', '拔掉電源了呢']),
    full: () => '電充滿了！',
  },
  hourly: (hr) => `現在 ${hr} 點囉` + (hr === 12 ? '，該吃午飯了' : hr >= 23 || hr < 5 ? '，早點休息吧' : ''),
};

/**
 * 開啟其他 App 時的反應：依套件名稱與 Android 的 App 類型分類，回傳 { line, act }（null = 不反應）。
 * act：'jump' 跳一下、'gesture:鍵' 做動作庫的手勢、'tap' 換個表情看過來。
 * cat：ApplicationInfo.category（0 遊戲、1 音樂、2 影片、3 圖片、4 社群、5 新聞、6 地圖、7 工作）。
 */
const APP_KINDS = [
  ['genshin', /genshin|yuanshen/i],
  ['camera', /camera|snapchat|b612|snow|ulike/i],
  ['chat', /whatsapp|telegram|line\.android|naver\.line|jp\.naver|messenger|orca|discord|tencent\.mm|kakao|slack|messaging|\.mms|signal|teams|wechat/i],
  ['video', /youtube|netflix|bilibili|twitch|disney|hbo|primevideo|viu|iqiyi|tiktok|musically|ss\.android\.ugc/i],
  ['music', /spotify|music|kkbox|soundcloud|podcast/i],
  ['browser', /chrome|browser|firefox|mozilla|opera|brave|sbrowser|duckduckgo|edge/i],
  ['social', /instagram|facebook|katana|twitter|threads|reddit|plurk|dcard|weibo|xiaohongshu|xhs/i],
  ['shop', /shopee|momo|amazon|taobao|pchome|coupang|rakuten|aliexpress|temu|shein/i],
  ['mail', /gmail|mail|outlook/i],
  ['maps', /maps|uber|waze|navi|transit/i],
  ['photos', /photos|gallery|album/i],
  ['note', /notes|keep|docs|sheets|word|excel|office|notion|evernote|calendar/i],
  ['settings', /\.settings$/i],
];
const BY_CAT = { 0: 'game', 1: 'music', 2: 'video', 3: 'photos', 4: 'social', 5: 'news', 6: 'maps', 7: 'note' };
const APP_LINES = {
  genshin: { act: 'gesture:heart', lines: ['要去提瓦特了嗎？', '那邊的月亮…今天也很漂亮吧', '一起去冒險嗎？'] },
  game: { act: 'jump', lines: ['要玩遊戲嗎？加油！', '我在旁邊幫你加油～', '輸了也不可以生氣喔'] },
  camera: { act: 'tap', lines: ['要拍照嗎？我也要入鏡！', '笑一個～'] },
  chat: { act: 'tap', lines: ['在跟誰聊天呢？', '有人傳訊息給你嗎？'] },
  video: { act: 'tap', lines: ['要看什麼？我也想看～', '一起看吧！'] },
  music: { act: 'tap', lines: ['在聽什麼歌呀？', '♪～我也想聽'] },
  browser: { act: 'tap', lines: ['在查什麼呢？', '要找什麼？'] },
  social: { act: 'tap', lines: ['有什麼新鮮事嗎？', '滑太久眼睛會累喔'] },
  shop: { act: 'gesture:think', lines: ['又要買東西了嗎？', '這個…真的需要嗎？'] },
  mail: { act: 'tap', lines: ['有新信件嗎？'] },
  maps: { act: 'tap', lines: ['要出門嗎？路上小心', '要去哪裡呀？'] },
  photos: { act: 'tap', lines: ['在看照片嗎？讓我也看看', '有我的照片嗎？'] },
  note: { act: 'tap', lines: ['工作辛苦了', '要記得休息喔'] },
  news: { act: 'tap', lines: ['今天有什麼新聞呢？'] },
  settings: { act: 'tap', lines: ['要調整什麼嗎？'] },
};
export function appReaction({ pkg = '', label = '', cat = -1, home = false }) {
  if (home) return Math.random() < 0.3 ? { act: 'tap', line: pick(['回來了～', '歡迎回來']) } : null;
  const kind = appKindOf({ pkg, cat });
  const r = kind && APP_LINES[kind];
  if (r) return { act: r.act, line: pick(r.lines) };
  // 其他 App：不是每次都說話
  if (!label || Math.random() < 0.6) return null;
  return { act: 'tap', line: pick([`打開「${label}」了呢`, `「${label}」？`]) };
}

export { pick };
