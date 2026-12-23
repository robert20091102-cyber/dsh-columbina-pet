"""各場景共用的事件鋪排。"""
import numpy as np
from .amb import *          # noqa: F401,F403
from .amb import SR, pans

DENS = [1., .6, .3, .1]     # 主版、微疏、疏、極疏


def scatter(a, key, rate, bank, regular=1., spread=.5, lo=.35, hi=1., side=None, envelope=None):
    """隨機散佈 bank 裡的聲響，回傳四種稀疏度。增益為對數常態；envelope 為 0–1 曲線，改變局部出現機率與力度"""
    t, rank = a.times(key, rate, regular)
    r = a.rng(key + 'g')
    n = len(t)
    pick, g = r.integers(len(bank), size=n), np.exp(np.clip(r.normal(0, spread, n), -2, 1.2 * spread))
    P = pans(r, n, lo, hi)
    if side:
        P = np.stack([pan(side * abs(q)) for q in r.uniform(lo, hi, n)])
    if envelope is not None:
        g = g * envelope[t]
    out = []
    for d in DENS:
        k = np.flatnonzero(rank < d)
        out.append(a.place(t[k], lambda j: bank[pick[k[j]]], (g[k, None] * P[k]).astype(np.float32)))
    return out


def same(v, f):
    """四種稀疏度套同一處理"""
    return [f(x) for x in v]


def level(v, L):
    """以主版定響度，其餘套同一增益"""
    g = np.float32(10 ** ((L - lufs(v[0])) / 20))
    return [x * g for x in v]


def add(*vs):
    return [sum(x) for x in zip(*vs)]


class Trim(list):
    """只差增益的版本：不另存分軌，增益寫進 JSON"""
    def __init__(s, v, dbs):
        super().__init__(v)
        s.dbs = list(dbs)


def trims(x, dbs=(0, -.8, -1.6, -2.4)):
    """連續聲在較疏版本略降"""
    return Trim([x * np.float32(10 ** (d / 20)) for d in dbs], dbs)


def stem(layer, zh, v, on=True):
    return dict(layer=layer, zh=zh, v=v if isinstance(v, list) else [v] * 4, shared=not isinstance(v, list), on=on)


def air(a, L, key='airbed', lo=350, hi=8000, slope=1., coh=.05):
    """很小聲的寬頻空氣底，讓空間不悶；高頻以每倍頻 6 dB 平順下降，沒有尖峰"""
    return at(a.noise(key, lambda f: (lo / np.maximum(f, lo)) ** slope * hp(f, lo * .6, 1) * lp(f, hi, 2), coh), L)


def pos(x):
    """慢曲線轉成 0–1"""
    return 1 / (1 + np.exp(-2.2 * x))
