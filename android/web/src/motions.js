// 內建動作庫（assets/motions/ 底下的 VMD）的中繼資料。
// VMD 檔不隨原始碼散布；有放進 APK 時才會出現。
// 已知檔名會套上中文名稱、圖示、表情（VMD 本身沒有表情軌）與台詞。

/** 檔名（不含副檔名）→ 動作資訊 */
export const KNOWN = {
  少女低头害羞看左下: { key: 'shy', label: '害羞', icon: '😳', expr: { 恥ずかしい: 1, なごみ: 0.6, ω: 0.5 }, line: ['不、不要一直看啦…', '……（臉紅）'] },
  少女低头郁闷: { key: 'gloomy', label: '鬱悶', icon: '😞', expr: { 困る: 1, じと目: 0.5, 口角下げ: 0.6 }, line: ['唉……', '有點失落…'] },
  少女双手思考: { key: 'think', label: '思考', icon: '🤔', expr: { 困る: 0.5, 口横狭め: 0.4 }, eyes: 0.15, line: ['嗯……讓我想想', '這個嘛……'] },
  少女双手握拳惊前倾: { key: 'surprise', label: '驚訝', icon: '😲', expr: { びっくり: 1, お: 0.6, 上: 0.5 }, line: ['欸？！', '真的嗎！'] },
  少女双手格挡惊拒绝: { key: 'refuse', label: '拒絕', icon: '🙅', expr: { 困る: 1, びっくり: 0.4, い: 0.4 }, line: ['不、不行！', '等一下啦！'] },
  少女右手前递: { key: 'give', label: '遞給你', icon: '🎁', expr: { にこり: 1, 笑い: 0.4, ω: 0.4 }, line: ['這個給你～', '請收下吧'] },
  少女右手摊手一下: { key: 'shrug', label: '攤手', icon: '🤷', expr: { 困る: 0.6, にこり: 0.4, 口角上げ: 0.4 }, line: ['我也沒辦法呀', '就是這樣囉'] },
  少女右手放胸口: { key: 'heart', label: '撫胸', icon: '🤍', expr: { にこり: 0.8, なごみ: 0.5 }, line: ['謝謝你一直陪著我', '心裡暖暖的'] },
  少女左手摊手两下: { key: 'shrug2', label: '你看～', icon: '👐', expr: { にこり: 1, あ: 0.3 }, line: ['你看你看～', '就是這樣～'] },
};

/** 當作待機基準姿勢的檔名（依序嘗試） */
export const STAND_POSES = ['少女初始站立'];
/** 不放進選單的檔名（基準姿勢等） */
const NOT_GESTURE = /初始站立|初始姿势|回正/;

export const CREDITS = {
  RKBei: '動作：RK贝今天也很快乐（MiaoBox 動作庫，僅限個人非商業使用）',
};

const stem = (p) => p.split('/').pop().replace(/\.vmd$/i, '');

/** 由檔案路徑建立內建動作清單 */
export function builtinMotions(paths) {
  return paths
    .filter((p) => /\.vmd$/i.test(p))
    .map((p) => {
      const s = stem(p);
      return {
        id: 'builtin:' + p,
        path: p,
        folder: p.includes('/') ? p.split('/')[0] : '',
        ...describeMotion(s),
        builtin: true,
      };
    });
}

/** 依檔名套上中文名稱、圖示等（使用者自己導入、檔名相同的動作也適用，例如網頁版） */
export function describeMotion(name) {
  const k = KNOWN[name];
  return { name, label: k ? k.label : name, icon: k ? k.icon : '🎞', meta: k || null, gesture: !NOT_GESTURE.test(name) };
}

/** 預設加入選單 / 自動動作的內建動作 */
export function defaultGestures(list) {
  return list.filter((m) => m.meta).map((m) => m.id);
}
