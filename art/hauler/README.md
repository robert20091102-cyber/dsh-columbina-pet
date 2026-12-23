# 09 外環運補車

| 檔案 | 用途 |
| --- | --- |
| `hauler.glb` | 車體。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `hauler_Cargo_Parts.glb` | 零件貨組 |
| `hauler_Cargo_Food.glb` | 糧食貨組 |
| `hauler_Cargo_Scrap.glb` | 廢料貨組 |
| `hauler.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_hauler.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 原點在底面中心，車頭朝 -z。
- `Pivot_Wheel_FL`、`_FR`、`_RL`、`_RR`：車輪繞 x 軸。
- `Pivot_Tailgate`：尾門，繞下緣 x 軸放倒。`Pivot_Wiper`：雨刷。
- `Dock_Bed` (0, 0.94, 0.78)：貨床定位點。三組貨物的原點對齊這一點，一次只掛一組。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_hauler.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
