"""F06 翠衡君／懸江水府：江水懸空。88 BPM G 羽調式 (G B♭ C D F)。
異物＝水府氣柱：G 管與 D 管各有一個很慢的拍頻 (0.23 Hz、0.37 Hz)，亮起的泛音逐段往上升到梁頂；
空氣＝江聲：第九小節突然像搬到地底，第十六小節末回來。只用 G、D（濃重層加 C 作掛留），B06 低音怎麼走都相容。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F06', 'F06_翠衡君_江水懸空', '江水懸空', '翠衡君／懸江水府'
BPM, KEY, BASE = 88, 'G 羽調式（G B♭ C D F）', 'B06'
BASE_LUFS = -18.5
HARM = (1, ['G G G G C C G G G G Bb Bb C C D D', 'F F C C Bb Bb G G G G Bb Bb C C D D', 'G F D C Bb C D D G F D C Bb G F D'])
SPACE = dict(rt=3.0, bright=.35, pre=26, early=((37, .16), (71, .13), (113, .08)), seed=1606, modes=((98, 1.5, .5), (147, 1.2, .4)))
DUCK = dict(air=[('field', 520, -4, 1.4)], con=[('field', 196, -3, .8), ('theme', 147, -1.5, .7)])
STOP = '退潮：G 與 D 在退場第二小節第三拍同一瞬間止住，只剩水府殘響。'
CH = dict(
    river=Ch('air_thin', 'bow', -35, rev=.25, gm=None),
    under=Ch('air_dense', 'bow', -31, rev=.7, gm=None, eq=(('lp', 420, 2),)),
    cave=Ch('air_dense', 'drip', -34, rev=1.5, gm=None, t60=.5, rise=.12, ring=.8, eq=(('lp', 1800, 1),)),
    hush=Ch('air_dense', 'airband', -34, rev=.7, bw=30),
    gA=Ch('con_thin', 'tube', -33, pan=-.5, rev=.4, parts=(1, 2, 3), tilt=.4, width=.25, drift=.3),
    dA=Ch('con_thin', 'tube', -34, pan=.5, rev=.4, parts=(1, 2, 3), tilt=.4, width=.25, drift=.3),
    up=Ch('con_dense', 'tube', -31, rev=.7, parts=(1, 2), tilt=.6, width=.8, drift=.4),
    beam=Ch('con_dense', 'reed', -34, rev=.8, body='sheng', fc=500, width=.8, beat=.37, eq=(('lp', 1800, 1),)),
)
from math import log2
CT = lambda hz, df: 12 * log2(1 + df / hz)       # 差 df Hz 換成半音


def loop(s):
    s.mark(0, '兩個拍頻：G 0.23 Hz、D 0.37 Hz'), s.mark(8, '江聲突然落到地底'), s.mark(12, '氣柱升到梁頂')
    s.bed('river', [(420, .5, .8, 5), (1100, .6, .5, 7), (2400, .5, .16, 6)], pts=((0, .25), (.12, 1), (7.97, 1.05), (8.03, .12), (15.7, .14), (16, .25)), depth=.5, width=1.)
    s.bed('under', [(85, .4, 1., 4), (170, .35, .8, 6), (300, .3, .5, 5)], pts=((0, .7), (.3, .18), (7.97, .2), (8.03, 1.1), (15.6, 1.), (16, .7)), depth=.4, width=.9)
    for k, t, q in ((1, 2.4, 'D4'), (4, .7, 'G4'), (8, .9, 'G3'), (9, 2.3, 'D4'), (10, 3.6, 'G3'), (12, 1.4, 'D3'), (13, 3.1, 'G3'), (15, .6, 'D4')):
        s.n('cave', k, t, q, 1, .7 if k >= 8 else .4, pan=(-.6, .5)[k % 2])
    s.p('hush', 7, 'D4/3 ~G3/5', 2, .7, atk=1.6, rel=2.2, vib=None), s.p('hush', 12, 'G3/6 ~D4/5', 1, .6, atk=2., rel=2.4, vib=None)
    for k in range(0, 16, 4):
        for ch, base, hz, df in (('gA', 43, 98., .23), ('dA', 50, 146.83, .37)):
            for sg in (-1, 1):
                s.p(ch, k, [(base + CT(hz, sg * df / 2), 15.8, 1., False)], .1, .7, atk=1.8, rel=1.8, vib=None, swell=.1)
    # 往上升：每段亮起更高的一個泛音，最後兩段在梁頂；繞回時由低位重新疊入
    for k, d, q in ((0, 14, 'G2'), (2, 14, 'D3'), (4, 14, 'G3'), (6, 13, 'D4'), (8, 13, 'G4'), (10, 13, 'D5'), (12, 11, 'G5'), (13.5, 8, 'D5')):
        s.p('up', k, f'{q}/{d}', 0, .7 if d > 11 else .5, atk=3., rel=3., vib=None, swell=.6)
    s.p('beam', 1, 'G3/10', 0, .6, atk=2.4, rel=2.4, vib=None), s.p('beam', 5, 'D4/10', 0, .6, atk=2.4, rel=2.4, vib=None), s.p('beam', 10, 'G4/9 ', 0, .55, atk=2.4, rel=2.6, vib=None)
    s.p('beam', 12, 'D4/12', 0, .5, atk=2.4, rel=2.6, vib=None)


def enter(s):
    s.p('gA', 0, 'G2/7.5', 0, .75, atk=1.6, rel=1.4, vib=None), s.p('dA', 0, 'D3/5.5', 2, .75, atk=1.6, rel=1.4, vib=None)
    s.p('up', 0, 'G3/3 ~D4/3', 2, .6, atk=1.8, rel=1.5, vib=None), s.n('cave', 1, 1.5, 'D4', 1, .6), s.n('cave', 0, .5, 'G4', 1, .4)


def exit(s):
    s.mark(1, '第三拍：G、D 同時止住')
    for ch, q in (('gA', 'G2'), ('dA', 'D3'), ('up', 'G3'), ('up', 'D4')):
        s.p(ch, 0, f'{q}/6', 0, .75 if ch != 'up' else .5, atk=.05, rel=.035, vib=None, swell=0)
    s.n('cave', 0, 2.5, 'D4', 1, .5)
