"""環境音合成引擎。所有聲源都在長度 N 的圓周上生成，首尾天然相接：
雜訊在 FFT 域塑形、慢調變用整數週期諧波、事件環狀疊加、殘響用環狀卷積。
N = 48000 × 秒數，秒數只含 2、3、5 因子，FFT 長度本身就快，不必補零。"""
import numpy as np
from scipy import fft as sf
SR = 48000
W = 2


def rfft(x):
    return sf.rfft(np.asarray(x, np.float32), axis=0, workers=W)


def irfft(X, n):
    return sf.irfft(X, n, axis=0, workers=W).astype(np.float32)


def bump(f, fc, oct_w):
    """對數頻率上的鐘形"""
    return np.exp(-.5 * (np.log2(np.maximum(f, 1e-3) / fc) / oct_w) ** 2)


def lp(f, fc, order=2):
    return 1 / np.sqrt(1 + (f / fc) ** (2 * order))


def hp(f, fc, order=2):
    return 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * order))


def peak(f, fc, q):
    return 1 / np.sqrt(1 + (q * (f / fc - fc / np.maximum(f, 1e-3))) ** 2)


def unit(x):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def pan(p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.array([np.cos(a), np.sin(a)], np.float32)


class Amb:
    def __init__(s, seconds, seed):
        s.T, s.N = seconds, SR * seconds
        s.f = np.arange(s.N // 2 + 1, dtype=np.float32) / seconds
        s.seed = seed

    def rng(s, key):
        return np.random.default_rng([s.seed, *key.encode()])

    # ---- 連續聲源
    def noise(s, key, mag, coh=.1):
        """立體聲高斯雜訊，mag(f) 為振幅響應，coh 為左右相關度"""
        r, k = s.rng(key), len(s.f)
        m = np.asarray(mag(s.f), np.float32) * hp(s.f, 28, 3)
        g = [(r.standard_normal(k, np.float32) + 1j * r.standard_normal(k, np.float32)) * m for _ in range(3)]
        a, b = np.sqrt(coh), np.sqrt(1 - coh)
        return unit(irfft(np.stack([a * g[0] + b * g[1], a * g[0] + b * g[2]], 1), s.N))

    def lfo(s, key, lo, hi, n=1):
        """週期化慢隨機曲線，標準差 1；lo–hi 為 Hz"""
        r = s.rng(key)
        X = np.zeros((len(s.f), n), np.complex64)
        i, j = max(1, round(lo * s.T)), max(2, round(hi * s.T))
        k = np.arange(i, j + 1)
        X[k] = ((r.standard_normal((len(k), n)) + 1j * r.standard_normal((len(k), n))) / np.sqrt(k)[:, None])
        x = irfft(X, s.N)
        x = x / x.std(0)
        return np.tanh(x * .6) / .52 if n > 1 else (np.tanh(x * .6) / .52)[:, 0]

    def wind(s, key, bands, gust, depth=.35, lag=.25, coh=.1, own=.12):
        """bands: [(中心Hz, 倍頻寬, 增益)]。陣風大時高頻帶增加較多且稍晚到，左右有先後"""
        y = 0
        for i, (fc, w, g) in enumerate(bands):
            n = s.noise(f'{key}{i}', lambda f: bump(f, fc, w) / np.sqrt(np.maximum(f, 20)), coh)
            d = depth * (.5 + i / max(1, len(bands) - 1))
            o = s.lfo(f'{key}o{i}', .08, .7, 2)
            for c in range(2):
                gg = np.roll(gust, int(SR * (lag * i + .35 * c)))
                n[:, c] *= g * np.exp(d * gg + own * o[:, c])
            y = y + n
        return y

    def drift(s, key, fc, bw, bend, mod, amp=None, pan_=0., width=.7):
        """中心頻率隨 mod 漂移的窄帶共鳴 (風過縫、車殼)。bend 為比例；相位湊成整數週，首尾連續"""
        r = s.rng(key)
        K = int(bw * s.T * 3)
        k = np.arange(-K, K + 1)
        X = np.zeros((s.N, 2), np.complex64)
        X[k] = (r.standard_normal((len(k), 2)) + 1j * r.standard_normal((len(k), 2))) * np.exp(-.5 * (k / (bw * s.T)) ** 2)[:, None]
        z = sf.ifft(X, axis=0, workers=W)
        inst = fc * (1 + bend * mod)
        ph = np.cumsum(inst.astype(np.float64)) / SR
        ph += (round(ph[-1]) - ph[-1]) * np.arange(1, s.N + 1) / s.N
        y = (z * np.exp(2j * np.pi * (ph % 1)).astype(np.complex64)[:, None]).real
        m = y.mean(1, keepdims=True)
        y = unit(m + (y - m) * width * 2) * pan(pan_) * 1.414
        return (y if amp is None else y * amp[:, None]).astype(np.float32)

    def hum(s, key, parts, jitter=.002, am=.08, pan_=0., spread=.25):
        """旋轉機械／電源的分音組。parts: [(Hz, 振幅)]；共用微小轉速抖動，每個分音各自緩慢起伏"""
        r = s.rng(key)
        L = s.lfo(key + 'j', .05, .9)
        f0 = parts[0][0]
        dev = np.cumsum(L.astype(np.float64)) / SR          # 週期函數的積分仍為週期 (均值為 0)
        dev -= np.arange(1, s.N + 1) / s.N * dev[-1]
        t = np.arange(s.N) / s.N
        y = np.zeros((s.N, 2), np.float32)
        A = s.lfo(key + 'a', .05, .5, len(parts))
        for i, (f, a) in enumerate(parts):
            ph = round(f * s.T) * t + jitter * f * dev + r.random()
            x = np.sin(2 * np.pi * (ph % 1)).astype(np.float32) * a * (1 + am * A[:, i])
            y += x[:, None] * pan(pan_ + spread * r.uniform(-1, 1))
        return y

    # ---- 事件
    def times(s, key, rate, regular=1.):
        """環狀隨機時間點。regular 越大越均勻。回傳 (sample, 保留序)；保留序 < 密度 才發聲，稀疏版必為密集版的子集"""
        r = s.rng(key + 't')
        n = max(1, round(rate * s.T))
        g = np.cumsum(r.gamma(regular, size=n))
        t = (g / g[-1] + r.random()) % 1
        rank = r.permutation(n) / n
        o = np.argsort(t)
        return (t[o] * s.N).astype(int), rank[o]

    def place(s, idx, kern, gains):
        """kern(i)->單聲道波形；gains (n,2)"""
        y = np.zeros((s.N + SR * 8, 2), np.float32)
        for j, i in enumerate(idx):
            k = kern(j)
            y[i:i + len(k)] += k[:, None] * gains[j]
        y[:SR * 8] += y[s.N:]
        return y[:s.N]

    # ---- 空間
    def eq(s, x, mag):
        return irfft(rfft(x) * np.asarray(mag(s.f), np.float32)[:, None], s.N)

    def room(s, key, x, t60=(1.5, 1.2, .6), er=(), wet=.5, dry=1., pre=.0, bright=6000):
        """x 進房間：er=[(毫秒, 增益, 聲像)]；t60 為低/中/高頻衰減秒數"""
        r = s.rng(key + 'ir')
        n = int(SR * max(t60) * 1.1)
        ir = np.zeros((n + SR // 4, 2), np.float32)
        t = np.arange(n) / SR
        q = np.fft.rfftfreq(n, 1 / SR)
        for (fc, w), T in zip([(150, 1.1), (900, 1.0), (4200, .9)], t60):
            nn = np.fft.irfft(np.fft.rfft(r.standard_normal((n, 2)), axis=0) * bump(q, fc, w)[:, None], n, axis=0)
            nn = nn / nn.std() * np.sqrt({150: .35, 900: .45, 4200: .2}[fc]) * np.exp(-6.91 * t / T)[:, None]
            p = int(SR * pre)
            ir[p:p + n] += nn
        a = int(.012 * SR)
        ir[int(SR * pre):int(SR * pre) + a] *= np.linspace(0, 1, a)[:, None]
        ir *= wet / np.sqrt((ir ** 2).sum(0).mean())
        for ms, g, p in er:
            i = int(ms * SR / 1000)
            ir[i:i + 3] += np.array([.25, .5, .25])[:, None] * g * pan(p) * 1.414
        H = rfft(np.pad(ir, ((0, s.N - len(ir)), (0, 0)))) * lp(s.f, bright)[:, None]
        X = rfft(x)
        M = X.mean(1, keepdims=True)
        return irfft(H * (.5 * X + .5 * M) + dry * X, s.N)


# ---- 單次小聲響
def bubble(f, amp=1., rise=.1):
    """水中氣泡 (Minnaert 共鳴，van den Doel 2005 的衰減式)"""
    d = .13 * f + .0072 * f ** 1.5
    n = int(SR * min(7 / d, .12))
    t = np.arange(n) / SR
    e = np.exp(-d * t) * np.minimum(1, t / .0006)
    return (amp * e * np.sin(2 * np.pi * f * t * (1 + rise * d * t / 2))).astype(np.float32)


def drip(r, f, soft=1.):
    """一滴：很輕的落點 + 兩三個氣泡"""
    out = np.zeros(int(.16 * SR), np.float32)
    n = int(.004 * SR)
    out[:n] += .12 * np.hanning(n) * r.standard_normal(n)
    for k in range(r.integers(1, 4)):
        d = int(SR * (.004 + .018 * k + .01 * r.random()))
        b = bubble(f * r.uniform(.8, 1.35), .8 ** k * r.uniform(.5, 1), .08)
        # 真正的滴水氣泡衰減比連續水流慢
        out[d:d + len(b)] += b[:len(out) - d]
    return out * soft


def modes(r, fs, decays, amps, attack=.002):
    n = int(SR * max(decays) * 6)
    t = np.arange(n) / SR
    y = sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + r.uniform(0, 6.28)) for f, d, a in zip(fs, decays, amps))
    return (y * (1 - np.exp(-t / attack))).astype(np.float32)


def grain(r, fc, w, ms, skew=.3):
    """短雜訊顆粒：頻帶 fc±w 倍頻、長 ms、起音佔比 skew"""
    n = max(64, int(SR * ms / 1000))
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(X * bump(f, fc, w), n)
    a = max(8, int(n * skew))
    e = np.concatenate([np.sin(np.linspace(0, np.pi / 2, a)) ** 2, np.cos(np.linspace(0, np.pi / 2, n - a)) ** 2])
    return (x / (x.std() + 1e-9) * e).astype(np.float32)


def pans(r, n, lo=.35, hi=1.):
    """兩側聲像，避開中央"""
    p = r.uniform(lo, hi, n) * r.choice([-1, 1], n)
    return np.stack([pan(q) for q in p])


# ---- 量測
def kmag(f):
    """BS.1770 K 加權的振幅響應"""
    w = 2 * np.pi * np.asarray(f, np.float64) / SR
    z = np.exp(-1j * w)
    a = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + .73248077421585 * z ** 2)
    b = (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + .99007225036621 * z ** 2)
    return np.abs(a * b)


def lufs(x, band=None):
    """整輪能量響度 (環狀，無閘門)；可限頻帶"""
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    k = kmag(f)
    if band:
        k = k * ((f >= band[0]) & (f < band[1]))
    p = 2 * (np.abs(X) ** 2 * (k ** 2)[:, None]).sum() / len(x) ** 2
    return float(-.691 + 10 * np.log10(p + 1e-14))


def short(x, win=3., hop=.5):
    """短時響度序列 (環狀)"""
    X = np.fft.irfft(np.fft.rfft(x, axis=0) * kmag(np.fft.rfftfreq(len(x), 1 / SR))[:, None], len(x), axis=0)
    p = (X ** 2).sum(1)
    c = np.concatenate([[0], np.cumsum(np.concatenate([p, p[:int(win * SR)]]))])
    i = np.arange(0, len(x), int(hop * SR))
    return -.691 + 10 * np.log10((c[i + int(win * SR)] - c[i]) / (win * SR) + 1e-14)


def at(x, level):
    """調到指定響度"""
    return x * np.float32(10 ** ((level - lufs(x)) / 20))
