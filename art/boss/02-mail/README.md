# 02 斗篷女｜斷郵高架・風廊轉運庭

全圖 A → B（或 B2）→ C → D → 首領房，縱深 316 m。這一份同時是後面場地的美術與品質基準。

- **模擬戰**：只載入 `mail_Room.glb` ＋ `mail_Seal.glb`（南門封口件）。房間自帶外景。
- **連戰**：載入房間與 D，`Pivot_SouthFlap` 倒平後就是來路；不要放 `mail_Seal.glb`。
- **低血量**：另疊 `mail_Curtain.glb`（略暗的窗簾背板），荊棘附著點是 `Thorn_1`～`Thorn_6`。
- **任務物**：都在 `Story` 群組，整組隱藏後地面、牆面都是完整的。
- **車窗倒影**：車窗材質叫 `Mirror`，只映淡天光，換掉這個材質就能放真正的倒影。
- 預覽在 `preview/`。Rin、Bastion、Vesper、Iris 等是專案既有角色；斗篷女沒有素材，用深色懸浮替身代測。

## 檢查結果

- 指定鏡頭（東南矮箱朝西北，`room_reverse.jpg`）：懸浮替身和離身鐮刀都落在天光前，兩者之間有空隙，輪廓分得開。
- `compare_640.jpg`：同鏡位的正常光與中性光，縮成 640×360 的彩色和灰階。
- 已用算圖確認：翻板車閘放平、西南便門全開、任務物隱藏、封口件與窗簾件疊上後都沒有破洞。

## 重建

```
export PYTHONPATH=<bpy 5.x、pillow、numpy、scipy> CJK_FONT=<思源黑體或 Noto Sans CJK>
python3 build.py Room|Seal|Curtain|A|B|B2|C|D
python3 ../lib/verify.py . Room A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=17,44 C=6,62 B=8,134 B2=8,134 A=12,230"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `mail_Room.glb` | 斷郵高架・風廊轉運庭 | 50×44 | 0, 0 | 0 ～ 0 | 南門門檻 (25, 0, 44) |
| `mail_Seal.glb` | 南門封口 | 50×44 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `mail_Curtain.glb` | 窗簾背板 | 50×44 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `mail_D.glb` | 整隊區 | 16×18 | 17, 44 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `mail_C.glb` | 吊索收費口 | 38×72 | 6, 62 | 0 ～ 1.5 | (19, 0, 72) → (19, 0, 0) |
| `mail_B.glb` | 廢車編組 | 34×96 | 8, 134 | 0 ～ 1.2 | (17, 0, 96) → (17, 0, 0) |
| `mail_B2.glb` | 橋腹回郵道 | 34×96 | 8, 134 | -2.5 ～ 0 | (17, 0, 96) → (17, 0, 0) |
| `mail_A.glb` | 逆向匝道 | 26×86 | 12, 230 | 0 ～ 2 | (13, 0, 86) → (13, 0, 0) |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `mail_Room.glb` | `Pivot_SouthFlap` | 25, 0.06, 44.2 | x | 88° | 交付時立起封場；繞 +x 轉 88 度，朝南倒平在 D 的地面上 |
| `mail_Room.glb` | `Pivot_SWDoor_L` | 3.98, 0, 42.29 | y | 100° | 朝界外開 |
| `mail_Room.glb` | `Pivot_SWDoor_R` | 1.71, 0, 40.02 | y | -100° | 朝界外開 |
| `mail_C.glb` | `Pivot_Barrier_1` | 10.08, 2.55, 37.75 | z | -80° | 交付時抬起 |
| `mail_C.glb` | `Pivot_Barrier_2` | 19.68, 2.55, 37.75 | z | -80° | 交付時抬起 |
| `mail_C.glb` | `Pivot_Barrier_3` | 29.28, 2.55, 37.75 | z | -80° | 交付時抬起 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (25, 0, 37)；`P_Ally_1` (21, 0, 37)；`P_Ally_2` (29, 0, 37)；`P_Ally_3` (23, 0, 39.5)；`P_Ally_4` (27, 0, 39.5)；`P_Boss_1` (25, 0, 10)；`Obj_1` (9, 0, 18)；`Obj_2` (41, 0, 27)；`Out` (10, 0, 35)；`Air_1` (15, 0, 19)；`Air_2` (34, 0, 21)；`Air_3` (25, 0, 28)；`Gate` (25, 0, 44)；`Gather` (25, 0, 38.5)；`Exit` (2.86, 0, 41.14)；`Exit_Pickup` (-8.67, -1.5, 52.67)；`In` (25, 0, 44)；`Thorn_1` (-0.6, 3.3, 9)；`Thorn_2` (-0.6, 3.3, 35)；`Thorn_3` (12, 1.15, -0.5)；`Thorn_4` (38, 1.15, -0.5)；`Thorn_5` (50.3, 3.9, 12)；`Thorn_6` (50.3, 3.9, 32) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (19, 0, 72)；`Out` (19, 0, 0)；`Mob_C_1` (11.6, 1.39, 24)；`Mob_C_2` (27.6, 1.5, 33)；`Elite_C_1` (32.6, 0.9, 19.4) |
| B | `In` (17, 0, 96)；`Out` (17, 0, 0)；`Mob_B_1` (12.6, 1.2, 60.8)；`Mob_B_2` (27.6, 1.2, 20.6)；`Elite_B_1` (18.6, 1.2, 40) |
| B2 | `In` (17, 0, 96)；`Out` (17, 0, 0)；`Mob_B2_1` (8.4, -2.5, 60)；`Mob_B2_2` (23.2, -2.5, 50)；`Mob_B2_3` (28.6, -2.5, 36.6)；`Elite_B2_1` (17, -0.01, 5.6) |
| A | `In` (13, 0, 86)；`Out` (13, 0, 0)；`Mob_A_1` (6.4, 1.53, 47)；`Mob_A_2` (19.4, 0, 34)；`Mob_A_3` (20.8, 0, 14.6) |

封場輪廓 `Limit`（閉合，x, z）：(6, 0) → (44, 0) → (50, 6) → (50, 38) → (44, 44) → (6, 44) → (0, 38) → (0, 6)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_MailLift_W` | [5, 22, 5, 4] | 3.2 |
| `Wall_MailLift_E` | [40, 15, 5, 4] | 3.2 |
| `Low_WheelStop_N` | [14, 12, 4, 2] | 0.95 |
| `Low_WheelStop_S` | [32, 30, 4, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 86,176 | 17 | 9.19 | 平地 | 4.55 | 是 | 是 | — | 2 |
| D | 23,892 | 14 | 4.12 | 平地 | 3.02 | 是 | 是 | 是 | 0 |
| C | 50,284 | 16 | 6.78 | 1 : 9.3 | 2.87 | 是 | 是 | 是 | 1 |
| B | 84,874 | 16 | 9.47 | 1 : 9.2 | 2.36 | 是 | 是 | 是 | 1 |
| B2 | 50,510 | 15 | 6.8 | 1 : 8.8 | 5.39 | 是 | 是 | 是 | 0 |
| A | 63,572 | 15 | 7.83 | 1 : 8.5 | 5.3 | 是 | 是 | 是 | 0 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：7.94 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、net 256×256、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 47.33 |
| Seal | conc 512×512、decal 1024×1024、deck 1024×1024、metal 512×512、paint 512×512 | 14.67 |
| Curtain | cloth 256×256、metal 512×512 | 1.67 |
| D | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 47.0 |
| C | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |
| B | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |
| B2 | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| A | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 51.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 47.3 | 是 |
| 房＋D＋C | 51.3 | 是 |
| D＋C＋B | 51.0 | 是 |
| C＋B2 | 51.0 | 是 |
| B＋A | 51.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
