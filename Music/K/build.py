#!/usr/bin/env python3
"""重建 K 組。 python build.py K01 K02 K03   （合成與混音引擎在 ../F/engine）
輸出：試聽/（AAC）、masters/（48 kHz 24-bit WAV，不進版控）、data/<ID>.json、masters/zip/<ID>_….zip"""
import glob
import importlib
import json
import os
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(v, '1')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'F')]
import numpy as np
SR = 48000
REF = 'origin/claude/hopeful-clarke-67qok5'


def git(*a):
    return subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, check=True, cwd=HERE).stdout


def boss(base, sec):
    """讀 B 組成品混音（只讀 git 物件）。拿不到就回傳 None。"""
    try:
        f = next(x for x in git('ls-tree', '-r', '--full-tree', '--name-only', REF, 'Music/B/out').decode().split('\n') if x.endswith(f'/mix/{base}_{sec}_loop.ogg'))
    except (StopIteration, subprocess.CalledProcessError):
        return None
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], input=git('show', f'{REF}:{f}'), capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def one(tid):
    import route
    from engine import score, layer, qa
    t0 = time.time()
    trk = importlib.import_module(f'tracks.{tid.lower()}')
    a, b, c = trk.BPMS
    trk.BPM = a
    trk.TEMPO = dict(h1=a, w1=a, g1=b, d1=c, b1=a, h2=b, w2=b, g2=c, d2=b, b2=b)
    out = score.render(trk, route.SEC, route.STEMS)
    nh, bad = route.harmony(trk, out)
    route.weld(out, trk.TEMPO, trk.BPM)
    # 固定總增益：以兩條直通路線的整合響度對到 -20 LUFS，峰值留 3 dB
    rt = [route.join(out, [f'{k}{i}' for k in 'hwg'])[0] for i in '12']
    g = min(10 ** ((-20 - score.lufs(score.blocks(np.concatenate(rt)))) / 20), 10 ** (-3 / 20) / max(np.abs(x).max() for x in rt))
    for _, st in out.values():
        for k in st:
            st[k] *= np.float32(g)
    # ---- 檢查 ----
    r, prob = {}, []
    r['和聲'] = dict(音數=nh, 不在允許音內=bad)
    if bad:
        prob.append(f'和聲 {bad[:6]}')
    sm = {}
    for w in ('w1', 'w2'):
        x = sum(out[w][1].values())
        d, j = qa.seam(x, 8)
        sm[w + '→' + w] = [round(float(d), 2), round(float(j), 2)]
        if d > 1.3 and j > 1.5:
            prob.append(f'{w} 接縫 {d:.2f}/{j:.2f}')
    for i in '12':                                   # 每種出口的接點：接點差分對照全段 99.9 百分位
        for x in 'gdb':
            y, mk, _ = route.join(out, [f'h{i}', f'w{i}', f'w{i}', f'{x}{i}'])
            dd = np.abs(np.diff(y, axis=0)).max(1)
            typ = np.percentile(dd, 99.9)
            v = [round(float(dd[m - 2:m + 2].max() / typ), 2) for m in mk[1:]]
            sm[f'h{i}→w→w→{x}{i}'] = v
            if max(v) > 1.5:
                prob.append(f'{x}{i} 接點 {v}')
    r['接點跳差比'] = sm
    r['長度誤差_samples'] = {n: round(s.mus - s.bars * 240 / trk.TEMPO[n] * SR, 2) for n, (s, _) in out.items()}
    full = np.concatenate([route.join(out, [f'{k}{i}' for k in 'hwg'])[0] for i in '12'])
    r['直通路線_LUFS'] = round(score.lufs(score.blocks(full)), 1)
    r['峰值_dBFS'] = round(max(layer.db(np.abs(sum(st.values())).max()) for _, st in out.values()), 1)
    r['單聲道損失_dB'] = round(qa.mono_loss(full), 1)
    r['封閉返回_檔尾_dBFS'] = [round(layer.db(np.sqrt((sum(out[x][1].values())[-4800:] ** 2).mean())), 0) for x in ('b1', 'b2')]
    if r['單聲道損失_dB'] < -4.5 or r['峰值_dBFS'] > -1:
        prob.append('單聲道或峰值')
    r['問題'] = prob
    # ---- 輸出 ----
    d = f'{HERE}/masters/{trk.DIR}'
    for x in (d, f'{HERE}/試聽', f'{HERE}/data', f'{HERE}/masters/zip'):
        os.makedirs(x, exist_ok=True)
    files = {}
    for n, (s, st) in out.items():
        for k in route.STEMS + ('mix',):
            y = sum(st.values()) if k == 'mix' else st[k]
            if k != 'mix' and np.abs(y).max() < 1e-5:
                continue
            fn = f'{tid}_{n}_{route.SEC_ZH[n[0]]}_{k}.wav'
            layer.wav(f'{d}/{fn}', y)
            files[fn] = dict(bpm=trk.TEMPO[n], bars=s.bars, music_samples=s.mus, file_samples=s.N, **(dict(loop_start=0, loop_end=s.N) if s.loop else {}))
    meta = dict(id=tid, title=trk.TITLE, stops=trk.STOPS, bpm=trk.BPMS, keys=trk.KEYS, meter='4/4', sample_rate=SR, extra=trk.EXTRA_ZH, note=trk.NOTE, stems=route.ZH, sections=files, qa=r)
    json.dump(meta, open(f'{HERE}/data/{tid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)
    mb = []
    for i in '12':
        zp = f'{HERE}/masters/zip/{tid}_接道{i}_WAV母帶與分軌.zip'
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            for f in sorted(files):
                if f.split('_')[1][1] == i:
                    z.write(f'{d}/{f}', f'{trk.DIR}/{f}')
            z.write(f'{HERE}/data/{tid}.json', f'{trk.DIR}/{tid}.json')
        mb.append(round(os.path.getsize(zp) / 1e6))
    # 試聽一：接首領曲的直通路線（前後各接 4 小節 B）；試聽二：其餘出口
    def fade(x, i=0, o=0):
        x = x.copy()
        if i:
            x[:i] *= np.linspace(0, 1, i)[:, None]
        if o:
            x[-o:] *= np.linspace(1, 0, o)[:, None]
        return x
    seq, pos, segs = [], 0, []
    def put(x, adv):
        nonlocal pos
        segs.append((pos, x))
        pos += adv
    ends = [boss(v, 'p1') for v in trk.BASES]
    bar = [240 / v * SR for v in trk.BPMS]
    if ends[0] is not None:
        n = int(4 * bar[0])
        put(fade(ends[0][-n:] * .8, SR // 2, 480), n)
    for i in (1, 2):
        for x in 'hwg':
            s, st = out[f'{x}{i}']
            put(sum(st.values()), s.mus)
        if ends[i] is not None:
            n = int(4 * bar[i])
            put(fade(ends[i][:n] * .8, 0, SR if i == 2 else SR // 4), n)
    y = np.zeros((pos + 4 * SR, 2), np.float32)
    for o, x in segs:
        m = min(len(x), len(y) - o)
        y[o:o + m] += x[:m]
    y *= min(1, .89 / np.abs(y).max())
    layer.m4a(f'{HERE}/試聽/{trk.DIR}_直通路線.m4a', y)
    z = []
    for i, x in (('1', 'g8'), ('1', 'd'), ('1', 'b'), ('2', 'd'), ('2', 'b')):   # g8＝略過等待的 8 小節直通
        names = [f'h{i}', f'g{i}'] if x == 'g8' else [f'h{i}', f'w{i}', f'{x}{i}']
        q, mk, end = route.join(out, names)
        z += [q[:end + 5 * SR], np.zeros((SR // 2, 2), np.float32)]
    y = np.concatenate(z)
    layer.m4a(f'{HERE}/試聽/{trk.DIR}_其他出口.m4a', y * min(1, .89 / np.abs(y).max()))
    return tid, time.time() - t0, r, mb, [e is not None for e in ends]


if __name__ == '__main__':
    ids = [a.upper() for a in sys.argv[1:]] or [f'K0{i}' for i in range(1, 6)]
    with ProcessPoolExecutor(3) as ex:
        for f in as_completed([ex.submit(one, i) for i in ids]):
            t, dt, r, mb, e = f.result()
            print(f'== {t} {dt:.0f}s zip {mb}MB 首領曲 {e}'), print(json.dumps(r, ensure_ascii=False, default=float), flush=True)
