"""B07 霜蟬／雪渡斷橋臺  112 BPM  A 羽調式 (A C D E G)
主音色：石磬 (stone)、細弦泛音 (thin)。第三聲：簫的氣音 (air)。
一音在空中延續四拍，下方短句在弱拍連跳三次。折線：不用滑音，起音對準格線。
借力＝薄冰承住一次體重 (ice)，隨即全空一拍。二階偶爾讓整個低頻消失一拍。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'B07', 'B07_霜蟬', '霜蟬', '雪渡斷橋臺'
BPM, KEY, LUFS = 112, 'A 羽調式（A C D E G）', -19
COLOURS = ['石磬', '細弦泛音', '簫的氣音']
SPACE = dict(rt=2.8, bright=.75, pre=34, early=((44, .10), (97, .10), (151, .07)), seed=707)
CH = dict(
    snow=Ch('field', 'bow', -32, rev=.2, gm=None),
    air=Ch('field', 'xiao', -26, pan=-.2, rev=.6, gm=77, breath=.75, edge=.15, eq=(('hp', 300, 2),)),
    drum=Ch('pulse', 'drum', -22.5, rev=.2, drum=36, t60=.5, drop=1.5, thud=.25),
    low=Ch('pulse', 'pluck', -21.5, rev=.15, gm=32, body='bass', t60=1.1, bright=.35, damp=.6, nail=.06),
    sub=Ch('pulse', 'bass', -23, rev=.04, gm=38, fc=180, sub=.85),
    grain=Ch('pulse', 'burst', -34, pan=.2, rev=.15, gm=None, bw=.6, t60=.05),
    stone=Ch('theme', 'modal', -18.5, pan=.14, rev=.40, gm=14, mode='stone', t60=1.4, click=.10, clickf=4200),
    thin=Ch('theme', 'flag', -19.5, pan=-.10, rev=.45, gm=48, players=3, spread=.4, air=.05),
    ice=Ch('threat', 'modal', -23.5, rev=.5, gm=9, mode='stone', t60=2.2, click=.5, clickf=6000),
    crack=Ch('threat', 'burst', -27, rev=.3, gm=None, bw=.9, t60=.10),
    shade=Ch('threat', 'bow', -25, pan=.1, rev=.35, gm=42, body='cello', fc=1000, noise=.10, players=2, spread=.4),
)
H = 1.2                                     # 起音誤差壓到約 1 毫秒：精準的折線
F = dict(atk=.05, rel=.35, port=.012, vib=None, swell=.1, leg=.8)
AIR = dict(atk=.15, rel=.4, port=.03, vib=None, swell=.4)
ROOT = dict(A='A1', C='C2', D='D2', E='E2', G='G1')
UP = dict(A=('A4', 'C5', 'E5'), C=('G4', 'C5', 'D5'), D=('A4', 'D5', 'E5'), E=('G4', 'A4', 'E5'), G=('G4', 'D5', 'E5'))
JUMP = ((1.5, 2.5, 3.5), (.5, 1.5, 3.5), (1.5, 2, 3.5), (.5, 2.5, 3.5))       # 弱拍三跳
LONG = ['E5 D5 G5 E5 | C5 D5 A4 E5', 'G5 E5 A5 G5 | E5 D5 C5 E5', 'A5 G5 D5 E5 | G5 C6 A5 E5', 'D5 E5 C5 D5 | A4 C5 D5 E5']


def snow(s, **k):
    s.bed('snow', [(420, .6, .6, 5), (3200, .6, .40, 7), (8500, .5, .35, 9), (110, .4, .4, 3)], depth=.7, **k)


def longs(s, k, q, v, tr=0):
    s.p('thin', k, ' '.join(f'{x}/4' for x in q.replace('|', ' ').split()), 0, v, tr=tr, **F)


def pulse(s, k, h, v=.75, busy=False):
    r = ROOT[h]
    s.n('drum', k, 0, 'A1', .5, v, hum=H), s.n('low', k, 0, r, 1.5, v, hum=H), s.p('sub', k, f'{r}/1.2', 0, v * .8, atk=.01, vib=None)
    s.n('low', k, 2.5, r, .5, v * .55, hum=H), s.n('drum', k, 2.5, 'A1', .5, v * .55, hum=H)
    if k % 2:
        s.n('low', k, 3, r, .5, v * .6, hum=H)
    if busy:
        s.n('drum', k, 1.5, 'A1', .5, v * .45, hum=H), s.n('low', k, 1.5, r, .5, v * .5, hum=H), s.n('drum', k, 3.75, 'A1', .5, v * .35, hum=H)
        s.p('sub', k, f'{r}/.4', 2.5, v * .6, atk=.01, vib=None)
    for i in range(8):
        s.n('grain', k, i / 2, 7000, .1, .7 if i % 2 else .4, hum=H)


def borrow(s, k, b, q, v=.85):
    """借力：冰面一響，隨即全空一拍。"""
    s.n('ice', k, b, q, 1, v, hum=H), s.n('crack', k, b, 5200, .1, v, hum=H), s.n('crack', k, b + .07, 7400, .1, v * .6, hum=H)
    s.hole(k, b + .5, 1., ('pulse', 'theme', 'field'), .04)


def intro(s):
    s.mark(0, '雪與石磬')
    snow(s, pts=((0, .5), (3, 1), (4, 1)))
    s.n('stone', 0, 0, 'A4', 2, .7, hum=0), s.n('stone', 1, 1.5, 'E5', 1, .5, hum=H), s.n('stone', 1, 2.5, 'D5', 1, .45, hum=H), s.n('stone', 1, 3.5, 'A4', 1, .5, hum=H)
    s.p('air', 0, 'E4/4 G4/3', 2, .5, **AIR), s.p('thin', 2, 'E5/4 D5/3.9', 0, .5, **F)
    s.hits('stone', 3, (1.5, 2.5, 3.5), 'A4', .55, hum=H), s.n('low', 2, 0, 'A1', 2, .6, hum=H), s.n('low', 3, 0, 'A1', 2, .7, hum=H), s.n('drum', 3, 0, 'A1', 1, .6, hum=H), s.n('drum', 2, 0, 'A1', 1, .5, hum=H)


def p1(s):
    s.arc((0, .92), (12, 1), (18, .9), (27, 1.05), (32, .93))
    snow(s)
    prog = 'AADA' 'CDAE' 'AGDA' 'CGDE' 'DDAA' 'CCGE' 'AADA' 'CDGE'
    for k, h in enumerate(prog):
        pulse(s, k, h, .75)
        u = UP[h]
        if k in (15, 23):
            continue
        for i, t in enumerate(JUMP[(k + k // 8) % 4]):
            s.n('stone', k, t, u[(i if k % 3 else 2 - i)], .5, (.62, .72, .85)[i], hum=H)
    s.mark(0, '四拍長音在上、三跳在下'), s.mark(16, '簫的氣音帶過')
    longs(s, 0, LONG[0], .72), longs(s, 8, LONG[1], .74), longs(s, 24, LONG[2], .76)
    longs(s, 16, LONG[3], .5)
    s.p('air', 16, 'A4/3 r/1 G4/3 r/1 E4/3 r/1 A4/2 G4/1 r/1', 0, .8, **AIR), s.p('air', 20, 'C5/3 r/1 D5/3 r/1 G4/3 E4/4', 0, .8, **AIR)
    s.p('air', 5, 'E4/3 G4/2', 1, .55, **AIR), s.p('air', 13, 'D4/3 E4/3', 1, .55, **AIR), s.p('air', 28, 'E4/4 D4/3', 2, .5, **AIR)
    for k, b, q in ((3, 2, 'E5'), (10, 1, 'D5'), (15, 2, 'A5'), (23, 1, 'E5'), (30, 2, 'G5')):
        borrow(s, k, b, q)
    for k, q in ((6, 'A2/4 G2/4'), (13, 'D3/4 C3/4'), (20, 'C3/8'), (26, 'D3/4 A2/3')):
        s.p('shade', k, q, 0, .6, atk=.7, rel=.6, vib=None, trem=9)


def trans(s):
    s.mark(0, '冰面裂開')
    snow(s, pts=((0, 1.8), (1, 1), (2, 1.1)))
    s.n('ice', 0, 0, 'A4', 2, 1., hum=0), s.n('crack', 0, 0, 5200, .1, 1., hum=0), s.n('drum', 0, 0, 'A1', 1, 1., hum=0), s.n('low', 0, 0, 'A1', 2, .9, hum=0)
    s.hole(0, 1, 1, ('pulse', 'theme'), .05)
    for i, q in enumerate('E5 D5 C5 A4 D5 C5 A4 G4 C5 A4 G4 E4'.split()):
        s.n('stone', 1, i / 4, q, .3, .55 + .02 * i, hum=H)
    s.p('thin', 0, 'E5/2 A4/3.8', 2, .75, **F), s.p('shade', 0, 'A2/5.5', 2, .75, atk=.3, rel=.5, vib=None, trem=10)
    for t in (4, 5.5, 6.5, 7):
        s.n('drum', 0, t, 'A1', .5, .75, hum=H), s.n('low', 0, t, 'A1', .5, .7, hum=H)
    s.p('sub', 1, 'A1/3.5', 0, .7, atk=.01, vib=None), s.p('air', 0, 'E4/3', 2, .7, **AIR)


def whirl(s, k, h, v, var):
    """連續小迴旋：四音一圈，方向輪替，最後一拍總是弱拍收。"""
    a, b, c = UP[h]
    up = dict(A='G5', C='E5', D='G5', E='D5', G='A5')[h]
    cell = ([a, b, c, b], [c, up, c, b], [b, c, up, c], [c, b, a, b])
    for i in range(16):
        g = i // 4
        if (g + var) % 4 == 0 and i % 4 != 2:
            continue
        s.n('stone', k, i / 4, cell[(g + var) % 4][i % 4 if var % 2 else 3 - i % 4], .3, v * (1 if i % 4 == 2 else .62), hum=H)


def p2(s):
    s.arc((0, 1), (14, 1.05), (17, .93), (27, 1.06), (32, 1))
    snow(s)
    prog = 'AADA' 'CDAE' 'AGDA' 'CGDE' 'DDAA' 'CCGE' 'AADA' 'CDGE'
    for k, h in enumerate(prog):
        pulse(s, k, h, .85, True)
        if k // 4 != 4:
            whirl(s, k, h, .74, k + k // 8)
        else:
            for i, t in enumerate(JUMP[k % 4]):
                s.n('stone', k, t, UP[h][i], .5, .8, hum=H)
    s.mark(0, '長音落低八度、短音成迴旋'), s.mark(16, '迴旋停，長音獨行')
    for e, q in ((0, LONG[0]), (8, LONG[1]), (16, LONG[3]), (24, LONG[2])):
        longs(s, e, q, .85, -12)
    longs(s, 16, LONG[2], .45), longs(s, 28, 'G5 C6 A5 E5', .4)
    s.p('air', 4, 'E4/3 r/1 A4/3 r/1 G4/3', 1, .7, **AIR), s.p('air', 18, 'A4/3 r/1 G4/2 E4/2', 0, .75, **AIR), s.p('air', 27, 'D5/3 r/1 C5/3 A4/4', 1, .7, **AIR)
    for k, b, q in ((5, 2, 'E5'), (11, 1, 'A5'), (18, 2, 'D5'), (22, 1, 'E5'), (31, 1.5, 'G5')):
        borrow(s, k, b, q, .95)
    for k, b in ((2, 2), (9, 0), (14, 1), (20, 2), (25, 1), (29, 2)):       # 整個低頻消失一拍
        s.hole(k, b, 1, ('pulse',), .0)
    for k, q in ((3, 'A2/4 C3/4'), (8, 'D3/4 G2/4'), (15, 'E3/4 D3/4'), (21, 'C3/4 G2/4'), (28, 'D3/4 E3/4')):
        s.p('shade', k, q, 0, .75, atk=.5, rel=.5, vib=None, trem=10)


def out(s):
    s.mark(1, '雪落進斷橋中間')
    snow(s, pts=((0, 1), (2, 1), (4, .5), (6, .1)))
    s.n('ice', 0, 0, 'A4', 2, .8, hum=0), s.n('low', 0, 0, 'A1', 3, .7, hum=0), s.n('drum', 0, 0, 'A1', 1, .7, hum=0), s.p('thin', 0, 'E5/4 D5/4 A4/5', 0, .6, atk=.05, rel=1.2, port=.012, vib=None, cresc=(1, .4))
    for t, q, v in ((1.5, 'E5', .6), (2.5, 'D5', .55), (3.5, 'A4', .5), (6.5, 'C5', .42), (8.5, 'A4', .36), (11, 'E5', .28), (14, 'A5', .18)):
        s.n('stone', 0, t, q, 1, v, hum=H, t60=2.6)
    s.p('air', 1, 'E4/3 r/1 A3/4', 2, .5, **AIR)
