# 08 回收台與維修架

| 檔案 | 用途 |
| --- | --- |
| `bench_Reclaimer.glb` | 回收台。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `bench_ServiceRack.glb` | 維修架。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `bench.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_bench.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 兩件原點都在底面中心，共用側板、舊軌道與電源座網格。
- 回收台：`Slide_Bin_1`、`Slide_Bin_2` 抽屜式料箱；`Dock_Upgrade_Reclaimer` → `Upgrade_SideHopper` 升級件，隱藏後就是基本版。
- 維修架：`Pivot_Arm_1`、`Pivot_Arm_2` 折臂；`Pivot_Lamp_Base`、`Pivot_Lamp_Head` 工作燈；`Slide_Trolley` 吊掛小車；`Dock_Upgrade_ServiceRack` → `Upgrade_ToolRail` 升級件。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_bench.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
