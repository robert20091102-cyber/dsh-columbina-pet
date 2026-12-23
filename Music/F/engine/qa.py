"""量測檢查。沒有人耳試聽，只能說「數值上沒有發現問題」。"""
import numpy as np
from .synth import SR
from .score import blocks, lufs
from .layer import STEMS, db, g_thin, g_dense

PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)

# 各首領 BGM 用到的音（與 B 組 engine/theory.py 的表一致）
SCALE = dict(B01='D E F G A Bb C C#', B02='C# D# E F# G# A B B#', B03='F# G# A B C# D E E#', B04='B C# D E F# G A A#', B05='E G A B D', B06='G Bb C D F',
             B07='A C D E G', B08='D E F G A B C', B09='C D Eb F G Ab Bb B', B10='Eb F Gb Ab Bb Cb Db D', B11='B C# D E F# G A A#', B12='D E F G A Bb C C# F# B')


def pc(s):
    return (PC[s[0]] + s.count('#') - s[1:].count('b')) % 12


def clash(trk, sec):
    """每個音與同一位置所有可能的 BGM 根音比：小二度或大七度記一次。曲目可用 ALLOW 明示放行 (音, 根音)。"""
    per, rows = trk.HARM
    rows = [r.split() for r in rows]
    bad, n = [], 0
    scale = {pc(x) for x in SCALE[trk.BASE].split()}
    ok = set(getattr(trk, 'ALLOW', ()))
    for ch, b, d, m, v in sec.midi:
        bar = int(b // 4) % sec.bars
        n += 1
        p = int(round(m)) % 12
        for r in rows:
            root = r[(bar // per) % len(r)].rstrip('m')
            iv = (p - pc(root)) % 12
            if scale and p not in scale:
                bad.append(f'{ch}@{bar + 1}:{p} 音階外')
            if iv in (1, 11) and (p, pc(root)) not in ok:
                bad.append(f'{ch}@{bar + 1}:{p}/{root}')
    return sorted(set(bad)), n


def seam(x, bars):
    """循環接點的二階差分峰值／曲中其他小節線的最大值；>1.3 視為可疑。另看接點逐樣本跳差。"""
    y = np.concatenate([x, x, x])                     # 連播三次
    N, bar = len(x), len(x) / bars
    dd = [np.abs(np.diff(y[int(N + b * bar) - 480:int(N + b * bar) + 480], 2, axis=0)).max() for b in range(0, bars)]
    j = max(np.abs(y[N] - y[N - 1]).max(), np.abs(y[2 * N] - y[2 * N - 1]).max())
    typ = np.percentile(np.abs(np.diff(x, axis=0)), 99.9)
    return dd[0] / max(max(dd[1:]), 1e-9), j / (typ + 1e-12)


def mono_loss(x):
    s = np.sqrt((x ** 2).sum(1).mean() / 2)
    return db(np.sqrt((x.mean(1) ** 2).mean()) / (s + 1e-12))


def center_share(x):
    """1–4 kHz 內中央 (M) 能量占比。"""
    from scipy.signal import welch
    m, s = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
    f, M = welch(m, SR, nperseg=8192)
    _, S = welch(s, SR, nperseg=8192)
    k = (f > 1000) & (f < 4000)
    return float(M[k].sum() / (M[k].sum() + S[k].sum())), float(10 * np.log10((M[k].sum() + S[k].sum()) / (M.sum() + S.sum())))


def run(trk, out):
    lp, sec = out['loop'][1], out['loop'][0]
    want = 16 * 240 / trk.BPM * SR
    r, bad = {}, []
    r['長度誤差_samples'] = round(sec.N - want, 2)
    mix = sum(lp.values())
    sm = {}
    for k in STEMS:
        a, b = seam(lp[k], 16)
        sm[k] = [round(float(a), 2), round(float(b), 2)]
        if a > 1.3 and b > 1.5 or b > 3:
            bad.append(f'{k} 接縫 {a:.2f}/{b:.2f}')
    r['接縫_差分比與跳差比'] = sm
    c, n = clash(trk, sec)
    r['半音撞和聲'] = dict(音數=n, 衝突=c)
    for x in ('enter', 'exit'):
        # 接口可能落在任一個兩小節位置，只能用全程安全音；此處列出供檢視
        r['接口音_' + x] = sorted({int(round(m)) % 12 for *_, m, v in out[x][0].midi})
    if c:
        bad.append(f'撞和聲 {c[:6]}')
    lv = {}
    for p in (.3, .8, 1.):
        y = {n_: lp[n_ + '_thin'] * g_thin(p) + lp[n_ + '_dense'] * g_dense(p) for n_ in ('air', 'con')}
        lv[f'{int(p * 100)}%'] = [round(lufs(blocks(v)), 1) for v in (y['air'], y['con'], y['air'] + y['con'])]
    r['響度_空氣_異物_合計_LUFS'] = lv
    pk = db(np.abs(mix).max())
    r['峰值_dBFS'] = round(pk, 1)
    r['單聲道損失_dB'] = {k: round(mono_loss(lp[k]), 1) for k in STEMS}
    ml = mono_loss(mix)
    r['單聲道損失_dB']['mix'] = round(ml, 1)
    if ml < -4.5:
        bad.append(f'單聲道掉 {ml:.1f} dB')
    cs, band = center_share(mix)
    r['1-4kHz_中央占比與帶內能量dB'] = [round(cs, 2), round(band, 1)]
    if pk > -6:
        bad.append(f'峰值 {pk:.1f}')
    for x in ('enter', 'exit'):
        y = sum(out[x][1].values())
        e = db(np.sqrt((y[-2400:] ** 2).mean()))
        if e > -80:
            bad.append(f'{x} 檔尾未靜 {e:.0f}')
    if not np.isfinite(mix).all():
        bad.append('NaN')
    r['問題'] = bad
    return r
