# GLB 檢視器

3D 模型檢視器，有兩種用法：用瀏覽器開啟單一檔案 `dist/index.html`，或在 Android 手機安裝 App（見 `android/`）。兩者內容相同，都不需要網路，模型只在你的裝置上處理，不會上傳。

這是獨立的網頁工具，和桌寵外掛的程式沒有關係，也不會包進外掛。

## 開啟檔案

把檔案拖進畫面，或按「開啟檔案」。

| 類型 | 格式 | 說明 |
|---|---|---|
| 人物 | `.vrm` | 以一般模型顯示，沒有彈簧骨 |
| 人物 | `.pmx`、`.pmd`（MMD） | 有骨架、貼圖、頂點表情。沒有物理、反光貼圖和材質表情，也不讀 `.vmd` 動作 |
| 人物 | `.fbx` | 骨架、動作、表情、內嵌貼圖都會保留，要 7.0 以上的版本 |
| 通用 | `.glb`、`.gltf` | 支援 Draco、Meshopt、KTX2 壓縮 |
| 通用 | `.obj`、`.dae`、`.usdz`、`.3ds` | OBJ 請連同 `.mtl` 和貼圖一起選 |
| 列印 | `.stl`、`.3mf`、`.ply` | STL 和 3MF 當成公釐、Z 朝上。點雲不能顯示 |
| 打包 | `.zip` | 自動解開，有多個模型時可以挑。讀得懂日文、簡繁中文的舊式檔名 |
| 其他 | `.hdr`、圖片 | HDR 換成環境光；先選材質再拖入圖片，會換掉底色貼圖 |

模型有另外的貼圖時，請一起選取、整包 ZIP，或拖入整個資料夾。

GLB 和 VRM 以外的格式，開啟時會轉成 GLB，所以檢查、修改、匯出都能用，也可以拿來轉檔。

## 功能

- **顯示**：20 種模式，包含原始材質、三渲二、白模、線框、面朝向、各種貼圖、UV 棋盤、貼圖密度。
- **光影**：7 組環境光、主光方位、泛光、環境遮蔽、景深、色調。
- **物件**：階層清單、搜尋、移動、旋轉、縮放、隱藏、刪除、復原。
- **材質**：改顏色與數值、更換貼圖、查看色版與 UV、套用光照貼圖。
- **動作**：時間軸、逐格、速度、淡化、表情，也能借用另一個檔案的動作。
- **工具**：剖面、分開零件、量距離、修改註記、走進場景。
- **檢查**：面數、繪製呼叫、貼圖記憶體、常見問題，可以複製成報告。
- **輸出**：PNG（可透明）、四視圖、環繞影片、修改後的 GLB、瘦身。

快速鍵請按右上角的「?」。

## 專案專用的處理

- VRM 和 MMD 角色會自動用三渲二顯示。
- 材質名稱符合小隊場地規則（`toon`、`glow`、`beam` 等）時，會自動切到「小隊場地」模式。這是近似預覽，實際畫面以遊戲內為準。
- 專案的角色和舊版 VRM 正面朝 -Z，檢視器會自動把「前」轉到正面。
- 光照貼圖會依 `(E/π/8)^(1/3)` 的編碼還原亮度。

## 開發

```bash
npm install
npm run build        # 產生 dist/index.html
npm test             # 檔案層測試
npm run test:browser # 在瀏覽器裡跑過每個功能，需要 playwright，約 1 分鐘
npm run test:browser -- edit phone   # 只跑指定的組別
```

| 檔案 | 內容 |
|---|---|
| `src/main.js` | 狀態、開檔、工具列、快速鍵 |
| `src/viewer.js` | 繪圖、相機、後製、點選、走動 |
| `src/shade.js` | 顯示模式 |
| `src/env.js` | 環境光 |
| `src/panels.js` | 八個分頁 |
| `src/glb.js` | 讀寫 GLB 與健康檢查，不依賴瀏覽器 |
| `src/load.js`、`src/out.js`、`src/slim.js` | 讀檔、輸出、瘦身 |
| `src/convert.js`、`src/pmx.js` | 其他格式轉成 GLB；MMD |
| `src/native.js` | Android App 的接口 |
| `android/` | Android App 專案 |
| `src/anim.js`、`src/marks.js` | 動作；量測、註記、爆炸圖 |

## Android App

需要 JDK 17 以上和 Android SDK 35。先 `npm run build`，網頁會在打包時自動放進 App。

```bash
cd android
./gradlew assembleRelease   # 產生 app/build/outputs/apk/release/app-release.apk
```

支援 Android 10 以上，畫面需要 Android System WebView 123 以上。App 沒有網路權限，存檔會放進「下載」資料夾。

簽章：在 `android/keystore.properties` 填 `storeFile`、`storePassword`、`keyAlias`、`keyPassword` 就會用自己的金鑰，沒有就用這台電腦的 debug 金鑰。同一把金鑰簽的新版才能直接蓋過舊版。金鑰不能放進倉庫，已經排除。

`samples/` 的兩個模型取自這個專案的泵站場地與角色 Rin。
