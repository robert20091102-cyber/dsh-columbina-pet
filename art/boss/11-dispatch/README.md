# 11 卡俄斯｜山口總調度場

全圖 A → B（或 B2）→ C → D → 首領房，縱深 408 m。六座高低不齊的出線塔在山脊下呈扇形展開，從 A 段坡頂第一次露出，一路到房間都是同一組、同一位置。

- **模擬戰**：只載入 `dispatch_Room.glb` ＋ `dispatch_Seal.glb`。防護閘升起就是封場，沉下時閘外是一小段整備棚。
- **連戰**：載入房間與 D，不要放 Seal。五片 `Pivot_RailGate_1`～`5` 各自向下滑 2.72 m 收入地槽。
- **末車兩個階段**：預設兩節都停在東側界外。第二階段隱藏 `LastCar_Leaves`，露出後面的亮窗小屋與維修線 `Maintenance_Reveal`。場內不變，模擬戰可任選一組。
- **登車門**：`Pivot_BoardingDoor` 向界外開 100 度，外側是平接的登車月臺（`Exit_Landing`）。
- **任務物**：`LastPassenger`（長椅、行李、車上名單）在 `Story` 群組，隱藏後不留洞。
- **多段同時載入**：每檔的 `SharedWorld`（出線塔、岩壁、山脊、山口地面、天空）內容與世界座標相同，只留一份，優先留房間那份。
- 預覽在 `preview/`。隊員是專案既有角色；卡俄斯沒有素材，用深色替身加六支翼形比例件代測。

## 檢查結果

- 中央兩座塔相距 70 m，比其他間距寬；從 p 看去，六翼展開時落在兩塔之間的淡色天空（`room_entry.jpg`）。
- 房間上空 32 m 內沒有架空線與雨棚；四個外角都是斜切的低牆，能換向。
- 塔頂沒有紅燈，號牌用稻草黃與中文數字；場地沒有紫色或霓虹光。
- 東南登車口橫看西北遠角見 `room_reverse.jpg`。

## 地形

- A：避難列車之間的縱向車道，東側是 1.05 m 高月臺，暗棚後上 2 m 坡頂。月臺只有階梯，重機走車道，不影響通關。
- B：上層 3.5 m 天橋自左切右；下層外線沉到 −2.5 m，從橋下交叉通過，淨高 5 m 以上。
- C：駝峰坪抬高 1.4 m，六軌收成兩軌；北端雨棚每過一跨少一格。
- B2：−3.5 m 防雪廊，六道編號側窗；靠山側維修坡再抬高 1.2 m，後段合流。

## 重建

```
python3 build.py Room|Seal|A|B|B2|C|D
python3 ../lib/verify.py . Room Seal A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=30,64 C=14,82 B=16,182 B2=16,182 A=21,302"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `dispatch_Room.glb` | 山口總調度場 | 76×64 | 0, 0 | 0 ～ 0 | 南門門檻 (38, 0, 64) |
| `dispatch_Seal.glb` | 防護閘外的整備棚 | 76×64 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `dispatch_D.glb` | 整隊區・控制棚 | 16×18 | 30, 64 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `dispatch_C.glb` | 六線匯流坪 | 48×100 | 14, 82 | 0 ～ 1.4 | (24, 0, 100) → (24, 0, 0) |
| `dispatch_B.glb` | 山口聯絡橋 | 44×120 | 16, 182 | -2.5 ～ 3.5 | (22, 0, 120) → (22, 0, 0) |
| `dispatch_B2.glb` | 雪崩防護廊 | 44×120 | 16, 182 | -3.5 ～ 0 | (22, 0, 120) → (22, 0, 0) |
| `dispatch_A.glb` | 避難列車廊 | 34×106 | 21, 302 | 0 ～ 2 | (17, 0, 106) → (17, 0, 0) |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `dispatch_Room.glb` | `Pivot_RailGate_1` | 35.12, 0, 64.38 | — | 移動 (0, -2.72, 0) | 防護閘分段沉入地槽，建議由中央往兩側錯開 0.15 秒 |
| `dispatch_Room.glb` | `Pivot_RailGate_2` | 36.56, 0, 64.38 | — | 移動 (0, -2.72, 0) | 防護閘分段沉入地槽，建議由中央往兩側錯開 0.15 秒 |
| `dispatch_Room.glb` | `Pivot_RailGate_3` | 38, 0, 64.38 | — | 移動 (0, -2.72, 0) | 防護閘分段沉入地槽，建議由中央往兩側錯開 0.15 秒 |
| `dispatch_Room.glb` | `Pivot_RailGate_4` | 39.44, 0, 64.38 | — | 移動 (0, -2.72, 0) | 防護閘分段沉入地槽，建議由中央往兩側錯開 0.15 秒 |
| `dispatch_Room.glb` | `Pivot_RailGate_5` | 40.88, 0, 64.38 | — | 移動 (0, -2.72, 0) | 防護閘分段沉入地槽，建議由中央往兩側錯開 0.15 秒 |
| `dispatch_Room.glb` | `Pivot_BoardingDoor` | 76.4, 0, 52.14 | y | 100° | 登車門，向界外開 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (38, 0, 56)；`P_Ally_1` (34, 0, 56)；`P_Ally_2` (42, 0, 56)；`P_Ally_3` (36, 0, 58.5)；`P_Ally_4` (40, 0, 58.5)；`P_Boss_1` (38, 0, 10)；`Obj_1` (12, 0, 32)；`Obj_2` (64, 0, 29)；`Out` (61, 0, 53)；`Air_1` (15, 0, 15)；`Air_2` (60, 0, 14)；`Air_3` (59, 0, 47)；`Air_4` (17, 0, 48)；`Gate` (38, 0, 64)；`Gather` (38, 0, 58.5)；`Exit` (76, 0, 50)；`In` (38, 0, 64)；`Exit_Landing` (78.6, 0, 50)；`Ref_FlightCeiling` (38, 32, 32)；`Ref_LastCar` (82.9, 0, 49.4) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (24, 0, 100)；`Out` (24, 0, 0)；`Mob_C_1` (20, 1.4, 72)；`Mob_C_2` (31, 1.2, 48)；`Mob_C_3` (31, 0, 12.4)；`Elite_C_1` (21, 0.46, 40.6) |
| B | `In` (22, 0, 120)；`Out` (22, 0, 0)；`Mob_B_1` (12, 3.5, 71)；`Mob_B_2` (31.4, 3.5, 47)；`Mob_B_3` (10, -1.21, 24)；`Elite_B_1` (34, 2.12, 28) |
| B2 | `In` (22, 0, 120)；`Out` (22, 0, 0)；`Mob_B2_1` (27, -3.5, 80)；`Mob_B2_2` (32, -3.5, 54)；`Mob_B2_3` (13.4, -2.3, 60)；`Elite_B2_1` (24, -1.36, 18) |
| A | `In` (17, 0, 106)；`Out` (17, 0, 0)；`Mob_A_1` (18.6, 0, 82)；`Mob_A_2` (20.6, 0, 56)；`Mob_A_3` (28.4, 1.05, 57)；`Mob_A_4` (17, 1.03, 15) |

封場輪廓 `Limit`（閉合，x, z）：(10, 0) → (66, 0) → (76, 10) → (76, 54) → (66, 64) → (10, 64) → (0, 54) → (0, 10)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_SwitchRoom_W` | [6, 20, 5, 5] | 3.2 |
| `Wall_SwitchRoom_E` | [65, 39, 5, 5] | 3.2 |
| `Low_SwitchBox_S` | [19, 43, 6, 2] | 0.95 |
| `Low_SwitchBox_N` | [51, 19, 6, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 81,978 | 15 | 9.59 | 平地 | 3.26 | 是 | 是 | — | 0 |
| D | 34,974 | 14 | 5.34 | 平地 | 3.56 | 是 | 是 | 是 | 0 |
| C | 83,313 | 15 | 9.62 | 1 : 10.0 | 2.9 | 是 | 是 | 是 | 2 |
| B | 124,340 | 16 | 14.12 | 1 : 9.4 | 2.5 | 是 | 是 | 是 | 1 |
| B2 | 83,985 | 15 | 9.94 | 1 : 9.6 | 3.3 | 是 | 是 | 是 | 38 |
| A | 85,785 | 15 | 9.88 | 1 : 9.2 | 2.89 | **否** Mob_A_3 | 是 | 是 | 7 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：99.0 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| Seal | conc 512×512、decal 1024×1024、deck 1024×1024、metal 512×512、paint 512×512、wood 512×512 | 16.0 |
| D | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 53.67 |
| C | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B2 | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 53.67 |
| A | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 55.0 | 是 |
| 房＋D＋C | 55.0 | 是 |
| D＋C＋B | 55.0 | 是 |
| C＋B2 | 55.0 | 是 |
| B＋A | 55.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
