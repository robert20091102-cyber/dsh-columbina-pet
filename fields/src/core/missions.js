// 每張場地的規則差異。共用讀取器只讀這份與 fields.json。
export const MISSIONS = {
  pump: {
    place: '北渠', goal: '找到 A、B 兩位工人，送他們到橘燈下的出口',
    brief: '兩座泵體互相遮擋，工人被鎖在泵後。水很淺，看水花就知道誰在動。',
    enemy: 'nyx', iris: true, wet: true,
    objs: [
      { key: 'A', kind: 'worker', name: '工人 A', verb: '鬆開手鎖' },
      { key: 'B', kind: 'worker', name: '工人 B', verb: '鬆開手鎖' },
    ],
  },
  works: {
    place: '北區', goal: '取回庫房 B 的校準器',
    brief: '西側電箱能開中央捲門走近路；繞過南面壓床也到得了。',
    enemy: 'guard',
    objs: [
      { key: 'A', kind: 'power', name: '電箱', verb: '送電', revisitVerb: '檢查供電', optional: true },
      { key: 'B', kind: 'pickup', name: '校準器', verb: '取下校準器' },
    ],
  },
  farm: {
    place: '七巷', goal: '接通 A、B 兩端的灌溉閥，再到 C 啟動噴灌',
    brief: '高苗架切成三條走道。抬頭跟著紅、藍水管走。',
    enemy: 'guard',
    objs: [
      { key: 'A', kind: 'valve', name: '紅管閥', verb: '接通紅管' },
      { key: 'B', kind: 'valve', name: '藍管閥', verb: '接通藍管' },
      { key: 'C', kind: 'master', name: '噴灌總閥', verb: '啟動噴灌', needs: ['A', 'B'], wait: '兩端水管還沒都接通' },
    ],
  },
  scrap: {
    place: '外環', goal: '操作吊車移開北路貨櫃，再到 B 掛上回收標記',
    brief: '吊車把貨櫃吊到南側空格。中段一直有路可以橫過去。',
    enemy: 'guard', lockedUntilBase: true,
    objs: [
      { key: 'A', kind: 'crane', name: '吊車操作台', verb: '啟動吊車' },
      { key: 'B', kind: 'mark', name: '回收點', verb: '掛上回收標記', needs: ['A'], wait: '北路貨櫃還沒移開，回收車進不來' },
    ],
  },
};
export const DATA_ONLY = ['platform', 'bamboo'];
export const MECHS = {
  frame: { name: '自製 Frame', eye: 1.65, r: 0.65, hp: 100, accel: 32 },
  heavy: { name: '重型搬運機', eye: 2.15, r: 1.15, hp: 160, accel: 14 },
};
export const SQUAD = [
  { id: 'rin', name: 'Rin', mark: '╱', slot: [-4, 0], role: 'slash' },
  { id: 'bastion', name: 'Bastion', mark: '■', slot: [4, 0], role: 'shield' },
  { id: 'vesper', name: 'Vesper', mark: '▲', slot: [-2, 2.5], role: 'flank' },
  { id: 'iris', name: 'Iris', mark: '✚', slot: [2, 2.5], role: 'medic' },
];
