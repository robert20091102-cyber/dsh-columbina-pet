"""J01 基地井道：遠通風、牆內慢水、鬆動格柵。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J01', '基地井道', '地下基地垂直井道', 80, 101
STATES = [dict(id='vent_off', zh='電力不足：只關通風', off=['vent'], on=[], fade_out=3.5, fade_in=5.0, trigger='電力狀態改為不足', restore='供電恢復，5 秒淡入')]


def render(a):
    shaft = lambda k, x, w=.6, d=.6, b=3000: a.room(k, x, (3.4, 2.4, .9), [(31, .30, -.8), (47, .26, .8), (83, .2, -.5), (121, .15, .6)], w, d, .012, b)
    draught = a.lfo('draught', .03, .16)
    # 空氣柱共振的低風：Q 低、不成音階
    col = [(41, 5), (73, 6), (109, 6), (152, 7), (213, 7), (287, 8)]
    col_ = a.noise('air', lambda f: (sum(peak(f, c, q) for c, q in col) + .35) * lp(f, 210, 1) / np.sqrt(np.maximum(f, 20)), .15)
    hiss = a.wind('mouth', [(260, .6, 1.), (520, .6, .55), (1000, .6, .35), (2100, .6, .14)], draught, .28)
    floor = at(col_, -38) + at(hiss, -40) + air(a, -45)
    # 很遠的通風：葉片頻率 + 風管寬頻，經長井傳來
    fan = a.hum('fan', [(24.4, .15), (73.2, .7), (146.4, .5), (219.6, .32), (292.8, .16), (366, .1), (439.2, .06)], .004, .16)
    duct = a.noise('duct', lambda f: (bump(f, 330, .75) + .5 * bump(f, 720, .5)) / np.sqrt(np.maximum(f, 20)), .25)
    duct *= (1 + .10 * np.sin(2 * np.pi * round(6.1 * T) * np.arange(a.N) / a.N))[:, None] * np.exp(.08 * a.lfo('ductl', .05, .4))[:, None]
    vent = a.eq(shaft('ventr', at(fan, -36) + at(duct, -34), .8, .35, 2800), lambda f: lp(f, 1700, 1))
    # 牆內慢水：小氣泡群隔牆，偶爾一串較大的咕嚕
    r = a.rng('wb')
    flow = a.lfo('flow', .03, .2)
    small = [bubble(f, (400 / f) ** .8) for f in np.exp(r.uniform(np.log(260), np.log(1500), 300))]
    seep = scatter(a, 'seep', 42, small, .7, .6, .35, .9, envelope=.25 + pos(flow))
    glug = scatter(a, 'glug', .55, [drip(r, f, 1.) for f in np.exp(r.uniform(np.log(230), np.log(620), 60))], 1.3, .4, .5, .9)
    wall = lambda x: a.eq(shaft('wallr', x, .5, .8, 4200), lambda f: hp(f, 130, 1) * lp(f, 2100, 1) * (1 + .8 * bump(f, 420, .35)))
    water = add(level(same(seep, wall), -39), level(same(glug, wall), -39))
    # 鬆動的格柵：一小串不規則的薄鋼輕顫，起音軟、力度隨氣流
    rr = a.rng('gr')
    F = np.array([318, 467, 611, 853, 1190, 1540])
    bank = []
    for _ in range(40):
        y = np.zeros(int(1.4 * SR), np.float32)
        p, gap = 0., rr.uniform(.035, .075)
        for j in range(rr.integers(4, 12)):
            k = modes(rr, F * rr.uniform(.985, 1.015), rr.uniform(.012, .05, 6), rr.uniform(.2, 1, 6) / (F / 318) ** .7, .003)
            i = int(p * SR)
            y[i:i + len(k)] += (k * rr.uniform(.25, 1) * np.sin(np.pi * (j + 1) / 13))[:len(y) - i]
            p += gap * rr.uniform(.6, 1.7)
        bank.append(y)
    rattle = scatter(a, 'rattle', .26, bank, 1.4, .35, .5, .9, envelope=.4 + .8 * pos(draught))
    grille = level(same(rattle, lambda x: a.eq(shaft('grr', x, .8, .45, 4200), lambda f: lp(f, 2600, 1))), -41)
    return dict(floor=stem('底噪', '井道空氣柱低風', floor), vent=stem('設備', '遠處通風（可單獨關）', at(vent, -36)),
                grille=stem('設備', '鬆動格柵', grille), water=stem('天候', '牆內慢水／滲水', water))
