"""逐樂器檢查：實際基頻與樂譜差幾音分、起音到峰值 -6 dB 的時間、音域上中下三點。"""
import sys, os; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, R + '/engine', R + '/score']
import build; from core import *
from concurrent.futures import ProcessPoolExecutor
use = {}
for id in sorted(build.MOD):
    for p in build.load(id).parts:
        if p.inst in ('tick', 'shard', 'hull', 'press', 'brush', 'chiff', 'rail', 'frame', 'lathe'): continue
        u = use.setdefault(p.inst, {'q': set(), 'w': set()}); u['q'] |= {n[2] for n in p.notes}; u['w'].add(f'{id}/{p.name}')
def chk(k):
    qs = sorted(use[k]['q']); r = []; F = Fluid() if isinstance(k, tuple) else None
    for q in sorted({qs[0], qs[len(qs) // 2], qs[-1]}):
        if F: x = F.render(k, [(2400, 3, q, 80), (2400 + 60000, 0, q, 0)], 96000).mean(1)[2400:]
        else: x = syn(k, q, 1.25, .7, seed(1))
        e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); a = int(np.argmax(e > e.max() / 2)) / 48
        s = x[int(a * 48):][:24000]; n = 1 << 19; S = np.abs(np.fft.rfft(s * np.hanning(len(s)), n)); f0 = hz(q); best = []
        for h in (1, 2, 3):
            lo, hi = int(f0 * h * .955 * n / SR), int(f0 * h * 1.047 * n / SR); j = lo + np.argmax(S[lo:hi]); best.append((S[j], 1200 * np.log2(j * SR / n / (f0 * h)), h))
        m = max(best) if isinstance(k, tuple) else best[0]
        sub = S[int(f0 * .48 * n / SR):int(f0 * .52 * n / SR)].max() / m[0]
        r.append(f"{NAMES[q % 12]}{q // 12 - 1}: {m[1]:+.0f}c h{m[2]} 起音{a:.0f}ms" + (' 有低八度' if sub > .7 else ''))
    return f"{k} {sorted(use[k]['w'])[:3]}\n    " + ' | '.join(r)
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(chk, use): print(r)
