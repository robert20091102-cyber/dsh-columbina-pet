# 03 七巷舊溫室（半寫實手繪三渲二版）

由 `art/farm` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `farm.glb`（7.7 MB） | 交付模型。公尺、Y 朝上、貼圖全部內嵌，內含 `Variant_Green` |
| `farm_Variant_Dry.glb`（0.2 MB） | 枯葉版植栽，座標與 `farm.glb` 相同 |
| `farm.blend` | 可編輯來源 |
| `build_farm.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 327,849 |
| 三角面（獨立網格） | 97,329 |
| 材質 | 21 |
| 貼圖 | 13 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 25.3 MiB（原版 560 MiB） |
| 預覽中最多繪製次數（含陰影） | 616 |

以上是資料夾內所有 GLB 同時載入的合計。

## 改了什麼
- 玻璃與棚布簡化成大色塊，植栽葉片減面。
- 沿棚邊加茶水、盥洗、盆栽與公告架；棚邊沒有實牆，掛件改用自立木架。
- 修掉第一版拱架與矮牆、棚殼的同平面重疊。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

深色替身站在三處背景前的明暗對比（相對亮度比）：5.6、4.6、5.9。替身只在預覽裡，不在 GLB 內。

## 座標
根節點 `farm_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Variant_Green`／`Variant_Dry`：兩版植栽只顯示其中一版。枯葉版獨立成檔，載入後放在同一個原點即可。
- `Rack_NW`、`Rack_NE`、`Rack_SW`、`Rack_SE`：四座 3.2 m 培養架，每座五格共用同一份網格；背面是霧面聚碳酸酯板，遮擋連續。
- `Low_Trough_W`、`_E`、`_C`、`_S`：0.95 m 水培槽。
- `Pipe_Red_Single`（西，紅色單管）、`Pipe_Blue_Double`（東，淺藍雙管）在 `Manifold_C` 分流總成會合，位於 C 點上方。
- `Greenhouse_Shell`、`Shade_Net`：棚架與補過的遮陽網。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_farm.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs farm     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 枯葉版獨立成檔，兩版植栽一次只載入一版。
- 未測：遊戲引擎內的實際畫面、手機幀率、與正式角色同框的對比。
