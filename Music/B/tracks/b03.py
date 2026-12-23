"""B03 蝕刻官／轉播塔・消磁檔案廳  124 BPM  F♯ 小調
主音色：打字機簧片 (type)、帶笑意的中提琴 (vla)。第三聲：乾鋼琴 (pno)，一階斷奏、二階拖長。
3+3+2 的八分音符。槍＝低而短的點 (dot，鋼琴低音加悶弦，不用槍聲)；刀＝弓毛持續加壓的一劃 (press)。
每八小節的最後兩拍只剩磁帶空轉。"""
from engine.score import Ch, pitch
ID, DIR, TITLE, PLACE = 'B03', 'B03_蝕刻官', '蝕刻官', '轉播塔・消磁檔案廳'
BPM, KEY, LUFS = 124, 'F♯ 小調', -18
COLOURS = ['打字機簧片', '帶笑意的中提琴', '乾鋼琴']
SPACE = dict(rt=.75, bright=.6, pre=6, early=((9, .22), (17, .16), (27, .10)), seed=303)
CH = dict(
    tape=Ch('field', 'bow', -31, rev=.05, gm=None),
    reel=Ch('field', 'burst', -33, rev=.1, gm=None, bw=.35, t60=.05),
    key=Ch('pulse', 'modal', -31, pan=.22, rev=.18, drum=37, mode='lamella', t60=.07, click=.7, clickf=3400, ramp=.0006),
    type=Ch('pulse', 'modal', -27, pan=-.25, rev=.15, gm=12, mode='lamella', t60=.16, click=.4, clickf=2600, ramp=.0006),
    low=Ch('pulse', 'bass', -21, rev=.03, gm=38, fc=420, sub=.6, eq=(('lp', 1500, 1),)),
    kick=Ch('pulse', 'drum', -23.5, rev=.08, drum=36, t60=.28, drop=1.8, thud=.35),
    pno=Ch('theme', 'piano', -21.5, pan=-.10, rev=.16, gm=0, hard=.6),
    vla=Ch('theme', 'bow', -20.5, pan=.16, rev=.24, gm=41, body='viola', fc=2100, noise=.06),
    dot=Ch('threat', 'piano', -23, pan=-.05, rev=.08, gm=0, hard=.45, eq=(('lp', 1600, 1),)),
    press=Ch('threat', 'bow', -24.5, pan=.05, rev=.2, gm=42, body='cello', fc=1900, noise=.12, players=2, spread=.3, grit=.25),
)
L = dict(atk=.025, rel=.10, port=.035, vib=(24, 5.8, .18), scoop=.6, swell=.1, leg=.6)
PROG = ['F#', 'F#', 'D', 'D', 'B', 'B', 'C#', 'C#']
PROG2 = ['F#', 'A', 'D', 'B', 'G#', 'D', 'C#', 'C#']
ROOT = {'F#': 'F#1', 'A': 'A1', 'D': 'D2', 'B': 'B1', 'C#': 'C#2', 'G#': 'G#1'}
TRI = {'F#': ('F#3', 'A3', 'C#4'), 'A': ('A3', 'C#4', 'E4'), 'D': ('D3', 'F#3', 'A3'), 'B': ('B2', 'D3', 'F#3'), 'C#': ('C#3', 'E#3', 'B3'), 'G#': ('G#3', 'B3', 'D4')}
N8 = (0, 1.5, 3)                       # 3+3+2 (以四分音符計)
V1 = 'r/.5 C#5/.5*.8 ~D5/.5 C#5/.5 A4/1*.8 F#4/1 | r/.5 G#4/.5*.7 A4/.5*.8 ~C#5/1.5 B4/1'
V2 = 'A4/.5 F#4/.5*.7 D4/.5 r/.5 F#4/.5*.8 ~A4/1.5 | G#4/.5 A4/.5*.8 ~B4/1 A4/.5 F#4/.5*.8 r/1'
V3 = 'r/.5 F#5/.5 ~E5/.5 D5/.5*.8 B4/1 D5/1*.8 | C#5/.5 B4/.5*.8 ~A4/1.5 F#4/1.5'
V4 = 'G#4/1.5 B4/.5*.8 ~D5/1 C#5/1 | E#4/.5 G#4/.5*.8 B4/.5 r/2.5'          # 第八小節末兩拍讓給磁帶
W1 = 'F#5/.5 E5/.5*.8 C#5/.5 r/.5 A4/.5*.8 ~C#5/1.5 | B4/.5 C#5/.5*.8 ~E5/1 C#5/.5 A4/.5*.8 F#4/1'
W2 = 'D5/1.5 A4/.5*.8 ~F#5/1 E5/1 | D5/.5 C#5/.5*.8 B4/.5 A4/.5*.8 ~B4/2'


def tapebed(s, **k):
    s.bed('tape', [(3800, .8, .55, 6), (1100, .5, .25, 9), (120, .25, .6, 5)], depth=.3, width=.5, **k)


def reels(s, bars, t0=0):
    x = t0
    while x < bars * 4:
        s.n('reel', 0, x, 2600, .1, .55 if int(x * 2) % 3 else .8, pan=.4 * (1 if int(x) % 2 else -1), hum=12)
        x += .5 if s.rng.random() < .8 else .75


def stop8(s, k):
    s.hole(k + 7, 1.97, 1.985, ('pulse', 'theme', 'threat'), .0)      # 提早約 20 毫秒打開，不削到下一拍的起音


def bar332(s, k, h, v, kind=0):
    r = ROOT[h]
    for j, t in enumerate(N8):
        s.p('low', k, f'{r}/{(.55, .55, .4)[j]}', t, v * (1, .85, .7)[j], atk=.008, rel=.05, vib=None)
        s.n('kick', k, t, 'F#1', .3, v * (1, .75, .6)[j])
    if kind:
        s.p('low', k, f'{r}/.25', 2.5, v * .5, atk=.008, rel=.04, vib=None), s.n('kick', k, 3.5, 'F#1', .3, v * .45)
    for i in range(8):
        a = i in (0, 3, 6)
        s.n('type', k, i / 2, TRI[h][i % 3 if kind else (i * 2) % 3], .2, .8 if a else .45, )
        s.n('key', k, i / 2 + (.25 if i % 3 == 1 else 0), 'F#6' if a else 'C#7', .1, .6 if a else .38)
        if kind and i % 2:
            s.n('key', k, i / 2 + .25, 'A6', .1, .3)


def intro(s):
    s.mark(0, '磁帶缺了一段')
    tapebed(s, pts=((0, 1.4), (3, 1), (4, 1))), reels(s, 4)
    for t in (4, 5.5, 7, 8, 8.5, 9.5, 11, 12, 12.5, 13, 13.5, 14):
        s.n('key', 0, t, 'F#6', .1, .5), s.n('type', 0, t, 'F#3' if t < 12 else 'C#3', .2, .5)
    s.n('pno', 1, 0, 'F#2', .3, .7), s.n('pno', 2, 1.5, 'D4', .25, .55), s.n('pno', 2, 1.5, 'C#4', .25, .55), s.p('vla', 2, 'C#5/.5 ~D5/.5 C#5/.5 A4/.75', 2, .5, **L)
    s.n('dot', 0, 0, 'F#1', .4, .8), s.n('dot', 3, 0, 'C#2', .3, .7), s.p('press', 2, 'C#3/3', 3, .4, atk=1., rel=.3, vib=None)
    s.p('low', 2, 'F#1/.5 r/1 F#1/.5', 0, .6, atk=.01, vib=None), s.n('kick', 2, 0, 'F#1', .3, .7), s.n('kick', 3, 0, 'F#1', .3, .7)


def p1(s):
    s.arc((0, .80), (14, .86), (17, .80), (30, .90), (32, .81))
    tapebed(s), reels(s, 32)
    for e in range(0, 32, 8):
        stop8(s, e)
        pr = PROG2 if e == 16 else PROG
        for b in range(8):
            h = pr[b]
            bar332(s, e + b, h, .8, 0)
            q = TRI[h]
            # 乾鋼琴：點在 3+3+2 的縫裡，小二度帶一點壞心眼
            pts = [(0, q[0], .8), (1.5, q[2], .6), (2, q[1], .5)] if b % 2 == 0 else [(.5, q[1], .6), (1.5, q[2], .75), (3, q[0], .6), (3.5, q[1], .45)]
            for t, x, v in pts:
                s.n('pno', e + b, t, x, .22, v), s.n('pno', e + b, t, x, .22, v * .5, ) if t == 0 else None
            if b in (1, 3, 5):
                s.n('pno', e + b, 2.5, 'D5', .18, .5), s.n('pno', e + b, 2.5, 'C#5', .18, .55)
    s.mark(0, '簧片＋鋼琴，中提琴插話'), s.mark(16, '中提琴帶頭')
    for k, q, v in ((2, V2, .66), (6, V4, .66), (8, V1, .78), (10, V2, .75), (12, V3, .8), (14, V4, .76), (16, W1, .82), (18, W2, .8), (20, V2, .74), (22, V4, .76), (24, V1, .8), (26, W2, .8), (28, V3, .84), (30, V4, .8)):
        s.p('vla', k, q, 0, v, **L)
    # 槍：低短的點。刀：一劃持續加壓，兩者各走各的
    for k, ts in ((1, (2.5, 3)), (5, (.5, 1, 2.5)), (9, (3.5,)), (11, (.5, 1)), (13, (2, 2.5, 3.5)), (17, (1, 1.5)), (20, (2.5, 3, 3.5)), (25, (.5, 2.5)), (27, (1, 1.5, 3)), (29, (3, 3.5))):
        for t in ts:
            s.n('dot', k, t, 'F#1' if k % 2 else 'C#2', .16, .85)
    for k, t, q in ((3, 0, 'D3/3.5'), (7, 0, 'C#3/1.8'), (12, .5, 'B2/2 ~C#3/2'), (15, 0, 'E#3/1.8'), (18, 1, 'A3/4'), (22, 0, 'C#3/5.5'), (28, 1.5, 'F#3/3'), (30, 0, 'C#3/5.5')):
        s.p('press', k, q, t, .72, atk=.35, rel=.10, cresc=(.35, 1.2), vib=None)


def trans(s):
    s.mark(0, '長短對調')
    tapebed(s), reels(s, 2)
    for q in ('F#1', 'C#2', 'A2', 'E#3', 'G#3'):
        s.n('pno', 0, 0, q, 7, .8, ped=2.)
    s.n('dot', 0, 0, 'F#1', .3, 1.), s.n('kick', 0, 0, 'F#1', .3, 1.), s.n('kick', 1, 0, 'F#1', .3, .9), s.n('kick', 1, 1.5, 'F#1', .3, .7), s.n('kick', 1, 3, 'F#1', .3, .6)
    s.p('press', 0, 'F#2/3', .5, .85, atk=.3, rel=.08, cresc=(.3, 1.2), vib=None)
    s.p('vla', 1, 'C#5/.25 r/.25 D5/.25 r/.25 C#5/.25 r/.25 A4/.25 A4/.25 r/.25 G#4/.25 F#4/.25 r/.25', 0, .8, atk=.012, rel=.05, vib=None, gate=.8)
    s.p('low', 1, 'F#1/.55 r/.95 F#1/.55 r/.95 C#2/.5', 0, .85, atk=.008, vib=None)
    for i in range(16):
        s.n('key', 0, 2 + i * .375, 'F#6' if i % 3 == 0 else 'C#7', .1, .5), s.n('type', 0, 2 + i * .375, ('F#3', 'A3', 'C#4')[i % 3], .2, .5)


def chop(s, k, h, v, var):
    """弦樂切碎：十六分音符的短弓，重音仍是 3+3+2。"""
    q = TRI[h]
    pat = [0, 1, 2, 0, 2, 1, 0, 1, 2, 0, 1, 2, 1, 0, 2, 1]
    for i in range(16):
        if (i + var * 3) % 8 in (3, 5) and i not in (0, 6, 12):
            continue
        s.p('vla', k, [(pitch(q[pat[i]]) + 12, .25, 1., False)], i / 4, v * (1 if i in (0, 6, 12) else .62), atk=.008, rel=.035, gate=.6, vib=None)


def p2(s):
    s.arc((0, 1), (14, 1.05), (17, .95), (30, 1.06), (32, 1))
    tapebed(s), reels(s, 32)
    # 鋼琴拖長的旋律 (主題 V 的兩倍時值)
    P = [('C#5/4 D5/1.5 C#5/2.5', 'A4/4 F#4/4', 'A4/3 G#4/1 B4/4', 'G#4/4 E#4/2'),
         ('F#5/3 E5/1 C#5/4', 'D5/4 F#5/2 E5/2', 'D5/3 C#5/1 B4/4', 'C#5/4 B4/2'),
         ('E5/3 C#5/3 A4/2', 'B4/4 D5/4', 'B4/2 D5/2 A4/4', 'G#4/3 B4/3'),
         ('F#5/4 G#5/2 A5/2', 'F#5/3 D5/1 A4/4', 'D5/2 E5/2 F#5/4', 'E#5/4 C#5/2')]
    for n, e in enumerate(range(0, 32, 8)):
        stop8(s, e)
        pr = PROG2 if n in (1, 2) else PROG
        for b in range(8):
            h = pr[b]
            bar332(s, e + b, h, .88, 1), chop(s, e + b, h, .62 if n != 2 else .5, b + n)
            if b % 2 == 0:
                q = TRI[h]
                s.n('pno', e + b, 0, ROOT[h], 7, .7, ped=.4), s.n('pno', e + b, 1.5, q[1], 6, .42, ped=.4), s.n('pno', e + b, 3, q[2], 4.5, .42, ped=.4)
        for j, q in enumerate(P[n]):
            s.seq('pno', e + j * 2, q, vel=.85, ped=.5)
            if n == 3:
                s.seq('pno', e + j * 2, q, vel=.5, tr=-12, ped=.4)
    s.mark(0, '鋼琴拖長、弦樂切碎'), s.mark(16, '中提琴偶爾忍不住唱完一句')
    s.p('vla', 21, 'A5/.5 ~B5/.5 A5/.5 F#5/.5 ~D5/1.5', .5, .7, **L), s.p('vla', 29, 'D5/.5 ~F#5/.75 E5/.25 D5/.5 ~B4/1.5', .5, .7, **L)
    for k, ts in ((1, (2.5, 3, 3.5)), (3, (1, 1.5)), (5, (.5, 1, 2.5)), (8, (2, 2.5)), (10, (3, 3.5)), (12, (.5, 1, 1.5)), (17, (2.5, 3)), (19, (.5, 1, 2.5, 3)), (24, (1.5, 2)), (26, (2.5, 3, 3.5)), (28, (.5, 1))):
        for t in ts:
            s.n('dot', k, t, 'F#1' if k % 2 else 'C#2', .16, .95)
    for k, t, q in ((2, 0, 'D3/3.5'), (6, 0, 'C#3/5.5'), (9, 1, 'A3/2 ~B3/2'), (14, 0, 'E#3/5.5'), (18, .5, 'D3/4'), (22, 0, 'C#3/3 ~E#3/2.6'), (27, 0, 'F#3/3.5'), (30, 0, 'G#3/5.5')):
        s.p('press', k, q, t, .8, atk=.35, rel=.10, cresc=(.35, 1.25), vib=None)


def out(s):
    s.mark(3, '證物被按停')
    T_END = 3.45                                      # 第四小節第二拍後，整捲按停
    tapebed(s, pts=((0, 1.2), (T_END - .02, 1.5), (T_END, 0), (9, 0)))
    for i in range(27):
        s.n('reel', 0, i / 2, 2600, .1, .7)
    for b in range(2):
        bar332(s, b, 'F#' if b == 0 else 'D', .75, 0)
    s.p('vla', 0, 'r/.5 C#5/.5*.8 ~D5/.5 C#5/.5 A4/1*.8 F#4/1 | r/.5 G#4/.5*.7 A4/.5*.8 ~F#4/1.5', 0, .75, **L)
    for t, q in ((8, 'F#3'), (9.5, 'C#4'), (11, 'A3'), (12, 'F#3'), (12.5, 'C#4')):
        s.n('pno', 0, t, q, .2, .6), s.n('type', 0, t, 'F#3', .2, .5), s.n('key', 0, t, 'F#6', .1, .5)
    s.n('dot', 2, 0, 'F#1', .3, .7), s.p('press', 2, 'C#3/5.6', 0, .6, atk=.8, rel=.01, cresc=(.3, 1.1), vib=None)
    s.n('key', 3, T_END * 4 - 12, 'F#5', .1, 1.), s.n('key', 3, T_END * 4 - 12, 'B5', .1, .9)
