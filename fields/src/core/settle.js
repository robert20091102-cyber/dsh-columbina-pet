// 場地 → 經營端：只有五個欄位。場地不碰庫存；去重、首通、獎勵都在經營端。
export const MECH_STATES = ['intact', 'damaged', 'lost'];
const KEYS = ['sortieId', 'mapId', 'success', 'mech', 'rescued'];

export function makeResult({ sortieId, mapId, success, mech, rescued }) {
  if (!sortieId || !mapId) throw new Error('結算缺少出勤編號或地圖 ID');
  if (!MECH_STATES.includes(mech)) throw new Error('機體狀態不合法：' + mech);
  return { sortieId: String(sortieId), mapId: String(mapId), success: !!success, mech, rescued: rescued | 0 };
}

export function newSortieId(prefix = 'test') {
  const b = new Uint8Array(5);
  globalThis.crypto.getRandomValues(b);
  return `${prefix}-${Date.now().toString(36)}-${[...b].map((v) => v.toString(16).padStart(2, '0')).join('')}`;
}

/** 單機測試用的「經營端收帳」替身，示範去重與首通規則。不是正式存檔。 */
export function createLedger(state) {
  const s = Object.assign({ seen: {}, cleared: {}, mechs: { intact: 0, damaged: 0, lost: 0 }, rescued: 0, supply4From: null, baseUnlocked: false }, state);
  return {
    state: s,
    receive(raw) {
      const keys = Object.keys(raw);
      if (keys.length !== KEYS.length || !KEYS.every((k) => keys.includes(k))) return { accepted: false, reason: 'bad-shape', notes: ['欄位不符，拒收'] };
      const r = makeResult(raw);
      if (Object.hasOwn(s.seen, r.sortieId)) return { accepted: false, reason: 'duplicate', notes: ['出勤編號已入帳，這次不重複計算'] };
      s.seen[r.sortieId] = 1;
      s.mechs[r.mech]++; s.rescued += r.rescued;
      const notes = [`機體：${{ intact: '完好', damaged: '受損', lost: '損失' }[r.mech]}`, `救回 ${r.rescued} 人`];
      let firstClear = false;
      if (r.success && !s.cleared[r.mapId]) {
        firstClear = s.cleared[r.mapId] = true;
        notes.push('首通已記錄');
        if (r.mapId === 'pump') notes.push('回家後可選：拆泵芯，或修共用水路');
        if ((r.mapId === 'works' || r.mapId === 'farm') && !s.supply4From) { s.supply4From = r.mapId; notes.push('修配廠與溫室先通獎勵：4 補（只送一次）'); }
      } else if (!r.success) notes.push('撤退：只結算機損與救援');
      return { accepted: true, firstClear, notes };
    },
  };
}
