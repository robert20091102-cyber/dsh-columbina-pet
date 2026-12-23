"""離線合成音色庫：全部由數學模型產生，沒有任何取樣、人聲或共振峰人聲模型。"""
import numpy as np, zlib
from functools import lru_cache
from numba import njit
from scipy import signal
SR = 48000

def rng_of(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)

@njit(cache=True, fastmath=True)
def modal(n, f, a, d1, d2, mix, ph):
    """衰減正弦模態組；兩段衰減（弦的快慢衰減）。"""
    out = np.zeros(n)
    for i in range(len(f)):
        w = 2 * np.pi * f[i] / 48000.0
        cr, ci = np.cos(w), np.sin(w)
        x, y = np.cos(ph[i]), np.sin(ph[i])
        g1, g2 = np.exp(-6.91 / (d1[i] * 48000)), np.exp(-6.91 / (d2[i] * 48000))
        e1, e2 = a[i] * (1 - mix), a[i] * mix
        for t in range(n):
            out[t] += y * (e1 + e2)
            x, y = x * cr - y * ci, x * ci + y * cr
            e1 *= g1; e2 *= g2
            if e1 + e2 < 1e-7: break
    return out

@njit(cache=True, fastmath=True)
def modal_glide(n, f, a, d1, ratio, ph):
    out = np.zeros(n)
    for i in range(len(f)):
        p = ph[i]; g = np.exp(-6.91 / (d1[i] * 48000)); e = a[i]; w = 2 * np.pi * f[i] / 48000.0
        for t in range(n):
            out[t] += e * np.sin(p); p += w * ratio[t]; e *= g
            if e < 1e-7: break
    return out

@njit(cache=True, fastmath=True)
def harm(phase, env, dark, bright, ph):
    """諧波列；亮度隨力度包絡在 dark/bright 兩組頻譜間移動。"""
    n = len(phase); K = len(dark); out = np.zeros(n)
    cp, sp = np.cos(ph), np.sin(ph)
    for t in range(n):
        c, s = np.cos(phase[t]), np.sin(phase[t]); x, y = c, s; e = env[t]; v = 0.0
        for k in range(K):
            v += (dark[k] + (bright[k] - dark[k]) * e) * (y * cp[k] + x * sp[k])
            x, y = x * c - y * s, x * s + y * c
        out[t] = v * e
    return out

def bp(x, lo, hi, o=2): return signal.sosfilt(signal.butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)

def _rel(x, dur, rel):
    """在 dur 秒後以 rel 秒時間常數止音。"""
    i = int(dur * SR)
    if i < len(x): x[i:] *= np.exp(-np.arange(len(x) - i) / (rel * SR))
    f = min(len(x), 480); x[-f:] *= np.linspace(1, 0, f)
    return x

def _env(n, dur, a, r, swell=0.0, r0=None):
    t = np.arange(n) / SR
    e = 1 - np.exp(-t / max(a / 2.5, 1e-4))
    if swell: e *= 1 - swell + swell * np.sin(np.pi * np.clip(t / max(dur, .05), 0, 1)) ** .8
    k = np.clip((t - dur) / r, 0, 1); e *= .5 + .5 * np.cos(np.pi * k)
    return e

# ---------- 擊弦、撥弦、敲擊 ----------
def _string(m, dur, vel, r, *, B, cut, pos, t0, tk, det, strings, mix, noise, natk, rel, inst_t):
    f0 = mtof(m); K = int(min(48, 15000 / f0)); k = np.arange(1, K + 1)
    n = int((min(dur, inst_t) + 5 * rel + .05) * SR) if dur < inst_t else int(inst_t * SR)
    fk = k * f0 * np.sqrt((1 + B * k * k) / (1 + B))
    c = cut * (.55 + .9 * vel)
    amp = np.abs(np.sin(np.pi * k * pos)) / k ** .9 * np.exp(-fk / c) + 1e-5
    dec = t0 * (261 / f0) ** .55 / (1 + tk * (fk / 1000) ** 1.15)
    F, A, D1, D2, PH = [], [], [], [], []
    for s in range(strings):
        dd = 0 if strings == 1 else np.linspace(-det, det, strings)[s]
        F.append(fk * 2 ** (dd / 1200)); A.append(amp / strings * r.uniform(.85, 1.15, K))
        D1.append(dec * .3); D2.append(dec); PH.append(r.uniform(-np.pi, np.pi, K))
    y = modal(n, *(np.concatenate(v) for v in (F, A, D1, D2)), mix, np.concatenate(PH))
    if natk: y *= 1 - np.exp(-np.arange(n) / (natk * SR))
    if noise:
        nn = min(n, int(.07 * SR)); z = r.standard_normal(nn) * np.exp(-np.arange(nn) / (.011 * SR))
        z = bp(z, 110, min(2600, 700 + 2500 * vel), 1); y[:nn] += z / (np.abs(z).max() + 1e-9) * noise * np.abs(y[:4800]).max()
    return _rel(y, dur, rel)

def piano(m, dur, vel, r):   # 舊直立琴：三弦微走音，近距離琴槌
    return _string(m, dur, vel, r, B=3.5e-4 * 2 ** ((m - 60) / 14), cut=1700, pos=.12, t0=7, tk=1.6, det=2.2, strings=3, mix=.38, noise=.16, natk=.0012, rel=.12, inst_t=5.5)
def felt(m, dur, vel, r):    # 毛氈鋼琴
    return _string(m, dur, vel, r, B=3e-4, cut=620, pos=.14, t0=6, tk=2.4, det=1.0, strings=2, mix=.4, noise=.22, natk=.004, rel=.16, inst_t=5)
def pluck(m, dur, vel, r):   # 指腹撥尼龍弦
    y = _string(m, dur, vel, r, B=4e-5, cut=2300, pos=.21, t0=3.6, tk=2.2, det=0, strings=1, mix=.55, noise=.12, natk=.0008, rel=.07, inst_t=3.6)
    return y + .5 * bp(y, 95, 240, 1)
def short(m, dur, vel, r):   # 輕短撥弦（指甲、近琴橋）
    return _string(m, min(dur, .22), vel, r, B=6e-5, cut=3400, pos=.11, t0=1.5, tk=1.7, det=0, strings=1, mix=.35, noise=.10, natk=.0004, rel=.06, inst_t=1.2)
def bpizz(m, dur, vel, r):   # 低音提琴撥奏：保留 200–1200 Hz 諧波給手機
    y = _string(m, dur, vel, r, B=6e-5, cut=1050, pos=.27, t0=2.1, tk=2.5, det=0, strings=1, mix=.5, noise=.20, natk=.003, rel=.09, inst_t=2.8)
    y = y / np.abs(y).max(); z = hp(np.tanh(2.2 * y + .3) - np.tanh(.3), 230, 2)
    return _rel(y * .6 + z * 1.0, dur, .09)
def qin(m, dur, vel, r, slide=-1.0):   # 古琴散／按音：走手音滑入
    f0 = mtof(m); K = int(min(40, 9000 / f0)); k = np.arange(1, K + 1); n = int(min(dur + .7, 6) * SR); t = np.arange(n) / SR
    fk = k * f0; amp = np.abs(np.sin(np.pi * k * .13)) / k * np.exp(-fk / (1500 * (.6 + .7 * vel))) + 1e-6
    ratio = 2 ** (((slide * np.exp(-t / .07)) + .10 * np.sin(2 * np.pi * 4.6 * t) * np.clip((t - .5) / .6, 0, 1) * np.exp(-t / 1.6)) / 12)
    return _rel(modal_glide(n, fk, amp, 4.5 * (150 / f0) ** .4 / (1 + 1.6 * (fk / 1000)), ratio, r.uniform(-.2, .2, K)), dur, .18)
def qinharm(m, dur, vel, r):  # 古琴泛音
    f0 = mtof(m); f = f0 * np.array([1, 2, 3, 4.0]); n = int(4 * SR)
    return _rel(modal(n, f, np.array([1, .28, .09, .03]) * (.6 + .4 * vel), np.array([.9, .5, .3, .2]), np.array([3.4, 2, 1.1, .6]), .5, np.zeros(4)), max(dur, 1.5), .3)
def ep(m, dur, vel, r):      # 舊電鋼琴：音叉＋拾音偶次諧波
    f0 = mtof(m); n = int(min(dur + .6, 5) * SR); t = np.arange(n) / SR; dt = r.uniform(-3, 3)
    p = 2 * np.pi * f0 * 2 ** (dt / 1200) * t
    I = (.5 + 1.5 * vel) * np.exp(-t / (.45 * (261 / f0) ** .3)) + .18
    y = np.sin(p + I * np.sin(p)) * np.exp(-t / (1.5 * (261 / f0) ** .45))
    y += .09 * vel * np.sin(2 * np.pi * min(f0 * 6.27, 9000) * t) * np.exp(-t / .05)
    return _rel(y * (1 - np.exp(-t / .0012)) * (1 + .06 * np.sin(2 * np.pi * 4.1 * t)), dur, .11)

def _bars(m, vel, r, ratios, amps, dec, n, noise, nf=(400, 3000)):
    f = mtof(m) * np.array(ratios); a = np.array(amps) * np.exp(-f / (4500 * (.5 + vel))); ok = f < 17000
    d = np.array(dec); y = modal(int(n * SR), f[ok], a[ok], d[ok] * .5, d[ok], .6, np.zeros(ok.sum()))
    if noise:
        k = int(.05 * SR); z = bp(r.standard_normal(k) * np.exp(-np.arange(k) / (.006 * SR)), *nf, 1); y[:k] += z / np.abs(z).max() * noise * np.abs(y[:2400]).max()
    f = 480; y[-f:] *= np.linspace(1, 0, f); return y
def marimba(m, dur, vel, r): return _bars(m, vel, r, [1, 3.98, 9.2], [1, .3, .09], [.9 * (261 / mtof(m)) ** .5, .22, .08], 1.4, .18)
def box(m, dur, vel, r):     # 木箱：有音高的鈍響，不像腳步
    return _bars(m, vel, r, [1, 1.52, 2.31, 3.4, 4.7], [1, .8, .7, .4, .22], [.24, .17, .11, .07, .05], .6, .5, (180, 1500))
def stone(m, dur, vel, r):   # 石磬
    return _bars(m, vel, r, [1, 1.504, 2.0, 2.53, 3.61], [1, .35, .5, .2, .1], [2.6, 1.7, 1.5, .8, .5], 3.6, .1, (900, 5000))
def glock(m, dur, vel, r): return _bars(m, vel * .7, r, [1, 2.756, 5.404], [1, .25, .06], [2.2, .9, .3], 2.8, .05, (2000, 7000))
def tick(m, dur, vel, r):    # 舊機械節拍：棘輪齒，帶音高
    return _bars(m, vel, r, [1, 2.09, 3.37, 5.6], [1, .6, .4, .2], [.10, .07, .05, .03], .3, .6, (900, 5200))
def arm(m, dur, vel, r):     # 機械臂：金屬桿模態＋主角琴鍵的起音
    y = _bars(m, vel, r, [1, 2.0, 2.92, 4.16, 5.43], [1, .5, .34, .18, .1], [.62, .4, .2, .15, .1], 1.1, 0)
    p = piano(m, .16, vel, r); k = min(len(p), len(y)); y = y / np.abs(y).max() * .75; y[:k] += p[:k] / np.abs(p).max()
    return y
def mute(m, dur, vel, r):    # 悶弦低音鼓點：柔軟、無槍聲感
    f0 = mtof(m); n = int(.7 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (f0 * t + f0 * .5 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .16) + .30 * np.sin(4 * np.pi * f0 * t) * np.exp(-t / .1) + .22 * np.sin(6 * np.pi * f0 * t) * np.exp(-t / .07)
    z = bp(r.standard_normal(n) * np.exp(-t / .012), 150, 900, 1); return _rel(y * (1 - np.exp(-t / .003)) + z / np.abs(z).max() * .18, .6, .03)

# ---------- 持續音 ----------
def _sus(m, dur, vel, r, spec, *, a, rel, vib=(5.2, .0), players=1, det=0, noise=0, nband=(1500, 5000), swell=.25, drift=2.0, scoop=0):
    f0 = mtof(m); n = int((dur + rel + .02) * SR); t = np.arange(n) / SR; K = int(max(3, min(36, 11000 / f0))); fk = f0 * np.arange(1, K + 1)
    out = np.zeros(n)
    for p in range(players):
        rate = vib[0] * r.uniform(.92, 1.08); dep = vib[1] * r.uniform(.8, 1.15) * np.clip((t - .25) / .5, 0, 1)
        slow = np.interp(t, np.linspace(0, t[-1], 6), r.uniform(-drift, drift, 6))
        cents = (det * (p - (players - 1) / 2) / max(1, (players - 1) / 2) if players > 1 else 0) + slow + dep * np.sin(2 * np.pi * rate * t + r.uniform(0, 6)) + scoop * np.exp(-t / .05)
        ph = 2 * np.pi * np.cumsum(f0 * 2 ** (cents / 1200)) / SR
        e = _env(n, dur, a * r.uniform(.85, 1.2), rel, swell); d, b = spec(np.arange(1, K + 1), fk, vel)
        out += harm(ph, e, d, b, r.uniform(0, 2 * np.pi, K) if players > 1 else np.zeros(K))
    out /= players ** .5
    if noise:
        z = bp(r.standard_normal(n), *nband, 1) * _env(n, dur, a, rel, swell); out += z / (z.std() + 1e-9) * out.std() * noise
    return out
def _bump(f, c, q, g): return g / (1 + ((f / c - c / f) * q) ** 2)
def _bodyV(f): return .35 + _bump(f, 290, 4, .8) + _bump(f, 470, 5, .9) + _bump(f, 1150, 2.2, .5) + _bump(f, 2600, 1.6, .7)
def _bodyC(f): return .35 + _bump(f, 110, 4, .8) + _bump(f, 215, 4, 1.) + _bump(f, 420, 3, .7) + _bump(f, 1300, 1.8, .55)
def s_vln(k, f, v): b = _bodyV(f) / k; return b * np.exp(-f / 1300), b * np.exp(-f / (2200 + 2600 * v))
def s_vc(k, f, v): b = _bodyC(f) / k ** .9; return b * np.exp(-f / 700), b * np.exp(-f / (1100 + 1500 * v))
def s_cl(k, f, v): o = np.where(k % 2 == 1, 1., .05 + .02 * k) / k ** 1.05; return o * np.exp(-f / 1100), o * np.exp(-f / (1900 + 1500 * v))
def s_bcl(k, f, v): o = np.where(k % 2 == 1, 1., .16) / k ** .8; return o * np.exp(-f / 600), o * np.exp(-f / (1000 + 900 * v))
def s_horn(k, f, v): o = 1 / (1 + ((k - 2) / 2.2) ** 2); return o * np.exp(-f / 420), o * np.exp(-f / (800 + 900 * v))
def s_reed(k, f, v): o = 1 / k ** .7; return o * np.exp(-f / 1000), o * np.exp(-f / (1700 + 900 * v))
def s_flag(k, f, v): o = np.array([1, .16, .06] + [0.004] * 60)[:len(k)]; return o, o * 1.05
def violin(m, d, v, r): return _sus(m, d, v, r, s_vln, a=.13, rel=.22, vib=(5.4, 9), noise=.035, scoop=-8)
def vlns(m, d, v, r): return _sus(m, d, v, r, s_vln, a=.32, rel=.45, vib=(5.1, 7), players=5, det=6, noise=.03)
def viola(m, d, v, r): return _sus(m, d, v, r, s_vln, a=.22, rel=.35, vib=(4.9, 7), players=2, det=4, noise=.03)
def cello(m, d, v, r): return _sus(m, d, v, r, s_vc, a=.16, rel=.3, vib=(4.8, 8), noise=.03, nband=(700, 3000), scoop=-6)
def celli(m, d, v, r): return _sus(m, d, v, r, s_vc, a=.35, rel=.5, vib=(4.7, 6), players=4, det=5, noise=.025, nband=(700, 3000))
def bass(m, d, v, r): return _sus(m, d, v, r, s_vc, a=.2, rel=.35, vib=(4.2, 4), players=2, det=2, noise=.03, nband=(500, 2000))
def flag(m, d, v, r): return _sus(m, d, v, r, s_flag, a=.28, rel=.5, vib=(4.6, 4), noise=.06, nband=(1500, 6000))
def clarinet(m, d, v, r): return _sus(m, d, v, r, s_cl, a=.055, rel=.11, vib=(4.5, 1.5), swell=.3, scoop=-5)
def bclar(m, d, v, r): return _sus(m, d, v, r, s_bcl, a=.07, rel=.13, vib=(4.2, 1.5), swell=.25)
def horn(m, d, v, r): return _sus(m, d, v, r, s_horn, a=.11, rel=.24, vib=(4.6, 1.5), players=2, det=3, swell=.35)
def sheng(m, d, v, r): return _sus(m, d, v, r, s_reed, a=.16, rel=.2, players=2, det=2.5, swell=.18, drift=1)
def accord(m, d, v, r): return _sus(m, d, v, r, s_reed, a=.12, rel=.16, players=3, det=5, swell=.2, drift=1)
def heavy(m, d, v, r):       # 重型機體：低弓＋液壓般緩慢漸強；柔性飽和補手機可聽泛音
    y = _sus(m, d, v, r, s_vc, a=.13, rel=.38, players=2, det=4, swell=.3, vib=(4, 2)); y /= np.abs(y).max() + 1e-9
    z = np.tanh(2.6 * y + .35) - np.tanh(.35); return y * .55 + hp(z, 190, 2) * .75
def hum(m, d, v, r):         # 遠端機械脈衝墊
    y = _sus(m, d, v, r, s_reed, a=.4, rel=.6, players=2, det=3, swell=.1); n = len(y); return lp(y, 700) * (1 - .3 * np.cos(2 * np.pi * np.arange(n) / SR * 1.2))

INST = {k: v for k, v in globals().items() if k in 'piano felt pluck short bpizz qin qinharm ep marimba box stone glock tick arm mute violin vlns viola cello celli bass flag clarinet bclar horn sheng accord heavy hum'.split()}
SUST = set('violin vlns viola cello celli bass flag clarinet bclar horn sheng accord heavy hum'.split())

@lru_cache(maxsize=4000)
def note(inst, m, dur, vel, seed):
    y = INST[inst](m, dur, vel, rng_of(inst, m, seed)).astype(np.float64)
    w = y if inst in SUST else y[:int((.15 if inst in ('short', 'box', 'tick', 'mute', 'arm') else min(.5, max(.12, dur))) * SR)]
    ref = np.sqrt(np.mean(w ** 2)) + 1e-9
    return (y / ref * .1 * vel ** 1.4).astype(np.float32)

# ---------- 空間 ----------
@lru_cache(maxsize=16)
def ir(kind):
    """合成脈衝響應：早期反射＋分頻衰減的去相關噪聲。"""
    rt, pre, bright, n_er = dict(near=(.28, .002, 6500, 5), room=(.8, .007, 6000, 8), hall=(2.3, .022, 5200, 10), plant=(3.0, .035, 3800, 12), wall=(1.3, .015, 1500, 6))[kind]
    n = int((rt * 1.15 + pre) * SR); r = rng_of('ir', kind); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for ch in range(2):
        z = r.standard_normal(n)
        lo, mi, hi = lp(z, 350), bp(z, 350, 2200), hp(z, 2200)
        y = lo * np.exp(-6.91 * t / (rt * 1.05)) * .8 + mi * np.exp(-6.91 * t / rt) + hi * np.exp(-6.91 * t / (rt * .5)) * .7
        y = lp(y, bright, 1); y = hp(y, 130, 1); y *= 1 - np.exp(-t / (.01 + rt * .012)); y = np.roll(y, int(pre * SR)); y[:int(pre * SR)] = 0
        y /= np.sqrt((y ** 2).sum())
        for _ in range(n_er): i = int(r.uniform(.003, .03 + rt * .02) * SR); y[min(i, n - 1)] += r.choice([-1, 1]) * r.uniform(.05, .16)
        out[:, ch] = y * np.clip((n - np.arange(n)) / (.15 * n), 0, 1)
    return out
