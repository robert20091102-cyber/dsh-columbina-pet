"""J06 外環廢料場：遠處鋼材冷縮、吹過車殼的低風、吊具靜態應力。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J06', '外環廢料場', '外環廢料場（戶外）', 90, 606
STATES = []


def render(a):
    yard = lambda k, x, w=.35, d=.7, b=2400: a.room(k, x, (1.8, 1.3, .5), [(140, .22, -.9), (235, .18, .9), (390, .1, -.8)], w, d, .03, b)
    g = a.lfo('g', .025, .13)
    floor = at(a.noise('far', lambda f: (bump(f, 70, .9) + .35 * bump(f, 260, 1.)) / np.sqrt(np.maximum(f, 20)), .1), -37) + air(a, -43)
    # 車殼：每個空腔各有共鳴，隨陣風輕輕變高
    w = at(a.wind('w', [(110, .6, 1.), (220, .5, .8), (420, .5, .5), (800, .5, .28), (1600, .5, .14)], g, .34, .4), -34)
    for i, (f, bw, p, L) in enumerate([(92, 5, -.8, -41), (147, 7, .7, -42), (233, 10, -.5, -43), (341, 15, .95, -46)]):
        m = .7 * np.roll(g, int(SR * .9 * i)) + .5 * a.lfo(f'c{i}', .06, .35)
        w = w + at(a.drift(f'cav{i}', f, bw, .035, m, np.exp(.5 * m), p, .5), L)
    # 冷縮：遠處厚鋼的輕響，衰減短、起音軟、間隔極不規則
    r = a.rng('st')
    bank = []
    for _ in range(50):
        f = np.exp(r.uniform(np.log(240), np.log(620)))
        q = np.array([1, 1.48, 2.17, 2.83, 3.71]) * f * r.uniform(.97, 1.03, 5)
        k = modes(r, q, r.uniform(.03, .11, 5) * (400 / f) ** .3, np.array([1, .8, .5, .3, .15]) * r.uniform(.4, 1, 5), .005)
        bank.append(k)
    steel = scatter(a, 'steel', .22, bank, .8, .5, .5, 1.)
    steel = level(same(steel, lambda x: a.eq(yard('sr', x, .6, .5, 3600), lambda f: lp(f, 2200, 1))), -41)
    # 吊具：靜止受力的長吱嘎。黏滑脈衝率 18–42 Hz 緩變，激發鋼索與吊臂共鳴；沒有起吊或行走
    bank = []
    for _ in range(14):
        n = int(SR * r.uniform(2.2, 4.2))
        t = np.arange(n) / n
        rate = r.uniform(18, 30) * (1 + r.uniform(-.25, .45) * t + .06 * np.sin(2 * np.pi * r.uniform(1, 3) * t))
        ph = np.cumsum(rate) / SR
        x = np.zeros(n)
        i = np.flatnonzero(np.diff(np.floor(ph)) > 0)
        x[np.clip(i + r.integers(-90, 90, len(i)), 0, n - 1)] = r.uniform(.4, 1, len(i))
        X, f = np.fft.rfft(x), np.fft.rfftfreq(n, 1 / SR)
        H = sum(b * peak(f, c * r.uniform(.94, 1.06), 9) * np.exp(-1j * np.pi * r.random()) for c, b in [(170, .8), (268, 1), (415, .7), (690, .35), (1020, .15)])
        bank.append((unit(np.fft.irfft(X * H * lp(f, 900, 1), n)) * np.sin(np.pi * t) ** 1.5).astype(np.float32))
    rig = scatter(a, 'rig', .10, bank, 2., .3, .6, .95)
    rig = level(same(rig, lambda x: a.eq(yard('rr', x, .6, .5, 3000), lambda f: lp(f, 1500, 1))), -39.5)
    return dict(floor=stem('底噪', '戶外遠底噪', floor), rig=stem('設備', '吊具靜態應力', rig), wind=stem('天候', '車殼低風', trims(w)), steel=stem('天候', '遠處鋼材冷縮', steel))
