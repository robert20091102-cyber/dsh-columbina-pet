"""F01 Nyx／北渠舊泵站：水色變深。84 BPM D 小調。
空氣＝水色（低頻潮湧、深水管柱）；異物＝音準污染（D 管每兩小節下沉約 35 音分再校正，另一管走自己的潮汐）。
B01 的 16 小節位置會遇到兩種和弦，所以只用 D、A 及其泛音 (D A E)，不碰 F／F♯、C／C♯。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F01', 'F01_Nyx_水色變深', '水色變深', 'Nyx／北渠舊泵站'
BPM, KEY, BASE = 84, 'D 小調', 'B01'
BASE_LUFS = -18.5
ALLOW = ((9, 10),)      # A 壓 B♭：B01 主奏在 B♭ 低音上本來就唱 A
# B01 一階前半、後半、二階前半、後半，每格兩小節
HARM = (2, ['D D Bb A D D G A', 'D Bb G A D F G A', 'D D Bb Bb G D A A', 'D A F Bb G D Bb A'])
TRIM = dict(air_thin=-18, air_dense=-15, con_thin=-17.5, con_dense=-14)      # B01 二階中段織度薄，整體再退 1.5–2.5 dB
SPACE = dict(rt=2.4, bright=.40, pre=18, early=((23, .22), (41, .16), (67, .10)), seed=1101, modes=((146.8, 1.4, .5), (440, .6, .3)))
DUCK = dict(air=[('field', 340, -3, 1.2), ('theme', 1200, -1.5, 1.4)], con=[('theme', 294, -2, .8), ('field', 147, -2.5, .8)])
STOP = '清水回來：異管在兩小節內滑回與原 A 同音，拍頻歸零後才淡出。'
CH = dict(
    murk=Ch('air_thin', 'bow', -36, rev=.3, gm=None),
    tide=Ch('air_thin', 'airband', -36, rev=.5, bw=45),
    deep=Ch('air_dense', 'tube', -32, rev=.5, parts=(1, 2, 3, 4), tilt=.5, width=.7),
    surge=Ch('air_dense', 'burst', -33, rev=.6, gm=None, eq=(('lp', 700, 2),), bw=.9, t60=2.6, atk=.8, curve=2.),
    plop=Ch('air_dense', 'drip', -34, rev=1.1, gm=None, t60=.4, rise=.18, ring=.6),
    sag=Ch('con_thin', 'tube', -33, rev=.45, pan=-.35, parts=(1, 2, 3, 6), tilt=.45, width=.5),
    odd=Ch('con_dense', 'tube', -31, rev=.6, pan=.45, parts=(1, 2, 3, 4), tilt=.35, width=.4, drift=5),
    other=Ch('con_dense', 'airband', -34, rev=.7, pan=.4, bw=28, h2=.4),
    knock=Ch('con_dense', 'modal', -36, rev=1.0, mode='pipe', t60=1.1, soft=.03, click=.02),
)
SAG = [(50, 2.5, .9, False), (49.65, 2.5, 1., True), (50, 3, .85, True)]


def loop(s):
    s.mark(0, 'D 管每兩小節沉一次、校正一次'), s.mark(4, '另一管的潮聲，週期 5–6–5 小節，和 D 管不同步')
    s.bed('murk', [(110, .5, 1., 4), (300, .45, .7, 5), (720, .5, .22, 3)], depth=.7)
    for k in range(0, 16, 4):
        s.p('tide', k, 'A3/7 D4/9', 0, .7, atk=2.2, rel=2.4, vib=None, swell=.5, port=1.2)
        s.p('deep', k, 'D2/15.5', .1 * k / 4, .7, atk=2.5, rel=2.6, vib=None, swell=.4)
    for k, t, f in ((1, 2, 260), (5, .5, 330), (8, 3, 240), (13, 1, 300)):
        s.n('surge', k, t, f, 1, .7, pan=-.4 if k % 2 else .4)
    for k, t, q, p in ((0, 2.6, 'A3', -.6), (3, 1.3, 'D4', .5), (6, 3.4, 'A3', .7), (9, .8, 'E4', -.5), (11, 2.2, 'D4', .3), (14, 1.7, 'A3', -.7)):
        s.n('plop', k, t, q, 1, .6, pan=p)
    for k in range(0, 16, 2):
        s.p('sag', k, SAG, 0, .75, atk=.7, rel=1.1, vib=None, swell=.2)
        s.hole(k + 1, 2.5, .5, ('con_thin', 'con_dense'), .35)
    # 異管：A 低 40 音分起，潮汐自己漲落
    for k, d in ((0, 19), (5, 23), (11, 19)):
        s.p('odd', k, [(56.60, d * .35, .7, False), (56.72, d * .3, 1., True), (56.55, d * .35, .8, True)], 1, .75, atk=3., rel=3., vib=None, swell=.6)
        s.p('other', k + 1, [(68.6, d * .3, .8, False), (68.75, d * .25, 1., True)], 2, .7, atk=2.2, rel=2.6, vib=None, swell=.6)
    for k, t, q in ((2, 1.5, 56.6), (7, 3.25, 49.65), (10, .75, 56.6), (15, 2., 61.6)):
        s.n('knock', k, t, q, 2, .6, pan=.5)


def enter(s):
    s.n('surge', 0, 0, 260, 1, .8), s.n('plop', 0, 1.5, 'D4', 1, .7, pan=-.5), s.n('plop', 1, 2, 'A3', 1, .5, pan=.5)
    s.p('sag', 0, SAG, 0, .8, atk=.9, rel=1., vib=None)
    s.p('odd', 1, [(57, 1, .6, False), (56.6, 2.5, .9, True)], 0, .6, atk=.9, rel=1.2, vib=None)


def exit(s):
    s.mark(0, '異管先滑回 A，與原來的 A 合拍'), s.mark(1, '拍頻歸零後退出')
    s.p('odd', 0, [(56.6, 1, 1., False), (57, 3.5, .9, True), (57, 2.5, .6, True)], 0, .8, atk=.05, rel=1.6, vib=None)
    s.p('sag', 0, [(49.65, 1, 1., False), (50, 2, .9, True), (50, 3, .6, False)], 0, .7, atk=.05, rel=1.4, vib=None)
    s.p('tide', 0, 'A3/5', 0, .6, atk=.1, rel=1.8, vib=None, cresc=(1, .4)), s.n('plop', 1, 1.5, 'D5', 1, .6, pan=.3)
