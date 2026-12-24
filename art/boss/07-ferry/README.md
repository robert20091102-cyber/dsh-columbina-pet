# 07 霜蟬｜雪渡斷橋臺

全圖 A → B（或 B2）→ C → D → 首領房，縱深 340 m。西側與北側是結薄冰的渡河（−4.2 m），東側是褐黑山壁。

- **模擬戰**：只載入 `ferry_Room.glb` ＋ `ferry_Seal.glb`。防風折門關著就是封場；開著時門外是一小段檐廊。
- **連戰**：載入房間與 D，四片折門依 `Pivot_WindDoor_*` 收到門柱外側，不要放 Seal。
- **繩索兩套外觀**：繃緊是房間內的 `Ropes_Taut`；被斬斷是另檔 `ferry_RopesCut.glb`（同原點）。隱藏前者、載入後者即可，室內木板不變。
- **三種用途**：敵對決鬥、共同護船（`Ally_Cicada`、`Ref_FarShore_Attack`、`Boat_Docked`）、單房模擬共用同一個房間。建築上沒有旗幟、站隊結果或死亡痕跡。
- **多段同時載入**：每檔的 `SharedWorld`（索塔、河面、山壁、對岸村子、天空）內容與世界座標相同，只留一份，優先留房間那份。
- **任務物**：`Story` 群組（渡船便條與毯子、人數籤），隱藏後不留洞。
- 預覽在 `preview/`。隊員是專案既有角色；霜蟬沒有素材，用白髮白衣持長劍的比例人代測。
- 岩洞與崖洞的補光只在預覽場景裡，遊戲端請在吊燈位置放燈。

## 檢查結果

- 指定鏡頭（`room_air.jpg` 仰拍、`room_reverse.jpg` 反向）：白色比例人後方是深灰乾木與褐黑山壁，薄霜只在護板外沿與岩階。
- 三個借力點上方沒有任何頂上物；兩條渡繩都從索塔往外側離場，不經過 air 投影。
- 對岸只有一戶亮燈（西岸坡台），在 D 的檐廊下第一次看見。

## 地形

- A：西側避風低路與東側 +2 m 風口並行，中間屋列以石階互通（步行）。
- B：外側半廊平走，內側岩洞下沉 2 m；三個視窗都朝向同一條引渡繩。
- B2：崖洞下到 −3 m 河床，兩塊巨石分成三道，再走木排緩坡回平地。
- C：東側坡上舊橋面 +2.5 m，西側折返坡下回渡頭；兩座木石階是步行捷徑。

## 重建

```
python3 build.py Room|RopesCut|Seal|A|B|B2|C|D
python3 ../lib/verify.py . Room RopesCut Seal A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=16,56 C=5,74 B=8,160 B2=8,160 A=12,256"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `ferry_Room.glb` | 雪渡斷橋臺 | 48×56 | 0, 0 | 0 ～ 0 | 南門門檻 (24, 0, 56) |
| `ferry_Seal.glb` | 防風折門外的檐廊 | 48×56 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `ferry_RopesCut.glb` | 繩索被斬斷 | 48×56 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `ferry_D.glb` | 整隊區・檐廊 | 16×18 | 16, 56 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `ferry_C.glb` | 斷橋頭 | 38×86 | 5, 74 | 0 ～ 2.5 | (19, 0, 86) → (19, 0, 0) |
| `ferry_B.glb` | 雙索渡棧 | 32×96 | 8, 160 | -2 ～ 0 | (16, 0, 96) → (16, 0, 0) |
| `ferry_B2.glb` | 冬汛乾河床 | 32×96 | 8, 160 | -3 ～ 0 | (16, 0, 96) → (16, 0, 0) |
| `ferry_A.glb` | 避風村道 | 24×84 | 12, 256 | 0 ～ 2 | (12, 0, 84) → (12, 0, 0) |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `ferry_Room.glb` | `Pivot_WindDoor_W1` | 20.94, 0, 56.3 | y | -90° | 外片，貼門柱朝南折 |
| `ferry_Room.glb` | `Pivot_WindDoor_W2` | 1.52, 0, 0 | y | 180° | 內片，折回貼住外片 |
| `ferry_Room.glb` | `Pivot_WindDoor_E1` | 27.06, 0, 56.3 | y | 90° | 外片，貼門柱朝南折 |
| `ferry_Room.glb` | `Pivot_WindDoor_E2` | -1.52, 0, 0 | y | -180° | 內片，折回貼住外片 |
| `ferry_Room.glb` | `Pivot_FerryDoor` | -0.22, 0, 46.6 | y | -100° | 接船側門，朝水面外開，可獨立開關 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (24, 0, 49)；`P_Ally_1` (20, 0, 49)；`P_Ally_2` (28, 0, 49)；`P_Ally_3` (22, 0, 51.5)；`P_Ally_4` (26, 0, 51.5)；`P_Boss_1` (24, 0, 10)；`Obj_1` (9, 0, 31)；`Obj_2` (38, 0, 20)；`Out` (9, 0, 45)；`Air_1` (16, 0, 32)；`Air_2` (26, 0, 24)；`Air_3` (33, 0, 20)；`Gate` (24, 0, 56)；`Gather` (24, 0, 50.5)；`Exit` (0, 0, 45)；`In` (24, 0, 56)；`Ally_Cicada` (16, 0, 46)；`Ref_FarShore_Attack` (17, 1.4, -84)；`Boat_Docked` (-11.4, -4.2, 45)；`Exit_Landing` (-2.8, 0, 45) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (19, 0, 86)；`Out` (19, 0, 0)；`Mob_C_1` (12, 2.5, 50.4)；`Mob_C_2` (27, 0, 26)；`Elite_C_1` (6.4, 0, 6.6) |
| B | `In` (16, 0, 96)；`Out` (16, 0, 0)；`Mob_B_1` (24, -2, 30.4)；`Mob_B_2` (6.4, 0, 60)；`Elite_B_1` (4.4, 0, 34) |
| B2 | `In` (16, 0, 96)；`Out` (16, 0, 0)；`Mob_B2_1` (16, -3, 52)；`Mob_B2_2` (27.6, -3, 46)；`Mob_B2_3` (27.4, -2.42, 27.6)；`Elite_B2_1` (16, -0.36, 8.4) |
| A | `In` (12, 0, 84)；`Out` (12, 0, 0)；`Mob_A_1` (18.4, 2, 37)；`Mob_A_2` (5.4, 0, 27)；`Mob_A_3` (18.6, 1.43, 20.6) |

封場輪廓 `Limit`（閉合，x, z）：(6, 0) → (42, 0) → (48, 6) → (48, 50) → (42, 56) → (6, 56) → (0, 50) → (0, 6)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_TowerFoot_W` | [5, 16, 5, 5] | 3.2 |
| `Wall_TowerFoot_E` | [38, 35, 5, 5] | 3.2 |
| `Low_RopeBox_S` | [12, 39, 4, 2] | 0.95 |
| `Low_RopeBox_N` | [32, 15, 4, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 108,755 | 14 | 11.02 | 平地 | 3.2 | 是 | 是 | — | 2 |
| D | 79,201 | 14 | 8.44 | 平地 | 2.36 | 是 | 是 | 是 | 0 |
| C | 140,251 | 15 | 14.21 | 1 : 9.6 | 3.08 | 是 | 是 | 是 | 14 |
| B | 124,153 | 17 | 12.39 | 1 : 9.5 | 3.1 | 是 | 是 | 是 | 9 |
| B2 | 97,590 | 15 | 9.89 | 1 : 9.3 | 4.52 | 是 | 是 | 是 | 51 |
| A | 138,705 | 15 | 14.29 | 1 : 9.5 | 2.37 | 是 | 是 | 是 | 0 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：5.13 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、snow 512×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |
| Seal | cloth 256×256、decal 1024×1024、metal 512×512、paint 512×512、snow 512×512、wood 512×512 | 11.0 |
| D | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、snow 512×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |
| C | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、snow 512×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |
| B | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、snow 512×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |
| B2 | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、snow 512×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |
| A | cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、flow 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、snow 512×512、stone_base 512×512、stone_normal 512×512、stone_orm 512×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 47.0 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 47.0 | 是 |
| 房＋D＋C | 47.0 | 是 |
| D＋C＋B | 47.0 | 是 |
| C＋B2 | 47.0 | 是 |
| B＋A | 47.0 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
