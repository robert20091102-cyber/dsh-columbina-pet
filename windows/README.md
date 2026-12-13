# MMD 桌寵 — Windows 版

和 Android 版共用同一套網頁程式（`android/web`），用 Electron 包成 Windows 桌面程式。

## 使用

1. 解壓 `MMDPet-Windows-版本.zip`，執行資料夾裡的 `MMDPet.exe`（免安裝）。
2. 桌寵出現在螢幕右下角，浮在所有視窗上方；第一次開啟會同時打開「設定」視窗（和 Android App 的介面相同：模型、渲染、動作、表情、桌寵）。視窗夠寬時模型檢視與設定左右排列，可在「渲染」頁的「介面」改成上下排列。
3. 系統匣（右下角通知區）的圖示：點一下開設定；右鍵選單可以顯示 / 隱藏桌寵、把桌寵叫回螢幕右下角、設定開機時自動啟動、結束程式。關掉設定視窗不會結束程式。

### 操作

- 左鍵點角色：和手機上點一下相同（摸頭、隨機表情或動作）。
- 左鍵拖曳：拿起來移動，用力甩出去會飛起來、撞牆反彈。
- 長按左鍵或按右鍵：開啟選單。
- 只有點在角色身上才算；透明的地方點下去會穿透到後面的視窗。
- 開啟重力時落在工作列上方（「桌寵」頁的「離螢幕底部」從工作列上緣算起）。

### 和 Android 版的差異

- 沒有「打字時鍵盤彈出」、輔助功能（鍵盤偵測、開啟其他 App 時的反應）與電量提醒。
- 開著設定視窗時桌寵不會隱藏，設定改了馬上看得到。
- 設定存在 `%APPDATA%\MMDPet`；輸出的 PNG 存到「圖片\MMDPet」。

## 建置

需要 Node.js 18+ 與 Python 3（Pillow，用來產生圖示）。在 Linux / macOS / Windows 都可以建置 Windows 版（不需要 Wine）：

```
cd windows
npm install
node build.mjs
```

`build.mjs` 會：建置 `android/web` → 把 `android/app/src/main/assets` 的網頁、內建模型（`models/*.zip`）、內建動作（`motions/`）複製到 `windows/assets` → 產生圖示（有 `android/app/src/personal` 的個人圖示就用它）→ 用 `@electron/packager` 打包 win32-x64 → 以 `resedit` 設定 exe 圖示與版本資訊 → 壓縮成 `dist/MMDPet-Windows-版本.zip`。

`windows/assets`、`dist`、個人圖示都不進版本控制：內建模型與動作的使用規約禁止二次配布，只在本機打包個人使用。

開發時可以直接 `npx electron .` 執行（需要先跑過一次 `node build.mjs` 讓 `assets` 存在）。

## 檔案

- `main.js`：主程序。設定檔、系統匣、桌寵視窗（透明、置頂、不在工作列）、視窗運動（拖曳 / 甩出去 / 重力 / 反彈 / 散步 / 跳躍，移植自 Android 的 `PetService.kt`），以及每 0.1 秒判斷滑鼠下是不是角色（不是就讓點擊穿透）。
- `preload.js`：提供網頁需要的 `window.Android` 介面（方法與 Android 版 `Bridge.kt` 相同），並把桌寵視窗的滑鼠事件轉給主程序。
