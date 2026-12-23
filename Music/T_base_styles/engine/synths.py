"""自寫音色。全部是物理／加法／FM 模型，沒有任何人聲取樣，也沒有共振峰（母音）濾波。"""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt
SR = 48000
def _t(d): return np.arange(int(d * SR)) / SR
def _f(x, k, fc, o=2): return sosfilt(butter(o, fc, k, fs=SR, output='sos'), x, axis=0)

@njit(cache=True)
def release(g, a):
    o = np.empty_like(g); y = 1.0
    for i in range(len(g)):
        y = g[i] if g[i] < y else 1 - (1 - y) * a if (1 - (1 - y) * a) < g[i] else g[i]
        o[i] = y
    return o

@njit(cache=True)
def _ks(ex, D, g, s):
    n = len(D); y = np.zeros(n); m = len(ex)
    for i in range(n):
        d = i - D[i]; v = 0.0
        if d > 2:
            k = int(d); f = d - k
            a = y[k] * (1 - f) + y[k + 1] * f if k + 1 < i else y[k]
            b = y[k - 1] * (1 - f) + y[k] * f
            v = g[i] * ((1 - s) * a + s * b)
        y[i] = v + (ex[i] if i < m else 0.0)
    return y

def _pluck(f, dur, vel, r, t60=3., damp=.35, pos=.18, bright=5000, rel=.12, bend=None, tail=1.2):
    n = int((dur + tail) * SR); t = np.arange(n) / SR
    fv = np.full(n, f) if bend is None else f * 2 ** (np.interp(t, [b[0] for b in bend], [b[1] for b in bend]) / 12)
    D = SR / fv - damp; m = int(SR / f)
    ex = r.standard_normal(m); ex -= ex.mean(); k = max(1, int(pos * m)); ex = ex - np.roll(ex, k)
    ex = _f(np.r_[ex, np.zeros(200)], 'lowpass', min(20000, bright * (.35 + .9 * vel)), 1)
    g = 10 ** (-3 / fv / t60); off = t > dur; g[off] *= 10 ** (-3 / fv[off] / rel) 
    return _ks(ex, D, g, damp) * vel

def _modal(f, ratios, amps, decs, d, vel, r, detune=.0, nz=0., nzfc=3000):
    t = _t(d); y = np.zeros(len(t))
    for q, a, dc in zip(ratios, amps, decs):
        ff = f * q * (1 + r.normal(0, detune))
        if ff < 20000: y += a * (.45 + .55 * vel if q > 2 else 1) * np.sin(2 * np.pi * ff * t + r.uniform(0, .6)) * np.exp(-t * 6.9 / dc)
    if nz: y += nz * _f(r.standard_normal(len(t)), 'lowpass', nzfc) * np.exp(-t / .006)
    y[:24] *= np.linspace(0, 1, 24)
    return y * vel

def _swell(d, a, rel, tail):
    t = _t(d + tail); return t, np.minimum(1, t / a) ** 1.3 * np.where(t < d, 1, np.exp(-(t - d) / rel))
def _slow(n, r, rate, lo=0., hi=1.):
    k = int(n / SR * rate) + 4; p = r.uniform(lo, hi, k); x = np.linspace(0, k - 3, n); i = x.astype(int); f = x - i
    f = (1 - np.cos(np.pi * f)) / 2; return p[i] * (1 - f) + p[i + 1] * f

def _tex(L, X, gen):
    """長音景：頭尾等功率交叉淡化，折回後沒有接縫。"""
    n = int((L + X) * SR); y = gen(n); k = int(X * SR); a = np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    if y.ndim == 1: y = np.stack([y, y], 1)
    y[:k] *= a; y[-k:] *= a[::-1]; return y

# ---------- T01 ----------
def bearing(f, d, v, r, spin=None, amb=False):
    """軸承旋轉：滾珠噪音＋兩個鋼殼共振＋每圈不等距的金屬刻點。spin=[(秒, 圈/秒)…] 時會加減速。"""
    X = 0.6
    def g(n):
        t = np.arange(n) / SR; rv = np.full(n, 1.6667) if spin is None else np.interp(t, [q[0] for q in spin], [q[1] for q in spin])
        ph = np.cumsum(rv) / SR; nz = r.standard_normal((n, 2))
        am = .55 + .3 * np.cos(2 * np.pi * ph) + .15 * np.cos(2 * np.pi * ph * 3 + 1)
        y = 1.1 * _f(nz, 'bandpass', (60, 190)) + .55 * _f(nz, 'bandpass', (300, 345)) * 2 + .5 * _f(nz, 'bandpass', (860, 930)) * 1.6 + .10 * _f(nz, 'highpass', 3000)
        y = y * am[:, None] * (.5 + .5 * rv / 1.6667)[:, None]
        for k in range(int(ph[-1])):
            for a, q in ((0, 1.), (.19, .5), (.44, .8), (.56, .35), (.81, .6)):
                i = np.searchsorted(ph, k + a); h = _modal(1240 * (1 + .04 * q), [1, 2.32, 4.25], [1, .5, .25], [.09, .05, .03], .12, q, r)
                m = min(len(h), n - i)
                if m > 0: y[i:i + m, 0] += .5 * h[:m]; y[i:i + m, 1] += .35 * h[:m]
        return y
    return _tex(d, X, g) if spin is None else g(int((d + .3) * SR)) * np.minimum(1, (d + .3 - _t(d + .3)) / .3)[:, None]
def mute_bass(f, d, v, r):
    y = _pluck(f, min(d, .55), v, r, t60=.75, damp=.5, pos=.12, bright=1500, rel=.05, tail=.25)
    y = y / (np.abs(y).max() + 1e-9) * v; t = np.arange(len(y)) / SR
    return np.tanh(1.7 * (y + .7 * v * np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * np.where(t < d, 1, np.exp(-(t - d) / .03))))
def steel_hit(f, d, v, r): return _modal(f, [1, 1.51, 2.76, 3.9, 5.4, 7.1], [1, .6, .7, .35, .3, .15], [.35, .25, .22, .14, .1, .06], .5, v, r, .004, .35, 6000)
def pipe(f, d, v, r): return _modal(f, [1, 2.76, 5.40, 8.93], [1, .45, .22, .08], [.9, .4, .18, .08], 1.1, v, r, .001, .12, 5000)
def press(f, d, v, r):
    t = _t(.6); y = np.sin(2 * np.pi * (f * t + 22 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 11)
    return v * (y + .5 * _f(r.standard_normal(len(t)), 'lowpass', 500) * np.exp(-t * 22)) + np.pad(.18 * steel_hit(233, .4, v, r), (0, max(0, len(t) - int(.5 * SR))))[:len(t)]
def ratchet(f, d, v, r): return _modal(f, [1, 2.4, 3.8], [1, .7, .4], [.06, .04, .03], .1, v, r, .02, .3, 7000)
def bowed_plate(f, d, v, r):
    t, e = _swell(d, min(.7, d * .4), .5, 2.2); y = np.zeros(len(t))
    for q, a in ((1, 1), (2.003, .35), (2.76, .28), (4.07, .16), (5.4, .12)):
        w = _slow(len(t), r, 3, .55, 1); y += a * w * np.sin(2 * np.pi * f * q * t + 3 * np.sin(2 * np.pi * .23 * t + q) * .12 + r.uniform(0, 6))
    nb = _f(r.standard_normal(len(t)), 'bandpass', (f * 2.6, f * 2.95)) * .9 + _f(r.standard_normal(len(t)), 'bandpass', (f * .985, f * 1.015)) * 2.2
    return v * e * (y + .5 * nb)
def shop_air(f, d, v, r):
    """夜裡的廠房空氣：低頻通風＋極遠的金屬輕響，沒有拍點。"""
    def g(n):
        nz = r.standard_normal((n, 2)); y = _f(nz, 'bandpass', (55, 260)) * _slow(n, r, .2, .6, 1)[:, None] + .06 * _f(nz, 'bandpass', (1500, 2600))
        for _ in range(int(n / SR / 3)): i = r.integers(0, n - 30000); h = _modal(r.uniform(700, 1500), [1, 2.76, 5.4], [1, .4, .2], [.4, .2, .1], .5, r.uniform(.05, .2), r); y[i:i + len(h), r.integers(2)] += h
        return v * y
    return _tex(d, 2., g)
# ---------- T02 ----------
def bowl_drop(f, d, v, r):
    y = _modal(f, [1, 2.31, 3.97, 5.9], [1, .32, .16, .07], [.5, .22, .12, .06], .7, v, r, .003, .08, 6000); t = _t(.05)
    i = int(.012 * SR); y[i:i + len(t)] += .5 * v * np.sin(2 * np.pi * (f * 1.6 * t + 9000 * t * t)) * np.exp(-t * 90); return y
def cloth_wind(f, d, v, r):
    """晾衣架上的風：緩慢低頻風聲＋布料拍動。週期超過 5 秒，刻意不做成吸吐節奏。"""
    def g(n):
        nz = r.standard_normal((n, 2)); y = _f(nz, 'bandpass', (90, 420)) * _slow(n, r, .19, .45, 1)[:, None] + .16 * _f(nz, 'bandpass', (500, 1300)) * _slow(n, r, .13, .2, 1)[:, None]
        for _ in range(int(n / SR / 2.6)):
            i = r.integers(0, n - SR); c = r.integers(2)
            for k in range(r.integers(2, 5)):
                m = int(.07 * SR); j = i + int(k * r.uniform(.09, .15) * SR)
                if j + m < n: y[j:j + m, c] += .8 * _f(r.standard_normal(m), 'bandpass', (180, 900)) * np.hanning(m) * r.uniform(.3, 1)
        return y * v
    return _tex(d, 2., g)
def rope(f, d, v, r): return _modal(f, [1, 2.7, 4.6], [1, .35, .15], [.12, .06, .04], .2, v, r, .01, .4, 1800)
# ---------- T03 ----------
def relay(f, d, v, r):
    y = np.zeros(int(.09 * SR))
    for t0, a in ((0, 1), (.0045, .45), (.0085, .2)):
        h = _modal(f, [1, 1.83, 2.9, 4.4], [1, .8, .5, .25], [.014, .010, .007, .005], .05, a, r, .01, .25, 9000); i = int(t0 * SR); y[i:i + len(h)] += h
    t = _t(.05); y[:len(t)] += .8 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 95); return y * v
def fm_glass(f, d, v, r):
    t = _t(max(d, .2) + 1.6); m = 1.5 * v * np.exp(-t * 9) * np.sin(2 * np.pi * 7 * f * t) + .55 * v * np.exp(-t * 3) * np.sin(2 * np.pi * 3 * f * t)
    y = np.sin(2 * np.pi * f * t + m) * np.exp(-t * 3.0) + .35 * np.sin(2 * np.pi * 2.001 * f * t) * np.exp(-t * 4.5)
    y[:60] *= np.linspace(0, 1, 60); return v * y
@njit(cache=True)
def _ladder(x, fc, res):
    a = b = c = d = 0.0; o = np.empty_like(x)
    for i in range(len(x)):
        g = 1 - np.exp(-2 * np.pi * fc[i] / 48000.0); u = np.tanh(x[i] - res * d)
        a += g * (u - a); b += g * (a - b); c += g * (b - c); d += g * (c - d); o[i] = d
    return o
def _saw(f, t, r):
    y = np.zeros(len(t)); K = int(max(1, min(40, 8000 / f)))      # 後面必經低通，8 kHz 以上不必算
    ph = r.uniform(0, 1)
    for k in range(1, K + 1): y += np.sin(2 * np.pi * k * (f * t + ph)) / k
    return y * .6
def lp_synth(f, d, v, r, fc=500, env=1800, dec=7., a=.004, rel=.10, res=1.6):
    t = _t(d + rel * 6); e = np.minimum(1, t / a) * np.where(t < d, 1, np.exp(-(t - d) / rel))
    return v * e * _ladder(_saw(f * 1.0015, t, r) + _saw(f * .9985, t, r), fc + env * v * np.exp(-t * dec), res)
def lp_pad(f, d, v, r, fc=900):
    t, e = _swell(d, min(1.2, d * .4), .8, 3.); w = fc * (.7 + .3 * np.sin(2 * np.pi * .11 * t + r.uniform(0, 6)))
    L = _ladder(_saw(f * 1.002, t, r) + _saw(f * .9975, t, r), w, .4); R = _ladder(_saw(f * 1.0035, t, r) + _saw(f * .999, t, r), w, .4)
    return v * e[:, None] * np.stack([L, R], 1)
def sub(f, d, v, r):
    t = _t(d + .12); e = np.minimum(1, t / .008) * np.where(t < d, 1, np.exp(-(t - d) / .03)); return v * e * (np.sin(2 * np.pi * f * t) + .18 * np.sin(4 * np.pi * f * t))
def ekick(f, d, v, r):
    t = _t(.32); return v * np.sin(2 * np.pi * (f * t + 90 * (1 - np.exp(-t * 60)) / 60)) * np.exp(-t * 14)
def tick(f, d, v, r):
    t = _t(.05); return v * _f(r.standard_normal(len(t)), 'highpass', 6500) * np.exp(-t * 140)
def beat_merge(f, d, v, r, start=7.0, at=.6):
    """拍頻合一：兩音原本差 start Hz、互相打架，在 at×d 處收斂成同一個音。"""
    t, e = _swell(d, .25, .5, 2.5); df = start * np.clip(1 - t / (d * at), 0, 1) ** 1.6; w = 2 * np.pi * np.cumsum(f + df / 2) / SR; u = 2 * np.pi * np.cumsum(f - df / 2) / SR
    a = sum(np.sin(k * w) / k ** 2 for k in (1, 2, 3)); b = sum(np.sin(k * u) / k ** 2 for k in (1, 2, 3))
    return v * e[:, None] * np.stack([.65 * a + .35 * b, .35 * a + .65 * b], 1)
def ping(f, d, v, r):
    t = _t(2.4); return v * np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) * np.minimum(1, t / .01)
def rack_hum(f, d, v, r):
    def g(n):
        t = np.arange(n) / SR; nz = _f(r.standard_normal((n, 2)), 'bandpass', (120, 600)) * .5
        h = sum(a * np.sin(2 * np.pi * q * t) for q, a in ((60, .5), (120, .35), (240, .1))); return v * (nz + h[:, None])
    return _tex(d, 1.5, g)
# ---------- T04 ----------
def damp_drum(f, d, v, r):
    t = _t(.4); ph = f * t + 26 * (1 - np.exp(-t * 38)) / 38
    y = np.sin(2 * np.pi * ph) * np.exp(-t * 19) + .3 * np.sin(2 * np.pi * 1.59 * ph) * np.exp(-t * 30) + .15 * np.sin(2 * np.pi * 2.3 * ph) * np.exp(-t * 42)
    return v * (y + .55 * _f(r.standard_normal(len(t)), 'lowpass', 420) * np.exp(-t * 55))
def rim_brush(f, d, v, r):
    n = int(max(.09, d) * SR); e = np.linspace(0, 1, n) ** 1.6 * np.r_[np.ones(n - 400), np.linspace(1, 0, 400)]
    y = _f(r.standard_normal(n), 'bandpass', (1700, 6200)) * e; w = _modal(820, [1, 2.1], [1, .5], [.03, .02], .06, .35 * v, r)
    y = np.r_[y, np.zeros(len(w))]; y[n - 300:n - 300 + len(w)] += w; return v * y
def bridge_wind(f, d, v, r):
    def g(n):
        nz = r.standard_normal((n, 2)); return v * (_f(nz, 'bandpass', (45, 170)) * _slow(n, r, .15, .5, 1)[:, None] + .05 * _f(nz, 'bandpass', (600, 760)) * _slow(n, r, .1, 0, 1)[:, None])
    return _tex(d, 2., g)
# ---------- T05 ----------
def _body(y, peaks):
    o = y.copy()
    for fc, bw, a in peaks: o += a * _f(y, 'bandpass', (fc - bw / 2, fc + bw / 2), 1)
    return o
def guqin(f, d, v, r, slide=None, vib=0.):
    """slide=[(秒, 半音)…] 走手滑音，按弦摩擦聲跟著手速。"""
    n = d + 2.2; b = slide or [(0, 0)]
    if vib: tt = np.arange(0, n, .02); base = np.interp(tt, [q[0] for q in b], [q[1] for q in b]); on = np.clip((tt - .35) / .4, 0, 1); b = list(zip(tt, base + vib * on * np.sin(2 * np.pi * 4.3 * tt)))
    y = _pluck(f, d, v, r, t60=6.5 if f < 200 else 4.5, damp=.46, pos=.09, bright=3000, rel=.6, bend=b, tail=2.2)
    y = _body(y, ((190, 70, .7), (410, 120, .5)))
    if slide:
        t = np.arange(len(y)) / SR; sp = np.abs(np.gradient(np.interp(t, [q[0] for q in slide], [q[1] for q in slide]))) * SR
        y += .012 * v * np.minimum(1, sp / 18) * _f(r.standard_normal(len(y)), 'bandpass', (900, 3800))
    return y
def ruan(f, d, v, r): return _body(_pluck(f, d, v, r, t60=1.7, damp=.32, pos=.22, bright=5200, rel=.09, tail=.5), ((240, 90, .8), (520, 160, .6)))
def sheng(f, d, v, r):
    t, e = _swell(d, .09, .07, .5); y = np.zeros(len(t)); w = 2 * np.pi * f * (1 + r.normal(0, .0008)) * t
    for k in range(1, 17):
        if f * k < 14000: y += (1.0 if k % 2 else .55) / k ** .85 * np.sin(k * w + r.uniform(0, 6)) * (1 + .03 * np.sin(2 * np.pi * 5.1 * t + k))
    return v * e * _f(y, 'highpass', 250) * .3
def wheel_wood(f, d, v, r): return _modal(f, [1, 2.57, 4.86, 7.2], [1, .4, .2, .08], [.14, .06, .035, .02], .25, v, r, .004, .22, 2600)
def water_run(f, d, v, r):
    def g(n):
        nz = r.standard_normal((n, 2)); y = .5 * _f(nz, 'bandpass', (450, 2600)) * _slow(n, r, .5, .6, 1)[:, None] * .5 + .5 * _f(nz, 'bandpass', (120, 400)) * .4
        for _ in range(int(n / SR * 7)):
            i = r.integers(0, n - 4000); t = _t(.06); q = r.uniform(420, 1500); y[i:i + len(t), r.integers(2)] += .35 * r.uniform(.2, 1) * np.sin(2 * np.pi * (q * t + 3500 * t * t)) * np.exp(-t * 70)
        return v * y
    return _tex(d, 1.5, g)
def tang_drum(f, d, v, r):
    t = _t(.9); ph = f * t + 14 * (1 - np.exp(-t * 18)) / 18; return v * (np.sin(2 * np.pi * ph) * np.exp(-t * 6.5) + .35 * np.sin(2 * np.pi * 1.51 * ph) * np.exp(-t * 11) + .4 * _f(r.standard_normal(len(t)), 'lowpass', 900) * np.exp(-t * 60))
def far_bell(f, d, v, r): return _modal(f, [.5, 1, 1.19, 1.5, 2, 2.74, 3.76], [.35, 1, .4, .25, .5, .25, .12], [5, 4, 3, 2.4, 2, 1.2, .8], 5, v, r, .001)
# ---------- T06 ----------
def brush_ride(f, d, v, r, turns=1):
    """刷鈸一圈：刷毛沿鈸面走一圈，聲像跟著繞。"""
    n = int((d + .8) * SR); t = np.arange(n) / SR; ph = np.clip(t / d, 0, 1) * turns; nz = r.standard_normal(n); y = _f(nz, 'highpass', 3800) * .7 + _f(nz, 'bandpass', (6500, 11000)) * .6
    for _ in range(26): q = r.uniform(2300, 9000); y += .018 * np.sin(2 * np.pi * q * t + r.uniform(0, 6)) * _slow(n, r, 5, .2, 1)
    e = (.35 + .65 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8) * np.minimum(1, t / .06) * np.where(t < d, 1, np.exp(-(t - d) / .18)); p = .5 + .42 * np.sin(2 * np.pi * ph - np.pi / 2)
    return v * (y * e)[:, None] * np.stack([np.sqrt(1 - p), np.sqrt(p)], 1)
def brush_tap(f, d, v, r):
    t = _t(.16); return v * _f(r.standard_normal(len(t)), 'bandpass', (900, 7000)) * np.exp(-t * 34) * np.minimum(1, t / .004)
def wood_ep(f, d, v, r):
    """木質電鋼琴：簧片基音＋木槌敲擊，力度大時才有一點沙。"""
    t = _t(d + .35); e = np.where(t < d, 1, np.exp(-(t - d) / .06)); m = (.9 * v) * np.exp(-t * 4) * np.sin(2 * np.pi * f * t)
    y = np.sin(2 * np.pi * f * t + m) * np.exp(-t * 1.5) + .16 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 6); y = np.tanh(1.5 * v * y) / 1.2; w = _modal(330, [1, 2.6], [1, .4], [.05, .03], .1, .28 * v, r); y[:len(w)] += w[:len(y)]
    y[:40] *= np.linspace(0, 1, 40); tr = 1 + .10 * np.sin(2 * np.pi * 4.6 * t); return v * e * y * tr
def town_air(f, d, v, r):
    def g(n):
        nz = r.standard_normal((n, 2)); y = _f(nz, 'bandpass', (80, 300)) * .8
        for _ in range(int(n / SR * 1.2)): i = r.integers(0, n - 30000); h = _modal(r.uniform(900, 2100), [1, 2.7], [1, .4], [.25, .1], .4, r.uniform(.05, .22), r); y[i:i + len(h), r.integers(2)] += h
        return v * y
    return _tex(d, 1.5, g)
# ---------- T07 ----------
def rail_joint(f, d, v, r):
    y = np.zeros(int(.42 * SR))
    for t0, a in ((0, 1), (.105, .72)):
        t = _t(.28); h = np.sin(2 * np.pi * (f * t + 18 * (1 - np.exp(-t * 40)) / 40)) * np.exp(-t * 20) + .5 * _f(r.standard_normal(len(t)), 'lowpass', 650) * np.exp(-t * 45); s = .16 * _modal(610, [1, 2.4, 4.3], [1, .6, .3], [.12, .07, .04], .28, 1, r); h += s[:len(h)]
        i = int(t0 * SR); y[i:i + len(h)] += a * h
    return v * y
def rail_roll(f, d, v, r, idle=False):
    def g(n):
        nz = r.standard_normal((n, 2)); y = _f(nz, 'bandpass', (50, 240)) + (.0 if idle else .10) * _f(nz, 'bandpass', (1200, 2600)); return v * y * _slow(n, r, .7, .75, 1)[:, None]
    return _tex(d, 1.5, g)
# ---------- T08 ----------
def key_noise(f, d, v, r): return v * (_modal(140, [1, 2.3, 4.1], [1, .5, .2], [.07, .05, .03], .15, 1, r, .03, .25, 1800))
def city_air(f, d, v, r):
    def g(n):
        nz = r.standard_normal((n, 2)); return v * (_f(nz, 'bandpass', (60, 260)) * _slow(n, r, .2, .6, 1)[:, None] + .04 * _f(nz, 'highpass', 5000) * _slow(n, r, .3, .2, 1)[:, None])
    return _tex(d, 2., g)
