# 06 茶山引水閘

| 檔案 | 用途 |
| --- | --- |
| `bamboo.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `bamboo.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_bamboo.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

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

GLB 不含燈光、相機、碰撞體或行為。預覽燈光與霧寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_bamboo.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
