#!/usr/bin/env python3
"""python3 demo.py pump works …｜batch1 …　用已輸出的分軌 WAV 依事件時間軸做 45 秒試聽，或做每批串接試音。"""
import sys, os, json; R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R, R + '/engine', R + '/score']
from concurrent.futures import ProcessPoolExecutor
from core import *; from events import *; from build import aac

def demo(loc):
    a, b, off, ev = DEMO[loc]; ms = {i: json.load(open(f'{R}/meta/{i}.json')) for i in (a, b)}; bar = ms[a]['bar_samples']; L = ms[a]['length_samples']
    N = 45 * SR; t = np.arange(N) / bar; pos = (off * bar + np.arange(N)) % L; out = np.zeros((N, 2)); duck = np.ones(N)
    lin = loc == 'works'                                       # 同一演奏的隔牆／開放版本彼此相關，用線性交叉
    for i in (a, b):
        for st in ms[i]['stems']:
            g = np.zeros(N); cur = 0.
            for at, trk, s, f, _ in ev:
                if trk is None: continue
                to = float(trk == i and st in ms[i]['states'][s]['stems'])
                if to != cur: g = np.where(t >= at, cur + (to - cur) * np.clip((t - at) / f, 0, 1), g); cur = to
            if g.max() == 0: continue
            if not lin: g = np.sin(np.pi / 2 * g)
            if st in DUCK[i]:
                d = np.ones(N); c = 1.
                for at, trk, s, f, _ in ev:
                    if trk is None: to = db(-12) if s else 1.; d = np.where(t >= at, c + (to - c) * np.clip((t - at) / f, 0, 1), d); c = to
                g = g * d
            x = read_wav(f'{R}/out/{i}/stems/{i}_{st}.wav'); out += x[pos] * g[:, None]
    end = 45. * SR / bar; out *= np.cos(np.pi / 2 * np.clip((t - (end - 1.25)) / 1.25, 0, 1))[:, None]    # 隨時可撤：最後 1.25 小節淡出
    w = f'{R}/out/demo_{loc}_45s.wav'; write_wav(w, out); aac(w, f'{R}/preview/demo_{loc}_45s.m4a')
    return f'{loc} 45s lufs {lufs(out):.1f} peak {20 * np.log10(np.abs(out).max()):.1f}'

START = dict(D01=9, D02=1, D03=1, D04=1, D05=1, D06=5, D07=1, D08=1, D09=1, D10=17, D11=1, D12=9)
def batch(n):
    seg = []; F = int(1.5 * SR); tc = []; T = 0
    for i in BATCH[n]:
        m = json.load(open(f'{R}/meta/{i}.json')); mst = [(s, d['master']) for s, d in m['states'].items() if 'master' in d]
        for s, f in mst:
            nb = 8 if len(mst) == 1 else 6; x = read_wav(f'{R}/out/{i}/{f}'); k = (START[i] - 1) * m['bar_samples']; x = np.tile(x, (2, 1))[k:k + nb * m['bar_samples'] + F]
            e = np.ones(len(x)); e[:F // 4] = np.linspace(0, 1, F // 4); e[-F:] = np.cos(np.pi / 2 * np.linspace(0, 1, F)); seg.append(x * e[:, None]); tc.append((round(T / SR, 1), i, s)); T += len(x) - F // 2
    out = np.zeros((T + F, 2)); p = 0
    for x in seg: out[p:p + len(x)] += x; p += len(x) - F // 2
    w = f'{R}/out/batch{n}_medley.wav'; write_wav(w, out); aac(w, f'{R}/preview/batch{n}_medley.m4a'); json.dump(tc, open(f'{R}/meta/batch{n}_medley.json', 'w'))
    return f'batch{n} {len(out) / SR:.1f}s {tc}'

def run(a): return batch(int(a[5:])) if a.startswith('batch') else demo(a)
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(run, sys.argv[1:]): print(r, flush=True)
