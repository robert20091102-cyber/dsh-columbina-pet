# A 組完成表（基地與開場）

**未經人耳試聽。** 以下只用量測檢查：接縫、分軌相加、音準、響度、單聲道。

- 來源授權：原聲樂器取樣來自 Versilian Studios《VSCO 2 Community Edition》（CC0 1.0，GitHub sgossner/VSCO-2-CE）；電鋼琴、指腹撥弦、毛氈鼓、脈衝、通風聲與空間殘響為本工程自製合成。作曲為原創。無人聲、無語音取樣。
- 母帶 48 kHz／24-bit WAV；同一族的分軌與混音共用同一固定增益，未使用限幅器，分軌直接相加即為混音（誤差只有 24-bit 量化）。
- 循環檔以環狀緩衝製作，尾音與殘響已摺回開頭；迄點 sample 不含，直接接回 0。
- 試聽檔 `listen/*.m4a` 為 AAC，編碼會在首尾加入填補，**循環點以 WAV 為準**。
- 觸發都來自畫面、文字框開關、翻頁或選項確認，不依讀字秒數。同類事件不疊播。
- 重建：`pip install numpy scipy numba soundfile pyloudnorm`，下載 VSCO-2-CE 後 `VSCO=… BANK=… python3 -m engine.bank`，再 `OUT=… python3 build.py base`（其餘見 build.py）。

## 未驗項
- 音色喜好、樂句是否動人、長聽疲勞度：需要人耳。
- 真機喇叭與藍牙延遲、遊戲引擎內的同步切換與循環：未測。
- 與第一人稱現場音效同時播放的遮蔽程度：未測。
