#!/usr/bin/env python3
"""譜面檢查（不算聲音）：半音衝突、八首節奏互異、前三秒只有標誌性動作。"""
import sys, itertools, os
from build import mod, form
from engine.core import P
NOPITCH = {'bearing','lift','drums','metal','press','guard','wind','bowl','canteen','steps','relay','hum','kick','hat','drum','brush','drum2','fardrum','water','wheel','tang','block','ride','air','kit','rail','roll','frame','key','boom','crank','shop','beat','wand'}
PITCHED_LIFT = {'T03','T04','T06','T07','T08'}
SIG = dict(T01={'bearing'}, T02={'bowl'}, T03={'relay'}, T04={'drum'}, T05={'qin'}, T06={'ride'}, T07={'rail'}, T08={'piano','key'})
def clashes(F, tid):
    ns = []
    for p in F.parts.values():
        if p.name in NOPITCH and not (p.name == 'lift' and tid in PITCHED_LIFT): continue
        for x in p.notes: ns.append((x.b, x.b + x.d, x.p + p.tr, p.name))
    ns.sort(); out = {}
    for i, a in enumerate(ns):
        for b in ns[i + 1:]:
            if b[0] >= a[1]: break
            ov = min(a[1], b[1]) - b[0]; iv = abs(a[2] - b[2])
            if iv % 12 in (1, 11) and iv < 26 and ov >= .74 and iv not in (11, 23):       # 大七度是和弦色彩，不算衝突
                out.setdefault((a[3], b[3]), []).append((round(b[0], 2), a[2], b[2], round(ov, 2)))
    return out
if __name__ == '__main__':
    N = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']; nm = lambda p: N[p % 12] + str(p // 12 - 1)
    ids = [a for a in sys.argv[1:] if a[0] == 'T'] or [f'T0{i}' for i in range(1, 9)]; rh = {}
    for t in ids:
        m = mod(t)
        for kind in ('aud', 'loop', 'night', 'blackout', 'exit', 'pickup', 'event'):
            F = form(m, kind); c = clashes(F, t); n = sum(map(len, c.values()))
            if n: print(t, kind, n, {f'{a}×{b}': [f'{x[0]}:{nm(x[1])}/{nm(x[2])}({x[3]})' for x in v][:5] for (a, b), v in c.items()})
            if F.loop:
                late = [(p.name, x.b, x.d) for p in F.parts.values() for x in p.notes if x.b >= F.beats or x.b < 0]
                if late: print('  !! 超出循環', late[:4])
            if kind == 'aud': 
                early = {p.name: round(min(x.b for x in p.notes) * F.spb, 2) for p in F.parts.values() if p.notes and min(x.b for x in p.notes) * F.spb < 3.0 and p.name not in SIG[t]}
                print(t, '前三秒多餘聲部:', early or '無')
            if kind == 'loop': rh[t] = {p.name: (tuple(sorted({round(x.b % (4 * F.trk['bpb']), 2) for x in p.notes})), tuple(b.p - a.p for a, b in zip(p.notes, p.notes[1:]))[:24]) for p in F.parts.values()}
    same = [(a, x, b, y) for a, b in itertools.combinations(rh, 2) for x in rh[a] for y in rh[b] if rh[a][x][0] == rh[b][y][0] and len(rh[a][x][0]) > 4 and rh[a][x][1] == rh[b][y][1]]
    print('跨曲重複節奏＋音程:', same or '無')
