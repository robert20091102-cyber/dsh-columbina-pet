"""K04 丁／郵路：泵站 84 → 斷郵高架 108 → 轉播塔 124。
輸水管的管腔音成為雨棚的音高（共通音 A C♯ E），再被吸音板逐層吃掉，剩下帶櫃轉動的細音（C♯ 小調與 F♯ 小調共通音）。
extra＝帶櫃細音，從第二條接道才出現；它是最後留下的一層。"""
from engine.score import Ch
ID, DIR, TITLE = 'K04', 'K04_丁_郵路', '丁／郵路'
STOPS = ('北渠舊泵站', '斷郵高架', '轉播塔')
KEYS, BPMS, BASES = ('D 小調', 'C♯ 小調', 'F♯ 小調'), (84, 108, 124), ('B01', 'B02', 'B03')
EXTRA_ZH = '帶櫃細音（第一條接道為管壁細滴）'
NOTE = '吸音板：等待循環每走一輪，可把 place 再降 3 dB，最多三輪；extra 不動。'
SPACE = dict(rt=2.3, bright=.45, pre=20, early=((23, .2), (47, .15), (89, .1)), seed=3404)
CH = dict(
    water=Ch('place', 'bow', -34, rev=.3, gm=None),
    wind=Ch('place', 'airband', -34, rev=.5, bw=60, width=1.),
    pipe=Ch('tone', 'tube', -26, rev=.45, parts=(1, 2, 3, 4), tilt=.5, width=.7),
    glass=Ch('tone', 'glass', -27, rev=.5, hair=.08, width=.6),
    str_=Ch('tone', 'pluck', -26, pan=-.2, rev=.3, body='ruan', t60=1.6, bright=.42, damp=.6, nail=.08),
    muted=Ch('tone', 'reed', -29, rev=.1, fc=500, width=.4, beat=.5, eq=(('lp', 1200, 2),)),
    thud=Ch('pulse', 'felt', -24, rev=.15, t60=.4, drop=1.45),
    low=Ch('pulse', 'bass', -25, rev=.05, fc=300, sub=.72, eq=(('lp', 1000, 1),)),
    tick=Ch('pulse', 'modal', -31, pan=.2, rev=.15, mode='nut', t60=.09, click=.4, clickf=3600),
    drip=Ch('extra', 'drip', -30, rev=.7, gm=None),
    reel=Ch('extra', 'modal', -30, rev=.08, mode='lamella', t60=.10, click=.3, clickf=3000),
)
P = dict(atk=1., rel=1.6, vib=None, swell=.35)


def bed(s, pts=((0, 1), (99, 1))):
    s.bed('water', [(240, .5, .9, 4), (700, .5, .45, 6), (1700, .5, .15, 7)], depth=.7, pts=pts)


def reels(s, t0, t1, v, qs=('C#6', 'G#5')):
    """帶櫃：一圈三下、每圈快慢略有不同，沒有重音，不當節拍用。"""
    t, i = t0, 0
    while t < t1:
        s.n('reel', 0, t, qs[i % 3 == 2], .1, v * (1, .7, .55)[i % 3], pan=(-.35, 0, .35)[i % 3], hum=0)
        t += (.62, .58, .71)[i % 3] * (1 + .06 * ((i // 3) % 4 - 1.5))
        i += 1


def h1(s):
    bed(s)
    s.p('pipe', 0, 'D2/8 A1/7', 0, .7, **{**P, 'atk': .4}), s.p('pipe', 0, 'D3/8 A2/7', 0, .5, **P), s.seq('str_', 0, 'D3/3 A3/2 F3/3 | E3/4 A3/3', 0, .65)
    s.p('low', 0, 'D2/3 r/5 A1/5', 0, .5, atk=.05, rel=.8, vib=None), s.n('drip', 0, 1.6, 'D5', 1, .6, pan=.4), s.n('drip', 1, 2.3, 'A5', 1, .5, pan=-.5), s.n('drip', 3, .8, 'E5', 1, .5, pan=.3)


def w1(s):                                    # 管音 A 往上長成雨棚：第五、第三泛音接成 E、C♯
    bed(s)
    L = {**P, 'atk': 2.2, 'rel': 2.4}
    s.p('pipe', 0, 'A2/15 A2/15', .2, .65, **L), s.p('pipe', 1, 'E3/12 E3/12', 0, .5, **L), s.p('glass', 2, 'E5/7', 0, .5, **L), s.p('glass', 5, 'C#5/8', 0, .5, **L), s.p('glass', 0, 'A4/6', 1, .4, **L)
    s.p('wind', 1, 'E4/6', 0, .5, atk=2., rel=2.2, vib=None, swell=.6), s.p('wind', 5, 'A4/7', 0, .5, atk=2., rel=2.2, vib=None, swell=.6)
    for t, q in ((1.1, 'A5'), (5.7, 'E5'), (9.9, 'A4'), (14.2, 'C#6'), (18.8, 'E5'), (23.5, 'A5'), (29.1, 'E5')):
        s.n('drip', 0, t, q, 1, .55, pan=(-.5, .5, 0)[int(t) % 3])
    for t, q in ((4.3, 'A3'), (12.1, 'E3'), (20.6, 'A3'), (27.2, 'C#4')):
        s.n('str_', 0, t, q, 1, .45)
    s.n('thud', 0, 8., 'A1', .5, .3), s.n('thud', 0, 24.4, 'A1', .5, .3)


def g1(s):                                    # 108：低音晚半小節落，跟高架的走法一致
    s.p('glass', 0, 'E5/6 C#5/2 | G#4/7', 0, .6, **{**P, 'atk': .4}), s.p('pipe', 0, 'A2/4 G#2/4 C#3/7', 0, .55, **{**P, 'atk': .3}), s.p('pipe', 0, 'E3/8 G#3/7', 0, .45, **P), s.p('wind', 1, 'G#4/8', 0, .5, atk=1., rel=1., vib=None)
    s.hits('thud', 0, [(2, .55), (6, .65), (10, .9), (14, .95), (15.5, .45)], 'C#2', .85), s.p('low', 2, 'r/2 C#2/1.7 r/2.3 G#1/1.6', 0, .7, atk=.02, vib=None), s.hits('tick', 2, [0, .5, 1.5, 2, 3, 3.5, 4, 4.5, 5.5, 6, 7, 7.5], 'G#5', .5)
    s.n('drip', 0, .7, 'E5', 1, .45), s.n('drip', 1, 2.4, 'C#5', 1, .35)


def d1(s):                                    # 跳過高架：管音直接進檔案廳
    s.p('pipe', 0, 'A2/7 F#2/8', 0, .55, **{**P, 'atk': .3}), s.p('pipe', 0, 'E3/7 C#3/8', 0, .45, **P), s.p('muted', 1, 'A3/4 C#4/7', 0, .5, **P)
    reels(s, 3, 16, .55, ('C#6', 'F#5')), s.hits('thud', 0, [(4, .5), (8, .85), (9.5, .5), (11, .6), (12, .9), (13.5, .55), (15, .6)], 'F#1', .8), s.p('low', 2, 'F#1/.6 r/.9 F#1/.6 r/.9 C#2/.6 r/.4 F#1/.6 r/.9 F#1/.6 r/.9 C#2/.6', 0, .65, atk=.01, vib=None)


def b1(s):
    s.p('pipe', 0, 'A2/5 D2/9', 0, .65, **P), s.p('pipe', 0, 'E3/5 D3/9', 0, .45, **P), s.seq('str_', 0, 'E3/3 F3/2 D3/5', 0, .5), s.n('drip', 1, 3, 'A5', 1, .5, pan=-.4), s.n('drip', 3, 0, 'D5', 1, .4, pan=.3)


def h2(s):
    bed(s, ((0, 1), (4, .5)))
    s.p('glass', 0, 'G#4/6 E5/2 | C#5/7', 0, .6, **{**P, 'atk': .3}), s.p('pipe', 0, 'C#3/8 F#2/7', 0, .5, **{**P, 'atk': .3}), s.p('muted', 1, 'G#3/4 F#3/8', 0, .5, **P), s.p('low', 0, 'r/2 C#2/3 r/3 F#1/5', 0, .5, atk=.05, rel=.8, vib=None), reels(s, 9, 16, .35)


def w2(s):                                    # 吸音板逐層吃掉：玻璃 → 管 → 悶簧，帶櫃一直在
    s.bed('water', [(240, .5, .6, 4), (520, .4, .3, 6)], depth=.5, pts=((0, .8), (3, .3), (6, .25), (8, .8)))
    L = {**P, 'atk': 1.8, 'rel': 1.6}
    s.p('glass', 0, 'C#5/5', 0, .5, **{**P, 'atk': 2.2, 'rel': 1.4}), s.p('pipe', 0, 'F#2/12', 0, .5, **L), s.p('pipe', 0, 'C#3/11', 0, .4, **L), s.p('muted', 1, 'A3/10 ~G#3/8', 0, .5, **L), s.p('muted', 2, 'E3/9 F#3/10', 0, .45, **L)
    s.p('pipe', 7, 'F#2/4', 0, .35, atk=2., rel=1.6, vib=None), s.p('wind', 0, 'C#4/5', 1, .4, atk=1.6, rel=1.4, vib=None)
    reels(s, 0, 31.4, .6)


def g2(s):
    s.p('muted', 0, 'F#3/8 A3/4 G#3/3.6', 0, .55, **P), s.p('muted', 0, 'C#4/8 D4/4 C#4/3.6', 0, .5, **P), s.p('pipe', 0, 'F#2/7', 0, .45, **{**P, 'atk': .3}), reels(s, 0, 15.6, .55, ('C#6', 'F#5'))
    s.hits('thud', 0, [(0, .5), (4, .6), (8, .85), (9.5, .55), (11, .65), (12, .9), (13.5, .6), (15, .65)], 'F#1', .85), s.p('low', 2, 'F#1/.6 r/.9 F#1/.6 r/.9 C#2/.6 r/.4 D2/.6 r/.9 D2/.6 r/.9 C#2/.6', 0, .7, atk=.01, vib=None)
    s.hits('tick', 2, [0, .5, 1, 1.5, 2.5, 3, 3.5, 4, 4.5, 5.5, 6, 7, 7.5], 'F#5', .5)


OPEN = {1, 6, 8}


def d2(s):
    s.p('muted', 0, 'C#3/14', 0, .5, **P), s.p('muted', 0, 'G#3/14', 0, .45, **P), s.p('glass', 1, 'C#5/8', 0, .35, **{**P, 'rel': 2.4}), reels(s, 0, 9, .4)


def b2(s):
    s.p('pipe', 0, 'F#2/4 C#3/10', 0, .5, **{**P, 'atk': .3}), s.p('glass', 0, 'A4/4 ~G#4/9', 0, .5, **P), s.p('muted', 0, 'C#3/5', 0, .4, **P), reels(s, 0, 4, .4), s.n('thud', 2, 2, 'C#2', .5, .5), s.p('low', 2, 'C#2/3', 2, .45, atk=.05, rel=1.2, vib=None)
