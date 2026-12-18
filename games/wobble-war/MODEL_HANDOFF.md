# 歪歪大戰場：建模交接文件

這份文件是給接手修改 3D 模型的人看的，說明模型怎麼產生、程式期待模型長什麼樣子，以及哪些東西不能動。

## 1. 先知道的事

- 遊戲是純 HTML + JavaScript，沒有建置步驟。用瀏覽器直接打開 `index.html` 就能跑。
- 3D 使用 three.js r128（`vendor/three.min.js`，全域變數 `THREE`）。所有腳本都是一般的 `<script>`，彼此用全域變數溝通，沒有 import/export。
- **目前沒有任何外部模型檔**。所有模型都是程式碼即時用方塊、圓柱、球、圓錐拼出來的（低多邊形、頂點顏色、無貼圖）。
- 建模相關程式幾乎都在 **`js/models.js`**（351 行）。地圖上的樹、石頭等裝飾在 `js/world.js` 的 `addDeco()`。
- 其他檔案（戰鬥、AI、關卡）不需要改，也請不要改，避免破壞平衡。

## 2. 拼模型的工具：GeoBuilder（定義在 `js/world.js`）

```js
const b = new GeoBuilder();
b.box(w, h, d, color, x, y, z, rx, ry, rz)
b.cyl(rTop, rBottom, h, color, x, y, z, rx, ry, rz, segments)
b.sph(r, color, x, y, z, scaleX, scaleY, scaleZ, segments)
b.cone(r, h, color, x, y, z, rx, ry, rz, segments)
b.tor(r, tube, color, x, y, z, rx, ry, rz)
b.add(anyThreeGeometry, color, x, y, z, rx, ry, rz, sx, sy, sz)   // 任何 THREE.BufferGeometry
b.addB(otherBuilder, x, y, z, rx, ry, rz, s)                       // 把另一個 builder 整組放進來（定義在 models.js 開頭）
const geometry = b.build();   // 合併成一個 BufferGeometry，顏色寫在頂點上
```

- 每個方法都會回傳 `b` 本身，所以可以一路串下去。
- 顏色用 `'#rrggbb'` 字串。旋轉是弧度，順序 XYZ。
- `build()` 會把所有零件合併成**單一幾何體**，全部共用一個材質 `W.matV = MeshLambertMaterial({ vertexColors: true })`。這是效能的關鍵：戰場上常有好幾百個單位，請保持「一個部位一個合併幾何體、頂點上色」的做法。
- 如果想用 `.glb` 或 `.obj` 外部模型：
  - 要讀檔的話，就得用 `GLTFLoader` 非同步載入，而直接開 `file://` 時瀏覽器會擋讀檔，所以必須架本機伺服器。
  - 載入後還要把幾何轉成頂點色並塞進下面說的回傳格式。
  - **建議優先繼續用 GeoBuilder 拼**；真的要用外部模型，請把幾何資料轉成 JS 陣列內嵌，維持「不用伺服器也能開」。

## 3. 隊伍顏色與配色

`models.js` 的 `colors(def, team)` 會回傳：

| 代號 | 意義 |
| --- | --- |
| `C.T` | 隊伍色（藍軍 `#3d7be0`、紅軍 `#e0453d`）。**每個模型都必須有明顯的隊伍色部位**，玩家靠它分辨敵我 |
| `C.F` / `C.A` | 陣營主色／輔色（定義在 `js/data.js` 的 `FACTIONS`） |
| `C.S` | 皮膚色（可被兵種的 `skin` 覆寫） |
| `C.P` | 陣營主色加深，用在褲子 |

模型會依「兵種 id + 隊伍」各做一份並快取（`Models.humanoid/mount/machine` 底部的 `get()`），所以同一兵種藍紅兩隊會各產生一次。

另外 `js/game.js` 的 `Icons` 會用同一套模型離屏渲染出商店與圖鑑的頭像，改完模型頭像會自動更新。

## 4. 三大類模型與程式期待的格式

兵種在 `js/data.js` 的 `UNIT_LIST`，`kind` 決定用哪一類模型。完整兵種與造型參數表在本文件最後。

### 4.1 人形（`kind: 'hum'`，騎兵的騎手也用這個）— `humanoid(def, team)`

人物**不是一整塊模型**，而是 7 個部位，由程式依照布娃娃骨架每幀擺位（所以會搖搖晃晃）。**每個部位的原點與方向必須照下面的約定**，否則會歪掉：

| 回傳欄位 | 原點 | 朝向 | 長度 |
| --- | --- | --- | --- |
| `torso` | 骨盆 | +Y 指向胸口，+Z 是正面 | 0.55 |
| `head` | 頭部中心 | +Z 是臉的正面 | 半徑約 0.25 |
| `armR` / `armL` | 肩膀 | +Y 指向手 | 0.6（手在 y=0.6） |
| `leg` | 髖關節 | +Y 指向腳底 | 0.82（左右腳共用同一個幾何） |
| `thrust` | 布林值，武器是否用刺擊動畫 | | |

- 回傳格式：`{ torso, head, armR, armL, leg, thrust }`，其中 `leg` 可為 `null`（例如無腿的怨靈）。
- 兵種 `size`（例如巨人 3、機甲泰坦 3.6）由程式整體縮放，模型一律做成 size 1 的大小。
- 帽子在 `hat(b, type, C)`，以頭部中心為原點。
- 武器在 `weapon(type, C)`，握把在原點，往 +Y 延伸。
- 盾牌在 `shieldB(type, C)`。
- 武器握持角度表是 `WEAPON_POSE`，刺擊類武器列在 `THRUST`。
- 特殊造型旗標：`def.skeleton`（骷髏，四肢變細、骨頭色）、`def.bear`（泰迪熊）、`def.legs === false`（沒有腿）。

### 4.2 坐騎與巨獸（`kind: 'mount'` / `'beast'`）— `mountModel(type, def, team)`

`type` 是 `def.mount` 或 `def.beast`：horse、chariot、boar、wolf、camel、mammoth、lion。回傳格式：

```js
{ body,      // 身體（不含腿），原點在地面、+Z 是前方
  leg,       // 一條腿，原點在臀部／肩膀關節，+Y 往下指向蹄（程式會旋轉 X 做走路擺動）
  legPos,    // 四條腿關節的位置 [[x,y,z] x4]，順序：左前、右前、左後、右後
  legLen,    // 腿長
  saddle,    // 騎手骨盆要坐的位置 [x,y,z]（巨獸沒有騎手時也要給）
  feet }     // 騎手腳的高度
```

整組會乘上 `def.size`。長毛象目前造型比較怪，是最需要重做的之一。

### 4.3 器械與建築（`kind: 'mach'`）— `machineModel(type, def, team)`

`type` 是 `def.mach`：catapult、ballista、rocketcart、cannon、balloon、bombbot、tesla、tank、confetti，以及工事 palisade、wall、gate、tower、barrel、keep。回傳格式：

```js
{ body,      // 固定不動的主體（可為 null），原點在地面中心，+Z 是正面（朝向敵人）
  part,      // 會動的部件（可為 null）：投石機的臂、砲管、特斯拉的球、坦克砲塔…
  partPos,   // part 的樞紐位置 [x,y,z]
  h }        // 整體高度：決定血條高度，以及投射物的發射高度（h × 0.75）
```

**工事（攻城戰的建築）目前只是暫定的幾何拼貼，是這次最需要正式建模的部分。** 尺寸約定：

| mach | 兵種 | 寬（X）× 厚（Z）× 高 | 碰撞半徑 `r` | 備註 |
| --- | --- | --- | --- | --- |
| palisade | 木柵欄 | 3.2 × 約 0.5 × 2.4 | 1.6 | 會連續排成一道牆，寬度要剛好 3.2 才能無縫接起來 |
| wall | 石牆 | 3.2 × 1.3 × 3.2 | 1.6 | 同上，也會排成圓環 |
| gate | 城門 | 約 4.8 × 1.8 × 5 | 2.2 | 夾在石牆中間 |
| tower | 箭塔 | 約 2.4 × 2.4 × 6.6 | 1.4 | 會射箭，`h` 決定箭從多高射出 |
| barrel | 炸藥桶 | 約 0.9 × 0.9 × 1.2 | 0.6 | 被打破會爆炸 |
| keep | 主堡 | 約 5.4 × 5.4 × 8（含旗桿） | 3 | 攻城目標，門在 +Z |

- **寬度與碰撞半徑請不要大幅更動**：關卡的城牆、圓環要塞是照 3.2 公尺一段排列的（`js/levels.js` 的 `'o'` 陣型）。
- 如果模型大小真的要改，要同步改 `js/data.js` 裡該工事的 `r`。
- 建築倒塌時，程式會把模型的 Y 縮到 25%，並換成灰暗材質。

### 4.4 其他小模型

- 投射物：`projGeo(type)`，有 arrow、bolt、javelin、rock、cannonball、bomb、rocket 等。+Z 是飛行方向。
- 飛毯：`Models.carpet`。
- 地圖裝飾：`js/world.js` 的 `addDeco()`，有 oak、pine、palm、cactus、rock、bamboo、grave、block 等。這些會合併成整張地圖一個網格，碰撞另外寫在 `W.colliders`。

## 5. 修改時的規則

1. **介面不變**：`Models.humanoid / mount / machine / carpet / proj` 的參數和回傳欄位都不能改名，其他程式依賴它們。
2. **原點與方向照第 4 節**，+Z 永遠是正面。
3. **保留隊伍色**。
4. **低多邊形**：圓柱、球的分段數建議 6～14。一個人形全部加起來控制在約 1,500 個三角形以內，器械和建築約 3,000 以內。同時會有 300 個以上單位在場上。
5. 不要動 `js/combat.js`、`js/units.js`、`js/levels.js`、`js/game.js` 的邏輯。真的需要時，只改和外觀有關的數值，例如 `units.js` 裡 `this.height`、`this.r` 的預設值。

## 6. 怎麼檢查成果

- 打開 `index.html`。
- **兵種圖鑑**：可以一頁頁看每個兵種的 3D 預覽和頭像。
- **沙盒模式**：
  - 可以自由擺兩隊對打，看動作和布娃娃效果。
  - 左側有「工事」分頁，可以擺所有建築。
- **設定 → 勾選「解鎖全部陣營與關卡」**：所有關卡與陣營都能直接選。
  - 第 12 個世界「烽火要塞」的關卡有完整的城牆、城門、箭塔與主堡，最適合檢查工事模型。
- 瀏覽器主控台不能有錯誤。

## 7. 優先順序建議

1. 工事六件：palisade、wall、gate、tower、barrel、keep。目前最陽春。
2. 長毛象、冰霜巨人、泰迪熊巨人、機甲泰坦等大型單位。
3. 各陣營的帽子與武器細節。
4. 器械（投石機、加農砲、坦克…）與地圖裝飾。

## 附錄：全部兵種與造型參數

類型：hum＝人形、mount＝騎兵（騎手＋坐騎）、beast＝巨獸、mach＝器械／建築。

| id | 名稱 | 陣營 | 類型 | 造型參數 |
| --- | --- | --- | --- | --- |
| t_club | 棍棒小子 | 石器部族 | hum | hat=band, w=club |
| t_sling | 投石手 | 石器部族 | hum | hat=band, w=sling |
| t_spear | 骨矛獵人 | 石器部族 | hum | hat=feather, w=spear |
| t_shaman | 巫醫 | 石器部族 | hum | hat=horns, w=staff |
| t_boar | 野豬騎手 | 石器部族 | mount | hat=band, w=club, mount=boar |
| t_mammoth | 長毛象 | 石器部族 | beast | beast=mammoth, size=3 |
| i_peasant | 農奴 | 鐵騎王國 | hum | hat=straw, w=pitchfork |
| i_archer | 長弓手 | 鐵騎王國 | hum | hat=hood, w=bow |
| i_knight | 騎士 | 鐵騎王國 | hum | hat=greathelm, w=sword, shield=kite |
| i_lancer | 槍騎兵 | 鐵騎王國 | mount | hat=greathelm, w=lance, mount=horse |
| i_catapult | 投石機 | 鐵騎王國 | mach | mach=catapult |
| i_king | 國王 | 鐵騎王國 | hum | hat=crown, w=greatsword, size=1.3 |
| b_hoplite | 方陣盾兵 | 青銅軍團 | hum | hat=crest, w=spear, shield=round |
| b_javelin | 標槍手 | 青銅軍團 | hum | hat=crest, w=spear |
| b_glad | 角鬥士 | 青銅軍團 | hum | hat=gladhelm, w=trident, shield=small |
| b_chariot | 鐮刀戰車 | 青銅軍團 | mount | hat=crest, w=sword, mount=chariot |
| b_ballista | 巨型弩砲 | 青銅軍團 | mach | mach=ballista |
| b_colossus | 青銅巨像 | 青銅軍團 | hum | hat=crest, w=hammer, size=3.2, skin=#c08a3e |
| j_ninja | 忍者 | 玉龍王朝 | hum | hat=ninja, w=dagger |
| j_repeater | 連弩手 | 玉龍王朝 | hum | hat=conical, w=crossbow |
| j_monk | 武僧 | 玉龍王朝 | hum | hat=bald, w=fist |
| j_rocket | 火龍車 | 玉龍王朝 | mach | mach=rocketcart |
| j_lion | 舞獅 | 玉龍王朝 | beast | beast=lion, size=1.3 |
| j_general | 大將軍 | 玉龍王朝 | hum | hat=generalhelm, w=guandao, size=1.25 |
| f_berserk | 狂戰士 | 霜北掠奪者 | hum | hat=horned, w=dualaxe |
| f_axe | 擲斧手 | 霜北掠奪者 | hum | hat=horned, w=axe |
| f_shield | 盾牆衛士 | 霜北掠奪者 | hum | hat=helm, w=axe, shield=biground |
| f_wolf | 狼騎士 | 霜北掠奪者 | mount | hat=horned, w=axe, mount=wolf |
| f_frostsh | 冰霜薩滿 | 霜北掠奪者 | hum | hat=wolfhood, w=staff |
| f_giant | 冰霜巨人 | 霜北掠奪者 | hum | hat=none, w=bigclub, size=3.4, skin=#a9d0f5 |
| p_musket | 火槍兵 | 火藥共和國 | hum | hat=tricorn, w=musket |
| p_grenade | 擲彈兵 | 火藥共和國 | hum | hat=mitre, w=none |
| p_drummer | 鼓手 | 火藥共和國 | hum | hat=shako, w=drum |
| p_hussar | 驃騎兵 | 火藥共和國 | mount | hat=shako, w=sabre, mount=horse |
| p_cannon | 加農砲 | 火藥共和國 | mach | mach=cannon |
| p_balloon | 熱氣球轟炸 | 火藥共和國 | mach | mach=balloon, fly=9 |
| d_scim | 彎刀兵 | 沙丘蘇丹國 | hum | hat=turban, w=scimitar |
| d_dart | 毒鏢手 | 沙丘蘇丹國 | hum | hat=veil, w=blowpipe |
| d_camel | 駱駝弓騎 | 沙丘蘇丹國 | mount | hat=turban, w=bow, mount=camel |
| d_fire | 火瓶手 | 沙丘蘇丹國 | hum | hat=veil, w=none |
| d_carpet | 飛毯法師 | 沙丘蘇丹國 | hum | hat=turban, w=staff, fly=3.5, prop=carpet |
| d_djinn | 巨靈 | 沙丘蘇丹國 | hum | hat=topknot, w=none, size=2.6, skin=#5aa0ff, 無腿, fly=1.2 |
| s_skel | 骷髏兵 | 白骨軍團 | hum | hat=none, w=rustysword, skin=#e8e4d0, skeleton |
| s_archer | 骷髏弓手 | 白骨軍團 | hum | hat=none, w=bow, skin=#e8e4d0, skeleton |
| s_necro | 亡靈法師 | 白骨軍團 | hum | hat=hood, w=skullstaff, skin=#b8c4a8 |
| s_wraith | 怨靈 | 白骨軍團 | hum | hat=hood, w=scythe, skin=#b6c5d6, 無腿, fly=1 |
| s_vamp | 吸血伯爵 | 白骨軍團 | hum | hat=vamp, w=rapier, skin=#d9d2e9 |
| s_abom | 縫合巨像 | 白骨軍團 | hum | hat=none, w=cleaver, size=2.8, skin=#9fae8a |
| m_wrench | 扳手工匠 | 蒸汽工會 | hum | hat=goggles, w=wrench |
| m_flame | 火焰噴射兵 | 蒸汽工會 | hum | hat=gasmask, w=flamer |
| m_bombbot | 自走炸彈 | 蒸汽工會 | mach | mach=bombbot, size=0.8 |
| m_tesla | 特斯拉線圈 | 蒸汽工會 | mach | mach=tesla |
| m_tank | 蒸汽坦克 | 蒸汽工會 | mach | mach=tank |
| m_mech | 機甲泰坦 | 蒸汽工會 | hum | hat=visor, w=fist, size=3.6, skin=#9aa3ad |
| a_appr | 學徒法師 | 奧術學院 | hum | hat=wizard, w=wand |
| a_pyro | 火球法師 | 奧術學院 | hum | hat=wizard, w=staff |
| a_cleric | 聖職者 | 奧術學院 | hum | hat=halo, w=staff |
| a_blink | 閃現劍士 | 奧術學院 | hum | hat=hood, w=sword |
| a_summon | 召喚師 | 奧術學院 | hum | hat=wizard, w=book |
| a_arch | 大法師 | 奧術學院 | hum | hat=wizard, w=staff, size=1.3 |
| a_elem | 石元素 | 奧術學院 | hum | hat=none, w=fist, size=1.5, skin=#8c8c8c, 隱藏(召喚物) |
| y_duck | 鴨鴨投手 | 玩具箱 | hum | hat=propeller, w=none |
| y_pillow | 枕頭戰士 | 玩具箱 | hum | hat=nightcap, w=pillow |
| y_boxer | 彈簧拳擊手 | 玩具箱 | hum | hat=none, w=glove |
| y_windup | 發條士兵 | 玩具箱 | hum | hat=toyhat, w=sword |
| y_confetti | 彩帶大砲 | 玩具箱 | mach | mach=confetti |
| y_teddy | 泰迪熊巨人 | 玩具箱 | hum | hat=bearears, w=none, size=3, skin=#a0703c, bear |
| o_palisade | 木柵欄 | 工事 | mach | mach=palisade |
| o_wall | 石牆 | 工事 | mach | mach=wall |
| o_gate | 城門 | 工事 | mach | mach=gate |
| o_tower | 箭塔 | 工事 | mach | mach=tower |
| o_barrel | 炸藥桶 | 工事 | mach | mach=barrel |
| o_keep | 主堡 | 工事 | mach | mach=keep |
