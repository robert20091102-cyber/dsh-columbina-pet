"""C05 墨竹／茶山引水閘・聽竹別院  96 BPM  E 羽調式（E G A B D）
灌水聲的音高 (E5 B4 A4) 先由水滴說出，下一小節由簫接走。雨廊兩端木頭互答，左問右答。只用五聲。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C05', 'C05_Bamboo', '墨竹', '茶山引水閘・聽竹別院', '兩座錯開半個屋身的木閘樓'
BPM, KEY, LUFS = 96, 'E 羽調式（E G A B D）', -20
AREAS = dict(A='枯渠茶埂', B='雨廊對渡', B2='借山水道', C='曬茶坪', D='別院門前')
LEAK = 'B05 洞簫回氣句 G–A–E（C 段第 8、16 小節，D 段末只留 G–A）'
THEME = '未使用共用記憶點'
NOTES = '水的音高交給簫；雨廊木頭左右互答；岔路旋律改在低音區向下逆行；曬茶坪音域由一個八度打開到四個八度；進別院前最後一小節全空，留一口氣。'
SPACE = dict(rt=1.8, bright=.55, pre=24, early=((17, .15), (38, .12), (59, .08)), seed=505)
SPACE_B2 = dict(rt=2.6, bright=.3, pre=9, early=((9, .26), (21, .2), (34, .14)))
SPACE_C = None
CH = dict(
    leaf=Ch('field', 'bow', -37, rev=.2, gm=None),
    pail=Ch('field', 'drip', -30.5, rev=.6, far=.2, gm=13, ring=.2, t60=.2),
    qh=Ch('field', 'pluck', -28, pan=-.25, rev=.55, gm=107, body='qin', harm=2, t60=3.2, bright=.5, damp=.5, nail=.05),
    qlow=Ch('low', 'pluck', -23, rev=.2, gm=107, body='qin', t60=2.8, bright=.4, damp=.6, nail=.08),
    gung=Ch('low', 'bow', -28.5, rev=.25, gm=43, body='cello', fc=700, noise=.08),
    wL=Ch('tick', 'modal', -26.5, pan=-.55, rev=.35, drum=76, mode='bamboo', t60=.16, click=.15, clickf=1600),
    wR=Ch('tick', 'modal', -26.5, pan=.55, rev=.35, drum=77, mode='bamboo', t60=.16, click=.15, clickf=1600),
    gu=Ch('drive', 'felt', -24.5, rev=.3, drum=41, t60=.5, drop=1.35),
    rice=Ch('drive', 'shaker', -34, rev=.25, drum=70, t60=.12, atk=.04),
    ruan=Ch('drive', 'pluck', -25, pan=.2, rev=.25, gm=106, body='ruan', t60=1.0, bright=.5, damp=.6, nail=.12),
    sheng=Ch('inner', 'reed', -29, rev=.4, gm=20, body='sheng', fc=800),
    silk=Ch('inner', 'bow', -28, rev=.45, gm=48, body='viola', fc=1300, noise=.07, players=4, spread=.7),
    xiao=Ch('lead', 'xiao', -24, pan=.28, rev=.5, gm=77, breath=.15, edge=.45, eq=(('pk', 2600, -2, .6),)),
    qin=Ch('lead', 'pluck', -24.5, pan=-.3, rev=.35, gm=107, body='qin', t60=3.2, bright=.48, damp=.45, nail=.10, beat=2),
)
S = dict(atk=.11, rel=.34, port=.07, vib=(15, 4.8, .45), scoop=.35, swell=.25)
SL = {**S, 'atk': .16, 'rel': .45}


def leaf(s, v=1., **k):
    s.bed('leaf', [(420, .6, .5 * v, 5), (2600, .7, .5 * v, 6), (6200, .6, .35 * v, 7), (150, .5, .5, 4)], depth=.75, **k)


def pail(s, b, t, v=.6, seq=('E5', 'B4', 'A4')):
    """一桶水滿起來：同一串音高由低疏到高密。"""
    for i, q in enumerate(seq):
        s.n('pail', b, t + i * (1.5 if i < 2 else 1.25), q, 1, v * (1 - .12 * i), pan=(-.5, .1, .5)[i % 3])


def A(s):
    leaf(s)
    s.pat('wL', 16, 'x.......o.......|x...........o...', ['E4', 'B3'], .5), s.pat('wR', 16, '......o.....o...|....o.....o.....', ['G4', 'A4'], .45)
    for b, r in zip(range(0, 16, 2), ('E2', 'E2', 'G2', 'A2', 'E2', 'D2', 'A2', 'B1')):
        s.n('qlow', b, 0, r, 4, .75), s.n('qlow', b, 3, r, 1, .4), s.n('qlow', b + 1, 1.5, {'E2': 'B2', 'G2': 'D3', 'A2': 'E3', 'D2': 'A2', 'B1': 'E2'}[r], 2, .5)
    for b in (0, 4, 8, 12):
        pail(s, b, .5, .65, (('E5', 'B4', 'A4'), ('G5', 'D5', 'B4'), ('A5', 'E5', 'D5'), ('B4', 'A4', 'E4'))[b // 4])
    s.p('xiao', 1, 'E5/1.5 B4/1 ~A4/3', 1.5, .55, **S), s.p('xiao', 5, 'G5/1.5 D5/1 ~B4/3', 1.5, .55, **S)
    s.p('xiao', 9, 'A4/1.5 E5/1 ~D5/3', 1.5, .58, **S), s.p('xiao', 13, 'B4/1.5 A4/1 ~E4/3', 1.5, .55, **S)
    s.seq('qh', 3, 'E4/1.5 B4/2.5', 0, .5), s.seq('qh', 7, 'D4/1.5 A4/2.5', 0, .5), s.seq('qh', 11, 'E4/1.5 G4/2.5', 0, .5), s.seq('qh', 15, 'B3/1.5 E4/2.5', 0, .45)
    s.pat('gu', (8, 16), 'x...............|..........o.....', 'E2', .5), s.pat('rice', (4, 16), '........,...o...', 'E7', .45, pans=(-.4, .4))
    s.pad('sheng', 8, [(8, 'E4 B4'), (8, 'D4 A4'), (8, 'E4 A4'), (7, 'E4 B4')], .3, .5, atk=1.2, rel=.8, vib=None)


LOW = [('E2', 'B2'), ('E2', 'B2'), ('G2', 'D3'), ('D2', 'A2'), ('A2', 'E3'), ('G2', 'D3'), ('B1', 'E2'), ('B1', 'B2')]


def low_B(s):
    for i, (a, b) in enumerate(LOW):
        k = i * 2
        for t, q, v in ((0, a, .85), (1.5, b, .5), (2.5, a, .5), (4, b, .7), (5.5, a, .5), (6.5, b, .55)):
            s.n('qlow', k, t, q, 1.5, v)
        s.p('gung', k, f'{a}/7.4', 0, .5, atk=.4, rel=.6, vib=(8, 4, 1))


def B(s):
    """雨廊對渡：左邊敲一句，右邊隔一拍半回一句，句尾交換一個音。"""
    leaf(s)
    for b in range(0, 16, 2):
        q, a = (('E4', 'G4', 'A4'), ('B4', 'A4', 'G4')) if b % 4 == 0 else (('G4', 'A4', 'B4'), ('D5', 'B4', 'A4'))
        for i, t in enumerate((0, .75, 1.5)):
            s.n('wL', b, t, q[i], .2, .68 - .06 * i), s.n('wR', b, t + 2.5, a[i], .2, .62 - .06 * i)
        for i, t in enumerate((0, .75, 1.25, 1.5)):
            s.n('wL', b + 1, t, (q + (a[2],))[i], .2, .66 - .05 * i), s.n('wR', b + 1, t + 2, (a + (q[2],))[i], .2, .6 - .05 * i)
    s.pat('gu', 16, 'X.........o.....|x.....o.....o...', 'E2', .65), s.pat('rice', 16, '..o...,.o...,.o.', 'D7', .5, pans=(-.5, .5))
    sets = {'E2': 'E3 B3 E4 G4', 'G2': 'G3 D4 G4 B4', 'D2': 'D3 A3 D4 A4', 'A2': 'A3 E4 A4 B4', 'B1': 'B3 E4 A4 B4'}
    s.arp('ruan', 0, [sets[a] for a, _ in LOW], 'a..b..c...d...b.|a..c..b.d...c...', .62, .4, per=2, pans=(-.1, .3))
    s.p('xiao', 2, 'B4/1 D5/.5 E5/1.5 ~D5/2 B4/.5 A4/.5 ~G4/2', 0, .6, **S), s.p('xiao', 6, 'A4/1 B4/.5 D5/1.5 ~B4/2 A4/.5 G4/.5 ~A4/2', 0, .6, **S)
    s.p('xiao', 10, 'D5/1 E5/.5 G5/1.5 ~E5/2 D5/.5 B4/.5 ~D5/2', 0, .62, **S), s.p('xiao', 14, 'E5/1 D5/.5 B4/1.5 ~A4/3', 0, .58, **S)
    s.seq('qin', 0, 'E4/1.5 B3/1.5 A3/3', vel=.6), s.seq('qin', 4, 'D4/1.5 B3/1.5 G3/3', vel=.58), s.seq('qin', 8, 'E4/1.5 A3/1.5 B3/3', vel=.6), s.seq('qin', 12, 'B3/1.5 A3/1.5 E3/3', vel=.58)
    s.pad('sheng', 0, [(16, 'E4 B4'), (8, 'D4 B4'), (8, 'D4 A4'), (8, 'E4 A4'), (8, 'D4 B4'), (8, 'E4 A4'), (7.5, 'E4 B4')], .35, .55, atk=.6, rel=.5, vib=None)
    for b in (3, 11):
        pail(s, b, 1, .5)


def B2(s):
    """借山水道：旋律在腳下，從尾巴往前走（雨廊主句的逆行、低一個八度）。"""
    s.bed('leaf', [(190, .5, 1., 5), (520, .4, .7, 7)], width=.7)
    s.pat('wL', 16, 'x...............|........o.......', 'E3', .5), s.pat('wR', 16, '........x.......|..o.........,...', 'B3', .45)
    s.pat('gu', 16, 'x...............|........o.......', 'E2', .5)
    for b in range(0, 16, 2):
        pail(s, b, s.rng.uniform(.2, 1), .55, (('E4', 'G4', 'B4'), ('D4', 'A4', 'E5'))[b // 2 % 2])
    s.p('xiao', 1, 'G3/2 A3/.5 B3/.5 ~D4/2 E4/1.5 D4/.5 ~B3/3', 0, .66, **SL), s.p('xiao', 5, 'A3/2 G3/.5 A3/.5 ~B3/2 D4/1.5 B3/.5 ~A3/3', 0, .64, **SL)
    s.p('xiao', 9, 'D4/2 B3/.5 D4/.5 ~E4/2 G4/1.5 E4/.5 ~D4/3', 0, .66, **SL), s.p('xiao', 13, 'A3/3 B3/1.5 D4/.5 ~E4/3', 0, .62, **SL)
    s.seq('qin', 0, 'A2/3 B2/1.5 E3/1.5', 2, .55), s.seq('qin', 4, 'G2/3 B2/1.5 D3/1.5', 2, .55), s.seq('qin', 8, 'B2/3 A2/1.5 E3/1.5', 2, .55), s.seq('qin', 12, 'E3/3 A2/1.5 B2/1.5', 2, .55)
    s.pad('silk', 0, [(16, 'E3 B3'), (16, 'D3 A3'), (16, 'E3 A3'), (15, 'E3 B3')], .35, .4, atk=1.6, rel=1.4)


def C(s):
    """曬茶坪：前面都擠在一個八度裡，這裡忽然從 E2 開到 E6。"""
    leaf(s, 1.2)
    s.pat('wL', 16, 'x..o....x...o...|x..o..o.........', ['E4', 'G4', 'B4'], .6), s.pat('wR', 16, '......x...o...x.|........x..o..x.', ['A4', 'D5', 'B4'], .58)
    s.pat('gu', 16, 'X.....o.x.....o.|X...o...x..o..o.', {0: 'E2'}, .82), s.pat('rice', 16, 'o.,.x.,.o.,.x.,.', 'E7', .6, pans=(-.55, .55))
    R = ['E2', 'E2', 'G2', 'D2', 'A2', 'G2', 'B1', 'E2']
    sets = {'E2': 'E3 B3 E4 G4 B4', 'G2': 'G3 D4 G4 A4 D5', 'D2': 'D3 A3 D4 G4 A4', 'A2': 'A3 E4 A4 B4 E5', 'B1': 'B3 E4 A4 B4 D5'}
    s.arp('ruan', 0, [sets[r] for r in R], 'A.bc.d.eA.cb.d.c|A.bd.c.eB.dc.e.b', .7, .3, per=2, pans=(-.35, .35, 0))
    for i, r in enumerate(R):
        fifth = {'E2': 'B2', 'G2': 'D3', 'D2': 'A2', 'A2': 'E3', 'B1': 'B2'}[r]
        for t, q, v in ((0, r, .95), (1.5, r, .5), (2, fifth, .6), (3.5, r, .5), (4, r, .85), (5.5, fifth, .55), (6, r, .6), (7, fifth, .6)):
            s.n('qlow', i * 2, t, q, 1.5, v)
        s.p('gung', i * 2, f'{r}/7.5', 0, .6, atk=.3, rel=.5, vib=(8, 4, 1))
    s.pad('silk', 0, [(16, 'E3 B3 G4 E5'), (8, 'G3 D4 B4 D5'), (8, 'D3 A3 G4 D5'), (8, 'E3 A3 B4 E5'), (8, 'G3 D4 B4 G5'), (8, 'E3 B3 A4 E5'), (8, 'E3 B3 G4 B4')], .62, .8, atk=.8, rel=.9)
    s.pad('sheng', 8, [(8, 'E4 A4 E5'), (8, 'D4 G4 D5'), (8, 'E4 A4 B4'), (7.5, 'E4 G4 B4')], .4, .5, atk=.5, rel=.4, vib=None)
    s.p('xiao', 0, 'E5/3 D5/.5 E5/.5 ~G5/3 E5/1 | D5/1.5 B4/.5 ~A4/2.5', 0, .74, **S), s.p('xiao', 7, 'G4/1 A4/1 ~E4/2', 0, .66, **S)
    s.p('xiao', 8, 'E5/1.5 G5/.5 A5/3 G5/1 E5/2 | D5/1 E5/1 ~B4/3', 0, .76, **S), s.p('xiao', 15, 'G4/1 A4/1 ~E4/2', 0, .66, **S)
    s.seq('qin', 4, 'E5/.5 D5/.5 B4/1 A4/.5 G4/.5 E4/2', 0, .66), s.seq('qin', 12, 'E5/.5 G5/.5 E5/1 D5/.5 B4/.5 A4/2', 0, .66)
    s.seq('qh', 2, 'E5/1.5 B5/2.5', 2, .5), s.seq('qh', 10, 'D5/1.5 A5/2.5', 2, .5)


def D(s):
    """雨停。第八小節什麼都不發生，留一口氣。"""
    leaf(s, .7, pts=((0, 1), (5, .8), (7, .15), (7.8, .15), (8, 1)))
    s.pat('wL', (0, 6), 'x...............|................', 'E4', .5), s.pat('wR', (0, 6), '................|x...............', 'B4', .42)
    s.n('qlow', 0, 0, 'E2', 6, .7), s.n('qlow', 2, 0, 'A1', 6, .6), s.n('qlow', 4, 0, 'G2', 6, .55), s.n('qlow', 6, 0, 'E2', 5, .55)
    s.n('pail', 1, 2, 'E5', 1, .6, pan=-.4), s.n('pail', 3, 1, 'B4', 1, .5, pan=.4), s.n('pail', 5, 2.5, 'A4', 1, .4)
    s.seq('qh', 2, 'E4/1.5 B4/2.5', 1, .5), s.seq('qh', 5, 'B4/1.5 E5/2.5', 0, .4)
    s.p('xiao', 3, 'D5/1.5 B4/1 ~A4/3', 1.5, .5, **SL), s.p('xiao', 6, 'G4/1 A4/2', .5, .48, **SL)
    s.pad('silk', 0, [(14, 'E3 B3'), (12, 'D3 A3')], .3, .6, atk=2, rel=1.5)
