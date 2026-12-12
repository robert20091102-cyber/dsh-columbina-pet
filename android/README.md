# 哥倫比婭 3D 桌寵（Android）

離線的 Android 3D 桌寵 App：讀取 MMD 模型（`.pmx` / `.pmd`），以懸浮窗顯示在桌面與其他 App 上層。以《原神》哥倫比婭（少女）MMD 模型為範例製作，也能導入其他同格式模型。

## 功能

- **3D 桌寵懸浮窗**：透明背景，可拖曳到任何位置；拖曳時頭髮、裙擺會因物理慣性甩動。
  - 點頭部是摸頭，點身體會出現隨機表情或動作，睡著時點一下會叫醒她。
  - 拿起來時會掙扎；用力甩出去會飛起來、撞到螢幕邊緣反彈。開啟「重力」後放開就會掉到螢幕底部，並在底部彈跳、落地。
  - 長按開啟選單：歪頭、旋舞、動作庫中標 ★ 的動作（例如害羞、思考、驚訝、攤手、撫胸…）、散步、睡覺、打開 App、關閉桌寵。
  - 自主行為：自己在螢幕上散步、偶爾做小動作、閒置一段時間後睡覺（頭上飄 z）。
  - 對話氣泡：依時段打招呼、互動台詞、整點報時、電量提醒（低電量、插上 / 拔掉電源、充滿）。
  - 待機動畫：呼吸、輕微搖擺、眨眼、隨機看四周。
  - **哥倫比婭風格姿勢**（參考遊戲內實機畫面，可在「動作」分頁關閉）：右手指尖朝上輕放胸前、左手橫在下方托著墜飾、手指微彎；左腳伸直踮腳支撐，右腳膝蓋往內收、腳跟抬起交叉在前。走路是踮腳的輕盈小步、雙腳踩在同一直線、後腳往後勾起，手不擺動；被甩出去時雙膝往後彎、腳尖繃直、雙手往兩側張開；「旋舞」是雙手展開、單腳後勾踮腳轉一圈。手部位置以兩節 IK 求解，其他模型也能套用。
  - 內建手勢動作只套用上半身，腿部保持上述踮腳站姿。
  - 手勢動作使用 VMD 動作檔，從目前姿勢平滑淡入、結束後淡回待機；VMD 沒有表情軌時會依動作自動配上表情。
  - 程序動作（歪頭、旋舞、摸頭、走路、睡覺、被拿起 / 甩出去）只依賴 MMD 標準骨骼 / 表情名稱，其他模型也通用；T 字 / A 字姿勢的模型會自動把手臂放下。
- **動作庫**
  - `assets/motions/` 的 `.vmd` 會打包進 APK 作為內建動作（不進版本控制，見該資料夾的 README）；`少女初始站立.vmd` 會成為待機站姿。
  - 「動作」分頁：▶ 播放一次、☆ 加入桌寵選單 / 隨機動作、↻ 設為桌寵待機循環。
- **導入模型 / 動作**
  - `.zip`：內含 `.pmx` / `.pmd` 與貼圖資料夾（自動偵測 UTF-8 / Shift_JIS / GBK / Big5 檔名編碼，並以模型內的貼圖路徑驗證）。
  - 直接多選 `.pmx` + 貼圖（找不到資料夾結構時以檔名比對）。
  - `.vmd` 動作：導入後出現在動作庫，用法同內建動作。
  - 一個壓縮檔內有多個 `.pmx`（例如「少女」與「少女_闭眼」）會列為同一模型的不同版本。
- **3D 渲染 2D**
  - 渲染風格（預設 MMD 原版）：**MMD 原版**（模型自帶 toon 貼圖）／**三渲二**（硬邊兩階明暗 + 加粗描邊）／**平面 2D**（不受光、近正交鏡頭、粗描邊）。
  - 描邊開關與粗細、物理開關、幀率。
  - **輸出透明背景 PNG**：以目前視角把 3D 模型渲染成 2D 立繪（1×–3× 解析度，自動裁切），存到相簿 `Pictures/MMDPet`。
- **表情**：所有表情滑桿（依 眉 / 眼 / 口 / 其他 分類），設定會同步到桌寵；例如哥倫比婭模型的「Mask Off」可摘下眼罩。
- **效能**：物理（頭髮、裙擺）在背景執行緒（Web Worker）計算，畫面與觸控不會被拖慢；可選畫質（流暢 / 標準 / 高清）與最高幀率（App 30–120、桌寵 20–120，90 / 120 需螢幕支援）。打開 App 時桌寵會暫停並隱藏。
- **完全離線**：不需要網路權限，所有資料存在手機本機（IndexedDB / SharedPreferences）。

## 安裝與使用

1. 安裝 APK（Android 8.0 以上）。
2. 開啟 App →「模型」頁點「＋ 導入模型 / 動作」，選擇模型 zip。若 APK 內建了模型則會自動載入。
3. 「渲染」頁選擇風格，「表情」頁調整表情。
4. 「桌寵」頁點「啟動桌寵」，第一次需要在系統設定中允許「顯示在其他應用程式上層」，回到 App 再點一次。

> rar / 7z 壓縮檔請先轉成 zip。模型有 600 個以上剛體時物理較吃效能，低階手機可在「渲染」頁關閉物理或把桌寵幀率調到 20。

## 建置

需求：JDK 17+、Android SDK（compileSdk 35）。網頁部分已預先建置在 `app/src/main/assets/web/`，只改 Android 端時不需要 Node.js。

```bash
cd android
# （選用）把模型 zip 放到 app/src/main/assets/models/ 會一起打包，見該資料夾的 README
./gradlew assembleRelease     # 產物：app/build/outputs/apk/release/app-release.apk（以 debug 金鑰簽署，可直接側載）
```

修改網頁（`web/src/`）後重新產生 assets：

```bash
cd android/web
npm install
npm run build        # 或 npm run dev（不壓縮、含 sourcemap）
```

在電腦瀏覽器中開發：於 `android/app/src/main` 啟動任意靜態伺服器，開啟 `/assets/web/index.html`（App 介面）或 `/assets/web/index.html?mode=pet`（桌寵畫面）。

## 結構

```
android/
├── app/src/main/
│   ├── java/com/columbina/mmdpet/
│   │   ├── MainActivity.kt   主畫面（WebView）、檔案選擇、權限
│   │   ├── PetService.kt     前景服務 + 懸浮窗、觸控（拖曳 / 點擊 / 長按）、拋擲 / 重力 / 散步、電量事件
│   │   ├── Bridge.kt         window.Android：設定、啟停桌寵、儲存 PNG
│   │   └── WebSetup.kt       WebView 設定、以 https://appassets.androidplatform.net 提供 assets
│   └── assets/
│       ├── web/              建置後的網頁（three.js + ammo.js 物理）
│       ├── models/           （選用）內建模型 zip，不進版本控制
│       └── motions/          （選用）內建 VMD 動作，不進版本控制
└── web/src/
    ├── main.js               App 介面與桌寵模式
    ├── viewer.js             three.js 渲染、渲染風格、待機動作、物理、VMD、拍照
    ├── actions.js            程序動作與狀態（歪頭、旋舞、走路、睡覺…）
    ├── stance.js             手部兩節 IK、哥倫比婭風格的手部姿勢
    ├── motions.js            內建動作庫的中文名稱、表情、台詞與出處
    ├── lines.js              對話氣泡台詞
    ├── physics-worker.js     物理執行緒（Ammo + MMDPhysics）
    ├── physics-client.js     主執行緒與物理執行緒之間的姿勢同步
    ├── vfs.js                zip 解壓與編碼偵測、IndexedDB、貼圖路徑解析
    └── native.js             與原生層的橋接
```

## 授權

- 程式碼：MIT（同倉庫 [LICENSE](../LICENSE)）。
- 使用 [three.js](https://threejs.org/)（MIT，含 MMDLoader / MMDAnimationHelper / OutlineEffect）、[ammo.js](https://github.com/kripken/ammo.js)（zlib）、[fflate](https://github.com/101arrowz/fflate)（MIT）。
- **模型不隨倉庫發佈。** 哥倫比婭模型由 miHoYo 提供、觀海改造，規約禁止二次配布與商業使用；請自行從官方管道取得，並遵守模型附帶的 readme。
- **動作不隨倉庫發佈。** `motions.js` 只記錄檔名對應的中文名稱與表情；RK贝今天也很快乐的 MiaoBox 動作庫禁止商用與二次傳播，使用時需註明「動作：RK贝今天也很快乐」（App 的「動作」分頁會自動顯示）。
