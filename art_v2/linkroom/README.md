# 12 連結值守室與隔窗機庫（委託 01 LinkRoom）

主角在南側的連線椅上，隔著一整片玻璃把感覺交給北側的機體；守衛站在左後方，同時看得到主角、斷線桿和入口。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `linkroom.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌；不含椅子、角色、燈光、相機 |
| `linkroom.blend`、`build_linkroom.py` | 可編輯來源；腳本可離線從空場景重建 |
| `spec.json` | 接點、樞紐、門行程、可切換部件、建議坐姿 |
| `views.json`、`viewer/` | 預覽鏡位、燈光與算圖頁，只供預覽 |
| `manifest.json` | 位元組數、SHA-256、節點、網格、內嵌圖數 |
| `check.py`、`check.json`、`verify.json` | 重新匯入 GLB 後的量測 |
| `preview/` | `chair` 椅上看工位、`guard` 守衛身後、`frame` 機體隔窗看主角、`top` 去頂斜俯視；另有 `detail`、`west`、`door`、`states` |

## 數量
三角面 34,653、材質 16、貼圖 7 張（1 張 1024、6 張 512），RGBA8 含 mipmap 共 13.3 MiB。連同連線椅約 18.7 MiB（目標 64 MiB）。

## 配置
原點為西北角地坪，X 東、Z 南。內淨 10 × 12 m、牆高 3.7 m，隔牆在 Z=5。

| 項目 | 位置與說明 |
| --- | --- |
| 玻璃 | X 2–8、Y 0.45–2.5，單片無直框；舊痕只在四周 |
| 機庫門 | 3.6 × 2.7 m，三片疊收在門楣前 |
| 入口 | 東牆 Z 7.9–9.1，高 2.2 m，接點 `Dock_Next` |
| 隔牆側門 | X 8.5–9.7，高 2.15 m。委託沒有寫，為了讓人能進機庫而加 |
| 線纜 | 椅後 → 頭後白櫃 → 高架線槽 → 斷線桿 → 西牆捲線架與線槽 → 機庫橫樑 → 兩個工位。貼地段只在椅後 0.6 m，不經過走道 |

## 活動件與切換
- `Pivot_Cutoff`：繞本地 +X，−18°（待命）到 72°（斷線）。
- `Pivot_SideDoor`：繞 +Y，0 到 −90°，向機庫側開。
- `Move_EntryDoor`：沿 −Z 1.32 m。
- 機庫門：開啟比例 k（0–1），`HangarDoor_Leaf_1／2／3` 各上移 2.7k、1.8k、0.9k。`Move_HangarDoor` 只是共同父節點，不要直接移動它，否則門片會穿過屋頂。
- 獨立顯示：`Roof`、`Glass_Divider`、`Bands_Light`、`Bands_Heavy`、`Lamp_Standby`（空心圓）、`Lamp_Linked`（兩點連線）、`Lamp_Fault`（斷開的三角）、`Cable_Link`、`WorkOrder_Sheet`。全部預設顯示，遊戲端載入後要先設定狀態。
- 臂帶綁在工位扶臂的軟墊上，不綁機體；工單紙材質是 `M_WorkOrder`，UV 0–1 滿版。桌燈罩自發光是 `M_DeskLampShade`。

## 坐姿：需要調整
`Linked` 動作是為角色自帶的座椅做的。原樣放在 `Dock_Chair` 時，軀幹會穿過椅背，臀部低於椅墊約 12 cm。角色與椅子原檔都沒有改，建議在遊戲端疊加：
1. 隱藏角色的 `Seat • *` 四件，以及椅上的 `Headset`（角色已戴自己的面罩）。
2. 角色根節點放在 [5, 0.14, 8.2]，轉 180°。
3. 軀幹後仰 28°、頸部回正 28°、小腿前伸 20°，手臂放到扶手。完整角度在 `spec.json` 的 `operator_fit`。

調整後面罩與後腦都沒有碰到椅背，最近 5 mm；大腿壓進椅墊前緣最深 3 cm。眼睛高度約 1.34 m。

## 已核對
- 椅子兩側淨寬：西 1.7 m、東 4.2 m；機庫兩側繞行最窄 1.21 m。側門打開後淨寬 1.08 m。
- 主角看得到兩個工位（眼、胸、腳）、工單與三個燈號；守衛看得到主角、斷線桿與整個入口。
- 機體（Idle，高 1.97 m）在兩個工位都沒有穿插；`Socket_ChairCable` 與椅上接口距離 0。
- 所有活動件全行程無碰撞；沒有背面外露、同平面重疊或退化三角面。

## 未驗
- 遊戲引擎內的實際畫面、手機幀率與發熱。
- `Linked` 只查循環的開頭與中段；`Connect`、`Disconnect` 沒有套過連線椅，過渡時要另外對位。
- 機體只查 `Idle`；重型機沒有模型，工位以現有 Frame 驗高度。
- GLB 沒有碰撞體。預覽圖裡的陰影鋸齒來自預覽頁，不在模型裡。

## 重建
```
pip install bpy==5.2.6 pillow scipy numpy
python build_linkroom.py
REFS=<委託附的 refs> python check.py
python ../lib/verify.py .
REFS=<委託附的 refs> node viewer/shot.cjs     # 需要 npm 的 three 與 playwright
```
`../lib` 與手繪版共用，原樣沿用。`verify.json` 的「走道侵入點」含 3.2 m 以下的高架物與矮家具，走道請以 `check.json` 為準。
