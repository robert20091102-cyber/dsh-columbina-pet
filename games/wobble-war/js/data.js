// 歪歪大戰場 — 陣營與兵種資料
// 每個兵種只寫和預設不同的欄位；fillDefaults() 會補齊其餘數值。
'use strict';

const TEAM_COLORS = ['#3d7be0', '#e0453d'];
const TEAM_NAMES = ['藍軍', '紅軍'];

const FACTIONS = [
  { id: 'tribe',  name: '石器部族',   color: '#8a5a2b', alt: '#d9b38c', desc: '揮舞棍棒與骨矛的原始部落，便宜、數量多，還有一頭會踩扁一切的長毛象。' },
  { id: 'iron',   name: '鐵騎王國',   color: '#7a8599', alt: '#e8e8e8', desc: '重甲騎士與長弓手組成的封建王國，攻守平衡，國王能鼓舞身邊的部下。' },
  { id: 'bronze', name: '青銅軍團',   color: '#b8860b', alt: '#8b1a1a', desc: '方陣盾兵配上會貫穿敵陣的弩砲，紀律嚴明，還有一尊會走路的銅像。' },
  { id: 'jade',   name: '玉龍王朝',   color: '#2e8b57', alt: '#c0392b', desc: '飛簷走壁的忍者、連發的弩手與一次噴出八枚火箭的火龍車。' },
  { id: 'frost',  name: '霜北掠奪者', color: '#6fa8dc', alt: '#5d4037', desc: '越受傷越兇的狂戰士、騎狼衝鋒，還有能凍住整排敵人的冰霜薩滿。' },
  { id: 'powder', name: '火藥共和國', color: '#1f3a68', alt: '#f2f2f2', desc: '排隊開槍的火槍兵、會滾動的加農砲彈，以及從天而降的熱氣球炸彈。' },
  { id: 'dune',   name: '沙丘蘇丹國', color: '#e0a030', alt: '#6a1b9a', desc: '毒鏢、火瓶與飛毯閃電。巨靈召來的龍捲風會把整支軍隊捲上天。' },
  { id: 'bone',   name: '白骨軍團',   color: '#4a235a', alt: '#e8e4d8', desc: '便宜到不像話的骷髏海，亡靈法師會不斷召喚援軍，巨像倒下時還會散出一堆骷髏。' },
  { id: 'steam',  name: '蒸汽工會',   color: '#b87333', alt: '#3b3b3b', desc: '扳手修機器、坦克轟陣地、特斯拉線圈電成一串。最貴，也最硬。' },
  { id: 'arcane', name: '奧術學院',   color: '#6c3fc4', alt: '#f5d76e', desc: '火球、隕石、瞬移與復活。聖職者能把倒下的戰友從地上拉起來。' },
  { id: 'fort',   name: '工事',       color: '#9a8a70', alt: '#5a4a3a', special: true, desc: '城牆、城門、箭塔與主堡。只會出現在攻城與守城關卡，部分關卡可以自己蓋。' },
  { id: 'toy',    name: '玩具箱',     color: '#ff5ca8', alt: '#ffd23f', desc: '最不正經的陣營：枕頭把人打飛、橡皮鴨會彈跳、泰迪熊巨人的擁抱沒人受得了。' },
];

// kind: hum 人形 / mount 騎乘 / beast 野獸 / mach 器械
// ai: melee 近戰 / ranged 遠程 / support 支援（跟在友軍後方）
const UNIT_LIST = [
  // ── 石器部族 ──
  { id: 't_club', f: 'tribe', name: '棍棒小子', cost: 70, hp: 75, dmg: 14, rate: 1.0, range: 1.3, spd: 4.5, kb: 3, w: 'club', hat: 'band',
    desc: '撿起路邊最粗的樹枝就上戰場。便宜，數量是他唯一的戰術。' },
  { id: 't_sling', f: 'tribe', name: '投石手', cost: 110, hp: 60, ai: 'ranged', proj: 'rock', dmg: 17, range: 20, rate: 1.6, pspd: 19, acc: 0.08, w: 'sling', hat: 'band',
    desc: '用皮帶甩出石頭，準頭普普通通，但打到頭會很痛。' },
  { id: 't_spear', f: 'tribe', name: '骨矛獵人', cost: 140, hp: 100, dmg: 24, range: 2.5, rate: 1.3, spd: 4.3, kb: 4, w: 'spear', hat: 'feather',
    desc: '長矛讓他能比敵人先出手，專門對付衝過來的騎兵。', bonus: { mount: 1.8, beast: 1.5 } },
  { id: 't_shaman', f: 'tribe', name: '巫醫', cost: 260, hp: 120, ai: 'support', dmg: 8, range: 1.4, w: 'staff', hat: 'horns', heal: { amt: 22, r: 7, cd: 2.2 },
    desc: '跳著奇怪的舞，替周圍的族人回復體力。' },
  { id: 't_boar', f: 'tribe', name: '野豬騎手', cost: 450, kind: 'mount', mount: 'boar', hp: 380, dmg: 34, range: 1.9, rate: 1.1, spd: 8, mass: 4, kb: 9, charge: 1, w: 'club', hat: 'band',
    desc: '野豬自己知道要往哪衝，騎手只負責尖叫。' },
  { id: 't_mammoth', f: 'tribe', name: '長毛象', cost: 2200, kind: 'beast', beast: 'mammoth', size: 3, hp: 2400, dmg: 75, range: 3.4, rate: 2.0, spd: 3.3, mass: 40, kb: 26, stomp: 4, armor: 0.1,
    siege: 2, desc: '每一步都讓地面發抖。象牙一甩，前排直接起飛。' },

  // ── 鐵騎王國 ──
  { id: 'i_peasant', f: 'iron', name: '農奴', cost: 50, hp: 60, dmg: 10, rate: 1.1, range: 1.9, spd: 4, w: 'pitchfork', hat: 'straw',
    desc: '本來在種田，被領主叫來湊人數。' },
  { id: 'i_archer', f: 'iron', name: '長弓手', cost: 190, hp: 70, ai: 'ranged', proj: 'arrow', dmg: 24, range: 34, rate: 2.0, pspd: 34, acc: 0.035, w: 'bow', hat: 'hood',
    desc: '射程極遠的長弓，排成一列時箭雨能遮住太陽。' },
  { id: 'i_knight', f: 'iron', name: '騎士', cost: 650, hp: 600, dmg: 45, rate: 1.2, range: 2.0, spd: 3.3, armor: 0.4, mass: 2, shield: 'kite', w: 'sword', hat: 'greathelm',
    desc: '全身板甲加上鳶盾，正面的箭幾乎傷不了他。' },
  { id: 'i_lancer', f: 'iron', name: '槍騎兵', cost: 950, kind: 'mount', mount: 'horse', hp: 800, armor: 0.3, dmg: 70, range: 2.9, rate: 1.4, spd: 10, mass: 6, kb: 16, charge: 1.5, w: 'lance', hat: 'greathelm',
    desc: '衝鋒時速度越快，騎槍的威力就越驚人。' },
  { id: 'i_catapult', f: 'iron', name: '投石機', cost: 1100, kind: 'mach', mach: 'catapult', hp: 450, ai: 'ranged', proj: 'boulder', aoe: 3.5, dmg: 90, range: 60, rate: 5, pspd: 30, high: true, kb: 14, spd: 1.2, mass: 20, acc: 0.06,
    siege: 3, desc: '把大石頭高高拋過整個戰場，落點附近的人都會滾成一團。' },
  { id: 'i_king', f: 'iron', name: '國王', cost: 1600, hp: 950, dmg: 60, rate: 1.4, range: 2.7, size: 1.3, armor: 0.3, mass: 3, kb: 12, aura: { r: 10, dmg: 1.3 }, w: 'greatsword', hat: 'crown', arc: 1,
    desc: '親自上陣的國王。附近的部下傷害提高 30%。' },

  // ── 青銅軍團 ──
  { id: 'b_hoplite', f: 'bronze', name: '方陣盾兵', cost: 220, hp: 200, dmg: 22, range: 2.4, rate: 1.3, spd: 3.6, armor: 0.25, shield: 'round', w: 'spear', hat: 'crest',
    desc: '大圓盾加長矛，排成一列就是一道會走路的牆。', bonus: { mount: 1.6 } },
  { id: 'b_javelin', f: 'bronze', name: '標槍手', cost: 260, hp: 110, ai: 'ranged', proj: 'javelin', dmg: 40, range: 24, rate: 2.4, pspd: 25, pierce: 1, acc: 0.04, kb: 4, w: 'spear', hat: 'crest',
    desc: '沉重的標槍能一次穿透兩個敵人。' },
  { id: 'b_glad', f: 'bronze', name: '角鬥士', cost: 420, hp: 330, dmg: 30, rate: 0.9, range: 2.2, spd: 4.6, slow: 1.5, dodge: 0.1, w: 'trident', shield: 'small', hat: 'gladhelm',
    desc: '競技場的明星。三叉戟會纏住敵人，讓對方行動變慢。' },
  { id: 'b_chariot', f: 'bronze', name: '鐮刀戰車', cost: 1000, kind: 'mount', mount: 'chariot', hp: 600, armor: 0.2, dmg: 30, range: 2.0, rate: 0.9, spd: 9, mass: 9, kb: 12, charge: 1, blades: 2.2, w: 'sword', hat: 'crest',
    desc: '車輪上綁著鐮刀，衝過人群時沿路每個人都會被割到。' },
  { id: 'b_ballista', f: 'bronze', name: '巨型弩砲', cost: 1000, kind: 'mach', mach: 'ballista', hp: 400, ai: 'ranged', proj: 'bolt', dmg: 120, pierce: 5, range: 45, rate: 3.5, pspd: 55, kb: 10, spd: 1.5, mass: 15, acc: 0.01,
    siege: 2, desc: '一根巨箭能把一整排敵人串成烤肉串。' },
  { id: 'b_colossus', f: 'bronze', name: '青銅巨像', cost: 2600, size: 3.2, skin: '#c08a3e', hp: 3500, dmg: 110, range: 3.8, rate: 2.2, spd: 2.8, mass: 45, kb: 30, stomp: 4, armor: 0.3, w: 'hammer', hat: 'crest',
    siege: 2, desc: '神殿前的雕像突然活了過來，鐵鎚一敲就是一個坑。' },

  // ── 玉龍王朝 ──
  { id: 'j_ninja', f: 'jade', name: '忍者', cost: 380, hp: 160, dmg: 36, rate: 0.6, range: 1.4, spd: 6, jump: { cd: 3.5, r: 18 }, dodge: 0.3, w: 'dagger', hat: 'ninja', prefer: 'ranged',
    desc: '跳過前排直取後方的遠程部隊，三成機率閃開攻擊。' },
  { id: 'j_repeater', f: 'jade', name: '連弩手', cost: 320, hp: 90, ai: 'ranged', proj: 'arrow', dmg: 10, rate: 0.35, range: 22, pspd: 30, acc: 0.08, w: 'crossbow', hat: 'conical',
    desc: '單發傷害不高，但射速快得像在下雨。' },
  { id: 'j_monk', f: 'jade', name: '武僧', cost: 340, hp: 260, dmg: 22, rate: 0.55, range: 1.3, kb: 6, dodge: 0.25, spd: 5, w: 'fist', hat: 'bald',
    desc: '一拳一個，被打中的人會飛出去好幾公尺。' },
  { id: 'j_rocket', f: 'jade', name: '火龍車', cost: 1100, kind: 'mach', mach: 'rocketcart', hp: 380, ai: 'ranged', proj: 'rocket', multi: 8, aoe: 2.2, dmg: 35, range: 40, rate: 7, pspd: 26, acc: 0.18, kb: 8, spd: 1.6, mass: 12,
    siege: 2, desc: '一次齊射八枚火箭，落點全看運氣，但範圍很大。' },
  { id: 'j_lion', f: 'jade', name: '舞獅', cost: 750, kind: 'beast', beast: 'lion', size: 1.3, hp: 700, dmg: 30, range: 2.1, spd: 7, kb: 12, charge: 1, rate: 0.8, mass: 5,
    desc: '兩個人扛著獅頭在戰場上狂奔，鑼鼓聲就是衝鋒號。' },
  { id: 'j_general', f: 'jade', name: '大將軍', cost: 1700, hp: 1100, dmg: 60, range: 3.1, rate: 1.6, whirl: 3.2, armor: 0.3, size: 1.25, mass: 3, kb: 12, w: 'guandao', hat: 'generalhelm',
    desc: '大刀一轉，周圍一圈的敵人都會被掃到。' },

  // ── 霜北掠奪者 ──
  { id: 'f_berserk', f: 'frost', name: '狂戰士', cost: 320, hp: 240, dmg: 26, rate: 0.7, spd: 5.2, range: 1.5, rage: 1, w: 'dualaxe', hat: 'horned',
    desc: '血量越低，攻擊越快、跑得越快。' },
  { id: 'f_axe', f: 'frost', name: '擲斧手', cost: 260, hp: 120, ai: 'ranged', proj: 'axe', dmg: 32, range: 18, rate: 1.8, pspd: 20, kb: 5, acc: 0.05, w: 'axe', hat: 'horned',
    desc: '飛斧在空中轉個不停，砍中時力道十足。' },
  { id: 'f_shield', f: 'frost', name: '盾牆衛士', cost: 360, hp: 420, armor: 0.35, shield: 'biground', dmg: 18, kb: 6, range: 1.6, spd: 3.4, mass: 2, w: 'axe', hat: 'helm',
    desc: '巨大的圓盾能擋下大部分的箭矢。' },
  { id: 'f_wolf', f: 'frost', name: '狼騎士', cost: 520, kind: 'mount', mount: 'wolf', hp: 420, dmg: 32, rate: 0.8, spd: 9.5, range: 1.8, charge: 1, kb: 8, mass: 3, w: 'axe', hat: 'horned',
    desc: '巨狼速度極快，常常第一個衝進敵陣。' },
  { id: 'f_frostsh', f: 'frost', name: '冰霜薩滿', cost: 650, hp: 200, ai: 'ranged', proj: 'frost', aoe: 2.6, dmg: 28, slow: 3, range: 26, rate: 3, pspd: 18, w: 'staff', hat: 'wolfhood',
    desc: '冰球炸開後，範圍內的敵人會被凍得動作遲緩。' },
  { id: 'f_giant', f: 'frost', name: '冰霜巨人', cost: 2300, size: 3.4, skin: '#a9d0f5', hp: 3200, dmg: 100, rate: 2.3, range: 3.8, stomp: 4, slow: 2, spd: 3, mass: 45, kb: 28, w: 'bigclub', hat: 'none',
    siege: 2, desc: '從冰川裡走出來的巨人，被他砸到的人還會被凍住。' },

  // ── 火藥共和國 ──
  { id: 'p_musket', f: 'powder', name: '火槍兵', cost: 300, hp: 100, ai: 'ranged', proj: 'bullet', dmg: 55, range: 30, rate: 4, pspd: 90, acc: 0.03, kb: 6, w: 'musket', hat: 'tricorn',
    desc: '裝填很慢，但每一槍都很致命。' },
  { id: 'p_grenade', f: 'powder', name: '擲彈兵', cost: 420, hp: 150, ai: 'ranged', proj: 'grenade', aoe: 2.8, dmg: 50, range: 18, rate: 3.5, pspd: 17, kb: 10, acc: 0.06, w: 'none', hat: 'mitre',
    siege: 1.5, desc: '點燃引信、數到三、丟出去。通常會記得數到三。' },
  { id: 'p_drummer', f: 'powder', name: '鼓手', cost: 220, hp: 90, ai: 'support', dmg: 6, range: 1.3, aura: { r: 10, spd: 1.3, rate: 1.25 }, w: 'drum', hat: 'shako',
    desc: '節奏讓周圍的友軍移動和攻擊都更快。' },
  { id: 'p_hussar', f: 'powder', name: '驃騎兵', cost: 650, kind: 'mount', mount: 'horse', hp: 500, dmg: 45, rate: 0.9, spd: 11, range: 2.1, charge: 1, kb: 9, mass: 5, w: 'sabre', hat: 'shako',
    desc: '最快的騎兵之一，適合繞後偷襲砲兵。', prefer: 'ranged' },
  { id: 'p_cannon', f: 'powder', name: '加農砲', cost: 1300, kind: 'mach', mach: 'cannon', hp: 500, ai: 'ranged', proj: 'cannonball', dmg: 140, aoe: 2, kb: 20, range: 50, rate: 5, pspd: 45, spd: 1.2, mass: 25, acc: 0.025, roll: 1,
    siege: 3, desc: '砲彈落地後還會繼續滾，沿路撞翻一排人。' },
  { id: 'p_balloon', f: 'powder', name: '熱氣球轟炸', cost: 1400, kind: 'mach', mach: 'balloon', fly: 9, hp: 500, ai: 'bomber', proj: 'bomb', aoe: 3.5, dmg: 90, kb: 16, range: 3, rate: 2.5, spd: 2.6, mass: 6,
    siege: 3, desc: '慢慢飄到敵人頭頂，然後往下丟炸彈。近戰兵種打不到它。' },

  // ── 沙丘蘇丹國 ──
  { id: 'd_scim', f: 'dune', name: '彎刀兵', cost: 170, hp: 120, dmg: 20, rate: 0.8, spd: 5, range: 1.5, w: 'scimitar', hat: 'turban', arc: 1,
    desc: '彎刀揮成弧形，能同時砍到身前的好幾個人。' },
  { id: 'd_dart', f: 'dune', name: '毒鏢手', cost: 220, hp: 70, ai: 'ranged', proj: 'dart', dmg: 6, poison: { dps: 8, t: 5 }, range: 20, rate: 1.2, pspd: 32, acc: 0.04, w: 'blowpipe', hat: 'veil',
    desc: '吹箭本身不痛，但上面的毒會持續發作。' },
  { id: 'd_camel', f: 'dune', name: '駱駝弓騎', cost: 750, kind: 'mount', mount: 'camel', hp: 450, ai: 'ranged', proj: 'arrow', dmg: 22, range: 28, rate: 1.3, pspd: 32, acc: 0.05, spd: 8, mass: 5, w: 'bow', hat: 'turban',
    desc: '移動力和射程兼具，騎在駱駝上一邊跑一邊射。' },
  { id: 'd_fire', f: 'dune', name: '火瓶手', cost: 380, hp: 110, ai: 'ranged', proj: 'firebottle', aoe: 2.6, burn: { dps: 12, t: 4 }, dmg: 20, range: 18, rate: 3, pspd: 17, acc: 0.06, w: 'none', hat: 'veil',
    desc: '瓶子摔碎後燃起一片火，站在裡面的人會一直燒。' },
  { id: 'd_carpet', f: 'dune', name: '飛毯法師', cost: 1200, fly: 3.5, hp: 380, ai: 'ranged', proj: 'lightning', chain: 4, dmg: 45, range: 26, rate: 2.5, spd: 5, w: 'staff', hat: 'turban', mountProp: 'carpet',
    desc: '坐在飛毯上召喚閃電，一道雷會在敵人之間跳四次。' },
  { id: 'd_djinn', f: 'dune', name: '巨靈', cost: 2400, fly: 1.2, size: 2.6, skin: '#5aa0ff', legs: false, hp: 2600, ai: 'ranged', proj: 'tornado', dmg: 30, range: 25, rate: 6, pspd: 6, kb: 14, spd: 3, mass: 30, w: 'none', hat: 'topknot',
    desc: '從神燈裡冒出來的巨靈，召喚的龍捲風會把人捲到空中。' },

  // ── 白骨軍團 ──
  { id: 's_skel', f: 'bone', name: '骷髏兵', cost: 45, hp: 35, dmg: 12, rate: 1.0, spd: 4.6, range: 1.4, skin: '#e8e4d0', skeleton: 1, w: 'rustysword', hat: 'none',
    desc: '一碰就散，但便宜到可以一次放一百個。' },
  { id: 's_archer', f: 'bone', name: '骷髏弓手', cost: 110, hp: 35, ai: 'ranged', proj: 'arrow', dmg: 14, range: 26, rate: 2.2, pspd: 30, acc: 0.06, skin: '#e8e4d0', skeleton: 1, w: 'bow', hat: 'none',
    desc: '沒有眼球，所以瞄得不太準。' },
  { id: 's_necro', f: 'bone', name: '亡靈法師', cost: 750, hp: 260, ai: 'ranged', proj: 'missile', dmg: 20, range: 18, rate: 2, pspd: 16, summon: { u: 's_skel', n: 3, cd: 7 }, w: 'skullstaff', hat: 'hood', skin: '#b8c4a8',
    desc: '每隔幾秒就從地底叫出三個骷髏兵。' },
  { id: 's_wraith', f: 'bone', name: '怨靈', cost: 520, fly: 1.0, legs: false, hp: 220, dmg: 40, rate: 1.0, spd: 6.5, range: 1.8, lifesteal: 0.5, dodge: 0.15, skin: '#b6c5d6', w: 'scythe', hat: 'hood',
    desc: '飄在半空中，每次攻擊都會吸取敵人的生命。' },
  { id: 's_vamp', f: 'bone', name: '吸血伯爵', cost: 1100, hp: 800, dmg: 50, rate: 0.7, spd: 5.5, range: 1.7, lifesteal: 0.8, blink: { cd: 6 }, skin: '#d9d2e9', w: 'rapier', hat: 'vamp', armor: 0.1,
    desc: '化成蝙蝠瞬移到敵人身後，用細劍吸血回復。' },
  { id: 's_abom', f: 'bone', name: '縫合巨像', cost: 2000, size: 2.8, skin: '#9fae8a', hp: 3000, dmg: 80, range: 3.2, rate: 2.0, stomp: 3.5, spd: 2.8, mass: 40, kb: 24, split: { u: 's_skel', n: 10 }, w: 'cleaver', hat: 'none',
    siege: 2, desc: '倒下的時候，身體裡會爬出十個骷髏兵。' },

  // ── 蒸汽工會 ──
  { id: 'm_wrench', f: 'steam', name: '扳手工匠', cost: 160, hp: 140, dmg: 16, rate: 1.0, range: 1.5, spd: 4.2, repair: { amt: 40, r: 6, cd: 2 }, w: 'wrench', hat: 'goggles',
    desc: '會順手修理附近受損的友方器械。' },
  { id: 'm_flame', f: 'steam', name: '火焰噴射兵', cost: 650, hp: 300, armor: 0.2, ai: 'melee', cone: { range: 6, dps: 45 }, burn: { dps: 10, t: 3 }, range: 5.5, rate: 0.12, spd: 3.6, w: 'flamer', hat: 'gasmask', mass: 1.5,
    desc: '前方一片扇形火焰，最怕被他靠近的密集陣型。' },
  { id: 'm_bombbot', f: 'steam', name: '自走炸彈', cost: 200, kind: 'mach', mach: 'bombbot', hp: 60, spd: 7.5, range: 1.6, explode: { r: 4, dmg: 120, kb: 22 }, mass: 1, size: 0.8,
    siege: 3, desc: '一路滾到敵人腳邊，然後砰。' },
  { id: 'm_tesla', f: 'steam', name: '特斯拉線圈', cost: 1400, kind: 'mach', mach: 'tesla', hp: 900, armor: 0.3, ai: 'ranged', proj: 'lightning', chain: 6, dmg: 50, range: 22, rate: 2, spd: 0, mass: 999,
    desc: '固定式電塔，閃電會在六個敵人之間跳躍。不能移動。' },
  { id: 'm_tank', f: 'steam', name: '蒸汽坦克', cost: 2600, kind: 'mach', mach: 'tank', hp: 3000, armor: 0.5, ai: 'ranged', proj: 'cannonball', dmg: 120, aoe: 3, kb: 18, range: 40, rate: 4, pspd: 42, spd: 2.5, mass: 60, acc: 0.03, crush: 1,
    siege: 3, desc: '厚重的裝甲幾乎擋下一半的傷害，履帶還會輾過擋路的人。' },
  { id: 'm_mech', f: 'steam', name: '機甲泰坦', cost: 3200, size: 3.6, skin: '#9aa3ad', hp: 4200, armor: 0.45, dmg: 130, range: 4, rate: 1.8, stomp: 4.5, kb: 34, spd: 3.2, mass: 60, w: 'fist', hat: 'visor',
    siege: 2, desc: '工會的終極作品，一拳能把騎兵連人帶馬打飛。' },

  // ── 奧術學院 ──
  { id: 'a_appr', f: 'arcane', name: '學徒法師', cost: 260, hp: 90, ai: 'ranged', proj: 'missile', homing: 1, dmg: 22, range: 24, rate: 1.4, pspd: 18, w: 'wand', hat: 'wizard',
    desc: '魔法飛彈會自動追蹤目標，絕不落空（除非目標先死了）。' },
  { id: 'a_pyro', f: 'arcane', name: '火球法師', cost: 750, hp: 160, ai: 'ranged', proj: 'fireball', aoe: 3, burn: { dps: 10, t: 3 }, dmg: 60, range: 30, rate: 3.5, pspd: 22, kb: 12, acc: 0.03, w: 'staff', hat: 'wizard',
    desc: '火球爆炸範圍大，還會讓目標持續燃燒。' },
  { id: 'a_cleric', f: 'arcane', name: '聖職者', cost: 600, hp: 200, ai: 'support', dmg: 8, range: 1.4, heal: { amt: 30, r: 8, cd: 2.5 }, revive: { cd: 6, r: 10 }, w: 'staff', hat: 'halo',
    desc: '治療周圍友軍，每六秒還能讓一名倒下的戰友復活。' },
  { id: 'a_blink', f: 'arcane', name: '閃現劍士', cost: 550, hp: 260, dmg: 42, rate: 0.8, spd: 5, range: 1.6, blink: { cd: 4 }, w: 'sword', hat: 'hood',
    desc: '瞬間移動到目標背後，讓盾牌完全沒用。' },
  { id: 'a_summon', f: 'arcane', name: '召喚師', cost: 950, hp: 240, ai: 'ranged', proj: 'missile', homing: 1, dmg: 18, range: 20, rate: 2, pspd: 16, summon: { u: 'a_elem', n: 1, cd: 8 }, w: 'book', hat: 'wizard',
    desc: '定期召喚一個石元素替他擋刀。' },
  { id: 'a_arch', f: 'arcane', name: '大法師', cost: 2800, hp: 900, size: 1.3, ai: 'ranged', proj: 'meteor', aoe: 5, dmg: 160, kb: 25, range: 45, rate: 6, pspd: 30, acc: 0.02, w: 'staff', hat: 'wizard', burn: { dps: 8, t: 3 },
    desc: '從天上召喚隕石。學院裡沒人敢跟他吵架。' },
  { id: 'a_elem', f: 'arcane', name: '石元素', cost: 300, hidden: true, size: 1.5, skin: '#8c8c8c', hp: 300, dmg: 28, rate: 1.4, range: 2, spd: 3.6, mass: 6, kb: 10, armor: 0.2, w: 'fist', hat: 'none',
    desc: '召喚師召喚出的石頭人，只能透過召喚出現。' },

  // ── 玩具箱 ──
  { id: 'y_duck', f: 'toy', name: '鴨鴨投手', cost: 150, hp: 70, ai: 'ranged', proj: 'duck', dmg: 12, kb: 6, range: 22, rate: 1.5, pspd: 18, acc: 0.07, w: 'none', hat: 'propeller',
    desc: '丟出的橡皮鴨落地後會一直彈，彈到誰誰倒楣。' },
  { id: 'y_pillow', f: 'toy', name: '枕頭戰士', cost: 90, hp: 120, dmg: 3, kb: 14, rate: 0.8, range: 1.6, spd: 4.8, w: 'pillow', hat: 'nightcap',
    desc: '幾乎沒有傷害，但能把人打得滿場飛。' },
  { id: 'y_boxer', f: 'toy', name: '彈簧拳擊手', cost: 420, hp: 300, dmg: 30, kb: 26, rate: 1.3, range: 2.2, spd: 4.4, mass: 2, w: 'glove', hat: 'none',
    desc: '彈簧拳套一伸一縮，被打中的人直接飛出畫面。' },
  { id: 'y_windup', f: 'toy', name: '發條士兵', cost: 220, hp: 130, dmg: 18, rate: 1.0, range: 1.6, spd: 4.0, deathBomb: { r: 3, dmg: 70, kb: 14 }, w: 'sword', hat: 'toyhat',
    desc: '發條轉完的那一刻，他會在原地爆炸。' },
  { id: 'y_confetti', f: 'toy', name: '彩帶大砲', cost: 900, kind: 'mach', mach: 'confetti', hp: 400, ai: 'ranged', proj: 'confetti', aoe: 3.5, dmg: 40, kb: 28, range: 35, rate: 3, pspd: 30, spd: 1.4, mass: 12, acc: 0.04,
    siege: 2, desc: '派對開始了！彩帶炸開時，所有人一起升空。' },
  { id: 'y_teddy', f: 'toy', name: '泰迪熊巨人', cost: 2100, size: 3, skin: '#a0703c', hp: 3400, dmg: 60, kb: 30, whirl: 4, rate: 2, range: 3.5, spd: 3, mass: 40, w: 'none', hat: 'bearears', bear: 1,
    siege: 2, desc: '他只是想給大家一個擁抱，只是力氣大了一點。' },

  // ── 工事：不會移動的建築。ai 'none' 的建築不會攻擊，也不算進「全軍覆沒」的判定 ──
  { id: 'o_palisade', f: 'fort', name: '木柵欄', cost: 60, kind: 'mach', mach: 'palisade', struct: 1, ai: 'none', hp: 600, armor: 0.2, spd: 0, mass: 999, r: 1.6,
    desc: '削尖的木樁排成一道牆，能擋住敵人的去路，也能擋下不少箭。' },
  { id: 'o_wall', f: 'fort', name: '石牆', cost: 160, kind: 'mach', mach: 'wall', struct: 1, ai: 'none', hp: 1800, armor: 0.45, spd: 0, mass: 999, r: 1.6,
    desc: '厚實的石牆，只有攻城器械和巨人能很快拆掉。' },
  { id: 'o_gate', f: 'fort', name: '城門', cost: 400, kind: 'mach', mach: 'gate', struct: 1, ai: 'none', hp: 3000, armor: 0.4, spd: 0, mass: 999, r: 2.2,
    desc: '包著鐵皮的大木門。攻城的一方通常會從這裡下手。' },
  { id: 'o_tower', f: 'fort', name: '箭塔', cost: 550, kind: 'mach', mach: 'tower', struct: 1, ai: 'ranged', proj: 'arrow', dmg: 24, range: 34, rate: 1.1, pspd: 34, acc: 0.04, arc: 0.2, hp: 1000, armor: 0.3, spd: 0, mass: 999, r: 1.4,
    desc: '居高臨下的弓箭手塔，射程比一般弓手更遠。' },
  { id: 'o_barrel', f: 'fort', name: '炸藥桶', cost: 120, kind: 'mach', mach: 'barrel', struct: 1, ai: 'none', hp: 40, spd: 0, mass: 999, r: 0.6, deathBomb: { r: 5, dmg: 160, kb: 24 },
    desc: '被打破就會爆炸。放在敵人必經之路上吧。' },
  { id: 'o_keep', f: 'fort', name: '主堡', cost: 1500, kind: 'mach', mach: 'keep', struct: 1, ai: 'none', hp: 4000, armor: 0.35, spd: 0, mass: 999, r: 3,
    desc: '整座要塞的核心。守城時它一倒就輸，攻城時打倒它就贏。' },
];

const UNIT_DEFAULTS = {
  kind: 'hum', ai: 'melee', size: 1, hp: 100, dmg: 10, rate: 1, range: 1.5, spd: 4, mass: 1, kb: 3, armor: 0,
  w: 'none', hat: 'none', shield: null, arc: 0, acc: 0.05, pspd: 20, high: false, aoe: 0, pierce: 0, multi: 1,
  dodge: 0, fly: 0, legs: true, skin: null,
};

const UNITS = {};
function fillDefaults() {
  for (const u of UNIT_LIST) {
    for (const k in UNIT_DEFAULTS) if (u[k] === undefined) u[k] = UNIT_DEFAULTS[k];
    u.ranged = u.ai === 'ranged' || u.ai === 'bomber';
    u.dps = u.cone ? u.cone.dps : (u.dmg * (u.multi || 1)) / u.rate;
    UNITS[u.id] = u;
  }
}
fillDefaults();

function factionUnits(fid) { return UNIT_LIST.filter(u => u.f === fid && !u.hidden); }
function factionById(fid) { return FACTIONS.find(f => f.id === fid); }

// 兵種特性的文字描述，給圖鑑與資訊面板使用
function unitTraits(u) {
  const t = [];
  const kindName = { hum: '步兵', mount: '騎兵', beast: '巨獸', mach: '器械' }[u.kind];
  t.push(u.size >= 2.5 ? '巨型' + kindName : kindName);
  if (u.struct) t.push('建築');
  if (u.siege) t.push('攻城');
  if (u.ranged) t.push('遠程');
  if (u.ai === 'support') t.push('支援');
  if (u.fly) t.push('飛行');
  if (u.shield) t.push('持盾');
  if (u.armor >= 0.3) t.push('重甲');
  if (u.charge) t.push('衝鋒');
  if (u.aoe) t.push('範圍傷害');
  if (u.pierce) t.push('貫穿');
  if (u.multi > 1) t.push(u.multi + ' 連發');
  if (u.heal) t.push('治療');
  if (u.revive) t.push('復活');
  if (u.repair) t.push('修理');
  if (u.aura) t.push('光環');
  if (u.summon) t.push('召喚');
  if (u.jump) t.push('跳躍');
  if (u.blink) t.push('瞬移');
  if (u.whirl) t.push('旋風斬');
  if (u.stomp) t.push('踐踏');
  if (u.rage) t.push('狂暴');
  if (u.lifesteal) t.push('吸血');
  if (u.slow) t.push('緩速');
  if (u.burn) t.push('燃燒');
  if (u.poison) t.push('中毒');
  if (u.chain) t.push('連鎖閃電');
  if (u.explode || u.deathBomb) t.push('自爆');
  if (u.split) t.push('死後分裂');
  if (u.dodge) t.push('閃避 ' + Math.round(u.dodge * 100) + '%');
  if (u.homing) t.push('追蹤');
  if (u.cone) t.push('噴火');
  if (u.crush) t.push('輾壓');
  if (u.blades) t.push('刀輪');
  if (u.spd === 0) t.push('不可移動');
  return t;
}
