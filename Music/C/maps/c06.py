"""C06 翠衡君／懸江水府  88 BPM  G 羽調式（G B♭ C D F）
潮：低阮每三拍一推，笙每四拍一呼，兩者十二拍才重合一次。六道閘＝六個音色輪流接同一個 G4。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C06', 'C06_River', '翠衡君', '懸江水府', '六道直落河床的鉅型閘肋'
BPM, KEY, LUFS = 88, 'G 羽調式（G B♭ C D F）', -20
AREAS = dict(A='退潮船灘', B='沉箱水街', B2='洩洪暗道', C='分洪門闕', D='水府門前')
LEAK = 'B06 大提琴長滑弓的開頭 G–D–C（C 段第 8、16 小節，提高八度、縮成一小節）'
THEME = '未使用共用記憶點'
NOTES = '低阮三拍一推、笙四拍一呼，強弱相位錯開；水街有細小的生活節奏；暗道只留艇弦低音；六個音色輪流接同一個 G。'
SPACE = dict(rt=2.7, bright=.45, pre=28, early=((33, .15), (61, .12), (104, .09)), seed=606)
SPACE_B2 = dict(rt=3.4, bright=.2, pre=12, early=((14, .24), (31, .2), (52, .14)))
CH = dict(
    tide=Ch('field', 'bow', -35, rev=.3, gm=None),
    wave=Ch('field', 'swellnoise', -33, rev=.4, gm=None, bw=.9),
    ruanL=Ch('low', 'pluck', -23, rev=.2, gm=106, body='ruan', t60=2.2, bright=.36, damp=.6, nail=.08),
    keel=Ch('low', 'bow', -25, rev=.25, gm=43, body='cello', fc=650, noise=.09),
    oar=Ch('tick', 'modal', -30, pan=.3, rev=.35, drum=76, mode='wood', t60=.15, click=.12, clickf=1500),
    plank=Ch('tick', 'felt', -29, pan=-.1, rev=.25, drum=41, t60=.28, drop=1.25),
    gate=Ch('drive', 'felt', -24, rev=.35, drum=36, t60=.6, drop=1.35),
    ripple=Ch('drive', 'shaker', -34, rev=.3, drum=70, t60=.14, atk=.05),
    bowl=Ch('drive', 'modal', -29, rev=.35, gm=13, mode='bamboo', t60=.3, click=.1),
    sheng=Ch('inner', 'reed', -27, rev=.4, gm=20, body='sheng', fc=750),
    silk=Ch('inner', 'bow', -27.5, rev=.45, gm=48, body='viola', fc=1200, noise=.07, players=4, spread=.7),
    g1=Ch('lead', 'xiao', -26, pan=-.6, rev=.5, gm=77, breath=.16),
    g2=Ch('lead', 'pluck', -26, pan=-.36, rev=.4, gm=107, body='qin', t60=3, bright=.5, damp=.45),
    g3=Ch('lead', 'reed', -27, pan=-.14, rev=.45, gm=20, body='sheng', fc=1000),
    g4=Ch('lead', 'modal', -26, pan=.14, rev=.55, gm=14, mode='stone', t60=2.2, click=.08),
    g5=Ch('lead', 'bow', -26.5, pan=.36, rev=.45, gm=41, body='viola', fc=1400, noise=.08),
    g6=Ch('lead', 'glass', -28, pan=.6, rev=.6, gm=92, width=.15),
)
G = ('g1', 'g2', 'g3', 'g4', 'g5', 'g6')
STR = ('g2', 'g4')


def sluice(s, bar, beat, step=1.5, v=.6, p='G4', order=(0, 1, 2, 3, 4, 5), ln=1.7):
    """六道閘依次放同一個音，由左到右。"""
    for i, k in enumerate(order):
        c, t = G[k], beat + i * step
        if c in STR:
            s.n(c, bar, t, p, ln, v)
        else:
            s.p(c, bar, f'{p}/{ln}', t, v, atk=.14 if c != 'g6' else .3, rel=.4, vib=(10, 4.8, .5), swell=.4)


def tide(s, bars, v=.6, roots=('G2',), push=3, low='ruanL', breath=4):
    """低阮每 push 拍一推；笙每 breath 拍一呼。"""
    s.bed('tide', [(130, .6, 1., 6), (420, .6, .5, 8), (1900, .7, .16, 5)], width=.9)
    t, i = 0, 0
    if low:
        while t < bars * 4:
            r = roots[int(t // 8) % len(roots)]
            s.n(low, 0, t, r, 2.6, v * (1 if t % 12 == 0 else .72)), s.n(low, 0, t + .5, {'G2': 'D3', 'F2': 'C3', 'C2': 'G2', 'D2': 'A2', 'Bb1': 'F2', 'Eb2': 'Bb2'}[r], 2, v * .45)
            t, i = t + push, i + 1


def breaths(s, bars, ch, v=.5, b0=0):
    """chords 每兩小節一個，切成四拍一次的呼吸。"""
    for b in range(b0, bars):
        c = ch[b // 2 % len(ch)].split()
        for j, n in enumerate(c):
            s.p('sheng', b, f'{n}/3.2', .5, v * (1 if b % 2 == 0 else .8), atk=.9, rel=.5, vib=None, swell=.5, pan=.7 * (2 * j / max(1, len(c) - 1) - 1))


def A(s):
    tide(s, 16, .62, ('G2', 'G2', 'F2', 'G2', 'C2', 'G2', 'F2', 'D2'))
    breaths(s, 16, ['D4 G4', 'D4 G4', 'C4 F4', 'D4 G4', 'C4 G4', 'D4 Bb4', 'C4 F4', 'D4 G4'], .42)
    for b in range(0, 16, 2):
        s.n('wave', b, 1 + b % 3 * .5, 'A5', 5, .6, pan=-.5 if b % 4 else .5)
    s.pat('oar', 16, 'x.......o.....,.|x.........o.....', ['D4', 'G4', 'C4'], .5), s.pat('plank', 16, 'X...............|x.......o.......', 'G2', .5)
    s.pat('gate', (8, 16), 'x...............|........o.......', 'G1', .5), s.pat('ripple', (4, 16), '....,.......o...', 'C7', .45, pans=(-.5, .5))
    sluice(s, 2, 0, 1.5, .5), sluice(s, 10, 0, 1.5, .52, 'G4', (5, 4, 3, 2, 1, 0))
    s.p('g1', 6, 'F4/1 D4/1 ~C4/3', 1, .5, atk=.15, rel=.5), s.p('g5', 14, 'C4/1 D4/1 ~Bb3/3', 1, .5, atk=.15, rel=.5)


LOWS = ['G2', 'G2', 'Bb1', 'F2', 'C2', 'C2', 'D2', 'D2']


def low_B(s):
    for i, r in enumerate(LOWS):
        k = i * 2
        f = {'G2': 'D3', 'F2': 'C3', 'C2': 'G2', 'D2': 'A2', 'Bb1': 'F2'}[r]
        for t, q, v in ((0, r, .9), (1.5, f, .5), (3, r, .65), (4.5, f, .5), (6, r, .75), (7, f, .5)):
            s.n('ruanL', k, t, q, 2, v)
        s.p('keel', k, f'{r}/7.4', 0, .55, atk=.5, rel=.6, vib=(8, 4, 1))


def B(s):
    """沉箱水街：碗、木屐、曬竿——細小的生活節奏，各敲各的，每四小節才對上一次。"""
    tide(s, 16, 0, low=None)
    breaths(s, 16, ['D4 G4 Bb4', 'D4 F4 Bb4', 'D4 F4 Bb4', 'C4 F4 A4', 'C4 G4 Bb4', 'C4 F4 Bb4', 'D4 F4 A4', 'D4 G4 A4'], .5)
    s.pat('oar', 16, 'x...o...x...o.,.', ['D4', 'G4', 'C4', 'G4'], .55), s.pat('plank', 16, 'X.......x.......', 'G2', .55)
    s.pat('bowl', 16, '..o..,.o....o...|....o..,o...,.o.|..o.o......,o...|.o....o...x.x...', ['D5', 'G5', 'C5', 'F5', 'Bb4'], .6, pans=(-.6, .5, -.2, .65, .2))
    s.pat('gate', 16, 'X...............|......o...x.....', {0: 'G1', 4: 'Bb1', 8: 'C2', 12: 'D2'}, .65), s.pat('ripple', 16, '..o...,...o...,.', 'C7', .5, pans=(-.5, .5))
    for b, m in ((0, 'G4/1.5 Bb4/.5 C5/2 D5/1 C5/1 Bb4/1.5'), (8, 'C5/1.5 D5/.5 F5/2 D5/1 C5/1 G4/1.5')):
        s.p('g1', b, m, 1, .6, atk=.1, rel=.35, port=.07, vib=(14, 4.8, .4), scoop=.3)
    s.seq('g2', 4, 'D4/1 F4/.5 G4/1.5 F4/1 D4/2', 1, .6), s.seq('g2', 12, 'A4/1 G4/.5 F4/1.5 D4/1 C4/2', 1, .6)
    sluice(s, 6, 0, 1, .48, 'F4', ln=1.1), sluice(s, 14, 1, 1, .5, 'G4', ln=1.1)
    s.pad('silk', 0, [(16, 'D3 Bb3'), (8, 'D3 Bb3'), (8, 'C3 A3'), (16, 'C3 G3'), (15, 'D3 A3')], .35, .6, atk=1.2, rel=1)


def B2(s):
    """洩洪暗道：只留艇弦低音。上層是兩滴水和一線光。"""
    s.bed('tide', [(100, .5, 1., 5), (260, .4, .7, 7)], width=.6)
    s.pat('oar', 16, 'x...............|........o.......', ['G3', 'D3'], .5), s.pat('plank', 16, 'X...............|x...............', 'G2', .55)
    for b in range(0, 16, 4):
        s.n('wave', b, 0, 'D5', 8, .5, pan=-.3 if b % 8 else .3)
    s.pat('gate', 16, '................|........o.......', 'G1', .5)
    s.p('g5', 3, 'G3/2 F3/1 ~D3/4', 0, .5, atk=.3, rel=.8), s.p('g5', 11, 'C4/2 Bb3/1 ~G3/4', 0, .5, atk=.3, rel=.8)
    s.n('g4', 6, 2, 'G4', 3, .5), s.n('g4', 14, 2, 'D4', 3, .5), s.p('g6', 7, 'D5/6', 0, .35, atk=1.2, rel=1.2)


def C(s):
    """分洪門闕：潮的三拍與四拍疊滿，六個音色兩拍一輪。"""
    R = ('G2', 'G2', 'F2', 'Bb1', 'C2', 'C2', 'D2', 'D2')
    tide(s, 16, .85, R, 1.5)
    for i, r in enumerate(R):
        s.p('keel', i * 2, f'{r}/7.5', 0, .65, atk=.25, rel=.5, vib=(8, 4, 1))
    ch = ['D4 G4 Bb4', 'D4 G4 C5', 'C4 F4 A4', 'D4 F4 Bb4', 'C4 G4 Bb4', 'C4 F4 C5', 'D4 F4 A4', 'D4 G4 A4']
    breaths(s, 16, ch, .62)
    s.pat('oar', 16, 'x.o.x.,.x.o.x.o.', ['D4', 'G4', 'C4'], .6), s.pat('plank', 16, 'X...o...x...o...', 'G2', .6)
    s.pat('gate', 16, 'X.....x.....x...|X.....o...x...x.', {0: 'G1', 4: 'F1', 6: 'Bb1', 8: 'C2', 12: 'D2'}, .85)
    s.pat('ripple', 16, 'o.,.x.,.o.,.x.,.', 'D7', .58, pans=(-.55, .55)), s.pat('bowl', 16, '..x..o..x..o..x.', ['D5', 'G4', 'C5', 'F4', 'Bb4', 'G4'], .6, pans=(-.6, .6, -.3, .3))
    s.pad('silk', 0, [(8, 'G3 D4 G4'), (8, 'G3 C4 G4'), (8, 'F3 C4 A4'), (8, 'F3 Bb3 F4'), (8, 'G3 C4 Bb4'), (8, 'F3 C4 G4'), (8, 'F3 A3 D4'), (7.5, 'G3 A3 D4')], .6, .75, atk=.35, rel=.5)
    sluice(s, 0, 0, 2, .66, ln=2.2), sluice(s, 4, 0, 1, .62, 'F4', ln=1.2), sluice(s, 8, 0, 2, .68, 'G4', (5, 3, 1, 0, 2, 4), 2.2), sluice(s, 12, 0, 1, .64, 'A4', ln=1.2)
    s.p('g5', 7, 'G3/1 ~D4/2 C4/1', 0, .72, atk=.12, rel=.4, port=.12), s.p('g5', 15, 'G3/1 ~D4/2 C4/.8', 0, .72, atk=.12, rel=.4, port=.12)


def D(s):
    """六道閘最後一次放水，第六道不出聲。"""
    s.bed('tide', [(130, .6, 1., 3), (420, .6, .4, 4)], width=.9)
    s.n('ruanL', 0, 0, 'G2', 5, .7), s.n('ruanL', 2, 0, 'F2', 5, .55), s.n('ruanL', 4, 0, 'G2', 5, .6), s.n('ruanL', 6, 0, 'D2', 5, .5)
    s.pat('plank', 8, 'x...............', 'G2', .45), s.pat('oar', 8, '........o.......|................', 'D4', .4)
    s.p('keel', 0, 'G2/7 r/1 F2/7 r/1 G2/7 r/1 D2/5 r/3', 0, .4, atk=1, rel=1, vib=None)
    s.n('wave', 1, 0, 'A5', 6, .6, pan=-.4), s.n('wave', 5, 0, 'A5', 6, .5, pan=.4)
    sluice(s, 1, 0, 3, .5, 'G4', (0, 1, 2, 3, 4), 3)
    s.pad('sheng', 5, [(9, 'D4 G4')], .3, .5, atk=2, rel=1.5, vib=None)
