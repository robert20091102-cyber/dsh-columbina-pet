#!/usr/bin/env python3
"""跨風格切換示範：句尾延音 → 無拍空氣 → 新曲弱起 → 新曲循環第 0 拍。不同拍速之間不硬疊。"""
import os, json, numpy as np
from engine.core import *
from build import mod, enc, OUT
def load(i): z = np.load(f'{OUT}/T0{i}/.demo.npz'); return {k: z[k].astype(float) for k in z.files}
D = {i: load(i) for i in range(1, 9)}; T = {i: mod(f'T0{i}').TRK for i in D}; out = np.zeros((SR * 260, 2)); pos = 0; cue = []
fade = lambda n, up=1: (np.sin if up else np.cos)(np.linspace(0, np.pi / 2, n))[:, None]
bar = lambda i: 60 / T[i]['bpm'] * T[i]['bpb'] * SR
def add(x, at): out[at:at + len(x)] += x
for a in range(1, 9):
    b = a % 8 + 1; A, B = D[a], D[b]; nb = max(2, round(5.5 * SR / bar(a))); n = int(round(nb * bar(a))); N = len(A['s4'])
    x = A['s4'][:n] if a > 1 else A['s4'][N - n:]                    # 從第 0 拍進，離開也落在小節線
    f = int(.05 * SR); x = np.vstack([x, np.roll(A['s4'], -(n if a > 1 else 0), 0)[:f] * fade(f, 0)]); cue.append((pos, f'{T[a]["id"]} 循環')); add(x, pos); pos += n
    add(A['exit'], pos); cue.append((pos, f'{T[a]["id"]} 句尾延音 → 無拍空氣'))
    pk = len(B['pickup']); s = pos + int(4.2 * SR); down = s + pk; L = down - pos - int(1.0 * SR); g = 10 ** (4 / 20)
    e = int(1.5 * SR); w = A['amb'][:L // 2 + e].copy() * g; w[:e] *= fade(e); w[-e:] *= fade(e, 0); add(w, pos)
    q = pos + L // 2; w = B['amb'][-(down - q):].copy() * g; w[:e] *= fade(e); add(w, q); k = int(.3 * SR); add(B['amb'][:k] * g * fade(k, 0), down)
    cue.append((s, f'{T[b]["id"]} 弱起')); add(B['pickup'], s); pos = down
b = 1; n = int(round(2 * bar(1))); cue.append((pos, 'T01 循環')); add(D[1]['s4'][:n], pos); pos += n; add(D[1]['exit'], pos); pos += len(D[1]['exit'])
x = out[:pos]; x = limiter(x * db(-17 - lufs(x)), -1.5); os.makedirs(OUT + '/transitions', exist_ok=True); enc(x, OUT + '/transitions/八種風格切換示範.mp3', '144k', title='八種風格切換示範')
json.dump([dict(sec=round(p / SR, 1), text=t) for p, t in cue], open(OUT + '/transitions/切換示範_時間表.json', 'w'), ensure_ascii=False, indent=1); print(round(pos / SR, 1), 's', len(cue))
