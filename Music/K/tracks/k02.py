"""K02 乙／茶山：引水閘 96 → 水府 88 → 雪渡 112。
水輪木音走入低笙，再讓石磬接住水面。三個五聲調式的共通音：第一段 G D，第二段 C D G。
extra＝漲水流動層：枯水關、漲水開。全程沒有變暗的和聲或低音突襲，護送版不會聽成同盟變敵人。"""
from engine.score import Ch
ID, DIR, TITLE = 'K02', 'K02_乙_茶山', '乙／茶山'
STOPS = ('茶山引水閘', '懸江水府', '雪渡斷橋臺')
KEYS, BPMS, BASES = ('E 羽', 'G 羽', 'A 羽'), (96, 88, 112), ('B05', 'B06', 'B07')
EXTRA_ZH = '漲水流動層：枯水關閉、漲水開啟'
NOTE = '護送版：pulse 關閉或降 6 dB，其餘照用，不換和聲。'
SPACE = dict(rt=2.6, bright=.5, pre=26, early=((27, .16), (53, .13), (97, .08)), seed=3202)
CH = dict(
    air=Ch('place', 'bow', -35, rev=.3, gm=None),
    wheel=Ch('tone', 'modal', -26, pan=-.2, rev=.35, mode='wood', t60=.35, click=.15, clickf=1400),
    bam=Ch('tone', 'modal', -30, pan=.3, rev=.4, mode='bamboo', t60=.2, click=.15, clickf=1800),
    sheng=Ch('tone', 'reed', -26, rev=.45, body='sheng', fc=900, width=.7, beat=.9, eq=(('lp', 3000, 1),)),
    stone=Ch('tone', 'modal', -26, pan=.15, rev=.6, mode='stone', t60=2., click=.08, clickf=3000, soft=.002),
    qin=Ch('tone', 'pluck', -27, pan=-.1, rev=.35, body='qin', t60=2.8, bright=.42, damp=.5, nail=.08),
    heart=Ch('pulse', 'felt', -24.5, rev=.3, t60=.7, drop=1.25),
    base=Ch('pulse', 'pluck', -27, rev=.2, body='bass', t60=1.4, bright=.35, damp=.6, nail=.05),
    flow=Ch('extra', 'bow', -30, rev=.3, gm=None),
    drop=Ch('extra', 'drip', -30, rev=.8, gm=None, t60=.2),
    run=Ch('extra', 'pluck', -31, pan=.35, rev=.5, body='ruan', t60=.9, bright=.45, damp=.6, nail=.06),
)
P = dict(atk=1.0, rel=1.6, vib=None, swell=.4)


def bed(s):
    s.bed('air', [(320, .6, .8, 4), (1200, .6, .35, 6), (130, .4, .5, 3)], depth=.65)
    s.bed('flow', [(420, .5, .8, 5), (1300, .6, .6, 8), (2500, .4, .15, 7)], depth=.55, width=1.)


def drops(s, ts, q):
    for i, t in enumerate(ts):
        s.n('drop', 0, t, q[i % len(q)], 1, .6, pan=(-.6, .5, .1, -.3)[i % 4])


def runs(s, k, q, v=.5):
    for i, x in enumerate(q.split()):
        s.n('run', k, i / 2, x, .5, v * (1 if i % 4 == 0 else .65))


def h1(s):                                    # 水輪越轉越慢：間距逐次拉長
    bed(s)
    t, g = 0., .5
    for i, q in enumerate('E3 B3 G3 A3 E3 D4 B3 A3 E3 G3 D3 G3 D3'.split()):
        s.n('wheel', 0, t, q, .5, .75 - .025 * i)
        t += g
        g *= 1.125
    s.seq('qin', 0, 'E3/3 B3/2 A3/3 | G3/3 D3/4', 0, .55), s.p('sheng', 2, 'D3/7', 0, .5, **P), s.p('sheng', 2, 'G3/6', 1, .4, **P)
    drops(s, (1.3, 4.6, 9.2, 13.), ('E5', 'B5', 'D5')), runs(s, 0, 'E4 B4 A4 G4 E4 D4 B3 D4'), s.n('bam', 1, 2, 'E5', .2, .5)


def w1(s):
    bed(s)
    for k, a, b in ((0, 'G2', 'D3'), (4, 'G2', 'D3')):
        s.p('sheng', k, f'{a}/15', .3, .6, **{**P, 'atk': 2.2, 'rel': 2.4}), s.p('sheng', k, f'{b}/13', 1.6, .5, **{**P, 'atk': 2.2, 'rel': 2.4})
    s.p('sheng', 2, 'G3/9', 1, .35, **{**P, 'atk': 2.2, 'rel': 2.4}), s.p('sheng', 6, 'D4/6', 0, .3, **{**P, 'atk': 2., 'rel': 2.2})
    for t, q in ((.5, 'G3'), (4.7, 'D3'), (10.1, 'G3'), (13.2, 'D4'), (18.6, 'D3'), (22.3, 'G3'), (28.4, 'D3')):
        s.n('wheel', 0, t, q, .5, .5)
    drops(s, (2.1, 7.4, 11.8, 16.6, 20.9, 26.2, 30.5), ('D5', 'G5', 'G4', 'D6'))
    for k in (1, 3, 5, 7):
        runs(s, k, ('G4 D5 G4 D4', 'D4 G4 D5 G5')[k // 2 % 2], .45)


def g1(s):                                    # 低笙接手，88 的兩小節一個重心
    s.p('sheng', 0, 'G2/15', 0, .65, **{**P, 'atk': .3}), s.p('sheng', 0, 'D3/8 C3/3 D3/3.7', 0, .55, **{**P, 'atk': .3}), s.p('sheng', 2, 'Bb3/4 F3/3.5', 0, .4, **P)
    s.hits('heart', 0, [(0, .7), (8, .9), (8.75, .4), (12, .8), (14, .55)], 'G1', .85), s.seq('base', 2, 'G2/1.5 D3/1 G3/1.5 F2/1.5 C3/1 D3/1.5', 0, .65)
    s.n('wheel', 0, 1.5, 'D3', .5, .4), s.n('wheel', 1, 2, 'G3', .5, .35), drops(s, (2.6, 6.8, 11.2), ('D5', 'G4')), runs(s, 2, 'G3 Bb3 D4 F4 D4 C4 Bb3 C4', .5)


def d1(s):                                    # 跳過水府：石磬提早接住，直達雪渡
    s.p('sheng', 0, 'G3/6', 0, .5, **P), s.p('sheng', 0, 'D3/7 E3/7', 0, .5, **P)
    s.seq('stone', 0, 'D5/3 G4/3 A4/2 | E5/1.5 D5/1 A4/1.5 C5/1.5 E5/1 A4/1.5', 0, .65)
    s.hits('heart', 1, [(0, .5), (4, .8), (6.5, .5), (8, .9), (10.5, .55)], 'A1', .8), s.seq('base', 2, 'A2/2.5 A2/1.5 A2/2.5 E2/1', 0, .65), drops(s, (1.4, 5.5), ('G5', 'D5')), runs(s, 1, 'D4 G4 A4 D5', .45)


def b1(s):
    s.p('sheng', 0, 'D3/6 E3/7', 0, .5, **P), s.p('sheng', 0, 'G3/6 B3/6', 0, .35, **P), s.seq('qin', 0, 'D3/2 G3/3 B3/3 E3/5', 0, .55), s.n('bam', 2, 2, 'E5', .2, .6), s.n('wheel', 1, 0, 'A3', .5, .4), s.n('wheel', 2, 0, 'E3', .5, .5)
    drops(s, (2.4, 6.9), ('B5', 'E5'))


def h2(s):
    bed(s)
    s.p('sheng', 0, 'G2/8 C3/7', 0, .6, **{**P, 'atk': .3}), s.p('sheng', 0, 'D3/8 G3/7', 0, .5, **{**P, 'atk': .3}), s.p('sheng', 1, 'Bb3/3 ~C4/6', 0, .4, **P)
    s.seq('base', 0, 'G2/3 D3/5 F2/3 C3/5', 0, .45), s.n('heart', 0, 0, 'G1', 1, .5), drops(s, (2.2, 6.1, 10.8, 14.), ('D5', 'G5', 'C5')), runs(s, 0, 'G3 D4 F4 D4 C4 D4 G4 D4')
    s.n('stone', 3, 0, 'G4', 2, .35)


def w2(s):                                    # 石磬一記，低笙的水面從它的音高浮起來
    bed(s)
    L = {**P, 'atk': 1.6, 'rel': 2.4}
    for t, q in ((.5, 'G4'), (6.3, 'D5'), (11.6, 'C5'), (17.2, 'G4'), (22.9, 'D5'), (28.1, 'C5')):
        s.n('stone', 0, t, q, 2, .6), s.p('sheng', 0, [(dict(G4=55, D5=62, C5=60)[q], 5.5, 1., False)], t + .4, .5, **L)
    s.p('sheng', 0, 'C3/15 G2/15', .2, .5, **{**P, 'atk': 2.2, 'rel': 2.4})
    drops(s, (3.1, 8.8, 14.4, 19.7, 25.5, 30.4), ('G5', 'D5', 'C6'))
    for k in (1, 3, 5, 7):
        runs(s, k, ('C4 G4 D5 G4', 'D4 G4 C5 D5')[k // 2 % 2], .45)


def g2(s):
    s.seq('stone', 0, 'D5/3 C5/2 A4/3 | r/1.5 E5/1 D5/1 A4/.5 r/1.5 C5/1 A4/1', 0, .7), s.p('sheng', 0, 'D3/4 C3/4 A2/7', 0, .5, **P), s.p('sheng', 0, 'G3/4 A3/4 E3/7', 0, .4, **P)
    s.hits('heart', 0, [(0, .5), (4, .6), (8, .85), (10.5, .5), (12, .9), (14.5, .55)], 'A1', .85), s.seq('base', 2, 'A2/2.5 A2/1.5 G2/2.5 E2/1', 0, .7), drops(s, (1.8, 5.2, 9.), ('D5', 'A5')), runs(s, 2, 'A3 C4 E4 G4 E4 D4 C4 D4', .45)


OPEN = {0, 2, 7}


def d2(s):
    s.p('sheng', 0, 'G2/14', 0, .5, **P), s.p('sheng', 0, 'D3/14', 0, .45, **P), s.seq('stone', 0, 'G4/5 D5/5 G4/5', 1, .5), drops(s, (3., 8.6), ('D5', 'G5')), runs(s, 1, 'G4 D4 C4 D4', .35)


def b2(s):
    s.p('sheng', 0, 'C3/4 G2/10', 0, .55, **P), s.p('sheng', 0, 'G3/4 D3/10', 0, .45, **P), s.n('stone', 1, 0, 'D5', 2, .35), s.n('heart', 2, 0, 'G1', 1, .6), s.seq('base', 2, 'G2/3 D3/2', 0, .4), drops(s, (2.5, 7.), ('G5', 'D5'))
