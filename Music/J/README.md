# J 組：夜班與無音樂模式的純環境音

- `完成表.md`：量測、觸發與回復、來源授權、未驗項
- `試聽/`：AAC 手機試聽。`第N批_串接` 每段的正中間就是循環接點
- `tracks/`：各場景的聲音設定；`engine/`：合成與量測；`data/`：機器可讀的循環點、增益與狀態

```
pip install -r requirements.txt        # 另需 ffmpeg
python build.py J01                    # 重建 WAV（masters/）、試聽
python engine/qa.py J01                # 量測，寫回 data/J01.json
python pack.py                         # 重寫完成表
```
