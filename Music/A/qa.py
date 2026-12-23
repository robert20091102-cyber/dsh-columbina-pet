#!/usr/bin/env python3
"""成品音檔檢查。python3 qa.py seam <wav…>：連播三次，比較兩個接縫的頻譜變化量與全曲分布；
python3 qa.py pitch <wav> <拍樣本> 'D4:1 A4:.5 …' <起點sample>：從音檔確認樂句音高與起點。"""
import sys, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
SR = 48000
def flux(x, H=480, W=2048):
    m = x.mean(1); n = (len(m)-W)//H; o = np.empty(n, 'f4'); prev = None; w = np.hanning(W).astype('f4')
    for a in range(0, n, 4000):
        b = min(n, a+4000); F = np.lib.stride_tricks.sliding_window_view(m[a*H:(b-1)*H+W], W)[::H]*w
        S = np.log10(np.abs(np.fft.rfft(F, axis=1))[:, 4:420]+1e-4).astype('f4'); P = np.vstack([S[:1] if prev is None else prev, S[:-1]]); o[a:b] = np.maximum(0, S-P).mean(1); prev = S[-1:]
    return o
def BAR(L): return next(b for b in (160000, 115200, 144000, 169412) if abs(L/b-round(L/b)) < 1e-3)
def seam(p):
    x, _ = sf.read(p, dtype='float32'); L = len(x); e = SR*4; y = np.concatenate([x[-e:], x, x[:e]])   # 等同三連播：循環完全相同，兩個接縫一致
    f = flux(y); k = e//480; win = f[k-5:k+4].max(); 
    n = int(round(L/BAR(L))); db_ = [f[max(0, int(k+i*L/n/480)-5):int(k+i*L/n/480)+4].max() for i in range(0, n, 2)]   # 其他和弦首拍
    return p.split('/')[-1], float(win/np.median(db_[1:])), float(max(db_[1:])/np.median(db_[1:])), L
if __name__ == '__main__':
    if sys.argv[1] == 'seam':
        with ProcessPoolExecutor(3) as ex:
            for n, q, r, L in ex.map(seam, sys.argv[2:]): print(f'{n:46s} L={L} 接縫起音為其他和弦首拍中位數的 {q:.2f} 倍（其他首拍最大 {r:.2f} 倍）')
    else:
        import re; sys.path.insert(0, '.'); from engine.core import P, hz
        x, _ = sf.read(sys.argv[2]); m = x.mean(1); beat = int(sys.argv[3]); at = int(sys.argv[5])
        for t in sys.argv[4].split():
            n, d = t.split(':'); d = float(d); q = m[at+2400:at+int(d*beat*.9)]; S = np.abs(np.fft.rfft(q*np.hanning(len(q)), 1 << 19)); f = np.arange(len(S))*SR/(1 << 19)
            if n != 'r':
                c = [(S[(f > hz(P(n)+k)*.985) & (f < hz(P(n)+k)*1.015)].max(), k) for k in range(-5, 6)]; top = max(c); print(n, '最強鄰近半音偏移', top[1], f'對次強 {20*np.log10(top[0]/sorted(c)[-2][0]):.1f} dB')
            at += int(d*beat)
