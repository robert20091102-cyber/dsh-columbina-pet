# 02 軸承修配廠（半寫實手繪三渲二版）

由 `art/works` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `works.glb`（10.1 MB） | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `works.blend` | 可編輯來源 |
| `build_works.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 172,776 |
| 三角面（獨立網格） | 123,955 |
| 材質 | 21 |
| 貼圖 | 14 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 26.7 MiB（原版 768 MiB） |
| 預覽中最多繪製次數（含陰影） | 567 |


## 改了什麼
- 壓床、工具櫃、門機房各有三片換過的蓋板；工具箱有換色補片。
- 深色設備面提亮，牆面下半的藍綠漆降彩度。
- 牆邊加了十五組小景：層架、備品、換洗、腳踏車、工作板等。
- 修掉第一版柱子與南門楣的同平面重疊。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

深色替身站在三處背景前的明暗對比（相對亮度比）：3.2、4.7、4.2。替身只在預覽裡，不在 GLB 內。

## 座標
根節點 `works_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Move_Shutter`：中門捲門，交付時落下（佔地 [26,5,4,14]、高 3.2 m）。打開時沿 +y 移 5.3 m，會收進上方機箱範圍 y 5.3–8.5。
- `Scale_Cables`：捲門吊索。捲門升到頂時把 y 縮放設為 0.02，中間值可線性內插。
- `Door_Machine_Bridge`：門機與固定橋架，最低點高於 5.2 m，不跟著捲門移動。
- `Wall_Press`、`Wall_ToolWest`、`Wall_ToolEast`、`Wall_DoorMachineRoom`：四個 3.2 m 實體。
- `Low_Toolbox_W`、`Low_Toolbox_E`：0.95 m 工具箱，共用網格。
- `Exit_FreightLift`：東側界外的黃色貨梯。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_works.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs works     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 未測：遊戲引擎內的實際畫面、手機幀率、與正式角色同框的對比。
