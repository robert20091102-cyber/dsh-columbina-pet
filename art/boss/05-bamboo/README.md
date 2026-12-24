# 05 茶山引水閘外圍路段

全圖 A → B（或 B2）→ C → D，縱深 278 m；接上首領房後約 331 m。首領房由 `art/bamboo` 另外提供，這裡不重做。白牆灰瓦與圓窗照首領房的院牆做法；兩座錯開半個屋身的木閘樓立在主屋後方，是全線的方向標。

- **與首領房的接法**：房間南面的院牆在 x = 28 沒有門，所以 D 以自己的木格門作為終點，門開後由遊戲轉場，落點用 D 裡的 `Ref_RoomEntry`（等於房間的 p）。
- **木格門**：`Pivot_WoodGate_W`、`Pivot_WoodGate_E` 各向外側平移 3.68 m，收在門洞兩側牆前。檔案預設關閉，因此檢查表裡 D 的 Out 是「門關著」的結果；門開後淨寬 7.3 m。
- **房間代用外觀**：`RoomProxy` 是門洞後看見的庭院、院牆與主屋。載入真正的首領房時，把整個 `RoomProxy` 隱藏。
- **如果 D 和首領房要同時載入**：房間南牆外的竹叢 `Bamboo_33`、`Bamboo_34` 會伸進 D 的範圍，需要先隱藏這兩叢。
- **世界位移**：房間放在 (0, 0)，D 放在 (20, 53.4)。房間南牆外面在 z = 53.1。
- **模擬戰**：首領房本來就能單獨載入，不需要這裡的任何檔案。
- **多段同時載入**：每檔的 `SharedWorld`（雙閘樓、梯田、竹叢、遠山、天空）內容與世界座標相同，只留一份。
- 茶樹與竹叢都用降飽和的灰綠，鮮綠留給墨竹和兩道影子。
- 預覽在 `preview/`。

## 地形

- A：西側乾渠直通，渠底留一段段斷開的亮水線；東側 +2 m 田埂夾在兩畦茶樹之間，兩條路隨 S 彎並行，中途有茶棚。
- B：兩道 +1.2 m 弧形平橋繞過廢水車，從橋心可以越過水車下緣看見對面；會合後走進下坡的斜廊。環道鋪放射狀木板，板面比底面高 1.6 cm；南側坡道上的板邊（z 82.5–83.7）會讓坡度讀數變成 1:7.3，坡面本身仍是 1:9.6。
- C：入口窄廊，之後展開成兩片錯位的半月形曬坪，遠坪高 1.4 m；竹篩都靠外牆。
- B2：−2.5 m 石砌洩水槽，兩側是可以對看的狹窗牆；西岸平行一條高路，可以繞過槽底。
- D：整隊區，排隊的空桶、修過三次的扁擔、陶甕與竹篩都靠牆。

## 重建

```
python3 build.py A|B|B2|C|D
python3 ../lib/verify.py . A B B2 C D
python3 render.py A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "D=20,53.4 C=9,71.4 B=10,147.4 B2=10,147.4 A=14,243.4"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `bamboo_D.glb` | 整隊區・竹門外 | 16×18 | 20, 53.4 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `bamboo_C.glb` | 曬茶坪 | 38×76 | 9, 71.4 | 0 ～ 1.4 | (19, 0, 76) → (19, 0, 0) |
| `bamboo_B.glb` | 雨廊對渡 | 36×96 | 10, 147.4 | 0 ～ 1.2 | (18, 0, 96) → (18, 0, 0) |
| `bamboo_B2.glb` | 借山水道 | 36×96 | 10, 147.4 | -2.5 ～ 0 | (18, 0, 96) → (18, 0, 0) |
| `bamboo_A.glb` | 枯渠茶埂 | 28×88 | 14, 243.4 | 0 ～ 2 | (14, 0, 88) → (14, 0, 0) |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `bamboo_D.glb` | `Pivot_WoodGate_W` | 8, 0, 1.2 | — | [-3.68, 0, 0] | 木格門，向兩側平移 3.68 m；D 以這道門作為終點，與首領房由遊戲轉場 |
| `bamboo_D.glb` | `Pivot_WoodGate_E` | 8, 0, 1.2 | — | [3.68, 0, 0] | 木格門，向兩側平移 3.68 m；D 以這道門作為終點，與首領房由遊戲轉場 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6)；`Ref_RoomEntry` (8, 0, -8.4) |
| C | `In` (19, 0, 76)；`Out` (19, 0, 0)；`Mob_C_1` (7.4, 0, 47)；`Mob_C_2` (23, 0, 42)；`Mob_C_3` (17, 1.4, 21)；`Elite_C_1` (30.4, 1.4, 18) |
| B | `In` (18, 0, 96)；`Out` (18, 0, 0)；`Mob_B_1` (5.4, 1.2, 56)；`Mob_B_2` (30.6, 1.2, 62)；`Elite_B_1` (18, 0.4, 24) |
| B2 | `In` (18, 0, 96)；`Out` (18, 0, 0)；`Mob_B2_1` (19.89, -2.5, 50)；`Mob_B2_2` (21.15, -2.5, 33)；`Elite_B2_1` (8, 0, 30) |
| A | `In` (14, 0, 88)；`Out` (14, 0, 0)；`Mob_A_1` (7.6, 0, 54)；`Mob_A_2` (20.21, 2, 40)；`Elite_A_1` (6.4, 0, 15) |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| D | 100,946 | 13 | 10.92 | 1 : 221.3 | 3.9 | **否** Out | 是 | **否** | 14 |
| C | 143,783 | 13 | 14.5 | 1 : 9.3 | 2.47 | 是 | 是 | 是 | 34 |
| B | 158,678 | 14 | 16.45 | 1 : 7.3 | 3.58 | 是 | 是 | 是 | 27 |
| B2 | 183,744 | 14 | 18.18 | 1 : 9.8 | 2.63 | 是 | 是 | 是 | 10 |
| A | 140,633 | 14 | 14.4 | 1 : 9.5 | 2.4 | 是 | 是 | 是 | 9 |

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| D | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 53.67 |
| C | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 53.67 |
| B | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 53.67 |
| B2 | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 53.67 |
| A | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 53.67 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| D＋C＋B | 53.7 | 是 |
| C＋B2 | 53.7 | 是 |
| B＋A | 53.7 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
