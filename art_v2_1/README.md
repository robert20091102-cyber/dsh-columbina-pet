# 手繪素材局部修訂 2.1

依「01–11 局部修訂單」另存的小版本，只放有變化的檔案。原版在 `art_v2/`，保留不動。

修訂單指定的 Handpainted-Codex 來源不在這個儲存庫，這次以 `art_v2/` 為基礎。`manifest.json` 也因此用自訂欄位，合併時請對應到你們的格式。

| 檔案 | 變動的網格 | 內容 |
| --- | --- | --- |
| `platform/platform.glb` | `City_Backdrop` | 遠樓分低、中、高三組，樓高與窗距不同；少量封窗、水塔、一道斷開的雨遮 |
| `farm/farm.glb` | `Foliage_Green` | 綠苗成簇，高低錯開 |
| `farm/farm_Variant_Dry.glb` | `Foliage_Dry` | 枯葉較短、下垂，露出苗盤 |
| `bamboo/bamboo.glb` | `Bamboo_Dense`、`Bamboo_Mid`、`Bamboo_Sparse` | 竹葉改為相連葉簇，竿粗細不一 |
| `rescue/rescue_TowReel_StrapEnd_Stowed.glb` | 新增 | 繩盤立放的收尾姿勢，最低點離地 0.043 m |

前四個檔案的節點、變換、材質、貼圖與其餘網格都和 `art_v2/` 相同。

## 使用
- 溫室：`Variant_Green` 和 `Variant_Dry` 放在相同原點，一次只顯示一個。
- 繩盤：收尾件的根節點 `TowReel_Stowed` 對齊 `TowReel`。立放時顯示它並隱藏 `TowReel_StrapEnd`；拿起時換回原垂帶。
- 重建：在各資料夾執行 `python build_*.py`，需要 Blender 的 `bpy` 模組。`.blend` 可直接編輯。

`compare/` 是前後同鏡位的比較圖。
