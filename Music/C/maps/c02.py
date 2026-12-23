"""C02 斗篷女／斷郵高架・風廊轉運庭  108 BPM  C♯ 小調
車窗倒影：上層玻璃的每一句，隔兩拍在另一側以倒影（上下顛倒）回來。下層是膠輪摩擦的擬音合成。"""
from engine.score import Ch, parse, pitch
ID, DIR, TITLE, PLACE, LANDMARK = 'C02', 'C02_Cloak', '斗篷女', '斷郵高架・風廊轉運庭', '被截斷的雙拱雨棚'
BPM, KEY, LUFS = 108, 'C♯ 小調', -19.5
AREAS = dict(A='逆向匝道', B='廢車編組', B2='橋腹回郵道', C='吊索收費口', D='高架盡頭')
MOT = 'r/1.5 G#4/3 A4/.5*.8 F#4/.5'
LEAK = 'B02 一長兩短的風句 G♯–A–F♯，只露第一口（C 段第 7–8、15–16 小節，從弱拍進）'
THEME = '未使用共用記憶點'
NOTES = '玻璃顫音在上、膠輪摩擦在下；岔路改用更短更暗的早期反射；整隊段一個長和弦被截斷兩次。'
SPACE = dict(rt=2.9, bright=.62, pre=26, early=((31, .14), (57, .11), (96, .09)), seed=202)
SPACE_B2 = dict(rt=.75, bright=.22, pre=5, early=((7, .34), (12, .28), (19, .20), (27, .12)))
CH = dict(
    air=Ch('field', 'bow', -38, rev=.3, gm=None),
    haze=Ch('field', 'flag', -31.5, rev=.7, far=.25, gm=92, players=4, spread=.8, air=.09),
    tyre=Ch('low', 'rubber', -26.5, rev=.12, gm=None, eq=(('lp', 2600, 1),)),
    bas=Ch('low', 'bass', -22.5, rev=.04, gm=38, fc=520, sub=.6, eq=(('lp', 1500, 1),)),
    pane=Ch('tick', 'modal', -32.5, pan=-.3, rev=.3, drum=80, mode='nut', t60=.14, click=.25, clickf=5200),
    seam=Ch('tick', 'felt', -28.5, rev=.15, drum=41, t60=.22, drop=1.3),
    kick=Ch('drive', 'felt', -24, rev=.12, drum=36, t60=.36, drop=1.6),
    skid=Ch('drive', 'shaker', -33, rev=.25, drum=70, t60=.10, atk=.035),
    cable=Ch('drive', 'pluck', -26, rev=.35, gm=25, t60=1.1, bright=.6, inh=6e-4, damp=.5),
    vc=Ch('inner', 'bow', -27, rev=.4, gm=48, body='viola', fc=1500, noise=.07, players=4, spread=.55),
    epx=Ch('inner', 'ep', -28, pan=.3, rev=.45, gm=4, t60=2.6),
    glass=Ch('lead', 'glass', -26, pan=-.45, rev=.6, gm=92, width=.25),
    mirror=Ch('lead', 'glass', -29, pan=.55, rev=.8, far=.25, gm=92, width=.2),
    pick=Ch('lead', 'modal', -27.5, pan=.25, rev=.6, gm=9, mode='bell', t60=1.8, soft=.004, click=.03, bright=.7),
)
AXIS = pitch('C#5')


def reflect(ln, axis=AXIS):
    """以主音為鏡面的調式倒影（C♯ 自然小調內）。"""
    sc = [0, 2, 3, 5, 7, 8, 10]

    def deg(m):
        d = int(round(m - axis))
        o, r = divmod(d, 12)
        return o * 7 + min(range(7), key=lambda i: abs(sc[i] - r))
    out = []
    for m, d, v, sl in parse(ln):
        if m is None:
            out.append((None, d, v, sl))
        else:
            k = -deg(m)
            out.append((axis + 12 * (k // 7) + sc[k % 7], d, v * .9, sl))
    return out


def pair(s, bar, ln, vel=.6, beat=0., lag=2., ax=AXIS):
    kw = dict(atk=.18, rel=.6, port=.07, vib=(22, 5.6, .3), swell=.25)
    s.p('glass', bar, ln, beat, vel, **kw)
    s.p('mirror', bar, reflect(ln, ax), beat + lag, vel, **kw)


def base(s, bars, v=.5):
    s.bed('air', [(180, .6, 1., 4), (620, .5, .5, 6), (2600, .7, .16, 5)], width=1)
    s.pat('pane', bars, 'x..o..x...o..,..', ['G#5', 'C#6', 'E5'], v, pans=(-.2, .6, 0))
    s.pat('seam', bars, 'X.......x.......', 'C#2', v + .1)


def tyres(s, bars, roots, vel=.6, pat=((0, 1.6), (2, .7), (3, .8))):
    """膠輪：每拍一次長短不同的摩擦，音高貼著根音。"""
    for b in range(bars):
        r = roots[(b // 2) % len(roots)]
        for t, d in pat:
            s.p('tyre', b, f'{r}/{d}', t, vel * (1 if t == 0 else .7), atk=.09, rel=.12, port=.1, vib=None, swell=.5, pan=.3 if (b + int(t)) % 2 else -.3)


def A(s):
    base(s, 16)
    s.p('haze', 0, 'G#5/30 r/2 G#5/14 F#5/14 r/4', 0, .4, atk=2, rel=1.6, vib=(6, 4, 1)), s.p('haze', 0, 'C#5/30 r/2 E5/14 D#5/14 r/4', 0, .4, atk=2.4, rel=1.6, vib=(6, 4, 1))
    tyres(s, 16, ['C#2', 'C#2', 'A1', 'B1'], .55, ((0, 2.4), (3, .8)))
    for b in range(0, 16, 2):
        r = ['C#2', 'C#2', 'A1', 'B1'][b // 2 % 4]
        s.p('bas', b, f'{r}/1.4', 0, .6, atk=.015, rel=.1, vib=None), s.p('bas', b, f'{r}/.4 r/.5 {r}/.9', 5.5, .45, atk=.015, rel=.1, vib=None)
    s.pat('skid', (4, 16), '....o.......o..,', 'C#7', .5, pans=(-.6, .6))
    s.pat('kick', (8, 16), 'x.........o.....', 'C#2', .5)
    pair(s, 1, 'G#5/1.5 E5/.5 F#5/2', .5), pair(s, 5, 'E5/1.5 D#5/.5 C#5/2.5', .5), pair(s, 9, 'G#5/1 B5/1 A5/.5 G#5/2', .55), pair(s, 13, 'E5/1.5 F#5/.5 D#5/2.5', .5)
    s.pad('vc', 8, [(8, 'E3 G#3'), (8, 'E3 C#4'), (8, 'E3 A3'), (8, 'F#3 B3')], .35, .6, atk=1.5, rel=1.2)
    s.n('epx', 3, 0, 'C#4', 3, .5), s.n('epx', 7, 0, 'B3', 3, .5), s.n('epx', 11, 0, 'G#3', 3, .5), s.n('epx', 15, 0, 'D#4', 3, .5)


ROOTS = ['C#2', 'C#2', 'A1', 'A1', 'F#1', 'F#1', 'G#1', 'B1']


def low_B(s):
    tyres(s, 16, ROOTS, .7)
    for i, r in enumerate(ROOTS):
        for t, d, v in ((0, .8, 1), (1.5, .4, .6), (3, .4, .7), (3.5, .4, .55), (4, .8, .9), (5.5, .4, .6), (6.5, .4, .55), (7, .8, .7)):
            s.p('bas', i * 2, f'{r}/{d}', t, .8 * v, atk=.01, rel=.06, vib=None)


CHB = ['E3 G#3 C#4', 'E3 G#3 B3', 'E3 A3 C#4', 'E3 G#3 C#4', 'F#3 A3 C#4', 'E3 A3 C#4', 'D#3 F#3 C#4', 'D#3 F#3 B3']


def B(s):
    base(s, 16, .55)
    s.pat('kick', 16, 'X.....o...x.....|X.....o..o......', {0: 'C#2', 4: 'A1', 8: 'F#1', 12: 'G#1', 14: 'B1'}, .72)
    s.pat('skid', 16, '..o.x..,..o.x.,.', 'B6', .6, pans=(-.6, .3, .6, -.3))
    s.pad('vc', 0, [(8, c) for c in CHB], .5, .7, atk=.5, rel=.7)
    s.arp('epx', 0, CHB, 'a..b..c...b.....|....c..b........', .6, .8, per=2)
    pair(s, 0, 'G#5/1.5 E5/.5 F#5/1 G#5/1 B5/1.5 A5/.5 G#5/2', .62)
    pair(s, 4, 'E5/1.5 C#5/.5 B4/1 C#5/1 E5/3 r/1', .58)
    pair(s, 8, 'A5/1.5 G#5/.5 F#5/1 E5/1 F#5/1.5 C#5/.5 E5/2', .62)
    pair(s, 12, 'D#5/1.5 F#5/.5 G#5/2 B5/1 A5/1 F#5/2', .6)
    s.pat('cable', (8, 16), '..............x.|........x.......', ['C#4', 'F#4', 'B3', 'D#4'], .45, 1, pans=(.5, -.5))


def B2(s):
    """橋腹：同一條低音，聲音貼近、變暗，玻璃移到低一個八度。"""
    s.bed('air', [(140, .5, 1., 4), (420, .5, .5, 5)], width=.5)
    s.pat('pane', 16, 'x..o..x...o..,..', ['G#4', 'C#5', 'E4'], .5, pans=(-.2, .5, 0))
    s.pat('seam', 16, 'X...,...x...,...', 'C#2', .6)
    s.pat('kick', 16, 'x...........o...', {0: 'C#2', 4: 'A1', 8: 'F#1', 12: 'G#1', 14: 'B1'}, .6)
    s.pat('skid', 16, 'o.,.,.o.,.,.o.,.', 'G#5', .5, pans=(-.35, .35))
    s.arp('cable', 0, CHB, 'a.....c...b.....|..a...b.......c.', .6, .7, per=2, pans=(-.4, .4))
    kw = dict(atk=.12, rel=.3, port=.05, vib=(14, 5.4, .4), swell=.2)
    for b, m in ((1, 'E4/1.5 D#4/.5 C#4/2'), (5, 'C#4/1.5 B3/.5 G#3/2.5'), (9, 'A3/1 C#4/1 E4/.5 D#4/2'), (13, 'D#4/1.5 C#4/.5 B3/3')):
        s.p('glass', b, m, 1, .6, **kw), s.p('mirror', b, reflect(m, pitch('C#4')), 2, .55, **kw)
    s.pad('vc', 0, [(16, 'C#3 E3'), (16, 'C#3 E3'), (16, 'C#3 F#3'), (16, 'D#3 F#3')], .35, .4, atk=1, rel=1)


def C(s):
    """吊索收費口：吊索撥成交錯的十六分，兩條索在第三小節會合。"""
    base(s, 16, .62)
    s.pat('pane', 16, '..,...,...,.,...', ['B5', 'G#5'], .5, pans=(.6, -.6))
    R = {0: 'C#2', 4: 'A1', 6: 'B1', 8: 'F#1', 10: 'A1', 12: 'G#1', 15: 'B1'}
    s.pat('kick', 16, 'X.....x...X...o.|X.....x..ox.....', R, .82)
    s.pat('skid', 16, 'o.x.o.X.o.x.o.X,', 'C#7', .62, pans=(-.55, .55, .2, -.2))
    ch = ['C#3 G#3 C#4 E4', 'C#3 G#3 B3 E4', 'A2 E3 C#4 E4', 'B2 F#3 B3 D#4', 'F#2 C#3 A3 C#4', 'A2 E3 A3 C#4', 'G#2 D#3 B3 D#4', 'G#2 D#3 B3 F#4']
    s.arp('cable', 0, ch, 'A..c..b.d..c.b..|A..c.d..b.c.d.c.', .8, .5, per=2, pans=(-.55, .55, -.3, .3))
    for b in range(0, 16, 2):
        r = R[max(x for x in R if x <= b)]
        for t in (0, 1.5, 2.5, 3, 4, 5.5, 6.5, 7):
            s.p('bas', b, f'{r}/{.7 if t % 4 == 0 else .4}', t, .85 if t % 4 == 0 else .55, atk=.008, rel=.05, vib=None)
    tyres(s, 16, ['C#2', 'C#2', 'A1', 'B1', 'F#1', 'A1', 'G#1', 'G#1'], .75, ((0, .9), (1.5, .8), (3, .8)))
    s.pad('vc', 0, [(8, 'E3 G#3 C#4 D#4'), (8, 'E3 G#3 B3 E4'), (8, 'E3 A3 C#4 E4'), (8, 'F#3 B3 D#4'), (8, 'F#3 A3 C#4 E4'), (8, 'E3 A3 C#4'), (8, 'F#3 B3 D#4'), (8, 'F#3 B3 D#4')], .6, .75, atk=.35, rel=.6, trem=0)
    pair(s, 3, 'G#5/1 F#5/.5 E5/2', .6), pair(s, 11, 'E5/1 C#5/.5 B4/2', .6)
    s.p('glass', 6, MOT, 0, .72, atk=.25, rel=.5), s.seq('pick', 6, MOT, vel=.6), s.p('glass', 14, MOT, 0, .74, atk=.25, rel=.5), s.seq('pick', 14, MOT, vel=.62)


def D(s):
    """長和弦走到高架盡頭，斷在半空；第二次斷得更早。"""
    s.bed('air', [(180, .6, 1., 2), (620, .5, .6, 3), (2600, .7, .2, 3)], width=1)
    s.pat('pane', 8, 'x..o..x...,.....|x.....,.........', ['G#5', 'C#6', 'E5'], .45, pans=(-.2, .6, 0))
    s.pat('seam', 8, 'x...............', 'C#2', .5)
    kw = dict(rel=.02, atk=2.2, swell=0, leg=1)
    for i, n in enumerate(('E3', 'G#3', 'C#4', 'D#4')):
        s.p('vc', 0, f'{n}/14.5', 0, .62, pan=(-.6, .6, -.3, .3)[i], **kw)
        s.p('vc', 4, f'{("E3", "A3", "C#4", "G#4")[i]}/10', 0, .6, pan=(-.6, .6, -.3, .3)[i], **kw)
    s.p('glass', 0, 'G#5/14.5', 0, .5, atk=3, rel=.02, vib=(20, 5.6, 1), swell=0), s.p('mirror', 4, 'E5/10', 0, .5, atk=2.5, rel=.02, vib=(20, 5.6, 1), swell=0)
    s.p('bas', 0, 'C#2/6', 0, .5, atk=.4, rel=.8, vib=None), s.p('bas', 4, 'A1/6', 0, .45, atk=.4, rel=.8, vib=None)
    s.p('tyre', 1, 'C#2/3', 1, .4, atk=1, rel=1, vib=None), s.p('tyre', 6, 'C#2/2', 3, .35, atk=.8, rel=.8, vib=None)
    s.hole(3, 2.5, 1.4, ('inner', 'lead'), .0), s.hole(6, 2, 1.8, ('inner', 'lead'), .0)
