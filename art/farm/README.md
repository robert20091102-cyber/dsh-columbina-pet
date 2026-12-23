# 03 七巷舊溫室

| 檔案 | 用途 |
| --- | --- |
| `farm.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌，內含 `Variant_Green` |
| `farm_Variant_Dry.glb` | 枯葉版植栽，座標與 `farm.glb` 相同 |
| `farm.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_farm.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
根節點 `farm_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Variant_Green`／`Variant_Dry`：兩版植栽只顯示其中一版。枯葉版獨立成檔，載入後放在同一個原點即可。
- `Rack_NW`、`Rack_NE`、`Rack_SW`、`Rack_SE`：四座 3.2 m 培養架，每座五格共用同一份網格；背面是霧面聚碳酸酯板，遮擋連續。
- `Low_Trough_W`、`_E`、`_C`、`_S`：0.95 m 水培槽。
- `Pipe_Red_Single`（西，紅色單管）、`Pipe_Blue_Double`（東，淺藍雙管）在 `Manifold_C` 分流總成會合，位於 C 點上方。
- `Greenhouse_Shell`、`Shade_Net`：棚架與補過的遮陽網。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光與霧寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_farm.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
