"""B10 玄曜／倒懸鑄造井  92 BPM  E♭ 小調
主音色：低音單簧管 (bcl)、金屬振膜 (memb)。兩者以相反音程緩慢交換音區 (inv)。
第三聲：懸浮螺帽與深井敲擊 (nut／well)。低鼓的吸氣尾音 (inhale) 逆向出現在落點之前。
雙爪接近＝三段極短擦弦切開長音。二階減去底鼓，高處的低音與深井敲擊交換重力，背輪以雙音繞行 (wheel)。"""
from engine.score import Ch, parse, pitch
ID, DIR, TITLE, PLACE = 'B10', 'B10_玄曜', '玄曜', '倒懸鑄造井'
BPM, KEY, LUFS = 92, 'E♭ 小調', -18.5
COLOURS = ['低音單簧管', '金屬振膜', '懸浮螺帽與深井敲擊']
TONE = (('hs', 2200, 8.), ('pk', 300, -1.5, .7), ('pk', 55, -1.5, .8))
SPACE = dict(rt=3.4, bright=.45, pre=40, early=((52, .16), (104, .14), (171, .10)), seed=1010, modes=((77.8, 1.8, 1.2), (233, 1.2, 1.)))
CH = dict(
    shaft=Ch('field', 'bow', -26.5, rev=.3, gm=None),
    nut=Ch('field', 'modal', -28, pan=.2, rev=.8, gm=9, mode='nut', t60=1.1, click=.15, clickf=5000, ramp=.0004),
    kick=Ch('pulse', 'drum', -21, rev=.2, drum=36, t60=.7, drop=1.6, thud=.25),
    inhale=Ch('pulse', 'rise', -28, rev=.1, gm=None),
    sub=Ch('pulse', 'bass', -21.5, rev=.05, gm=38, fc=240, sub=.75, eq=(('lp', 1000, 1),)),
    well=Ch('pulse', 'modal', -22, pan=-.1, rev=.5, gm=14, mode='pipe', t60=1.3, click=.25, clickf=2400, ramp=.0004),
    bcl=Ch('theme', 'bcl', -19.5, pan=-.16, rev=.32, gm=71, fc=850),
    memb=Ch('theme', 'glass', -21.5, pan=.18, rev=.42, gm=92, hair=.14, width=.3),
    wheel=Ch('theme', 'modal', -25, rev=.3, gm=11, mode='lamella', t60=.5, click=.2, clickf=3000, ramp=.0004),
    claw=Ch('threat', 'bow', -21, rev=.12, gm=44, body='viola', fc=3200, noise=.35, players=2, spread=.6, grit=.35),
    cast=Ch('threat', 'modal', -25, rev=.45, drum=56, mode='plate', t60=1.6, click=.2, clickf=1200, bright=.5),
    dark=Ch('threat', 'bow', -25, pan=0, rev=.3, gm=43, body='bass', fc=700, noise=.08, players=2, spread=.4),
)
B = dict(atk=.16, rel=.4, port=.10, vib=(10, 4.2, .8), swell=.35)
M = dict(atk=.45, rel=.7, port=.14, vib=None, swell=.35)
SC = [3, 5, 6, 8, 10, 11, 1]                    # E♭ 自然小調的音級


def inv(q, top='Eb5', base='Eb2'):
    """相反音程：以 E♭ 為軸的自然音倒影。低音管升幾級，振膜就降幾級。"""
    out = []
    for m, d, v, sl in parse(q):
        if m is None:
            out.append((None, d, v, sl)); continue
        x = int(m - pitch(base))
        o, pc = divmod(x, 12)
        if (pc + 3) % 12 not in SC:
            pc = 0
        st = o * 7 + SC.index((pc + 3) % 12)
        o2, s2 = divmod(-st, 7)
        out.append((pitch(top) + o2 * 12 + (SC[s2] - 3) % 12, d, v, sl))
    return out


L1 = 'Eb2/4 ~Gb2/3 F2/1*.8 | ~Bb2/5 Ab2/1*.8 ~Cb3/2'
L2 = 'Bb2/3 ~Db3/3 Cb3/2*.85 | ~Eb3/6 r/2'
L3 = 'Eb3/3 ~Cb3/2 ~Ab2/3 | ~Bb2/2 ~F2/2 ~Gb2/4'
L4 = 'r/2 Ab2/4 ~Cb3/2 | ~Bb2/3 ~Gb2/2 ~Eb2/3'
ROOT = dict(E='Eb2', C='Cb2', A='Ab1', B='Bb1', G='Gb1', D='Db2')


def shaft(s, **k):
    s.bed('shaft', [(60, .4, 1., 3), (230, .4, .5, 5), (900, .5, .22, 8), (3600, .7, .18, 6)], depth=.6, **k)


def kick(s, k, b, v, air=.0):
    s.n('kick', k, b, 'Eb1', .5, v)
    if air:
        s.n('inhale', k, b, 320, air, v * .9)


def groove(s, k, h, v):
    r = ROOT[h]
    kick(s, k, 0, v, 1.0 if k % 2 == 0 else .5), kick(s, k, 2.5, v * .7)
    if k % 2:
        kick(s, k, 3.25, v * .45)
    s.p('sub', k, f'{r}/1.75 r/.75 {r}/1', 0, v * .9, atk=.03, rel=.12, vib=None)
    s.n('well', k, 1, 'Bb3', .5, v * .6), s.n('well', k, 3, 'Eb4', .5, v * .7), s.n('well', k, 1.75 if k % 2 else 3.5, 'Bb3', .5, v * .35)


def claws(s, k, b, q='Eb4', v=.9):
    """三段極短擦弦，把長音切開 (不規則間距)。"""
    for i, (t, d) in enumerate(((0, .16), (.35, .12), (.6, .2))):
        s.p('claw', k, [(pitch(q) + (0, 1, -2)[i], d, 1., False)], b + t, v * (.8, .9, 1.)[i], atk=.006, rel=.03, vib=None, pan=(-.35, .35, 0)[i])
        s.hole(k, b + t - .02, d + .1, ('theme',), .08)


def intro(s):
    s.mark(0, '一顆懸浮的螺帽')
    shaft(s, pts=((0, .2), (3, 1), (4, 1)))
    for t, q, v in ((0, 'Bb5', .6), (2.75, 'Bb5', .4), (4.5, 'Eb6', .5), (7, 'Bb5', .45), (9.5, 'Gb5', .5), (13, 'Bb5', .5)):
        s.n('nut', 0, t, q, 1, v, bend=[(0, 0), (.6, -.3)])
    s.n('cast', 1, 2, 'Eb3', 4, .5), s.n('cast', 3, 0, 'Bb2', 4, .7), s.p('bcl', 1, 'Eb2/4 ~Gb2/3 ~F2/4', 1, .55, **B), s.p('memb', 1, inv('Eb2/4 ~Gb2/3 ~F2/4'), 1, .45, **M)
    kick(s, 2, 0, .7, 1.5), kick(s, 3, 0, .8, 1.), kick(s, 3, 2.5, .5), s.p('sub', 2, 'Eb2/3 r/1 Bb1/3', 0, .6, atk=.05, vib=None)


def p1(s):
    s.arc((0, .92), (12, 1), (18, .92), (27, 1.05), (32, .93))
    shaft(s)
    for k, h in enumerate('EECC' 'AAEB' 'EGCA' 'BBEE' 'CCAA' 'EDCB' 'EECC' 'AABB'):
        groove(s, k, h, .78)
    s.mark(0, '單簧管升、振膜降'), s.mark(16, '交換音區')
    for k, q, v in ((0, L1, .8), (4, L2, .8), (8, L3, .82), (12, L4, .78), (24, L1, .84), (28, L3, .82)):
        s.p('bcl', k, q, 0, v, **B), s.p('memb', k, inv(q), .06, v * .85, **M)
    # 中段：單簧管爬到高處，振膜沉到井底
    s.p('bcl', 16, L2, 0, .78, tr=12, **B), s.p('memb', 16, inv(L2, 'Eb4'), .06, .75, **M), s.p('bcl', 20, L4, 0, .78, tr=12, **B), s.p('memb', 20, inv(L4, 'Eb4'), .06, .75, **M)
    for k, b, q in ((3, 1.5, 'Eb4'), (7, 2.25, 'Bb4'), (11, .5, 'Gb4'), (14, 2.75, 'Eb4'), (21, 1, 'Cb5'), (25, 2.5, 'Eb4'), (30, 1.25, 'Bb4')):
        claws(s, k, b, q)
    for k, q in ((5, 'Ab1/3 ~Eb2/4'), (13, 'Bb1/7'), (22, 'Cb2/4 Bb1/4'), (29, 'Ab1/4 Bb1/4')):
        s.p('dark', k, q, 0, .6, tr=12, atk=1., rel=.7, vib=None, trem=6)
    for k, t, q in ((2, 0, 'Eb3'), (9, 2, 'Gb2'), (18, 0, 'Ab2'), (26, 2, 'Eb3')):
        s.n('cast', k, t, q, 4, .6)
    for k, t, q in ((1, 2.75, 'Bb5'), (6, 1.5, 'Eb6'), (10, 3.25, 'Gb5'), (15, .75, 'Bb5'), (19, 2.5, 'Eb6'), (24, 1.75, 'Bb5'), (31, 2.25, 'Gb5')):
        s.n('nut', k, t, q, 1, .6, bend=[(0, 0), (.6, -.3)])


def trans(s):
    s.mark(0, '重力倒轉')
    shaft(s, pts=((0, 1.5), (2, 1)))
    s.n('kick', 0, 0, 'Eb1', 1, 1.), s.n('cast', 0, 0, 'Eb2', 4, 1.), s.p('sub', 0, 'Eb2/1.5 ~Eb3/3 ~Eb4/3', 0, .85, atk=.02, rel=.4, vib=None), s.p('bcl', 0, 'Eb2/1 ~Bb2/2 ~Eb3/1 ~Bb3/3', .5, .85, **{**B, 'atk': .05})
    s.p('memb', 0, 'Eb5/1 ~Bb4/2 ~Eb4/1 ~Eb3/3.5', .5, .75, **{**M, 'atk': .1}), claws(s, 0, 2, 'Eb4', 1.)
    for i, q in enumerate('Eb5 Bb4 Gb4 Eb4 Bb3 Gb3 Eb3'.split()):
        s.n('well', 1, i / 2, q, .5, .5 + .06 * i)
    s.n('nut', 1, 1.25, 'Bb5', 1, .6), s.p('dark', 1, 'Eb2/3.5', 0, .7, atk=.3, vib=None, trem=7)


def p2(s):
    s.arc((0, 1), (13, 1.05), (17, .94), (27, 1.06), (32, 1))
    shaft(s)
    # 沒有底鼓：深井敲擊負責重拍，低音移到高處飄著
    for k, h in enumerate('EECC' 'AABB' 'EGCA' 'DDBB' 'EECC' 'AAGB' 'EECA' 'CCBB'):
        r = ROOT[h]
        s.p('sub', k, f'{r}/.9 r/.6 {r}/.5 r/.5 {r}/1.2', 0, .8, tr=12, atk=.05, rel=.15, vib=None)
        w = pitch(r) + 12
        for t, d, v in ((0, 0, .95), (1.5, 7, .55), (2, 0, .8), (3, 7, .6)) + (((3.5, 12, .5),) if k % 2 else ((2.75, 12, .4),)):
            s.n('well', k, t, w + (d if d != 7 or h != 'C' else 7), .5, v)
        x, y = ((pitch(r) % 12) + 60, (pitch(r) + 7) % 12 + 60)
        for i in range(8):               # 背輪：規律雙音，左右繞一圈是一小節
            import math
            s.n('wheel', k, i / 2, x if i % 2 == 0 else y, .4, .62 if i % 4 == 0 else .48, pan=.6 * math.sin(math.pi * i / 4), hum=1.5)
            if k // 8 in (1, 3):
                s.n('wheel', k, i / 2 + .25, (x if i % 2 == 0 else y) + 12, .3, .3, pan=.6 * math.sin(math.pi * i / 4), hum=1.5)
    s.mark(0, '底鼓消失、背輪繞行'), s.mark(16, '單簧管落回井底')
    for k, q, v in ((0, L3, .82), (4, L2, .85), (8, L1, .85), (12, L4, .84)):
        s.p('bcl', k, q, 0, v, tr=12, **B), s.p('memb', k, inv(q, 'Eb4'), .06, v * .9, **M)
    for k, q, v in ((16, L1, .88), (20, L3, .86), (24, L2, .9), (28, L4, .88)):
        s.p('bcl', k, q, 0, v, **B), s.p('memb', k, inv(q), .06, v * .9, **M)
    for k, b, q in ((2, 1.25, 'Eb4'), (6, 2.5, 'Gb4'), (9, .75, 'Bb4'), (13, 2.25, 'Eb4'), (15, 1, 'Cb5'), (19, 2.75, 'Bb4'), (22, .5, 'Eb4'), (26, 2, 'Gb4'), (29, 1.5, 'Bb4')):
        claws(s, k, b, q, 1.)
    for k, q in ((4, 'Ab1/4 Bb1/4'), (12, 'Db2/4 Bb1/4'), (20, 'Ab1/8'), (28, 'Cb2/8')):
        s.p('dark', k, q, 0, .75, tr=12, atk=.7, rel=.6, vib=None, trem=7)
    for k, t, q in ((0, 0, 'Eb3'), (8, 0, 'Eb3'), (14, 2, 'Bb2'), (16, 0, 'Eb3'), (24, 0, 'Eb3')):
        s.n('cast', k, t, q, 4, .7)
    for k, t, q in ((3, 2.75, 'Bb5'), (7, .5, 'Eb6'), (11, 3.25, 'Gb5'), (18, 1.75, 'Bb5'), (23, 2.25, 'Eb6'), (27, .75, 'Bb5')):
        s.n('nut', k, t, q, 1, .6, bend=[(0, 0), (.6, -.3)])


def out(s):
    s.mark(3, '第一個回到地面的音，小得出乎意料')
    shaft(s, pts=((0, 1.2), (2, .7), (3, .15), (5, .1)))
    s.n('cast', 0, 0, 'Eb2', 4, .8), s.p('bcl', 0, 'Bb2/3 ~Gb2/2 ~F2/4', 0, .7, **{**B, 'rel': .8}, cresc=(1, .4)), s.p('memb', 0, inv('Bb2/3 ~Gb2/2 ~F2/4'), .1, .55, **M, cresc=(1, .4)), s.p('sub', 0, 'Eb3/2 ~Eb2/3', 0, .6, atk=.03, rel=.8, vib=None)
    for i, t in enumerate((0, .5, 1, 1.5, 2.25, 3.25, 4.75)):
        s.n('wheel', 0, t, 'Eb4' if i % 2 == 0 else 'Bb4', .4, .5 - .05 * i, pan=.5 * (-1) ** i)
    s.n('nut', 2, 0, 'Bb5', 1, .4, bend=[(0, 0), (.6, -.3)]), s.n('inhale', 3, 0, 320, 2., .5)
    s.n('nut', 3, 0, 'Eb4', .3, .27, hum=0)
