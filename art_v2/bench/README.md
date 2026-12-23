# 08 回收台與維修架（半寫實手繪三渲二版）

由 `art/bench` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `bench_Reclaimer.glb`（0.8 MB） | 回收台。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `bench_ServiceRack.glb`（1.3 MB） | 維修架。交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `bench.blend` | 可編輯來源 |
| `build_bench.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 24,574 |
| 三角面（獨立網格） | 23,890 |
| 材質 | 7 |
| 貼圖 | 2 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 10.7 MiB（原版 128 MiB） |
| 預覽中最多繪製次數（含陰影） | 86 |

以上是資料夾內所有 GLB 同時載入的合計。

## 改了什麼
- 機身與背板有補片。維修架檯面與層板放收音機、書、馬克杯、便當、提燈、工具箱，全部在原外框內，檯面中央與折臂路徑淨空。
- 小物件是獨立節點 `Story_Rack`，不需要時可直接隱藏。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

## 座標
公尺、Y 朝上。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- 兩件原點都在底面中心，共用側板、舊軌道與電源座網格。
- 回收台：`Slide_Bin_1`、`Slide_Bin_2` 抽屜式料箱；`Dock_Upgrade_Reclaimer` → `Upgrade_SideHopper` 升級件，隱藏後就是基本版。
- 維修架：`Pivot_Arm_1`、`Pivot_Arm_2` 折臂；`Pivot_Lamp_Base`、`Pivot_Lamp_Head` 工作燈；`Slide_Trolley` 吊掛小車；`Dock_Upgrade_ServiceRack` → `Upgrade_ToolRail` 升級件。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_bench.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs bench     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 未測：遊戲引擎內的實際畫面、手機幀率。
