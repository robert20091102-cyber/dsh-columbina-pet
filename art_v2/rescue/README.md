# 10 救援三件（半寫實手繪三渲二版）

由 `art/rescue` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `rescue_LinkPlug.glb`（0.5 MB） | 連線插頭與插座。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `rescue_RescueCase.glb`（0.8 MB） | 救援箱 |
| `rescue_TowReel.glb`（0.9 MB） | 牽引繩盤 |
| `rescue.blend` | 可編輯來源 |
| `build_rescue.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 28,216 |
| 三角面（獨立網格） | 28,056 |
| 材質 | 3 |
| 貼圖 | 3 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 16 MiB（原版 192 MiB） |
| 預覽中最多繪製次數（含陰影） | 84 |

以上是資料夾內所有 GLB 同時載入的合計。

## 改了什麼
- 救援箱上蓋有補片與檢修標籤，箱角有纏帶。插頭與繩盤只換材質。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 插頭：原點在握點。`Pivot_Latch` 卡扣；`LinkPlug_Dock` 對 `Socket_Dock` 接合（+Z 相反）。
- 繩盤：原點在提把握點。`Pivot_Spool` 線盤、`Pivot_Crank` 搖柄、`Slide_Pin` 沿 +z 拉出 14 mm 解鎖、`TowReel_StrapEnd` 帶頭；`TowReel_Dock_Ground`、`TowReel_Dock_Hang` 是立放與吊掛定位點。
- 救援箱：原點在底面中心。`Pivot_Lid` 上蓋、`Pivot_Clasp_L`、`Pivot_Clasp_R` 扣具、`Pivot_Handle` 提把。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_rescue.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs rescue     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 三個 GLB 各自內嵌同一張筆觸貼圖。引擎端合併成一張後，貼圖記憶體會從 16 MiB 降到約 5.3 MiB。
- 未測：遊戲引擎內的實際畫面、手機幀率。
