# 05 折返線貨運月台

| 檔案 | 用途 |
| --- | --- |
| `platform.glb` | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `platform.blend` | 可編輯來源（圖集與磨耗已烘好） |
| `build_platform.py` | 從空場景重建上面的檔案 |
| `verify.json`、`spec.json` | 重新匯入 GLB 的量測結果與設計規格 |
| `render_preview.py`、`preview/` | 重新匯入 GLB 後算的預覽圖 |

## 座標
根節點 `platform_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Floor_Main`：雙線軌道中心在 x=22 與 x=37，軌頂與地坪齊平，枕木與軌縫都是平面材質。舊白磁磚帶每 6 m 一塊黑磚，可當距離尺。
- `Wall_Container_W`、`Wall_Container_SE`：貨櫃；`Wall_EquipmentRoom_E`、`Wall_EquipmentRoom_Mid`：月台設備間。
- 東側兩面牆之間 z=33–39 的 6 m 側門完全淨空。
- `Low_Buffer_W`、`Low_Buffer_S`：0.95 m 防撞座椅。
- `Exit_TrainCar`：東側界外的車廂，暖黃色滑門朝出口方向打開，門洞 z 45.4–48.6。
- 全場沒有使用紅色，留給首領特效。

GLB 不含燈光、相機、碰撞體或行為。預覽燈光與霧寫在 `render_preview.py`，放在獨立的 `PREVIEW` 集合。

## 重建
需要旁邊的 `../lib`，請保留資料夾相對位置。腳本會建自己的集合、只匯出自建物件；在已開啟的檔案裡執行時不會清除原場景。
```
pip install bpy==5.2.6 pillow scipy numpy pyoidn
python build_platform.py          # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
python ../lib/verify.py .     # 重新匯入 GLB 量測，寫出 verify.json
python render_preview.py      # 可接視角名稱
```
貼圖第一次建模時產生在 `textures/`，交付包內沒有附（GLB 與 .blend 都已內嵌）。
