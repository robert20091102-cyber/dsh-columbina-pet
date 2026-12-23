#!/usr/bin/env python3
"""從編碼後的成品重新解碼驗證：長度、響度、峰值、接點、六層相加＝五階成品、試聽規格。"""
import json, os, sys, glob, subprocess, numpy as np, soundfile as sf
from multiprocessing import Pool
from engine.core import lufs, true_peak, db, SR
from build import OUT
from game import seamtest
def typical(x):
    """接點若落在噪音或撥弦起音上，外推本來就不準；改和曲中 2000 個隨機位置比。>0 表示接點比曲中 99% 分位更平順。"""
    m = x.mean(1); P = np.linalg.pinv(np.vander(np.arange(-12, 0), 3))[2]; e = lambda i: abs(m[i] - P @ m[np.arange(i - 12, i)])
    r = np.random.default_rng(0).integers(100, len(m), 2000); return 20 * np.log10(np.percentile([e(i) for i in r], 99) / (e(0) + 1e-9))
def one(t):
    d = f'{OUT}/{t}'; J = json.load(open(d + '/manifest.json')); N = J['loop_samples']; bad = []; seam = -99; L = {k: sf.read(f'{d}/{p}', always_2d=True)[0] for k, p in J['layers'].items()}; worst = -99
    for k, p in {**J['loops']}.items():
        x, r = sf.read(f'{d}/{p}', always_2d=True); tp = true_peak(x)
        if len(x) != N or r != SR: bad.append((k, 'len', len(x), N))
        if tp > -1: bad.append((k, 'TP', round(tp, 2)))
        sm = seamtest(x); seam = max(seam, sm)
        if sm > -20 and typical(x) < 0: bad.append((k, 'seam', sm))
        if abs(lufs(x) - J['measured'][k]['lufs']) > .3: bad.append((k, 'lufs'))
        if k.startswith('stage'):
            y = sum(L[a] * db(g) for a, g in J['stage_layer_gain_db'][k].items() if g is not None); e = 10 * np.log10(((y - x) ** 2).mean() / (x ** 2).mean()); worst = max(worst, e)
    a = glob.glob(d + '/*試聽.mp3')[0]; pcm = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, 'f4').reshape(-1, 2).astype(float)
    if worst > -12: bad.append(('layers', round(worst, 1)))
    s = len(pcm) / SR
    if not 24 <= s <= 40: bad.append(('aud', s))
    if abs(lufs(pcm) + 16.3) > .1: bad.append(('aud lufs', lufs(pcm)))
    if true_peak(pcm) > -1: bad.append(('aud TP', true_peak(pcm)))
    return f'{t}: ' + ('OK' if not bad else f'問題 {bad}') + f'｜試聽 {s:.1f}s {lufs(pcm):.2f} LUFS TP {true_peak(pcm):.1f}｜循環 {N/SR:.2f}s｜接點 {seam:.0f} dB｜六層相加與成品的誤差 {worst:.0f} dB'
if __name__ == '__main__':
    with Pool(4) as p: r = p.map(one, [f'T0{i}' for i in range(1, 9)])
    print('\n'.join(r)); sys.exit(any('問題' in x for x in r))
