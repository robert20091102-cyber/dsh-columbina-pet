#!/usr/bin/env python3
"""讀回 masters 的 WAV 做量測，結果寫進 data/<ID>.json 的 qa。 python engine/qa.py J01 [--plot 資料夾]"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.amb import SR, lufs, short      # noqa: E402


def rd(p):
    b = open(p, 'rb').read()
    i = b.index(b'data', 36)
    n = int.from_bytes(b[i + 4:i + 8], 'little')
    u = np.frombuffer(b, 'u1', n, i + 8).reshape(-1, 3)
    q = np.zeros((len(u), 4), 'u1')
    q[:, 1:] = u
    return (q.view('<i4').reshape(-1, 2) / 2 ** 31).astype(np.float64)


db = lambda x: float(20 * np.log10(max(x, 1e-12)))


def seam(x):
    """連播三次：兩個接點附近的二階差分和 50 ms 能量，跟檔內 2000 個隨機位置相比的百分位"""
    y = np.concatenate([x, x, x])
    N = len(x)
    r = np.random.default_rng(1).integers(SR, N - SR, 2000)
    D = np.abs(np.diff(x, 2, axis=0)).max(1).max()
    def d2(i): return np.abs(np.diff(y[i - 240:i + 240], 2, axis=0)).max()
    def st(i): return abs(db(np.sqrt((y[i:i + 2400] ** 2).mean())) - db(np.sqrt((y[i - 2400:i] ** 2).mean())))
    A, B = np.array([d2(i) for i in r]), np.array([st(i) for i in r])
    j = [N, 2 * N]
    return round(float(max((A < d2(i)).mean() for i in j) * 100), 1), round(float(max((B < st(i)).mean() for i in j) * 100), 1), round(float(max(d2(i) for i in j) / D), 2)


def tonal(x):
    """500 Hz 以上持續純音的突出量 (相對鄰近 1/3 倍頻中位數)：大於 12 dB 視為會被聽成固定音高"""
    n = 32768
    w = np.hanning(n)[:, None]
    P = np.median([np.abs(np.fft.rfft(x[i:i + n] * w, axis=0)).sum(1) ** 2 for i in range(0, len(x) - n, n)], 0)
    f = np.fft.rfftfreq(n, 1 / SR)
    best = (0, 0)
    for k in np.flatnonzero((f > 500) & (f < 8000)):
        if P[k] >= P[k - 3:k + 4].max():
            m = 10 * np.log10(P[k] / np.median(P[int(k * .89):int(k * 1.12)]))
            if m > best[0]:
                best = (float(m), float(f[k]))
    return round(best[0], 1), round(best[1])


def audible(e, rest):
    """分軌相對其餘分軌的最佳 1/3 倍頻帶訊噪比 (80 Hz–8 kHz，只看分軌自己夠強的頻帶)：回傳 (時間中位數, 第 98 百分位) dB"""
    n, h = 4096, 4096
    w = np.hanning(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    fc = 80 * 2 ** (np.arange(21) / 3)
    B = np.stack([(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6)) for c in fc]).astype(float)
    B /= B.sum(1, keepdims=True)
    def bands(x):
        k = np.arange(0, len(x) - n, h)
        P = 0
        for c in range(2):
            P = P + np.abs(np.fft.rfft(x[k[:, None] + np.arange(n), c] * w, axis=1)) ** 2
        return P @ B.T
    E, R = bands(e), np.median(bands(rest), 0)
    own = E.mean(0) * fc > (R * fc).max() * 1e-4          # 比整體最強頻帶低 40 dB 以上的不算聽得到
    s = 10 * np.log10((E + 1e-14) / (R + 1e-14))[:, own].max(1) if own.any() else np.full(len(E), -99.)
    return round(float(np.median(s)), 1), round(float(np.percentile(s, 98)), 1)


def check(i, plot=None):
    p = f'{ROOT}/data/{i}.json'
    m = json.load(open(p, encoding='utf-8'))
    d = f'{ROOT}/masters/{m["folder"]}'
    N, bad, q = m['loop_end_exclusive'], [], {}
    M = {f: rd(f'{d}/{f}') for f in m['files']}
    S = {f: rd(f'{d}/{f}') for s in m['stems'].values() for f in s['files']}
    for f, x in {**M, **S}.items():
        if len(x) != N:
            bad.append(f'{f} 長度 {len(x)}')
    def total(k, off=(), on=()):
        return sum(S[s['files'][min(k, len(s['files']) - 1)]] * 10 ** (s['gain_db'][k] / 20) for n, s in m['stems'].items() if (s['default_on'] or n in on) and n not in off)
    res = {}
    for k, f in enumerate(m['files'][:4]):
        res[f] = total(k) - M[f]
    for s in m['states']:
        res[s['file']] = total(0, s['off'], s['on']) - M[s['file']]
    q['分軌相加殘差_dBFS'] = round(max(db(np.abs(r).max()) for r in res.values()), 1)
    if q['分軌相加殘差_dBFS'] > -110:
        bad.append('分軌相加不符')
    q['接縫'] = {}
    for f, x in M.items():
        a, b, c = seam(x)
        q['接縫'][f] = dict(差分百分位=a, 能量落差百分位=b, 差分比檔內最大=c)
        if c > 1:
            bad.append(f'{f} 接縫 {a} {b} {c}')
    for f, x in S.items():
        if np.abs(x).max() > 0:
            a, b, c = seam(x)
            if c > 1:
                bad.append(f'{f} 分軌接縫 {c}')
    x = M[m['files'][0]]
    q['響度_LUFS'] = {f: round(lufs(y), 1) for f, y in M.items()}
    q['短時響度起伏_LU'] = {f: round(float(np.ptp(np.percentile(short(y), [5, 95]))), 1) for f, y in M.items()}
    q['峰值_dBFS'] = {f: round(db(np.abs(y).max()), 1) for f, y in M.items()}
    mono = np.repeat(x.mean(1, keepdims=True), 2, 1)
    q['單聲道損失_dB'] = round(lufs(mono) - lufs(x), 1)
    b = {n: lufs(x, r) for n, r in dict(低_20_200=(20, 200), 中_200_1k=(200, 1000), 中高_1k_4k=(1000, 4000), 高_4k_20k=(4000, 20000), 手機可播_250_8k=(250, 8000), 錶針_2k_8k=(2000, 8000)).items()}
    q['頻帶響度_LUFS'] = {k: round(v, 1) for k, v in b.items()}
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    w = (f > 500) & (f < 4000)
    q['左右相關_500_4k'] = round(float((X[w, 0] * X[w, 1].conj()).real.sum() / np.sqrt((abs(X[w, 0]) ** 2).sum() * (abs(X[w, 1]) ** 2).sum())), 2)
    q['500Hz以上最突出純音_dB_Hz'] = tonal(x)
    q['分軌響度_LUFS'] = {k: v['lufs'] for k, v in m['stems'].items()}
    q['辨識度_中位與98百分位_dB'] = {}
    for n, s in m['stems'].items():
        e = S[s['files'][0]]
        if s['default_on']:
            q['辨識度_中位與98百分位_dB'][n] = audible(e, x - e)
        else:
            z = next(t for t in m['states'] if n in t['on'])
            q['辨識度_中位與98百分位_dB'][n] = audible(e, M[z['file']] - e)
    q['問題'] = bad
    m['qa'] = q
    json.dump(m, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if plot:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        it = [(m['files'][0], x)] + [(n, S[s['files'][0]]) for n, s in m['stems'].items()]
        fig, ax = plt.subplots(len(it), 1, figsize=(15, 2.3 * len(it)))
        for A, (n, y) in zip(ax, it):
            A.specgram(y.mean(1) + 1e-9 * np.random.randn(N), NFFT=4096, Fs=SR, noverlap=2048, vmin=-120, vmax=-55, cmap='magma')
            A.set_yscale('symlog', linthresh=300)
            A.set_ylim(30, 12000)
            A.set_ylabel(n, fontsize=8)
        fig.tight_layout()
        fig.savefig(f'{plot}/{i}.png', dpi=65)
    return i, q


if __name__ == '__main__':
    a = sys.argv[1:]
    pl = None
    if '--plot' in a:
        k = a.index('--plot')
        pl = a[k + 1]
        a = a[:k] + a[k + 2:]
    with ProcessPoolExecutor(3) as ex:
        for i, q in ex.map(check, a, [pl] * len(a)):
            v = lambda k: list(q[k].values())
            print(f"{i} 起伏{v('短時響度起伏_LU')} 峰{max(v('峰值_dBFS'))} 單聲道{q['單聲道損失_dB']} 相關{q['左右相關_500_4k']} 純音{q['500Hz以上最突出純音_dB_Hz']} 響度{v('響度_LUFS')} 殘差{q['分軌相加殘差_dBFS']}")
            print('  ', q['頻帶響度_LUFS'], '\n  ', q['辨識度_中位與98百分位_dB'], '\n   問題', q['問題'], flush=True)
