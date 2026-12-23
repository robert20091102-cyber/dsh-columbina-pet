# 07 共感連線椅

| 檔案 | 用途 |
| --- | --- |
| `link.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `link.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_link.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 原點在底面中心。
- `Pivot_Lever`：左側握桿。
- `Dock_Headset` → `Headset` → `Pivot_Visor`：頭戴器可整組拆下，面罩繞 x 軸掀起。
- `Socket_Cable`：底座後方線纜接口。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_link.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
