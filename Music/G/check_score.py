"""譜面規則檢查：page 疊到任何一小節都不得出現長時間小二度／小九度；另查各段的專屬承諾。"""
import pieces_g as M
from score import clashes, shift, pit
bad = 0
for k, f in M.PIECES.items():
    it = f(); bar = it.get('bar', 4); pg = it['shots'].get('page')
    for n, (b, st) in it['loops'].items():
        ev = {a + p.inst: p.ev for a, v in st.items() for p in v if p.inst not in ('box', 'tick', 'mute')}
        for x in range(b if pg else 0):
            pe = {'PAGE' + str(i): shift(p.ev, x * bar) for i, p in enumerate(p for v in pg[1].values() for p in v)}
            c = [q for q in clashes({**ev, **pe}, .7) if ('PAGE' in q[0]) != ('PAGE' in q[1])]
            for q in c: bad += 1; print(k, n, '第', x + 1, '小節', q)
        # 每個起音都要落在循環內
        assert all(0 <= t < b * bar for v in st.values() for p in v for t, *_ in p.ev), (k, n)
pcs = lambda st: {m % 12 for v in st.values() for p in v for _, m, *_ in p.ev}
g = M.PIECES
assert 6 not in pcs(g['G19']()['loops']['minute18'][1]), 'G19 山口應缺 F#'
assert not {5, 11} & {m % 12 for e in ('end', 'fade_water') for v in g['G03']()['shots'][e][1].values() for p in v for _, m, *_ in p.ev}, 'G03 結尾不得有三音'
assert {m % 12 for p in g['G14']()['loops']['room'][1]['one_note'] for _, m, *_ in p.ev} == {2, 9}
r = g['G01']()['loops']['read'][1]; on = sorted(t for v in r.values() for p in v for t, *_ in p.ev); print('G01 空拍前後最近起音（拍）', [(c, max(t for t in on if t <= c), min(t for t in on if t > c)) for c in (4.5, 20.5)])
w = g['G08'](); assert {m % 12 for a in ('near', 'far') for p in w['loops']['waiting'][1][a] for _, m, *_ in p.ev} == {7, 2}
a, b = (g['G13']()['shots'][e][1]['hold'][0].ev for e in ('end_public', 'end_escort')); assert a == b
print('相撞', bad)
