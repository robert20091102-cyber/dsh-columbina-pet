"""B01 Nyx／北渠舊泵站  84 BPM  D 小調
主音色：管中悶弦 (string)、暖銅共鳴 (copper)。改寫情緒的第三聲：展翼滑音 (wing) 與接住它的左側低弦 (catch)。
兩小節一格，第二小節第三拍後半是半拍空洞。"""
from engine.score import Ch, pitch
ID, DIR, TITLE, PLACE = 'B01', 'B01_Nyx', 'Nyx', '北渠舊泵站'
BPM, KEY, LUFS = 84, 'D 小調', -18.5
COLOURS = ['管中悶弦（悶音撥弦）', '暖銅共鳴（銅管壁）', '展翼滑音／左側低弦']
SPACE = dict(rt=2.4, bright=.45, pre=18, early=((23, .22), (41, .16), (67, .10)), seed=101, modes=((146.8, 1.6, 1.6), (293.7, 1.1, 1.2), (440, .7, 1.)))
CH = dict(
    air=Ch('field', 'bow', -31, rev=.3, gm=None),
    drip=Ch('field', 'drip', -28, pan=.25, rev=.7, gm=None),
    wall=Ch('field', 'modal', -28, pan=-.3, rev=.8, gm=14, mode='pipe', t60=3.5, soft=.05, click=.02),
    sub=Ch('pulse', 'bass', -21.5, rev=.05, gm=38, fc=260, sub=.75, wob=.3, eq=(('lp', 900, 1),)),
    thud=Ch('pulse', 'drum', -24.5, rev=.15, drum=36, t60=.45, drop=1.7, thud=.3),
    tick=Ch('pulse', 'modal', -34, pan=.35, rev=.25, drum=76, mode='nut', t60=.10, click=.5, clickf=4500),
    string=Ch('theme', 'pluck', -20.5, pan=-.12, rev=.30, gm=28, body='ruan', t60=1.5, bright=.42, damp=.7, pos=.12, nail=.10, eq=(('pk', 700, 2, .8), ('lp', 4200, 1))),
    copper=Ch('theme', 'modal', -22.5, pan=.18, rev=.45, gm=11, mode='copper', t60=3.4, soft=.012, click=.05, eq=(('pk', 330, 2.5, .6),)),
    far=Ch('threat', 'modal', -30, pan=.5, rev=1.2, drum=77, mode='pipe', t60=.7, click=.15, eq=(('lp', 1800, 1),)),
    near=Ch('threat', 'modal', -25, pan=-.15, rev=.08, drum=75, mode='pipe', t60=.35, click=.4, clickf=2200),
    wing=Ch('threat', 'bow', -25, pan=.68, rev=.35, gm=40, body='viola', fc=1700, noise=.12, players=2, spread=.12),
    catch=Ch('threat', 'bow', -22.5, pan=-.62, rev=.22, gm=43, body='cello', fc=900, noise=.07, players=2, spread=.15),
)

# 兩小節樂格 (8 拍)，6.5–7 為空洞
a = 'D3/1.5 A3/1 F3/1.5 E3/2.5 r/.5 A2/.5*.7 C3/.5*.8'
a2 = 'D3/1.5 A3/1 F3/1.5 E3/1 D3/1.5*.8 r/.5 C3/1*.7'
b = 'D3/1.5 A3/1 F3/1.5 E3/1 F3/1.5 r/.5 D3/.5*.7 F3/.5*.8'
c = 'G3/1.5 D4/1 Bb3/1.5 A3/2.5 r/.5 F3/.5*.7 E3/.5*.8'
d = 'E3/1.5 A3/1 G3/1.5 E3/2.5 r/.5 C#3/1*.8'
e = 'F3/1.5 C4/1 A3/1.5 G3/1 F3/1.5*.8 r/.5 E3/1*.7'
sp1 = 'D3/1 r/2 A3/1*.7 r/1.5 F3/1*.7 r/.5 E3/1*.6'
sp2 = 'r/1.5 D3/1*.8 r/1.5 Bb2/1.5 r/1 F3/1.5*.6'
sp3 = 'G2/1 r/1.5 D3/1*.7 Bb2/3 r/.5 A2/1*.7'
sp4 = 'A2/1.5 E3/1*.7 r/1.5 G3/2.5*.7 r/.5 E3/1*.6'
GAPS = (3, 4, 3, 5, 3, 4, 4, 6)       # 偏心錶針：兩小節 32 個十六分音符的不等分


def ticks(s, bar, vel=.5, shift=0):
    t = 0
    for i, g in enumerate(GAPS[shift:] + GAPS[:shift]):
        if t != 26 and t != 27:
            s.n('tick', bar, t / 4, 'A6' if i % 3 else 'E6', .1, vel * (1 if i % 3 == 0 else .7))
        t += g


def drips(s, bars, every=4):
    for k in range(0, bars, every):
        r = s.rng
        s.n('drip', k, r.uniform(.5, 3), ['D5', 'A5', 'F5'][int(r.integers(3))], 1, .75, pan=r.uniform(-.5, .4))
        s.n('drip', k + every / 2, r.uniform(0, 3.5), ['A5', 'D6'][int(r.integers(2))], 1, .45, pan=r.uniform(-.6, .4))


def bassline(s, bar, root, cut):
    """cut=2 → 八分；cut=4 → 十六分 (同一低音加倍細分)。空洞處不發聲。"""
    if cut == 2:
        pat = [(0, 1), (1.5, .6), (2, .8), (3, .5), (3.5, .6), (4, 1), (5.5, .6), (6, .7), (7.5, .6)]
        ln = .42
    else:
        pat = [(x / 4, (1 if x % 8 == 0 else .72 if x % 4 == 0 else .42 if x % 2 else .55)) for x in range(32) if x not in (26, 27, 7, 15, 21)]
        ln = .2
    for t, v in pat:
        s.p('sub', bar, [(pitch(root), ln, 1, False)], t, .85 * v + .1, atk=.008, rel=.05, vib=None)


def holes(s, bars):
    for k in range(0, bars, 2):
        s.hole(k + 1, 2.5, .5)


def intro(s):
    s.mark(0, '第一滴水敲在空管')
    s.bed('air', [(90, .5, 1., 3), (340, .35, .35, 5), (1500, .8, .10, 4)], pts=((0, .2), (2, .8), (4, 1)))
    s.n('drip', 0, 0, 'D5', 1, 1.0, pan=0)
    s.n('wall', 0, .06, 'D3', 4, .7)
    s.n('drip', 1, 1.5, 'A5', 1, .6, pan=.4)
    s.n('wall', 2, 0, 'A2', 4, .6)
    for i, t in enumerate((4, 4.75, 5.75, 6.5, 8, 8.75, 10, 10.5, 11.5, 12, 12.75, 13.75, 15)):
        s.n('tick', 0, t, 'A6' if i % 3 else 'E6', .1, .3 + .02 * i)
    s.n('string', 1, 0, 'D3', 2, .6)
    s.n('string', 2, 0, 'D3', 2, .65), s.n('string', 2, 1.5, 'A3', 2, .6)
    s.seq('string', 3, 'D3/1 A3/.75 F3/.75 E3/1.5', vel=.75)
    s.n('copper', 2, 0, 'D2', 4, .5)
    s.n('copper', 3, 0, 'A2', 4, .45)
    s.n('far', 1, 2.5, 'D4', 1, .5), s.n('far', 2, 3, 'D4', 1, .6), s.n('near', 3, 3, 'D4', 1, .55)
    s.p('sub', 2, 'D2/3 r/1 D2/2.5 r/1.5', vel=.6, atk=.2, vib=None)


def p1(s):
    s.arc((0, .92), (12, 1), (18, .86), (26, 1.03), (32, .92))
    s.bed('air', [(90, .5, 1., 4), (340, .35, .4, 7), (1500, .8, .22, 5), (5200, .7, .10, 7)])
    drips(s, 32)
    holes(s, 32)
    form = [(a, 'D2'), (a2, 'D2'), (b, 'Bb1'), (d, 'A1'), (a, 'D2'), (a2, 'D2'), (c, 'G1'), (d, 'A1'),
            (sp1, 'D2'), (sp2, 'Bb1'), (sp3, 'G1'), (sp4, 'A1'), (a, 'D2'), (e, 'F1'), (c, 'G1'), (d, 'A1')]
    for i, (m, r) in enumerate(form):
        k = i * 2
        s.seq('string', k, m, vel=.78 if i < 8 or i > 11 else .55)
        if i >= 12:
            s.seq('string', k, m, vel=.34, tr=12, pan=.3)
        bassline(s, k, r, 2)
        ticks(s, k, .5, i % 4)
        s.hits('thud', k, [0, (2, .55), (4, .9), (6, .5)], 'D1', .75)
        if i % 2 and not 8 <= i < 12:       # 灰藍低音說完，暖銅回答
            s.n('copper', k, 0, {'D2': 'D3', 'Bb1': 'Bb2', 'A1': 'A2', 'G1': 'G2', 'F1': 'F2'}[r], 4, .55)
            s.n('copper', k + 1, 0, {'D2': 'A3', 'Bb1': 'F3', 'A1': 'E3', 'G1': 'D3', 'F1': 'C3'}[r], 4, .42)
    s.mark(16, '暖銅把動機放大四倍')
    s.seq('copper', 16, 'D3/6 A3/2*.8 F3/4 E3/4*.8 G3/6 D4/2*.8 Bb3/4 A3/4*.8', vel=.72)
    s.seq('copper', 18, 'A2/4 D3/4 r/4 E3/4', beat=2, vel=.35, pan=-.3)
    # 距離：遠處兩聲敲管，隔一段不固定的時間，近處一聲
    for f, fb, nr, nb in ((2, 1.5, 5, 3.5), (9, 3, 10, 1.75), (13, .5, 15, 3.75), (19, 2.75, 22, 1.5), (25, 1, 26, 3.5), (28, 2.5, 31, 1.75)):
        s.n('far', f, fb, 'D4', 1, .6), s.n('far', f, fb + .5, 'A3', 1, .45)
        s.n('near', nr, nb, 'D3', 1, .8), s.n('near', nr, nb + .25, 'A2', 1, .55)
    for k, q in ((6, 'D2'), (14, 'A2'), (22, 'D2'), (30, 'C#2')):
        s.p('catch', k, [(pitch(q), 5, 1, False)], 1, .42, atk=.9, rel=.6, cresc=(.7, 1))


def trans(s):
    s.mark(0, '展翼')
    s.bed('air', [(90, .5, 1.2, 9), (340, .35, .7, 9), (1500, .8, .25, 9)])
    s.n('thud', 0, 0, 'D1', 1, 1.0), s.n('near', 0, 0, 'D3', 1, 1.0), s.n('copper', 0, 0, 'D2', 4, .9)
    s.p('wing', 0, 'D3/.5 ~D4/1.5 ~A4/2', .5, .85, rel=.4, vib=(25, 6, .6))
    s.p('catch', 1, 'D2/3.5', 0, .95, atk=.03, rel=.5)
    s.n('copper', 1, 0, 'A2', 4, .8), s.n('thud', 1, 0, 'D1', 1, .8)
    for x in range(8):
        s.p('sub', 0, 'D2/.42', x / 2, .55, atk=.008, rel=.05, vib=None)
    for x in range(9):
        s.p('sub', 1, 'D2/.2', x / 4, .6, atk=.008, rel=.05, vib=None)
    s.p('sub', 1, 'D2/.2', 3, .7, atk=.008, rel=.05, vib=None), s.p('sub', 1, 'D2/.2', 3.5, .7, atk=.008, rel=.05, vib=None)
    ticks(s, 0, .55)
    s.n('drip', 0, 1, 'D6', 1, .5), s.n('wall', 0, 0, 'D3', 4, .7), s.n('far', 1, 2.5, 'D4', 1, .6)
    s.seq('string', 1, 'D4/.75 A3/.5 F3/.75 E3/1', 1, .7)


def p2(s):
    s.arc((0, 1), (14, 1.04), (17, .9), (24, 1.05), (32, 1))
    s.bed('air', [(90, .5, 1.1, 5), (340, .35, .6, 7), (1500, .8, .28, 6), (5200, .7, .14, 7)])
    drips(s, 32, 8)
    holes(s, 32)
    dim = 'D4/.75 A3/.5 F3/.75 E3/1 D3/.5 A2/.5*.7 D3/.75 F3/.5 E3/1.25 r/.5 A3/.5*.8 C4/.5*.8'
    dim2 = 'Bb3/.75 F3/.5 D3/.75 E3/1 F3/.5 A3/.5*.7 G3/.75 D3/.5 E3/1.25 r/.5 F3/.5*.8 G3/.5*.8'
    ans = 'D3/1.5 A3/.75 D4/.75 F3/1 E3/1 F3/.5*.7 E3/1 r/.5 C3/.5*.8 A2/.5*.8'
    form = [(a, 'D2'), (dim, 'D2'), (b, 'Bb1'), (dim2, 'Bb1'), (c, 'G1'), (ans, 'D2'), (d, 'A1'), (dim, 'A1'),
            (sp1, 'D2'), (sp4, 'A1'), (e, 'F1'), (dim2, 'Bb1'), (c, 'G1'), (a, 'D2'), (ans, 'Bb1'), (d, 'A1')]
    for i, (m, r) in enumerate(form):
        k = i * 2
        s.seq('string', k, m, vel=.82)
        s.seq('string', k, m, vel=.38, tr=12, pan=.35)
        bassline(s, k, r, 4)
        ticks(s, k, .55, (i * 3) % 8)
        s.hits('thud', k, [0, (1.5, .5), (2.5, .7), (4, 1), (5.75, .45), (7, .6)] if i % 2 else [0, (2.5, .75), (4, .9), (5.5, .5), (6, .6)], 'D1', .85)
        q = {'D2': ('D3', 'A3'), 'Bb1': ('Bb2', 'F3'), 'A1': ('A2', 'E3'), 'G1': ('G2', 'D3'), 'F1': ('F2', 'C3')}[r]
        s.n('copper', k, 0, q[0], 4, .6), s.n('copper', k + 1, 1.5 if i % 3 else 0, q[1], 3, .5)
    s.mark(16, '展翼樂段：右側滑音交給左側低弦')
    # 滑音的起點拍位、長度、間隔都不固定
    for bar, bt, ln, lo, hi, low in ((1, 1.5, 1.5, 'D4', 'D5', 'D2'), (5, .5, 1.25, 'F4', 'D5', 'Bb1'), (8, 2, 2, 'D4', 'Bb4', 'G2'), (14, 3, 1.5, 'E4', 'C#5', 'A1'),
                                     (17, 0, 2.5, 'A3', 'A4', 'D2'), (20, 1, 1.5, 'C4', 'A4', 'F2'), (23, 2.75, 1.25, 'D4', 'F5', 'Bb1'), (26, .5, 2, 'A3', 'D5', 'D2'), (30, 1.75, 1.5, 'E4', 'A4', 'A1')):
        s.p('wing', bar, f'{lo}/.25 ~{hi}/{ln}', bt, .8, atk=.05, rel=.25, cresc=(.6, 1.1), vib=(20, 6, .8))
        s.p('catch', bar, f'{low}/{3.5 if ln < 2 else 4.5}', bt + ln + .25, .9, atk=.04, rel=.5, cresc=(1.1, .6))
    for k in (3, 11, 12, 19, 25, 29):
        s.n('near', k, 3.25 if k % 2 else 1.75, 'D3', 1, .8), s.n('far', k, 0, 'A3', 1, .5)


def out(s):
    s.mark(2, '只剩管壁共振，讓回水的真實聲音進來')
    s.bed('air', [(90, .5, 1., 9), (340, .35, .5, 9), (1500, .8, .08, 9)], pts=((0, 1), (2, .7), (4, .25)))
    s.n('thud', 0, 0, 'D1', 1, .9), s.p('sub', 0, 'D2/3', 0, .7, atk=.01, rel=.8, vib=None), s.p('catch', 0, 'D2/4', 0, .6, atk=.05, rel=1.2, cresc=(1, .5))
    s.seq('string', 0, 'D3/2 A3/2*.85 F3/2*.75 E3/4*.65', vel=.8)
    s.n('copper', 0, 0, 'D2', 8, .75), s.n('copper', 1, 2, 'A2', 8, .55), s.n('copper', 2, 2, 'D3', 8, .5), s.n('copper', 3, 0, 'D2', 8, .35)
    s.n('wall', 1, 0, 'D3', 8, .8), s.n('wall', 2, 0, 'A2', 8, .7), s.n('wall', 3, 0, 'D3', 8, .5)
    for t in (2, 3.25, 5):
        s.n('tick', 0, t, 'E6', .1, .4)
    s.n('drip', 3, 1.5, 'D5', 1, .5)
