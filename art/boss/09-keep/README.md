# 09 軍官｜守橋軍械要塞

全圖 A → B（或 B2）→ C → D → 首領房，縱深 360 m。整條路線架在一座跨越峽谷的鐵橋上，兩座載重塔把山脊夾在中間。

- **模擬戰**：只載入 `keep_Room.glb` ＋ `keep_Seal.glb`。落閘關著就是封場；升起後門外是一小段門廊。
- **連戰**：載入房間與 D，`Pivot_DropGate` 上升 5.5 m 收進門樓，不要放 Seal。
- **落閘兩種外觀**：完整的是房間內 `DropGate_Intact`。隱藏它、載入 `keep_GateDamaged.glb`（同原點）就是受損門，右下角有外翻破口。
- **吊架兩種外觀**：完整的是 `Rig_Load_Whole`。隱藏它、載入 `keep_RigCut.glb` 就是被切開的上下兩段：上段仍吊在臂上，下段卡在北側界外橋緣，沒有掉進場內。
- **貨梯導軌**：正常是 `LiftDoor_Rail_Clear`；同一個 RigCut 檔內的 `LiftDoor_Rail_Jammed` 是卡住狀態件，可單獨使用。
- **任務物**：`Story` 群組。`LunchBench` 在貨梯內、`BladeTags` 是西牆一排刀牌（缺一塊），隱藏後不留洞。
- **多段同時載入**：每檔的 `SharedWorld`（載重塔、鐵橋、峽谷、山脊、要塞樓、天空）內容與世界座標相同，只留一份，優先留房間那份。
- 預覽在 `preview/`。隊員是專案既有角色；軍官沒有素材，用淺金髮、深衣、雙短刀的比例人代測。

## 檢查結果

- 從玩家落點看，山脊在左、吊架在右，中間隔著一段天空，軍官站位上方沒有吊物或刀形。
- 從東側貨梯低視角（`room_reverse.jpg`）看回中央，液壓機兩側都有完整重機路線。
- 場內上空沒有任何物件；載重塔、吊臂都在界外。

## 地形

- A：中央重車道齊平，東側檢修道低 2 m，中段有石階（步行）。前兩道拒馬斜放、第三道偏正面，把視線推向右前方堡門。
- B：西側 +3 m 裝卸坡穿過圓形空砲座的後部，東側地面路繞砲座外圈半圈，兩線在厚門前合流。
- B2：−3 m 橋腹棧道，兩側寬桁架開口外是峽谷，頂板三個圓孔可看到載重塔。
- C：南半是交錯短巷，北半抬高 1.5 m 成筆直鑄造線，最後一道隔牆讓路線右轉，載重塔底才露出來。

## 已知限制

- B2 橋腹與 C 屋簷下偏暗，預覽另外加了補光；遊戲端請在 `Lamps` 節點位置放燈。

## 重建

```
python3 build.py Room|Seal|GateDamaged|RigCut|A|B|B2|C|D
python3 ../lib/verify.py . Room Seal A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=15,44 C=5,62 B=2,150 B2=2,150 A=6,262"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `keep_Room.glb` | 守橋軍械要塞 | 46×44 | 0, 0 | 0 ～ 0 | 南門門檻 (23, 0, 44) |
| `keep_Seal.glb` | 落閘外的門廊 | 46×44 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `keep_D.glb` | 整隊區・換班鐘 | 16×18 | 15, 44 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `keep_C.glb` | 鑄刀班工場 | 36×88 | 5, 62 | 0 ～ 1.5 | (18, 0, 88) → (18, 0, 0) |
| `keep_B.glb` | 機砲堡內街 | 42×112 | 2, 150 | 0 ～ 3 | (21, 0, 112) → (21, 0, 0) |
| `keep_B2.glb` | 橋腹吊運線 | 42×112 | 2, 150 | -3 ～ 0 | (21, 0, 112) → (21, 0, 0) |
| `keep_A.glb` | 橋頭拒馬線 | 34×98 | 6, 262 | -2 ～ 0 | (17, 0, 98) → (17, 0, 0) |
| `keep_GateDamaged.glb` | 落閘受損 | 46×44 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `keep_RigCut.glb` | 被切開的吊架與卡住的導軌 | 46×44 | 0, 0 | 0 ～ 0 | 跟房間同原點 |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `keep_Room.glb` | `Pivot_DropGate` | 23, 0, 44.4 | — | 移動 (0, 5.5, 0) | 落閘上升開啟，收進門樓 |
| `keep_Room.glb` | `Pivot_LiftDoor` | 46.24, 0, 17 | — | 移動 (0, 0, 4.1) | 貨梯防火門，沿導軌平移；RigCut 檔另有卡住狀態的導軌件 |
| `keep_Room.glb` | `Pivot_RescueDoor` | 46.26, 0, 36.64 | y | 100° | 救援出口，向界外開，重機可過 |
| `keep_GateDamaged.glb` | `Pivot_DropGate_Damaged` | 23, 0.1, 44.4 | — | 移動 (0, 5.4, 0) | 替換 DropGate_Intact |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (23, 0, 37)；`P_Ally_1` (19, 0, 37)；`P_Ally_2` (27, 0, 37)；`P_Ally_3` (21, 0, 39.5)；`P_Ally_4` (25, 0, 39.5)；`P_Boss_1` (23, 0, 9)；`Obj_1` (37, 0, 17)；`Obj_2` (9, 0, 27)；`Out` (38, 0, 35)；`Gate` (23, 0, 44)；`Gather` (23, 0, 38.5)；`Exit` (46, 0, 35)；`In` (23, 0, 44)；`Lift` (46, 0, 17)；`Lift_Inside` (49, 0, 17)；`Exit_Landing` (48.6, 0, 35)；`Ref_RigCut` (29.3, 14, -12.8) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (18, 0, 88)；`Out` (18, 0, 0)；`Mob_C_1` (9.6, 0, 69.6)；`Mob_C_2` (26.4, 0, 57)；`Mob_C_3` (18, 1.5, 34)；`Elite_C_1` (23.6, 1.11, 15.4) |
| B | `In` (21, 0, 112)；`Out` (21, 0, 0)；`Mob_B_1` (25.4, 0, 78)；`Mob_B_2` (34.6, 0, 40)；`Mob_B_3` (24.4, 3, 57.6)；`Elite_B_1` (9.4, 3, 46) |
| B2 | `In` (21, 0, 112)；`Out` (21, 0, 0)；`Mob_B2_1` (15, -3, 71)；`Mob_B2_2` (27, -3, 52)；`Mob_B2_3` (13.4, -3, 41)；`Elite_B2_1` (21, -0.82, 13.4) |
| A | `In` (17, 0, 98)；`Out` (17, 0, 0)；`Mob_A_1` (13.4, 0, 65)；`Mob_A_2` (8, 0, 47.4)；`Mob_A_3` (4.6, 0, 10.8)；`Mob_A_4` (28.8, 0, 5.6) |

封場輪廓 `Limit`（閉合，x, z）：(5, 0) → (41, 0) → (46, 5) → (46, 39) → (41, 44) → (5, 44) → (0, 39) → (0, 5)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_ArmourPress_W` | [5, 16, 4, 6] | 3.2 |
| `Wall_ArmourPress_E` | [37, 23, 4, 6] | 3.2 |
| `Low_SteelBlock_S` | [12, 31, 4, 2] | 0.95 |
| `Low_SteelBlock_N` | [30, 11, 4, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 71,977 | 12 | 8.3 | 平地 | 3.4 | 是 | 是 | — | 6 |
| D | 45,410 | 13 | 6.04 | 平地 | 3.9 | 是 | 是 | 是 | 0 |
| C | 79,445 | 14 | 9.12 | 1 : 9.3 | 2.5 | 是 | 是 | 是 | 0 |
| B | 114,203 | 14 | 12.53 | 1 : 9.3 | 2.8 | 是 | 是 | 是 | 2 |
| B2 | 100,070 | 14 | 11.32 | 1 : 9.5 | 3.29 | 是 | 是 | 是 | 11 |
| A | 94,052 | 14 | 10.99 | 1 : 9.2 | 5.5 | 是 | 是 | 是 | 4 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：31.42 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、plate_base 512×512、plate_normal 512×512、plate_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512 | 42.67 |
| Seal | conc 512×512、decal 1024×1024、deck 1024×1024、metal 512×512、paint 512×512 | 14.67 |
| D | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、flow 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、plate_base 512×512、plate_normal 512×512、plate_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512 | 47.0 |
| C | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、plate_base 512×512、plate_normal 512×512、plate_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| B | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、plate_base 512×512、plate_normal 512×512、plate_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| B2 | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、plate_base 512×512、plate_normal 512×512、plate_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| A | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、plate_base 512×512、plate_normal 512×512、plate_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512 | 53.67 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 42.7 | 是 |
| 房＋D＋C | 51.0 | 是 |
| D＋C＋B | 51.0 | 是 |
| C＋B2 | 49.7 | 是 |
| B＋A | 57.7 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
