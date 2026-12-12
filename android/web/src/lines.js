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
  action: {
    wave: '嗨～', nod: '嗯嗯！', tilt: '咦？', bow: '請多指教', jump: '嘿咻！', spin: '轉一圈～',
    stretch: '嗯——伸個懶腰', shy: '不、不要一直看啦…', dance: '啦啦啦♪',
  },
  battery: {
    low: (n) => `電量只剩 ${n}% 了，記得充電喔`,
    connected: () => pick(['開始充電了～', '補充能量中…']),
    disconnected: () => pick(['充好了嗎？', '拔掉電源了呢']),
    full: () => '電充滿了！',
  },
  hourly: (hr) => `現在 ${hr} 點囉` + (hr === 12 ? '，該吃午飯了' : hr >= 23 || hr < 5 ? '，早點休息吧' : ''),
};

export { pick };
