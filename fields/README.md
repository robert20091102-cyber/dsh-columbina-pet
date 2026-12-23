# 小隊戰鬥場地原型

獨立的繁中網頁，與本 repo 的桌寵外掛互不相干，也不會打包進外掛。

- **直接玩**：開 `dist/index.html`（單一檔，離線雙擊即可；字型連不上時用系統字型）。
- **場地**：泵站、修配廠、溫室、廢料場可玩；月台與茶山只有資料。廢料場要在「測試設定」勾選軍事基地已解鎖。
- **操作**：WASD、滑鼠、E 長按互動、F 交給 Iris、Shift 衝刺、P 暫停；手機左半移動、右半轉視角。

## 結構

| 路徑 | 內容 |
| --- | --- |
| `data/fields.json` | 委託書原始場地資料，外觀與碰撞都從這裡來 |
| `src/core/` | 不含畫面的規則：碰撞、視線、尋路、隊友、敵人、任務、結算 |
| `src/view/` | 共用場景讀取器、材質、水花、音效 |
| `blender/` | Blender 建模腳本；`blender/blend/*.blend` 可直接用 Blender 5.2 開啟 |
| `assets/models/` | Blender 匯出的 GLB |
| `test/` | 自動驗收 |

## 重建與測試

```sh
npm install
pip install bpy==5.2.6          # 需 Python 3.13；或用 Blender 內建 Python
npm run models                  # Blender → assets/models、blender/blend
npm run build                   # → dist/index.html
npm test                        # 規則驗收
npm run test:browser            # 真瀏覽器操作（需 Playwright）
```

重跑 `npm run models` 會覆寫 `.blend`。手動改模型時，請另存新檔，或從 Blender 匯出 GLB 蓋掉 `assets/models/` 的同名檔再 build。節點名稱（如 `gate0`、`box0`、`pipeRed`）不能改。

## 接經營端

結算時網頁會發出 `field:settled` 事件，`detail` 只有五個欄位：

```json
{"sortieId":"test-001","mapId":"pump","success":true,"mech":"damaged","rescued":2}
```

場地不改庫存。`src/core/settle.js` 的 `createLedger` 是測試用的收帳替身，示範出勤編號去重、按地點記首通、修配廠與溫室先通者送一次 4 補。測試紀錄存在 `squad-fields.test.v1`，不碰其他存檔。

## 原稿沒寫死、由原型決定的規則

- 機體耐久低於七成算受損，歸零算損失。目標完成後才損失，小隊自行撤離，仍算通關。
- 修配廠的 A 是捷徑，只取得 B 也算完成。廢料場必須先移開貨櫃才能掛 B。
- 機關本體只會把玩家機體推開，不列入場地碰撞資料。
