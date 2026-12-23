"""J05 七巷舊溫室：棚頂軟雨、薄膜輕響、循環水槽；綠苗／枯葉只換葉面質感。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J05', '七巷舊溫室', '七巷舊溫室', 80, 505
STATES = [dict(id='withered', zh='枯葉狀態：只換葉面質感', off=['leaf_green'], on=['leaf_dry'], fade_out=2., fade_in=2., trigger='溫室作物狀態為枯葉', restore='恢復綠苗時 2 秒等功率交叉')]


def render(a):
    tent = lambda k, x, w=.25, d=.9, b=4500: a.room(k, x, (.7, .5, .3), [(8, .25, -.8), (13, .22, .8), (22, .16, -.5)], w, d, 0, b)
    g = a.lfo('g', .03, .16)
    base = at(a.noise('air', lambda f: (bump(f, 110, .8) + .3 * bump(f, 380, .8)) / np.sqrt(np.maximum(f, 20)), .15), -41) + air(a, -47)
    # 雨：上萬個落在軟膜上的小點 (膜的低阻尼共振)，外加棚外的細密雨幕
    r = a.rng('rb')
    drops = []
    for f in np.exp(r.uniform(np.log(260), np.log(1300), 400)):
        k = modes(r, np.array([1, 1.59, 2.14]) * f, np.array([.007, .005, .003]) * (500 / f) ** .4, [1, .5, .3], .0012)
        k[:300] += .25 * grain(r, 1500, .6, 6.25, .3)
        drops.append(k * (500 / f) ** .5)
    dens = np.exp(.16 * a.lfo('rd', .03, .3))
    near = scatter(a, 'near', 260, drops, 1., .75, .15, 1., envelope=dens)
    wash = a.noise('wash', lambda f: (bump(f, 700, .9) + .5 * bump(f, 1900, .6)) * lp(f, 3200, 2) / np.sqrt(np.maximum(f, 20)), .05) * (dens * np.exp(.05 * g))[:, None]
    soft = lambda x: a.eq(tent('rr', x), lambda f: lp(f, 2300, 2) * hp(f, 150, 1))
    rain = add(level(same(near, soft), -36), trims(at(wash, -37), (0, -1.5, -3, -5)))
    # 薄膜：鼓起、貼回，慢而軟的低中頻抖動
    flap = np.clip(a.lfo('fl', .04, .3), .1, 3) ** 1.3 * (1 + .35 * a.lfo('ff', 3.5, 8))
    film = a.noise('film', lambda f: (bump(f, 210, .6) + .4 * bump(f, 620, .5)) / np.sqrt(np.maximum(f, 20)), .1)
    film = at(tent('fr', film * np.stack([flap, np.roll(flap, int(.18 * SR))], 1)), -42)
    # 循環水槽
    small = [bubble(f, (400 / f) ** .8) for f in np.exp(r.uniform(np.log(320), np.log(1700), 400))]
    tr = scatter(a, 'tank', 110, small, .8, .6, .4, .9, side=1, envelope=np.exp(.2 * a.lfo('tl', .1, .8)))[0]
    pump = a.hum('tp', [(48, .4), (96, .6), (144, .3), (192, .2), (288, .1)], .001, .1, .6, .15)
    tank = at(a.eq(tent('tr', at(tr, -36) + at(pump, -44)), lambda f: lp(f, 1700, 1)), -39)

    # 葉面：同一批時間點與力度，兩種材質
    env = .15 + pos(g + .5 * a.lfo('lv', .1, .5))
    rg = a.rng('leaf')
    green = [grain(rg, rg.uniform(700, 1250), .55, rg.uniform(28, 70), .45) for _ in range(200)]
    dry = [grain(rg, rg.uniform(1300, 2300), .4, rg.uniform(7, 22), .22) for _ in range(200)]
    G = scatter(a, 'leaves', 34, green, .5, .6, .35, 1., envelope=env)
    D = scatter(a, 'leaves', 34, dry, .5, .6, .35, 1., envelope=env)
    G = level(same(G, lambda x: a.eq(tent('lr', x), lambda f: lp(f, 2000, 2))), -42)
    D = level(same(D, lambda x: a.eq(tent('lr', x), lambda f: lp(f, 3300, 2))), -42)
    return dict(air=stem('底噪', '棚內空氣', base), tank=stem('設備', '循環水槽', tank), rain=stem('天候', '棚頂軟雨', rain), film=stem('天候', '薄膜輕響', trims(film, (0, -2, -4, -7))),
                leaf_green=stem('天候', '葉面：綠苗', G), leaf_dry=stem('天候', '葉面：枯葉', D, False))
