"""F07 霜蟬／雪渡斷橋臺：雪的方向變了。112 BPM A 羽調式 (A C D E G)。
空氣＝擦弦冷霧：同一句先遠後近（殘響逐段抽掉）；雪勢加重只換和弦轉位，不加高頻。異物＝抹掉起音的石磬。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F07', 'F07_霜蟬_雪的方向變了', '雪的方向變了', '霜蟬／雪渡斷橋臺'
BPM, KEY, BASE = 112, 'A 羽調式（A C D E G）', 'B07'
BASE_LUFS = -19
HARM = (1, ['A A D A C D A E A G D A C G D E', 'D D A A C C G E A A D A C D G E'])
SPACE = dict(rt=2.8, bright=.45, pre=34, early=((44, .10), (97, .10), (151, .07)), seed=1707)
DUCK = dict(air=[('field', 3200, -4, 1.2), ('theme', 900, -1.5, 1.)], con=[('theme', 1700, -2, .9), ('threat', 880, -2, .8)])
STOP = '雪止：霧先收，之後只留一枚沒有殘響的 E5。'
CH = dict(
    far=Ch('air_thin', 'bow', -34, rev=1.3, body='viola', fc=700, noise=.35, players=2, spread=.9, eq=(('lp', 2600, 1),)),
    near=Ch('air_thin', 'bow', -34, rev=.04, body='viola', fc=900, noise=.40, players=2, spread=.6, eq=(('lp', 3000, 1),)),
    invh=Ch('air_dense', 'reed', -32, rev=.5, body='sheng', fc=450, width=.8, beat=.8, eq=(('lp', 2200, 1),)),
    cold=Ch('air_dense', 'airband', -34, rev=.4, bw=55, width=1.),
    blank=Ch('con_thin', 'modal', -32, rev=.6, mode='stone', t60=1.8, soft=.22, click=0),
    ghost=Ch('con_dense', 'modal', -31, rev=.7, mode='stone', t60=1.5, soft=.05, click=0),
    under=Ch('con_dense', 'tube', -33, rev=.4, parts=(1, 2, 3), tilt=.5, width=.7),
    lone=Ch('con_thin', 'modal', -28, rev=0., mode='stone', t60=.9, click=.06, clickf=3000),
)
# 每四小節同一組音、換轉位：最低音一路換，密度不變
INV = [('A3', 'E4', 'C5'), ('C4', 'E4', 'A4'), ('E4', 'G4', 'D5'), ('G3', 'D4', 'A4')]


def loop(s):
    s.mark(0, '霧在遠處'), s.mark(8, '霧縮到近處，殘響消失')
    for k, m in ((0, 'E4/3 ~D4/5'), (3, 'A4/3 ~G4/4'), (6, 'C5/2 ~A4/5')):
        s.p('far', k, m, 1, .7, atk=1.4, rel=1.8, vib=None, swell=.6)
    for k, m in ((8, 'E4/3 ~D4/4'), (10, 'A4/3 ~G4/3'), (12, 'C5/2 ~A4/4'), (14, 'D4/2 ~E4/4')):
        s.p('near', k, m, .5, .7, atk=1.1, rel=.7, vib=None, swell=.6)
    s.p('far', 14, 'E4/3 ~D4/4', 2, .5, atk=2., rel=1.8, vib=None, swell=.4)
    for i, q in enumerate(INV):
        for j, x in enumerate(q):
            s.p('invh', i * 4, f'{x}/13', .4 * j, .65, atk=1.6, rel=1.6, vib=None, swell=.4)
    for k, m in ((2, 'E4/5'), (7, 'A4/2 ~E4/4'), (11, 'D4/5'), (14, 'A3/6')):
        s.p('cold', k, m, 0, .65, atk=1.4, rel=1.5, vib=None, swell=.6)
    for k, t, q in ((0, 2, 'A4'), (1, 3, 'E5'), (3, .5, 'D5'), (5, 2.5, 'A4'), (7, 1, 'G4'), (9, 1.5, 'E5'), (10, 3.5, 'A4'), (13, .5, 'D5'), (14, 3, 'E5')):
        s.n('blank', k, t, q, 1, .7, pan=(-.6, .55)[k % 2])
    for k in range(16):
        for t, q in (((1.75, 'E4'), (3.25, 'A4')), ((.75, 'D4'), (2.25, 'G4'), (2.75, 'A4')))[k % 2]:
            s.n('ghost', k, t, q, 1, .55 + .1 * (k % 3 == 0), rev=(k + int(t)) % 3 == 0, pan=.6 * (-1) ** (k + int(t * 2)))
    for k in (0, 8):
        s.p('under', k, 'A2/13 r/1 E2/14', .5, .65, atk=2., rel=2.2, vib=None, swell=.4)


def enter(s):
    s.p('far', 0, 'E4/3 ~D4/3.5', .5, .7, atk=1.4, rel=1.4, vib=None), s.n('blank', 0, 1.5, 'A4', 1, .6, pan=-.5), s.n('blank', 1, 2, 'E5', 1, .7, pan=.5)


def exit(s):
    s.mark(1, '一枚沒有殘響的 E')
    s.p('near', 0, 'E4/3', 0, .6, atk=.1, rel=.6, vib=None, cresc=(1, .3)), s.n('lone', 1, 2, 'E5', 1, .8, hum=0)
