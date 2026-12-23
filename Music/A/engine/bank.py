"""VSCO-2-CE（CC0 1.0）取樣庫 → 48 kHz、去前導靜音、逐檔實測音高與響度的快取。
檔名裡的八度標記各樂器不一致，所以一律以實測 f0 為準，檔名只用來核對音名。
用法: python3 -m engine.bank   （VSCO 路徑與快取路徑由環境變數 VSCO / BANK 指定）"""
import os, re, glob, sys, pickle, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import resample_poly, butter, sosfiltfilt
VSCO = os.environ.get('VSCO', '/home/user/sgossner/vsco-2-ce')
BANK = os.environ.get('BANK', '/tmp/a_bank.pkl')
SR = 48000
SETS = {
 'flute': 'Woodwinds/Flute/susNV', 'flutev': 'Woodwinds/Flute/susvib', 'clar': 'Woodwinds/Clarinet/susLong',
 'clars': 'Woodwinds/Clarinet/stac', 'bsn': 'Woodwinds/Bassoon/sus', 'bsnv': 'Woodwinds/Bassoon/vib', 'oboe': 'Woodwinds/Oboe/Vib',
 'horn': 'Brass/F Horn/sus', 'tuba': 'Brass/Tuba/sus', 'tbn': 'Brass/Tenor Trombone/sus',
 'celli': 'Strings/Cello Section/susvib', 'cellip': 'Strings/Cello Section/pizzT', 'cb': 'Strings/Solo Contrabass/SusNV',
 'cbv': 'Strings/Solo Contrabass/SusVib', 'cbp': 'Strings/Solo Contrabass/Pizz', 'vla': 'Strings/Viola Section/susvib',
 'vlap': 'Strings/Viola Section/pizz', 'vlns': 'Strings/Violin Section/susVib', 'vln': 'Strings/Solo Violin/Arco Vib',
 'harp': 'Strings/Harp', 'mar': 'Percussion/Marimba', 'xyl': 'Percussion/Xylo', 'glk': 'Percussion/Glock',
 'pno': 'Keys/Upright Nr1'}
UNP = {'bdrum': 'VSCO 1 Percussion/drums/bass/bdrum*', 'wclick': 'VSCO 1 Percussion/varWood/wood_click*', 'logd': 'VSCO 1 Percussion/varWood/log_drum/*'}
PERC = {'harp', 'cellip', 'cbp', 'vlap', 'mar', 'xyl', 'glk', 'pno', 'clars'}
PC = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}

def load(p):
    x, r = sf.read(p, dtype='float32', always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    x = x[:, :2]
    if r != SR:
        g = np.gcd(r, SR); x = resample_poly(x, SR//g, r//g, axis=0).astype('f4')
    e = np.abs(x).max(1); th = e.max()*0.012
    i = max(0, int(np.argmax(e > th)) - 96)
    x = x[i:]; n = min(96, len(x)); x[:n] *= np.linspace(0, 1, n)[:, None]
    return x

def yin(m, lo=24, hi=2400):
    """回傳 (f0, 週期性)；用累積平均正規化差分，拋物線內插。"""
    W = int(SR*0.18); T = int(SR/lo)
    if len(m) < W+T: m = np.pad(m, (0, W+T-len(m)))
    a = m[:W]; n = 1 << int(np.ceil(np.log2(2*W+T)))
    c = np.fft.irfft(np.conj(np.fft.rfft(a, n))*np.fft.rfft(m[:W+T], n), n)[:T]
    cs = np.concatenate([[0], np.cumsum(m[:W+T].astype('f8')**2)])
    d = cs[W] + (cs[W:W+T]-cs[:T]) - 2*c
    d[0] = 0; cm = np.ones(T); cm[1:] = d[1:]*np.arange(1, T)/np.maximum(np.cumsum(d[1:]), 1e-12)
    t0 = int(SR/hi); mn = cm[t0:].min(); idx = np.where((cm[t0:-1] < mn+0.08))[0]
    if len(idx) == 0: return 0, 1
    k = idx[0]+t0
    while k+1 < T-1 and cm[k+1] < cm[k]: k += 1
    y0, y1, y2 = cm[k-1], cm[k], cm[k+1]; den = y0-2*y1+y2
    return SR/(k+(0.5*(y0-y2)/den if den else 0)), cm[k]

def scan(a):
    k, p = a; x = load(p); m = x.mean(1); b = os.path.basename(p)[:-4]
    if k in UNP: return k, dict(f=b, x=x, f0=0, rms=float(np.sqrt((x[:SR//4]**2).mean())))
    name = [t for t in re.findall(r'(?:^|_)([A-G]#?)(\d)(?=_|$)', b)]
    if not name: return k, None
    pc = (PC[name[0][0][0]] + ('#' in name[0][0])) % 12
    st = [0.08, 0.2, 0.35] if k in PERC else [0.4, 0.8, 1.2, 1.6]
    sos = butter(2, 5000, fs=SR, output='sos'); mf = sosfiltfilt(sos, m)
    f = []
    for s in st:
        q = mf[int(s*SR):int(s*SR)+int(.25*SR)]
        if len(q) > SR*0.1: f.append(yin(q))
    f = [v for v in f if v[0] > 0]
    if not f: return k, None
    c = np.array([69+12*np.log2(v[0]/440) for v in f]); w = np.array([v[1] for v in f])
    # 以檔名音名約束：每個估計折到最近的該音名，偏差取中位
    dev = (c-pc+6) % 12-6; oc = np.round((c-dev-pc)/12)
    good = np.abs(dev) < 0.7
    if not good.any(): return k, dict(f=b, x=None, bad=float(np.median(dev)))
    o = np.median(oc[good]); note = pc+12*o; cents = float(np.median(dev[good & (oc == o)])*100) if (good & (oc == o)).any() else 0
    body = x[int(.3*SR):int(1.5*SR)] if k not in PERC else x[:SR//2]
    v = re.search(r'_v(\d)', b)
    dyn = int(v.group(1)) if v else {'pp':1,'mp':2,'mf':2,'f':3}.get((re.search(r'_(pp|mp|mf|f)(?:_|$)', b) or [0,'mf'])[1], 2)
    return k, dict(f=b, x=x, note=int(note), cents=cents, spread=float(np.ptp(dev[good])*100), name=''.join(name[0]), rms=float(np.sqrt((body**2).mean())), dyn=dyn)

def refine(a):
    """八度用整套樂器的多數決固定後，用 FFT 前三個泛音峰（±60 音分內，取能量加權）重估音分。"""
    k, s, off = a; m = s['x'].mean(1); note = PC[s['name'][0]]+('#' in s['name'])+12*(int(s['name'][-1])+1)+off
    f0 = 440*2**((note-69)/12); i = int((.06 if k in PERC else .5)*SR); q = m[i:i+int((.6 if k in PERC else 1.2)*SR)]
    n = 1 << 19; S = np.abs(np.fft.rfft(q*np.hanning(len(q)), n)); c = []; w = []
    for h in ((1,) if k in ('mar', 'xyl', 'glk') else (1, 2, 3)):
        lo, hi = [int(f0*h*2**(d/1200)*n/SR) for d in (-60, 60)]
        if hi >= len(S)-1 or hi-lo < 3: continue
        j = lo+int(np.argmax(S[lo:hi+1]))
        if j in (lo, hi): continue
        c.append(1200*np.log2(j*SR/n/(f0*h))); w.append(S[j])
    return note, (float(np.average(c, weights=w)) if c else 0.)

def main():
    jobs = [(k, p) for k, d in SETS.items() for p in sorted(glob.glob(f'{VSCO}/{d}/*.wav'))]
    jobs += [(k, p) for k, d in UNP.items() for p in sorted(glob.glob(f'{VSCO}/{d}')) if p.endswith('.wav')]
    B = {}; SK = []
    with ProcessPoolExecutor(4) as ex:
        for k, r in ex.map(scan, jobs, chunksize=8):
            if r is None or r.get('x') is None: SK.append((k, r and r['f'])); continue
            B.setdefault(k, []).append(r)
    for k, v in B.items():
        if k in UNP: continue
        of = [s['note']-(PC[s['name'][0]]+('#' in s['name'])+12*(int(s['name'][-1])+1)) for s in v]
        of = [int(round(o/12)*12) for o in of]; mj = max(set(of), key=of.count)
        for s in v: s['note'], s['cents'] = refine((k, s, mj))
    pickle.dump(B, open(BANK, 'wb'), 4)
    print('音高無法確認而略過', len(SK), sorted({k for k, _ in SK}))
    for k, v in B.items():
        if k in UNP: print(k, len(v)); continue
        nn = sorted({s['note'] for s in v})
        print(f"{k:7s} n={len(v):3d} midi {nn[0]}–{nn[-1]} gap≤{max(np.diff(nn)) if len(nn)>1 else 0} |音差|max {max(abs(s['cents']) for s in v):.0f}c dyn{sorted({s['dyn'] for s in v})} len {min(len(s['x']) for s in v)/SR:.1f}–{max(len(s['x']) for s in v)/SR:.1f}s")
if __name__ == '__main__': main()
