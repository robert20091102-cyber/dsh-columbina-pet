"""F11 卡俄斯／山口總調度場：白潮穿山。144 BPM B 小調。
空氣＝白潮（低中頻的潮聲與隧道壓力，不做嘶聲）；異物＝窄弦原本三個音，中間那個音逐小節被同音高的噪聲吞掉，最後只聽兩個音高。
潮汐週期不對齊小節，不能當倒數。只在場地異變確認後由程式加濃。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F11', 'F11_卡俄斯_白潮穿山', '白潮穿山', '卡俄斯／山口總調度場'
BPM, KEY, BASE = 144, 'B 小調', 'B11'
BASE_LUFS = -17
HARM = (1, ['B B G A B D E F# B B G A B D E F#', 'E E B B G A F# F# B B G A B D E F#', 'B B G A B D E F# E E B B G A F# F#'])
SPACE = dict(rt=2.2, bright=.4, pre=24, early=((33, .16), (74, .14), (131, .10)), seed=2111)
DUCK = dict(air=[('field', 700, -4, 1.4), ('threat', 2600, -2.5, 1.)], con=[('theme', 520, -2.5, .7), ('pulse', 330, -2, .7)])
STOP = '潮退：被吞掉的第三音回來，三音齊響一次後停。'
CH = dict(
    tide=Ch('air_thin', 'bow', -34, rev=.3, gm=None),
    press=Ch('air_dense', 'bow', -31, rev=.5, gm=None, eq=(('lp', 520, 1),)),
    wave=Ch('air_dense', 'burst', -32, rev=.4, gm=None, bw=1., t60=2.2, atk=1.3, curve=1.6, eq=(('lp', 1800, 2),)),
    outer=Ch('con_thin', 'bow', -32, rev=.35, body='violin', fc=1100, noise=.06, players=2, spread=.9),
    third=Ch('con_thin', 'bow', -34, rev=.35, body='viola', fc=1100, noise=.08, players=2, spread=.5),
    eat=Ch('con_dense', 'airband', -30, rev=.3, bw=90, width=.9, h2=.1),
    hold=Ch('con_dense', 'bow', -32, rev=.4, body='cello', fc=800, noise=.12, players=2, spread=.9),
)
# (外聲一, 外聲二, 被吞的第三音)；第 7–8 小節換到 F♯–C♯，避開 A♯ 旁的 B
CELL = [('B', 'E', 'D')] * 2 + [('B', 'E', 'D')] * 2 + [('B', 'E', 'D')] + [('B', 'E', 'A')] + [('F#', 'C#', 'E')] * 2


def loop(s):
    s.mark(0, '窄弦三音'), s.mark(4, '第三音開始被吞'), s.mark(12, '只剩兩個音高')
    s.bed('tide', [(320, .5, .9, 5), (820, .5, .6, 7), (1700, .4, .2, 3)], depth=.9, width=1.)
    s.bed('press', [(75, .4, 1., 3), (150, .4, .9, 4), (330, .4, .5, 5)], depth=.7, width=.9)
    for t, f in ((3.3, 480), (14.6, 360), (23.1, 620), (37.8, 420), (46.4, 540), (57.9, 380)):
        s.n('wave', 0, t, f, 1, .75, pan=.5 * (-1) ** int(t))
    O = dict(atk=.35, rel=.6, vib=None, swell=.25)
    for e in (0, 8):
        for b0, n in ((0, 6), (6, 2)):
            a, b, _ = CELL[b0]
            s.p('outer', e + b0, f'{a}{4 if a == "B" else 4}/{n * 4 - .3}', .1, .65, **O), s.p('outer', e + b0, f'{b}{4 if b != "C#" else 5}/{n * 4 - .3}', .1, .6, **O)
            s.p('hold', e + b0, f'{a}{2 if a == "B" else 2}/{n * 2 - .3} {a}{3 if a == "B" else 3}/{n * 2 - .3}', .2, .6, atk=.8, rel=.9, vib=None, swell=.5)
    for k in range(16):
        q = CELL[k % 8][2]
        w = max(0., 1 - max(0, k - 3) / 8)              # 0–3 小節完整，之後每小節更早被吞，第 12 小節起完全消失
        if w > .05:
            s.p('third', k, f'{q}{5 if q == "D" else 4}/{max(.4, 3.7 * w)}', .1, .4 + .3 * w, atk=.12, rel=.4, vib=None, cresc=(1, .7))
        d = 3.8 - 2.6 * w if w < 1 else 0
        if d:
            s.p('eat', k, f'{q}{5 if q == "D" else 4}/{d}', 3.9 - d, .5 + .25 * (1 - w), atk=min(1., d * .3), rel=.25, vib=None, cresc=(.7, 1.1))


def enter(s):
    s.n('wave', 0, 1, 420, 1, .8), s.p('outer', 0, 'B4/6.5', 1, .6, atk=1.2, rel=1., vib=None), s.p('outer', 0, 'E4/5', 2.5, .55, atk=1.2, rel=1., vib=None), s.p('third', 1, 'D5/2.5', 0, .5, atk=.5, rel=.5, vib=None)


def exit(s):
    s.mark(1, '三音齊響一次')
    s.p('eat', 0, 'D5/3', 0, .6, atk=.05, rel=.4, vib=None, cresc=(1, .2)), s.n('wave', 0, .5, 360, 1, .5)
    for ch, q in (('outer', 'B4'), ('outer', 'E4'), ('third', 'D5')):
        s.p(ch, 1, f'{q}/2', 0, .7, atk=.06, rel=.9, vib=None, cresc=(1, .4))
