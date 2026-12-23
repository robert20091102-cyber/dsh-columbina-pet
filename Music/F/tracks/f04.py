"""F04 巨鉗與翼刃／折返線・雙軌拆解月台：兩條鐵軌錯位。104 BPM B 小調。
B04 全曲同一條四小節低音，本層照同一和聲：B–D｜D–C♯｜G–D｜F♯–A♯。
空氣＝翼刃帶來的上層泛音與暴雨（毛氈滾奏，重拍一律空出來，主拍只留 B04 的一個）；異物＝錯位鐵軌的金屬長尾。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F04', 'F04_巨鉗與翼刃_兩條鐵軌錯位', '兩條鐵軌錯位', '巨鉗與翼刃／折返線・雙軌拆解月台'
BPM, KEY, BASE = 104, 'B 小調', 'B04'
BASE_LUFS = -17.5
HARM = (1, ['Bm D G F#'] )
GRID = 4                # 接口音 B、F♯ 不能落在第 3 小節的 G 和弦上
SPACE = dict(rt=1.8, bright=.5, pre=14, early=((13, .22), (29, .18), (47, .12), (71, .07)), seed=1404)
DUCK = dict(air=[('theme', 5200, -2, 1.), ('pulse', 90, -1.5, .8)], con=[('pulse', 190, -2, .8), ('theme', 420, -2, .9)])
STOP = '兩條軌先滑回同音，毛氈滾奏在末小節第三拍前停手，不補重音。'
CH = dict(
    drizzle=Ch('air_thin', 'bow', -37, rev=.15, gm=None),
    over=Ch('air_thin', 'flag', -36, rev=.6, players=2, spread=.7, air=.06, eq=(('lp', 5200, 1),)),
    roll=Ch('air_dense', 'felt', -29.5, rev=.35, drum=41, t60=.34, drop=1.2, soft=.012),
    rain=Ch('air_dense', 'bow', -35, rev=.2, gm=None),
    gust=Ch('air_dense', 'airband', -35, rev=.4, bw=70, width=1.),
    railA=Ch('con_thin', 'metal', -32, pan=-.45, rev=.5, warp=1., width=.3, eq=(('lp', 2400, 1),)),
    railB=Ch('con_dense', 'metal', -31, pan=.5, rev=.5, warp=3., width=.3, eq=(('lp', 2600, 1),)),
    groan=Ch('con_dense', 'bow', -33.5, rev=.45, body='bass', fc=500, noise=.10, players=2, spread=.6),
    creak=Ch('con_dense', 'scrape', -38, rev=.6, gm=None, rough=5, atk=.6),
)
# 每小節和聲內的長尾落點 (起拍, 音, 長度)。繞開 F♯–G 半音
A = ((0, 47, 5), (5.5, 50, 4.5), (10, 43 + 12, 3), (13, 54, 3))
B = ((.5, 54, 5), (6, 57, 2), (8.5, 50, 4), (12.5, 49, 3))


def rolls(s, k, v, dens):
    """一小節滾奏：第一拍與第三拍正拍不打；力度在拍間起伏。"""
    for i in range(16):
        if i in (0, 8) or (dens < 2 and i % 4 == 0):
            continue
        w = .45 + .4 * abs(((i / 8) % 1) - .5) * 2
        if (i * 7 + k * 3) % 5 == 0:
            continue
        s.n('roll', k, i / 4, ('B1', 'F#2')[(i // 3 + k) % 2] if k % 4 < 2 else ('D2', 'G1')[(i // 3) % 2] if k % 4 == 2 else ('F#1', 'C#2')[(i // 3) % 2], .2,
            v * w, pan=.45 * (1 if i % 2 else -1), hum=9)


def loop(s):
    s.mark(0, '兩條軌由同音分開'), s.mark(8, '泛音從上方越過')
    s.bed('drizzle', [(900, .5, .5, 5), (2300, .6, .35, 7), (240, .4, .5, 3)], depth=.7)
    s.bed('rain', [(1400, .7, .8, 4), (3200, .5, .35, 6), (420, .5, .6, 3)], depth=.45)
    for e in range(0, 16, 4):
        o = e // 4
        for t, m, d in A:
            s.p('railA', e, [(m, d * .4, 1., False), (m - .12 - .06 * o, d * .6, .8, True)], t, .75, atk=.25, rel=1.7, vib=None, cresc=(1.1, .6))
        for t, m, d in B:
            dev = (.15, .3, .42, .25)[o]
            s.p('railB', e, [(m, d * .35, 1., False), (m + dev, d * .65, .9, True)], t, .75, atk=.3, rel=1.8, vib=None, cresc=(1.1, .6))
        s.p('groan', e, 'B1/7 r/1 G1/3.5 r/.5 F#1/3.5', .25, .6, atk=.9, rel=.8, vib=None, trem=5)
        s.p('gust', e + 1, 'F#4/3 r/2 D4/4' if o % 2 else 'A4/3 r/2 G4/3 F#4/2', 0, .6, atk=.9, rel=1., vib=None, swell=.6)
        for b in range(4):
            rolls(s, e + b, .75 if b % 2 else .6, 2)
    for k, m in ((1, 'A5/2 ~F#5/3'), (5, 'D6/2.5 ~A5/2'), (8, 'B5/2 ~F#6/3.5 ~D6/2'), (12, 'F#5/2 ~B5/3.5'), (14, 'D6/2 ~B5/2.5')):
        s.p('over', k, m, 1.5 if k != 12 else 0, .6, atk=.8, rel=1.2, vib=None, swell=.5)
    for k, t in ((3, 1.5), (10, 2.5), (15, .75)):
        s.n('creak', k, t, 'F#3' if k != 10 else 'D3', 4, .6, pan=-.4 if k % 2 else .4)


def enter(s):
    s.p('railA', 0, [(47, 3, 1., False), (46.8, 4, .8, True)], 0, .8, atk=.08, rel=1.4, vib=None), s.p('railB', 0, [(54, 3, 1., False), (54.2, 3.5, .8, True)], 1, .7, atk=.4, rel=1.4, vib=None)
    s.p('over', 0, 'F#5/3 ~B5/3', 1, .6, atk=1., rel=1., vib=None)
    for i in range(5, 16):
        if i != 8:
            s.n('roll', 1, i / 4, ('B1', 'F#2')[i % 2], .2, .25 + .03 * i, pan=.4 * (-1) ** i, hum=9)


def exit(s):
    s.mark(0, '兩條軌滑回同音')
    s.p('railA', 0, [(46.75, 1, 1., False), (47, 3, .8, True), (47, 2, .5, True)], 0, .8, atk=.04, rel=1.8, vib=None)
    s.p('railB', 0, [(47.4, 1, 1., False), (47, 3, .8, True), (47, 2, .5, True)], 0, .7, atk=.04, rel=1.8, vib=None)
    for i in range(1, 14):
        if i != 8 and i % 5:
            s.n('roll', 0 if i < 10 else 1, (i / 4) if i < 10 else (i - 10) / 2 + .5, ('B1', 'F#2')[i % 2], .2, .6 - .035 * i, pan=.4 * (-1) ** i, hum=9)
    s.p('over', 0, 'B5/2 ~F#5/3', .5, .5, atk=.3, rel=1.4, vib=None, cresc=(1, .5))
