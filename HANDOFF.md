# 交接說明（MMD 桌寵）

目前版本：Android **1.11.0（versionCode 38）**、Windows **1.11.0**。開發分支：`claude/admiring-ptolemy-93g1vy`（最新 commit `d0d5596`）。

## 專案結構
- `android/` — Kotlin App：設定介面用 WebView，桌寵是 `PetService` 懸浮視窗。
  - `android/web/src/` — 3D 部分（three.js 0.170 + MMDLoader + Ammo 物理，物理在 Web Worker 跑）。
    - `viewer.js` 渲染、動作、轉身（臨界阻尼彈簧）；`main.js` 設定頁；`native.js` 預設值。
    - `physics-worker.js` / `physics-client.js` 物理執行緒；`physics-tune.js` 剛體調校與 `PenetrationGuard`（偵測卡住/抽動的零件：小飾品固定到骨頭，其他只取消卡住那一對的碰撞；Bullet 碰撞群組只有 16 bit 可用）。
  - `android/app/src/main/java/com/columbina/mmdpet/PetService.kt` — 視窗拖曳、拋出、散步（含起步加速、到邊緣減速）。
- `windows/` — Electron 39 版，`main.js` 為視窗邏輯（與 PetService 對應），透過 `window.Android` 墊片共用同一份 web 程式。
- `docs/` 為舊網頁版，不再重新產生。

## 建置
- Web：`cd android/web && node build.mjs`（輸出到 `android/app/src/main/assets/web/`）。
- Android：`cd android && ./gradlew assembleRelease lint`（lint 目前應為 12 warnings / 0 errors）。
- Windows：`cd windows && node build.mjs` → `windows/dist/MMDPet-Windows-<版本>.zip`。
- 改版號：`android/app/build.gradle.kts`（versionCode / versionName）與 `windows/package.json`。

## 必須遵守（授權）
- **絕不可提交或公開任何模型檔**（PMX、zip、貼圖）。哥倫比婭、桑多涅模型說明：禁止二次配布、禁止商用。若娜瓦模型只在使用者個人版本內建，絕不能上傳。
- **RK 動作包（.vmd，共 43 個）** 禁止商用、禁止二次傳播，已 gitignore，只放進使用者自己的 APK / Windows zip。
- 個人圖示 `android/app/src/personal/`、`windows/assets`、`windows/dist`、`windows/icon.png`、`windows/icon.ico` 皆已 gitignore，不要提交。
- 製作名單文字不放進 App 介面。
- 提交前用 `git status` 確認沒有模型、動作檔或圖示被加入。

注意：模型與動作檔不在 repo 裡，新的環境需由使用者另外提供才能建出完整 APK。

## 最近完成（1.11.0）
- 小飾品／裙擺抽動修正（`PenetrationGuard`）。
- 散步起步轉身改為平滑加減速；新增「轉身時間」滑桿（0.2～2.5 秒，預設 0.8）。
- 視窗散步起步加速、到螢幕邊緣先減速再轉身（Android 與 Windows）。

已知取捨：菱形袖飾固定在手臂上不再擺動；內層短裙碰到前臂時可能稍微重疊。桑多涅載入後約 2.7 秒會自動重擺一次裙擺（原本就有）。

## 待辦
目前沒有未完成的需求；等使用者實機測試 1.11.0 的回饋。
