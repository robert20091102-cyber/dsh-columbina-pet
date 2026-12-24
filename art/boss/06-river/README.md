# 06 翠衡君｜懸江水府

全圖 A → B（或 B2）→ C → D → 首領房，縱深 342 m。東側是高水位的靜水（−1.6 m），西側是壩下急流（−14 m）。

- **模擬戰**：只載入 `river_Room.glb` ＋ `river_Seal.glb`。水門關著就是封場；開著時門外是一小段入府橋。
- **連戰**：載入房間與 D，兩扇水門各向一側平移收進門墩，不要放 Seal。
- **多段同時載入**：每檔的 `SharedWorld`（六道閘肋、河面、兩岸、天空）內容與世界座標相同，只留一份，優先留房間那份。
- **渡船**：`Pivot_Ferry` 交付時靠岸；`Boat_Docked`、`Boat_Away` 是靠岸與離岸兩個停船接點。繫泊船都在 `Boats` 群組。
- **任務物**：`Story` 群組（救生圈與船鉤、絞盤記事與燈），隱藏後不留洞。
- 預覽在 `preview/`。隊員是專案既有角色；翠衡君沒有素材，用白衣、翡翠髮色、持薙刀的比例人代測。

## 檢查結果

- 指定鏡頭（東南舷門朝西橫拍，`room_reverse.jpg`）：橫掃路徑兩端都在同一片乾淨石坪上；轉角石座刻有「上游」「下游」，東側是平水與船隊，西側欄外直落壩下。
- 中央 36 m 橫向刀路沒有立柱，長簷在場外，場內沒有任何頂上物。
- 繫纜座與纜盤箱的外框與房間表一致；絞盤、纜繩都收在石欄外。

## 地形

- A：兩艘擱淺船之間的沙道低 1.5 m，西側棧橋維持平路。
- B：西側石岸 +2 m 是主路，東側低路穿兩座水榭；中段有木階互通（步行）。
- B2：壩腹乾渠 −3 m，頂上四口天光井；東側旁路穿兩個檢修孔。
- C：中央寬坡 +2 m 過厚石門，北側再由卸貨坡下回平地；扇形石階與兩側石階是步行捷徑，重機走中央坡。


## 重建

```
python3 build.py Room|Seal|A|B|B2|C|D
python3 ../lib/verify.py . Room Seal A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=22,48 C=8,66 B=10,146 B2=10,146 A=11,248"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `river_Room.glb` | 懸江水府 | 60×48 | 0, 0 | 0 ～ 0 | 南門門檻 (30, 0, 48) |
| `river_Seal.glb` | 入府橋封口 | 60×48 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `river_D.glb` | 整隊區・府前橋頭 | 16×18 | 22, 48 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `river_C.glb` | 分洪門闕 | 44×80 | 8, 66 | 0 ～ 2 | (22, 0, 80) → (22, 0, 0) |
| `river_B.glb` | 沉箱水街 | 40×102 | 10, 146 | 0 ～ 2 | (20, 0, 102) → (20, 0, 0) |
| `river_B2.glb` | 洩洪暗道 | 40×102 | 10, 146 | -3 ～ 0 | (20, 0, 102) → (20, 0, 0) |
| `river_A.glb` | 退潮船灘 | 38×94 | 11, 248 | -1.5 ～ 0 | (19, 0, 94) → (19, 0, 0) |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `river_Room.glb` | `Pivot_WaterGate_W` | 28.47, 0, 48.61 | x 平移 | —° | 向西平移 3.2 m 收進門墩 |
| `river_Room.glb` | `Pivot_WaterGate_E` | 31.53, 0, 48.61 | x 平移 | —° | 向東平移 3.2 m 收進門墩 |
| `river_Room.glb` | `Pivot_FerryDoor_L` | 56.87, 0, 42.69 | y | -95° | 舷門，朝水面外開 |
| `river_Room.glb` | `Pivot_FerryDoor_R` | 54.69, 0, 44.87 | y | 95° | 舷門，朝水面外開 |
| `river_Room.glb` | `Pivot_Ferry` | 60.73, -1.6, 48.73 | 平移 | 靠岸 → 離岸 (+23, 0, +14) | 渡船，靠岸與離岸兩個停船點 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (30, 0, 41)；`P_Ally_1` (26, 0, 41)；`P_Ally_2` (34, 0, 41)；`P_Ally_3` (28, 0, 43.5)；`P_Ally_4` (32, 0, 43.5)；`P_Boss_1` (30, 0, 8)；`Obj_1` (10, 0, 17)；`Obj_2` (50, 0, 27)；`Out` (50, 0, 36)；`Gate` (30, 0, 48)；`Gather` (30, 0, 42.5)；`Exit` (55.5, 0, 43.5)；`In` (30, 0, 48)；`Boat_Docked` (60.73, -1.6, 48.73)；`Boat_Away` (83.73, -1.6, 62.73)；`Exit_Landing` (57.3, 0, 45.3) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (22, 0, 80)；`Out` (22, 0, 0)；`Mob_C_1` (14.6, 2, 37.6)；`Mob_C_2` (33, 0, 25)；`Mob_C_3` (40.4, 0, 7.4)；`Elite_C_1` (25, 2, 40.4) |
| B | `In` (20, 0, 102)；`Out` (20, 0, 0)；`Mob_B_1` (9, 2, 62)；`Mob_B_2` (12.6, 2, 36)；`Elite_B_1` (33, 0, 21.4) |
| B2 | `In` (20, 0, 102)；`Out` (20, 0, 0)；`Mob_B2_1` (20, -3, 52)；`Mob_B2_2` (13.4, -3, 44.6)；`Mob_B2_3` (35.8, -3, 50)；`Elite_B2_1` (24.4, -0.36, 8.4) |
| A | `In` (19, 0, 94)；`Out` (19, 0, 0)；`Mob_A_1` (18.6, -1.5, 41.4)；`Mob_A_2` (23.6, -1.5, 46)；`Mob_A_3` (4.4, 0, 22) |

封場輪廓 `Limit`（閉合，x, z）：(9, 0) → (51, 0) → (60, 9) → (60, 39) → (51, 48) → (9, 48) → (0, 39) → (0, 9)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_Bollard_W` | [6, 23, 5, 5] | 3.2 |
| `Wall_Bollard_E` | [49, 14, 5, 5] | 3.2 |
| `Low_CableBox_S` | [15, 33, 5, 2] | 0.95 |
| `Low_CableBox_N` | [40, 11, 5, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 115,763 | 14 | 11.55 | 平地 | 2.38 | 是 | 是 | — | 0 |
| D | 75,146 | 13 | 8.22 | 平地 | 2.98 | 是 | 是 | 是 | 3 |
| C | 129,267 | 14 | 13.13 | 1 : 9.5 | 2.9 | 是 | 是 | 是 | 8 |
| B | 154,379 | 14 | 15.0 | 1 : 9.5 | 2.38 | 是 | 是 | 是 | 2 |
| B2 | 120,686 | 15 | 12.72 | 1 : 9.3 | 2.65 | 是 | 是 | 是 | 3 |
| A | 110,837 | 15 | 11.26 | 1 : 9.7 | 2.78 | 是 | 是 | 是 | 15 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：6.07 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| Seal | cloth 256×256、decal 1024×1024、deck 1024×1024、metal 512×512、paint 512×512、stone 512×512、wood 512×512 | 16.33 |
| D | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| C | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| B2 | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |
| A | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 55.0 |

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
