"""F03 蝕刻官／轉播塔・消磁檔案廳：磁帶長斑。124 BPM F♯ 小調。
空氣＝磁粉斑（低通噪點，起音都超過 40 ms，不會像喇叭故障）；異物＝和弦缺一音：該音中途化成噪點，另一隻手在別的音區把它補寫出來。
沿用 B03：每八小節最後兩拍留給磁帶空轉，本層也讓出。"""
from engine.score import Ch, pitch
ID, DIR, TITLE, PLACE = 'F03', 'F03_蝕刻官_磁帶長斑', '磁帶長斑', '蝕刻官／轉播塔・消磁檔案廳'
BPM, KEY, BASE = 124, 'F♯ 小調', 'B03'
BASE_LUFS = -18
HARM = (1, ['F# F# D D B B C# C#', 'F# A D B G# D C# C#'])
ALLOW = ((1, 2),)      # C♯ 壓 D：B03 招牌的帶笑半音
GRID_NOTE = '每八小節的第 1、3、5 小節（第 7–8 小節有兩拍留白，不從那裡進出）'
SPACE = dict(rt=.9, bright=.5, pre=6, early=((9, .22), (17, .16), (27, .10)), seed=1303)
DUCK = dict(air=[('field', 1100, -3, 1.3), ('theme', 520, -2, .8)], con=[('theme', 370, -3, .5), ('pulse', 740, -2, .8)])
STOP = '被抹掉的音逆向長回來（倒序），與原和聲齊奏一次後停。可逆，原來的和弦完整。'
CH = dict(
    spot=Ch('air_thin', 'burst', -33, rev=.15, gm=None, bw=.55, t60=.42, atk=.07, curve=1.5, eq=(('lp', 1100, 2),)),
    haze=Ch('air_thin', 'bow', -37, rev=.1, gm=None),
    mould=Ch('air_dense', 'burst', -31, rev=.2, gm=None, bw=.8, t60=1.1, atk=.16, curve=1.5, eq=(('lp', 800, 2),)),
    wow=Ch('air_dense', 'airband', -34, rev=.3, bw=45, width=.9),
    note=Ch('con_thin', 'reed', -33, pan=-.35, rev=.2, fc=900, width=.3, beat=.6, eq=(('lp', 2200, 1),)),
    eaten=Ch('con_thin', 'airband', -34, pan=-.35, rev=.25, bw=60, width=.5, h2=0, eq=(('hp', 160, 2),)),
    fixhi=Ch('con_dense', 'modal', -31, pan=.45, rev=.25, mode='lamella', t60=.7, click=.08, clickf=2200, soft=.004),
    fixlo=Ch('con_dense', 'piano', -31, pan=-.4, rev=.2, hard=.35, eq=(('lp', 2200, 1),)),
)
GONE = ['A3', 'C#4', 'F#3', 'F#3', 'D4', 'D4', 'G#3', 'G#3']       # 每小節被抹的那個和弦音
KEEP = [('F#', 'C#'), ('A', 'C#'), ('D', 'F#'), ('D', 'F#'), ('D', 'B'), ('D', 'F#'), ('C#', 'G#'), ('C#', 'G#')]


def loop(s):
    s.mark(0, '音被抹掉一半，由另一個音區補寫'), s.mark(7, '兩拍讓給磁帶空轉')
    s.bed('haze', [(420, .5, .9, 6), (900, .4, .4, 9), (180, .4, .5, 4)], depth=.6)
    r = s.rng
    for b in range(16):
        c = b % 8
        last = c == 7
        for t in ((.4, 2.1), (1.2,), (.8, 2.9), (1.7, 3.3))[b % 4]:
            if last and t > 1:
                continue
            s.n('spot', b, t, float(r.choice([260, 340, 430, 520])), .3, r.uniform(.5, .85), pan=r.uniform(-.8, .8), hum=0)
        if b % 2 == 1 and not last or c == 4:
            s.n('mould', b, (.6, 1.9, 1.1)[b % 3], float(r.choice([190, 240, 310])), .5, .75, pan=(-.6, .6)[b // 2 % 2], hum=0)
        q = GONE[c]
        L = 1.9 if last else 3.2
        s.p('note', b, f'{q}/{L * .42}', .05, .75, atk=.05, rel=.35, vib=None, cresc=(1, .5))
        s.p('eaten', b, f'{q}/{L * .55}', L * .32, .75, atk=.45, rel=.18, vib=None, cresc=(.7, 1))
        if b % 2 == 0:
            s.p('wow', b, [(pitch(q) + 12, 2.5, .8, False), (pitch(q) + 11.8, 1.5, 1., True)], .3, .65, atk=.5, rel=.5, vib=None, swell=.5)
        # 補寫：同一個音名，換到高兩個八度與低一個八度，落在 3+3+2 的縫裡
        n = q[:-1]
        for t, o, v in (((1., 6, .7), (2.5, 6, .5), (3.5, 5, .55)), ((.5, 6, .5), (2., 6, .75), (3.25, 6, .4)))[b % 2]:
            if last and t >= 2:
                continue
            s.n('fixhi', b, t, f'{n}{o}', .3, v)
        s.n('fixlo', b, 1.0 if last else (2., 1., 2.5)[b % 3], f'{n}{2 if n in ("A", "G#", "F#") else 3}', .4, .6)
        if b % 4 == 2:
            s.n('fixhi', b, 3., KEEP[c][1] + '5', .3, .5)
    for e in (7, 15):
        s.hole(e, 2, 1.98, ('con_thin', 'con_dense', 'air_dense'), 0.)


def enter(s):
    for i, t in enumerate((.3, 1.8, 2.7, 4.1, 5.2, 6.3)):
        s.n('spot', 0, t, (260., 430., 340., 520., 300., 380.)[i], .3, .45 + .07 * i, pan=(-.6, .5)[i % 2], hum=0)
    s.p('note', 0, 'C#4/2.2', 1, .7, atk=.1, rel=.4, vib=None, cresc=(1, .4)), s.p('eaten', 0, 'C#4/3', 2.4, .75, atk=.7, rel=.2, vib=None)
    s.n('fixhi', 1, 2.5, 'C#6', .3, .7)


def exit(s):
    s.mark(0, '噪點凝回音高')
    s.p('eaten', 0, 'C#4/3', 0, .75, atk=.05, rel=.3, vib=None, cresc=(1, .4)), s.p('note', 0, 'C#4/4.5', 1.5, .8, atk=1.6, rel=.3, vib=None, cresc=(.5, 1.))
    s.n('fixhi', 1, 1, 'C#6', .3, .55), s.n('fixlo', 1, 2, 'C#3', .8, .7), s.n('fixhi', 1, 2, 'C#5', .3, .6)
    s.n('spot', 0, .5, 300., .3, .6, pan=-.4, hum=0), s.n('spot', 0, 2.4, 420., .3, .35, pan=.4, hum=0)
