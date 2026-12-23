# 《明早六點》原創配樂 B：十二場首領戰

（在交付的 zip 裡，`build.py`、`engine/`、`tracks/` 放在「重建程式」資料夾；曲目資料夾在最上層。）

全部由 `engine/` 的合成程式與 `tracks/` 的樂譜產生。沒有使用取樣、遊戲音源、付費服務或指定作品的旋律。

## 每首的檔案

| 檔案 | 內容 |
|---|---|
| `out/Bxx_*/Bxx_試聽.mp3` | 引入 → 一階一輪 → 轉階 → 二階一輪 → 脫戰，直接播放用 |
| `out/Bxx_*/mix/` | 五段混音：`intro`、`p1_loop`、`trans`、`p2_loop`、`out` |
| `out/Bxx_*/stems/` | 同樣五段，各四分軌：`field` 場域、`pulse` 脈搏、`theme` 主題、`threat` 威脅 |
| `out/Bxx_*/Bxx.mid` | 全曲 MIDI，每聲部一軌，含段落與循環標記 |
| `out/Bxx_*/Bxx.rpp` | REAPER 工程，分軌已排在時間軸上 |
| `out/Bxx_*/Bxx_loop.json` | BPM、小節數、循環起訖樣本、響度 |
| `tracks/bxx.py` | 可編輯的樂譜與音色設定，改完重建即可 |

## 接進遊戲

- 混音就是四分軌直接相加，全部同起點、等長、48 kHz。靜音任何一軌都不會影響其他軌的對位。
- `*_loop` 整個檔案從頭到尾循環，不用交叉淡化。尾音與殘響已經繞回檔案開頭。
- `intro`、`trans`、`out` 比音樂長度多幾秒尾音。在 `music_samples` 的位置開始播下一段，讓尾音疊在上面自然消失。
- `trans` 可以在任何一個小節線切入，切入時一階循環用約 80 毫秒淡出。
- 進房可以略過 `intro` 直接播 `p1_loop`；沒有轉階就讓 `p1_loop` 一直循環。

## 重建

```
pip install -r requirements.txt      # 另需 ffmpeg
python build.py B01 B05 B04          # 指定曲目；不寫就是全部
python build.py --flac B01           # 24-bit FLAC 母帶，輸出到 out_flac/
python engine/qa.py B01              # 長度、分軌相加、循環接縫、峰值、頻帶
python engine/theory.py B01          # 離調音、樂段重複度
```

## 尚未驗證的部分

- 製作環境沒有喇叭，**所有曲目都沒有經過人耳試聽**。目前只以檔案分析確認長度、循環接縫、峰值、響度、單聲道相容、頻帶與調性。音色好不好聽、樂句的表情、跟對講和劍聲的實際遮蔽，要由人試聽決定。
- 弓弦、簫、笙、銅管是物理感的合成音色，不是真人錄音。
- `.rpp` 依 REAPER 文字格式產生，沒有在 REAPER 裡打開過。
- MIDI 不含滑音與泛音，這些寫在 `tracks/*.py`。
