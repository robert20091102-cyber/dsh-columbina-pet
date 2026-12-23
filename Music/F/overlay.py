#!/usr/bin/env python3
"""把 F 疊在 B 組成品上。 python overlay.py F01 ...  [--ref origin/claude/hopeful-clarke-67qok5]
從 git 物件讀 B 的二階四分軌（不落地、不改 B 的檔案），照 DUCK 讓頻，輸出 試聽/<曲>_疊在B版.m4a，並量疊合後的關係。
一輪 32 小節：2–4（只能走四小節格線的曲子為 4–6）進場、到 9 為 30%、10–14 升 80%、14–20 升到 100%、20–26 還原、28–30 退場、最後兩小節只剩 B。"""
import importlib
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import fft as sfft
from scipy.signal import welch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import layer, score
from engine.synth import SR
B = ('field', 'pulse', 'theme', 'threat')
PTS = lambda e: [(0, 0), (e, 0), (e + 2, .3), (9, .3), (11, .8), (14, .8), (16, 1), (20, 1), (25, .3), (28, .3), (30, 0), (32, 0)]


def git(*a):
    return subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, check=True, cwd=HERE).stdout


def load(ref, base, sec='p2'):
    fs = [f for f in git('ls-tree', '-r', '--full-tree', '--name-only', ref, 'Music/B/out').decode().split('\n') if f'{base}_{sec}_loop_' in f and '/stems/' in f]
    r = {}
    for k in B:
        f = next(x for x in fs if x.endswith(f'_{k}.ogg'))
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], input=git('show', f'{ref}:{f}'), capture_output=True, check=True).stdout
        r[k] = np.frombuffer(raw, np.float32).reshape(-1, 2)
    return r


def eqd(x, bands):
    L = sfft.next_fast_len(len(x) + SR, real=True)
    X = sfft.rfft(x, L, axis=0)
    return sfft.irfft(X * score.curve(sfft.rfftfreq(L, 1 / SR), tuple(('pk', f, g, o) for f, g, o in bands))[:, None], L, axis=0)[:len(x)].astype(np.float32)


def one(tid, ref):
    trk = importlib.import_module(f'tracks.{tid.lower()}')
    z = np.load(f'{HERE}/masters/{tid}.npz')
    out = {s: (None, {k: z[f'{s}_{k}'] for k in layer.STEMS}) for s in ('loop', 'enter', 'exit')}
    b = load(ref, trk.BASE)
    n = len(b['field'])
    e = getattr(trk, 'GRID', 2)
    pts = PTS(e)
    f = layer.timeline(trk, out, 32, pts, pts, [(e, 'enter', 'air'), (e, 'enter', 'con'), (28, 'exit', 'air'), (28, 'exit', 'con')], tail=0)[:n]
    f = np.pad(f, ((0, max(0, n - len(f))), (0, 0)))
    t = np.arange(n) / (240 / trk.BPM * SR)
    w = np.interp(t, *zip(*pts)).astype(np.float32)[:, None]
    bg = np.zeros((n, 2), np.float32)
    dry = sum(b.values())
    for k in B:
        bands = [d[1:] for v in trk.DUCK.values() for d in v if d[0] == k]
        bg += b[k] if not bands else b[k] * (1 - w) + eqd(b[k], bands) * w
    y = bg + f
    pk = np.abs(y).max()
    layer.m4a(f'{HERE}/試聽/{trk.DIR}_疊在{trk.BASE}.m4a', y * min(1, .89 / pk), 160)
    bar = int(240 / trk.BPM * SR)
    seg = slice(16 * bar, 20 * bar)
    lu = lambda x: round(score.lufs(score.blocks(x[seg])), 1)
    # 主題可辨度：主題分軌最強的十個 1/3 倍頻帶裡，主題比 F 高多少 dB
    ce = 1000 * 2 ** (np.arange(-10, 9) / 3)
    band = lambda x: np.array([(lambda fq, P: 10 * np.log10(P[(fq > c / 1.122) & (fq < c * 1.122)].sum() + 1e-15))(*welch(x[seg].mean(1), SR, nperseg=16384)) for c in ce])
    th, fb = band(b['theme'] + b['threat']), band(f)
    top = np.argsort(th)[-10:]
    r = dict(B版本=ref, B單獨_LUFS=lu(dry), F_100_LUFS=lu(f), 疊合_LUFS=lu(y), 峰值_dBFS=round(layer.db(pk), 1), 主題高出F_dB=[round(float((th - fb)[top].mean()), 1), round(float((th - fb)[top].min()), 1)],
             長度差_samples=int(n - 2 * len(out['loop'][1]['air_thin'])))
    p = f'{HERE}/data/{tid}.json'
    m = json.load(open(p, encoding='utf-8'))
    m['overlay'] = r
    json.dump(m, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return tid, r


if __name__ == '__main__':
    a = sys.argv[1:]
    ref = a.pop(a.index('--ref') + 1) if '--ref' in a else 'origin/claude/hopeful-clarke-67qok5'
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(one, *zip(*[(i, ref) for i in a if i[0] != '-'])):
            print(*r, flush=True)
