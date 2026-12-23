"""B05 墨竹／茶山引水閘・聽竹別院  96 BPM  E 羽調式 (E G A B D)
主音色：古琴 (qin，含泛音 qh)、洞簫 (xiao)。第三聲：兩個綠影 (左 shL 晚三個八分、右 shR 晚五個八分)。
竹節每兩小節只輕落一次。踏空發力的前後各留半拍空白。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'B05', 'B05_墨竹', '墨竹', '茶山引水閘・聽竹別院'
BPM, KEY, LUFS = 96, 'E 羽調式（E G A B D）', -19
COLOURS = ['古琴（散音、按音走手、泛音）', '洞簫', '兩個綠影（葉笛與絲弦）']
SPACE = dict(rt=1.9, bright=.55, pre=22, early=((17, .16), (38, .13), (59, .08)), seed=505)
CH = dict(
    leaf=Ch('field', 'bow', -32, rev=.2, gm=None),
    drip=Ch('field', 'drip', -32, pan=-.35, rev=.6, gm=None, ring=.12, t60=.14),
    qh=Ch('field', 'pluck', -26.5, pan=-.18, rev=.55, gm=107, body='qin', harm=2, t60=3.2, bright=.5, damp=.5, nail=.05),
    knot=Ch('pulse', 'modal', -31, pan=.12, rev=.4, drum=76, mode='bamboo', t60=.16, click=.2, clickf=1800),
    qlow=Ch('pulse', 'pluck', -22.5, pan=-.06, rev=.2, gm=107, body='qin', t60=2.6, bright=.38, damp=.6, nail=.08),
    silk=Ch('pulse', 'pluck', -25.5, pan=.22, rev=.25, gm=106, body='ruan', t60=1.0, bright=.55, damp=.6, nail=.12),
    qin=Ch('theme', 'pluck', -21.5, pan=-.14, rev=.3, gm=107, body='qin', t60=3.4, bright=.5, damp=.45, nail=.10, beat=2),
    xiao=Ch('theme', 'xiao', -20, pan=.10, rev=.42, gm=77, breath=.14, edge=.5, eq=(('pk', 2600, -2, .6),)),
    shL=Ch('threat', 'flag', -26, pan=-.38, rev=.55, gm=40, air=.10, players=2, spread=.1),
    shR=Ch('threat', 'xiao', -26, pan=.40, rev=.6, gm=79, breath=.26, edge=.25, eq=(('hp', 350, 2),)),
    step=Ch('threat', 'drum', -25, rev=.35, drum=41, t60=.5, drop=1.4, thud=.35),
)
S = dict(atk=.10, rel=.28, port=.07, vib=(16, 4.8, .45), scoop=.35)
# 主劍旋律：每句 16 拍
A1 = 'r/2 E4/1*.8 G4/1 ~A4/3 B4/1 | D5/2.5 B4/.5*.8 A4/1 ~B4/4'
A2 = 'r/1 B4/1*.8 D5/1 E5/1 ~D5/2.5 B4/.5*.8 A4/1 | G4/3 A4/1 ~E4/4'
B1 = 'E5/3 D5/.5*.8 E5/.5*.85 ~G5/3 E5/1 | D5/1.5 B4/.5*.8 D5/2 ~A4/3 r/1'
B2 = 'A4/1.5 B4/.5*.8 D5/2 ~E5/3 D5/.5*.8 B4/.5*.75 | A4/2 G4/1 A4/1 ~E4/3.5 r/.5'
C1 = 'r/1 D5/1.5 B4/.5*.8 A4/1 ~G4/3 E4/1*.8 | G4/1.5 A4/.5*.8 B4/1 D5/1 ~B4/4'
C2 = 'E5/1 G5/2 E5/1 ~D5/3 B4/1*.8 | A4/1 B4/.5*.8 A4/.5*.8 G4/2 ~E4/3.5 r/.5'
REPLY = 'G4/1 A4/1 ~E4/2.5'
LOW = {'E': ('E2', 'B2', 'E3'), 'G': ('G2', 'D3', 'G3'), 'A': ('A2', 'E3', 'A3'), 'D': ('D2', 'A2', 'D3'), 'B': ('B1', 'E2', 'B2')}


def ground(s, k, r, v=.7):
    a, b, c = LOW[r]
    s.n('qlow', k, 0, a, 4, v), s.n('qlow', k, 2.5, b, 1.5, v * .65), s.n('qlow', k + 1, 0, c, 3, v * .6), s.n('qlow', k + 1, 2, b, 2, v * .7)
    s.n('qlow', k + 1, 3.5, a, .5, v * .45)


def fabric(s, k, r, v=.55, var=0):
    """二階的撥弦織度：八分到十六分的分散音型，不加快主旋律。"""
    sets = {'E': 'E3 B3 E4 G4 B4 A4', 'G': 'G3 D4 G4 A4 D5 B4', 'A': 'A3 E4 A4 B4 E5 D5', 'D': 'D3 A3 D4 G4 A4 E4', 'B': 'B3 E4 A4 B4 D5 G4'}[r].split()
    for i in range(32):
        if (i * 5 + var) % 8 in (3, 6) or (i % 16 in (14, 15) and var % 2):
            continue
        s.n('silk', k, i / 4, sets[(i * (3 if var % 2 else 2) + i // 8 + var) % 6], .3, v * (1 if i % 8 == 0 else .75 if i % 4 == 0 else .52))


def leap(s, bar, beat, p, v=.8):
    """踏空發力：前半拍空、落點、後半拍空。"""
    s.hole(bar, beat - .5, .48, ('pulse', 'theme', 'field'), .1)
    s.n('step', bar, beat, 'E2', .5, v), s.n('qin', bar, beat, p, .5, v, choke=.28, slide=(-2, .06))
    s.hole(bar, beat + .5, .48, ('pulse', 'theme', 'field'), .1)


def bed(s, **k):
    s.bed('leaf', [(420, .6, .5, 5), (2600, .7, .55, 7), (6200, .6, .45, 9), (150, .5, .5, 4)], depth=.75, **k)


def water(s, bars):
    for k in range(0, bars, 4):
        r = s.rng
        s.n('drip', k, r.uniform(1, 3.5), ['E6', 'B5', 'G5'][int(r.integers(3))], 1, .7, pan=r.uniform(-.2, .5))
        s.n('drip', k + 2, r.uniform(0, 3), 'B5', 1, .4)


def intro(s):
    s.mark(0, '木閘漏水，泛音 E–B–A；洞簫以 G–A–E 回氣')
    bed(s, pts=((0, .3), (2, 1), (4, 1)))
    s.n('drip', 0, 0, 'B5', 1, .8), s.n('drip', 0, 2.5, 'E6', 1, .5), s.n('drip', 2, 1.5, 'G5', 1, .5)
    s.seq('qh', 0, 'E4/1.5 B4/1.5*.9 A4/3*.85', 1, .75)
    s.p('xiao', 1, 'G4/1 A4/1 ~E4/3', 3, .62, **S)
    s.seq('qh', 3, 'E4/1 B4/1 A4/2', 0, .6)
    s.n('qlow', 2, 0, 'E2', 4, .5), s.n('qlow', 3, 2, 'B2', 2, .45), s.n('knot', 1, 2, 'E5', .2, .5), s.n('knot', 3, 2, 'E5', .2, .5)


def p1(s):
    s.arc((0, .88), (8, .96), (20, 1.04), (28, .9), (32, .88))
    bed(s), water(s, 32)
    s.mark(8, '主劍旋律 A'), s.mark(16, '主劍旋律 B'), s.mark(24, '古琴走手')
    for i, r in enumerate('EAEB' 'EGAE' 'GDAE' 'ADBE'):
        ground(s, i * 2, r, .72)
        s.n('knot', i * 2 + 1, 2 if i % 4 != 3 else 3, 'E5' if i % 3 else 'B4', .2, .55)
        s.seq('qh', i * 2, {'E': 'E4/1.5 B4/1.5 A4/1', 'A': 'A4/1.5 E5/2', 'G': 'D5/1.5 B4/2', 'D': 'A4/1.5 D5/2', 'B': 'B4/1.5 A4/1 E4/1'}[r], 1 if i % 2 else .5, .5)
    # 0–7 琴問簫答
    s.seq('qin', 0, 'E3/1.5 B3/1.5 A3/3 r/2', vel=.8)
    s.seq('qin', 2, 'G3/1 A3/1.5 B3/.5*.7 D4/2 B3/1*.7 A3/2', vel=.75)
    s.n('qin', 4, 0, 'E3', 2, .75, slide=(-2, .25)), s.n('qin', 4, 2, 'G3', 1, .7), s.n('qin', 4, 3, 'A3', 2, .8, bend=[(0, 0), (.6, 0), (1.0, 2), (1.6, 0)])
    s.seq('qin', 6, 'B3/1.5 D4/.5*.7 E4/2 D4/1*.7 B3/3', vel=.72)
    s.p('xiao', 1, REPLY, 2, .55, **S), s.p('xiao', 3, 'B4/1 A4/1 ~G4/2', 3, .55, **S), s.p('xiao', 5, REPLY, 2, .6, **S), s.p('xiao', 7, 'D5/.75 ~B4/2', 1, .55, **S)
    # 8–23 主劍長弧
    s.p('xiao', 8, A1, 0, .74, **S), s.p('xiao', 12, A2, 0, .78, **S)
    s.p('xiao', 16, B1, 0, .80, **S), s.p('xiao', 20, B2, 0, .76, **S)
    for k, q in ((9, 'E3/1 G3/1 A3/2'), (11, 'B3/1 A3/1 E3/2'), (13, 'D4/1 B3/1 G3/2'), (15, 'E3/2 B3/2'), (17, 'G3/1.5 D4/.5 E4/2'), (19, 'A3/2 E3/2'), (21, 'E4/1 D4/1 B3/2'), (23, 'E3/1.5 B3/.5 E4/2')):
        s.seq('qin', k, q, vel=.52)
    # 綠影：晚三、晚五個八分音符，各自走出不同的句子
    F = dict(atk=.16, rel=.35, port=.09, vib=(14, 5.4, .3))
    s.p('shL', 8, 'E5/1 G5/1 ~A5/2.5 G5/.5 | E5/3', 2 + 1.5, .6, **F)
    s.p('shR', 8, 'E4/1 G4/1 ~A4/2 B4/1 ~E5/3', 2 + 2.5, .6, **F)
    s.p('shL', 12, 'B5/1 A5/1 ~G5/3 E5/2', 1 + 1.5, .58, **F)
    s.p('shR', 12, 'B4/1 D5/1 E5/.75 ~D5/1 B4/.5 A4/.5 G4/1 ~E4/2.5', 1 + 2.5, .62, **F)   # 比本體先說完
    s.p('shL', 16, 'E5/2 ~G5/2 A5/.5 ~B5/3', 1.5, .6, **F), s.p('shR', 16, 'E5/2 D5/.5 E5/.5 ~D5/3 B4/2', 2.5, .6, **F)
    s.p('shL', 21, 'D5/1 E5/1 ~G5/3', 1.5, .52, **F), s.p('shR', 20, 'A4/1 B4/.5 D5/1.5 ~B4/1.5 A4/.5 G4/.5 A4/.5 ~E4/3', 2.5, .6, **F)
    # 24–31 古琴接過
    s.n('qin', 24, 0, 'A3', 2, .8, slide=(-2, .3)), s.seq('qin', 24, 'B3/1 D4/1 E4/2 D4/1*.7 B3/1*.7', 2, .75)
    s.n('qin', 26, 0, 'G3', 1, .75), s.n('qin', 26, 1, 'A3', 3, .85, bend=[(0, 0), (.5, 0), (.9, 2), (1.5, 2), (2., 0)]), s.seq('qin', 27, 'E3/1.5 D3/.5*.7 E3/2', 0, .7)
    s.seq('qin', 28, 'B3/1.5 A3/.5*.7 G3/1 E3/1 G3/1 A3/1 B3/2', vel=.72), s.seq('qin', 30, 'E4/1.5 B3/1.5 A3/2', vel=.6)
    s.p('xiao', 25, REPLY, 2.5, .5, **S), s.p('xiao', 29, 'G4/1 A4/1 ~E4/3', 3, .55, **S)
    s.p('shL', 26, 'A5/1.5 ~G5/2.5', 2.5, .45, **F), s.p('shR', 27, 'G4/1 A4/1 ~E4/2.5', .5, .5, **F)
    leap(s, 14, 2, 'E3', .75), leap(s, 23, 1, 'A3', .7)


def trans(s):
    s.mark(0, '竹影分開')
    bed(s, pts=((0, 1.3), (1, 1.6), (2, 1.1)))
    s.n('step', 0, 0, 'E2', 1, .95), s.n('qlow', 0, 0, 'E2', 4, .9), s.n('qin', 0, 0, 'E4', 4, .85, slide=(-5, .22)), s.n('knot', 0, 2, 'E5', .2, .7)
    F = dict(atk=.08, rel=.35, vib=(14, 5.4, .3))
    s.p('shL', 0, 'E5/.75 G5/.75 ~B5/3.5', 1.5, .8, **F), s.p('shR', 0, 'B4/.5 A4/.5 ~E4/3', 2.5, .8, **F)
    for i, q in enumerate('E3 B3 E4 G4 A4 B4 D5 E5 B4 A4 E4 B3'.split()):
        s.n('silk', 1, i / 4, q, .3, .45 + .02 * i)
    s.n('qlow', 1, 0, 'B2', 3, .7), s.p('xiao', 1, 'G4/.75 A4/.75 ~B4/1.5', .5, .7, **S)
    s.n('drip', 1, 3, 'B5', 1, .5), s.seq('qh', 1, 'E4/1 B4/1', 1, .5)


def p2(s):
    s.arc((0, 1), (12, 1.05), (17, .94), (26, 1.06), (32, 1))
    bed(s), water(s, 32)
    s.mark(0, '主旋律原速，撥弦加密'), s.mark(16, '兩影自成一句')
    for i, r in enumerate('EGAE' 'GDAE' 'EABE' 'GADE'):
        ground(s, i * 2, r, .8)
        fabric(s, i * 2, r, .62 if i not in (8, 9) else .45, i)
        s.n('knot', i * 2 + 1, (2, 3, 1, 2.5)[i % 4], 'E5' if i % 3 else 'B4', .2, .6)
        if i % 2:
            s.seq('qh', i * 2, 'E4/1.5 B4/1.5 A4/2', 2, .5)
    for k, q, v in ((0, B1, .82), (4, B2, .8), (8, A1, .82), (12, C2, .85), (16, C1, .7), (20, A2, .8), (24, B1, .86), (28, C2, .82)):
        s.p('xiao', k, q, 0, v, **S)
    for k, q in ((1, 'G3/1 B3/1 D4/2'), (3, 'A3/1 G3/1 E3/2'), (6, 'E3/.5 G3/.5 A3/1 B3/2'), (10, 'D4/1 B3/.5 A3/.5 G3/2'), (13, 'E3/1.5 A3/.5 B3/2'), (17, 'G3/1 E3/1 D3/2'), (22, 'A3/1 G3/1 E3/2'), (25, 'G3/.5 A3/.5 B3/1 E4/2'), (30, 'A3/1 G3/1 E3/2')):
        s.seq('qin', k, q, vel=.68)
    F = dict(atk=.10, rel=.32, port=.08, vib=(14, 5.6, .25))
    s.p('shL', 0, 'E5/2 D5/.5 E5/.5 ~G5/2 A5/1 ~B5/3', 1.5, .72, **F), s.p('shR', 0, 'E5/2 ~D5/1.5 B4/.5 D5/1 ~A4/3', 2.5, .72, **F)
    s.p('shL', 4, 'E5/1 G5/.5 A5/2 ~G5/2 E5/2', 1.5, .7, **F), s.p('shR', 4, 'A4/1 B4/.5 D5/1.5 ~E5/2 D5/.5 B4/.5 A4/1 ~E4/3', 2.5, .74, **F)
    s.p('shL', 9, 'A5/2 B5/1 ~G5/2 E5/2', 1.5, .7, **F), s.p('shR', 8, 'E4/1 G4/1 ~A4/2 D5/1.5 ~B4/3', 4.5, .7, **F)
    s.p('shL', 12, 'E5/1 B5/2 ~A5/2 G5/1 ~E5/2', 1.5, .72, **F), s.p('shR', 12, 'G4/1 ~B4/2 A4/1 G4/.5 ~E4/3', 2.5, .74, **F)
    s.p('shL', 16, 'D5/1.5 E5/.5 G5/1 ~A5/3 | G5/1 E5/1 ~D5/2 E5/1 ~G5/3', 2.5, .82, **F)
    s.p('shR', 16, 'D5/1 B4/.5 A4/.5 ~E4/2.5 r/1 | G4/.5 A4/.5 B4/1 ~D5/2 B4/1 ~E5/3', 3.5, .82, **F)
    s.p('shL', 21, 'G5/1 E5/1 ~D5/3', 1.5, .68, **F), s.p('shR', 20, 'B4/1 D5/.75 E5/.75 ~D5/1.5 A4/.5 G4/1 ~E4/3', 3.5, .74, **F)
    s.p('shL', 24, 'E5/2 ~G5/2.5 A5/.5 ~B5/3 A5/2', 1.5, .76, **F), s.p('shR', 25, 'E5/1 D5/1 ~B4/2 A4/1 ~G4/3', 2.5, .74, **F)
    s.p('shL', 29, 'A5/1 G5/1 ~E5/3', 1.5, .66, **F), s.p('shR', 28, 'E5/1 G5/1.5 ~D5/1.5 B4/.5 A4/.5 G4/1 ~E4/3', 2.5, .74, **F)
    for b, t, q in ((3, 3, 'A3'), (11, 1, 'E4'), (15, 2, 'E3'), (23, 1.5, 'B3'), (27, 3, 'D4')):
        leap(s, b, t, q, .85)


def out(s):
    s.mark(2, '一縷風穿過竹叢')
    s.n('step', 0, 0, 'E2', 1, .7), s.n('qlow', 0, 0, 'E2', 6, .7), s.n('qin', 0, 0, 'E3', 4, .75, slide=(-2, .3)), s.seq('qin', 0, 'B3/1.5 A3/4', 1.5, .65)
    s.p('xiao', 1, 'G4/1.25 A4/1.25 ~E4/4.5', 0, .66, **{**S, 'rel': .7}, cresc=(1, .6))
    s.p('shL', 1, 'G5/1 ~E5/2.5', 2.5, .45, atk=.2, rel=.5), s.p('shR', 0, 'B4/1 A4/1 ~E4/2.5', 2.5, .5, atk=.2, rel=.5)
    s.n('knot', 2, 2, 'E5', .2, .5), s.seq('qh', 2, 'E4/1.5 B4/1.5 A4/3', 2.5, .5), s.n('drip', 3, 1, 'B5', 1, .4)
    bed(s, pts=((0, .8), (1.5, .7), (2.8, 2.6), (3.6, 1.6), (5, .7), (6, .2)))
