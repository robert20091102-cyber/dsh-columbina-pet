"""逐樂器音準檢查：渲染單音後以 FFT 泛音峰量測偏差。"""
import numpy as np
from .core import *
T = {'EP': (EP(), 'D2 G2 D3 A3 B3 D4 A4 B4 D5'), 'Pluck': (Pluck(), 'E2 G2 D3 G3 B3 D4 A4'),
 'flutev': (Smp('flutev', 1), 'D4 G4 B4 D5 E5 G5'), 'flute': (Smp('flute', 1), 'D4 A4 D5 G5'), 'clar': (Smp('clar', 1), 'D3 G3 B3 D4 G4 B4'), 'bsn': (Smp('bsn', 1), 'E2 G2 B2 E3 G3 B3'), 'bsnv': (Smp('bsnv', 1), 'G2 E3 G3 B3'),
 'horn': (Smp('horn', 1), 'G2 D3 G3 B3 D4'), 'tbn': (Smp('tbn', 1), 'G2 D3 G3'), 'cb': (Smp('cb', 1), 'E1 G1 C2 D2 G2'), 'cbv': (Smp('cbv', 1), 'G1 D2'), 'cbp': (Smp('cbp'), 'E1 G1 C2 D2 G2'),
 'celli': (Smp('celli', 1), 'C2 G2 D3 A3 B3'), 'vla': (Smp('vla', 1), 'D3 G3 B3 D4 A4'), 'vlns': (Smp('vlns', 1), 'G3 D4 A4 D5 A5 D6'), 'vln': (Smp('vln', 1), 'D5 D6 A6'), 'oboe': (Smp('oboe', 1), 'D4 A4 D5'),
 'harp': (Smp('harp'), 'G2 D3 G3 B3 D4 A4 D5 D6'), 'mar': (Smp('mar'), 'G2 D3 G3 B3 D4 A4 B4'), 'xyl': (Smp('xyl'), 'G4 B4 D5 G5'), 'cellip': (Smp('cellip'), 'G2 D3 G3 B3'), 'vlap': (Smp('vlap'), 'D3 G3 B3 D4 A4'), 'clars': (Smp('clars'), 'D3 G3 D4 A4'), 'pno': (Smp('pno'), 'G2 D3 A3 D4 A4')}
def cents(y, n, i=.08, d=.8):
    q = y[int(i*SR):int((i+d)*SR)].mean(1); N = 1 << 20; S = np.abs(np.fft.rfft(q*np.hanning(len(q)), N)); f = hz(n); b = []
    for h in (1, 2, 3):
        l, u = [int(f*h*2**(c/1200)*N/SR) for c in (-80, 80)]; j = l+int(np.argmax(S[l:u])); b.append((1200*np.log2(j*SR/N/(f*h)), S[j]))
    lo = S[int(f*.42*N/SR):int(f*.58*N/SR)].max()/max(q for _, q in b)
    b = [x for x in b if x[1] > .15*max(q for _, q in b)]; return np.average([x[0] for x in b], weights=[x[1] for x in b]), lo
if __name__ == '__main__':
    import time
    for k, (ins, ns) in T.items():
        t = time.time(); o = []
        for s in ns.split():
            y = ins.note(P(s), SR, .6, rng(k, s)); c, lo = cents(y, P(s)); o.append(f"{s}{c:+.0f}"+('↓八度?' if lo > .5 else ''))
        print(f"{k:7s}", ' '.join(o), f"peak {20*np.log10(np.abs(y).max()):.0f} rms {20*np.log10(np.sqrt((y[:SR]**2).mean())):.0f} {time.time()-t:.1f}s")
