# 01 北渠舊泵站外圍路段

全圖 A → B（或 B2）→ C → D，縱深 234 m；接上首領房後是 280 m。首領房由 `art/pump` 另外提供，這裡不重做。牆外的大彎管從 A 段起點一路沿堤走到泵房，是全線的方向標。

- **與首領房的接法**：D 的終點就是泵房南側的外門罩。房間南捲門是固定封死的，走到門前由遊戲轉場，落點用 D 裡的 `Ref_RoomEntry`（等於房間的 p）。
- **房間代用外觀**：`RoomProxy` 是泵房南面與窺窗裡的白錶，只給路段遠看用。載入真正的首領房時，把整個 `RoomProxy` 隱藏。
- **世界位移**：房間放在 (0, 0)，D 放在 (16, 47.2)。房間南牆外面在 z = 47.0，兩邊留 0.2 m，不重疊。
- **模擬戰**：首領房本來就能單獨載入，不需要這裡的任何檔案。
- **多段同時載入**：每檔的 `SharedWorld`（大彎管、水廠廠房、遠山、天空）內容與世界座標相同，只留一份。
- 預覽在 `preview/`。

## 地形

- A：退水渠底，中央是一條 +1.5 m 的彎曲淤泥脊，兩端緩坡，左右都能繞；護坡把視線收在渠內。
- B：乾沉砂池低 2 m，刮砂橋由西低向東高斜跨；東側巡檢台維持地面高，可以俯看池底。
- C：過濾間，兩排粗格柵錯開半格，看得見另一側的人；中段低 1.2 m，最後兩條齊地排水槽指向南門。
- B2：+2 m 外堤，東側是寬直道，西側是管架下的半遮蔽通道，兩邊在切開的舊管旁會合。
- D：整隊區，兩條白瓷洗靴槽、一排靴子、外門罩、窺窗。

「重機路線最大坡度」在 A 段量到的是淤泥脊尾端的薄唇（高不到 0.2 m）；上脊的主坡是 1:11。

## 重建

```
python3 build.py A|B|B2|C|D
python3 ../lib/verify.py . A B B2 C D
python3 render.py A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "D=16,47.2 C=10,65.2 B=7,129.2 B2=7,129.2 A=12,209.2"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `pump_D.glb` | 整隊區・洗靴槽 | 16×18 | 16, 47.2 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `pump_C.glb` | 過濾間 | 28×64 | 10, 65.2 | -1.2 ～ 0 | (14, 0, 64) → (14, 0, 0) |
| `pump_B.glb` | 沉砂池 | 34×80 | 7, 129.2 | -2 ～ 0 | (17, 0, 80) → (17, 0, 0) |
| `pump_B2.glb` | 堤上換管線 | 34×80 | 7, 129.2 | 0 ～ 2 | (17, 0, 80) → (17, 0, 0) |
| `pump_A.glb` | 退水渠底 | 24×72 | 12, 209.2 | 0 ～ 1.5 | (12, 0, 72) → (12, 0, 0) |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6)；`Ref_RoomEntry` (8, 0, -8.2) |
| C | `In` (14, 0, 64)；`Out` (14, 0, 0)；`Mob_C_1` (17.6, -1.2, 37.6)；`Mob_C_2` (4.4, -0.6, 21)；`Elite_C_1` (24.6, 0, 13.4) |
| B | `In` (17, 0, 80)；`Out` (17, 0, 0)；`Mob_B_1` (15, -2, 55)；`Mob_B_2` (29, 0, 50)；`Elite_B_1` (4.6, -2, 28) |
| B2 | `In` (17, 0, 80)；`Out` (17, 0, 0)；`Mob_B2_1` (24, 1.58, 60)；`Mob_B2_2` (22, 2, 27)；`Elite_B2_1` (29, 0.95, 66) |
| A | `In` (12, 0, 72)；`Out` (12, 0, 0)；`Mob_A_1` (5.4, 0, 47)；`Mob_A_2` (19.4, 0, 34)；`Mob_A_3` (18.6, 0, 11.4) |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| D | 29,584 | 14 | 4.27 | 平地 | 3.9 | 是 | 是 | 是 | 8 |
| C | 74,437 | 16 | 8.75 | 1 : 10.0 | 4.51 | 是 | 是 | 是 | 14 |
| B | 72,818 | 15 | 8.6 | 1 : 9.5 | 2.93 | 是 | 是 | 是 | 0 |
| B2 | 57,897 | 15 | 6.98 | 1 : 9.5 | 2.87 | 是 | 是 | 是 | 358 |
| A | 68,742 | 15 | 7.96 | 1 : 4.9 | 5.5 | 是 | 是 | **否** | 2 |

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| D | city 512×512、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512 | 48.0 |
| C | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B2 | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| A | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512 | 55.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| D＋C＋B | 55.0 | 是 |
| C＋B2 | 55.0 | 是 |
| B＋A | 59.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
