#!/usr/bin/env python3
"""批次交付。 python pack.py 1 F01 F04 F05 → 試聽/第1批_串接.m4a、masters/zip/<ID>_WAV.zip；重寫 完成表.md。 只重寫表： python pack.py"""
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
from engine.layer import m4a, SR


def read(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)


def meta(i):
    return json.load(open(f'{HERE}/data/{i}.json', encoding='utf-8'))


def folder(i):
    return os.path.basename(glob.glob(f'{HERE}/masters/{i}_*')[0])


def zipit(i):
    os.makedirs(f'{HERE}/masters/zip', exist_ok=True)
    d = folder(i)
    p = f'{HERE}/masters/zip/{i}_WAV母帶與分軌.zip'
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for f in sorted(os.listdir(f'{HERE}/masters/{d}')):
            z.write(f'{HERE}/masters/{d}/{f}', f'{d}/{f}')
        z.write(f'{HERE}/data/{i}.json', f'{d}/{i}.json')
    return p, os.path.getsize(p) / 1e6


def chain(no, ids):
    """串接試音：每首取疊合版第 2–30 小節，前後半秒淡入淡出。"""
    out = []
    for i in ids:
        g = glob.glob(f'{HERE}/試聽/{i}_*疊在*.m4a') or glob.glob(f'{HERE}/試聽/{i}_*單獨疊層.m4a')
        x = read(g[0])
        bar = 240 / meta(i)['bpm'] * SR
        x = x[int(1 * bar):int(31 * bar)].copy()
        k = SR // 2
        x[:k] *= np.linspace(0, 1, k)[:, None]
        x[-k:] *= np.linspace(1, 0, k)[:, None]
        out += [x, np.zeros((SR // 2, 2), np.float32)]
    m4a(f'{HERE}/試聽/第{no}批_串接_{"-".join(ids)}.m4a', np.concatenate(out), 128)


def table():
    ms = [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(HERE + '/data/F*.json'))]
    L = ['# F 組完成表：特殊首領的污染、天候與異變', '',
         '**未經人耳試聽。** 以下只代表量測結果。48 kHz／24-bit WAV 另以壓縮包交付，不在版控內；可用 `python build.py <ID>` 重建。', '',
         '| ID | 曲名／首領 | 疊在 | 拍速・拍號 | 調性 | 循環長度（16 小節） | 循環起訖 sample | 接口（2 小節）sample | 100% 響度 | 單聲道損失 | 疊合檢查 |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for m in ms:
        o = m.get('overlay')
        q = m['qa']
        L.append(f"| {m['id']} | {m['title']}／{m['place']} | {m['base']} | {m['bpm']}・4/4 | {m['key']} | {m['loop_seconds']:.3f} 秒 | 0 → {m['loop_end']} | {m['interface_samples']} | {q['響度_空氣_異物_合計_LUFS']['100%'][2]} LUFS | {q['單聲道損失_dB']['mix']} dB | " +
                 (f"主題帶平均高出 {o['主題高出F_dB'][0]} dB，疊合峰值 {o['峰值_dBFS']} dBFS |" if o else '待與 B 成品對齊 |'))
    L += ['', '## 觸發與回復（全組共用）', '',
          '- 四條循環軌（空氣稀薄／濃重、異物稀薄／濃重）從首領 BGM 循環第 1 小節起同步播放，增益為 0。B 的循環是 32 小節，本組走兩輪；B 每次回到循環頭時把本組重新對齊一次（長度捨入差最多 1 sample）。',
          '- 只由關卡狀態（場地異變已確認、低血量、天候改變）推動兩個獨立控制 `air`、`con`，各 0–100%。程式每次改變目標值，請用 2 小節走到；不可拿出招事件觸發。',
          '- 稀薄軌增益 = smoothstep(c ÷ 30%)；濃重軌增益 = ((c − 30%) ÷ 70%)^0.8。試聽檔即按此曲線走 0 → 30 → 80 → 100 → 30 → 0。',
          '- 進場與退場：在兩小節格線上（少數曲目格線較寬，見各首「進出點」）播 `enter_cue`／`exit_cue`，同時用 2 小節把控制值拉到位。不能做參數混音的引擎，改用 `enter_baked80`、`exit_baked80`，波形直接接循環首尾。',
          '- 讓頻：每首的 `data/<ID>.json` 內 `duck` 是 B 分軌在控制值 100% 時的 EQ 減量，依控制值線性套用。',
          '- 立即停止（轉階、暫停、戰歿、重試、換場）：四軌與 cue 一起在 250 ms 內淡出、停止並清掉播放位置，再把兩個控制歸零。所有檔案都沒有依賴下一場的尾音。暫停可保留位置，其他情況必須重置。',
          '- 手機試聽為 AAC；循環點一律以 WAV 的 sample 為準。', '', '## 各首退場規則、檔案與檢查', '']
    for m in ms:
        q = m['qa']
        L += [f"### {m['id']} {m['title']}", '', f"- 進出點：{m.get('entry_grid', '每 2 小節的格線')}", f"- 回復：{m['exit_rule']}", '- 讓頻：' + '；'.join(f"{'空氣' if k == 'air' else '異物'} " + '、'.join(f"{d['b_stem']} {d['hz']} Hz {d['db_at_100']} dB" for d in v) for k, v in m['duck'].items()),
              f"- 接縫（連播三次，接點差分÷其他小節線最大值）：" + '、'.join(f'{k} {v[0]}' for k, v in q['接縫_差分比與跳差比'].items()) + '。全部低於 1.3。' if all(v[0] < 1.3 for v in q['接縫_差分比與跳差比'].values()) else f"- 接縫：{q['接縫_差分比與跳差比']}（有項目超過 1.3，請先聽）",
              f"- 和聲：{q['半音撞和聲']['音數']} 個音逐一對照 {m['base']} 各循環位置的根音與音階，未放行的衝突 {len(q['半音撞和聲']['衝突'])} 個。",
              '- 輸出：' + '、'.join(f'`{k}`' for k in m['files']), '']
    L += ['## 來源與授權', '', '全部由本目錄程式合成，沒有取樣、沒有外部素材、沒有使用付費服務。音色庫基底取自同一委託 B 組的 `Music/B/engine/synth.py`。', '',
          '## 未驗項', '', '- 未經人耳試聽：音色好不好聽、污染感是否清楚、會不會搶主題，都還沒有人確認。', '- 沒有在遊戲引擎、實體手機喇叭上測過。',
          '- B 的分軌以其分支上的 OGG 驗證；B 若再改和聲，要重跑 `build.py` 與 `overlay.py`。', '- 疊合檢查量的是 B 二階第 17–20 小節、控制值 100% 的情形；一階只查過和聲。']
    open(f'{HERE}/完成表.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a:
        with ThreadPoolExecutor(4) as ex:
            f = ex.submit(chain, a[0], a[1:])
            for p, mb in ex.map(zipit, a[1:]):
                print(f'{p} {mb:.1f} MB')
            f.result()
    table()
