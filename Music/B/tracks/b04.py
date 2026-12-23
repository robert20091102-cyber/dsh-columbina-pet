"""B04 巨鉗與翼刃／折返線・雙軌拆解月台  104 BPM  B 小調
同一條四小節低音貫穿全曲 (GROUND)。男方：重鋼環拖地的低音銅管 (ring + drag)；女方：三音旋轉高弦 (spin) 與薄片琴 (lam)。
男方壓下時女方讓出中頻，餘尾才切入；每八小節共同落點一次。二階兩人交換音區。"""
from engine.score import Ch, pitch
ID, DIR, TITLE, PLACE = 'B04', 'B04_巨鉗與翼刃', '巨鉗與翼刃', '折返線・雙軌拆解月台'
BPM, KEY, LUFS = 104, 'B 小調', -17.5
COLOURS = ['重鋼環低音銅管（巨鉗）', '旋轉高弦與薄片琴（翼刃）', '鋼環拖地聲']
SPACE = dict(rt=1.7, bright=.5, pre=14, early=((13, .22), (29, .18), (47, .12), (71, .07)), seed=404)
CH = dict(
    yard=Ch('field', 'bow', -30, rev=.3, gm=None),
    rail=Ch('field', 'modal', -28, pan=.4, rev=.7, gm=14, mode='plate', t60=2.6, soft=.02, click=.1),
    gnd=Ch('pulse', 'bass', -20.5, rev=.04, gm=38, fc=420, sub=.6, eq=(('lp', 1400, 1),)),
    gbow=Ch('pulse', 'bow', -25, pan=.05, rev=.15, gm=43, body='bass', fc=800, noise=.05),
    slab=Ch('pulse', 'drum', -22, rev=.18, drum=36, t60=.5, drop=2.0, thud=.4),
    link=Ch('pulse', 'modal', -31, pan=-.3, rev=.2, drum=75, mode='plate', t60=.12, click=.4, clickf=3500),
    ring=Ch('theme', 'brass', -19.5, pan=-.22, rev=.25, gm=58, fc=1300, players=2, spread=.2, growl=.12),
    spin=Ch('theme', 'bow', -22, pan=.32, rev=.35, gm=48, body='violin', fc=2600, noise=.05, players=3, spread=.25),
    lam=Ch('theme', 'modal', -23.5, pan=.42, rev=.4, gm=8, mode='lamella', t60=1.5, click=.15, clickf=3800),
    drag=Ch('threat', 'scrape', -27, pan=-.35, rev=.3, gm=None, rough=13),
    clamp=Ch('threat', 'modal', -25, pan=-.25, rev=.3, drum=56, mode='plate', t60=.9, click=.3, clickf=1500, bright=.6),
    edge=Ch('threat', 'bow', -28, pan=.5, rev=.4, gm=44, body='violin', fc=3000, noise=.10, players=2, spread=.2),
)
# 四小節低音：一、三拍輪流承重
GROUND = [('B1', 0, 1.5, 1), ('B1', 1.5, .5, .6), ('F#2', 2, 1, .7), ('B1', 3, 1, .7),
          ('D2', 4, 1.5, .75), ('D2', 5.5, .5, .55), ('C#2', 6, 2, 1),
          ('G1', 8, 1.5, 1), ('G1', 9.5, .5, .6), ('D2', 10, 1, .7), ('G1', 11, 1, .7),
          ('F#1', 12, 2, .8), ('A#1', 14, 1, 1), ('C#2', 15, 1, .75)]
M1 = 'B2/1.5 r/.5 B2/.5*.7 F#2/1.5 | D3/2.5 C#3/1.5'                     # 男：前兩小節壓下
M1b = 'B2/2 G2/1.5 r/.5 | F#2/3 r/1'
M2 = 'F#2/1 B2/2 C#3/1 | D3/1.5 E3/.5 F#3/2'
M2b = 'E3/1.5 D3/.5 B2/2 | C#3/1 A#2/2.5 r/.5'
CHORD = [('F#5', 'D5', 'B4'), ('A5', 'F#5', 'D5'), ('G5', 'D5', 'B4'), ('F#5', 'C#5', 'A#4')]


def ground(s, k, v=.8, dbl=False):
    for q, t, d, a in GROUND:
        s.p('gnd', k, f'{q}/{d}', t, v * (.45 + .55 * a), atk=.012, rel=.06, vib=None, gate=.86)
        if dbl and d >= 1:
            s.p('gnd', k, f'{q}/.25', t + d - .25, v * .5, atk=.008, rel=.04, vib=None)
    s.p('gbow', k, 'B1/4 D2/2 C#2/2 G1/4 F#1/2 A#1/2', 0, v * .7, atk=.12, rel=.2, port=.1, leg=.55)


def beat(s, k, v=.75, busy=False):
    for b in range(4):
        w = ((0, 1), (2, .6)) if b % 2 == 0 else ((0, .6), (2, 1))
        s.hits('slab', k + b, w, 'B0', v)
        if busy:
            s.hits('slab', k + b, [(1.5, .35), (3.25 if b % 2 else 2.75, .4)], 'B0', v)
        s.hits('link', k + b, [(x + .5, .8 if x % 2 else .5) for x in range(4)] + ([(1.25, .4), (3.75, .4)] if busy else []), 'F#5' if b % 2 else 'D5', .55)


def spin(s, ch, bar, t0, n, chord, v, tr=0, up=False, step=.5, **kw):
    """三音旋轉：八分音符三個一組，重音落點一直換。"""
    q = [chord[(i if not up else -i) % 3] for i in range(n)]
    if ch == 'lam':
        for i, x in enumerate(q):
            s.n('lam', bar, t0 + i * step, x, step, v * (1 if i % 3 == 0 else .68), **kw) if not tr else s.n('lam', bar, t0 + i * step, pitch(x) + tr, step, v * (1 if i % 3 == 0 else .68), **kw)
    else:
        s.p(ch, bar, ' '.join(f'{x}/{step}*{1 if i % 3 == 0 else .72}' for i, x in enumerate(q)), t0, v, tr=tr, atk=.03, rel=.12, port=.025, leg=.45, vib=None, swell=.05, **kw)


def yard(s, **k):
    s.bed('yard', [(70, .5, 1., 5), (260, .3, .4, 7), (3100, .5, .22, 9), (6500, .6, .10, 7)], **k)


def landing(s, bar, v=.9):
    """每八小節唯一一次兩人同落。"""
    s.p('ring', bar, 'B2/1', 0, v, atk=.03, rel=.3)
    s.n('lam', bar, 0, 'B5', 1, v * .8), s.n('lam', bar, 0, 'F#5', 1, v * .6), s.n('clamp', bar, 0, 'B2', 1, v)


def intro(s):
    s.mark(0, '鋼環拖過月台')
    yard(s, pts=((0, .3), (3, 1), (4, 1)))
    s.n('drag', 0, 0, 'B4', 6, .7), s.n('drag', 2, 1, 'A4', 5, .8)
    s.p('ring', 1, 'B1/3 r/1', 0, .5, atk=.5, rel=.6), s.p('ring', 2, 'B1/2 D2/1 C#2/1 | F#2/3 r/1', 0, .65, atk=.2, rel=.4)
    s.n('rail', 0, 2, 'F#4', 4, .6), s.n('rail', 2, 0, 'B3', 4, .6)
    for i, x in enumerate('F#6 D6 B5 F#6 D6 B5 E6 C#6'.split()):
        s.n('lam', 1 if i < 3 else 3, (1 + i * .5) if i < 3 else (i - 3) * .5 + .5, x, .5, .45 + .03 * i)
    s.p('gbow', 2, 'B1/4 F#1/3.5', 0, .5, atk=.6), s.hits('slab', 2, [0, (2, .6), (4, .7), (6, 1)], 'B0', .7), s.hits('link', 3, [.5, 1.5, 2.5, (3, .6), (3.5, .7)], 'D5', .4)
    s.p('gnd', 3, 'F#1/2 A#1/1 C#2/.8', 0, .6, atk=.012, vib=None)


def p1(s):
    s.arc((0, .94), (14, 1), (18, .9), (28, 1.05), (32, .95))
    yard(s)
    for b in range(0, 32, 4):
        ground(s, b), beat(s, b, .74)
        s.n('rail', b + 2, 2.5, ('F#4', 'D4')[b // 4 % 2], 4, .5)
    s.mark(0, '巨鉗壓下，翼刃接餘尾'), s.mark(16, '翼刃帶頭，巨鉗墊底')
    for e in range(0, 32, 8):
        lead = e in (0, 8, 24)
        landing(s, e, .85)
        if lead:
            a, b = (M1, M1b) if e != 8 else (M2, M2b)
            s.p('ring', e, a, 0, .85, atk=.05, rel=.3, port=.08, vib=(10, 4.5, .5))
            s.p('ring', e + 4, b if e == 8 else M1, 0, .82, atk=.05, rel=.3, port=.08, vib=(10, 4.5, .5))
            s.n('drag', e, 0, 'B4', 3, .75), s.n('drag', e + 4, 0, 'A4', 2.5, .65)
            # 女方在銅管收氣之後
            spin(s, 'spin', e + 1, 3, 10, CHORD[2], .62)
            spin(s, 'spin', e + 3, 0, 7, CHORD[3], .58, up=True)
            spin(s, 'lam', e + 2, 1.5, 9, ('B5', 'G5', 'D6'), .55), s.seq('lam', e + 3, 'C#6/.5 B5/.5 A#5/2', 2, .6)
            spin(s, 'spin', e + 5, 3, 10, CHORD[2], .66)
            s.p('spin', e + 7, 'E5/.5 D5/.5 C#5/2.5', 0, .62, atk=.03, rel=.4, port=.03, vib=(16, 5.6, .3))
            s.seq('lam', e + 7, 'G5/.5 F#5/.5 E5/.5 C#5/1.5', .5, .55)
        else:
            for j in range(4):
                spin(s, 'spin', e + j, .5, 6, CHORD[j], .62, up=j % 2)
            s.p('spin', e + 4, 'B5/1.5 A5/.5 F#5/2 | G5/1 F#5/1 D5/2 | E5/1.5 D5/.5 B4/1 D5/1 | C#5/3.5', 0, .68, atk=.05, rel=.3, vib=(18, 5.6, .3))
            spin(s, 'lam', e + 1, 2.5, 6, ('F#5', 'A5', 'D6'), .55), spin(s, 'lam', e + 5, 2, 8, ('D6', 'B5', 'G5'), .55), s.seq('lam', e + 7, 'F#5/.5 E5/.5 C#5/2', 2, .5)
            s.p('ring', e + 2, 'G2/3 r/1 | F#2/2.5', 0, .5, atk=.2, rel=.4), s.p('ring', e + 6, 'G2/2 B2/2 | A#2/3', 0, .55, atk=.2, rel=.4)
            s.n('drag', e + 3, 1.5, 'F#4', 3, .5)
    for k, t in ((3, 2), (6, 2), (12, 2), (15, 0), (21, 2), (27, 2), (30, 0)):
        s.n('clamp', k, t, 'F#2' if k % 2 else 'B2', 1, .65)
    s.p('edge', 14, 'F#5/6', 0, .5, atk=1.2, rel=.8, trem=11), s.p('edge', 22, 'C#5/3 D5/3', 0, .5, atk=1., rel=.6, trem=11), s.p('edge', 29, 'F#5/7', 0, .5, atk=1.4, rel=.8, trem=11)


def trans(s):
    s.mark(0, '兩人換位')
    yard(s)
    s.hits('slab', 0, [0, (1.5, .6), (2, .9), (4, .8), (6, 1), (7, .6)], 'B0', .95), s.n('clamp', 0, 0, 'B2', 1, 1.), s.n('drag', 0, 0, 'B4', 4, .95)
    s.p('ring', 0, 'B1/1 ~B2/1.5 ~B3/3.5', 0, .9, atk=.03, rel=.4)
    s.p('spin', 0, 'F#5/.5 D5/.5 B4/.5 F#4/.5 D4/.5 B3/.5 F#3/.5 D3/.5 ~B2/2.5', 1, .8, atk=.03, port=.03, rel=.4, leg=.5, vib=(14, 5, .5))
    s.p('gnd', 0, 'B1/1.5 B1/.5 B1/1 B1/1 B1/1.5 B1/.5 F#1/1.5', 0, .85, atk=.01, rel=.06, vib=None, gate=.8), s.p('gbow', 0, 'B1/7.5', 0, .7, atk=.1, trem=9)
    s.hits('link', 0, [x / 2 + .5 for x in range(14)], 'D5', .5), s.n('rail', 0, 0, 'B3', 4, .8), s.n('rail', 1, 2, 'F#4', 4, .5)
    s.seq('lam', 1, 'B4/.5 F#4/.5 D4/.5 B3/1.5', 1, .6), s.p('edge', 0, 'B4/6', 1, .6, atk=.8, trem=12)


def p2(s):
    s.arc((0, 1), (14, 1.05), (17, .93), (28, 1.06), (32, 1))
    yard(s)
    lowc = [('F#3', 'D3', 'B2'), ('A3', 'F#3', 'D3'), ('G3', 'D3', 'B2'), ('F#3', 'C#3', 'A#2')]
    for b in range(0, 32, 4):
        ground(s, b, .88, True), beat(s, b, .85, True)
        s.n('rail', b + 2, 2.5, ('F#4', 'D4')[b // 4 % 2], 4, .55)
    s.mark(0, '音區互換：巨鉗在高、翼刃在低'), s.mark(16, '互相掩護：一句兩人接完')
    up = dict(atk=.04, rel=.25, port=.07, vib=(14, 5, .4), fc=2000)
    for e in range(0, 32, 8):
        s.p('ring', e, 'B3/1', 0, .95, **up), s.n('clamp', e, 0, 'B2', 1, .95), s.n('lam', e, 0, 'B4', 1, .75), s.n('lam', e, 0, 'F#4', 1, .6)
        if e != 16:
            s.p('ring', e, M1 if e != 8 else M2, 0, .86, tr=12, **up), s.p('ring', e + 4, M2 if e == 24 else M1, 0, .86, tr=12, **up)
            s.p('ring', e + 6, 'E4/1.5 D4/.5 B3/2 | C#4/1 A#3/2', 0, .7, **up)
            for j, (st, n) in enumerate(((2.5, 11), (0, 6))):        # 低位的旋轉，仍在餘尾切入
                spin(s, 'spin', e + 1 + 2 * j, st, n, lowc[2 + j], .8)
            spin(s, 'spin', e + 5, 2.5, 7, lowc[1], .78), spin(s, 'spin', e + 7, 0, 7, lowc[3], .8, up=True)
            spin(s, 'lam', e + 2, .5, 14, ('B4', 'G4', 'D4'), .62, step=.25), s.seq('lam', e + 3, 'C#4/.5 B3/.5 A#3/2', 2, .65)
            spin(s, 'lam', e + 6, 1.5, 9, ('E4', 'B4', 'G4'), .62, step=.25), s.seq('lam', e + 7, 'F#4/.5 E4/.5 C#4/1.5', 2, .6)
        else:
            s.p('spin', e, 'B3/1.5 A3/.5 F#3/2', 0, .85, atk=.05, rel=.3, vib=(16, 5.4, .3)), s.p('ring', e + 1, 'F#4/1.5 E4/.5 D4/2', 0, .74, **up)
            s.p('spin', e + 2, 'G3/1.5 F#3/.5 D3/2', 0, .85, atk=.05, rel=.3, vib=(16, 5.4, .3)), s.p('ring', e + 3, 'C#4/1.5 D4/.5 E4/1.5', 0, .74, **up)
            for j in range(3):
                spin(s, 'spin', e + 4 + j, .5, 6, lowc[j], .8, up=j % 2)
            s.p('ring', e + 4, 'F#4/3 r/1 A4/3 r/1 G4/2 D4/2 | F#4/1 E4/1 C#4/1.5', 0, .74, **up)
            spin(s, 'lam', e + 1, 1, 10, ('D4', 'F#4', 'A4'), .55, step=.25), spin(s, 'lam', e + 5, 1, 10, ('D4', 'F#4', 'A4'), .55, step=.25), s.seq('lam', e + 7, 'E4/.5 C#4/.5 A#3/2', 1, .6)
    for k, t, p_ in ((0, 0, 'B4'), (4, 0, 'A4'), (10, 2, 'B4'), (15, 0, 'F#4'), (19, 1.5, 'A4'), (24, 0, 'B4'), (29, 2, 'G4')):
        s.n('drag', k, t, p_, 3, .75)
    for k, t in ((2, 2), (5, 0), (11, 2), (13, 2), (19, 2), (22, 0), (27, 2), (30, 2)):
        s.n('clamp', k, t, 'F#2' if k % 2 else 'B2', 1, .75)
    for k, q in ((6, 'F#5/6'), (13, 'C#5/4 D5/4'), (20, 'B4/6'), (29, 'F#5/4 E5/4')):
        s.p('edge', k, q, 0, .6, atk=.9, rel=.6, trem=12)


def out(s):
    s.mark(2, '只停一次')
    yard(s, pts=((0, 1), (2, .8), (4, .5), (6, .1)))
    s.p('gnd', 0, 'B1/1.5 B1/.5 F#2/1 B1/1 D2/1.5 D2/.5 C#2/1.8', 0, .85, atk=.012, rel=.06, vib=None, gate=.86), beat_out(s)
    s.p('ring', 0, 'B2/1.5 r/.5 B2/.5*.7 F#2/1.5 | D3/2.5 C#3/1.4', 0, .85, atk=.05, rel=.12, port=.08), s.p('spin', 0, 'F#5/.5 D5/.5 B4/.5 F#5/.5 D5/.5 B4/.5 E5/.5 C#5/.5 A#4/.5', 3, .7, atk=.03, port=.025, leg=.45, vib=None, rel=.1)
    s.p('gbow', 0, 'B1/4 D2/2 C#2/1.8', 0, .6, atk=.1)
    # 同一點停下，之後不再有任何起音
    s.n('slab', 2, 0, 'B0', 1, 1.), s.n('clamp', 2, 0, 'B2', 4, .9, t60=2.6), s.n('lam', 2, 0, 'B4', 4, .7, t60=3.5), s.n('lam', 2, 0, 'F#5', 4, .5, t60=3.5), s.n('rail', 2, 0, 'B3', 8, .8, t60=5.)
    s.p('ring', 2, 'B1/3', 0, .7, atk=.02, rel=1.6, cresc=(1, .4)), s.p('gnd', 2, 'B1/1.5', 0, .8, atk=.01, rel=1.5, vib=None), s.n('drag', 0, 0, 'B4', 3, .6)
    s.p('edge', 0, 'F#5/3', 4, .4, atk=.8, trem=11, rel=.3)


def beat_out(s):
    s.hits('slab', 0, [0, (2, .6), (4, .6), (6, 1)], 'B0', .8), s.hits('link', 0, [.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5], 'D5', .5)
