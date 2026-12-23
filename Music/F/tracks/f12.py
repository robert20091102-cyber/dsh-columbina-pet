"""F12 晷司・瑟菈／主爐日晷宮：日蝕。90 BPM D 小調向 D 大調借色。
異物＝黑球：低音 D 不動，繞著它的色彩音每小節換一個 (F G A E A B♭ E F♯)；空氣＝日冕轉暗：鐘聲的亮起音被撤掉，只剩浮起的鐘身。
退場回到電鋼琴的純音。另附 halt 出口：停爐，第二小節頭之後完全靜止。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F12', 'F12_晷司瑟菈_日蝕', '日蝕', '晷司・瑟菈／主爐日晷宮'
BPM, KEY, BASE = 90, 'D 小調向 D 大調借色', 'B12'
BASE_LUFS = -18.5
HARM = (1, ['D Bb G A F G A D Bb C D B G G A A', 'Bb C D B G G A A D Bb G A F G A D'])
SPACE = dict(rt=3.0, bright=.4, pre=32, early=((41, .14), (86, .12), (137, .08)), seed=2212)
DUCK = dict(air=[('field', 2600, -6, 1.3), ('threat', 2200, -4, 1.1)], con=[('threat', 147, -3, .9), ('theme', 260, -1.5, .7)])
STOP = '復電：黑球停在 D，電鋼琴 D4–A4 兩個純音收尾。停爐另用 halt 出口，第二小節第一拍起完全靜止。'
EXTRA = (('halt', 2, False, 1.),)
GATE_WET = 1.
CH = dict(
    dim=Ch('air_thin', 'modal', -33, rev=.7, mode='bell', t60=4., soft=.35, click=0, bright=.4, eq=(('lp', 1800, 1),)),
    dusk=Ch('air_thin', 'bow', -36, rev=.3, gm=None),
    shade=Ch('air_dense', 'reed', -32, rev=.7, body='sheng', fc=300, width=.9, beat=.6, eq=(('lp', 1100, 1),)),
    umbra=Ch('air_dense', 'bow', -32, rev=.4, gm=None, eq=(('lp', 600, 1),)),
    orb=Ch('con_thin', 'tube', -30, rev=.3, parts=(1, 2, 3, 4), tilt=.8, width=.5, drift=1.5),
    tint=Ch('con_thin', 'glass', -36, rev=.6, hair=.05, width=.9),
    orbit=Ch('con_dense', 'reed', -31, rev=.45, body='sheng', fc=700, width=.9, beat=1.1, eq=(('lp', 2400, 1),)),
    rim=Ch('con_dense', 'metal', -33, rev=.6, warp=1.5, width=.9, eq=(('lp', 2600, 1),)),
    ep=Ch('con_thin', 'ep', -29, rev=.25, t60=4.5, bright=.12, rel=.6),
)
TINT = ['F', 'G', 'A', 'E', 'A', 'Bb', 'E', 'F#']


def loop(s):
    s.mark(0, 'D 不動，色彩音每小節換'), s.mark(7, '借到 F♯')
    s.bed('dusk', [(180, .4, 1., 3), (480, .4, .5, 4)], depth=.5)
    s.bed('umbra', [(65, .4, 1., 3), (160, .4, .8, 5), (330, .4, .4, 4)], depth=.5, width=.9)
    for k, t, q in ((0, 0, 'D4'), (1, 2.5, 'D4'), (2, 2, 'A4'), (4, 0, 'A4'), (5, 1.5, 'D4'), (7, 0, 'F#4'), (8, 0, 'D4'), (9, 2.5, 'D4'), (10, 2, 'A4'), (12, 0, 'A4'), (13, 1.5, 'D4'), (15, 0, 'F#4')):
        s.n('dim', k, t, q, 4, .7, pan=(-.55, .55)[(k + int(t)) % 2])
    for k in range(0, 16, 4):
        s.p('shade', k, 'D3/15', .3, .6, atk=2.2, rel=2., vib=None, swell=.4), s.p('orb', k, 'D2/15.4', .2, .8, atk=1.8, rel=2., vib=None, swell=.2)
        s.p('shade', k + 2, 'D4/6', 0, .4, atk=1.8, rel=1.8, vib=None, swell=.5)
    P = dict(atk=.6, rel=.9, vib=None, swell=.6)
    for k in range(16):
        q = TINT[k % 8]
        s.p('tint', k, f'{q}{5 if q in ("E", "F", "F#", "G") else 4}/3', .4, .6, **P)
        s.p('orbit', k, f'{q}3/2.6', .7, .7, **P)
        s.p('orbit', k, f'{q}4/1.6', 2.1, .45, **P)
        if k % 2 == 0:
            s.p('rim', k, f'{"D"}{3 if k % 4 else 4}/5', 1.5, .6, atk=1.4, rel=1.6, vib=None, swell=.6)


def enter(s):
    s.p('orb', 0, 'D2/7', 0, .8, atk=1.4, rel=1.4, vib=None), s.n('dim', 0, 1, 'D4', 4, .7, pan=-.4), s.n('dim', 1, 1, 'D4', 4, .6, pan=.5), s.p('orbit', 0, 'A3/2', 4.5, .45, atk=.8, rel=.8, vib=None)


def exit(s):
    s.mark(1, '電鋼琴純音 D4、A4')
    s.p('orb', 0, 'D2/3', 0, .7, atk=.05, rel=1.2, vib=None, cresc=(1, .3)), s.n('ep', 1, 0, 'D4', 3.5, .7, hum=0), s.n('ep', 1, 1.5, 'A4', 3, .55, hum=0)


def halt(s):
    s.mark(0, '停爐'), s.mark(1, '之後完全靜止')
    s.p('orb', 0, 'D2/3.4', 0, .8, atk=.05, rel=.05, vib=None, cresc=(1, .5)), s.p('orbit', 0, 'D3/2.6', 0, .5, atk=.05, rel=.3, vib=None, cresc=(1, .2)), s.n('dim', 0, 0, 'D4', 3, .5)
    s.hole(1, 0, 99, None, 0.)
