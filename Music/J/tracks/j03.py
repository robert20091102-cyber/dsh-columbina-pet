"""J03 北渠舊泵站：長牆管路共振、兩台泵、獨立水流、偶發滴水、高窗緩風。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J03', '北渠舊泵站', '灰藍長牆泵站', 90, 303
_f = dict(fade_out=6., fade_in=8.)
STATES = [dict(id='pumpA_off', zh='停一號泵（左）', off=['pumpA'], on=[], **_f, trigger='一號泵停機狀態', restore='重新啟動時 8 秒淡入'),
          dict(id='pumpB_off', zh='停二號泵（右）', off=['pumpB'], on=[], **_f, trigger='二號泵停機狀態', restore='重新啟動時 8 秒淡入'),
          dict(id='both_off', zh='兩泵都停', off=['pumpA', 'pumpB'], on=[], **_f, trigger='兩泵停機', restore='依各泵狀態分別淡入')]


def render(a):
    hall = lambda k, x, w=.6, d=.5, b=2600, e=1.: a.room(k, x, (3.0, 2.1, .8), [(23, .3 * e, -.9), (38, .28 * e, .9), (61, .22 * e, -.7), (97, .17 * e, .7), (134, .12 * e, -.9)], w, d, .008, b)
    # 長牆管路：只有共振、沒有旋律；各管慢慢此消彼長
    y = 0
    for i, (fc, q, g) in enumerate([(58, 14, 1.), (87, 16, .8), (131, 18, .6), (194, 20, .42), (283, 20, .3), (421, 18, .2)]):
        n = a.noise(f'p{i}', lambda f: peak(f, fc, q), .1)
        y = y + n * g * np.exp(.28 * a.lfo(f'pl{i}', .03, .25, 2))
    floor = at(hall('pr', y, .4, .7, 2200), -36) + air(a, -46, hi=3500, slope=1.3)

    def pump(k, rot, vane, p, warm):
        tone = a.hum(k, [(rot, .25), (2 * rot, .3), (vane * rot, .75), (2 * vane * rot, .34), (3 * vane * rot, .16), (4 * vane * rot, .08)], .0025, .14, p, .12)
        body = a.noise(k + 'n', lambda f: bump(f, warm, .55) / np.sqrt(np.maximum(f, 20)), .2)
        body *= (1 + .14 * np.sin(2 * np.pi * round(rot * T) * np.arange(a.N) / a.N))[:, None] * pan(p * .7) * 1.4
        x = at(tone, -35) + at(body, -37)
        return at(a.eq(hall(k + 'r', x, .5, .7, 2800), lambda f: lp(f, 1700, 1)), -37)
    A, B = pump('pumpA', 24.6, 5, -.7, 310), pump('pumpB', 22.9, 4, .7, 240)
    # 水流獨立：壓在 1.3 kHz 以下，把 2–8 kHz 留給錶針
    r = a.rng('w')
    bank = [bubble(f, (400 / f) ** .9) for f in np.exp(r.uniform(np.log(220), np.log(1100), 400))]
    fl = a.lfo('wf', .05, .4)
    trick = scatter(a, 'trick', 150, bank, .8, .6, .3, 1., envelope=np.exp(.2 * fl))[0]
    run = a.noise('run', lambda f: bump(f, 360, .8) / np.sqrt(np.maximum(f, 20)), .1) * np.exp(.15 * a.lfo('rl', .1, 1.2, 2))
    water = at(a.eq(hall('wr', at(trick, -34) + at(run, -36), .35, .8, 3000), lambda f: lp(f, 1500, 2)), -38)
    dr = scatter(a, 'drip', .30, [drip(r, f) for f in np.exp(r.uniform(np.log(380), np.log(1150), 50))], 1.5, .45, .4, .95)
    dr = level(same(dr, lambda x: a.eq(hall('dr', x, .8, .5, 4200, 1.4), lambda f: lp(f, 2400, 1))), -42.5)
    g = a.lfo('g', .03, .14)
    win = a.wind('win', [(300, .5, .9), (560, .45, .7), (980, .5, .4), (1800, .5, .16)], g, .32, .3, .05)
    slit = a.drift('slit', 505, 26, .06, g, np.exp(.55 * g), .55, .7)
    wind = at(hall('winr', at(win, -38) + at(slit, -46), .6, .5, 3200), -39)
    return dict(floor=stem('底噪', '灰藍長牆管路共振', floor), pumpA=stem('設備', '一號泵（左）', A), pumpB=stem('設備', '二號泵（右）', B),
                water=stem('設備', '水流（獨立）', trims(water, (0, -1, -2, -3))), drip=stem('天候', '偶發滴水', dr), wind=stem('天候', '高窗緩風', trims(wind)))
