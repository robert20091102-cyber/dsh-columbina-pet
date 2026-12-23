"""C01 Nyx／北渠舊泵站  84 BPM  D 小調
同一根乾管貫穿全圖：管子的泛音輪流亮起當持續音。流量錶用 3 4 3 5 3 4 4 6 的不等分走針（與 B01 同一組數字）。
B 沉砂池：同一個五度每四小節往下縮一次。B2 換成風過空管。C 加兩根悶弦。D 只剩錶與呼吸。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C01', 'C01_Nyx', 'Nyx', '北渠舊泵站', '白色偏心流量錶'
BPM, KEY, LUFS = 84, 'D 小調', -19.5
AREAS = dict(A='退水渠底', B='沉砂池', B2='堤上換管線', C='過濾間', D='一階前')
LEAK = 'B01 動機 D–A–F–E 只露前兩音 D–A（C 段第 7、15 小節）'
THEME = '未使用共用記憶點'
NOTES = '乾管泛音為持續音；沉砂池五度逐次縮成四度、三度、二度；岔路為風過空管；精英段兩根悶弦左右對答；整隊段只剩水錶不齊的呼吸。'
SPACE = dict(rt=2.4, bright=.45, pre=18, early=((23, .22), (41, .16), (67, .10)), seed=101, modes=((146.8, 1.6, .5), (293.7, 1.1, .3), (440, .7, .2)))
SPACE_B2 = dict(rt=1.5, bright=.7, pre=30, early=((35, .12), (88, .08)), modes=((146.8, .9, .25),))
CH = dict(
    air=Ch('field', 'bow', -39, rev=.3, gm=None),
    pipe=Ch('field', 'pipeharm', -29, rev=.5, gm=89, parts=(2, 3, 4, 5, 6, 7, 9)),
    drip=Ch('field', 'drip', -33, rev=.7, far=.3, gm=None),
    sub=Ch('low', 'bass', -23.5, rev=.05, gm=38, fc=320, sub=.68, wob=.3, eq=(('lp', 1100, 1),)),
    cel=Ch('low', 'bow', -25, rev=.3, gm=42, body='cello', fc=900, noise=.07, players=2, spread=.15),
    gauge=Ch('tick', 'modal', -33, pan=.30, rev=.25, drum=76, mode='nut', t60=.10, click=.5, clickf=4200),
    pump=Ch('tick', 'felt', -26.5, pan=0, rev=.25, drum=41, t60=.30),
    sand=Ch('drive', 'shaker', -34, rev=.3, drum=70, t60=.11, atk=.03),
    thud=Ch('drive', 'felt', -25, rev=.2, drum=36, t60=.45, drop=1.5),
    wallhit=Ch('drive', 'modal', -30, pan=-.45, rev=.8, drum=61, mode='pipe', t60=.5, click=.1),
    copper=Ch('inner', 'modal', -26, pan=-.35, rev=.5, gm=11, mode='copper', t60=3.0, soft=.012, click=.05, eq=(('pk', 330, 2, .6),)),
    va=Ch('inner', 'bow', -28.5, rev=.45, gm=41, body='viola', fc=1200, noise=.09, players=2, spread=.2),
    strL=Ch('inner', 'mutestr', -25, pan=-.52, rev=.22, gm=28, body='ruan'),
    strR=Ch('inner', 'mutestr', -25.5, pan=.52, rev=.22, gm=28, body='ruan'),
    bcl=Ch('lead', 'bcl', -25, pan=-.32, rev=.5, gm=71, fc=600),
    wind=Ch('lead', 'aircol', -25.5, pan=.3, rev=.6, gm=77),
    leak=Ch('lead', 'pluck', -25, pan=-.2, rev=.5, gm=28, body='ruan', t60=1.8, bright=.4, damp=.7, pos=.12),
    breath=Ch('lead', 'swellnoise', -32, rev=.6, gm=None, bw=.35, res=.55),
)
GAPS = (3, 4, 3, 5, 3, 4, 4, 6)


def gauge(s, bars, vel=.5, every=1, shift=0):
    for b in range(0, bars, 2 * every):
        t = 0
        k = (shift + b // 2) % 8 if every > 1 else 0
        for i, g in enumerate(GAPS[k:] + GAPS[:k]):
            s.n('gauge', b, t / 4, 'A5' if i % 3 else 'E5', .1, vel * (1 if i % 3 == 0 else .66))
            t += g


def pipe(s, bars, vel=.6):
    s.bed('air', [(90, .5, 1., 3), (340, .35, .4, 5), (1500, .8, .12, 4)])
    s.p('pipe', 0, f'D2/{bars * 4}', 0, vel, atk=2.2, rel=1.6, vib=None, swell=0)


def drips(s, bars, every=4):
    r = s.rng
    for k in range(0, bars, every):
        s.n('drip', k, r.uniform(.4, 3), ['D5', 'A4', 'F5'][int(r.integers(3))], 1, .75, pan=r.uniform(-.7, .7))
        s.n('drip', k + every / 2, r.uniform(0, 3.4), ['A5', 'D5'][int(r.integers(2))], 1, .45, pan=r.uniform(-.7, .7))


def A(s):
    pipe(s, 16)
    drips(s, 16)
    gauge(s, 16, .5)
    s.pat('pump', 16, 'X...,...o...,...', 'D3', .62)
    s.p('cel', 0, 'D2/7 r/1 D2/7 r/1 C2/7 r/1 D2/7 r/1 D2/7 r/1 Bb1/7 r/1 C2/7 r/1 D2/7 r/1', 0, .55, atk=.7, rel=1.0, vib=(8, 4, 1))
    s.pat('sand', (4, 16), '........,...o...', 'D7', .5, pans=(-.5, .5))
    s.pat('thud', (8, 16), 'x.........o.....', 'D2', .55)
    s.n('copper', 3, 0, 'D3', 4, .5), s.n('copper', 7, 0, 'A2', 4, .5), s.n('copper', 11, 0, 'F3', 4, .5), s.n('copper', 15, 0, 'A2', 4, .45)
    for b, m in ((2, 'A3/1.5 G3/.5 E3/3 r/1'), (6, 'D3/1 E3/1 F3/2.5 r/1'), (10, 'A3/1.5 C4/.5 G3/3 r/1'), (13, 'F3/1 E3/1.5 D3/3')):
        s.p('bcl', b, m, 1, .62, atk=.12, rel=.35, swell=.3)


def low_B(s):
    roots = ['D2', 'D2', 'C2', 'C2', 'Bb1', 'Bb1', 'A1', 'A1']
    for i, r in enumerate(roots):
        k = i * 2
        for t, d, v in ((0, 1.4, 1), (2.5, .45, .55), (4, .9, .8), (5.5, .45, .5), (6, 1.2, .7)):
            s.p('sub', k, f'{r}/{d}', t, .8 * v, atk=.012, rel=.09, vib=None)
        s.p('cel', k, f'{r}/7.4', 0, .5, atk=.6, rel=.7, vib=(8, 4, 1))


def B(s):
    """沉砂池：D–A 五度 → 四度 → 小三度 → 二度，音程越沉越窄。"""
    pipe(s, 16, .5)
    drips(s, 16, 4)
    gauge(s, 16, .55)
    s.pat('pump', 16, 'X...,...x...,.,.', 'D3', .66)
    s.pat('sand', 16, '..,.o.,...,.x.,.', 'C7', .6, pans=(-.55, .2, .55, -.2))
    s.pat('thud', 16, 'X.....o...x.....|x.....o.....o...', {0: 'D2', 4: 'C2', 8: 'Bb1', 12: 'A1'}, .72)
    for b, top in ((0, 'A3'), (4, 'G3'), (8, 'F3'), (12, 'E3')):
        s.seq('copper', b, f'D3/1.5 {top}/2.5*.85 r/1.5 {top}/1*.6 D3/1.5*.6', vel=.72)
        s.seq('copper', b + 2, f'D3/1.5 {top}/4*.8', vel=.6)
        s.n('wallhit', b + 1, 3.5, 'D4', 1, .5), s.n('wallhit', b + 3, 1.5, 'A3', 1, .4)
    s.pad('va', 0, [(16, 'F3 A3'), (16, 'E3 G3'), (16, 'D3 F3'), (12, 'D3 E3'), (4, 'C#3 E3')], .5, .5, atk=1.2, rel=1.2)
    for b, m in ((3, 'A3/1 G3/1 E3/1.5'), (7, 'G3/1 F3/1 D3/1.5'), (11, 'F3/1 E3/1 C3/1.5'), (14, 'E3/2 F3/1 E3/3')):
        s.p('bcl', b, m, .5, .6, atk=.1, rel=.35, swell=.25)


def B2(s):
    """堤上換管線：風過空管，節拍留給管壁。"""
    s.bed('air', [(260, .5, 1., 5), (700, .4, .6, 7), (2200, .8, .25, 4)], width=1)
    s.p('pipe', 0, 'D2/64', 0, .3, atk=2, rel=1.6, vib=None, swell=0)
    gauge(s, 16, .5)
    s.pat('pump', 16, 'X...,...x...,...', 'D3', .62)
    s.pat('wallhit', 16, '......o.........|..x.......,.....', ['A3', 'D4', 'A3', 'E4'], .6)
    s.pat('thud', (4, 16), 'x.........o.....', {4: 'C2', 8: 'Bb1', 12: 'A1'}, .55)
    s.p('wind', 0, 'A3/3 D4/4 r/1 E4/2 D4/1 A3/4 r/1 | G3/3 C4/4 r/1 D4/2 C4/1 G3/4 r/1 | F3/3 Bb3/3 C4/1 r/1 D4/3 C4/1 A3/3 r/1 | A3/3 E4/4 r/1 D4/2 C4/1 A3/3 r/2',
        0, .7, atk=.45, rel=.7, port=.16, vib=(9, 4.2, .8), swell=.35)
    s.pad('va', 0, [(16, 'A3 r'), (16, 'G3 E3'), (16, 'F3 D3'), (16, 'E3 A2')], .32, .6, atk=1.8, rel=1.4)


def C(s):
    """過濾間：兩根悶弦一問一答，合起來才是完整的十六分。"""
    pipe(s, 16, .45)
    drips(s, 16, 8)
    gauge(s, 16, .6)
    s.pat('pump', 16, 'X...o...x...o...', 'D3', .7)
    ch = ['D3 F3 A3 E3', 'D3 F3 A3 C4', 'Bb2 F3 A3 D3', 'A2 E3 G3 C#3', 'G2 D3 Bb3 F3', 'D3 F3 A3 E3', 'Bb2 F3 A3 D3', 'A2 E3 G3 C#3']
    s.arp('strL', 0, ch, 'A..b.a..A.c..b..|A..b.a..c..b.a..', .82, .3, per=2)
    s.arp('strR', 0, ch, '..c..b.d..b.a..c|..c..b.d.a..b..d', .74, .3, per=2)
    roots = {0: 'D2', 4: 'Bb1', 6: 'A1', 8: 'G1', 10: 'D2', 12: 'Bb1', 14: 'A1'}
    for k in range(0, 16, 2):
        r = roots[max(x for x in roots if x <= k)]
        for t, d, v in ((0, .9, 1), (1.5, .4, .6), (2.5, .4, .5), (3, .8, .75), (4, .9, .95), (5.5, .4, .6), (6, .4, .7), (7, .8, .7)):
            s.p('sub', k, f'{r}/{d}', t, .85 * v, atk=.01, rel=.06, vib=None)
        s.p('cel', k, f'{r}/7.5', 0, .5, atk=.4, rel=.6, vib=(8, 4, 1))
    s.pat('thud', 16, 'X.....x...x..o..|X.....o.x...o.o.', roots, .8)
    s.pat('sand', 16, 'o.,.x.,.o.,.x.,,', 'D7', .65, pans=(-.5, .5, .25, -.25))
    for b in (1, 5, 9, 13):
        s.n('wallhit', b, 2.75, 'D4', 1, .6), s.n('wallhit', b + 1, 1.25, 'A3', 1, .5)
    s.pad('va', 8, [(8, 'G3 Bb3 D4'), (8, 'F3 A3 D4'), (8, 'F3 Bb3 D4'), (8, 'E3 G3 C#4')], .55, .6, atk=.9, rel=.9)
    for b in (0, 4, 8, 12):
        s.n('copper', b, 0, {0: 'D3', 4: 'Bb2', 8: 'G2', 12: 'Bb2'}[b], 4, .6)
    s.seq('leak', 6, 'D3/1.5 A3/2.5', vel=.75), s.seq('leak', 14, 'D3/1.5 A3/2.5', 0, .8)
    s.p('bcl', 2, 'F3/1.5 E3/1 D3/1.5', 2, .55, atk=.1), s.p('bcl', 10, 'A3/1.5 F3/1 E3/2.5', 1, .6, atk=.1)


def D(s):
    """只剩錶和呼吸。"""
    s.bed('air', [(90, .5, 1., 2), (340, .35, .3, 3)])
    s.p('pipe', 0, 'D2/30', 0, .4, atk=1.5, rel=1.4, vib=None, swell=0)
    t = 0
    for i, g in enumerate((4, 5, 3, 7, 4, 6, 3, 9, 5, 4, 8, 6, 4, 10, 6, 8, 12, 8, 12)):
        if t < 122:
            s.n('gauge', 0, t / 4, 'E5' if i % 3 else 'A4', .1, .6 - .012 * i)
        t += g
    s.pat('pump', 8, 'x...............', 'D3', .5)
    for b, bt, ln, p, v in ((0, 1, 3.2, 'D4', .7), (1, 2.5, 2.4, 'A3', .5), (3, .5, 3.6, 'D4', .7), (4, 3, 2.2, 'E4', .45), (6, .75, 4, 'A3', .6)):
        s.n('breath', b, bt, p, ln, v, pan=.35 if p == 'D4' else -.35)
    s.p('cel', 0, 'D2/6', 0, .45, atk=.8, rel=1.5, vib=None), s.p('cel', 4, 'A1/6', 0, .4, atk=.8, rel=1.5, vib=None)
    s.n('drip', 2, 3.2, 'A4', 1, .6, pan=.5), s.n('drip', 6, 2.6, 'D5', 1, .4, pan=-.5)
