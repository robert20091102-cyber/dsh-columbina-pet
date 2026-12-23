"""把 VSCO 2 Community Edition（CC0 1.0）的取樣整理成本組離線音源庫。
用法：python3 src/bank.py <vsco-2-ce 目錄>
輸出：samples/*.flac（48 kHz / 16-bit，已裁起音、正規化）與 samples/index.json。
一般重算曲目不需要再跑這支；samples/ 已經附在工程裡。"""
import glob, json, os, re, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'samples')
NN = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
# 目錄, 樂器, 奏法, 檔名八度修正, 音域, 最長秒數
SETS = [
    ('Strings/Cello Section/susvib/*', 'cello', 'sus', 12, (36, 70), 10.5),
    ('Strings/Cello Section/spic/*', 'cello', 'spic', 12, (36, 70), 1.2),
    ('Strings/Cello Section/pizzT/*', 'cello', 'pizz', 12, (36, 70), 2.2),
    ('Strings/Cello Section/trem/*', 'cello', 'trem', 12, (36, 70), 8.0),
    ('Strings/Solo Contrabass/SusVib/*', 'bass', 'sus', 12, (28, 52), 10.5),
    ('Strings/Solo Contrabass/Pizz/*', 'bass', 'pizz', 12, (28, 52), 2.2),
    ('Strings/Solo Contrabass/Spic/*', 'bass', 'spic', 12, (28, 52), 1.2),
    ('Strings/Viola Section/susvib/*', 'viola', 'sus', 12, (48, 80), 10.0),
    ('Strings/Viola Section/spic/*', 'viola', 'spic', 12, (48, 80), 1.1),
    ('Strings/Viola Section/pizz/*', 'viola', 'pizz', 12, (48, 80), 1.6),
    ('Strings/Viola Section/trem/*', 'viola', 'trem', 12, (48, 80), 8.0),
    ('Strings/Harp/*', 'harp', 'pluck', 0, (38, 91), 5.0),
    ('Percussion/Marimba/*', 'marimba', 'hit', 12, (41, 96), 2.5),
    ('Percussion/Glock/*', 'glock', 'hit', 12, (79, 108), 3.0),
    ('Keys/Upright Piano/*', 'piano', 'hit', None, (33, 91), 6.5),
    ('VSCO 1 Percussion/varWood/log_drum/*', 'slit', 'hit', None, None, 0.6),
    ('Percussion/Tumba-HitN*', 'tumba', 'hit', None, None, 0.8),
    ('Percussion/BDrumNewhit*', 'bdrum', 'hit', None, None, 2.0),
]
PIANO = {k: min(21 + 2 * k, 108) for k in range(45)}


def cents(x, sr, midi, lim=40):
    seg = x[int(.06 * sr):int(1.3 * sr)]
    if len(seg) < sr * .2:
        return 0.
    N = 1 << 19
    F = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); fr = np.fft.rfftfreq(N, 1 / sr)
    c = np.linspace(-lim - 5, lim + 5, 4 * lim + 21); f = 440 * 2 ** ((midi - 69) / 12)
    sc = sum(np.interp(f * h * 2 ** (c / 1200), fr, F) / h ** .3 for h in (1, 2, 3, 4))
    v = float(c[np.argmax(sc)])
    return v if abs(v) < lim else 0.


def job(a):
    p, inst, art, off, rng, maxs = a
    b = os.path.basename(p)
    if not b.endswith('.wav'):
        return None
    midi = None
    if inst == 'piano':
        g = re.match(r'Player_dyn(\d)_rr(\d)_(\d+)', b); midi = PIANO[int(g[3])]; lay, rr = int(g[1]), int(g[2])
    elif inst == 'slit':
        g = re.match(r'slitdrum(\d)_(ppp|p|mp|ff)_(\d)', b); midi = int(g[1]); lay = dict(ppp=1, p=1, mp=2, ff=3)[g[2]]; rr = int(g[3])
    elif inst in ('tumba', 'bdrum'):
        g = re.search(r'_v(\d)_rr(\d)', b); midi = 0; lay, rr = int(g[1]), int(g[2])
        if (inst == 'tumba' and lay < 2) or (inst == 'bdrum' and lay not in (2, 3, 4)):
            return None
    else:
        g = re.search(r'_([A-G])(#|b)?(\d)(?=[_.])', b)
        midi = NN[g[1]] + (g[2] == '#') - (g[2] == 'b') + 12 * (int(g[3]) + 1) + off
        g = re.search(r'_v(\d)', b); lay = int(g[1]) if g else 2
        g = re.search(r'(?:rr|RR|_)(\d+)\.wav$', b); rr = int(g[1]) if g else 1
    if rng and not (rng[0] - 1 <= midi <= rng[1] + 1):
        return None
    x, sr = sf.read(p, always_2d=True)
    x = resample_poly(x, 160, 147, axis=0) if sr == 44100 else x; sr = 48000
    m = x.mean(1); pk = np.abs(m).max()
    if pk < 1e-4:
        return None
    thr = (.02 if art in ('sus', 'trem') else .05) * pk
    on = max(int(np.argmax(np.abs(m) > thr)) - 96, 0)
    x = x[on:on + int(maxs * sr)]
    n = 48; x[:n] *= np.linspace(0, 1, n)[:, None]
    k = min(int(.12 * sr), len(x) // 3); x[-k:] *= (np.cos(np.linspace(0, np.pi, k)) * .5 + .5)[:, None]
    m = x.mean(1)
    # 響度參考：持續音取中段 RMS，敲撥取前 250 ms
    ref = m[int(.4 * sr):int(3 * sr)] if art in ('sus', 'trem') else m[:int(.25 * sr)]
    # 5 kHz 以上底噪估計（取最安靜的 50 ms）
    rms = float(np.sqrt(np.mean(ref ** 2)) + 1e-9)
    g = .94 / np.abs(x).max(); x = x * g; rms *= g
    fr = m[:len(m) // 2400 * 2400].reshape(-1, 2400) * g
    nf = float(np.sqrt(np.min(np.mean(np.diff(fr, axis=1) ** 2, 1)) + 1e-12))
    ct = cents(x.mean(1), sr, midi, 95 if art == 'trem' else 40) if inst not in ('slit', 'tumba', 'bdrum') else 0.
    name = f'{inst}_{art}_{midi:03d}_v{lay}_r{rr}.flac'
    sf.write(os.path.join(OUT, name), x, sr, subtype='PCM_16')
    return dict(f=name, inst=inst, art=art, midi=midi, lay=lay, rr=rr, rms=rms, cents=ct, noise=20 * np.log10(nf / rms), src=os.path.relpath(p, ROOT), on=on)


if __name__ == '__main__':
    ROOT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    J = [(p, *s[1:]) for s in SETS for p in sorted(glob.glob(os.path.join(ROOT, s[0])))]
    with Pool(4) as P:
        R = [r for r in P.map(job, J, chunksize=4) if r]
    for r in R: r['lays'] = sorted({q['lay'] for q in R if (q['inst'], q['art']) == (r['inst'], r['art'])})   # 精簡音源庫後仍保留原力度層劃分
    json.dump(R, open(os.path.join(OUT, 'index.json'), 'w'), indent=0)
    print(len(R), 'samples')
    import collections
    d = collections.defaultdict(list)
    for r in R: d[r['inst'], r['art'], r['lay']].append(r)
    for k, l in d.items():
        print(k, len(l), 'noise(med/max) %.0f %.0f' % (np.median([r['noise'] for r in l]), max(r['noise'] for r in l)), 'midi', sorted({r['midi'] for r in l}))
