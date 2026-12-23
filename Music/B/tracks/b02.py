"""B02 斗篷女／斷郵高架・風廊轉運庭  108 BPM  C♯ 小調
主音色：摩擦玻璃 (glass)、中提琴弓背 (vla 近指板的長弓＋rico 弓桿彈跳)。第三聲：二階的暗紅失真低弦 (red) 與逆向泛音 (back)。
一長兩短的風；旋律永遠從弱拍進、跨過重拍；低音晚半小節，落在第三拍。
左右聲道保持對稱：回音一律兩側等量，音樂不透露瞬移方向。"""
from engine.score import Ch, parse
ID, DIR, TITLE, PLACE = 'B02', 'B02_斗篷女', '斗篷女', '斷郵高架・風廊轉運庭'
BPM, KEY, LUFS = 108, 'C♯ 小調', -18.5
COLOURS = ['摩擦玻璃', '中提琴弓背', '暗紅失真低弦與逆向泛音（二階才出現）']
SPACE = dict(rt=2.6, bright=.55, pre=30, early=((31, .14), (83, .12), (139, .10)), seed=202)
CH = dict(
    wind=Ch('field', 'bow', -30, rev=.2, gm=None),
    shard=Ch('field', 'modal', -29, rev=1.0, gm=98, mode='stone', t60=1.6, soft=.01, click=.05, echo=(1.5, .5, .7)),
    low=Ch('pulse', 'bass', -20.5, rev=.06, gm=38, fc=330, sub=.7, eq=(('lp', 1200, 1),)),
    fall=Ch('pulse', 'drum', -23, rev=.25, drum=36, t60=.6, drop=1.6, thud=.3),
    rico=Ch('pulse', 'pluck', -25, rev=.2, gm=45, body='viola', t60=.35, bright=.55, damp=.5, nail=.6, choke=.10),
    glass=Ch('theme', 'glass', -21.5, rev=.45, gm=92, hair=.06, width=.45),
    vla=Ch('theme', 'bow', -21, rev=.3, gm=41, body='viola', fc=1500, noise=.14),
    ghost=Ch('threat', 'glass', -29, rev=1.1, gm=92, hair=.15, width=.7, echo=(1.75, .55, .8)),
    blade=Ch('threat', 'burst', -29, rev=.06, gm=None, bw=.5, t60=.16, atk=.05, curve=2.),
    red=Ch('threat', 'bow', -23, rev=.18, gm=43, body='cello', fc=1300, noise=.06, players=2, spread=.35, grit=.7, eq=(('pk', 1800, -4, .8),)),
    back=Ch('threat', 'pluck', -26, rev=.6, gm=46, harm=2, t60=1.8, bright=.6, nail=0),
)
T = ['r/1.5 G#4/3 A4/.5*.8 F#4/.5*.8 | ~E4/3 D#4/.5*.8 F#4/.5*.8 ~G#4/4 r/2.5',
     'r/2.5 C#5/3 B4/.5*.8 G#4/.5*.8 | ~A4/3 G#4/.5*.8 E4/.5*.8 ~F#4/3.5 r/2',
     'r/1.5 E5/2.5 D#5/.5*.8 C#5/.5*.8 | ~B4/3 A4/.5*.8 G#4/.5*.8 ~C#5/4.5 r/2.5',
     'r/3.5 G#4/2.5 F#4/.5*.8 D#4/.5*.8 | ~E4/2.5 D#4/.5*.8 C#4/.5*.8 ~D#4/3 r/2.5']
G = dict(atk=.28, rel=.5, port=.10, vib=None, swell=.3)
V = dict(atk=.12, rel=.25, port=.06, vib=(15, 5.3, .4), swell=.25)
CH4 = dict(C=('C#2', 'G#2', 'C#3 G#3 E3'), A=('A1', 'E2', 'A2 E3 C#3'), F=('F#1', 'C#2', 'F#2 C#3 A3'), G=('G#1', 'D#2', 'G#2 D#3 B2'), E=('E2', 'B2', 'E3 B3 G#3'), B=('B1', 'F#2', 'B2 F#3 D#3'))


def tail(i, k):
    """取第 i 句最後 k 個音，放回它在句中原本的位置：旋律從尾端長出。"""
    ns = parse(T[i])
    idx = [j for j, x in enumerate(ns) if x[0] is not None]
    cut = idx[-k] if k < len(idx) else idx[0]
    return [(None if j < cut else m, d, v, sl and j > cut) for j, (m, d, v, sl) in enumerate(ns)]


def windbed(s, **k):
    s.bed('wind', [(210, .5, .9, 5), (700, .35, .45, 8), (1900, .5, .20, 7), (5600, .7, .16, 6)], depth=.8, **k)


def bassbar(s, k, h, v=.8, p2=False):
    a, b, _ = CH4[h]
    s.p('low', k, f'{a}/1.75', 2, v, atk=.015, rel=.12, vib=None)          # 第三拍才落
    s.p('low', k + 1, f'{b}/.4', .5, v * .5, atk=.01, rel=.06, vib=None)
    s.n('fall', k, 2, 'C#1', 1, v * .95), s.n('fall', k + 1, 2, 'C#1', 1, v * .7)
    s.p('low', k + 1, f'{a}/1.25', 2, v * .8, atk=.015, rel=.1, vib=None)
    if p2:
        s.p('low', k, f'{a}/.3 r/.2 {a}/.3', .5, v * .5, atk=.01, rel=.05, vib=None), s.n('fall', k + 1, 3.5, 'C#1', 1, v * .45), s.n('fall', k, 3.25, 'C#1', 1, v * .4)


def ric(s, k, h, v=.55, dense=False, var=0):
    q = CH4[h][2].split()
    for b in range(8):
        if (b + var) % 8 == 5 and not dense:
            continue
        s.n('rico', k, b, q[b % 3], .3, v), s.n('rico', k, b + .5, q[(b + 1) % 3], .2, v * .6), s.n('rico', k, b + .75, q[(b + 1) % 3], .2, v * .75)
        if dense and b % 2:
            s.n('rico', k, b + .25, q[(b + 2) % 3], .2, v * .5)


def intro(s):
    s.mark(0, '雨棚斷口的風')
    windbed(s, pts=((0, .4), (2, 1.1), (4, 1)))
    s.p('glass', 0, 'G#4/4 A4/.75 F#4/.75 ~G#4/3', 1.5, .5, **{**G, 'atk': .8})
    s.n('shard', 0, 3, 'C#6', 1, .5), s.n('shard', 2, 1.5, 'G#5', 1, .5), s.p('vla', 2, 'C#4/3 D#4/.5 E4/.5 ~D#4/2.5', 1.5, .5, **V)
    bassbar(s, 0, 'C', .5), bassbar(s, 2, 'G', .65), ric(s, 2, 'G', .35), s.p('ghost', 2, 'D#5/3', 2.5, .4, **G)


def p1(s):
    s.arc((0, .92), (10, 1), (17, .88), (26, 1.05), (32, .92))
    windbed(s)
    prog = 'CCAF' 'CAFG' 'EBAG' 'CAFG'
    for i, h in enumerate(prog):
        bassbar(s, i * 2, h, .8), ric(s, i * 2, h, .55 if not 8 <= i < 10 else .35, var=i * 3)
    s.mark(0, '玻璃先唱'), s.mark(8, '中提琴接'), s.mark(16, '對位'), s.mark(24, '齊奏八度')
    s.p('glass', 0, T[0], 0, .72, tr=12, **G), s.p('glass', 4, T[1], 0, .72, **G)
    s.p('vla', 5, 'E4/2 F#4/.5 C#4/.5 ~A3/2', 2.5, .5, **V)
    s.p('vla', 8, T[0], 0, .78, **V), s.p('vla', 12, T[3], 0, .75, **V)
    s.p('glass', 10, 'B5/2.5 A5/.5 F#5/.5 ~G#5/3', 1.5, .5, **G), s.p('glass', 14, 'B5/3 A5/.5 G#5/.5', 2.5, .5, **G)
    s.p('glass', 16, T[2], 0, .72, **G), s.p('vla', 16, 'r/3.5 B3/3 C#4/.5 D#4/.5 | ~E4/3.5 C#4/1 ~G#3/3', 0, .62, **V)
    s.p('glass', 20, 'r/2.5 A5/3 G#5/.5 E5/.5 | ~F#5/3 E5/.5 D#5/.5 ~D#5/3', 0, .66, **G), s.p('vla', 21, 'F#4/3 E4/.5 C#4/.5 ~B#3/4', 1.5, .62, **V)
    s.p('vla', 24, T[0], 0, .8, **V), s.p('glass', 24, T[0], 0, .55, tr=12, **G), s.p('vla', 28, T[3], 0, .78, **V), s.p('glass', 28, T[3], 0, .5, tr=12, **G)
    # 斷續回音：遠的先消失，近處乾而短
    for k, t, q, d in ((3, 1.5, 'C#6', 3.25), (7, .5, 'A5', 2), (13, 2.5, 'F#5', 3.75), (18, .5, 'B5', 2.75), (23, 1.5, 'D#6', 1.75), (30, .5, 'G#5', 3)):
        s.n('shard', k, t, q, 1, .7), s.p('ghost', k, f'{q}/1.5', t + .25, .5, tr=-12, **G)
        s.n('blade', k, t + d, 5200, .3, .8)


def trans(s):
    s.mark(0, '暗紅滲入')
    windbed(s, pts=((0, 1.6), (1, .5), (2, 1.2)))
    s.p('red', 0, 'C#2/2 ~B#1/2 ~C#2/3.5', .5, .85, atk=.12, rel=.4, vib=None), s.n('fall', 0, 2, 'C#1', 1, 1.), s.n('fall', 1, 2, 'C#1', 1, .95), s.p('low', 0, 'C#2/1.75 r/2.25 C#2/1.75', 2, .85, atk=.015, vib=None)
    s.p('glass', 0, 'G#5/1.5 F#5/.25 E5/.25 ~D#5/2', .5, .7, **G)
    for k, t, q in ((0, 2, 'G#4'), (0, 3.5, 'E5'), (1, 1, 'C#5'), (1, 3, 'G#4'), (1, 4, 'C#4')):
        s.n('back', k, t, q, 1, .7, rev=True)
    ric(s, 0, 'C', .55, True), s.n('shard', 0, 0, 'C#6', 1, .7), s.p('ghost', 1, 'C#5/2', .5, .5, **G), s.n('blade', 0, .5, 5200, .3, .9)


def p2(s):
    s.arc((0, .96), (12, 1.02), (16, .95), (26, 1.06), (32, .98))
    windbed(s)
    prog = 'CGAF' 'CAFG' 'CEAF' 'CAFG'
    for i, h in enumerate(prog):
        bassbar(s, i * 2, h, .88, True), ric(s, i * 2, h, .6, True, i)
        a, b, _ = CH4[h]
        s.p('red', i * 2, f'{a}/2.5 {b}/.5*.8 {b}/.5*.8', 1.5 if i % 2 else .5, .78, tr=12 if a in ('F#1', 'G#1') else 0, atk=.05, rel=.2, vib=(20, 6, .6))
        s.p('red', i * 2 + 1, f'{b}/2 {a}/.5*.8', 2.5 if i % 4 < 2 else 1.5, .62, tr=0 if a not in ('F#1', 'G#1') else 12, atk=.05, rel=.2, vib=None)
    s.mark(0, '熟悉的旋律從尾端長回'), s.mark(16, '完整回來')
    for j, (i, k) in enumerate(((0, 2), (1, 4), (0, 5), (3, 6))):
        s.p('vla', j * 4, tail(i, k), 0, .8, **V)
        s.p('glass', j * 4, tail(i, max(1, k - 1)), 0, .55, tr=12, **G)
    for k, t, q in ((1, .5, 'G#5/1.75 A5/.25*.8 ~F#5/1.5'), (5, 1.5, 'C#5/1.75 B4/.25*.8 ~G#4/1.5'), (8, 1.5, 'E5/1.75 D#5/.25*.8 ~C#5/1.5'), (12, .5, 'G#4/1.75 F#4/.25*.8 ~D#4/1.5')):
        s.p('glass', k, q, t, .42, **G)            # 斷片：人還在遠端
    for j, i in enumerate((0, 1, 2, 3)):
        s.p('vla', 16 + j * 4, T[i], 0, .86, tr=0 if i != 3 else 0, **V), s.p('glass', 16 + j * 4, T[i], 0, .6, tr=12 if i in (0, 3) else 0, **G)
        s.p('ghost', 16 + j * 4, tail(i, 2), 1.5, .45, tr=0, **G)
    for k, t, q in ((1, 1, 'G#4'), (2, 3.5, 'E5'), (4, .5, 'C#5'), (6, 2.5, 'A4'), (8, 1.5, 'G#5'), (9, 3, 'E5'), (11, .5, 'C#5'), (13, 2, 'D#5'), (15, 3.5, 'G#4'), (17, 1.5, 'C#5'), (19, .5, 'B4'),
                    (21, 3, 'F#5'), (22, 1.5, 'E5'), (25, 2.5, 'C#5'), (26, .5, 'A4'), (28, 3.5, 'D#5'), (30, 1.5, 'G#4')):
        s.n('back', k, t, q, 1, .7, rev=True)
    for k, t, q, d in ((3, .5, 'C#6', 2.75), (10, 1.5, 'E6', 1.75), (14, .5, 'D#6', 3.25), (20, 2.5, 'A5', 3), (27, .5, 'F#5', 2.25)):
        s.n('shard', k, t, q, 1, .7), s.n('blade', k, t + d, 5200, .3, .85)


def out(s):
    s.mark(1, '人還在遠端，聲音先走')
    windbed(s, pts=((0, 1), (3, 1.2), (5, .4)))
    s.p('vla', 0, 'G#4/2 F#4/.5*.8 E4/.5*.8 ~D#4/4', .5, .7, **{**V, 'rel': .8}), s.p('low', 0, 'C#2/3', 2, .8, atk=.02, rel=.8, vib=None), s.n('fall', 0, 2, 'C#1', 1, .85)
    s.p('red', 0, 'C#2/2', 0, .5, atk=.05, rel=.8, vib=None), s.p('glass', 2, 'E5/2.5 D#5/.5 C#5/.5 ~G#5/4', .5, .5, **{**G, 'rel': 1.2}, cresc=(1, .6))
    s.n('shard', 1, 2, 'G#5', 1, .6), s.n('shard', 3, .5, 'C#6', 1, .45), s.n('back', 0, 3, 'C#5', 1, .5, rev=True), s.p('ghost', 1, 'G#4/3', 2.5, .4, **G)
