"""B11 卡俄斯／山口總調度場  144 BPM  B 小調
六翼：六條兩兩成對的短線，收在三組分軌——脈搏 (合成低弦 a1/a2)、主題 (窄頻銅管 b1/b2)、威脅 (輪緣擦聲 c1/c2)。
每小節有一個半拍空缺，六線輪流獨自穿過，其餘全部讓開。空缺位置每小節不同。
雙翼：撤掉四條線，只留 b1/b2 兩股八度反向對衝；低頻更飽、節奏更狠。結尾列車仍未進站。"""
from engine.score import Ch, pitch
ID, DIR, TITLE, PLACE = 'B11', 'B11_卡俄斯', '卡俄斯', '山口總調度場'
BPM, KEY, LUFS = 144, 'B 小調', -17
COLOURS = ['合成低弦', '窄頻銅管', '列車輪緣擦聲']
SPACE = dict(rt=1.8, bright=.5, pre=24, early=((33, .16), (74, .14), (131, .10)), seed=1111)
CH = dict(
    pass_=Ch('field', 'bow', -26.5, rev=.3, gm=None),
    wire=Ch('field', 'modal', -28, pan=-.4, rev=.9, gm=14, mode='pipe', t60=2.2, soft=.01, click=.05),
    kick=Ch('pulse', 'drum', -20.5, rev=.05, drum=36, t60=.30, drop=2.1, thud=.35),
    joint=Ch('pulse', 'modal', -25, rev=.15, drum=38, mode='plate', t60=.16, click=.4, clickf=1800, ramp=.0004),
    floor=Ch('pulse', 'bass', -21, rev=.03, gm=38, fc=420, sub=.65, grit=.15, eq=(('lp', 1500, 1),)),
    a1=Ch('pulse', 'bow', -24, pan=-.42, rev=.12, gm=48, body='cello', fc=1900, noise=.04, grit=.2),
    a2=Ch('pulse', 'bow', -24, pan=.42, rev=.12, gm=48, body='cello', fc=1900, noise=.04, grit=.2),
    b1=Ch('theme', 'brass', -20, pan=-.26, rev=.2, gm=61, fc=2000, mute=.55, players=2, spread=.12),
    b2=Ch('theme', 'brass', -20, pan=.26, rev=.2, gm=61, fc=2000, mute=.55, players=2, spread=.12),
    c1=Ch('threat', 'scrape', -25, pan=-.6, rev=.25, gm=100, rough=29, atk=.1),
    c2=Ch('threat', 'scrape', -25, pan=.6, rev=.25, gm=100, rough=29, atk=.1),
    far=Ch('threat', 'brass', -28, rev=1.2, gm=60, fc=700, mute=.7),
)
PROG = 'BBGA' 'BDEF'
PROG_B = 'EEBB' 'GAFF'
CHD = dict(B=('B1', 'B', 'D', 'F#'), G=('G1', 'G', 'B', 'D'), A=('A1', 'A', 'C#', 'E'), D=('D2', 'D', 'F#', 'A'), E=('E2', 'E', 'G', 'B'), F=('F#1', 'F#', 'A#', 'C#'))
GAP = (2.5, 1.5, 3.5, .5, 3., 1., 2., 3.5, 1.5, .5, 2.5, 3.)              # 半拍空缺位置
LINES = ('a1', 'b1', 'c1', 'a2', 'b2', 'c2')


def note(h, i, o):
    return f'{CHD[h][1 + i % 3]}{o}'


def stab(s, ch, k, t, h, i, v, d=.25):
    if ch[0] == 'a':
        s.p(ch, k, f'{note(h, i, 3)}/{d}', t, v, atk=.008, rel=.04, vib=None, gate=.85)
    elif ch[0] == 'b':
        s.p(ch, k, f'{note(h, i, 4)}/{d}', t, v * 1.3, atk=.012, rel=.07, vib=None, gate=.95)
    else:
        s.n(ch, k, t, note(h, i, 5), max(d, .5), v, hum=3)


def passes(k):
    return LINES[(k * 5) % 6]


def drums(s, k, v, hard=False):
    g = GAP[k % 12]
    ks = [(0, 1), (1.5, .6), (2, .9), (3.25, .5)] if not hard else [(0, 1), (.75, .6), (1.5, .75), (2, 1), (2.75, .6), (3.5, .7)]
    if hard and k % 2:
        ks = [(0, 1), (.5, .55), (1.25, .7), (2, 1), (2.5, .5), (3, .8), (3.75, .55)]
    for t, a in ks:
        if hard or not g - .01 <= t < g + .49:
            s.n('kick', k, t, 'B0', .3, v * a)
    for t in (1, 3):
        if hard or not g - .01 <= t < g + .49:
            s.n('joint', k, t, 'F#3', .3, v * .85), s.n('joint', k, t + .25, 'B3', .3, v * .4)     # 軌縫兩聲
    if hard:
        for i in range(16):
            if i % 4 != 0 and (i * 7 + k) % 5 < 2:
                s.n('joint', k, i / 4, 'D5', .1, v * .28)


def yard(s, **k):
    s.bed('pass_', [(65, .45, 1., 5), (300, .4, .4, 7), (1200, .5, .20, 9), (4500, .7, .16, 6)], depth=.75, **k)


def floor(s, k, h, v, hard=False):
    r, g = CHD[h][0], GAP[k % 12]
    for t in ([0, .5, 1.5, 2, 3, 3.5] if not hard else [x / 2 for x in range(8)]):
        if hard or not g - .01 <= t < g + .49:
            s.p('floor', k, f'{r}/{.42 if not hard else .4}', t, v * (1 if t in (0, 2) else .65), atk=.006, rel=.04, vib=None)


def six(s, k, h, v, far=False):
    """六線：兩兩問答。每條線一小節最多兩個短句。"""
    g, solo = GAP[k % 12], passes(k)
    plan = {'a1': ((0, 0), (.25, 1), (.5, 2)), 'a2': ((2, 2), (2.25, 1), (2.5, 0)), 'b1': ((.75, 0), (1.25, 2)), 'b2': ((2.75, 2), (3.25, 1)), 'c1': ((1, 1),), 'c2': ((3, 2),)}
    if k % 2:
        plan = {'a1': ((1, 0), (1.25, 2), (1.75, 1)), 'a2': ((3, 1), (3.25, 0), (3.75, 2)), 'b1': ((0, 2), (.5, 1)), 'b2': ((2, 0), (2.5, 2)), 'c1': ((1.5, 2),), 'c2': ((3.5, 0),)}
    for ln, pts in plan.items():
        if far and ln[0] != 'b':
            continue
        for t, i in pts:
            if g - .01 <= t < g + .49:
                continue
            stab(s, ln, k, t, h, i + k // 2, v * (1 if t == pts[0][0] else .75), .22 if ln[0] == 'a' else .4)
    stab(s, solo, k, g, h, k, v * 1.1, .4)                               # 唯一穿過空缺的線


def intro(s):
    s.mark(0, '山口的風與遠處的軌道')
    yard(s, pts=((0, .5), (3, 1.2), (4, 1)))
    s.p('far', 0, 'B3/3 ~F#3/4', 1, .6, atk=.6, rel=.8, vib=None), s.n('wire', 0, 0, 'B3', 3, .6), s.n('wire', 1, 2, 'F#4', 3, .5), s.n('c1', 1, 0, 'F#5', 2, .5), s.n('c2', 2, 2, 'D5', 2, .6)
    for k in (2, 3):
        drums(s, k, .5 + .1 * (k - 2)), floor(s, k, 'B' if k == 2 else 'F', .55 + .1 * (k - 2))
    for i, ln in enumerate(LINES):
        stab(s, ln, 3, i * .5 + .5, 'F', i, .55, .3)


def p1(s):
    s.arc((0, .95), (13, 1), (18, .93), (28, 1.05), (32, .96))
    yard(s)
    s.mark(0, '六條短線輪流穿過空缺'), s.mark(12, '拉遠：空拍'), s.mark(16, '另一組和聲')
    gone = (12, 13, 22, 23)                                                # 身法拉遠：只剩遠處銅管與空拍
    for k, h in enumerate(PROG + PROG + PROG_B + PROG):
        if k in gone:
            s.p('far', k, f'{note(h, 0, 4)}/1.5', .5, .8, atk=.15, rel=.5, vib=None)
            if k in (12, 22):
                s.n('kick', k, 0, 'B0', .3, .8), s.p('floor', k, f'{CHD[h][0]}/2', 0, .7, atk=.01, rel=.4, vib=None), s.n('wire', k, 1, 'F#4', 3, .7)
            else:
                stab(s, 'b1', k, 3, h, 0, .55, .4), stab(s, 'b2', k, 3.5, h, 1, .65, .4), s.n('kick', k, 2.5, 'B0', .3, .6)
            continue
        drums(s, k, .8), floor(s, k, h, .8), six(s, k, h, .78 if k not in (14, 24) else .9)
    for k, q in ((4, 'F#4/3 ~D4/3'), (18, 'B4/3 ~G4/4'), (28, 'F#4/3 ~B3/4')):
        s.p('far', k, q, 1, .6, atk=.4, rel=.6, vib=None)
    for k, t, q in ((2, 2, 'B3'), (9, 1, 'D4'), (19, 3, 'E4'), (29, 2, 'F#4')):
        s.n('wire', k, t, q, 3, .5)


def trans(s):
    s.mark(0, '四翼落下')
    yard(s, pts=((0, 1.6), (2, 1)))
    s.n('kick', 0, 0, 'B0', .3, 1.), s.p('floor', 0, 'B1/3', 0, .9, atk=.008, rel=.3, vib=None), s.n('c1', 0, 0, 'F#5', 3, .95), s.n('c2', 0, .5, 'D5', 3, .95)
    for i, (ln, t) in enumerate((('a1', .5), ('a2', 1), ('c1', 1.5), ('c2', 2), ('a1', 2.5), ('a2', 2.75))):
        stab(s, ln, 0, t, 'B', 5 - i, .85 - .08 * i, .3)
    s.p('b1', 0, 'B4/.5 A4/.5 F#4/.5 D4/.5 ~B3/2', 3.5, .9, atk=.02, port=.02, leg=.5, vib=None), s.p('b2', 0, 'B3/.5 D4/.5 F#4/.5 A4/.5 ~B4/2', 3.5, .9, atk=.02, port=.02, leg=.5, vib=None)
    drums(s, 1, .85, True), s.p('floor', 1, 'B1/.4 r/.1 B1/.4 r/.1 B1/.4 r/.1 B1/.4 r/.1 F#1/.4 r/.1 F#1/.4 r/.1 F#1/.4', 0, .85, atk=.006, rel=.03, vib=None), s.n('wire', 0, 0, 'B3', 3, .8)


# 兩股反向：b1 由上往下、b2 由下往上，每小節在八度上交會
def clash(s, k, h, v, var=0):
    """兩股永遠相差八度起步、反向對衝，落在同名音。"""
    r, a, b = (CHD[h][i] for i in (1, 2, 3))
    A = [pitch(f'{r}4') + 12, pitch(f'{r}4') + 7, pitch(f'{a}4') if pitch(f'{a}4') > pitch(f'{r}4') else pitch(f'{a}4') + 12, pitch(f'{r}4')]
    if A[0] > pitch('F#5'):
        A = [x - 12 for x in A]
    lo = [A[3], A[2], A[1], A[0]]
    rh = ((.5, .25, .25, 1), (.75, .25, .5, .5), (.25, .25, .5, 1), (.5, .5, .25, .75))[var % 4]
    for off in (0, 2):
        f = lambda q: [(x, d, 1. if i in (0, 3) else .8, False) for i, (x, d) in enumerate(zip(q, rh))]
        up = (off == 2) ^ (var % 3 == 2)
        s.p('b1', k, f(lo if up else A), off, v, atk=.010, rel=.05, port=.015, leg=.4, vib=None), s.p('b2', k, f(A if up else lo), off, v, tr=-12, atk=.010, rel=.05, port=.015, leg=.4, vib=None)


def p2(s):
    s.arc((0, 1), (14, 1.05), (17, .97), (28, 1.06), (32, 1))
    yard(s)
    s.mark(0, '只剩兩股八度對衝'), s.mark(20, '拉遠再貼近')
    for k, h in enumerate(PROG + PROG_B + PROG + PROG):
        if k in (20, 21):
            s.p('far', k, f'{note(h, 0, 4)}/2', 0 if k == 20 else 1, .9, atk=.1, rel=.5, vib=None)
            if k == 20:
                s.n('kick', k, 0, 'B0', .3, 1.), s.p('floor', k, f'{CHD[h][0]}/3', 0, .85, atk=.008, rel=.4, vib=None), s.n('wire', k, 0, 'D4', 3, .8)
            else:
                s.n('kick', k, 3, 'B0', .3, .8), s.n('kick', k, 3.5, 'B0', .3, .9)
            continue
        drums(s, k, .92, True), floor(s, k, h, .92, True)
        if k % 8 == 3:
            s.p('b1', k, f'{note(h, 0, 4)}/3', 0, .85, tr=0, atk=.02, rel=.2, vib=(12, 5, .5)), s.p('b2', k, f'{note(h, 0, 4)}/3', 0, .85, tr=-12, atk=.02, rel=.2, vib=(12, 5, .5))
        else:
            clash(s, k, h, .85, k + k // 8)
    for k, q, d, ch in ((0, 'F#5', 3, 'c1'), (6, 'D5', 2, 'c2'), (11, 'B4', 3, 'c1'), (15, 'F#5', 2, 'c2'), (19, 'G5', 2, 'c1'), (22, 'E5', 2, 'c2'), (26, 'D5', 3, 'c1'), (30, 'F#5', 2, 'c2')):
        s.n(ch, k, 1.5 if k % 2 else 2.5, q, d, .8)
    for k, t, q in ((3, 1, 'B3'), (13, 2, 'E4'), (27, 3, 'F#4')):
        s.n('wire', k, t, q, 3, .5)


def out(s):
    s.mark(1, '列車仍未進站')
    yard(s, pts=((0, 1), (2, 1.3), (4, .9), (7, .3)))
    s.n('kick', 0, 0, 'B0', .3, .9), s.p('floor', 0, 'B1/3', 0, .8, atk=.008, rel=.6, vib=None), s.p('b1', 0, 'B4/.5 F#4/.5 D4/1.5', 0, .75, atk=.012, rel=.4, port=.015, leg=.4, vib=None), s.p('b2', 0, 'B3/.5 D4/.5 F#4/1.5', 0, .75, atk=.012, rel=.4, port=.015, leg=.4, vib=None)
    for t, v in ((4, .55), (4.25, .35), (7, .45), (7.25, .3), (9.75, .35), (10, .22), (12.75, .25), (13, .16)):
        s.n('joint', 0, t, 'F#3' if t % 1 in (0, .75) else 'B3', .3, v)
    s.n('c1', 1, 1, 'F#5', 5, .5), s.n('c2', 2, 2, 'C#5', 6, .4), s.p('far', 1, 'F#4/4 ~E4/6', 2, .7, atk=.8, rel=1.6, vib=None, cresc=(.6, 1)), s.n('wire', 1, 0, 'B3', 3, .7), s.n('wire', 3, 0, 'C#4', 3, .5)
