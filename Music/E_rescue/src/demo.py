"""用小型狀態機模擬遊戲觸發，把 E 層疊到示範宿主上。事件拍點刻意不落在小節線，
以證明進出、切快照、跳過都不必等讀字或等小節。"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf
import engine as e, render as R
from score import CUES

SR = R.SR; OUT = os.environ.get('OUT', os.path.join(e.ROOT, 'out'))
H = dict(low=0, rhythm=0, pad=0)
# (拍, 動作, 參數…)
S_ = {
    'E01': (10, None, [(0, 'loop', 'E01_LOOP', 'A'), (9.3, 'shot', 'E01_T1', 'mix'), (9.6, 'snap', 'E01_LOOP', 'B', 700), (18.7, 'shot', 'E01_T2', 'mix'), (19.2, 'snap', 'E01_LOOP', 'C', 900), (38, 'stop', 'E01_LOOP', 700)]),
    'E02': (18, H, [(6.4, 'loop', 'E02_LOOP', 'A'), (26.3, 'snap', 'E02_LOOP', 'B', 250), (50, 'shot', 'E02_OUT', 'mix'), (50, 'stop', 'E02_LOOP', 120)]),
    'E03': (16, H, [(7.3, 'loop', 'E03_LOOP', 'A'), (24.6, 'snap', 'E03_LOOP', 'B', 200), (40.2, 'snap', 'E03_LOOP', 'A', 250), (50.5, 'stop', 'E03_LOOP', 600)]),
    'E04': (16, H, [(6.7, 'shot', 'E04_IN', 'mix'), (7.2, 'loop', 'E04_LOOP', 'A'), (24.4, 'snap', 'E04_LOOP', 'B', 300), (42.6, 'shot', 'E04_OUT', 'mix'), (42.6, 'stop', 'E04_LOOP', 500)]),
    'E05': (12, H, [(8.35, 'shot', 'E05_BREAK', 'mix'), (8.35, 'duck', 'low', .9), (24.6, 'shot', 'E05_COUNTER', 'mix'), (24.6, 'shot', 'E05_BREAK', 'mix'), (24.6, 'duck', 'low', .9)]),
    'E06': (20, H, [(0, 'host', dict(low=-8, rhythm=-10, pad=-8), 10), (0, 'loop', 'E06_LOOP', 'FULL'), (18.4, 'snap', 'E06_LOOP', 'DOWN_{m}', 120), (38.2, 'snap', 'E06_LOOP', '{near}', 300), (52, 'snap', 'E06_LOOP', 'FULL', 250), (72, 'stop', 'E06_LOOP', 500)]),
    'E07': (18, H, [(0, 'host', dict(low=-10, rhythm=-12, pad=-60), 10), (5.6, 'loop', 'E07_LOOP', 'mix'), (38.3, 'stop', 'E07_LOOP', 300), (38.3, 'shot', '{x7}', 'mix'), (46, 'host', dict(low=0, rhythm=0, pad=0), 900)]),
    'E08': (18, H, [(6.3, 'loop', 'E08_LOOP', 'A'), (6.3, 'host', dict(low=-6, rhythm=-6, pad=-60), 300), (18.5, 'snap', 'E08_LOOP', 'B', 250), (50.4, 'shot', 'E08_OUT', 'mix'), (50.4, 'stop', 'E08_LOOP', 350)]),
    'E09': (16, H, [(0, 'loop', 'E08_LOOP', 'B'), (12.6, 'cut', 15), (12.6, 'shot', 'E09_CUT', 'mix'), (17, 'shot', 'E09_EP', 'mix'), (25, 'loop0', 'E09_HOLD', 'B'), (60, 'stop', 'E09_HOLD', 200)]),
    'E10': (15, H, [(8.5, 'host', dict(low=-60, rhythm=-60, pad=-60), 600), (10, 'shot', 'E10_END', '{x10}'), (18, 'loop0', 'E10_REST', '{x10}'), (54, 'stop', 'E10_REST', 500)]),
    'E11': (12, H, [(13.4, 'cut', 60), (13.4, 'shot', 'E11_STOP', 'mix'), (28, 'host', dict(low=-3, rhythm=-3, pad=0), 400), (36.3, 'cut', 60), (36.3, 'shot', 'E11_STOP', 'mix'), (39.1, 'cutshots', 60), (39.1, 'host', dict(low=0, rhythm=0, pad=0), 60)]),
}
S12 = [('E02_LOOP', 'B', 'S1'), ('E07_LOOP', 'mix', 'S2'), ('E07_LOOP', 'mix', 'S3'), (None, None, 'S4')]
VAR = {84: dict(m=1, near='NEAR_1', x7='E07_RECOVER', x10='A'), 108: dict(m=2, near='DOWN_2', x7='E07_RELEASE', x10='B'), 144: dict(m=3, near='DOWN_3', x7='E07_RECOVER', x10='A')}


def rd(cid, bpm, kind, name):
    tag = 'free' if CUES[cid]['secs'] else str(bpm)
    return sf.read(os.path.join(OUT, 'wav', tag, cid, f'{cid}_{tag}_{kind}_{name}.wav'), always_2d=True)[0]


def snapof(cid, k):
    return next(v for n, v in CUES[cid]['mixes'].items() if R.code(n) == k)


def ramp(g, i, v, ms):
    k = max(int(ms * SR / 1000), 1); j = min(i + k, len(g)); g[i:j] = np.linspace(g[i], v, k)[:j - i]; g[j:] = v


def simulate(bars, bpm, ev, host, var=None, keep=False):
    spb = 60 / bpm; n = int((bars * 4 * spb + 1.5) * SR); hs = {}; hg = {}; L = {}; shots = []
    fx = lambda s: s.format(**(var or {})) if isinstance(s, str) else s
    if host is not None:
        for k in H: hs[k] = np.resize(rd('HOST_DEMO', bpm, 'stem', k), (n, 2)); hg[k] = np.full(n, 10 ** (host[k] / 20))
    end = int(bars * 4 * spb * SR)
    for q in ev:
        i = int(q[0] * spb * SR); a = q[1]; p = [fx(z) for z in q[2:]]
        if a in ('loop', 'loop0'):
            c = CUES[p[0]]; sn = snapof(*p[:2]); anchor = i if a == 'loop0' else int((q[0] // 4) * 4 * spb * SR); st = {}
            for k in c['stems']:
                w = rd(p[0], bpm, 'stem', k); idx = (np.arange(i, n) - anchor) % len(w); y = np.zeros((n, 2)); y[i:] = w[idx]; g = np.zeros(n); ramp(g, i, R.db(sn.get(k, -60)), c['meta'].get('fadein', .05) * 1000); st[k] = (y, g)
            L[p[0]] = st
        elif a == 'snap':
            sn = snapof(p[0], p[1]); [ramp(g, i, R.db(sn.get(k, -60)), p[2]) for k, (y, g) in L[p[0]].items()]
        elif a == 'stop': [ramp(g, i, 0, p[1]) for y, g in L[p[0]].values()]
        elif a == 'shot':
            w = rd(p[0], bpm, 'mix', p[1]); y = np.zeros((n, 2)); m = min(len(w), n - i); y[i:i + m] = w[:m]; shots.append((y, np.ones(n), i))
        elif a == 'host': [ramp(hg[k], i, R.db(v), p[1]) for k, v in p[0].items()]
        elif a == 'duck': g = hg[p[0]]; v0 = g[i]; ramp(g, i, 0, 25); ramp(g, i + int(p[1] * spb * SR), v0, 180)
        elif a == 'cut':
            for st in L.values(): [ramp(g, i, 0, p[0]) for y, g in st.values()]
            [ramp(g, i, 0, p[0]) for g in hg.values()]
        elif a == 'cutshots': [ramp(g, i, 0, p[0]) for y, g, j in shots if j < i]
    x = sum((hs[k] * hg[k][:, None] for k in hs), np.zeros((n, 2)))
    for st in L.values(): x = x + sum(y * g[:, None] for y, g in st.values())
    for y, g, _ in shots: x = x + y * g[:, None]
    k = int(1.4 * SR); x[-k:] *= e.fade(k, False)[:, None]
    return x


def norm(x, target=-17.):
    g = target - R.lufs(x); pk = 20 * np.log10(np.abs(x).max() + 1e-9); return x * 10 ** (min(g, -1.8 - pk) / 20)


def demo(a):
    g, bpm = a; spb = 60 / bpm
    if g == 'E12':
        parts = []
        for cid, mx, s in S12:
            bars = 2.65; m = int(bars * 4 * spb * SR)
            pre = simulate(4, bpm, [(0, 'loop', cid, mx), (0, 'host', dict(low=-6, rhythm=-6, pad=-10), 10)], H)[:m].copy() if cid else simulate(3, bpm, [(0, 'shot', 'E09_CUT', 'mix')], None)[:int(1.9 * SR)]
            if cid: pre[-384:] *= e.fade(384, False)[:, None]
            parts += [pre, rd('E12_CODA', bpm, 'mix', s), np.zeros((SR // 4, 2))]
        x = np.concatenate(parts)
    else:
        bars, host, ev = S_[g]; x = simulate(bars, bpm, ev, host, VAR[bpm])
        if g == 'E10':
            y = simulate(bars - 6, bpm, [v for v in ev if v[1] != 'stop'][:3] + [(18, 'loop0', 'E10_REST', '{x10}')], host, dict(x10='B' if VAR[bpm]['x10'] == 'A' else 'A')); x = np.concatenate([x, y])
    x = norm(x); d = os.path.join(OUT, 'demo'); os.makedirs(d, exist_ok=True); f = os.path.join(d, f'{g}_demo_with_host_{bpm}.wav'); sf.write(f, x, SR, subtype='PCM_16'); return f, len(x) / SR


if __name__ == '__main__':
    sel = sys.argv[1:] or list(S_) + ['E12']
    with Pool(4) as P:
        for r in P.imap(demo, [(g, b) for g in sel for b in (84, 108, 144)]): print('%s %.1fs' % (os.path.basename(r[0]), r[1]))
