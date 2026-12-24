# 03 蝕刻官｜轉播塔・消磁檔案廳

全圖 A → B（或 B2）→ C → D → 首領房，縱深 318 m。

- **模擬戰**：只載入 `degauss_Room.glb` ＋ `degauss_Seal.glb`。隔音門關著就是封場；開著時門外是封口件的帶庫端景。
- **連戰**：載入房間與 D，四片隔音門向兩側縮進牆腔。
- **滿櫃／空櫃**：把 `Cabinet_Contents_Full` 隱藏，沿牆檔案櫃就是空櫃；櫃體本身完整，掩體尺寸不變。
- **多段同時載入**：每檔的 `SharedWorld`（天線、山坡、遠山、天空）內容與世界座標相同，只留一份，優先留房間那份。
- **任務物**：`Story` 群組（紙簽、手提鐵盒、待銷毀帶匣），隱藏後不留洞。
- **地標**：`Landmark_Fork` 雙叉天線。各段都用同一組世界座標，屋頂天窗的開口對準它；八條拉線從 A 段錨座一路接回叉臂。
- 預覽在 `preview/`。隊員是專案既有角色；蝕刻官沒有素材，用深衣淺髮的比例人代測。

## 檢查結果

- 指定鏡頭（西北任務點經西櫃邊緣看東南門，`room_reverse.jpg`）：西櫃右側留有脫離直射的路，櫃角到東南門之間是乾淨地面。
- 進場（`room_entry.jpg`）：天光落在北牆最後一格帶櫃，首領背後是舊白穿孔板；天窗裡看得到兩叉。
- 掩體以外的場內沒有落地障礙，中央淨高 13 m。

## 地形

- A：西側平路長廊、東側 +2.5 m 坡道，兩座錨座錯開擋斷直視。
- B：西半平層書庫、東半 −2 m 送帶槽，中間隔窗互見，北端匯合。
- B2：+2 m 弧形平台，百葉隔出內外路，北端兩段坡長不同（30 m 與 19 m）。
- C：主線平地；西側卸貨台 +1 m 是側路。

## 重建

```
python3 build.py Room|Seal|A|B|B2|C|D
python3 ../lib/verify.py . Room A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=15,42 C=7,60 B=5,138 B2=5,138 A=8,226"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `degauss_Room.glb` | 轉播塔・消磁檔案廳 | 46×42 | 0, 0 | 0 ～ 0 | 南門門檻 (23, 0, 42) |
| `degauss_Seal.glb` | 南門封口 | 46×42 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `degauss_D.glb` | 整隊區・監聽室 | 16×18 | 15, 42 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `degauss_C.glb` | 消磁線 | 32×78 | 7, 60 | 0 ～ 1 | (16, 0, 78) → (16, 0, 0) |
| `degauss_B.glb` | 雙層帶庫 | 36×88 | 5, 138 | -2 ～ 0 | (18, 0, 88) → (18, 0, 0) |
| `degauss_B2.glb` | 天線維修臺 | 36×88 | 5, 138 | 0 ～ 2 | (18, 0, 88) → (18, 0, 0) |
| `degauss_A.glb` | 拉線坡 | 30×92 | 8, 226 | 0 ～ 2.5 | (15, 0, 92) → (15, 0, 0) |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `degauss_Room.glb` | `Pivot_SoundDoor_L1` | 22.24, 0, 42.22 | x 平移 | —° | 向西平移 3.33 m 縮入牆腔 |
| `degauss_Room.glb` | `Pivot_SoundDoor_L2` | 20.72, 0, 42.38 | x 平移 | —° | 向西平移 1.81 m 縮入牆腔 |
| `degauss_Room.glb` | `Pivot_SoundDoor_R1` | 23.76, 0, 42.22 | x 平移 | —° | 向東平移 3.33 m 縮入牆腔 |
| `degauss_Room.glb` | `Pivot_SoundDoor_R2` | 25.28, 0, 42.38 | x 平移 | —° | 向東平移 1.81 m 縮入牆腔 |
| `degauss_Room.glb` | `Pivot_ExitDoor_N` | 46.3, 0, 33.45 | y | -100° | 朝界外開 |
| `degauss_Room.glb` | `Pivot_ExitDoor_S` | 46.3, 0, 36.55 | y | 100° | 朝界外開 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (23, 0, 35)；`P_Ally_1` (19, 0, 35)；`P_Ally_2` (27, 0, 35)；`P_Ally_3` (21, 0, 37.5)；`P_Ally_4` (25, 0, 37.5)；`P_Boss_1` (22, 0, 7)；`Obj_1` (8, 0, 10)；`Obj_2` (39, 0, 23)；`Out` (38, 0, 35)；`Air_1` (23, 0, 18)；`Air_2` (28, 0, 28)；`Gate` (23, 0, 42)；`Gather` (23, 0, 36.5)；`Exit` (46.2, 0, 35)；`In` (23, 0, 42)；`Exit_Landing` (49.6, 0, 35.2) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (16, 0, 78)；`Out` (16, 0, 0)；`Mob_C_1` (24.6, 0, 45.6)；`Mob_C_2` (4.2, 1, 21)；`Elite_C_1` (16, 0, 36.4) |
| B | `In` (18, 0, 88)；`Out` (18, 0, 0)；`Mob_B_1` (16.4, 0, 48)；`Mob_B_2` (31.4, -2, 47)；`Mob_B_3` (7.4, 0, 14) |
| B2 | `In` (18, 0, 88)；`Out` (18, 0, 0)；`Mob_B2_1` (14.8, 2, 57)；`Mob_B2_2` (4.6, 1.66, 33)；`Elite_B2_1` (17.6, 2, 42.6) |
| A | `In` (15, 0, 92)；`Out` (15, 0, 0)；`Mob_A_1` (22.6, 2.5, 60)；`Mob_A_2` (13.6, 1.8, 36.6)；`Mob_A_3` (5, 0, 22) |

封場輪廓 `Limit`（閉合，x, z）：(3, 0) → (43, 0) → (46, 3) → (46, 39) → (43, 42) → (3, 42) → (0, 39) → (0, 3)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_Degausser_W` | [10, 15, 5, 5] | 3.2 |
| `Wall_Degausser_E` | [31, 22, 5, 5] | 3.2 |
| `Low_ReelCart_S` | [8, 27, 6, 2] | 0.95 |
| `Low_ReelCart_N` | [30, 11, 6, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 95,111 | 15 | 10.04 | 平地 | 3.33 | 是 | 是 | — | 0 |
| D | 19,488 | 12 | 3.52 | 平地 | 4.59 | 是 | 是 | 是 | 5 |
| C | 70,038 | 13 | 8.01 | 1 : 9.0 | 4.39 | 是 | 是 | 是 | 1 |
| B | 126,060 | 14 | 14.36 | 1 : 9.2 | 5.18 | 是 | 是 | 是 | 3 |
| B2 | 36,360 | 13 | 5.14 | 1 : 9.3 | 2.4 | 是 | 是 | 是 | 6 |
| A | 43,988 | 15 | 6.07 | 1 : 9.2 | 3.69 | 是 | 是 | 是 | 1 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：13.0 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 45.67 |
| Seal | cloth 256×256、decal 1024×1024、deck 1024×1024、metal 512×512、paint 512×512 | 13.67 |
| D | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 45.67 |
| C | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 45.67 |
| B | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| B2 | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、plate_base 512×512、plate_normal 512×512、plate_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 45.67 |
| A | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、net 256×256、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 54.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 45.7 | 是 |
| 房＋D＋C | 45.7 | 是 |
| D＋C＋B | 49.7 | 是 |
| C＋B2 | 53.7 | 是 |
| B＋A | 54.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
