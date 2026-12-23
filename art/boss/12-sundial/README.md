# 12 晷司・瑟菈｜主爐日晷宮

全圖 A → B（或 B2）→ C → D → 首領房，縱深 384 m。斜跨主爐上空的晷針從 A 段轉角後第一次露出針尖，之後每段都在同一位置，進殿後從西北天窗橫過。

- **模擬戰**：只載入 `sundial_Room.glb` ＋ `sundial_Seal.glb`。陶板門關上就是封場，打開時門外是一段前廳；城市亮窗與值班室都保留，沒有結局狀態。
- **連戰**：載入房間與 D，兩扇 `Pivot_CeramicDoor_W/E` 向南開 90 度收進 D 段門側壁龕，不要放 Seal。這道門同時是入口與回程口。
- **日冕掛點**：`Ref_Corona_Anchor` 在門楣上方，與門扇分離。
- **維修接點**：東側 `Pivot_MaintenanceDoor` 向界外開 100 度，外側平臺有 `Exit_Landing`。
- **主爐外罩兩套**：閉合是房間內 `FurnaceShroud_Closed`。隱藏它、載入 `sundial_FurnaceOpen.glb`（同原點）就是展開，露出分段散熱片。兩者都在界外，不改場內。
- **城市分區熄燈**：亮窗依街區分成 `CityLights_1`～`5` 五個獨立節點，隱藏哪個就熄哪一區，建築輪廓仍在。
- **任務物**：值班室窗檯上的 `DutyCup` 在 `Story` 群組，隱藏後不留洞。
- **多段同時載入**：每檔的 `SharedWorld`（晷針、主爐、露臺、城市、天空）內容與世界座標相同，只留一份，優先留房間那份。
- 預覽在 `preview/`。隊員是專案既有角色；瑟菈沒有素材，用深色替身加金色背環比例件代測。

## 檢查結果

- 場內上空最低的晷針離地 34.8 m；從 p 看，晷針由西北外牆挑出，不從首領頭頂長出來（`room_entry.jpg`）。
- 地面只有嵌平短刻度與三道漸細接縫，沒有發光圓盤或整圈地紋。
- 從北側控制臺回看，南門與最初的值班室同框（`room_reverse.jpg`）；南門前 12 m 內沒有障礙。
- 控制臺只有中間兩組常用把手露金屬底色。

## 地形

- A：兩側三層支線開關，中段緩坡抬高 2.5 m；左右錯開的兩座開關廊可從底下穿行。
- B：西側典禮長廊抬高 3 m，窄窗朝城；東側低路繞行陶瓷母排。
- C：控制池低 2 m，西廊是側翼路線，東廊由捲簾截斷，只能走到兩端。
- B2：−3.5 m 散熱廊，陶瓷翅片中島分成東西兩道弧路，頂上長縫先落下晷針方向的光。

## 重建

```
python3 build.py Room|Seal|FurnaceOpen|A|B|B2|C|D
python3 ../lib/verify.py . Room Seal A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=23,58 C=8,76 B=9,170 B2=9,170 A=13,282"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `sundial_Room.glb` | 主爐日晷宮 | 62×58 | 0, 0 | 0 ～ 0 | 南門門檻 (31, 0, 58) |
| `sundial_Seal.glb` | 陶板門外的前廳 | 62×58 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `sundial_D.glb` | 整隊區・簽署桌 | 16×18 | 23, 58 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `sundial_C.glb` | 值班中庭 | 46×94 | 8, 76 | -2 ～ 0 | (23, 0, 94) → (23, 0, 0) |
| `sundial_B.glb` | 停爐議廊 | 44×112 | 9, 170 | 0 ～ 3 | (22, 0, 112) → (22, 0, 0) |
| `sundial_B2.glb` | 冷卻片地下廊 | 44×112 | 9, 170 | -3.5 ～ 0 | (22, 0, 112) → (22, 0, 0) |
| `sundial_A.glb` | 萬戶配電街 | 36×102 | 13, 282 | 0 ～ 2.5 | (18, 0, 102) → (18, 0, 0) |
| `sundial_FurnaceOpen.glb` | 主爐外罩展開 | 62×58 | 0, 0 | 0 ～ 0 | 跟房間同原點 |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `sundial_Room.glb` | `Pivot_CeramicDoor_W` | 27.32, 0, 58.5 | y | -90° | 陶板門向南開，收進 D 段門側壁龕；與日冕掛點 Corona_Anchor 分離 |
| `sundial_Room.glb` | `Pivot_CeramicDoor_E` | 34.68, 0, 58.5 | y | 90° | 陶板門向南開，收進 D 段門側壁龕；與日冕掛點 Corona_Anchor 分離 |
| `sundial_Room.glb` | `Pivot_MaintenanceDoor` | 62.5, 0, 42.4 | y | 100° | 維修接點，向界外開，供連戰接下一關 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (31, 0, 50)；`P_Ally_1` (27, 0, 50)；`P_Ally_2` (35, 0, 50)；`P_Ally_3` (29, 0, 52.5)；`P_Ally_4` (33, 0, 52.5)；`P_Boss_1` (31, 0, 17)；`Obj_1` (31, 0, 9)；`Obj_2` (49, 0, 29)；`Out` (31, 0, 53)；`Air_1` (16, 0, 25)；`Air_2` (46, 0, 25)；`Air_3` (31, 0, 31)；`Gate` (31, 0, 58)；`Gather` (31, 0, 52.5)；`Exit` (62, 0, 40)；`In` (31, 0, 58)；`Exit_Landing` (65, 0, 40)；`Ref_Corona_Anchor` (31, 9.4, 57.6)；`Ref_DroneIntercept` (31, 0, 45)；`Ref_FurnaceCore` (31, 14, -31) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (23, 0, 94)；`Out` (23, 0, 0)；`Mob_C_1` (21, -1.61, 63)；`Mob_C_2` (4.6, 0, 36)；`Mob_C_3` (30.8, 0, 5.6)；`Elite_C_1` (23, -2, 42) |
| B | `In` (22, 0, 112)；`Out` (22, 0, 0)；`Mob_B_1` (22.6, 0, 82)；`Mob_B_2` (36.6, 0, 56)；`Mob_B_3` (22, 0, 32)；`Elite_B_1` (7.4, 3, 48) |
| B2 | `In` (22, 0, 112)；`Out` (22, 0, 0)；`Mob_B2_1` (11, -3.5, 64)；`Mob_B2_2` (32.6, -3.5, 54)；`Mob_B2_3` (27, -1.57, 20)；`Elite_B2_1` (14, -3.5, 45) |
| A | `In` (18, 0, 102)；`Out` (18, 0, 0)；`Mob_A_1` (13, 2.24, 76)；`Mob_A_2` (24, 2.5, 53)；`Mob_A_3` (8.6, 2.5, 61)；`Mob_A_4` (28, 2.5, 39) |

封場輪廓 `Limit`（閉合，x, z）：(12, 0) → (50, 0) → (62, 12) → (62, 46) → (50, 58) → (12, 58) → (0, 46) → (0, 12)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_SwitchCabinet_W` | [7, 24, 5, 6] | 3.2 |
| `Wall_SwitchCabinet_E` | [50, 32, 5, 6] | 3.2 |
| `Low_OperatorDesk_S` | [16, 39, 5, 2] | 0.95 |
| `Low_OperatorDesk_N` | [41, 17, 5, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 100,146 | 12 | 11.05 | 平地 | 3.6 | 是 | 是 | — | 19 |
| D | 51,256 | 13 | 6.46 | 平地 | 4.0 | 是 | 是 | 是 | 9 |
| C | 127,353 | 15 | 13.46 | 1 : 9.3 | 4.89 | 是 | 是 | 是 | 1 |
| B | 124,462 | 15 | 12.92 | 1 : 9.3 | 5.06 | 是 | 是 | 是 | 0 |
| B2 | 130,605 | 14 | 13.82 | 1 : 9.6 | 4.18 | 是 | 是 | 是 | 1 |
| A | 135,902 | 13 | 14.35 | 1 : 9.4 | 4.09 | 是 | 是 | 是 | 2 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：34.88 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 45.67 |
| Seal | cloth 256×256、conc 512×512、decal 1024×1024、deck 1024×1024、leaf 512×512、metal 512×512、paint 512×512、wood 512×512 | 17.67 |
| D | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |
| C | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B2 | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |
| A | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、tile_base 512×512、tile_normal 512×512、tile_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 45.7 | 是 |
| 房＋D＋C | 55.0 | 是 |
| D＋C＋B | 55.0 | 是 |
| C＋B2 | 55.0 | 是 |
| B＋A | 55.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
