# 02 軸承修配廠

| 檔案 | 用途 |
| --- | --- |
| `works.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `works.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_works.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
根節點 `works_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Move_Shutter`：中門捲門，交付時落下（佔地 [26,5,4,14]、高 3.2 m）。打開時沿 +y 移 5.3 m，會收進上方機箱範圍 y 5.3–8.5。
- `Scale_Cables`：捲門吊索。捲門升到頂時把 y 縮放設為 0.02，中間值可線性內插。
- `Door_Machine_Bridge`：門機與固定橋架，最低點高於 5.2 m，不跟著捲門移動。
- `Wall_Press`、`Wall_ToolWest`、`Wall_ToolEast`、`Wall_DoorMachineRoom`：四個 3.2 m 實體。
- `Low_Toolbox_W`、`Low_Toolbox_E`：0.95 m 工具箱，共用網格。
- `Exit_FreightLift`：東側界外的黃色貨梯。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_works.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
