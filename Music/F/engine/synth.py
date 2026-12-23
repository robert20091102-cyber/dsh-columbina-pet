"""音色庫。全部由數學式合成，不讀取任何取樣檔。
基底取自同一委託 B 組的 Music/B/engine/synth.py（音色一致才能疊），F／K 組自加的音色在檔尾「F／K 增補」。
持續音 (弓弦、管樂) 吃「頻率曲線 f(t) + 力度曲線 a(t)」，所以滑音、換弓、換氣、顫音都在曲線裡。
敲擊與撥奏用模態加法合成 (每個泛音自己的衰減)。
"""
import numpy as np
from functools import lru_cache
from scipy.signal import lfilter, butter, sosfilt

SR = 48000
TAU = 2 * np.pi


def mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


def smooth(x, ms):
    """兩次移動平均，近似高斯平滑。"""
    k = max(1, int(SR * ms / 1000))
    if k < 2 or len(x) < 3 * k:
        return x
    for _ in range(2):
        c = np.cumsum(np.concatenate([np.full(k, x[0]), x, np.full(k, x[-1])]))
        x = ((c[k:] - c[:-k]) / k)[k // 2:k // 2 + len(x)]
    return x


def slownoise(n, hz, rng):
    """緩慢隨機漂移，約 ±1。"""
    m = max(4, int(n / SR * hz) + 4)
    return np.interp(np.linspace(0, m - 1, n), np.arange(m), rng.standard_normal(m))


def lp(x, fc, order=1):
    sos = butter(order, min(fc, SR * .45), fs=SR, output='sos')
    return sosfilt(sos, x, axis=0)


def bp(x, lo, hi, order=1):
    sos = butter(order, [lo, min(hi, SR * .45)], 'band', fs=SR, output='sos')
    return sosfilt(sos, x, axis=0)


_NODES = ((.45, .60), (.78, .24), (.92, .10), (.975, .045))


def saw(th, f, fc):
    """帶限鋸齒：頻譜約 1/k，再乘 exp(-k f/fc)。fc 可隨時間變。"""
    b = np.exp(-f / np.minimum(fc, 6000.))
    s, c = np.sin(th), np.cos(th)
    y = 0
    for r, w in _NODES:
        q = r * b
        y = y + w * b * s / (1 - 2 * q * c + q * q)
    return y


def odd(th, f, fc):
    return .5 * (saw(th, f, fc) - saw(th + np.pi, f, fc))


def _phase(f, rng):
    return TAU * np.cumsum(f) / SR + rng.uniform(0, TAU)


# ---------- 持續音：render(f, a, rng, **p) -> (n,2) ----------

def _pan2(y, pan):
    p = (pan + 1) * np.pi / 4
    return np.stack([y * np.cos(p), y * np.sin(p)], 1) * 1.414


def bow(f, a, rng, fc=2200, noise=.05, players=1, spread=.4, detune=5, grit=0., trem=0.):
    """弓弦。弓壓 (a) 同時決定音量與亮度；弓毛噪音被弦的黏滑週期調制。"""
    n = len(f)
    out = np.zeros((n, 2))
    da = np.maximum(np.gradient(smooth(a, 15)) * SR, 0)
    for i in range(players):
        ff = f * 2 ** ((slownoise(n, 4, rng) * 3 + (rng.normal(0, detune) if players > 1 else 0)) / 1200)
        aa = a * (1 + .07 * slownoise(n, 7, rng))
        if trem:
            aa = aa * (.62 + .38 * np.sin(TAU * trem * np.arange(n) / SR + rng.uniform(0, 6) + slownoise(n, 3, rng)))
        th = _phase(ff, rng)
        y = saw(th, ff, 250 + fc * np.clip(aa, 0, 1.4) ** .8)
        nz = bp(rng.standard_normal(n), 900, 7000)
        y = y + nz * (noise * (.35 + .65 * (np.sin(th) > .6)) + np.minimum(da * .012, .25))
        if grit:
            y = (1 - grit) * y + grit * np.tanh(5 * y + 1.5 * np.sin(th * .5))
        pan = 0 if players == 1 else spread * (2 * i / (players - 1) - 1)
        out += _pan2(y * aa, pan)
    return out / players ** .6 * .5


def flag(f, a, rng, players=2, spread=.5, air=.05):
    """弦樂泛音：近乎正弦，帶弓毛空氣聲。"""
    n = len(f)
    out = np.zeros((n, 2))
    for i in range(players):
        ff = f * 2 ** ((slownoise(n, 5, rng) * 4 + rng.normal(0, 4)) / 1200)
        th = _phase(ff, rng)
        y = np.sin(th) + .16 * np.sin(2 * th) + .07 * np.sin(3 * th)
        nb = lp(rng.standard_normal(n), 90) * 6
        y = y * (1 + .12 * slownoise(n, 9, rng)) + air * (nb * np.sin(th) * 2 + bp(rng.standard_normal(n), 2500, 8000))
        out += _pan2(y * a, 0 if players == 1 else spread * (2 * i / (players - 1) - 1))
    return out / players ** .6 * .5


def xiao(f, a, rng, breath=.12, edge=.5):
    """簫：基音為主，氣聲跟著音高走，起音有吐氣。"""
    n = len(f)
    trem = 1 + .10 * np.sin(TAU * 4.7 * np.arange(n) / SR + rng.uniform(0, 6)) * np.clip(smooth(a, 250), 0, 1)
    th = _phase(f * 2 ** (slownoise(n, 3, rng) * 4 / 1200), rng)
    e = edge * np.clip(a, 0, 1.3)
    y = np.sin(th) + .42 * e * np.sin(2 * th + .4) + .30 * e * np.sin(3 * th + 1) + .10 * e * e * np.sin(4 * th) + .05 * e * np.sin(5 * th)
    da = np.maximum(np.gradient(smooth(a, 12)) * SR, 0)
    nb = lp(rng.standard_normal(n), 120) * 5
    air = nb * np.sin(th) * 1.3 + .55 * bp(rng.standard_normal(n), 1200, 5200) + .4 * nb * np.sin(2 * th)
    y = y * a * trem + air * (breath * np.sqrt(np.clip(a, 0, 2)) * .8 + np.minimum(da * .012, .22))
    return np.stack([y, y], 1) * .42


def reed(f, a, rng, fc=1500, width=.35, beat=1.6):
    """笙：兩片簧輕微拍頻，氣柱推動時亮度上升。"""
    n = len(f)
    out = np.zeros((n, 2))
    for i in (-1, 1):
        ff = f + i * beat / 2 * (1 + .3 * slownoise(n, .7, rng))
        th = _phase(ff, rng)
        y = .6 * saw(th, ff, 300 + fc * np.clip(a, 0, 1.3)) + .4 * odd(th, ff, 300 + fc * .7 * a)
        y = y + .035 * bp(rng.standard_normal(n), 700, 4500)
        out += _pan2(y * a, i * width)
    return out * .33


def bcl(f, a, rng, fc=650, breath=.05):
    """低音單簧管：奇次諧波為主，吹重了才出現偶次。"""
    n = len(f)
    th = _phase(f * 2 ** (slownoise(n, 3, rng) * 3 / 1200), rng)
    A = np.clip(a, 0, 1.3)
    y = odd(th, f, 160 + fc * A) + .22 * A * saw(th, f, 200 + fc * A)
    da = np.maximum(np.gradient(smooth(a, 12)) * SR, 0)
    y = y * a + bp(rng.standard_normal(n), 400, 3500) * (breath * a + np.minimum(da * .008, .12))
    return np.stack([y, y], 1) * .5


def brass(f, a, rng, fc=1500, players=1, spread=.3, growl=0., mute=0.):
    """銅管：力度越大泛音越往上推。"""
    n = len(f)
    out = np.zeros((n, 2))
    for i in range(players):
        ff = f * 2 ** ((slownoise(n, 5, rng) * 4 + (rng.normal(0, 5) if players > 1 else 0)) / 1200)
        th = _phase(ff, rng)
        A = np.clip(a * (1 + .05 * slownoise(n, 8, rng)), 0, 1.4)
        y = saw(th, ff, 140 + fc * A ** 1.7)
        if growl:
            y = y * (1 + growl * np.sin(th * .5 + 2 * slownoise(n, 12, rng)))
        if mute:
            y = (1 - mute) * y + mute * bp(y, 900, 2600) * 2.2
        y = y + .03 * bp(rng.standard_normal(n), 300, 3000)
        out += _pan2(y * A, 0 if players == 1 else spread * (2 * i / (players - 1) - 1))
    return out / players ** .6 * .5


def glass(f, a, rng, hair=.05, width=.4):
    """摩擦玻璃：慢起、邊緣顫動、極少泛音。"""
    n = len(f)
    out = np.zeros((n, 2))
    for i in (-1, 1):
        th = _phase(f * 2 ** ((slownoise(n, 2, rng) * 3 + i * 2.5) / 1200), rng)
        flut = 1 + .16 * np.sin(TAU * (5.3 + i * .4) * np.arange(n) / SR + slownoise(n, 2, rng) * 2)
        y = np.sin(th) + .20 * np.sin(2.003 * th) + .10 * np.sin(3.01 * th) + .05 * np.sin(4.98 * th) * np.clip(a, 0, 1)
        nb = lp(rng.standard_normal(n), 200) * 4
        y = y * flut + hair * (nb * np.sin(2 * th) * 1.5 + bp(rng.standard_normal(n), 3000, 9000))
        out += _pan2(y * a, i * width)
    return out * .30


def bass(f, a, rng, fc=500, sub=.7, wob=0., grit=0.):
    """合成低音。"""
    n = len(f)
    th = _phase(f, rng)
    c = 90 + fc * np.clip(a, 0, 1.3)
    if wob:
        c = c * (1 + wob * slownoise(n, 1.5, rng).clip(-1, 1))
    y = sub * np.sin(th) + (1 - sub) * 1.6 * saw(th * 1.0, f, c) + .25 * (1 - sub) * saw(th * 1.003 + 1, f, c)
    if grit:
        y = (1 - grit) * y + grit * np.tanh(4 * y)
    y = y * a
    return np.stack([y, y], 1) * .5


SUSTAIN = dict(bow=bow, flag=flag, xiao=xiao, reed=reed, bcl=bcl, brass=brass, glass=glass, bass=bass)

# ---------- 撥奏與敲擊：render(freq, dur_s, vel, rng, **p) -> (n,) ----------

MODES = {  # 比例, 振幅, T60 倍率
    'stone': ((1, 1.506, 2.31, 3.08, 4.17, 5.6), (1, .5, .42, .22, .16, .08), (1, .75, .5, .35, .22, .15)),
    'bamboo': ((1, 2.62, 4.9, 7.3), (1, .55, .25, .12), (1, .6, .35, .25)),
    'wood': ((1, 2.57, 4.2, 6.1, 8.8), (1, .45, .3, .15, .1), (1, .55, .4, .3, .2)),
    'pipe': ((1, 2.756, 5.404, 8.933), (1, .5, .28, .12), (1, .55, .3, .18)),
    'copper': ((1, 2.0, 2.756, 4.07, 5.404, 6.8), (1, .35, .30, .12, .10, .04), (1, .8, .6, .4, .3, .2)),
    'bell': ((.5, 1, 1.19, 1.5, 2, 2.52, 3.01, 4.1, 5.3), (.45, 1, .35, .3, .55, .22, .2, .12, .07), (1.3, 1, .8, .7, .6, .45, .35, .25, .2)),
    'plate': ((1, 1.47, 2.09, 2.56, 3.39, 4.08, 5.25, 6.63), (1, .7, .6, .5, .4, .3, .22, .15), (1, .85, .75, .6, .5, .4, .3, .25)),
    'lamella': ((1, 2.0, 3.01, 6.27, 9.1), (1, .12, .20, .16, .05), (1, .7, .5, .25, .12)),
    'nut': ((1, 1.83, 2.94, 4.6, 6.2), (1, .6, .45, .25, .12), (1, .7, .5, .35, .2)),
    'skin': ((1, 1.59, 2.14, 2.65, 3.16), (1, .5, .3, .18, .1), (1, .5, .35, .25, .2)),
}


def _partials(f, n, ratios, amps, t60, rng, gl=None, strike=0.):
    """gl: 相對頻率曲線 (長度 n) 或 None。"""
    y = np.zeros(n)
    t = np.arange(n) / SR
    ph = TAU * f * (np.cumsum(gl) / SR if gl is not None else t)
    for r, am, d in zip(ratios, amps, t60):
        if f * r > 19000 or am < 1e-4:
            continue
        m = min(n, int(d * 1.15 * SR) + 64)
        y[:m] += am * np.sin(r * ph[:m] + rng.uniform(-.5, .5)) * np.exp(-6.908 * t[:m] / d)
    k = min(n, int(.0012 * SR))
    y[:k] *= np.linspace(0, 1, k) ** .5
    return y


def _choke(y, dur, rel):
    n = int(dur * SR)
    if n < len(y):
        m = int(rel * SR)
        y = y[:n + m].copy()
        tail = np.linspace(1, 0, len(y) - n) ** 2
        y[n:] *= tail
    return y


def _norm(y, vel):
    return y / (np.max(np.abs(y)) + 1e-9) * vel ** 1.4 * .8


def _glide(n, slide, bend):
    """slide=(半音, 秒) 起始滑入；bend=[(秒, 半音)...]。"""
    if slide is None and bend is None:
        return None
    t = np.arange(n) / SR
    s = np.zeros(n)
    if slide:
        x = np.clip(t / slide[1], 0, 1)
        s += slide[0] * (1 - x * x * (3 - 2 * x))
    if bend:
        s += np.interp(t, [b[0] for b in bend], [b[1] for b in bend])
    return 2 ** (smooth(s, 12) / 12)


def pluck(f, dur, vel, rng, t60=2.5, bright=.6, pos=.17, inh=1e-4, damp=.35, choke=None, body=.25,
          slide=None, bend=None, harm=0, nail=.12, beat=0.):
    """撥弦。harm=2/3/4 只留該次泛音列 (古琴泛音)。damp 越大高泛音死得越快。"""
    d0 = t60 * (220 / f) ** .35
    n = int(min(d0 * 1.1, 9) * SR)
    k = np.arange(1, max(2, min(48, int(15000 / f))) + 1)
    if harm:
        k = k[k % harm == 0]
    r = k * np.sqrt(1 + inh * k * k)
    b = bright * (.55 + .45 * vel)
    am = np.abs(np.sin(np.pi * k * pos)) / k * np.exp(-k * f * (1 - b) / 1800)
    if harm:
        am = 1 / k * np.exp(-k * f * (1 - b) / 1500)
    d = d0 / (1 + damp * (k - 1) * (f / 220) ** .3)
    y = _partials(f, n, r, am, d, rng, _glide(n, slide, bend))
    if beat:
        y += .6 * _partials(f * 2 ** (beat / 1200), n, r, am, d * .9, rng, _glide(n, slide, bend))
    m = int(.03 * SR)
    pk = np.max(np.abs(y)) + 1e-9
    y[:m] += pk * nail * bp(rng.standard_normal(m), 1200, 6000) * np.exp(-np.arange(m) / SR / .005)
    if body:
        m = min(n, int(.12 * SR))
        t = np.arange(m) / SR
        y[:m] += pk * body * np.sin(TAU * 118 * t) * np.exp(-t / .03) * (1 - np.exp(-t / .002))
    if choke:
        y = _choke(y, choke, .05)
    return _norm(y, vel)


def modal(f, dur, vel, rng, mode='pipe', t60=2., click=.1, clickf=3000, choke=None, slide=None, bend=None, soft=0., bright=1.):
    ra, am, de = MODES[mode]
    ra, am, de = map(np.array, (ra, am, de))
    ra = ra * (1 + rng.normal(0, .0015, len(ra)))
    am = am * np.exp(-(ra - ra[0]) * (.5 * (1 - vel) + (1 - bright)))
    n = int(min(max(de) * t60 * 1.15, 10) * SR) + 200
    y = _partials(f, n, ra, am, de * t60, rng, _glide(n, slide, bend))
    y += .35 * _partials(f * (1 + .7 / f), n, ra, am, de * t60 * .9, rng, None if slide or bend else None) if not (slide or bend) else 0
    pk = np.max(np.abs(y)) + 1e-9
    if click:
        m = min(n, int(.04 * SR))
        y[:m] += pk * click * bp(rng.standard_normal(m), clickf * .5, clickf * 1.8) * np.exp(-np.arange(m) / SR / .004)
    if soft:
        m = int(soft * SR)
        y[:m] *= np.sin(np.linspace(0, np.pi / 2, m)) ** 2
    if choke:
        y = _choke(y, choke, .04)
    return _norm(y, vel)


def piano(f, dur, vel, rng, t60=6., hard=.6, rel=.07, ped=0.):
    """鋼琴：微非諧、三弦拍頻、兩段衰減、槌擊聲；dur 後制音。"""
    d0 = t60 * (220 / f) ** .5
    n = int(min(d0 * 1.1, dur + ped + .5) * SR)
    k = np.arange(1, max(3, min(44, int(14000 / f))) + 1)
    B = 2.2e-4 * (f / 260) ** 1.2
    r = k * np.sqrt(1 + B * k * k)
    am = k ** -.75 * np.exp(-k * f / (700 + 3400 * hard * vel)) * (1 - .8 * np.abs(np.cos(np.pi * k * .125)) ** 12)
    d = d0 / (1 + .18 * (k - 1))
    y = np.zeros(n)
    for c, w in ((-.7, .5), (.1, .6), (.8, .45)):
        y += w * _partials(f * 2 ** (c / 1200), n, r, am, d * .45, rng)
    y += .35 * _partials(f, n, r, am, d, rng)
    pk = np.max(np.abs(y))
    m = int(.06 * SR)
    t = np.arange(m) / SR
    y[:m] += pk * (.12 * lp(rng.standard_normal(m), 900) * 3 + .15 * np.sin(TAU * 95 * t)) * np.exp(-t / .012)
    return _norm(_choke(y, dur + ped, rel), vel)


def drum(f, dur, vel, rng, drop=1.8, t60=.7, thud=.25, tone=0., tf=180):
    """低鼓：音高下墜的膜，加一點落點質感。"""
    n = int(t60 * 1.2 * SR)
    t = np.arange(n) / SR
    fr = f * (1 + (drop - 1) * np.exp(-t / .028))
    y = np.sin(TAU * np.cumsum(fr) / SR) * np.exp(-6.9 * t / t60) * (1 - np.exp(-t / .0015))
    y += thud * lp(rng.standard_normal(n), 700) * 4 * np.exp(-t / .014)
    if tone:
        y += tone * np.sin(TAU * tf * t) * np.exp(-t / .05)
    return _norm(y, vel)


def burst(f, dur, vel, rng, bw=.6, t60=.12, atk=.001, curve=1.):
    """有音高中心的噪音短擊：刷、紙、鏈、氣口。f 為中心頻率。"""
    n = int((t60 * 1.2 + atk) * SR) + 32
    t = np.arange(n) / SR
    y = bp(rng.standard_normal(n), f * 2 ** -bw, f * 2 ** bw)
    env = np.minimum(t / atk, 1) ** curve * np.exp(-6.9 * np.maximum(t - atk, 0) / t60)
    return _norm(y * env, vel)


def drip(f, dur, vel, rng, t60=.22, rise=.35, ring=.35):
    """水滴落進空管：氣泡音上滑，加管壁共鳴。"""
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    fr = f * (1 + rise * (1 - np.exp(-t / .03)))
    y = np.sin(TAU * np.cumsum(fr) / SR) * np.exp(-6.9 * t / t60) * (1 - np.exp(-t / .001))
    y += ring * np.sin(TAU * f * .5 * t) * np.exp(-6.9 * t / 1.0) + ring * .4 * np.sin(TAU * f * 1.378 * t) * np.exp(-6.9 * t / .5)
    return _norm(y, vel)


def scrape(f, dur, vel, rng, rough=17, fc=1.0, atk=.25):
    """金屬拖過地面 / 輪緣擦軌：共鳴噪音，帶卡頓。f 為共鳴中心。"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    st = .5 + .5 * np.sign(np.sin(TAU * rough * t + 3 * slownoise(n, 6, rng)))
    x = x * smooth(.35 + .65 * st, 4)
    y = np.zeros(n)
    for r, w in ((1, 1), (1.47, .6), (2.09, .5), (3.39, .3)):
        y += w * bp(x, f * r * .975 * fc, f * r * 1.025 * fc) * 5
    e = np.minimum(t / (atk * dur), 1) * np.minimum((dur - t) / (.35 * dur), 1)
    return _norm(y * e ** 1.3, vel)


def rise(f, dur, vel, rng, bw=.8):
    """吸氣：噪音逐漸聚攏，在結束瞬間收掉。落點放在尾端 (見 score.rev)。"""
    n = int(dur * SR)
    x = np.linspace(0, 1, n)
    y = bp(rng.standard_normal(n), f * 2 ** -bw, f * 2 ** bw)
    e = x ** 2.6
    m = int(.012 * SR)
    e[-m:] *= np.linspace(1, 0, m)
    return _norm(y * e, vel)


STRUCK = dict(pluck=pluck, modal=modal, piano=piano, drum=drum, burst=burst, drip=drip, scrape=scrape, rise=rise)


# ==================== F／K 增補 ====================

def tube(f, a, rng, parts=(1, 2, 3, 4, 6), tilt=.8, width=.5, air=.03, drift=2.5):
    """乾管泛音柱：各泛音各自慢慢明滅，左右明滅不同步，中央留空。"""
    n = len(f)
    out = np.zeros((n, 2))
    base = TAU * np.cumsum(f) / SR
    for h in parts:
        th = h * base * 1.0 + rng.uniform(0, TAU) + slownoise(n, .6, rng) * .02 * drift * h
        m = 1 + .45 * np.clip(slownoise(n, .35, rng), -1.6, 1.6)
        out += _pan2(np.sin(th) * h ** -tilt * m * a, width * rng.uniform(-1, 1))
    nb = lp(rng.standard_normal(n), 60) * 7
    return (out + _pan2(air * nb * np.sin(base * 2) * a, 0)) * .4


def airband(f, a, rng, bw=35, width=.9, h2=.25):
    """有音高的風：窄噪音帶以載波搬到 f，左右各自獨立（單聲道相加不抵銷）。"""
    n = len(f)
    th = _phase(f, rng)
    out = np.zeros((n, 2))
    com = [lp(rng.standard_normal(n), bw, 2) for _ in range(2)]
    for c in (0, 1):
        i, q = (width * lp(rng.standard_normal(n), bw, 2) + (1 - width) * com[j] for j in range(2))
        out[:, c] = (i * np.sin(th) + q * np.cos(th) + h2 * i * np.sin(2 * th)) * a
    return out * (.35 * np.sqrt(SR / 2 / bw) * .5)


def ribbon(f, a, rng, lo=300, hi=2600, period=8., inv=False, width=.6, q=.35):
    """帶狀合成器：鋸齒經過緩慢來回的帶通；inv=True 走互逆的濾波軌跡。中心頻率由泛音加權實現，無相位突跳。"""
    n = len(f)
    t = np.arange(n) / SR
    x = .5 + .5 * np.sin(TAU * t / period)
    if inv:
        x = 1 - x
    cen = np.log2(lo) + (np.log2(hi) - np.log2(lo)) * x
    ph = _phase(f, rng)
    fm = float(np.median(f))
    out = np.zeros((n, 2))
    for h in range(1, max(2, min(28, int(9000 / fm)))):
        g = np.exp(-.5 * ((np.log2(h * fm) - cen) / q) ** 2 / 1.0) + (.25 if h == 1 else 0)
        out += _pan2(np.sin(h * ph + h * h) * g / h ** .55, width * (-1) ** h * .6)
    return out * a[:, None] * .4


def metal(f, a, rng, warp=.0, width=.6):
    """緩慢變形的金屬長尾：非諧模態慢慢互相滑開。warp 為比例漂移量。"""
    n = len(f)
    x = np.linspace(0, 1, n)
    out = np.zeros((n, 2))
    for i, (r, g) in enumerate(((1, 1), (1.503, .5), (2.0, .45), (2.76, .22), (3.01, .25), (4.05, .10))):
        k = r * (1 + warp * (.012 * np.sin(np.pi * x) * (-1) ** i if i else 0))
        th = TAU * np.cumsum(f * k) / SR + rng.uniform(0, TAU)
        out += _pan2(np.sin(th) * g * (1 + .3 * slownoise(n, .8, rng)) * a, width * (-1) ** i * (.3 + .12 * i))
    return out * .38


SUSTAIN.update(tube=tube, airband=airband, ribbon=ribbon, metal=metal)


def ep(f, dur, vel, rng, t60=4., bright=.5, rel=.12):
    """電鋼琴：音叉加音棒，力度只改變泛音。"""
    n = int(min(t60 * 1.1, dur + rel + 3.) * SR)
    t = np.arange(n) / SR
    i = (.35 + 1.5 * bright * vel) * np.exp(-t / .5)
    y = np.sin(TAU * f * t + i * np.sin(TAU * f * t)) + .10 * vel * np.sin(TAU * f * 7.02 * t) * np.exp(-t / .09)
    y *= np.exp(-6.9 * t / (t60 * (260 / f) ** .3)) * (1 - np.exp(-t / .002))
    return _norm(_choke(y, dur, rel), vel)


def felt(f, dur, vel, rng, t60=.5, drop=1.35, soft=.006):
    """毛氈槌低鼓：起音軟、幾乎沒有高頻。"""
    n = int(t60 * 1.2 * SR)
    t = np.arange(n) / SR
    y = np.sin(TAU * np.cumsum(f * (1 + (drop - 1) * np.exp(-t / .04))) / SR) + .35 * np.sin(TAU * f * 1.59 * t) * np.exp(-t / .08)
    y = y * np.exp(-6.9 * t / t60) * (1 - np.exp(-t / soft)) + .5 * lp(rng.standard_normal(n), 380, 2) * np.exp(-t / .03) * (1 - np.exp(-t / soft))
    return _norm(y, vel)


STRUCK.update(ep=ep, felt=felt)
