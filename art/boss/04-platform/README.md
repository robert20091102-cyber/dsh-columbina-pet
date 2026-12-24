# 04 折返線貨運月台外圍路段

全圖 A → B（或 B2）→ C → D，縱深 304 m；接上首領房後約 359 m。首領房由 `art/platform` 另外提供，這裡不重做。兩股鐵軌一路分開又折回，盡頭的雙線號牌架是地標。

- **與首領房的接法**：房間南面在 p（x = 34）的位置是實牆，兩道捲門在 x = 22 與 37。所以 D 以自己的防煙門作為終點，門開後由遊戲轉場，落點用 D 裡的 `Ref_RoomEntry`（等於房間的 p）。
- **防煙門**：`Pivot_SmokeDoor_W`、`Pivot_SmokeDoor_E` 各向外側平移 3.72 m，收在門洞兩側牆前。檔案預設關閉，因此檢查表裡 D 的 Out 是「門關著」的結果；門開後淨寬 7.4 m。
- **房間代用外觀**：`RoomProxy` 是門洞後看見的雙軌站場。載入真正的首領房時，把整個 `RoomProxy` 隱藏。
- **世界位移**：房間放在 (0, 0)，D 放在 (26, 55.2)。房間南牆外面在 z = 55.0。
- **模擬戰**：首領房本來就能單獨載入，不需要這裡的任何檔案。
- **多段同時載入**：每檔的 `SharedWorld`（雙線號牌架、站場地面、市街、黃昏天空）內容與世界座標相同，只留一份。
- 紅光留給首領的巨鉗，路段上的燈與號誌都用暖黃。
- 預覽在 `preview/`。

## 地形

- A：單線隧道緩彎，中段下沉 1.6 m；左右交替三個半圓避車灣，灣頂開口有天光。
- B：一股走 +3 m 跨線橋，另一股降到 −3 m 從橋下穿過，淨高 5 m 以上。
- C：卸貨前坪，兩側 +1.1 m 卸貨台；棚頂由封閉漸漸打開，北段一整格是露天。
- B2：抽空的車庫，中央天井可以斜切；西側 −2 m 維修槽有棚遮，兩路在出口前會合。
- D：隧道末端的整隊區，里程牌、長椅、兩側修補過的瓷磚。

## 重建

```
python3 build.py A|B|B2|C|D
python3 ../lib/verify.py . A B B2 C D
python3 render.py A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "D=26,55.2 C=12,73.2 B=13,157.2 B2=13,157.2 A=21,265.2"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `platform_D.glb` | 整隊區・隧道末端 | 16×18 | 26, 55.2 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `platform_C.glb` | 卸貨前坪 | 44×84 | 12, 73.2 | 0 ～ 1.1 | (22, 0, 84) → (22, 0, 0) |
| `platform_B.glb` | 轉轍坡 | 42×108 | 13, 157.2 | -3 ～ 3 | (21, 0, 108) → (21, 0, 0) |
| `platform_B2.glb` | 抽空的車庫 | 42×108 | 13, 157.2 | -2 ～ 0 | (21, 0, 108) → (21, 0, 0) |
| `platform_A.glb` | 隧道避車灣 | 26×94 | 21, 265.2 | -1.6 ～ 0 | (13, 0, 94) → (13, 0, 0) |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `platform_D.glb` | `Pivot_SmokeDoor_W` | 8, 0, 1.32 | — | [-3.72, 0, 0] | 防煙門，向兩側平移 3.72 m；D 以這道門作為終點，與首領房由遊戲轉場 |
| `platform_D.glb` | `Pivot_SmokeDoor_E` | 8, 0, 1.32 | — | [3.72, 0, 0] | 防煙門，向兩側平移 3.72 m；D 以這道門作為終點，與首領房由遊戲轉場 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6)；`Ref_RoomEntry` (8, 0, -8.2) |
| C | `In` (22, 0, 84)；`Out` (22, 0, 0)；`Mob_C_1` (36.4, 1.1, 42)；`Mob_C_2` (7.8, 1.1, 44)；`Elite_C_1` (22, 0, 33) |
| B | `In` (21, 0, 108)；`Out` (21, 0, 0)；`Mob_B_1` (19.85, 3, 56)；`Mob_B_2` (31.35, -3, 72)；`Mob_B_3` (10.65, -3, 36)；`Elite_B_1` (9.5, -1.66, 21) |
| B2 | `In` (21, 0, 108)；`Out` (21, 0, 0)；`Mob_B2_1` (31, 0, 88)；`Mob_B2_2` (16.4, 0, 34)；`Mob_B2_3` (22, 0, 64)；`Elite_B2_1` (6.7, -1.78, 26.4) |
| A | `In` (13, 0, 94)；`Out` (13, 0, 0)；`Mob_A_1` (4.6, -1.6, 66.6)；`Mob_A_2` (21.2, -1.6, 44)；`Elite_A_1` (5.2, -1.6, 23) |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| D | 23,623 | 15 | 4.25 | 平地 | 4.05 | **否** Out | 是 | **否** | 0 |
| C | 75,004 | 14 | 8.81 | 1 : 10.0 | 2.66 | 是 | 是 | 是 | 1 |
| B | 100,015 | 13 | 11.52 | 1 : 9.7 | 5.5 | 是 | 是 | 是 | 3 |
| B2 | 90,263 | 16 | 10.21 | 1 : 9.7 | 3.28 | 是 | 是 | 是 | 0 |
| A | 67,717 | 14 | 8.27 | 1 : 10.0 | 3.99 | 是 | 是 | 是 | 116 |

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| D | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| C | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B | city 512×512、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 52.0 |
| B2 | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| A | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| D＋C＋B | 55.0 | 是 |
| C＋B2 | 55.0 | 是 |
| B＋A | 55.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
