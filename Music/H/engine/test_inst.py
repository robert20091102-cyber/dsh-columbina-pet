"""音準與包絡檢查：每件樂器在常用音域量測基頻偏差（cent）。"""
import numpy as np, time, sys
from synth import *
R = dict(piano=(38,62,81), felt=(43,62,79), pluck=(43,62,81), short=(55,74,86), bpizz=(28,38,50), qin=(38,50,62), qinharm=(62,74,81), ep=(43,62,79), marimba=(55,67,79), stone=(62,69,81), glock=(79,86,91), arm=(50,62,74), violin=(62,74,86), vlns=(60,72,84), viola=(50,62,74), cello=(38,50,64), celli=(38,50,62), bass=(28,36,45), flag=(81,86,93), clarinet=(55,67,79), bclar=(38,50,62), horn=(43,55,67), sheng=(43,55,67), accord=(50,62,74), heavy=(33,38,50), hum=(38,50,57), box=(43,50,57), tick=(62,74,81), mute=(28,33,38))
bad = 0
for k, ms in R.items():
    o = []
    for m in ms:
        t0 = time.time(); y = note(k, m, 1.6, .6, 0).astype(float); dt = time.time() - t0; f0 = mtof(m)
        z = y[2400:2400 + int(1.4 * SR)]; z = z * np.hanning(len(z)); N = 1 << 20; S = np.abs(np.fft.rfft(z, N)); lo, hi = int(f0 * .955 * N / SR), int(f0 * 1.047 * N / SR); c = 1200 * np.log2((lo + S[lo:hi].argmax()) * SR / N / f0)
        o.append(f'{c:+.1f}c'); bad += abs(c) > 8 or not np.isfinite(y).all()
    print(f'{k:9}', *o, f'peak/rms {np.abs(y).max()/.05:.1f} {dt*1000:.0f}ms')
print('超出 ±8 cent:', bad)
