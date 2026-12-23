"""F09 軍官／守橋軍械要塞：橋面失電。120 BPM C 小調。
空氣＝停電：電流般的 C 管慢慢失壓（不做警報式滑音，下沉不到半音），橋下大風；異物＝重心移到木板，
兩把弦的倒影（一上一下的反向進行）合成一個薄亮的 C6。中頻 200–700 Hz 留給 B09 的雙刀輪唱。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F09', 'F09_軍官_橋面失電', '橋面失電', '軍官／守橋軍械要塞'
BPM, KEY, BASE = 120, 'C 小調', 'B09'
BASE_LUFS = -18
HARM = (1, ['C F C F C F C F C F C F C F C F', 'Ab G Ab G Ab G Ab G C F C F C F C F', 'C F C F C F C F Ab G Ab G Ab G Ab G'])
TRIM = dict(con_thin=-15, con_dense=-12.5)
SPACE = dict(rt=2.0, bright=.4, pre=20, early=((26, .18), (57, .14), (93, .08)), seed=1909)
DUCK = dict(air=[('field', 1300, -5, 1.4), ('pulse', 2600, -3, 1.)], con=[('pulse', 1800, -3, .9)])
STOP = '復電：木板停手，薄亮高音降回中音 C4，遠處號角一聲 C4 之後把位置還給 B09。'
CH = dict(
    mains=Ch('air_thin', 'tube', -34, rev=.35, parts=(2, 3, 4, 6), tilt=.6, width=.8, drift=1.),
    dark=Ch('air_thin', 'bow', -36, rev=.3, gm=None),
    span=Ch('air_dense', 'airband', -32, rev=.5, bw=50, width=1.),
    gale=Ch('air_dense', 'bow', -33, rev=.3, gm=None, eq=(('lp', 1500, 1),)),
    plank=Ch('con_thin', 'modal', -30, rev=.25, mode='wood', t60=.30, click=.15, clickf=900, soft=.002),
    horn=Ch('con_thin', 'brass', -37, rev=1.4, fc=700, mute=.6),
    up=Ch('con_dense', 'flag', -34, rev=.5, players=2, spread=.8, air=.06, eq=(('lp', 5000, 1),)),
    down=Ch('con_dense', 'flag', -34, rev=.5, players=2, spread=.8, air=.06, eq=(('lp', 5000, 1),)),
    joist=Ch('con_dense', 'modal', -30, rev=.3, mode='wood', t60=.5, click=.1, clickf=600, soft=.004),
)


def loop(s):
    s.mark(0, '重心落到木板'), s.mark(8, '兩線倒影合成一個高音')
    s.bed('dark', [(140, .4, 1., 3), (330, .4, .4, 4)], depth=.6)
    s.bed('gale', [(220, .5, 1., 5), (600, .5, .5, 7)], depth=.75, width=1.)
    for k in range(0, 16, 4):
        s.p('mains', k, [(48, 5, 1., False), (47.75, 6, .8, True), (48, 4, .9, True)], .5, .7, atk=1.6, rel=1.6, vib=None, swell=.2)
        s.p('span', k + 1, ('C4/4 ~Eb4/5', 'F4/4 ~C4/5', 'Eb4/4 ~C4/5', 'C4/4 ~F4/5')[k // 4], 0, .65, atk=1.2, rel=1.5, vib=None, swell=.6)
    for k in range(16):                          # 木板：避開正拍，重在第二、四拍後半
        for t, q, v in (((1.5, 'C3', .8), (3.5, 'F2', .55)), ((.5, 'F2', .5), (2.5, 'C3', .85), (3.25, 'C3', .4)))[k % 2]:
            s.n('plank', k, t, q, .5, v, pan=(-.45, .45)[(k + int(t)) % 2])
        if k % 4 in (1, 2):
            s.n('joist', k, (2.0, 3.0)[k % 2], 'C2' if k % 4 == 1 else 'F2', .8, .7, pan=(-.3, .3)[k % 2])
    for k, m in ((2, 'C4/1 F4/2.5'), (6, 'C4/3')):
        s.p('horn', k, m, 1, .5, atk=.15, rel=.8, vib=None, cresc=(1, .5))
    U = dict(atk=.5, rel=.9, vib=None, swell=.3, port=.06)
    for k in (0, 8):                             # 以 C 為軸的反向進行，兩線越走越靠攏，最後同音
        s.p('up', k, 'C5/3 Eb5/3 F5/4 Eb5/4 F5/4 | C6/12', 1, .55, **U), s.p('down', k, 'C7/3 F6/3 Eb6/4 F6/4 Eb6/4 | C6/12', 1, .4, **U)


def enter(s):
    s.p('mains', 0, [(48, 2, 1., False), (47.7, 5, .7, True)], 0, .8, atk=.05, rel=1.4, vib=None)
    for t, q, v in ((1.5, 'C3', .6), (4.5, 'F2', .55), (6.5, 'C3', .75), (7.25, 'C3', .4)):
        s.n('plank', 0, t, q, .5, v, pan=.4 * (-1) ** int(t))


def exit(s):
    s.mark(0, '高音降回'), s.mark(1, '遠號角 C–F 之後讓給 B09')
    s.p('up', 0, 'C6/1 ~C5/1.5 ~C4/2', 0, .55, atk=.05, rel=1., vib=None, cresc=(1, .5)), s.p('mains', 0, [(47.75, 1, .8, False), (48, 4, 1., True)], 0, .7, atk=.05, rel=1.5, vib=None)
    s.n('plank', 0, 1.5, 'C3', .5, .5), s.p('horn', 1, 'C4/2.5', 0, .5, atk=.15, rel=1., vib=None, cresc=(1, .5))
