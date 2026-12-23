"""F10 玄曜／倒懸鑄造井：倒懸重力。92 BPM E♭ 小調。
空氣＝失重的豎井（和聲先懸兩拍，再由高往低排）；異物＝重量對調：大鑄件只剩輕輕的浮起，最小的碎屑反而落成低音。
B10 各循環位置最多遇到四個根音，只用 E♭ G♭ A♭ D♭（B♭ 會和 C♭ 撞）。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F10', 'F10_玄曜_倒懸重力', '倒懸重力', '玄曜／倒懸鑄造井'
BPM, KEY, BASE = 92, 'E♭ 小調', 'B10'
BASE_LUFS = -18.5
HARM = (1, ['Eb Eb Cb Cb Ab Ab Eb Bb Eb Gb Cb Ab Bb Bb Eb Eb', 'Cb Cb Ab Ab Eb Db Cb Bb Eb Eb Cb Cb Ab Ab Bb Bb', 'Eb Eb Cb Cb Ab Ab Bb Bb Eb Gb Cb Ab Db Db Bb Bb', 'Eb Eb Cb Cb Ab Ab Gb Bb Eb Eb Cb Ab Cb Cb Bb Bb'])
SPACE = dict(rt=3.2, bright=.4, pre=40, early=((52, .16), (104, .14), (171, .10)), seed=2010, modes=((77.8, 1.8, .4), (233, 1.2, .4)))
DUCK = dict(air=[('field', 900, -3, 1.2), ('theme', 620, -2, .8)], con=[('pulse', 78, -4, .8), ('threat', 330, -2, .9)])
STOP = '第一小節前兩拍懸住，之後由高往低放下和聲；第二小節頭低音 E♭ 才落地。'
CH = dict(
    well=Ch('air_thin', 'bow', -36, rev=.4, gm=None),
    hang=Ch('air_thin', 'glass', -34, rev=.8, hair=.10, width=.9, eq=(('lp', 3500, 1),)),
    stack=Ch('air_dense', 'reed', -31, rev=.6, body='sheng', fc=600, width=.8, beat=.7, eq=(('lp', 2400, 1),)),
    lift=Ch('air_dense', 'airband', -34, rev=.6, bw=45, width=1.),
    cast=Ch('con_thin', 'metal', -32, rev=.6, warp=1., width=.8, eq=(('lp', 2600, 1),)),
    chip=Ch('con_thin', 'felt', -28.5, rev=.3, t60=.9, drop=1.05, soft=.02),
    chipn=Ch('con_thin', 'modal', -38, rev=.7, mode='nut', t60=.25, click=.1, clickf=3000),
    mass=Ch('con_dense', 'tube', -29, rev=.4, parts=(1, 2, 3), tilt=.7, width=.4, drift=.6),
    plate=Ch('con_dense', 'modal', -32, rev=.9, mode='plate', t60=2.6, soft=.18, click=0, bright=.5, eq=(('lp', 2600, 1),)),
)
DOWN = [('Eb5', 'Db5', 'Ab4', 'Gb4', 'Eb4'), ('Gb5', 'Eb5', 'Db5', 'Ab4', 'Eb4'), ('Ab5', 'Gb5', 'Eb5', 'Db5', 'Gb4'), ('Eb5', 'Db5', 'Ab4', 'Eb4', 'Db4')]


def loop(s):
    s.mark(0, '每四小節：懸兩拍，再由高往低'), s.mark(0, '碎屑落成低音')
    s.bed('well', [(130, .4, .9, 3), (420, .5, .6, 5), (1100, .5, .2, 6)], depth=.65)
    for i, q in enumerate(DOWN):
        k = i * 4
        s.p('hang', k, f'{q[0]}/5 r/2 {q[3]}/5', 0, .6, atk=1.2, rel=1.8, vib=None, swell=.5)
        for j, x in enumerate(q):                  # 前兩拍空著，之後一音一音往下
            s.p('stack', k, f'{x}/{12.5 - 1.5 * j}', 2 + 1.5 * j, .65, atk=.35, rel=1.6, vib=None, swell=.3)
        s.p('lift', k + 2, f'{q[-1]}/2 ~{q[2]}/4', 0, .6, atk=1.2, rel=1.6, vib=None, swell=.6)
    for k, m, d in ((0, 'Eb3', 7), (2, 'Gb3', 6), (5, 'Eb3', 6), (8, 'Ab3', 7), (11, 'Eb3', 6), (13, 'Gb3', 7)):
        s.p('cast', k, f'{m}/{d}', 1.5, .7, atk=.9, rel=1.8, vib=None, swell=.6)
    for k in range(16):
        for t, q, v in (((.75, 'Eb2', .7), (3.25, 'Gb2', .5)), ((1.75, 'Eb2', .8),), ((.5, 'Gb2', .55), (2.75, 'Eb2', .7)), ((2.25, 'Ab2', .6), (3.5, 'Eb2', .45)))[k % 4]:
            p = (-.5, .4, .55, -.35)[(k + int(t)) % 4]
            s.n('chipn', k, t, {'Eb2': 'Eb6', 'Gb2': 'Gb6', 'Ab2': 'Ab5'}[q], .2, v, pan=p, hum=2), s.n('chip', k, t, q, .5, v, pan=p * .4, hum=2)
    for k, m in ((0, 'Eb2/7'), (3, 'Ab2/3 ~Eb2/4'), (7, 'Eb2/6'), (10, 'Gb2/3 ~Eb2/4'), (13, 'Eb2/8')):
        s.p('mass', k, m, 2, .75, atk=1.4, rel=1.5, vib=None, swell=.7)
    for k, t, q in ((1, 2, 'Eb3'), (4, 1, 'Gb3'), (6, 3, 'Eb3'), (9, 2, 'Db4'), (12, 1, 'Eb3'), (15, 0, 'Gb3')):
        s.n('plate', k, t, q, 3, .65, pan=(-.6, .6)[k % 2])


def enter(s):
    s.p('hang', 0, 'Eb5/6', .5, .65, atk=1.4, rel=1.4, vib=None), s.p('cast', 0, 'Eb3/5', 1, .7, atk=1.2, rel=1.4, vib=None)
    s.n('chipn', 1, .75, 'Eb6', .2, .6, pan=.5), s.n('chip', 1, .75, 'Eb2', .5, .7, pan=.2), s.n('chip', 1, 2.75, 'Gb2', .5, .5, pan=-.2)


def exit(s):
    s.mark(0, '懸兩拍，由高往低'), s.mark(1, '低音落地')
    s.p('hang', 0, 'Eb5/2.5', 0, .5, atk=.05, rel=.8, vib=None)
    for j, x in enumerate(('Gb5', 'Eb5', 'Db5', 'Ab4', 'Eb4', 'Db4', 'Ab3')):
        s.p('stack', 0, f'{x}/{max(.5, 2.4 - .3 * j)}', 2 + .28 * j, .6, atk=.03, rel=.6, vib=None, cresc=(1, .5))
    s.n('chip', 1, 0, 'Eb2', 1, 1., hum=0), s.p('mass', 1, 'Eb2/2', 0, .9, atk=.02, rel=1.6, vib=None, cresc=(1, .4))
