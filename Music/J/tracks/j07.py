"""J07 折返線月台：電纜低鳴、隧道遠風、空車內殼細震。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J07', '折返線月台', '折返線・雙軌月台', 80, 707
STATES = []


def render(a):
    plat = lambda k, x, w=.5, d=.6, b=3000: a.room(k, x, (2.6, 1.9, .7), [(18, .28, -.85), (27, .26, .85), (49, .2, -.6), (77, .16, .7)], w, d, .006, b)
    floor = at(a.noise('fl', lambda f: (bump(f, 78, .8) + .3 * bump(f, 330, .9)) / np.sqrt(np.maximum(f, 20)), .15), -39) + air(a, -44)
    # 電纜：120 Hz 系列加上隨電流起伏的微弱電暈寬頻 (相同週期調幅)
    hum = a.hum('cab', [(120, .6), (240, .6), (360, .35), (480, .1), (600, .035)], .0001, .16, -.7, .25)
    hum = hum + a.hum('cab2', [(120, .4), (240, .4), (360, .3)], .0001, .16, .75, .15)
    t = np.arange(a.N) / a.N
    cor = a.noise('cor', lambda f: bump(f, 1150, .45) / np.sqrt(np.maximum(f, 20)), .05) * (np.clip(np.sin(2 * np.pi * 120 * T * t), 0, 1) * np.exp(.3 * a.lfo('cl', .1, .7)))[:, None]
    cable = at(plat('cr', at(hum, -39) + at(cor, -43), .3, .8), -38)
    # 隧道：兩端洞口各自呼吸，管狀共振寬而低
    g = a.lfo('g', .025, .12)
    tun = [(47, 4), (79, 5), (118, 5), (171, 6), (246, 6)]
    y = a.noise('tun', lambda f: (sum(peak(f, c, q) for c, q in tun) + .4) * lp(f, 240, 1) / np.sqrt(np.maximum(f, 20)), .05)
    y = y * np.exp(.3 * np.stack([g, np.roll(g, int(2.4 * SR))], 1))
    far = a.wind('tw', [(260, .5, 1.), (470, .5, .6), (880, .5, .3), (1700, .5, .14)], g, .36, .6, .05)
    tunnel = at(plat('tr', at(y, -34) + at(far, -37), .8, .35, 3000), -34)
    # 空車內殼：板件與扶手座的細震，叢集短促而輕；沒有車門、沒有腳步
    r = a.rng('sh')
    F = np.array([390, 545, 760, 1080, 1460, 1900])
    bank = []
    for _ in range(40):
        L = r.uniform(.5, 1.6)
        y = np.zeros(int((L + .3) * SR), np.float32)
        n = int(L * r.uniform(17, 30))
        for p in np.sort(r.uniform(0, L, n)):
            k = modes(r, F * r.uniform(.97, 1.03), r.uniform(.004, .016, 6), r.uniform(.2, 1, 6) / (F / 390) ** .6, .0015)
            i = int(p * SR)
            k = k[:len(y) - i]
            y[i:i + len(k)] += k * r.uniform(.2, 1) * np.sin(np.pi * p / L)
        bank.append(y)
    sh = scatter(a, 'shell', .24, bank, 1.3, .35, .45, .85, envelope=.5 + .7 * pos(g))
    car = lambda x: a.eq(plat('sr', a.room('box', x, (.5, .35, .2), [(6, .4, -.5), (9, .35, .5), (15, .25, -.3)], .5, .6), .35, .7), lambda f: lp(f, 3000, 1) * (1 + .7 * bump(f, 520, .3)))
    body = a.noise('body', lambda f: (peak(f, 96, 9) + .6 * peak(f, 163, 11) + .3 * peak(f, 274, 12)), .2) * np.exp(.4 * np.roll(g, SR))[:, None]
    shell = add(level(same(sh, car), -40), trims(at(car(body), -43)))
    return dict(floor=stem('底噪', '月台底噪', floor), cable=stem('設備', '電纜低鳴', cable), shell=stem('設備', '空車內殼細震', shell), tunnel=stem('天候', '隧道遠風', trims(tunnel)))
