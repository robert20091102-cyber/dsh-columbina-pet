# 08 Raven｜風切驗車場

全圖 A → B（或 B2）→ C → D → 首領房，縱深 360 m。北側是主線車道，東側有一道高架橋。

- **模擬戰**：只載入 `weigh_Room.glb` ＋ `weigh_Seal.glb`，用完整車門。攔車鋼門關著就是封場；開著時門外是一小段車道。
- **連戰**：載入房間與 D，兩扇鋼門各平移 3.3 m 收進聲屏外側牆腔，不要放 Seal。
- **車門兩種外觀**：完整門是房間內的 `Door_Intact`。隱藏它、載入 `weigh_DoorCut.glb`（同原點）就是斜切車門，上半截留在車上，下半截靠在車邊，半張封條各在一截上。
- **空車位**：隱藏 `EscortTruck` 與 `Story` 的鐵盒，載入 `weigh_EmptyBay.glb` 封板。
- **任務物**：`Story` 群組。`IronBoxes_7` 是門內七個鐵盒，`WitnessBag` 是證人遮棚的隨身物，隱藏後不留洞。
- **追車**：A 的 `ChasedTruck_OnViaduct` 是高架上的押運車，劇情推進後可隱藏。
- **多段同時載入**：每檔的 `SharedWorld`（驗車尺架、高架、主線、城市、天空）內容與世界座標相同，只留一份，優先留房間那份。
- 預覽在 `preview/`。隊員是專案既有角色；Raven 沒有素材，用淺髮深衣持劍的比例人代測。

## 檢查結果

- 指定鏡頭（東南 out 朝左前方，`room_reverse.jpg`）：中央橫向開闊帶只有深淺兩塊鋪面與橫縫，沒有車道線、箭頭或發光線。
- 押運車接點（西北）與證人遮棚（東北）相距約 36 m，遠處槍口參考點 `Ref_FarMuzzle` 在兩者之間偏北，從玩家落點看得出插入線。
- 吊架、標尺、燈柱都在界外，場內沒有頂上物。
- 西扇鋼門有一道斜切缺口，站在 D 東側可順著它看到押運車。

## 地形

- A：長彎車道與內彎檢查道並行，檢查道抬高 1.4 m。右方高架先露出押運車，再被聲屏牆截斷。
- B：上層 +3 m 由左切向右，低層 −3 m 由右繞到左；交叉處橋板厚 0.84 m，下方淨高 5.1 m。上層聲屏留一段矮欄，可瞥見驗車場。
- B2：−2 m 筆直機務槽，三對錯開的輪軸檢查口；東側兩條橫向通道接到平行直道。
- C：磅臺齊地，三層門框由窄到寬；東側側道低 1.2 m，中段有石階（步行）。

## 重建

```
python3 build.py Room|Seal|DoorCut|EmptyBay|A|B|B2|C|D
python3 ../lib/verify.py . Room Seal A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=22,46 C=12,64 B=10,144 B2=10,144 A=16,256"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `weigh_Room.glb` | 風切驗車場 | 60×46 | 0, 0 | 0 ～ 0 | 南門門檻 (30, 0, 46) |
| `weigh_Seal.glb` | 攔車鋼門外的短車道 | 60×46 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `weigh_D.glb` | 整隊區・雨刷台 | 16×18 | 22, 46 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `weigh_C.glb` | 空載磅房 | 36×80 | 12, 64 | -1.2 ～ 0 | (18, 0, 80) → (18, 0, 0) |
| `weigh_B.glb` | 交疊匝橋 | 40×112 | 10, 144 | -3 ～ 3 | (20, 0, 112) → (20, 0, 0) |
| `weigh_B2.glb` | 檢車地槽 | 40×112 | 10, 144 | -2 ～ 0 | (20, 0, 112) → (20, 0, 0) |
| `weigh_A.glb` | 空車追道 | 28×104 | 16, 256 | 0 ～ 1.4 | (14, 0, 104) → (14, 0, 0) |
| `weigh_DoorCut.glb` | 斜切車門 | 60×46 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `weigh_EmptyBay.glb` | 空車位封板 | 60×46 | 0, 0 | 0 ～ 0 | 跟房間同原點 |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `weigh_Room.glb` | `Pivot_SteelGate_W` | 28.32, 0, 46.42 | — | 移動 (-3.3, 0, 0) | 平移收進聲屏外側牆腔 |
| `weigh_Room.glb` | `Pivot_SteelGate_E` | 31.68, 0, 46.42 | — | 移動 (3.3, 0, 0) | 平移收進聲屏外側牆腔 |
| `weigh_Room.glb` | `Pivot_ExitDoor` | 60.22, 0, 38.66 | y | 100° | 人員撤離門，向界外開，重機可過 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (30, 0, 39)；`P_Ally_1` (26, 0, 39)；`P_Ally_2` (34, 0, 39)；`P_Ally_3` (28, 0, 41.5)；`P_Ally_4` (32, 0, 41.5)；`P_Boss_1` (31, 0, 9)；`Obj_1` (12, 0, 14)；`Obj_2` (48, 0, 12)；`Out` (51, 0, 37)；`Gate` (30, 0, 46)；`Gather` (30, 0, 40.5)；`Exit` (60, 0, 37)；`In` (30, 0, 46)；`Ref_TruckDoor` (12, 1.1, -1.3)；`Ref_Witness` (48.4, 0.5, -2.7)；`Ref_FarMuzzle` (31, 2, -24)；`Exit_Landing` (62.6, 0, 37) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (18, 0, 80)；`Out` (18, 0, 0)；`Mob_C_1` (31, -1.2, 45)；`Mob_C_2` (30.6, -1.2, 27)；`Elite_C_1` (9.4, 0, 20.6) |
| B | `In` (20, 0, 112)；`Out` (20, 0, 0)；`Mob_B_1` (26.88, 3, 46)；`Mob_B_2` (28.25, -3, 68)；`Mob_B_3` (9, -2.46, 34)；`Elite_B_1` (13.12, -3, 46) |
| B2 | `In` (20, 0, 112)；`Out` (20, 0, 0)；`Mob_B2_1` (28.6, -2, 72.4)；`Mob_B2_2` (28.6, -2, 43.4)；`Elite_B2_1` (20, -0.84, 14) |
| A | `In` (14, 0, 104)；`Out` (14, 0, 0)；`Mob_A_1` (22.56, 0, 45.4)；`Mob_A_2` (22, 0, 23.6)；`Mob_A_3` (8, 0, 6.4) |

封場輪廓 `Limit`（閉合，x, z）：(5, 0) → (55, 0) → (60, 5) → (60, 41) → (55, 46) → (5, 46) → (0, 41) → (0, 5)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_PowerHouse_W` | [6, 21, 6, 4] | 3.2 |
| `Wall_PowerHouse_E` | [48, 23, 6, 4] | 3.2 |
| `Low_InspectRack_S` | [17, 29, 5, 2] | 0.95 |
| `Low_InspectRack_N` | [38, 15, 5, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 73,654 | 12 | 8.84 | 平地 | 3.3 | 是 | 是 | — | 1 |
| D | 44,595 | 11 | 6.13 | 平地 | 3.75 | 是 | 是 | 是 | 0 |
| C | 85,207 | 13 | 10.06 | 1 : 10.0 | 3.05 | 是 | 是 | 是 | 3 |
| B | 125,187 | 13 | 14.09 | 1 : 9.3 | 3.76 | 是 | 是 | 是 | 5 |
| B2 | 111,884 | 14 | 12.59 | 1 : 9.5 | 3.75 | 是 | 是 | 是 | 2 |
| A | 93,417 | 14 | 10.75 | 1 : 10.0 | 3.35 | 是 | 是 | 是 | 11 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：99.0 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 47.0 |
| D | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 47.0 |
| C | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |
| B | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |
| B2 | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |
| A | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 47.0 | 是 |
| 房＋D＋C | 51.0 | 是 |
| D＋C＋B | 51.0 | 是 |
| C＋B2 | 51.0 | 是 |
| B＋A | 51.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
