"""F08 Raven／第五簽字人・風切驗車場：風切走廊。132 BPM D 多利亞。
空氣＝兩條互逆濾波的帶狀合成器，平常相距五度 (D–A)；濃重時兩條往中間的 F 靠攏，再分開。
兩條各自左右對稱，旋轉只發生在音色，不給方向線索。異物＝鏽蝕的金屬弦，同一音高輪流換泛音。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F08', 'F08_Raven_風切走廊', '風切走廊', 'Raven／第五簽字人・風切驗車場'
BPM, KEY, BASE = 132, 'D 多利亞', 'B08'
BASE_LUFS = -17.5
HARM = (1, ['D D G G D C G A D D F C G G A A', 'F F C C G G A A D D G G F C G A', 'D D G G F C G A D D G G F C A A', 'G G D D F F C A D D G G F C G A'])
TRIM = dict(air_thin=-18, air_dense=-14, con_thin=-17.5, con_dense=-13.5)      # 給小提琴長線留空間
SPACE = dict(rt=1.4, bright=.45, pre=16, early=((19, .16), (43, .13), (88, .10)), seed=1808)
DUCK = dict(air=[('field', 900, -4, 1.3), ('theme', 620, -2, .7)], con=[('pulse', 1300, -2, .9), ('theme', 440, -1.5, .7)])
STOP = '兩條帶回到相距五度的 D–A，同時收弓。'
CH = dict(
    rib1=Ch('air_thin', 'ribbon', -34, rev=.35, period=7.27, width=.7, lo=280, hi=2400),
    rib2=Ch('air_thin', 'ribbon', -34, rev=.35, period=7.27, inv=True, width=.7, lo=280, hi=2400),
    con1=Ch('air_dense', 'ribbon', -32, rev=.4, period=5.45, width=.9, lo=250, hi=1900),
    con2=Ch('air_dense', 'ribbon', -32, rev=.4, period=5.45, inv=True, width=.9, lo=250, hi=1900),
    haze=Ch('air_dense', 'bow', -33, rev=.2, gm=None),
    rust=Ch('con_thin', 'pluck', -32, rev=.3, body='ruan', t60=.8, bright=.6, damp=.4, nail=.12, width=1.2),
    grind=Ch('con_dense', 'ribbon', -31, rev=.25, period=3.64, width=.5, lo=160, hi=1200),
    scale=Ch('con_dense', 'modal', -34, rev=.5, mode='plate', t60=.7, soft=.01, click=.05, eq=(('lp', 3200, 1),)),
)


def loop(s):
    s.mark(0, '相距五度'), s.mark(5, '兩條往 F 靠攏'), s.mark(10, '分開')
    a, b = 62, 69
    for k in (0, 8):
        s.p('rib1', k, [(a, 31.5, 1., False)], 0, .7, atk=2., rel=1.8, vib=None, swell=.2)
        s.p('rib2', k, [(b, 31.5, 1., False)], 0, .7, atk=2., rel=1.8, vib=None, swell=.2)
    L = dict(atk=2.2, rel=2., vib=None, swell=.3)
    s.p('con1', 0, [(50, 16, .7, False), (53, 16, 1., True), (53, 8, 1., False), (50, 22, .8, True)], 0, .7, **L)
    s.p('con2', 0, [(57, 16, .7, False), (53, 16, 1., True), (53, 8, 1., False), (57, 22, .8, True)], 0, .7, **L)
    s.bed('haze', [(380, .5, .9, 5), (1000, .5, .45, 7), (170, .4, .6, 3)], depth=.6, width=1.)
    for k in range(16):                         # 同一個 D／A，每次換觸弦點與泛音：旋轉只在音色
        for i, t in enumerate(((.75, 2.0, 3.25), (.5, 1.75, 3.0))[k % 2]):
            j = (k * 3 + i) % 5
            s.n('rust', k, t, 'D3' if (k + i) % 3 else 'A3', .5, .6 - .06 * i, pos=(.08, .14, .22, .33, .45)[j], harm=(0, 0, 2, 3, 2)[j], pan=0)
        if k % 2:
            s.n('scale', k, (1.25, 2.75, .25, 3.5)[k // 2 % 4], ('A4', 'D4')[k // 2 % 2], .5, .6, pan=(-.6, .6)[k // 2 % 2])
    for k in range(0, 16, 2):
        s.p('grind', k, 'D2/5 r/.5 A2/1.5', (.5, .25)[k // 2 % 2], .7, atk=.25, rel=.4, vib=None, swell=.4)


def enter(s):
    s.p('rib1', 0, 'D4/7', 0, .7, atk=1.6, rel=1., vib=None), s.p('rib2', 0, 'A4/6', 1, .7, atk=1.6, rel=1., vib=None)
    for t in (1.75, 4.5, 6.25):
        s.n('rust', 0, t, 'D3', .5, .6, pos=.1)


def exit(s):
    s.mark(0, '回到五度'), s.mark(1, '第三拍同時收弓')
    s.p('con1', 0, [(53, .5, 1., False), (50, 2, 1., True), (50, 3.5, .8, False)], 0, .7, atk=.05, rel=.12, vib=None), s.p('con2', 0, [(53, .5, 1., False), (57, 2, 1., True), (57, 3.5, .8, False)], 0, .7, atk=.05, rel=.12, vib=None)
    s.n('rust', 0, 1.75, 'D3', .5, .5, pos=.1), s.n('rust', 1, 2, 'A3', .8, .5, pos=.2)
