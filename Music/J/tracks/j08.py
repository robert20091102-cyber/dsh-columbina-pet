"""J08 茶山引水閘：左右兩路水、近竹、遠風；石壁反射留在兩側，中央留空。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J08', '茶山引水閘', '茶山引水閘・門前石壁', 90, 808
STATES = [dict(id='left_off', zh='左路水關小', off=['waterL'], on=[], fade_out=4., fade_in=5., trigger='左閘狀態（選用）', restore='開閘時 5 秒淡入'),
          dict(id='right_off', zh='右路水關小', off=['waterR'], on=[], fade_out=4., fade_in=5., trigger='右閘狀態（選用）', restore='開閘時 5 秒淡入')]


def render(a):
    g = a.lfo('g', .025, .13)
    r = a.rng('b')
    dip = lambda f: 1 - .45 * bump(f, 2600, .6)        # 腳下輕功的頻段讓一點

    def water(k, side, lo, hi, rate, run_fc, L):
        bank = [bubble(f, (400 / f) ** .85) for f in np.exp(r.uniform(np.log(lo), np.log(hi), 400))]
        x = scatter(a, k, rate, bank, .8, .6, .8, 1., side=side, envelope=np.exp(.2 * a.lfo(k + 'e', .08, .7)))[0]
        n = a.noise(k + 'n', lambda f: bump(f, run_fc, .75) / np.sqrt(np.maximum(f, 20)), 0) * pan(side * .9) * 1.414
        n *= np.exp(.12 * a.lfo(k + 'l', .1, 1.5))[:, None]
        x = at(x, -36) + at(n, -37)
        # 石壁：同側 24、41、63 ms 三道反射，尾音很短；不往中央擴散
        P = pan(side) * 1.414
        y = x + sum(np.roll(a.eq(x, lambda f: lp(f, 2600, 1)), int(ms * SR / 1000), 0) * q for ms, q in [(24, .5), (41, .38), (63, .26)])
        tail = a.room(k + 'r', x, (.9, .7, .35), (), .3, 0., .02, 2500) * P
        return at(a.eq(y + tail, lambda f: dip(f) * lp(f, 5000, 1)), L)
    left = water('wl', -1, 230, 950, 170, 330, -36)     # 左：寬而低的渠水
    right = water('wr', 1, 480, 2000, 120, 720, -38.5)  # 右：細而亮的支流
    far = at(a.wind('far', [(95, .7, 1.), (190, .6, .7), (380, .5, .35), (720, .5, .12)], g, .32, .5, 0.), -37)
    # 近竹：葉群沙沙與竹稈慢彎的低摩擦；不放竹稈相碰
    rg = a.rng('leaf')
    env = .1 + pos(1.2 * g + .5 * a.lfo('bl', .1, .5))
    leaf = [grain(rg, rg.uniform(1100, 2300), .5, rg.uniform(18, 60), .4) for _ in range(250)]
    lv = scatter(a, 'leaf', 90, leaf, .6, .6, .65, 1., envelope=env)
    bend = [grain(rg, rg.uniform(260, 420), .3, rg.uniform(900, 1900), .5) for _ in range(20)]
    bd = scatter(a, 'bend', .16, bend, 1.5, .3, .7, 1.)
    tone = lambda x: a.eq(x, lambda f: dip(f) * lp(f, 3000, 2))
    bamboo = add(level(same(lv, tone), -41), level(same(bd, tone), -46))
    floor = at(a.noise('fl', lambda f: bump(f, 90, .9) / np.sqrt(np.maximum(f, 20)), 0.), -43) + air(a, -45, coh=0.)
    return dict(floor=stem('底噪', '山谷底噪', floor), waterL=stem('設備', '左路水＋石壁反射', trims(left, (0, -1, -2, -3))), waterR=stem('設備', '右路水＋石壁反射', trims(right, (0, -1, -2, -3))),
                bamboo=stem('天候', '近竹', bamboo), farwind=stem('天候', '遠風', trims(far)))
