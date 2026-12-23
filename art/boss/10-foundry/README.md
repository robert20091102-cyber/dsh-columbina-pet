# 10 玄曜｜倒懸鑄造井

全圖 A → B（或 B2）→ C → D → 首領房，縱深 364 m。沿路的懸浮物由螺帽、空輪對一路大到整節車廂；半截鑄環掛在井口上方，從 A 段起就看得到。

- **模擬戰**：只載入 `foundry_Room.glb` ＋ `foundry_Seal.glb`。防塵門關著就是封場；打開時門外是一小段門腔。
- **連戰**：載入房間與 D，兩扇 `Pivot_DustDoor_W/E` 向南迴轉 90 度，收進 D 段北端的門腔，不要放 Seal。
- **場外車廂兩種外觀**：落座的是房間內 `Carriage_Landed`。隱藏它、載入 `foundry_CarLifted.glb`（同原點）就是被托起的車廂；車身、分離輪架、吊帶是三個獨立節點。模擬版兩者都隱藏，只留空托車架 `CarCradle`。
- **任務物**：`Carriage_Landed` 在 `Story` 群組，隱藏後不留洞。A 段漂浮的螺帽是 `FloatingNuts`，下移約 5 cm 就落回托盤。
- **漂浮小件**：不放進模型，只給界外掛點 `Ref_Debris_1`～`3`。
- **運輸接頭**：入口東側 `TransportCoupling`，定位點 `Ref_Transport`。
- **多段同時載入**：每檔的 `SharedWorld`（鑄環與龍門、井殼、廠區、天空）內容與世界座標相同，只留一份，優先留房間那份。
- 預覽在 `preview/`。隊員是專案既有角色；玄曜沒有素材，用深色替身加背環、雙爪比例件代測。

## 檢查結果

- 直徑 24 m 的中央區域與其上空都沒有物件；井的深度只能從外沿安全窗往下看。
- 鑄環圓心偏東 12 m，不與玄曜背環同心；後方是一整片低彩度磚牆，沒有亮橫線。
- 從西側托車點仰看（`room_up.jpg`），鑄環缺口、井壁上緣與天空三者分得開。
- 地面只有三條互相錯開的直接縫與一塊補過的陶板，沒有同心圈。

## 地形

- A：大小兩列鑄模夾出彎道，中段堆場抬高 1.5 m，可在缺口換線。
- B：西側乾渠低 3 m，東側同高岸有停爐與濕痕，錯位運模橋橫過渠頂，北端升降臺前合流。
- B2：+3 m 爐背高線；內路夾在兩座爐身與中央爐島間拐兩次，外路從窄縫往下看冷卻渠。
- C：中段檢修坪低 1.5 m；空輪對吊在中央，離軌車廂架在東側展示槽，不跨通道。

## 重建

```
python3 build.py Room|Seal|CarLifted|A|B|B2|C|D
python3 ../lib/verify.py . Room Seal A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=20,56 C=7,74 B=8,166 B2=8,166 A=11,272"
```

## 檔案與世界位移

每塊以自己的西北角為原點（x 東、z 南、Y 上，公尺）。照「世界位移」擺放，各塊就會接上，遠景也會對齊。

| 檔案 | 名稱 | 寬×深 | 世界位移 x, z | 走道高度 | 接點 In → Out（自身座標） |
|---|---|---|---|---|---|
| `foundry_Room.glb` | 倒懸鑄造井 | 56×56 | 0, 0 | 0 ～ 0 | 南門門檻 (28, 0, 56) |
| `foundry_Seal.glb` | 防塵門外的門腔 | 56×56 | 0, 0 | 0 ～ 0 | 跟房間同原點 |
| `foundry_D.glb` | 整隊區・承重錶 | 16×18 | 20, 56 | 0 ～ 0 | (8, 0, 18) → (8, 0, 0) |
| `foundry_C.glb` | 懸吊車間 | 42×92 | 7, 74 | -1.5 ～ 0 | (21, 0, 92) → (21, 0, 0) |
| `foundry_B.glb` | 冷卻渠 | 40×106 | 8, 166 | -3 ～ 0 | (20, 0, 106) → (20, 0, 0) |
| `foundry_B2.glb` | 爐背高線 | 40×106 | 8, 166 | 0 ～ 3 | (20, 0, 106) → (20, 0, 0) |
| `foundry_A.glb` | 廢模堆場 | 34×92 | 11, 272 | 0 ～ 1.5 | (17, 0, 92) → (17, 0, 0) |
| `foundry_CarLifted.glb` | 被托起的車廂 | 56×56 | 0, 0 | 0 ～ 0 | 跟房間同原點 |

## 門與活動件

角度以 glTF 座標右手定則計算；位移為自身座標公尺。

| 檔案 | 樞紐節點 | 位置 x, y, z | 軸 | 開啟 | 說明 |
|---|---|---|---|---|---|
| `foundry_Room.glb` | `Pivot_DustDoor_W` | 24.32, 0, 56.5 | y | -90° | 防塵門向南迴轉，收進 D 段門腔 |
| `foundry_Room.glb` | `Pivot_DustDoor_E` | 31.68, 0, 56.5 | y | 90° | 防塵門向南迴轉，收進 D 段門腔 |
| `foundry_Room.glb` | `Pivot_RescueDoor` | 4.16, 0, 48.59 | y | -100° | 西南救援貨門，向界外開 |

## 定位點（隱藏空節點，都在 `Points` 底下）

| 段 | 節點與位置 x, y, z |
|---|---|
| Room | `P_Player` (28, 0, 49)；`P_Ally_1` (24, 0, 49)；`P_Ally_2` (32, 0, 49)；`P_Ally_3` (26, 0, 51.5)；`P_Ally_4` (30, 0, 51.5)；`P_Boss_1` (28, 0, 10)；`Obj_1` (11, 0, 25)；`Obj_2` (44, 0, 32)；`Out` (11, 0, 40)；`Air_1` (28, 0, 28)；`Air_2` (19, 0, 23)；`Air_3` (35, 0, 30)；`Gate` (28, 0, 56)；`Gather` (28, 0, 50.5)；`Exit` (6, 0, 50)；`In` (28, 0, 56)；`Exit_Landing` (3.03, 0, 52.97)；`Ref_Transport` (38.5, 0, 56)；`Ref_Carriage` (-9.6, 0.7, 26)；`Ref_Debris_1` (-13, 12, 8)；`Ref_Debris_2` (69, 14, 20)；`Ref_Debris_3` (14, 18, -22) |
| D | `In` (8, 0, 18)；`Out` (8, 0, 0)；`Rally_Rin` (5.4, 0, 6.2)；`Rally_Bastion` (10.8, 0, 6)；`Rally_Vesper` (5.2, 0, 9.6)；`Rally_Iris` (10.6, 0, 9.8)；`Rally_Player` (8, 0, 11.4)；`Rally_Drone` (8, 0, 5.2)；`Rally_Wounded` (3, 0, 12.6) |
| C | `In` (21, 0, 92)；`Out` (21, 0, 0)；`Mob_C_1` (14.4, -1.5, 61)；`Mob_C_2` (28.4, -1.5, 49.6)；`Mob_C_3` (30.6, 0, 9.6)；`Elite_C_1` (17.4, -1.5, 30) |
| B | `In` (20, 0, 106)；`Out` (20, 0, 0)；`Mob_B_1` (26.6, 0, 60)；`Mob_B_2` (1.8, 0, 44)；`Mob_B_3` (25, 0, 30)；`Mob_B_4` (11, -3, 51) |
| B2 | `In` (20, 0, 106)；`Out` (20, 0, 0)；`Mob_B2_1` (13.6, 3, 61)；`Mob_B2_2` (30.6, 3, 68.6)；`Mob_B2_3` (13.6, 3, 38)；`Elite_B2_1` (23, 0.9, 14.4) |
| A | `In` (17, 0, 92)；`Out` (17, 0, 0)；`Mob_A_1` (24.4, 1.5, 60)；`Mob_A_2` (8, 1.5, 34)；`Mob_A_3` (30.4, 0.54, 17) |

封場輪廓 `Limit`（閉合，x, z）：(12, 0) → (44, 0) → (56, 12) → (56, 44) → (44, 56) → (12, 56) → (0, 44) → (0, 12)

| 掩體節點 | [x, z, 寬, 深] | 高 |
|---|---|---|
| `Wall_Fixture_W` | [8, 32, 5, 4] | 3.2 |
| `Wall_Fixture_E` | [43, 20, 5, 4] | 3.2 |
| `Low_Press_N` | [16, 16, 4, 2] | 0.95 |
| `Low_Press_S` | [36, 38, 4, 2] | 0.95 |

## 實測（重新匯入 GLB 量得）

| 段 | 三角面 | 材質 | GLB MB | 重機最大坡度 | 重機路線最低淨高 m | 重機 r=1.15 全部可達 | 步行 r=0.65 全部可達 | 5 m 主線貫通 | 看到背面／3 萬射線 |
|---|---|---|---|---|---|---|---|---|---|
| Room | 76,152 | 11 | 8.95 | 平地 | 4.0 | 是 | 是 | — | 0 |
| D | 56,656 | 12 | 7.46 | 平地 | 5.2 | 是 | 是 | 是 | 0 |
| C | 119,283 | 12 | 13.02 | 1 : 9.3 | 3.06 | 是 | 是 | 是 | 0 |
| B | 131,282 | 13 | 14.66 | 1 : 9.3 | 3.4 | 是 | 是 | 是 | 0 |
| B2 | 112,942 | 13 | 12.81 | 1 : 9.3 | 3.38 | 是 | 是 | 是 | 1 |
| A | 104,527 | 12 | 11.89 | 1 : 9.3 | 3.42 | 是 | 是 | 是 | 1 |

- 房間掩體與房間表相符：是；掩體以外的場內落地障礙：0 格；場內上空最低物件：99.0 m。

## 估算（貼圖記憶體，RGBA8＋mipmap）

| 段 | 貼圖 | 估算 MiB |
|---|---|---|
| Room | city 512×512、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 42.67 |
| D | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、leaf 512×512、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512 | 47.0 |
| C | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| B | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| B2 | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |
| A | city 512×512、cloth_base 512×512、cloth_normal 512×512、cloth_orm 256×256、conc_base 1024×1024、conc_normal 512×512、conc_orm 512×512、decal 1024×1024、deck_base 1024×1024、deck_normal 512×512、deck_orm 512×512、grime 1024×1024、metal_base 512×512、metal_normal 512×512、metal_orm 512×512、paint_base 1024×1024、paint_normal 512×512、paint_orm 512×512、sky 1024×512、wood_base 512×512、wood_normal 512×512、wood_orm 512×512 | 49.67 |

| 同時載入（同名貼圖合併後） | MiB | 目標 64 內 |
|---|---|---|
| 首領房單獨（模擬戰） | 42.7 | 是 |
| 房＋D＋C | 51.0 | 是 |
| D＋C＋B | 51.0 | 是 |
| C＋B2 | 49.7 | 是 |
| B＋A | 49.7 | 是 |

每檔都內嵌完整貼圖，所以各自能單獨載入。**同時載入兩檔以上時，遊戲端必須合併相同的貼圖**：同一場各段同名就是同一張，可以依名稱合併；跨場時 `*_base`、`*_normal`、`*_orm`、`grime`、`city`、`leaf` 內容相同，但 `decal`、`sky`、`flow` 每場不同，不可以只看名稱合併。底材來源在 `art/boss/textures/`。不合併時，用量是上表各檔相加，會超過 64 MiB。

## 未測

- 手機幀率、實機記憶體與發熱都未測。
- 沒有接進遊戲，敵人尋路、鏡頭碰撞與封場觸發未測。
- 預覽圖的燈光、遠景霧和角色只在算圖腳本裡，不在 GLB 內。`Sky` 是不受光的天空罩，可以隱藏後換成遊戲自己的天空。
