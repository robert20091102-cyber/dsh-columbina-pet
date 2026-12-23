"""C 組地形音色。延續 synth.py 的介面：
持續音 render(f, a, rng, **p) -> (n,2)；撥擊音 render(freq, dur, vel, rng, **p) -> (n,)。全部數學合成，無取樣。"""
import numpy as np
from .synth import (SR, TAU, lp, bp, saw, odd, slownoise, smooth, _phase, _pan2, _norm, _partials, _choke,
                    SUSTAIN, STRUCK, pluck, modal)


# ---------- 持續音 ----------

def nband(f, a, rng, bw=14, width=.5, harm=(1, .45, .22, .10), hiss=.0):
    """窄帶噪聲成音高：低通噪聲調在各諧波上，聽得到音高也聽得到顆粒 (消磁檔案廳、遠風)。"""
    n = len(f)
    out = np.zeros((n, 2))
    th = _phase(f, rng)
    for i in (-1, 1):
        y = np.zeros(n)
        for k, h in enumerate(harm, 1):
            b = bw * k ** .6
            g = np.sqrt(SR / b / 3.2)
            y += h * g * (lp(rng.standard_normal(n), b, 2) * np.sin(k * th) + lp(rng.standard_normal(n), b, 2) * np.cos(k * th))
        if hiss:
            y += hiss * bp(rng.standard_normal(n), 2000, 7000)
        out += _pan2(y * a, i * width)
    return out * .16


def aircol(f, a, rng, breath=.22, od=.6, fc=900, width=.3, gust=.25):
    """空管氣柱：奇次諧波、管口風聲跟著音高共鳴，風壓慢慢起伏。"""
    n = len(f)
    w = 1 + gust * slownoise(n, .45, rng) + .5 * gust * slownoise(n, 1.7, rng)
    a = a * np.clip(smooth(w, 120), .25, 1.9)
    th = _phase(f * 2 ** (slownoise(n, 1.2, rng) * 5 / 1200), rng)
    y = (1 - od) * np.sin(th) + od * odd(th, f, 130 + fc * np.clip(a, 0, 1.3)) * 1.2
    out = np.zeros((n, 2))
    for i in (-1, 1):
        nb = lp(rng.standard_normal(n), 28, 2) * 14
        nb3 = lp(rng.standard_normal(n), 60, 2) * 8
        air = nb * np.sin(th) + .6 * nb3 * np.sin(3 * th) + .25 * bp(rng.standard_normal(n), 500, 2600)
        out += _pan2(y * a * .8 + air * breath * np.sqrt(np.clip(a, 0, 2)) * 1.2, i * width)
    return out * .32


def pipeharm(f, a, rng, parts=(2, 3, 4, 5, 6, 7, 9), rate=.11, width=.6):
    """乾管泛音持續音：同一根管子的泛音輪流亮起來。f 為管子基音。"""
    n = len(f)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    th = _phase(f * 2 ** (slownoise(n, .8, rng) * 2 / 1200), rng)
    for j, k in enumerate(parts):
        g = np.clip(.5 + .5 * np.sin(TAU * rate * (1 + .13 * j) * t + rng.uniform(0, TAU)), 0, 1) ** 2
        s = np.sin(k * th * (1 + 2e-4 * j)) + .5 * lp(rng.standard_normal(n), 18, 2) * 14 * np.sin(k * th)
        out += _pan2(s * g * a / k ** .75, width * (2 * (j % 2) - 1) * (.4 + .6 * rng.random()))
    return out * .5


def organ(f, a, rng, stops=(1, .5, .28, .16, .08, .05), chiff=.1, width=.35, trem=.05):
    """柔和氣柱風琴 (冷卻片地下線)。"""
    n = len(f)
    out = np.zeros((n, 2))
    da = np.maximum(np.gradient(smooth(a, 12)) * SR, 0)
    for i in (-1, 1):
        th = _phase(f * 2 ** ((i * 2.2 + slownoise(n, 1, rng)) / 1200), rng)
        y = sum(g * np.sin(k * th + k) for k, g in zip((1, 2, 3, 4, 6, 8), stops))
        y *= 1 + trem * np.sin(TAU * 3.1 * np.arange(n) / SR + i)
        y += bp(rng.standard_normal(n), 800, 4000) * (.02 + np.minimum(da * chiff * .06, .25))
        out += _pan2(y * a, i * width)
    return out * .3


def rubber(f, a, rng, stick=.7, form=(420, 950, 1900), width=.3):
    """膠輪摩擦：黏滑週期驅動的噪聲過三個共振峰，有模糊音高，不像煞車尖叫。"""
    n = len(f)
    th = _phase(f * 2 ** (slownoise(n, 6, rng) * 28 / 1200), rng)
    pulse = (np.clip(np.sin(th), 0, 1) ** 3) * (1 + .4 * slownoise(n, 14, rng))
    out = np.zeros((n, 2))
    for i in (-1, 1):
        x = rng.standard_normal(n) * ((1 - stick) + stick * 2.2 * pulse) + 1.5 * pulse
        y = sum(w * bp(x, c * .82, c * 1.22) for c, w in zip(form, (1, .7, .3)))
        out += _pan2((y + .5 * np.sin(th)) * a, i * width)
    return out * .35


def rail(f, a, rng, width=.45, wob=9):
    """輪軌低鳴：兩條略差的低鋸齒經過木製車廂，沒有尖銳摩擦。"""
    n = len(f)
    out = np.zeros((n, 2))
    for i in (-1, 1):
        th = _phase(f * 2 ** ((i * wob / 2 + 3 * slownoise(n, 1.5, rng)) / 1200), rng)
        y = saw(th, f, 180 + 420 * np.clip(a, 0, 1.2)) + .25 * bp(rng.standard_normal(n), 140, 500)
        out += _pan2(y * a, i * width)
    return out * .42


SUSTAIN.update(nband=nband, aircol=aircol, pipeharm=pipeharm, organ=organ, rubber=rubber, rail=rail)


# ---------- 撥擊音 ----------

def ep(f, dur, vel, rng, t60=3.2, idx=1.5, tine=.22, rel=.18, wow=0.):
    """電鋼琴：音叉加拾音器非對稱，力度大時才咬。"""
    d0 = t60 * (260 / f) ** .4
    n = int(min(d0 * 1.05, dur + rel + .1) * SR)
    t = np.arange(n) / SR
    th = TAU * f * t
    if wow:
        th = TAU * f * np.cumsum(2 ** (wow * np.sin(TAU * .8 * t + rng.uniform(0, 6)) / 1200)) / SR
    e = np.exp(-6.9 * t / d0)
    y = np.sin(th + idx * vel * np.exp(-t / .35) * np.sin(th)) * e
    y += tine * vel * np.sin(7.1 * th) * np.exp(-t / .09) + .06 * np.sin(2 * th) * e
    y = y + .35 * vel * y * y
    y -= np.mean(y)
    y[:48] *= np.linspace(0, 1, 48)
    return _norm(_choke(y, dur, rel), vel)


def softkey(f, dur, vel, rng, t60=1.6, warm=.7):
    """窗裡的軟鍵：毛氈包過的小鋼片。"""
    n = int(t60 * (400 / f) ** .4 * 1.1 * SR)
    y = _partials(f, n, (1, 2.0, 3.0, 4.07, 6.2), (1, .30 * (1.2 - warm), .10, .05 * vel, .02), np.array((1, .7, .4, .25, .1)) * t60 * (400 / f) ** .4, rng)
    m = int(.004 * SR)
    y[:m] *= np.sin(np.linspace(0, np.pi / 2, m)) ** 2
    k = int(.03 * SR)
    y[:k] += .10 * np.max(np.abs(y)) * lp(rng.standard_normal(k), 1400) * 3 * np.exp(-np.arange(k) / SR / .006)
    return _norm(y, vel)


def mutestr(f, dur, vel, rng, t60=.55, bright=.35):
    """悶弦：手掌壓住的低弦，留下指尖與木身。"""
    return pluck(f, dur, vel, rng, t60=t60, bright=bright, pos=.12, damp=.9, body=.5, nail=.2, inh=2e-4)


def ice(f, dur, vel, rng, t60=.22):
    """冰石：非諧短音，沒有長尾。"""
    n = int(t60 * 1.3 * SR)
    y = _partials(f, n, (1, 1.71, 2.83, 4.32, 6.05), (1, .55, .4, .2, .1), np.array((1, .7, .5, .3, .2)) * t60, rng)
    m = int(.02 * SR)
    y[:m] += .3 * bp(rng.standard_normal(m), 2500, 8000) * np.exp(-np.arange(m) / SR / .003)
    return _norm(y, vel)


def stylus(f, dur, vel, rng, t60=.05):
    """記錄筆：短、乾、有一點紙。f 決定筆桿共鳴。"""
    n = int((t60 + .03) * 1.4 * SR)
    t = np.arange(n) / SR
    y = bp(rng.standard_normal(n), f * .8, f * 1.25, 2) * 3 * np.exp(-t / t60 * 3) + .5 * np.sin(TAU * f * t) * np.exp(-t / .012)
    y += .3 * lp(rng.standard_normal(n), 500) * np.exp(-t / .008)
    y[:24] *= np.linspace(0, 1, 24)
    return _norm(y, vel)


def shaker(f, dur, vel, rng, t60=.09, atk=.02):
    """砂：慢起快落，中心頻率可調，不做成槍響的瞬態。"""
    n = int((t60 * 1.3 + atk) * SR)
    t = np.arange(n) / SR
    y = bp(rng.standard_normal(n), f * .6, min(f * 1.7, 18000))
    y *= np.where(t < atk, (t / atk) ** 1.6, np.exp(-6.9 * np.maximum(t - atk, 0) / t60)) * (1 + .5 * slownoise(n, 160, rng))
    return _norm(y, vel)


def swellnoise(f, dur, vel, rng, bw=.5, peak=.5, res=.0):
    """一次呼吸或一口浪：對稱起落的帶通噪聲，peak 為最高點位置。"""
    n = int(dur * SR)
    x = np.linspace(0, 1, n)
    y = bp(rng.standard_normal(n), f * 2 ** -bw, f * 2 ** bw)
    if res:
        y += res * lp(rng.standard_normal(n), 20, 2) * 16 * np.sin(TAU * f * np.arange(n) / SR)
    e = np.where(x < peak, np.sin(np.pi / 2 * x / peak), np.cos(np.pi / 2 * (x - peak) / (1 - peak))) ** 2
    return _norm(y * e, vel)


def rev(f, dur, vel, rng, src='modal', t60=None, **p):
    """逆向泛音：把敲擊倒過來，尾端 20 ms 收掉。算譜時結束點對齊拍點。"""
    fn = STRUCK[src]
    y = fn(f, dur, .8, rng, **(dict(t60=t60 or dur * 1.4) | p))
    n = int(dur * SR)
    y = np.pad(y, (0, max(0, n - len(y))))[:n][::-1].copy()
    m = int(.02 * SR)
    y[-m:] *= np.linspace(1, 0, m)
    y *= np.linspace(0, 1, n) ** .5
    return _norm(y, vel)


def felt(f, dur, vel, rng, t60=.35, drop=1.25):
    """包氈大鼓：圓的低音高，沒有噪聲瞬態，不像腳步也不像爆炸。加二三次泛音，小喇叭才聽得到。"""
    n = int(t60 * 1.3 * SR)
    t = np.arange(n) / SR
    fr = f * (1 + (drop - 1) * np.exp(-t / .035))
    th = TAU * np.cumsum(fr) / SR
    e = np.exp(-6.9 * t / t60)
    y = np.sin(th) * e + .42 * np.sin(2 * th) * e ** 1.6 + .30 * np.sin(3 * th + .5) * e ** 2.2 + .16 * np.sin(5 * th) * e ** 3
    y *= 1 - np.exp(-t / .003)
    return _norm(y, vel)


STRUCK.update(ep=ep, softkey=softkey, mutestr=mutestr, ice=ice, stylus=stylus, shaker=shaker, swellnoise=swellnoise, rev=rev, felt=felt)
