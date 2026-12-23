# 09 外環運補車（半寫實手繪三渲二版）

由 `art/hauler` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `hauler.glb`（3.0 MB） | 車體。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `hauler_Cargo_Food.glb`（0.8 MB） | 糧食貨組 |
| `hauler_Cargo_Parts.glb`（0.4 MB） | 零件貨組 |
| `hauler_Cargo_Scrap.glb`（1.0 MB） | 廢料貨組 |
| `hauler.blend` | 可編輯來源 |
| `build_hauler.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 167,447 |
| 三角面（獨立網格） | 61,489 |
| 材質 | 7 |
| 貼圖 | 4 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 21.3 MiB（原版 320 MiB） |
| 預覽中最多繪製次數（含陰影） | 370 |

以上是資料夾內所有 GLB 同時載入的合計。

## 改了什麼
- 車門有換過的鐵板、車頭有纏帶；駕駛室放保溫瓶、毯子、便當與馬克杯（節點 `Story_Cab`，可隱藏）。
- 貨床與三組貨物的定位沒動。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 原點在底面中心，車頭朝 -z。
- `Pivot_Wheel_FL`、`_FR`、`_RL`、`_RR`：車輪繞 x 軸。
- `Pivot_Tailgate`：尾門，繞下緣 x 軸放倒。`Pivot_Wiper`：雨刷。
- `Dock_Bed` (0, 0.94, 0.78)：貨床定位點。三組貨物的原點對齊這一點，一次只掛一組。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_hauler.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs hauler     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 四個 GLB 各自內嵌同一張筆觸貼圖，引擎端可合併成一張（約 5.3 MiB）。一次只掛一組貨物時用量也較低。
- 糧食貨組的包心菜葉是單面，貼近看才會看到葉背，和原版相同。
- 未測：遊戲引擎內的實際畫面、手機幀率。
