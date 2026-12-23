# 10 救援三件

| 檔案 | 用途 |
| --- | --- |
| `rescue_LinkPlug.glb` | 連線插頭與插座。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `rescue_TowReel.glb` | 牽引繩盤 |
| `rescue_RescueCase.glb` | 救援箱 |
| `rescue.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_rescue.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 插頭：原點在握點。`Pivot_Latch` 卡扣；`LinkPlug_Dock` 對 `Socket_Dock` 接合（+Z 相反）。
- 繩盤：原點在提把握點。`Pivot_Spool` 線盤、`Pivot_Crank` 搖柄、`Slide_Pin` 沿 +z 拉出 14 mm 解鎖、`TowReel_StrapEnd` 帶頭；`TowReel_Dock_Ground`、`TowReel_Dock_Hang` 是立放與吊掛定位點。
- 救援箱：原點在底面中心。`Pivot_Lid` 上蓋、`Pivot_Clasp_L`、`Pivot_Clasp_R` 扣具、`Pivot_Handle` 提把。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_rescue.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
