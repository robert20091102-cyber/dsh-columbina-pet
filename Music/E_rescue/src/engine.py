"""離線取樣器、合成器、殘響與匯流排。所有循環以「環狀緩衝」渲染：
音符尾音、殘響、EQ 都對循環長度取模，因此首尾在數學上連續，不靠淡入淡出遮接縫。"""
import json, os, zlib
from functools import lru_cache
import numpy as np, soundfile as sf
from numba import njit
from scipy import fft as sfft

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'samples')
INDEX = json.load(open(os.path.join(BANK, 'index.json')))
USED = set()
REF = 0.05  # 取樣正規化後的參考 RMS（-26 dBFS）


def seed(*a):
    return np.random.default_rng(zlib.crc32(repr(a).encode()))


@lru_cache(None)
def _load(f):
    x, _ = sf.read(os.path.join(BANK, f), always_2d=True, dtype='float64')
    return x


@njit(cache=True, fastmath=True)
def _sinc(x, step, n):
    """16 點 Hann 窗 sinc 內插"""
    out = np.zeros((n, 2)); L = x.shape[0]; H = 8; fc = min(1.0, 1.0 / step)
    for i in range(n):
        p = i * step; k = int(p); fr = p - k
        a = 0.; b = 0.
        for j in range(-H + 1, H + 1):
            q = k + j
            if q < 0 or q >= L: continue
            t = j - fr
            w = .5 + .5 * np.cos(np.pi * t / H) if abs(t) < H else 0.
            s = fc if abs(t) < 1e-9 else np.sin(np.pi * t * fc) / (np.pi * t)
            a += x[q, 0] * s * w; b += x[q, 1] * s * w
        out[i, 0] = a; out[i, 1] = b
    return out


@lru_cache(4096)
def _pitched(f, step):
    x = _load(f)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    return x if abs(step - 1) < 1e-6 else _sinc(x, step, int(len(x) / step))


_sel = {}
for _r in INDEX: _sel.setdefault((_r['inst'], _r['art']), []).append(_r)


def pick(inst, art, midi, vel, rr):
    c = _sel[inst, art]; lays = c[0]['lays']
    want = lays[min(int(vel * len(lays)), len(lays) - 1)]
    def cost(r):
        return abs(r['midi'] - midi) + (0 if r['lay'] == want else 2.5 * abs(lays.index(r['lay']) - lays.index(want)))
    m = min(cost(r) for r in c)
    k = sorted([r for r in c if cost(r) <= m + 1e-6], key=lambda r: r['f'])
    USED.update(r['f'] for r in k)                # 記錄所有候選，精簡音源庫時才不會改變輪替結果
    return k[rr % len(k)]


@njit(cache=True)
def _lp2(x, a):
    y = np.empty_like(x)
    for c in range(x.shape[1]):
        p = 0.; q = 0.
        for i in range(x.shape[0]):
            p += a * (x[i, c] - p); q += a * (p - q); y[i, c] = q
    return y


def soften(x, fc):
    return _lp2(x, 1 - np.exp(-2 * np.pi * fc / SR))


def fade(n, up=True):
    t = np.linspace(0, 1, max(n, 2)); c = .5 - .5 * np.cos(np.pi * t)
    return c if up else c[::-1]


def onepole_lp(x, fc):
    """線性相位外的簡單柔化：頻域二階低通（非因果部分 <1 ms，可忽略）"""
    n = sfft.next_fast_len(len(x) + 512); F = sfft.rfft(x, n, axis=0); f = np.arange(F.shape[0]) * SR / n
    H = 1 / (1 + 1j * f / fc) ** 2
    return sfft.irfft(F * H[:, None], n, axis=0)[:len(x)]


def sample_note(inst, art, midi, dur, vel, rr=0, attack=None, release=None, lp=None, start=0.):
    """回傳 (n,2)。持續音超過取樣長度時以交疊換弓延長。"""
    r = pick(inst, art, midi, vel, rr)
    if inst in ('slit', 'tumba', 'bdrum'):
        step = 2 ** ((midi - r['midi']) / 12) if inst != 'slit' else 1.0
    else:
        step = 2 ** ((midi - r['midi'] - r['cents'] / 100) / 12)
    x = _pitched(r['f'], round(step, 7)) * (REF / r['rms'])
    if start: x = x[int(start * SR):]
    sus = art in ('sus', 'trem')
    at = attack if attack is not None else (.09 if sus else 0.)
    rl = release if release is not None else (.35 if sus else .25)
    n = int((dur + rl) * SR)
    if sus and n > len(x) - int(.3 * SR):          # 換弓：交疊 0.35 s
        ov = int(.35 * SR); y = np.zeros((n + SR, 2)); p = 0; k = 0
        base = x[: len(x) - int(.12 * SR)]
        while p < n:
            s = base if k % 2 == 0 else base[int(.25 * SR):]
            s = s.copy(); s[:ov] *= np.sqrt(fade(ov))[:, None] if k else 1.; s[-ov:] *= np.sqrt(fade(ov, False))[:, None]
            m = min(len(s), len(y) - p); y[p:p + m] += s[:m]; p += len(s) - ov; k += 1
        x = y
    x = x[:n].copy()
    if at: k = min(int(at * SR), len(x)); x[:k] *= fade(k)[:, None]
    k = min(int(rl * SR), len(x)); x[-k:] *= fade(k, False)[:, None]
    g = vel ** 1.5 * 1.6
    if lp: x = onepole_lp(x, lp * (.6 + .8 * vel))
    return x * g


# ---------- 合成聲部 ----------
def ep_note(midi, dur, vel, tail=2.6):
    """電鋼琴：音叉基頻 + 快衰減泛音鈴聲，經不對稱拾音非線性。"""
    n = int((dur + tail) * SR); t = np.arange(n) / SR; f = 440 * 2 ** ((midi - 69) / 12)
    d = 1.1 + 2.6 * 2 ** (-(midi - 45) / 18)
    tine = np.sin(2 * np.pi * f * t) * (.75 * np.exp(-t / d) + .25 * np.exp(-t / (d * .22)))
    x = tine * (.35 + .75 * vel)
    y = 1 / (1 + (1.9 * (x - .32)) ** 2); y = np.diff(y, prepend=y[0]) * SR / (2 * np.pi * f) * .9
    bell = np.sin(2 * np.pi * f * 7.02 * t) * np.exp(-t / .11) * .05 * vel + np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t / (d * .4)) * .05
    knock = seed('ep', midi).standard_normal(n) * np.exp(-t / .004) * .012 * vel
    y = y + bell * np.minimum(t / .002, 1) + knock
    k = int(tail * .8 * SR); y[int(dur * SR):] *= np.exp(-np.arange(n - int(dur * SR)) / SR / .45)
    y[:96] *= fade(96); y[-k // 4:] *= fade(k // 4, False)
    tr = 1 + .10 * np.sin(2 * np.pi * 4.3 * t)
    y = y * vel ** .8 * .16
    return np.stack([y * tr, y * (2 - tr)], 1)


def shaped_noise(n, key, bands, circular=True):
    """頻域造形噪聲；長度 n 直接為週期。bands=[(中心Hz, 八度寬, 增益)]"""
    f = np.fft.rfftfreq(n, 1 / SR); H = np.zeros(len(f))
    for c, w, g in bands:
        H += g * np.exp(-.5 * (np.log2(np.maximum(f, 1) / c) / (w / 2)) ** 2)
    r = seed('nz', *key); ph = r.uniform(0, 2 * np.pi, len(f)); mag = np.sqrt(-np.log(r.uniform(1e-9, 1, len(f))))
    x = np.fft.irfft(H * mag * np.exp(1j * ph), n)
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def periodic_partials(n, freqs, key, wob=.0):
    """各分音頻率貼齊循環整數週期，循環點相位連續。freqs=[(Hz, 增益)]"""
    t = np.arange(n) / n; r = seed('pp', *key); y = np.zeros(n)
    for f, g in freqs:
        k = max(round(f * n / SR), 1); a = r.uniform(0, 2 * np.pi); m = r.integers(1, 4); b = r.uniform(0, 2 * np.pi)
        y += g * (1 + wob * np.sin(2 * np.pi * m * t + b)) * np.sin(2 * np.pi * k * t + a)
    return y


# ---------- 空間 ----------
@lru_cache(None)
def ir(space):
    """自製脈衝響應：頻帶別衰減噪聲 + 少量早期反射。"""
    P = dict(  # 秒數(低/中/高), 前置延遲ms, 早期反射增益, 高頻起點
        chair=((.22, .16, .10), 2, .9, 5000), room=((.55, .45, .25), 6, .7, 5500),
        bunker=((1.3, 1.0, .5), 14, .5, 4800), far=((2.6, 2.0, .8), 34, .15, 3000))[space]
    (tl, tm, th), pre, eg, hf = P
    n = int((tl * 1.25 + .1) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for c in range(2):
        r = seed('ir', space, c); w = r.standard_normal(n); F = np.fft.rfft(w); f = np.fft.rfftfreq(n, 1 / SR)
        lo = 1 / (1 + (f / 300) ** 4); hi = 1 / (1 + (2500 / np.maximum(f, 1)) ** 4); mid = 1 - lo - hi
        roll = 1 / (1 + (f / hf) ** 4) * (1 - 1 / (1 + (f / 110) ** 4))
        for H, T in ((lo, tl), (mid, tm), (hi, th)):
            out[:, c] += np.fft.irfft(F * H * roll, n) * np.exp(-6.91 * t / T)
        p = int(pre * SR / 1000); out[:, c] = np.concatenate([np.zeros(p), out[:n - p, c]])
        out[p:p + 240, c] *= np.linspace(0, 1, 240)
        E = np.sqrt((out[:, c] ** 2).sum()); out[:, c] /= E
        for _ in range(7):
            out[int(r.uniform(.003, .045 if space != 'chair' else .012) * SR), c] += eg * r.uniform(.12, .3) * r.choice([-1, 1])
        k = int(.05 * SR); out[-k:, c] *= fade(k, False)
    return out


def _fold(y, n, circular):
    """線性結果折回循環長度＝環狀卷積"""
    if not circular: return y[:n]
    o = y[:n].copy()
    for s in range(n, len(y), n): k = min(n, len(y) - s); o[:k] += y[s:s + k]
    return o


def apply_ir(x, space, circular):
    h = ir(space); n = len(x); m = sfft.next_fast_len(n + len(h), real=True)
    y = sfft.irfft(sfft.rfft(x, m, axis=0) * sfft.rfft(h, m, axis=0), m, axis=0)
    return _fold(y[:n + len(h)], n, circular)


def eq(x, circular, hp=None, lp=None, bells=(), mid_bells=()):
    """最小相位近似的頻域 EQ。mid_bells 只作用在中間聲道（M），用來讓出中央。"""
    n = sfft.next_fast_len(len(x) + 28096, real=True)
    ms = np.stack([(x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2], 1)
    F = sfft.rfft(ms, n, axis=0); f = np.maximum(np.arange(F.shape[0]) * SR / n, 1e-3)
    H = np.ones(len(f), complex); s = 1j * f
    if hp: H *= (s / hp) ** 2 / ((s / hp) ** 2 + 1.414 * s / hp + 1)
    if lp: H *= 1 / ((s / lp) ** 2 + 1.414 * s / lp + 1)
    def bell(fc, q, db):
        A = 10 ** (db / 40); u = s / fc
        return (u ** 2 + u * A / q + 1) / (u ** 2 + u / (A * q) + 1)
    for b in bells: H *= bell(*b)
    M = H.copy()
    for b in mid_bells: M *= bell(*b)
    F[:, 0] *= M; F[:, 1] *= H
    y = np.roll(sfft.irfft(F, n, axis=0), 4096, axis=0)          # 濾波器微量前振鈴＝負時間，歸位後再折回
    if circular: h = y[:4096]; y = _fold(y[4096:], len(x), True); y[-4096:] += h
    else: y = y[4096:4096 + len(x)]
    return np.stack([y[:, 0] + y[:, 1], y[:, 0] - y[:, 1]], 1)


def pan(x, p, width=1.):
    """等功率聲像；width 先縮原取樣立體寬度"""
    m = (x[:, 0] + x[:, 1]) / 2; s = (x[:, 0] - x[:, 1]) / 2 * width
    a = (p + 1) * np.pi / 4; gl, gr = np.cos(a) * 1.41421, np.sin(a) * 1.41421
    return np.stack([(m + s) * gl, (m - s) * gr], 1)


class Track:
    """一個分軌緩衝。loop=True 時所有寫入對長度取模。"""
    def __init__(self, n, loop): self.n, self.loop, self.x = n, loop, np.zeros((n, 2))

    def add(self, y, pos):
        n = self.n; pos = int(round(pos))
        if self.loop:
            pos %= n; i = 0
            while i < len(y):
                m = min(n - pos, len(y) - i); self.x[pos:pos + m] += y[i:i + m]; i += m; pos = 0
        else:
            if pos < 0: y = y[-pos:]; pos = 0
            m = min(n - pos, len(y))
            if m > 0: self.x[pos:pos + m] += y[:m]
