"""B08 Raven／第五簽字人・風切驗車場  132 BPM  D 多利亞
主音色：機械低音合成器 (arm，D/A 快速交替＝機械左臂)、短促金屬弦 (wire，每五個十六分音符重新起句＝馬尾的慣性)。
第三聲：小提琴 (vn)，一條很穩的長線，帶 D–B 的六度。"""
from engine.score import Ch, pitch
ID, DIR, TITLE, PLACE = 'B08', 'B08_Raven', 'Raven', '第五簽字人・風切驗車場'
BPM, KEY, LUFS = 132, 'D 多利亞', -17.5
COLOURS = ['機械低音合成器', '短促金屬弦', '小提琴長線']
SPACE = dict(rt=1.3, bright=.6, pre=16, early=((19, .16), (43, .13), (88, .10)), seed=808)
TONE = (('hs', 2400, 7.), ('pk', 1700, -3.5, .8), ('pk', 320, -.5, .7), ('pk', 55, -1., .8))     # 中頻讓給對講
CH = dict(
    gust=Ch('field', 'bow', -26, rev=.2, gm=None),
    frame=Ch('field', 'modal', -27, pan=-.4, rev=.7, gm=14, mode='pipe', t60=1.6, soft=.01, click=.1),
    arm=Ch('pulse', 'bass', -20.5, rev=.04, gm=38, fc=620, sub=.45, grit=.25, eq=(('lp', 2600, 1),)),
    kick=Ch('pulse', 'drum', -21.5, rev=.06, drum=36, t60=.32, drop=2., thud=.35),
    servo=Ch('pulse', 'modal', -31, pan=.25, rev=.12, drum=42, mode='nut', t60=.06, click=.7, clickf=5200),
    plate=Ch('pulse', 'modal', -27, pan=-.15, rev=.25, drum=38, mode='plate', t60=.22, click=.6, clickf=2200),
    wire=Ch('theme', 'pluck', -21.5, pan=-.22, rev=.2, gm=25, body='ruan', t60=.7, bright=.85, damp=.35, pos=.08, nail=.22, choke=.16),
    vn=Ch('theme', 'bow', -20.5, pan=.14, rev=.36, gm=40, body='violin', fc=2600, noise=.045),
    six=Ch('theme', 'piano', -25, pan=.05, rev=.35, gm=4, hard=.35),
    slash=Ch('threat', 'burst', -25, rev=.1, gm=None, bw=.7, t60=.14, atk=.03, curve=2.),
    jaw=Ch('threat', 'brass', -22, pan=-.05, rev=.2, gm=62, fc=1500, players=2, spread=.4, growl=.15),
    latch=Ch('threat', 'modal', -26, pan=.3, rev=.2, drum=56, mode='plate', t60=.4, click=.5, clickf=2600),
)
VN = dict(atk=.16, rel=.4, port=.06, vib=(18, 5.4, .5), swell=.15, leg=.88)
ROOT = dict(D=('D2', 'A2'), G=('G1', 'D2'), A=('A1', 'E2'), C=('C2', 'G2'), F=('F1', 'C2'))
WIRE = dict(D=('D4', 'A4', 'C5', 'F4', 'A4'), G=('D4', 'G4', 'B4', 'G4', 'D5'), A=('E4', 'A4', 'C5', 'G4', 'A4'), C=('E4', 'G4', 'C5', 'G4', 'D5'), F=('F4', 'A4', 'C5', 'A4', 'E5'))
L1 = 'D5/6 F5/2 | E5/6 C5/2 | D5/3 ~B5/5 | A5/6 r/2'          # D–B：很人性的大六度
L2 = 'A5/6 G5/2 | F5/4 E5/4 | G5/6 B5/2 | A5/7 r/1'
L3 = 'F5/8 | E5/4 D5/4 | B4/3 ~G5/5 | E5/6 r/2'
L4 = 'D5/4 E5/4 | F5/6 A5/2 | B5/5 A5/1 G5/2 | ~D5/7 r/1'


def gust(s, **k):
    s.bed('gust', [(260, .5, .7, 6), (900, .5, .35, 9), (2800, .6, .25, 7), (90, .4, .7, 4)], depth=.8, **k)


def arm(s, k, h, v, dense=True):
    """D–A 快速交替；重音是手臂自己的 3+3+4+3+3 (十六分)。"""
    a, b = ROOT[h]
    hit = (0, 3, 6, 10, 13)
    for i in range(16):
        if not dense and i % 2 and i not in hit:
            continue
        s.p('arm', k, [(pitch(a if i % 2 == 0 else b), .2, 1., False)], i / 4, v * (1 if i in hit else .5), atk=.005, rel=.03, vib=None)


def drums(s, k, v, hats=1.):
    s.hits('kick', k, [0, (1, .55), (2, .9), (3, .55)] + ([(3.5, .5)] if k % 2 else [(2.75, .4)]), 'D1', v)
    s.hits('plate', k, [1, 3] if k % 4 != 3 else [1, 2.75, (3.5, .7)], 'A3', v * .7)
    if hats:
        for i in range(8):
            s.n('servo', k, i / 2 + (.25 if (i * 3 + k) % 8 == 2 else 0), 'D7', .1, .6 * hats * (1 if i % 2 else .6))


def wires(s, k0, prog, v, n=4):
    """每五個十六分重新起句；每四小節歸位一次。"""
    for i in range(n * 16):
        j = i % 5
        if j == 3 and (i // 5) % 3 != 2:
            continue
        w = WIRE[prog[i // 16]]
        s.n('wire', k0, i / 4, w[j], .25, v * (1 if j == 0 else .6 if j in (1, 4) else .45), hum=3)


def intro(s):
    s.mark(0, '驗車場的風切')
    gust(s, pts=((0, .5), (3, 1.2), (4, 1)))
    s.n('frame', 0, 0, 'D4', 2, .7), s.n('frame', 1, 2, 'A3', 2, .6), s.n('latch', 0, 2, 'D4', 1, .5), s.n('latch', 3, 3, 'A3', 1, .6)
    for k in (1, 2, 3):
        arm(s, k, 'D', .4 + .13 * k, k == 3)
    s.hits('kick', 2, [0, 2], 'D1', .6), s.hits('kick', 3, [0, 1, 2, 3], 'D1', .7), wires(s, 2, 'DD', .4, 2), s.p('vn', 2, 'A4/7.5', 0, .5, **VN), s.p('jaw', 0, 'D2/6', 0, .5, atk=.8, rel=.6, vib=None)


def p1(s):
    s.arc((0, .94), (14, 1), (18, .92), (28, 1.05), (32, .95))
    gust(s)
    prog = 'DDGG' 'DCGA' 'DDFC' 'GGAA' 'FFCC' 'GGAA' 'DDGG' 'FCGA'
    busy = {6, 7, 14, 15, 21, 22, 23, 30, 31}                    # 劍氣密集處：高頻打擊讓開
    for k, h in enumerate(prog):
        arm(s, k, h, .8, k % 8 != 7), drums(s, k, .8, 0 if k in busy else 1.)
    for e in range(0, 32, 4):
        wires(s, e, prog[e:e + 4], .72 if e not in (16, 20) else .5)
    s.mark(0, '金屬弦五拍慣性'), s.mark(8, '小提琴長線')
    s.p('vn', 4, 'A4/6 B4/2 | D5/7', 0, .55, **VN)
    for e, q, v in ((8, L1, .78), (16, L3, .8), (24, L2, .8)):
        s.p('vn', e, q, 0, v, **VN)
    for k, a, b in ((2, 'D4', 'B4'), (12, 'D4', 'B4'), (20, 'F4', 'D5'), (26, 'D4', 'B4')):       # 六度
        s.n('six', k, 2, a, 1, .6), s.n('six', k, 3, b, 3, .7)
    for k, ts in ((6, (.5, 1.25, 2, 3.5)), (14, (0, .75, 2.5)), (15, (1, 1.5)), (21, (2.5, 3.25)), (22, (.5, 1, 2.75, 3.5)), (30, (.5, 1.75, 2.5))):
        for i, t in enumerate(ts):
            s.n('slash', k, t, 1500 + 350 * (i % 3), .2, .8)
    for k, q in ((3, 'D2/1 r/.5 D2/.5 A2/1.5'), (11, 'C2/1 r/.5 C2/.5 G2/1.5'), (19, 'G2/1 r/.5 G2/.5 D2/1.5'), (23, 'A2/2 E2/1.5'), (28, 'F2/1 r/.5 F2/.5 C2/1.5')):
        s.p('jaw', k, q, 0, .72, atk=.04, rel=.12, vib=None)
    for k, t in ((1, 3.5), (5, 2.5), (9, 1.5), (13, 3.5), (18, 2.5), (25, 3.5), (29, 1.5)):
        s.n('latch', k, t, 'D4' if k % 2 else 'A3', 1, .7)


def trans(s):
    s.mark(0, '拆成三片')
    gust(s, pts=((0, 1.5), (2, 1)))
    s.n('kick', 0, 0, 'D1', 1, 1.), s.n('latch', 0, 0, 'D3', 1, 1.), s.p('jaw', 0, 'D2/1.5 r/.5 A1/1.5 r/.5 D2/3', 0, .9, atk=.03, rel=.2, vib=None), arm(s, 0, 'D', .75, False), arm(s, 1, 'D', .85)
    for i in range(24):
        q = ('D3 A3 C4 F3', 'D4 A4 C5 F4', 'D5 A5 C6 F5')[i // 8].split()[i % 4]
        s.n('wire', 0, 2 + i / 4, q, .25, .75 * (1 if i % 4 == 0 else .6))
    s.hits('kick', 1, [0, 1, 2, 3], 'D1', .8), s.hits('plate', 1, [1, 3], 'A3', .6), s.p('vn', 0, 'D5/2.5 ~B5/4', 1, .75, **VN), s.n('frame', 0, 0, 'D4', 2, .8)
    s.n('slash', 0, 1.5, 1700, .2, .9), s.n('slash', 1, 2.5, 2100, .2, .8)


def relay(s, k, h, v, order):
    """十六分音符分三片：低、中、高音區接力 (5+5+6)。"""
    w = WIRE[h]
    seg = ((0, 5), (5, 10), (10, 16))
    for z, (a, b) in enumerate(seg):
        o = order[z]
        for i in range(a, b):
            j = i - a
            s.n('wire', k, i / 4, pitch(w[j % 5]) + 12 * (o - 1), .25, v * (1 if j == 0 else .62) * (1, 1, .8)[o], pan=(-.2, .1, .4)[o], hum=3)


def p2(s):
    s.arc((0, 1), (14, 1.05), (17, .95), (28, 1.06), (32, 1))
    gust(s)
    prog = 'DDGG' 'FCGA' 'DDGG' 'FCAA' 'GGDD' 'FFCA' 'DDGG' 'FCGA'
    ords = ((0, 1, 2), (2, 1, 0), (1, 2, 0), (0, 2, 1))
    busy = {5, 6, 7, 13, 14, 20, 21, 29, 30, 31}
    for k, h in enumerate(prog):
        arm(s, k, h, .9), drums(s, k, .9, 0 if k in busy else .8)
        s.hits('kick', k, [(1.5, .45)], 'D1', .9)
        relay(s, k, h, .72 if k // 8 != 2 else .55, ords[(k + k // 8) % 4])
    s.mark(0, '三音區接力'), s.mark(16, '只有小提琴與六度')
    for e, q, v in ((0, L1, .85), (8, L4, .85), (16, L3, .9), (24, L2, .9)):
        s.p('vn', e, q, 0, v, **VN)
    s.p('vn', 24, L1, 0, .5, tr=-12, **VN)
    for k, a, b in ((6, 'D4', 'B4'), (14, 'F4', 'D5'), (17, 'D4', 'B4'), (19, 'F4', 'D5'), (21, 'E4', 'C5'), (30, 'D4', 'B4')):
        s.n('six', k, 2, a, 1, .7), s.n('six', k, 3, b, 3, .8)
    for k, ts in ((5, (.5, 1.25, 2.5)), (6, (0, .75, 2, 3.5)), (13, (1, 1.75, 2.5, 3.25)), (14, (.5, 2)), (20, (1.5, 2.25, 3)), (21, (.5, 1.25, 3.5)), (29, (.5, 1, 2.75)), (30, (0, 1.5, 2.25, 3.5))):
        for i, t in enumerate(ts):
            s.n('slash', k, t, 1500 + 350 * (i % 3), .2, .85)
    for k, q in ((2, 'G2/1 r/.5 G2/.5 D2/1.5'), (7, 'A2/1 r/.5 A2/.5 E2/1.5'), (10, 'G2/1 r/.5 B2/.5 D3/1.5'), (15, 'A2/2 E2/1.5'), (18, 'D2/1 r/.5 D2/.5 A2/1.5'), (23, 'A2/1 r/.5 C3/.5 E3/1.5'), (27, 'G2/1 r/.5 G2/.5 D2/1.5'), (31, 'A2/2 E2/1.5')):
        s.p('jaw', k, q, 0, .82, atk=.04, rel=.12, vib=None)
    for k, t in ((0, 3.5), (4, 1.5), (9, 2.5), (12, 3.5), (16, 0), (22, 2.5), (25, 1.5), (28, 3.5)):
        s.n('latch', k, t, 'D4' if k % 2 else 'A3', 1, .8)


def out(s):
    s.mark(2, '停在開放五度')
    gust(s, pts=((0, 1), (2, 1.2), (5, .3)))
    arm(s, 0, 'D', .75), arm(s, 1, 'D', .6, False), s.hits('kick', 0, [0, 1, 2, 3], 'D1', .8), s.hits('kick', 1, [0, 2], 'D1', .7), s.n('kick', 2, 0, 'D1', 1, .8)
    wires(s, 0, 'DD', .6, 2), s.n('latch', 2, 0, 'D4', 1, .6), s.n('slash', 1, 2.5, 1700, .2, .6)
    s.p('vn', 0, 'D5/4 E5/4 ~A4/7.5', 0, .72, atk=.1, rel=1.6, port=.08, vib=(16, 5.2, .6), cresc=(1, .6)), s.p('jaw', 2, 'D2/6', 0, .5, atk=.1, rel=1.6, vib=None, cresc=(1, .5)), s.p('arm', 2, 'D2/6', 0, .6, atk=.02, rel=1.5, vib=None, cresc=(1, .4))
    s.n('six', 2, 0, 'D3', 8, .6, ped=2.), s.n('six', 2, 0, 'A3', 8, .55, ped=2.), s.n('frame', 2, 0, 'D4', 2, .7), s.n('frame', 3, 0, 'A3', 2, .5)
