# 06 茶山引水閘（半寫實手繪三渲二版）

由 `art/bamboo` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `bamboo.glb`（13.2 MB） | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `bamboo.blend` | 可編輯來源 |
| `build_bamboo.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 304,757 |
| 三角面（獨立網格） | 161,416 |
| 材質 | 18 |
| 貼圖 | 12 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 24 MiB（原版 544 MiB） |
| 預覽中最多繪製次數（含陰影） | 309 |


## 改了什麼
- 青石改成大塊面，少數石塊換過顏色；竹葉減面。
- 沿院牆加茶水、陶甕、辣椒串、農具等小景。
- 中庭上方仍然完全淨空。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

深色替身站在三處背景前的明暗對比（相對亮度比）：3.5、3.5、5.1。替身只在預覽裡，不在 GLB 內。

## 座標
根節點 `bamboo_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Pivot_Wheel_L` (9, 1.5, 25.72)、`Pivot_Wheel_R` (47, 1.5, 29.72)：閘輪，共用網格，繞各自的 z 軸轉。
- `Pier_L`、`Pier_R`：青石閘墩；`Sluice_L`、`Sluice_R`：引水渠側的木閘板。
- `Gatehouse_W`、`Gatehouse_E`：木構閘機房，屋簷與脊都收在 3×5×3.2 m 內，所以山牆兩側的上緣是斜的。
- `Low_Trough_W`、`Low_Trough_E`：雙槽石渠，共用網格，水面在槽內 0.8 m 高。
- `Bamboo_Sparse`、`Bamboo_Mid`、`Bamboo_Dense`：三種竹叢，其餘竹叢都是它們的實例，全部在界外。
- `Floor_Mark_Wheel`：水輪磨痕；`Floor_Mark_FlowA`（橫波）、`Floor_Mark_FlowB`（半圓波）：A、B 附近的方向水紋。都貼平地坪。
- 中庭上方沒有任何物件。`air` 四點沒有做標記。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_bamboo.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs bamboo     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 未測：遊戲引擎內的實際畫面、手機幀率、與正式角色同框的對比。
