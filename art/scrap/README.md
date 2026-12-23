# 04 外環廢料場

| 檔案 | 用途 |
| --- | --- |
| `scrap.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `scrap.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_scrap.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
根節點 `scrap_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Move_Load`：封閉吊運框，10×12 m、高 3.2 m，原點在框底中心。交付時在北位 (31, 0, 11.5)，護板伸出。
- `Slide_Guard_N`、`Slide_Guard_S`：`Move_Load` 的子節點，南北兩片伸縮護板，各走 0.5 m。
  - 收回：`Slide_Guard_N` 沿 +z、`Slide_Guard_S` 沿 -z，各 0.5 m。
- `Dock_North` (31,0,11.5)、`Dock_South` (31,0,38)：兩個空的停靠點。
- `Move_Gantry`：門式吊車，支腿都在場外（x < -2 與 x > 64）；`Slide_Trolley` 是小車與吊鉤，沿 x 移動，鉤底停在 8 m 以上。
- `Bale_W`、`Bale_E`、`Bale_C`：三大捆壓扁車殼，由 12 種車殼網格重複擺放。`Low_FeedTray_N`、`Low_FeedTray_S`：打包機備料盤。

### 吊運順序
1. 兩片護板先收回，外形變成 10×12 m。
2. `Move_Load` 移到 `Dock_South`，佔地 [26,32,10,12]。
3. 南位維持護板收回。回北位後再伸出，佔地 [26,5,10,13]。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光與霧寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_scrap.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
