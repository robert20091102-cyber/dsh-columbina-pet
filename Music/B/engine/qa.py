#!/usr/bin/env python3
"""交付檢查 (讀回實際輸出的檔案)。  python engine/qa.py B01 [--plot 資料夾]"""
import glob
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import fft as sfft
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.score import SR, STEMS, SECTIONS, blocks, lufs, pitch   # noqa: E402


def dec(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', '2', 'pipe:1'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2)


def db(x):
    return 20 * np.log10(max(x, 1e-9))


def check(tid, plot=None):
    d = glob.glob(f'{ROOT}/out/{tid}_*')[0]
    m = json.load(open(f'{d}/{tid}_loop.json', encoding='utf-8'))
    bad, rows, keep = [], [], {}
    for name, bars, loop in SECTIONS:
        q = m['sections'][name]
        with ThreadPoolExecutor(2) as ex:
            X = list(ex.map(dec, [f'{d}/mix/{q["mix"]}'] + [f'{d}/stems/{q["stems"][k]}' for k in STEMS]))
        mix, st = X[0], X[1:]
        want = round(bars * 4 * 60 / m['bpm'] * SR)
        if any(len(x) != q['file_samples'] for x in X):
            bad.append(f'{name} 長度不一 {[len(x) for x in X]} ≠ {q["file_samples"]}')
        if q['music_samples'] != want or (loop and q['file_samples'] != want):
            bad.append(f'{name} 小節長度不符')
        n = min(map(len, X))
        res = db(np.sqrt(np.mean((mix[:n] - sum(x[:n] for x in st)) ** 2))) - db(np.sqrt(np.mean(mix ** 2)))
        if res > -14:
            bad.append(f'{name} 分軌相加與混音不符 {res:.1f} dB')
        pk = db(np.abs(mix).max())
        if pk > -.5:
            bad.append(f'{name} 峰值 {pk:.1f}')
        L = [lufs(blocks(x)) for x in st]
        for k, l in zip(STEMS, L):
            if l < -50 and name in ('p1', 'trans', 'p2'):
                bad.append(f'{name} {k} 幾乎無聲 {l:.0f}')
        seam = ''
        if loop:       # 接縫：把首尾接起來，跟曲中其他小節線的起音變化量比較
            y = np.concatenate([mix, mix[:4800]])     # 實際播放時的接點
            bar = want / bars
            dd = [np.abs(np.diff(y[int(b * bar) - 480:int(b * bar) + 960], 2, axis=0)).max() for b in range(1, bars + 1)]
            jump = np.abs(mix[0] - mix[-1]).max()
            near = np.abs(np.diff(y[want - 300:want + 300], axis=0)).max()
            seam = f'接縫/其他小節線 {dd[-1] / max(dd[:-1]):.2f} 跳差{db(jump):.0f}dB'
            if dd[-1] > 1.3 * max(dd[:-1]) or (jump >= near * .98 and db(jump) > -45):
                bad.append(f'{name} 循環接縫可能有爆音')
            z = blocks(mix)
            r = -.691 + 10 * np.log10(np.array([z[int(i * len(z) / 8):int((i + 1) * len(z) / 8)].mean() for i in range(8)]))
            if r.max() - r.min() > 7:
                bad.append(f'{name} 循環內響度起伏 {r.max() - r.min():.1f} dB')
            seam += '  每四小節 ' + ' '.join(f'{x:.0f}' for x in r)
        P = np.abs(sfft.rfft(mix[:, 0] + mix[:, 1])) ** 2
        fr = sfft.rfftfreq(len(mix), 1 / SR)
        b = [P[(fr >= a) & (fr < c)].sum() for a, c in ((20, 120), (120, 500), (500, 3000), (3000, 9000), (9000, 20000))]
        b = 10 * np.log10(np.array(b) / sum(b) + 1e-9)
        corr = np.corrcoef(mix[:, 0], mix[:, 1])[0, 1]
        if corr < .2:
            bad.append(f'{name} 單聲道相容性差 {corr:.2f}')
        rows.append(f'  {name:6}{q["seconds"]:7.2f}s {q["lufs"]:6.1f}LUFS 峰{pk:5.1f} 限{q["limit_db"]:5.1f}/{q["limited_pct"]:.1f}%  分軌 ' + ' '.join(f'{x:.0f}' for x in L)
                    + '  頻帶 ' + ' '.join(f'{x:.0f}' for x in b) + f'  相關{corr:.2f} 相加差{res:.0f}  {seam}')
        keep[name] = (mix, st, q)
    out = [f'{tid} {m["title"]} {m["bpm"]}BPM ' + ('通過' if not bad else '需處理：' + '；'.join(bad))] + rows
    if plot:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(2, 5, figsize=(22, 8), gridspec_kw=dict(width_ratios=[1, 5, .8, 5, 1.2], height_ratios=[2.2, 1]))
        for i, (name, _, _) in enumerate(SECTIONS):
            mix, st, q = keep[name]
            x = mix.mean(1)
            ax[0, i].specgram(x + 1e-9, NFFT=4096, Fs=SR, noverlap=1024, vmin=-140, vmax=-50, cmap='magma')
            ax[0, i].set_yscale('symlog', linthresh=100)
            ax[0, i].set_ylim(30, 16000)
            ax[0, i].set_title(name)
            for k, y in zip(STEMS, st):
                z = -.691 + 10 * np.log10(blocks(y) + 1e-9)
                ax[1, i].plot(np.arange(len(z)) / 10, z, label=k, lw=.9)
            ax[1, i].set_ylim(-60, -10)
            for r in (0, 1):
                ax[r, i].axvline(q['music_samples'] / SR, color='c', lw=.6)
        ax[1, 1].legend(ncol=4, fontsize=8)
        fig.tight_layout()
        fig.savefig(f'{plot}/{tid}.png', dpi=62)
    return not bad, '\n'.join(out)


if __name__ == '__main__':
    a = sys.argv[1:]
    plot = a[a.index('--plot') + 1] if '--plot' in a else None
    ok = True
    for t in [x for x in a if x[:1] == 'B' and x[1:].isdigit()]:
        o, s = check(t, plot)
        ok &= o
        print(s, flush=True)
    sys.exit(not ok)
