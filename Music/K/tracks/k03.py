"""K03 丙／主城：鑄造井 92 → 山口 144 → 日晷宮 90。
半座鑄環的餘響溶進列車（E♭ 小調與 B 小調的共通音 F♯ A♯ B C♯，即 G♭ B♭ C♭ D♭），抵達窄值班室轉成一枚暖琴（共通音 D E G A）。
山口的 144 以半速 72 靠近，避免接道突然變快。分區停電依序撤：pulse → place → tone，最後只剩 extra 的暖琴。"""
from engine.score import Ch
ID, DIR, TITLE = 'K03', 'K03_丙_主城', '丙／主城'
STOPS = ('倒懸鑄造井', '山口總調度場', '主爐日晷宮')
KEYS, BPMS, BASES = ('E♭ 小調', 'B 小調', 'D 小調'), (92, 144, 90), ('B10', 'B11', 'B12')
EXTRA_ZH = '暖琴：停電時最後留下的一層'
NOTE = '分區停電：每撤一區用 2 小節淡出一軌，順序 pulse → place → tone；extra 留到最後。復電反向加回。'
SPACE = dict(rt=3.0, bright=.42, pre=32, early=((41, .16), (83, .13), (149, .09)), seed=3303)
CH = dict(
    shaft=Ch('place', 'bow', -34, rev=.35, gm=None),
    tunnel=Ch('place', 'airband', -34, rev=.6, bw=40, width=1.),
    ring=Ch('tone', 'modal', -26, rev=.8, mode='bell', t60=6., soft=.03, click=.02, bright=.6, eq=(('lp', 3500, 1),)),
    halo=Ch('tone', 'metal', -28, rev=.6, warp=.8, width=.8, eq=(('lp', 3000, 1),)),
    str_=Ch('tone', 'bow', -28, rev=.45, body='viola', fc=1000, noise=.07, players=3, spread=.8),
    joint=Ch('pulse', 'modal', -29, rev=.25, mode='plate', t60=.16, click=.2, clickf=1500, eq=(('lp', 3000, 1),)),
    kick=Ch('pulse', 'felt', -24, rev=.2, t60=.4, drop=1.5),
    low=Ch('pulse', 'bass', -25, rev=.06, fc=300, sub=.7, eq=(('lp', 1000, 1),)),
    pno=Ch('extra', 'ep', -26, rev=.3, t60=4., bright=.25, rel=.5),
)
P = dict(atk=1.0, rel=1.6, vib=(7, 4, 1), swell=.35)


def bed(s, lo=130):
    s.bed('shaft', [(lo, .4, 1., 4), (lo * 3.2, .5, .5, 5), (1300, .5, .15, 6)], depth=.65)


def h1(s):                                    # 鑄環只剩半座：泛音右半缺席，留下餘響
    bed(s, 90)
    s.n('ring', 0, 0, 'Eb3', 6, .85), s.n('ring', 1, 2, 'Bb3', 6, .6), s.n('ring', 2, 2, 'Gb3', 6, .65)
    s.p('halo', 0, 'Eb3/6', 1, .6, atk=.6, rel=2., vib=None), s.p('halo', 2, 'Gb3/7', 0, .6, atk=1., rel=2., vib=None)
    s.p('str_', 0, 'Bb3/8 Cb4/7', 0, .5, **P), s.p('low', 0, 'Eb2/3 r/1 Eb2/3 r/1 Cb2/6', 0, .55, atk=.05, rel=.8, vib=None), s.n('pno', 3, 0, 'Gb4', 3, .4)


def w1(s):
    bed(s, 120)
    L = {**P, 'atk': 2.2, 'rel': 2.4}
    for t, q, v in ((0.3, 'F#3', .7), (8.6, 'C#4', .5), (15.2, 'B3', .6), (22.8, 'F#4', .5)):
        s.n('ring', 0, t, q, 6, v)
    s.p('halo', 0, 'F#3/14 B2/14', 1, .55, atk=2.2, rel=2.4, vib=None), s.p('str_', 0, 'C#4/14 B3/14', .5, .5, **L), s.p('str_', 1, 'F#3/12 F#3/12', 2, .4, **L)
    for k, m in ((1, 'F#4/5'), (4, 'C#4/6'), (6, 'B3/6')):
        s.p('tunnel', k, m, 0, .6, atk=2., rel=2.2, vib=None, swell=.6)
    for t in (5.1, 5.6, 13.7, 14.2, 21.1, 21.6, 29.4, 29.9):           # 遠處軌縫，成對但間距不等
        s.n('joint', 0, t, 'F#3' if t % 1 < .3 else 'B3', .2, .4)
    s.n('pno', 2, 1, 'C#4', 3, .35), s.n('pno', 6, 2.5, 'B3', 3, .35)


def g1(s):                                    # 144 以半速接近
    s.p('str_', 0, 'B3/8 D4/4 C#4/3.6', 0, .6, **{**P, 'atk': .3}), s.p('str_', 0, 'F#3/8 G3/4 F#3/3.6', 0, .5, **{**P, 'atk': .3}), s.p('halo', 0, 'B2/8', 0, .6, atk=.1, rel=1., vib=None), s.n('ring', 0, 0, 'B3', 5, .5)
    s.p('tunnel', 0, 'F#4/8 ~B4/7', 0, .6, atk=1., rel=.8, vib=None)
    s.hits('kick', 0, [(0, .6), (4, .7), (8, .85), (10, .6), (12, .95), (14, .8), (15, .5)], 'B1', .85)
    s.hits('joint', 0, [2, 2.5, 6, 6.5], 'F#3', .5), s.hits('joint', 2, [1, 1.25, 3, 3.25, 5, 5.25, 7, 7.25], 'F#3', .6), s.p('low', 2, 'B1/1.5 r/.5 B1/1.5 r/.5 G1/1.5 r/.5 F#1/1.6', 0, .7, atk=.015, vib=None), s.n('pno', 0, 2, 'F#4', 3, .35)


def d1(s):                                    # 跳過山口：C♯／B 收到 D，直接亮起暖琴
    s.p('str_', 0, 'B3/3 ~A3/5 A3/7', 0, .5, **P), s.p('str_', 0, 'F#3/8 F3/7', 0, .45, **P), s.p('halo', 0, 'B2/3 ~D3/9', 0, .5, atk=.1, rel=2., vib=None)
    s.seq('pno', 1, 'D4/2 A4/2 F4/3 E4/1 D4/3', 0, .6), s.hits('kick', 2, [(0, .7), (2, .4), (4, .8), (6.5, .5)], 'D2', .75), s.p('low', 2, 'D2/3 r/1 A1/3', 0, .55, atk=.04, rel=.4, vib=None), s.n('ring', 2, 0, 'D3', 6, .5)


def b1(s):
    s.n('ring', 0, 0, 'Bb3', 6, .55), s.n('ring', 2, 0, 'Eb3', 6, .6), s.p('halo', 0, 'Gb3/4 ~Eb3/9', 0, .55, atk=.1, rel=2.2, vib=None), s.p('str_', 0, 'Db4/3 Bb3/10', 0, .45, **P), s.n('pno', 3, 0, 'Eb4', 3, .35), s.p('low', 2, 'Eb2/4', 0, .5, atk=.08, rel=1.5, vib=None)


def h2(s):                                    # 列車遠去：軌縫越來越稀
    bed(s, 110)
    s.p('str_', 0, 'B3/8 A3/7', 0, .55, **{**P, 'atk': .3}), s.p('str_', 0, 'F#3/8 E3/7', 0, .45, **{**P, 'atk': .3}), s.p('low', 0, 'B1/3 r/1 B1/3 r/1 D2/6', 0, .55, atk=.03, rel=.8, vib=None)
    s.hits('joint', 0, [1, (1.25, .6), 5, (5.25, .6), (10, .7), (10.25, .4)], 'F#3', .5), s.p('tunnel', 0, 'B4/7 ~A4/8', 0, .55, atk=.5, rel=2., vib=None), s.n('ring', 0, 0, 'B2', 5, .5), s.n('pno', 3, 0, 'D4', 3, .5)


def w2(s):                                    # 窄值班室：一枚暖琴，間隔像有人在想事情
    bed(s, 160)
    L = {**P, 'atk': 2.2, 'rel': 2.4}
    s.p('str_', 0, 'D3/15 D3/15', .3, .4, **L), s.p('str_', 0, 'A3/15 G3/15', 1, .35, **L), s.p('halo', 2, 'D3/9', 0, .4, atk=2.2, rel=2.4, vib=None), s.p('tunnel', 5, 'A3/6', 0, .4, atk=2., rel=2.2, vib=None)
    for t, q, v in ((.5, 'D4', .6), (3.2, 'A4', .5), (7.6, 'E4', .5), (12.4, 'D4', .5), (16.3, 'G4', .55), (19.1, 'A4', .45), (23.7, 'D4', .5), (28.8, 'E4', .4)):
        s.n('pno', 0, t, q, 3, v)
    s.n('ring', 4, 0, 'D3', 6, .4), s.n('kick', 0, 9.5, 'D2', .5, .3), s.n('kick', 0, 25.3, 'D2', .5, .3)


def g2(s):
    s.seq('pno', 0, 'D4/2 A4/2 F4/3 E4/1 | D4/2 F4/2 A4/2 E4/1.6', 0, .6), s.p('str_', 0, 'D3/8 Bb2/4 A2/3.6', 0, .5, **P), s.p('str_', 0, 'A3/8 G3/4 E3/3.6', 0, .45, **P)
    s.n('ring', 0, 0, 'D3', 6, .55), s.n('ring', 1, 2, 'A3', 6, .4), s.n('ring', 2, 0, 'D4', 6, .5), s.n('ring', 3, 0, 'F4', 6, .4)
    s.hits('kick', 0, [(4, .5), (8, .85), (10, .5), (12, .9), (14.5, .6)], 'D2', .8), s.p('low', 2, 'D2/3 r/1 A1/1.5 r/.5 A1/1.6', 0, .6, atk=.03, vib=None), s.hits('joint', 2, [2, 6], 'A3', .3)


OPEN = {2, 4, 9}


def d2(s):
    s.p('str_', 0, 'D3/14', 0, .45, **P), s.p('str_', 0, 'A3/14', 0, .4, **P), s.seq('pno', 0, 'E4/4 A4/4 D4/5', 1, .5), s.p('tunnel', 1, 'A3/6', 0, .4, atk=1.5, rel=2., vib=None)


def b2(s):
    s.p('str_', 0, 'G3/4 F#3/10', 0, .5, **P), s.p('str_', 0, 'D3/4 B2/10', 0, .45, **P), s.hits('joint', 1, [1, (1.25, .6), (6, .6), (6.25, .35)], 'F#3', .4), s.p('tunnel', 1, 'B4/3 ~F#4/6', 0, .45, atk=1., rel=2., vib=None), s.n('pno', 2, 0, 'B3', 3, .45), s.p('low', 2, 'B1/4', 0, .5, atk=.08, rel=1.5, vib=None)
