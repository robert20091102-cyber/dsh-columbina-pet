"""J04 軸承修配廠：幾乎等速的車床，兩個節奏鬆散的工作區，隔壁房間關門／開門兩種反射。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J04', '軸承修配廠', '軸承修配廠與隔壁房間', 75, 404
STATES = [dict(id='door_open', zh='開門後：隔壁房間早反射變清楚', off=['workB_closed'], on=['workB_open'], fade_out=.45, fade_in=.45, trigger='門狀態改為開啟（門本身的聲音由遊戲音效負責）', restore='關門時同樣 0.45 秒等功率交叉回關門版')]


def strokes(a, key, period, wob, group, rest, make, density_pan):
    """鬆散的手工節奏：每下間隔抖動 wob，做一組停一會；不取拍點"""
    r = a.rng(key)
    t, out, p = r.uniform(0, 1), [], 0
    while True:
        n = r.integers(*group)
        for _ in range(n):
            out.append((t, p))
            t += period * r.normal(1, wob)
        p += 1
        t += r.uniform(*rest)
        if t > a.T - 2.5:
            break
    rank = r.permutation(p) / p                       # 稀疏版整組抽掉，像工作區少了人手
    bank = [make(r) for _ in range(24)]
    pick, g = r.integers(24, size=len(out)), np.exp(r.normal(0, .22, len(out)))
    P = [density_pan(r) for _ in out]
    v = []
    for d in DENS:
        k = [i for i, (_, q) in enumerate(out) if rank[q] < d]
        v.append(a.place([int(out[i][0] * SR) for i in k], lambda j: bank[pick[k[j]]], [g[i] * P[i] for i in k]))
    return v


def render(a):
    shop = lambda k, x, w=.4, d=.8: a.room(k, x, (1.5, 1.1, .5), [(13, .28, -.8), (19, .25, .85), (34, .2, -.6), (52, .15, .7)], w, d, .004, 4500)
    tone = at(a.noise('tone', lambda f: (bump(f, 85, .8) + .4 * bump(f, 300, .9)) / np.sqrt(np.maximum(f, 20)), .2), -39) + air(a, -45)
    # 車床：馬達、主軸、齒輪嚙合、薄薄的切削寬頻；轉速抖動只有千分之一點五
    motor = a.hum('motor', [(29.2, .3), (58.4, .5), (87.6, .42), (116.8, .34), (175.2, .22), (233.6, .14)], .0015, .07, -.55, .2)
    gear = a.hum('gear', [(182.5, .3), (365, .2), (547.5, .05)], .0015, .2, -.55, .2)
    cut = a.noise('cut', lambda f: (bump(f, 780, .5) + .45 * bump(f, 1700, .5) + .15 * bump(f, 3200, .5)) / np.sqrt(np.maximum(f, 20)), .25) * pan(-.5) * 1.4
    cut *= (1 + .12 * np.sin(2 * np.pi * round(7.3 * T) * np.arange(a.N) / a.N) + .08 * a.lfo('cutl', .1, .9))[:, None]
    lathe = at(shop('lr', at(motor, -36) + at(gear, -43) + at(cut, -38)), -34)

    def file(r):                                       # 銼刀：慢推、輕回，沒有硬起音
        n1, n2 = r.uniform(420, 620), r.uniform(200, 320)
        x, y = grain(r, r.uniform(850, 1150), .42, n1, .45), grain(r, 620, .4, n2, .5) * .3
        return np.concatenate([x, np.zeros(int(.07 * SR), np.float32), y])

    def stone(r):                                      # 水磨石：濕而低的摩擦，長起長落
        return grain(r, r.uniform(430, 600), .55, r.uniform(900, 1500), .5)
    A = strokes(a, 'wa', 1.55, .13, (4, 8), (3, 7), file, lambda r: pan(r.uniform(.5, .75)))
    B = strokes(a, 'wb', 2.2, .17, (3, 6), (3.5, 8), stone, lambda r: pan(r.uniform(-.95, -.7)))
    A = level(same(A, lambda x: shop('ar', x)), -39)
    # 隔壁：關門只剩低頻和糊的尾音；開門多出 9–45 ms 清楚的反射與中頻
    closed = level(same(B, lambda x: a.eq(a.room('br', x, (1.1, .7, .3), (), .9, .15, .015, 900), lambda f: lp(f, 420, 1))), -46)
    ers = [(9, .62, -.95), (14.5, .55, -.6), (21, .48, -1), (27.5, .4, -.45), (36, .32, -.85), (45, .25, -.3)]
    opened = level(same(B, lambda x: a.eq(a.room('br', x, (1.1, .8, .45), ers, .35, .55, .0, 4200), lambda f: hp(f, 120, 1))), -40)
    g = a.lfo('g', .03, .2)
    roof = at(a.wind('roof', [(170, .6, 1.), (340, .5, .5), (640, .5, .2)], g, .3), -42)
    return dict(tone=stem('底噪', '廠房底噪', tone), lathe=stem('設備', '等速車床', lathe), workA=stem('設備', '工作區甲（同室，銼修）', A),
                workB_closed=stem('設備', '工作區乙（隔壁，關門）', closed), workB_open=stem('設備', '工作區乙（隔壁，開門早反射）', opened, False),
                roof=stem('天候', '屋頂緩風', trims(roof)))
