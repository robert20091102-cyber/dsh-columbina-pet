# L 組：演武場、試招與模擬戰

- `完成表.md`：長度、循環點、觸發與回復、量測、來源授權、未驗項
- `試聽/`：AAC 手機試聽。`第N批_串接` 裡每首循環曲的正中間就是循環接點
- `tracks/`：樂譜與音色；`engine/`：合成、混音、量測；`retry.py`：L05 重試規則的參考實作；`data/`：機器可讀的資料

```
pip install -r requirements.txt        # 另需 ffmpeg
python build.py L01                    # 重建 WAV、分軌、MIDI（masters/）與試聽
python engine/qa.py L01                # 量測，寫入 data/L01.json
python pack.py                         # 重寫完成表
```
