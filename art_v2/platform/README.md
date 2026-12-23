# 05 折返線貨運月台（半寫實手繪三渲二版）

由 `art/platform` 改作另存，原版沒有更動。

## 檔案
| 檔案 | 用途 |
| --- | --- |
| `platform.glb`（6.9 MB） | 交付模型。公尺、Y 朝上、貼圖全部內嵌 |
| `platform.blend` | 可編輯來源 |
| `build_platform.py` | 從空場景重建 |
| `views.json`、`preview/` | 預覽視角設定與預覽圖 |
| `verify.json` | 重新匯入 GLB 的量測結果 |
| `realtime.json` | 即時預覽的三角面、貼圖量、繪製次數與對比 |

## 數量
| | 這一版 |
| --- | --- |
| 三角面（含重複實例） | 81,379 |
| 三角面（獨立網格） | 81,379 |
| 材質 | 28 |
| 貼圖 | 20 張，最大 1024 px |
| 貼圖記憶體（未壓縮 RGBA，含 mipmap） | 42.7 MiB（原版 784 MiB） |
| 預覽中最多繪製次數（含陰影） | 176 |


## 改了什麼
- 貨櫃與設備間提亮，暮色環境光加強，西側貨櫃前的深色角色看得清楚。
- 沿西牆與南面門面加等車、鋪蓋、公告等小景。
- 修掉第一版西牆與南牆轉角約 4.4 m² 的同平面重疊。
- 尺寸、座標、機關、樞紐與接點和原版相同，用同一支量測腳本逐項比對過。

深色替身站在三處背景前的明暗對比（相對亮度比）：2.8、6.9、6.0。替身只在預覽裡，不在 GLB 內。

## 座標
根節點 `platform_root` 在西北角地面 (0,0,0)，x 向東、y 向上、z 向南，公尺。Blender 內是 (x, -z, 高)，只在匯出時轉一次。

## 節點
- `Floor_Main`：雙線軌道中心在 x=22 與 x=37，軌頂與地坪齊平，枕木與軌縫都是平面材質。舊白磁磚帶每 6 m 一塊黑磚，可當距離尺。
- `Wall_Container_W`、`Wall_Container_SE`：貨櫃；`Wall_EquipmentRoom_E`、`Wall_EquipmentRoom_Mid`：月台設備間。
- 東側兩面牆之間 z=33–39 的 6 m 側門完全淨空。
- `Low_Buffer_W`、`Low_Buffer_S`：0.95 m 防撞座椅。
- `Exit_TrainCar`：東側界外的車廂，暖黃色滑門朝出口方向打開，門洞 z 45.4–48.6。
- 全場沒有使用紅色，留給首領特效。

GLB 不含燈光、相機、碰撞體、角色或行為。三段明暗要在引擎裡接漸層圖，接法見上一層的 README。

## 重建
需要旁邊的 `../lib`。
```
pip install bpy==5.2.6 pillow scipy numpy
python build_platform.py
python ../lib/verify.py .
node ../lib/viewer/shot.cjs platform     # 需要 npm 的 three 與 playwright；後面可接視角名稱
```

## 待確認
- 未測：遊戲引擎內的實際畫面、手機幀率、與正式角色同框的對比。
