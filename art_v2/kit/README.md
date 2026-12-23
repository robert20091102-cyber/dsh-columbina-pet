# 11 工業場景共用零件（半寫實手繪三渲二版）

由 `art/kit` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `kit.glb`（2.1 MB） | 九種零件各兩色。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `kit_assembly_check.glb`（0.6 MB） | 管件互接範例，只供核對 |
| `kit.blend` | 可編輯來源 |
| `build_kit.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 51,502 |
| 三角面（獨立網格） | 37,106 |
| 材質 | 4 |
| 貼圖 | 2 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 10.7 MiB（原版 192 MiB） |
| 預覽中最多繪製次數（含陰影） | 100 |

以上是資料夾內所有 GLB 同時載入的合計。

## 改了什麼
- 灰色版 1 m 管有纏帶、2 m 管有補片；修補黃版保持乾淨。
- 兩種顏色改用頂點色，共用同一張筆觸貼圖與材質。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Pipe_1m`、`Pipe_2m`、`Elbow_90`、`Flange`、`Clamp`、`Valve`、`Grate_1m`、`Lamp`、`ElectricalBox`，加 `_Yellow` 的是修補黃版。
- `*_Socket_A`、`*_Socket_B`：接合面中心，局部 +Z 朝外。兩件對接時兩個 Socket 重合、+Z 相反。
- `Valve` 內的 `Pivot_Handwheel` 繞 y 軸；`ElectricalBox` 內的 `Pivot_Door` 繞鉸鏈 y 軸。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_kit.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs kit     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 未測：遊戲引擎內的實際畫面、手機幀率。
