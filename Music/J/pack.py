#!/usr/bin/env python3
"""批次交付。 python pack.py 1 J01 J02 J03 → 試聽/第1批_串接.m4a、masters/zip/<ID>_WAV.zip；重寫 完成表.md。只重寫表：python pack.py"""
import glob
import json
import os
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import SR, m4a, preview_gain      # noqa: E402
from engine.qa import rd                     # noqa: E402


def meta(i):
    return json.load(open(f'{HERE}/data/{i}.json', encoding='utf-8'))


def zipit(i):
    os.makedirs(f'{HERE}/masters/zip', exist_ok=True)
    d, p = meta(i)['folder'], f'{HERE}/masters/zip/{i}_WAV.zip'
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for r, _, fs in os.walk(f'{HERE}/masters/{d}'):
            for f in sorted(fs):
                z.write(f'{r}/{f}', os.path.relpath(f'{r}/{f}', f'{HERE}/masters'))
        z.write(f'{HERE}/data/{i}.json', f'{d}/{i}.json')
        z.write(f'{HERE}/完成表.md', f'{d}/完成表.md')
    return p, os.path.getsize(p) / 1e6


def chain(no, ids):
    """串接試音：每項主版連播跨過循環點 (最後 20 秒 + 開頭 20 秒)，讓人直接聽到接縫"""
    out, k = [], SR
    for i in ids:
        m = meta(i)
        x = rd(f'{HERE}/masters/{m["folder"]}/{m["files"][0]}')
        x = np.concatenate([x[-20 * SR:], x[:20 * SR]])
        x *= preview_gain(x)
        x[:k] *= np.linspace(0, 1, k)[:, None]
        x[-k:] *= np.linspace(1, 0, k)[:, None]
        out += [x, np.zeros((SR // 2, 2))]
    m4a(f'{HERE}/試聽/第{no}批_串接_{"-".join(ids)}.m4a', np.concatenate(out))


def table():
    ms = [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(HERE + '/data/J*.json'))]
    L = ['# J 組完成表：夜班與無音樂模式的純環境音', '',
         '**未經人耳試聽。** 以下都是讀回 WAV 後的量測結果。48 kHz／24-bit WAV 另以壓縮包交付，不在版控內；可用 `python build.py <ID>` 重建。', '',
         '全組無樂器、無旋律、無人聲，所以拍速、拍號、調性都填「無」。', '',
         '| ID | 場景 | 長度 | 拍速・拍號・調性 | 循環起訖 sample | 主版響度 | 短時響度起伏 | 峰值 | 單聲道損失 | 接縫（÷檔內最大差分） | 分軌相加殘差 |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for m in ms:
        q, f = m['qa'], m['files'][0]
        L.append(f"| {m['id']} | {m['title']}（{m['place']}） | {m['seconds']}.000 秒 | 無 | 0 → {m['loop_end_exclusive']} | {q['響度_LUFS'][f]} LUFS | {q['短時響度起伏_LU'][f]} LU | {q['峰值_dBFS'][f]} dBFS | {q['單聲道損失_dB']} dB | {max(v['差分比檔內最大'] for v in q['接縫'].values())} | {q['分軌相加殘差_dBFS']} dBFS |")
    L += ['', '- 循環終點為不含端點的寫法；WAV 內另有 `smpl` 循環標記（終點含端點，等於長度減 1）。整個檔案從頭到尾循環，不用交叉淡化，殘響已繞回開頭。',
          '- 接縫值小於 1，表示連播三次時，接點的波形變化沒有超過檔案內部本來就有的變化。', '',
          '## 觸發與回復（全組共用）', '',
          '- 進入場景時 2 秒淡入，離開時 2 秒淡出。音樂靜音時環境音照常播放，環境音走自己的音量群組，不跟音樂音量連動。',
          '- 每項有主版和三種稀疏度：`main` 主版、`sparse1` 微疏、`sparse2` 疏、`sparse3` 極疏。四版同起點、同長度、同底噪，較疏的事件是較密版本的子集，所以可在任何時刻用 2 秒等增益交叉切換，不會多出新聲響。',
          '- 建議停留 3 分鐘後降一級，之後每 3 分鐘再降一級；重新進場回主版。這是製作提案。',
          '- 用分軌播放時，同一項的所有分軌要同一個 sample 起播、增益 1.0。檔名沒有稀疏度字尾的分軌四版共用；`gain_db` 不為 0 的，切換稀疏度時套用該增益即可。',
          '- 暫停可保留播放位置。戰歿、重試、換場一律 250 ms 淡出後停止，下次進場從任意位置起播都可以。',
          '- 門、機關、技能、泵的啟停瞬間聲都沒有烘進檔案，由遊戲音效負責。', '', '## 各項內容', '']
    for m in ms:
        q = m['qa']
        L += [f"### {m['id']} {m['title']}", '', '| 層 | 分軌 | 主版響度 | 四種稀疏度增益 dB | 檔案 |', '|---|---|---|---|---|']
        for n, s in m['stems'].items():
            L.append(f"| {s['layer']} | {s['name']}{'' if s['default_on'] else '（預設關）'} | {s['lufs']} LUFS | {'／'.join(str(g) for g in s['gain_db'])} | {'、'.join('`' + os.path.basename(f) + '`' for f in s['files'])} |")
        L += ['', '- 混音：' + '、'.join(f'`{f}`' for f in m['files'])]
        for s in m['states']:
            L.append(f"- 狀態「{s['zh']}」：{s['trigger']} → 關 {'、'.join(s['off'])}{'，開 ' + '、'.join(s['on']) if s['on'] else ''}，{s['fade_out']} 秒。回復：{s['restore']}。")
        b = q['頻帶響度_LUFS']
        L += [f"- 頻帶：手機可播範圍（250 Hz–8 kHz）{b['手機可播_250_8k']} LUFS；2–8 kHz {b['錶針_2k_8k']} LUFS；4 kHz 以上 {b['高_4k_20k']} LUFS。500 Hz–4 kHz 左右相關 {q['左右相關_500_4k']}（接近 0 表示中央沒有固定聲源）。",
              f"- 試聽：`試聽/{m['id']}_{m['title']}_主版一輪.m4a`、`試聽/{m['id']}_{m['title']}_稀疏度與狀態.m4a`（比 WAV 大 {m['preview_gain_db']} dB）", '']
    L += ['## 來源與授權', '', '全部由本目錄程式合成（塑形雜訊、共鳴模型、氣泡模型、環狀殘響）。沒有取樣、沒有外部素材、沒有付費服務，可用於遊戲。', '',
          '## 未驗項', '', '- 未經人耳試聽：像不像該場景、久聽會不會煩、各層比例是否合適，都還沒有人確認。', '- 沒有在遊戲引擎、實體手機喇叭上測過；沒有和實際的錶針、腳步、輕功音效一起混過。',
          '- 手機試聽為 AAC，檔頭有編碼延遲，不能拿來驗循環點；接縫請聽串接試音（中點就是循環點）或 WAV。', '- 「水流不蓋錶針」和「避開高頻尖聲」只用頻帶響度與純音突出量確認。', '']
    open(f'{HERE}/完成表.md', 'w', encoding='utf-8').write('\n'.join(L))


if __name__ == '__main__':
    a = sys.argv[1:]
    table()
    if a:
        with ThreadPoolExecutor(4) as ex:
            f = ex.submit(chain, a[0], a[1:])
            for p, mb in ex.map(zipit, a[1:]):
                print(p, round(mb), 'MB')
            f.result()
