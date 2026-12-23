#!/usr/bin/env python3
"""重寫 完成表.md；加參數可做串接試音： python table.py 1 K01 K02 K03"""
import glob
import json
import os
import subprocess
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'F')]
from engine.layer import m4a, SR
import route

if len(sys.argv) > 1:
    out = []
    for i in sys.argv[2:]:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', glob.glob(f'{HERE}/試聽/{i}_*直通路線.m4a')[0], '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        out += [x[:-2 * SR]]
    m4a(f'{HERE}/試聽/第{sys.argv[1]}批_串接_{"-".join(sys.argv[2:])}.m4a', np.concatenate(out), 112)
ms = [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(HERE + '/data/K*.json'))]
L = ['# K 組完成表：跨關戰役與改道', '', '**未經人耳試聽。** 以下只代表量測結果。48 kHz／24-bit WAV 另以壓縮包交付，不在版控內；可用 `python build.py <ID>` 重建。', '',
     '| ID | 路線 | 拍速（4/4） | 調性 | 接首領曲 | 直通路線響度 | 峰值 | 單聲道損失 |', '|---|---|---|---|---|---|---|---|']
import importlib
for m in ms:
    t = importlib.import_module('tracks.' + m['id'].lower())
    q = m['qa']
    L.append(f"| {m['id']} {m['title']} | {' → '.join(m['stops'])} | {' → '.join(map(str, m['bpm']))} | {' → '.join(m['keys'])} | {'、'.join(t.BASES)} | {q['直通路線_LUFS']} LUFS | {q['峰值_dBFS']} dBFS | {q['單聲道損失_dB']} dB |")
L += ['', '## 用法（全組共用）', '',
      '每關之間一條接道，每條五段，檔名中的 `h1`、`w1`… 數字是第幾條接道：', '',
      '| 段 | 小節 | 作用 |', '|---|---|---|', '| h 收束 | 4 | 前曲在小節線結束後接上：舊拍速，去鼓，和聲收到兩調的共通音 |', '| w 等待 | 8，循環 | 無拍；可無限延長 |',
      '| g 直通 | 4 | 新調性。前兩小節半拍、後兩小節全拍，結尾小節線接下一首首領曲或長圖 |', '| d 改道 | 4 | 接道 1：直接進第三關的調性與拍速，用於跳過中關。接道 2：停在開放音程，不指定去處 |', '| b 封閉返回 | 4＋尾音 | 回到舊調，靜止收住 |', '',
      '- 8 小節版：h → g（或 d、b）。16 小節版：h → w → g。等待：讓 w 循環。',
      '- 觸發只看關卡狀態：過關確認播 h；玩家開啟選路畫面或載入未完成就留在 w；確認目的地播對應出口。不要求玩家聽完。',
      '- 逐段在小節線相接，前一段的尾音疊過去。h 末兩小節與各出口前兩小節已混入 w 的頭尾，在 w 的循環點換段時波形連續。玩家提早確認時，不必等循環結束：在 w 的任一小節線用 1 小節等功率交叉淡化接出口。8 小節版也照用。',
      '- 略過（跳過過場）：接道整體 300 ms 淡出，直接開始下一首。載入回舊檔、重試、戰歿時，停止全部接道並清掉播放位置。',
      '- 四條分軌 place、tone、pulse、extra 同起點同長度，相加即 mix；`extra` 是變體層。', '- 接道不預設三關的先後劇情，只處理調性與拍速；重訪、單獨挑戰都能從任何一條接道開始。', '', '## 各段長度與 sample', '']
for m in ms:
    q = m['qa']
    L += [f"### {m['id']} {m['title']}", '', f"- 變體層 extra：{m['extra']}", f"- {m['note']}", '', '| 段 | 拍速 | 音樂長度 | 起訖 sample（下一段起點） | 檔案總 sample |', '|---|---|---|---|---|']
    for f, v in m['sections'].items():
        if f.endswith('_mix.wav'):
            n = f.split('_')[1]
            L.append(f"| {n} {route.SEC_ZH[n[0]]} | {v['bpm']} | {v['music_samples'] / 48000:.3f} 秒 | 0 → {v['music_samples']}{'（循環）' if 'loop_end' in v else ''} | {v['file_samples']} |")
    mx = max(x for k, v in q['接點跳差比'].items() if '→w→' in k for x in v)
    L += ['', f"- 和聲：{q['和聲']['音數']} 個音，等待段只用兩調共通音、出口用新調（開頭兩小節可保留共通音；接道 2 的改道停在開放音程），違反 {len(q['和聲']['不在允許音內'])} 個。", f"- 接點：六種走法（含等待連播兩次）的接點跳差，最大為一般波形起伏上緣的 {mx} 倍（超過 1.5 才視為可疑）。",
          f"- 封閉返回檔尾：{q['封閉返回_檔尾_dBFS'][0]:.0f}、{q['封閉返回_檔尾_dBFS'][1]:.0f} dBFS，已靜。", '']
fd = json.load(open(HERE + '/data/長圖漸弱.json', encoding='utf-8'))
L += ['## 接 C 組長圖時的出口漸弱（已採用）', '', '長圖開場刻意安靜，出口照原音量播會突然掉下去，所以下一段是長圖時，由遊戲播放時漸弱。音檔不變。數值也在 `data/長圖漸弱.json`。', '',
      f"- {fd['rule']}", f"- 不套用：{'、'.join(fd['not_for'])}。", '- 與 w→出口的 1 小節交叉淡化同時發生時，兩條增益相乘。', '',
      '| 路線 | 出口 | 下一張長圖 | 出口結尾增益 | 漸弱長度（sample） | 音量落差：原本 → 漸弱後 |', '|---|---|---|---|---|---|']
L += [f"| {x['route']} | {x['exit']} | {x['next_map']} | {x['gain_db_end']} dB | {x['ramp_samples']} | {x['drop_before_db']} → {x['drop_after_db']} dB |" for x in fd['fade']] + ['']
L += ['## 來源與授權', '', '全部由程式合成（引擎在 `Music/F/engine`），沒有取樣、外部素材或付費服務。試聽「直通路線」前後各接 4 小節 B 組首領曲，只作示範，WAV 內不含。', '',
      '## 未驗項', '', '- 未經人耳試聽：轉調順不順、等待段會不會悶、K05 的遠處／頭頂／腳下是否分得出來，都還沒有人確認。', '- 沒有在遊戲引擎上測過切換，也沒有在實體手機喇叭上聽過。',
      '- 接 B 組首領曲、接 C 組長圖都以檔案試接過（後者見 `Music/試接/`），沒有在遊戲裡接過。', '- K05 三個據點沒有各自的關卡配樂可對齊，調性拍速依 B09。']
open(f'{HERE}/完成表.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
