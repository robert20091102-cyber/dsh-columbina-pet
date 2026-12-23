"""樂譜檢查：音符是否都在該小節和弦／音階內、同狀態長音半音相撞、空分軌、循環長度。"""
import sys, os; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, R + '/engine', R + '/score']
import build; from core import *
SCALE = {'D 小調': [2, 4, 5, 7, 9, 10, 0], 'A 小調': [9, 11, 0, 2, 4, 5, 7], 'G 大調': [7, 9, 11, 0, 2, 4, 6], 'G 大調借小調六級': [7, 9, 10, 0, 2, 3, 6], 'E 小調': [4, 6, 7, 9, 11, 0, 2], 'B 小調': [11, 1, 2, 4, 6, 7, 9], 'E 羽調式': [4, 7, 9, 11, 2]}
bad = 0
for id in sys.argv[1:] or sorted(build.MOD):
    t = build.load(id); sc = SCALE[t.key]; msg = []; out = {}
    for p in t.parts:
        if p.inst in ('shard', 'tick', 'brush', 'chiff', 'rail') or p.stem == 'lathe_open' and 'shard' in p.name: continue
        for b, d, q, v in p.notes:
            c = t.ch(int(b // 4) + 1); ok = set(sc) | {x % 12 for x in c['up']} | {c['bass'] % 12}
            if q % 12 not in ok: out[(p.name, int(b // 4) + 1, NAMES[q % 12])] = 1
    for s, sts in t.states.items():
        ns = sorted((b, b + d, q, p.name) for p in t.parts if p.stem in sts and p.inst not in ('shard', 'tick', 'brush', 'chiff', 'rail', 'lathe', 'press', 'hull', 'frame') for b, d, q, v in p.notes)
        for i, (b, e, q, n) in enumerate(ns):
            for (b2, e2, q2, n2) in ns[i + 1:]:
                if b2 >= e: break
                if abs(q - q2) in (1, 13) and min(e, e2) - b2 >= .9: msg.append((s, f'{int(b2 // 4) + 1}.{b2 % 4 + 1:g}', f'{NAMES[q % 12]}({n})×{NAMES[q2 % 12]}({n2})'))
    u = sorted({m[1:] for m in msg}); print(f'{id} 分軌{len(t.stems)} 聲部{len(t.parts)} 音符{sum(len(p.notes) for p in t.parts)} L={t.L} 調外{list(out)[:8]} 半音相撞{len(u)}')
    for m in u[:14]: print('    ', *m)
