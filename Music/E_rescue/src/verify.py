"""客觀檢查，全部讀輸出的 PCM。結果寫 out/verify.json。"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
import engine as e, render as R
from score import CUES

SR = R.SR; OUT = os.environ.get('OUT', os.path.join(e.ROOT, 'out'))


def seam(x):
    """連播三次，兩個接縫的三階差分 ÷ 曲中其他位置（接縫 ±60 ms 以外）的最大值；<=1 表示接縫不比曲中任何一處突兀"""
    y = np.concatenate([x, x, x]); d = np.abs(np.diff(y, 3, axis=0)).max(1); n = len(x); body = np.abs(np.diff(x, 3, axis=0)).max(1)
    s = max(d[k * n - 6:k * n + 4].max() for k in (1, 2)); return float(s / (body[2880:-2880].max() + 1e-12))


def phone(x):
    """手機小喇叭：單聲道、350 Hz 高通"""
    return sosfilt(butter(4, 350, 'hp', fs=SR, output='sos'), x.mean(1))


PERC = ('spic', 'pizz', 'hit', 'pluck', 'x')


def beatfit(x, bpm, c, sn):
    """手機頻段單聲道下，樂譜上的敲撥／短弓起音點有多少比例可被偵測。
    起音點能量上升 >= 1.5 dB 才算（10 ms 內對前 30 ms）。回傳 (命中率 %, 正拍命中率 %)"""
    y = phone(x); h = 240; m = len(y) // h; E = 10 * np.log10((y[:m * h].reshape(m, h) ** 2).mean(1) + 1e-10); spb = 60 / bpm
    on = sorted({round(q['b'], 2) for s, g in sn.items() if g > -20 for q in c['stems'][s]['notes'] if q['a'] in PERC and q['v'] >= .34}); hit = []
    for b in on:
        i = int(round(b * spb * SR / h)); post = max(E[(i + k) % m] for k in range(-1, 9)); pre = np.mean([E[(i - k) % m] for k in range(3, 9)]); hit.append(post - pre >= 1.5)
    k = [v for v, b in zip(hit, on) if abs(b % 4) < .05]; return 100 * float(np.mean(hit)) if hit else 0., 100 * float(np.mean(k)) if k else 100.


def job(a):
    cid, tag = a; c = CUES[cid]; bpm = None if tag == 'free' else int(tag); d = os.path.join(OUT, 'wav', tag, cid); r = dict(id=cid, tag=tag, err=[]); n0, n = R.length(c, bpm or 108)
    st = {}; r['seam'] = {}; r['mix'] = {}
    for k in c['stems']:
        x, sr = sf.read(os.path.join(d, f'{cid}_{tag}_stem_{k}.wav'), always_2d=True); st[k] = x
        if sr != SR or x.shape != (n, 2): r['err'].append(f'{k} 長度/取樣率不符 {x.shape} {sr}')
        if c['loop']: r['seam'][k] = seam(x)
    for k, sn in c['mixes'].items() if cid != 'HOST_DEMO' else ():
        al = R.alias(c, k); x, sr = sf.read(os.path.join(d, f'{cid}_{tag}_' + (f'stem_{al}' if al else f'mix_{R.code(k)}') + '.wav'), always_2d=True)
        er = np.abs(x - R.mix(st, sn)).max(); q = {}
        if er > 2e-6: r['err'].append(f'{k} 分軌相加≠母帶 {er:.1e}')
        if x.shape[0] != n: r['err'].append(f'{k} 長度不符')
        if c['loop']: r['seam']['mix ' + k] = seam(x); q['beat'], q['down'] = beatfit(x, bpm, c, sn)
        up = max(np.abs(resample_poly(x[:, i], 4, 1)).max() for i in (0, 1)); q['truepeak'] = float(20 * np.log10(up)); q['lufs'] = R.lufs(x)
        q['mono_loss'] = R.lufs(x) - R.lufs(np.repeat(x.mean(1, keepdims=True), 2, 1))
        q['phone_loss'] = R.lufs(x) - R.lufs(np.repeat(phone(x)[:, None], 2, 1))
        if q['truepeak'] > -3: r['err'].append(f'{k} true peak {q["truepeak"]:.1f}')
        if q['mono_loss'] > 3: r['err'].append(f'{k} 單聲道損失 {q["mono_loss"]:.1f} dB')
        if c['loop'] and (q['beat'] < 70 or q['down'] < 75): r['err'].append(f'{k} 小喇叭節拍偏弱 {q["beat"]:.0f}%/{q["down"]:.0f}%')
        r['mix'][k] = q
    r['err'] += [f'接縫突兀 {k} {v:.2f}' for k, v in r['seam'].items() if v > 1.0]
    return r


def score_checks():
    o = []
    for cid, c in CUES.items():                                  # 完整記憶點只准在 E10 B
        for mk, sn in c['mixes'].items():
            ns = [(q['b'], q['m']) for s in sn if sn[s] > -60 for q in c['stems'][s]['notes'] if q['i'] not in ('slit', 'tumba', 'bdrum')]; hit = False
            S = set(ns)
            for b, m in S:
                if {(b + 1, m + 7), (b + 1.5, m + 9), (b + 2, m + 4)} <= S and cid.split('_')[0] in ('E10', 'E12', 'E01', 'E06', 'E07', 'E02', 'E09', 'E11'):
                    mel = [s for s in sn if sn[s] > -60 and {(b, m), (b + 1, m + 7), (b + 1.5, m + 9)} <= {(q['b'], q['m']) for q in c['stems'][s]['notes']}]
                    hit = hit or bool(mel)
            if hit != (cid == 'E10_END' and mk.startswith('B')): o.append(f'記憶點使用不符：{cid} {mk} hit={hit}')
    bad = [r['f'] for r in e.INDEX if r['inst'] not in ('cello', 'bass', 'viola', 'harp', 'marimba', 'glock', 'piano', 'slit', 'tumba', 'bdrum')]
    if bad: o.append('音源出現非弦樂／鍵盤／敲擊：' + str(bad[:3]))
    return o


def e02gap(tag):
    x, _ = sf.read(os.path.join(OUT, 'wav', tag, 'E02_LOOP', f'E02_LOOP_{tag}_stem_pulse.wav')); n = len(x); g = lambda b: np.sqrt((x[int(b / 32 * n):int((b + .5) / 32 * n)] ** 2).mean())
    return [round(float(20 * np.log10(g(bar * 4 + 2.5) / g(bar * 4 + 1.5))), 1) for bar in (1, 3, 5, 7)]


if __name__ == '__main__':
    sel = sys.argv[1:]; J = [(c, t) for t in ('84', '108', '144', 'free') for c in CUES if os.path.isdir(os.path.join(OUT, 'wav', t, c)) and (not sel or any(c.startswith(s) for s in sel))]
    with Pool(4) as P: res = P.map(job, J, chunksize=1)
    errs = score_checks(); print('樂譜檢查：', errs or 'OK')
    for r in res:
        s = max(r['seam'].values(), default=0); print(r['id'], r['tag'], 'seam_max %.2f' % s if r['seam'] else 'one-shot', ' '.join('%s[tp%.0f mono%.1f phone%.0f%s]' % (R.code(k), q['truepeak'], q['mono_loss'], q['phone_loss'], ' beat%.0f/%.0f' % (q['beat'], q['down']) if 'beat' in q else '') for k, q in r['mix'].items()), '⚠ ' + '；'.join(r['err']) if r['err'] else '')
    if not sel or 'E02' in sel: print('E02 缺格相對前一格 dB：', {t: e02gap(t) for t in ('84', '108', '144')})
    json.dump(dict(score=errs, items=res), open(os.path.join(OUT, 'verify.json'), 'w'), ensure_ascii=False, indent=0)
    n = sum(len(r['err']) for r in res) + len(errs); print('問題數', n)
