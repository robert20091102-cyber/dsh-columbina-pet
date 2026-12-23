"""頻帶平衡、起伏、窄喇叭（300 Hz–5 kHz 單聲道）節拍可辨度。用法: python3 -m engine.inspect_mix a.wav ..."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
B = [(30,80),(80,160),(160,320),(320,640),(640,1280),(1280,2560),(2560,5120),(5120,10000)]
for p in sys.argv[1:]:
    x, r = sf.read(p); m = x.mean(1); S = np.abs(np.fft.rfft(m, 1 << int(np.ceil(np.log2(len(m))))))**2; f = np.linspace(0, r/2, len(S)); t = S.sum()
    print(p.split('/')[-1][:44].ljust(44), ' '.join(f"{10*np.log10(S[(f>=a)&(f<b)].sum()/t+1e-9):4.0f}" for a, b in B), end=' | ')
    n = sosfiltfilt(butter(2, (300, 5000), 'band', fs=r, output='sos'), m); h = r//100; e = np.sqrt((n[:len(n)//h*h].reshape(-1, h)**2).mean(1)+1e-12); d = np.maximum(0, np.diff(20*np.log10(e))); d[e[1:] < e.max()*.01] = 0
    s = np.sqrt((m[:len(m)//r*r].reshape(-1, r)**2).mean(1)+1e-12); q = 20*np.log10(s); print(f"1s-RMS p10/p90 {np.percentile(q,10):.0f}/{np.percentile(q,90):.0f} 窄帶起音/分 {60*(d>4).sum()/(len(m)/r):.0f}")
