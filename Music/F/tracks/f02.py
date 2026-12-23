"""F02 斗篷女／斷郵高架・風廊轉運庭：風廊倒吹。108 BPM C♯ 小調。
空氣＝倒吹的風（玻璃短音倒序，越靠近樂句開頭越密，位置每句不同）；異物＝暗紅荊棘的貼弦雜音，只在低血量後由程式開啟。
左右對稱，不透露瞬移方向（沿用 B02 的規矩）。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F02', 'F02_斗篷女_風廊倒吹', '風廊倒吹', '斗篷女／斷郵高架・風廊轉運庭'
BPM, KEY, BASE = 108, 'C♯ 小調', 'B02'
BASE_LUFS = -18.5
HARM = (2, ['C# C# A F# C# A F# G#', 'E B A G# C# A F# G#', 'C# G# A F# C# A F# G#', 'C# E A F# C# A F# G#'])
ALLOW = ((8, 9),)      # G♯ 壓 A：B02 主題本身的長音
SPACE = dict(rt=2.6, bright=.5, pre=30, early=((31, .14), (83, .12), (139, .10)), seed=1202)
GATE_WET = 1.
DUCK = dict(air=[('field', 700, -3, 1.2), ('theme', 2600, -2, .9)], con=[('threat', 220, -2.5, 1.), ('pulse', 400, -2, .8)])
STOP = '第二小節前半為止全部收掉（連殘響），留半拍無聲縫，之後的風是 B02 原來的風。'
GAP = (1, 1.5, .5)     # 無聲縫：退場第二小節第 2.5 拍起半拍
CH = dict(
    back=Ch('air_thin', 'bow', -36, rev=.3, gm=None),
    shardL=Ch('air_thin', 'modal', -34, pan=-.6, rev=.5, mode='stone', t60=1.1, soft=.02, click=0),
    shardR=Ch('air_thin', 'modal', -34, pan=.6, rev=.5, mode='stone', t60=1.1, soft=.02, click=0),
    gust=Ch('air_dense', 'airband', -32, rev=.5, bw=60, width=1.),
    rub=Ch('air_dense', 'glass', -33, rev=.6, hair=.22, width=.9),
    bank=Ch('air_dense', 'rise', -35, rev=.4, gm=None, bw=.7, eq=(('lp', 3000, 1),)),
    thorn=Ch('con_thin', 'bow', -33, rev=.25, body='viola', fc=2600, noise=.45, players=2, spread=.8, eq=(('hp', 180, 2), ('pk', 1900, -3, .7))),
    prick=Ch('con_thin', 'pluck', -36, rev=.3, body='viola', t60=.3, bright=.6, damp=.5, nail=.9, choke=.08),
    vine=Ch('con_dense', 'bow', -30, rev=.3, body='cello', fc=1300, noise=.2, players=2, spread=.8, grit=.6, eq=(('pk', 1900, -4, .8),)),
    burr=Ch('con_dense', 'bow', -34, rev=.35, body='cello', fc=2200, noise=.5, players=2, spread=.9, trem=13, eq=(('pk', 1900, -3, .8),)),
)
SAFE = [('C#', 'G#', 'E'), ('G#', 'G#', 'B'), ('C#', 'E', 'A'), ('C#', 'G#', 'F#'), ('C#', 'G#', 'E'), ('E', 'C#', 'A'), ('F#', 'C#', 'A'), ('G#', 'D#', 'B')]


def loop(s):
    s.mark(0, '每四小節一句：倒序玻璃往句首倒灌'), s.mark(4, '荊棘從第五小節開始纏')
    s.bed('back', [(260, .5, .9, 5), (760, .4, .7, 7), (1700, .5, .3, 6)], depth=.85, width=1.)
    r = s.rng
    for e in range(4):
        k = e * 4
        # 越靠近下一句開頭越密，但起點、數目、間隔每句都不同，最後一粒也不貼在重拍上
        n = (7, 9, 6, 8)[e]
        for i in range(n):
            t = 15.4 - (1 - (i + r.uniform(-.2, .2)) / n) ** 1.7 * (9 + 1.5 * e)
            c = SAFE[(k + int(t // 4)) // 2 % 8]
            q = c[i % 3] + '56'[i % 2 if c[i % 3] not in ('A', 'B') else 0]
            s.n('shardL', k, t, q, .5, .45 + .4 * i / n, rev=True), s.n('shardR', k, t + (.12 if e % 2 else -.12), q, .5, .45 + .4 * i / n, rev=True)
        s.n('bank', k + 3, (3.1, 3.6, 2.7, 3.3)[e], 620, 4.2, .7)
    for k in range(8):
        a, b, _ = SAFE[k]
        s.p('gust', k * 2, f'{a}{5 if a not in ("G#", "A") else 4}/3 ~{b}{4 if b != "C#" else 5}/3.5', .5, .65, atk=.8, rel=1.2, vib=None, swell=.7, cresc=(.7, 1.2))
    for k, m in ((1, 'G#5/3'), (4, 'E5/2 ~C#5/3'), (9, 'C#6/3.5'), (12, 'C#6/2 ~A5/2')):
        s.p('rub', k, m, 1.5, .6, atk=1.2, rel=.12, vib=None, cresc=(.5, 1.3))
    for k in range(8):
        a, b, c = SAFE[k]
        o = {'G#': 2, 'A': 2, 'B': 2}
        s.p('thorn', k * 2, f'{a}{o.get(a, 3) + 1}/.5 r/.75 {a}{o.get(a, 3) + 1}/.25 r/1.5 {b}{o.get(b, 3) + 1}/1.5', (.5, 1.25, .75)[k % 3], .7, atk=.02, rel=.12, vib=None, gate=.9)
        for t in ((2.25, 5.5), (3.75, 6.25, 6.5), (1.25, 4.75))[k % 3]:
            s.n('prick', k * 2, t, f'{b}4', .2, .6, pan=(-.6, .6)[int(t * 4) % 2])
        s.p('vine', k * 2, f'{a}{o.get(a, 3)}/3 ~{b}{o.get(b, 3)}/3', (1.5, .75)[k % 2], .75, atk=.5, rel=.5, vib=None, cresc=(.6, 1.2), port=.2)
        if k in (1, 3, 4, 6):
            s.p('burr', k * 2 + 1, f'{b}{o.get(b, 3) + 1}/2.5', 1., .6, atk=.7, rel=.3, vib=None, cresc=(.5, 1.2))


def enter(s):
    for i, (t, q) in enumerate(((2.5, 'G#5'), (4.2, 'C#6'), (5.4, 'E5'), (6.2, 'G#5'), (6.8, 'C#6'), (7.3, 'E5'))):
        s.n('shardL', 0, t, q, .5, .4 + .07 * i, rev=True), s.n('shardR', 0, t + .1, q, .5, .4 + .07 * i, rev=True)
    s.n('bank', 1, 3.4, 620, 5, .8), s.p('thorn', 0, 'C#4/.5 r/2 G#3/.25 r/1.25 C#4/1', 2, .6, atk=.03, rel=.15, vib=None)


def exit(s):
    s.mark(1, '第 2.5 拍起半拍全靜')
    s.n('bank', 1, 1.5, 620, 5, 1.), s.p('thorn', 0, 'C#4/.5 r/1 G#3/1.5', .5, .6, atk=.02, rel=.1, vib=None, cresc=(1, .4))
    for t, q in ((1.5, 'C#6'), (3.2, 'G#5'), (4.6, 'E5'), (5.4, 'C#5')):
        s.n('shardL', 0, t, q, .5, .6, rev=True), s.n('shardR', 0, t, q, .5, .6, rev=True)
    s.hole(1, 1.5, 99, None, 0.)          # 之後全部歸零：包含殘響
