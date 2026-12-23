#!/usr/bin/env python3
"""讀回 masters 的 WAV 量測，寫成 data/<ID>.json。 python engine/qa.py L01 …"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.score import SR, blocks, lufs, pitch     # noqa: E402
from engine.bscore import kcurve                      # noqa: E402
from retry import simulate                            # noqa: E402
SCALE = dict(L01='E F# G A B C# D', L02='D E F# A B G', L03a='D F G A C', L03b='D E F G A B C', L03c='D E F G A Bb C C#', L04='G A Bb C D E F', L05='D E F G A B C', L06='D E F F# G A B C')
SUS = ('bow', 'flag', 'glass', 'xiao', 'bcl', 'brass')


def rd(p):
    b = open(p, 'rb').read()
    i = b.index(b'data', 36)
    n = int.from_bytes(b[i + 4:i + 8], 'little')
    u = np.frombuffer(b, 'u1', n, i + 8).reshape(-1, 3)
    q = np.zeros((len(u), 4), 'u1')
    q[:, 1:] = u
    return (q.view('<i4').reshape(-1, 2) / 2 ** 31).astype(np.float64)


db = lambda x: float(20 * np.log10(max(x, 1e-12)))


def seam(x, bars):
    """連播三次：接點前後的最大二階差分，除以檔內其他小節線的最大值；以及接點前 20 ms 的能量落差是否落在其他小節線的範圍內"""
    N = len(x)
    y = np.concatenate([x, x, x])
    def d2(i): return np.abs(np.diff(y[i - 480:i + 960], 2, axis=0)).max()
    def pre(i): return np.abs(np.diff(y[i - 480:i + 2], 2, axis=0)).max()      # 只看接點本身，排除下一拍的正常起音
    J = [d2(i) / max(d2(int(N + k * N / bars)) for k in range(1, bars)) for i in (N, 2 * N)]
    K = [pre(i) / max(pre(int(N + k * N / bars)) for k in range(1, bars)) for i in (N, 2 * N)]
    return round(float(max(J)), 2), round(float(max(K)), 2)


def tuning(x, notes, spb, N, loop):
    """分軌內較長的音：找最近的頻譜峰，回報音分誤差 (中位數、絕對值第 90 百分位、可測音數)"""
    m = x.mean(1)
    if loop:
        m = np.concatenate([m, m[:SR * 6]])
    c = []
    for ch, b, d, p, v in notes:
        L = d * spb
        if L < .45:
            continue
        i, n = int((b * spb + min(.18, L * .3)) * SR), int(min(L * .6, 1.2) * SR)
        if i < 0 or i + n > len(m):
            continue
        f0 = 440 * 2 ** ((p - 69) / 12)
        M = 1 << 18
        S = np.abs(np.fft.rfft(m[i:i + n] * np.hanning(n), M))
        best = None
        for h in (1, 2):
            a, z = int(f0 * h * 2 ** (-.7 / 12) * M / SR), int(f0 * h * 2 ** (.7 / 12) * M / SR) + 1
            k = a + int(S[a:z].argmax())
            if a < k < z - 1 and (best is None or S[k] > best[0]):
                best = (S[k], 1200 * np.log2(k * SR / M / (f0 * h)))
        if best:
            c.append(best[1])
    return (round(float(np.median(c)), 1), round(float(np.percentile(np.abs(c), 90)), 1), len(c)) if len(c) > 3 else None


def check(i):
    m = json.load(open(f'{ROOT}/masters/{i}.meta.json', encoding='utf-8'))
    d, bad, q = f'{ROOT}/masters/{m["folder"]}', [], {}
    spb = 60 / m['bpm']
    ok = {int(pitch(x + '4')) % 12 for x in SCALE[i].split()}
    import build
    T = build.track(i)
    q['段落'] = {}
    ST = {}
    for name, e in m['sections'].items():
        r = {}
        S = {k: rd(f'{d}/{f}') for k, f in e['stems'].items()}
        ST[name] = S
        want = round(e['bars'] * 4 * spb * SR)
        if e['music_samples'] != want or any(len(x) != e['file_samples'] for x in S.values()) or (e['loop'] and e['file_samples'] != want):
            bad.append(f'{name} 長度')
        r['秒'] = round(e['music_samples'] / SR, 3)
        Xs = {}
        if 'mix' in e:
            Xs[e['mix']] = (rd(f'{d}/{e["mix"]}'), sum(x for k, x in S.items() if k not in m['default_off']))
        for a in m['alternates']:
            if a['section'] == name:
                Xs[a['file']] = (rd(f'{d}/{a["file"]}'), sum(S[k] * 10 ** (g / 20) for k, g in a['gains_db'].items()))
        r['檔案'] = {}
        for f, (x, y) in Xs.items():
            w = dict(LUFS=round(lufs(blocks(x)), 1), 峰值=round(db(np.abs(x).max()), 1), 分軌相加殘差=round(db(np.abs(x - y).max()), 1), 單聲道損失=round(lufs(blocks(np.repeat(x.mean(1, keepdims=True), 2, 1))) - lufs(blocks(x)), 1))
            F = np.fft.rfft(x, axis=0)
            fr = np.fft.rfftfreq(len(x), 1 / SR)
            P = (np.abs(F) ** 2).sum(1) * kcurve(fr) ** 2
            w['手機可播佔比_250以上'] = round(float(P[fr > 250].sum() / P.sum()), 2)
            if e['loop']:
                w['接縫比'], w['接點本身比'] = seam(x, e['bars'])
                if w['接點本身比'] > 1.3 or w['接縫比'] > 1.5:
                    bad.append(f'{f} 接縫 {w["接縫比"]} {w["接點本身比"]}')
            if w['分軌相加殘差'] > -100 or w['峰值'] > -1:
                bad.append(f'{f} 相加或峰值')
            r['檔案'][f] = w
        r['分軌LUFS'] = {k: round(lufs(blocks(x)), 1) for k, x in S.items()}
        N = m['notes'][name]
        r['離調音'] = [f'{int(n[1] // 4) + 1}小節 {n[0]} {n[3]}' for n in N if T.CH[n[0]].drum is None and round(n[3]) % 12 not in ok][:8]
        r['音準_音分'] = {}
        for ch in {n[0] for n in N}:
            c = T.CH[ch]
            if c.drum is None and c.inst in SUS + ('pluck', 'piano', 'modal') and c.gm is not None:
                t = tuning(S[c.stem], [n for n in N if n[0] == ch], spb, e['file_samples'], e['loop'])
                if t:
                    r['音準_音分'][ch] = t
                    if abs(t[0]) > 12:
                        bad.append(f'{name} {ch} 音準 {t}')
        if r['離調音']:
            bad.append(f'{name} 離調 {r["離調音"]}')
        q['段落'][name] = r
    sp = {}
    N = m['notes'][m['ref'][0]]
    if i[:3] == 'L03':
        s = {k: [n for n in N if T.CH[n[0]].stem == k] for k in ('left', 'right')}
        sp['左右分軌響度差_LU'] = round(q['段落']['loop']['分軌LUFS']['left'] - q['段落']['loop']['分軌LUFS']['right'], 2)
        b = {(round(n[1] * 4), n[3]) for n in N if n[0] == 'bass'}
        sp['低音左右對稱'] = all((511 - t, p) in b for t, p in b)
        sp['兩側主句次數'] = [sum(u.startswith(w) for u in sys.modules['tracks.l03'].PLAN) for w in 'AB']
        if not sp['低音左右對稱'] or abs(sp['左右分軌響度差_LU']) > .3:
            bad.append('L03 不對稱')
    if i == 'L04':
        g = {c: {} for c in ('vla', 'clar')}
        for n in N:
            if n[0] in g:
                g[n[0]].setdefault(int(n[1] // 4), []).append(n[3])
        sp['五音句每句音數'], sp['三音句每句音數'] = sorted({len(v) for v in g['vla'].values()}), sorted({len(v) for v in g['clar'].values()})
        if sp['五音句每句音數'] != [5] or sp['三音句每句音數'] != [3]:
            bad.append('句長')
    if i == 'L05':
        shots = {k: rd(f'{d}/{m["sections"][k]["mix"]}') for k in ('tail_a', 'tail_b', 'enter')}
        rng, worst, vol = np.random.default_rng(5), 0, []
        mute = {k: v * (k[:3] == 'mel') for k, v in ST['loop'].items()}                     # 只看旋律與一次性檔案，伴奏本來就不動
        quiet = {k: v * (k != 'enter') for k, v in shots.items()}
        base = max(np.abs(np.diff(v, 2, axis=0)).max() for v in list(mute.values()) + list(quiet.values()))
        for _ in range(12):                                   # 任意時刻連按三次
            t0 = rng.uniform(1, 18)
            P = [t0, t0 + rng.uniform(.05, .4), t0 + rng.uniform(.4, .9)]
            y, log = simulate(ST['loop'], shots, P, 24)
            k = [e for e in log if e[0] == 'oneshot']
            if sum(e[1].startswith('tail') for e in k) > 2 or len([e for e in log if e[0] == 'fade_in']) > 2:
                bad.append('連按疊播')
            z, _ = simulate(mute, quiet, P, 24)
            for e in log:
                j = int(e[2] * SR)
                worst = max(worst, np.abs(np.diff(z[max(0, j - 480):j + int(.12 * SR)], 2, axis=0)).max() / base)
                b = e[2] / spb / 4
                if e[0] == 'fade_in' and abs(b - round(b)) > 1e-6:
                    bad.append('切入不在小節線')
            vol.append(db(np.abs(y).max()))
        sp['連按三次_12組隨機_接點最大差分比'] = round(float(worst), 2)
        sp['模擬峰值_dBFS'] = round(max(vol), 1)
        if worst > 1 or max(vol) > -.3:
            bad.append(f'重試 {worst} {max(vol)}')
    if i == 'L06':
        a, b = [rd(f'{d}/{m["sections"][k]["mix"]}') for k in ('win', 'lose')]
        k = int(14 * 4 * spb * SR) - int(.05 * SR)
        sp['前14小節勝負差_dBFS'] = round(db(np.abs(a[:k] - b[:k]).max()), 1)
        if sp['前14小節勝負差_dBFS'] > -100:
            bad.append('勝負前段不同')
    if any(c.stem in ('drums', 'pulse') for c in T.CH.values()):
        n0 = m['ref'][0]
        x = sum(ST[n0][k] for k in m['ref'][1]).mean(1)
        F = np.fft.rfft(x)
        F[np.fft.rfftfreq(len(x), 1 / SR) < 300] = 0
        y = np.fft.irfft(F, len(x))
        h = 480
        e = np.log(1e-6 + np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)))
        o = np.maximum(np.diff(e, append=e[0]), 0)
        o -= o.mean()
        A = np.fft.irfft(np.abs(np.fft.rfft(o)) ** 2)
        lag = lambda b: A[max(1, int(round(b * spb * 100)) - 1):int(round(b * spb * 100)) + 2].max() / A[0]
        sp['單聲道300Hz以上_一拍自相關'] = round(float(max(lag(1), lag(2))), 2)
    S2 = [n for n in N if T.CH[n[0]].drum is None and T.CH[n[0]].gm is not None and n[2] >= .75]
    cl = {}
    for a in range(len(S2)):
        for b in S2[a + 1:]:
            u = S2[a]
            ov = min(u[1] + u[2], b[1] + b[2]) - max(u[1], b[1])
            if ov >= .75 and u[0] != b[0] and round(abs(u[3] - b[3])) in (1, 13):
                k = f'{int(max(u[1], b[1]) // 4) + 1}小節 {u[0]}{round(u[3])}/{b[0]}{round(b[3])}'
                cl[k] = round(ov, 2)
    sp['半音相撞_重疊四分之三拍以上'] = len(cl)
    sp['相撞清單'] = list(cl.items())[:12]
    q['專項'], q['問題'] = sp, bad
    m['qa'] = q
    m['note_count'] = {k: len(v) for k, v in m.pop('notes').items()}
    json.dump(m, open(f'{ROOT}/data/{i}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return i, q, m['level_cut_db']


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for i, q, cut in ex.map(check, sys.argv[1:]):
            print('==', i, '降幅', cut, q['專項'], '\n   問題', q['問題'])
            for n, r in q['段落'].items():
                print('  ', n, r['秒'], r['分軌LUFS'])
                for f, w in r['檔案'].items():
                    print('     ', f, w)
                print('      音準', r['音準_音分'], flush=True)
