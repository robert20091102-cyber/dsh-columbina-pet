# 07 共感連線椅（半寫實手繪三渲二版）

由 `art/link` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `link.glb`（1.6 MB） | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `link.blend` | 可編輯來源 |
| `build_link.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 19,202 |
| 三角面（獨立網格） | 19,202 |
| 材質 | 6 |
| 貼圖 | 1 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 5.3 MiB（原版 64 MiB） |
| 預覽中最多繪製次數（含陰影） | 54 |


## 改了什麼
- 椅背有補布與纏帶，底座側面換過一塊藍板，另一側貼檢修標籤。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 原點在底面中心。
- `Pivot_Lever`：左側握桿。
- `Dock_Headset` → `Headset` → `Pivot_Visor`：頭戴器可整組拆下，面罩繞 x 軸掀起。
- `Socket_Cable`：底座後方線纜接口。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_link.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs link     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 未測：遊戲引擎內的實際畫面、手機幀率。
