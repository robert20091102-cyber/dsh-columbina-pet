# 01 北渠舊泵站

| 檔案 | 用途 |
| --- | --- |
| `pump.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `pump.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_pump.py`、`meshkit.py` | 從空場景重建上面兩個檔案 |
| `textures/` | 內嵌貼圖的原始檔 |
| `verify_pump.py`、`verify.json` | 重新匯入 GLB 的量測腳本與結果 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
根節點 `pump_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Floor`、`Walls`、`Roof`、`Crane`、`Details`：機房本體。俯視時可以單獨隱藏 `Roof` 與 `Crane`。
- `Pump_West`、`Pump_East`：各 8×5×3.2 m。兩組共用渦殼、馬達、底座網格，只有中央護罩和編號不同。
- `Low_Covers`：兩座 5×2×0.95 m 檢修槽蓋箱，共用網格。
- `Gauge/Pivot_Needle`：指針，原點在錶軸。glTF 本地 Z 軸朝場內；單位旋轉是零點，順時針 270 度是滿刻度，目前停在 16%。
- `Exit`：西南出口。`Exit_Lamp` 是全場唯一的自發光燈具。

GLB 不含燈光、相機、碰撞體或行為。預覽用的燈光寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_pump.py        # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python verify_pump.py
python render_preview.py    # 可接視角名稱，如 entry pump plan
```
`pyoidn` 只有預覽圖降噪用得到。
