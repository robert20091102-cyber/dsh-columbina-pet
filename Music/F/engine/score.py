"""記譜、排程、混音（F、K 兩組共用）。
Section 的記譜介面 (n / seq / hits / p / hole) 沿用 B 組，樂句寫法相容；混音、環形卷積與增益架構為本組自寫。

重點：
* 循環段整段環形渲染：尾音、殘響繞回段首，檔案首尾相接就是連續波形。
* 循環長度多半含大質數因子，不直接做 FFT；補零到快速長度，做完再依循環長度摺回。
* 分軌之間沒有各自的壓縮或限幅；同一曲所有檔案共用一個固定增益，所以「混音＝分軌相加」逐樣本成立。
"""
import re
import zlib
import numpy as np
from scipy import fft as sfft
from scipy.signal import lfilter
from .synth import SR, SUSTAIN, STRUCK, mtof, smooth, slownoise

_PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def pitch(s):
    if not isinstance(s, str):
        return float(s)
    m = re.fullmatch(r'([A-G])([#b]*)(-?\d)', s)
    if not m:
        raise ValueError(s)
    return _PC[m[1]] + m[2].count('#') - m[2].count('b') + 12 * (int(m[3]) + 1)


def parse(s):
    """'D4/1.5 ~A4/.5*0.8 r/1' → [(midi|None, 拍, 力度倍率, 是否滑入)]。省略拍長時沿用前一個。"""
    out, d = [], 1.
    for tok in s.replace('|', ' ').split():
        sl = tok.startswith('~')
        tok = tok.lstrip('~')
        v = 1.
        if '*' in tok:
            tok, v = tok.split('*')
        if '/' in tok:
            tok, d = tok.split('/')
            d = float(d)
        out.append((None if tok == 'r' else pitch(tok), d, float(v), sl))
    return out



class Ch:
    """一個聲部。lv 是有聲片段的目標響度 (LUFS)，合成後校準；同曲各段共用同一校準。"""

    def __init__(self, stem, inst, lv, pan=0., rev=.2, eq=(), gm=0, drum=None, echo=None, body=None, width=1., **p):
        self.__dict__.update(stem=stem, inst=inst, lv=lv, pan=pan, rev=rev, eq=tuple(eq), gm=gm, drum=drum, echo=echo, body=body, width=width, p=p)


# ---------- 頻率曲線 ----------

def eq_curve(fr, eq):
    g = np.ones_like(fr)
    for b in eq:
        k = b[0]
        if k == 'hp':
            g *= 1 / np.sqrt(1 + (b[1] / np.maximum(fr, 1e-3)) ** (2 * (b[2] if len(b) > 2 else 2)))
        elif k == 'lp':
            g *= 1 / np.sqrt(1 + (fr / b[1]) ** (2 * (b[2] if len(b) > 2 else 2)))
        elif k == 'pk':       # 中心, dB, 倍頻程寬
            g *= 10 ** (b[2] / 20 * np.exp(-.5 * (np.log2(np.maximum(fr, 1) / b[1]) / b[3]) ** 2))
        elif k == 'hs':
            g *= 10 ** (b[2] / 20 / (1 + (b[1] / np.maximum(fr, 1e-3)) ** 2))
    return g


def body_curve(fr, kind):
    """樂器箱體：固定的主共鳴加一串細密窄峰，顫音掃過時音色會動。"""
    spec = dict(violin=(280, 460, 1050, 2700), viola=(220, 380, 900, 2000), cello=(105, 190, 420, 1500),
                bass=(65, 110, 300, 900), qin=(95, 210, 480, 1100), ruan=(180, 340, 760, 1700),
                sheng=(500, 1100, 2100, 3400))[kind]
    rng = np.random.default_rng(zlib.crc32(kind.encode()))
    lf = np.log2(np.maximum(fr, 10))
    db = sum(g * np.exp(-.5 * ((lf - np.log2(c)) / .22) ** 2) for c, g in zip(spec, (5, 4, 4, 3)))
    for _ in range(46):
        db = db + rng.normal(0, 3.2) * np.exp(-.5 * ((lf - rng.uniform(np.log2(spec[0]), 12.6)) / .045) ** 2)
    return 10 ** (db / 20) / np.sqrt(1 + (fr / (spec[3] * 2.4)) ** 3)



_GRID = np.concatenate([[0.], np.geomspace(5, SR / 2, 6000)])


def curve(fr, eq, body=None):
    """在對數粗網格算好再內插，省掉逐頻點運算。"""
    g = eq_curve(np.maximum(_GRID, 1e-3), eq)
    if body:
        g = g * body_curve(_GRID, body)
    return np.interp(fr, _GRID, g).astype(np.float32)


# ---------- 響度 (BS.1770) ----------

def kweight(x):
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)


def blocks(x, win=.4, hop=.1):
    e = np.sum(kweight(np.asarray(x, float)) ** 2, 1)
    c = np.concatenate([[0], np.cumsum(e)])
    w, h = int(win * SR), int(hop * SR)
    i = np.arange(0, max(1, len(e) - w), h)
    return (c[np.minimum(i + w, len(e))] - c[i]) / w


def lufs(z):
    L = -.691 + 10 * np.log10(z + 1e-12)
    g = z[L > -70]
    if not len(g):
        return -99.
    th = -.691 + 10 * np.log10(g.mean()) - 10
    g = z[(L > -70) & (L > th)]
    return float(-.691 + 10 * np.log10(g.mean()))


def make_ir(rt, bright, pre, early, seed, lowrt=None, modes=()):
    """合成空間響應。rt 中頻殘響秒；bright 高頻殘響比例；early 早期反射 (ms, 增益)；modes 管壁共鳴 (Hz, 秒, 增益)。"""
    rng = np.random.default_rng(seed)
    n = int((rt * 1.25 + .1) * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    fr = sfft.rfftfreq(n, 1 / SR)
    lowrt = lowrt or rt * 1.1
    for lo, hi, r in ((20, 250, lowrt), (250, 1000, rt), (1000, 3500, rt * (.55 + .45 * bright)), (3500, 9000, rt * .62 * bright), (9000, 16000, rt * .35 * bright)):
        N = sfft.rfft(rng.standard_normal((n, 2)), axis=0)
        N *= ((fr >= lo) & (fr < hi))[:, None]
        ir += sfft.irfft(N, n, axis=0) * np.exp(-6.9 * t / max(r, .05))[:, None]
    ir *= (1 - np.exp(-t / .012))[:, None]
    ir = np.roll(ir, int(pre * SR / 1000), 0)
    ir[:int(pre * SR / 1000)] = 0
    ir /= np.sqrt((ir ** 2).sum(0).mean())
    for j, (ms, g) in enumerate(early):
        ir[int(ms * SR / 1000), j % 2] += g
        ir[int(ms * 1.13 * SR / 1000), 1 - j % 2] += g * .6
    for f, d, g in modes:                               # g = 共鳴峰值相對寬頻殘響的倍率；兩聲道同相，避免單聲道抵銷
        ph = rng.uniform(0, 6)
        for c in (0, 1):
            ir[:, c] += g * 2 * 6.9 / (d * SR) * np.sin(2 * np.pi * f * t + ph + .5 * c) * np.exp(-6.9 * t / d)
    return ir



# ---------- 段落 ----------

class Section:
    def __init__(self, trk, name, bars, loop, tail=5.):
        self.trk, self.name, self.bars, self.loop = trk, name, bars, loop
        self.spb = 60 / getattr(trk, 'TEMPO', {}).get(name, trk.BPM)
        self.mus = int(round(bars * 4 * self.spb * SR))
        self.N = self.mus + (0 if loop else int(tail * SR))
        self.buf, self.midi, self.marks = {}, [], []
        self.rng = np.random.default_rng(zlib.crc32(f'{trk.ID}{name}'.encode()))
        self.arc_pts = [(0, 1.)]
        self._cache = {}
        self.gates = []

    def arc(self, *pts):
        """段內力度弧線 [(小節, 倍率)...]，只做緩和起伏。"""
        self.arc_pts = pts

    def _v(self, beat):
        return float(np.interp(beat / 4, [p[0] for p in self.arc_pts], [p[1] for p in self.arc_pts]))

    def _put(self, ch, y, t0):
        """t0 秒；y (n,) 或 (n,2)。"""
        c = self.trk.CH[ch]
        if ch not in self.buf:
            self.buf[ch] = np.zeros((self.N, 2), np.float32)
        if y.ndim == 1:
            y = np.stack([y, y], 1)
        p = np.clip(c.pan + self._pan, -1, 1)
        a = (p + 1) * np.pi / 4
        gl, gr = np.cos(a) * 1.414, np.sin(a) * 1.414
        y = (y * [gl, gr]).astype(np.float32)
        i = int(round(t0 * SR))
        b = self.buf[ch]
        if self.loop:
            i %= self.N
            while len(y):
                m = min(len(y), self.N - i)
                b[i:i + m] += y[:m]
                y, i = y[m:], 0
        else:
            if i < 0:
                y, i = y[-i:], 0
            m = min(len(y), self.N - i)
            if m > 0:
                b[i:i + m] += y[:m]

    _pan = 0.

    def n(self, ch, bar, beat, p, dur=1., vel=.7, pan=0., hum=5., rev=False, **kw):
        """單一敲擊/撥奏音。bar 從 0 起。rev=True 時聲音倒放，尾端落在該拍。"""
        c = self.trk.CH[ch]
        if c.inst in SUSTAIN:
            return self.p(ch, bar, [(pitch(p), dur, 1., False)], beat, vel, pan=pan, **kw)
        b = bar * 4 + beat
        vel = float(np.clip(vel * self._v(b) * (1 + self.rng.normal(0, .05)), .02, 1.15))
        m = pitch(p)
        q = {**c.p, **kw}
        ds = dur * self.spb
        key = (ch, m, round(vel, 1), round(ds, 3), int(self.rng.integers(3)), repr(sorted(kw.items())))
        if key not in self._cache:
            r = np.random.default_rng(zlib.crc32(repr(key).encode()))
            self._cache[key] = STRUCK[c.inst](m if m > 140 else float(mtof(m)), ds, max(round(vel, 1), .1), r, **q)
        y = self._cache[key] * (vel / max(round(vel, 1), .1)) ** 1.4
        t = b * self.spb + self.rng.normal(0, hum / 1000 * .6)
        if not self.loop and b == 0:
            t = max(t, 0)
        self._pan = pan
        if rev:
            y = y[::-1]
            t -= len(y) / SR
        elif c.inst == 'rise':
            t -= len(y) / SR
        self._put(ch, y, t)
        self._pan = 0.
        if c.gm is not None or c.drum:
            self.midi.append((ch, b, dur, m, vel))

    def seq(self, ch, bar, s, beat=0., vel=.7, tr=0, gate=1., **kw):
        """把樂句字串逐音送給撥奏/敲擊音色。"""
        t = beat
        for m, d, v, _ in (parse(s) if isinstance(s, str) else s):
            if m is not None:
                self.n(ch, bar, t, m + tr, d * gate, vel * v, **kw)
            t += d

    def hits(self, ch, bar, beats, p, vel=.6, dur=.25, **kw):
        for b in beats:
            b, v = b if isinstance(b, tuple) else (b, 1.)
            self.n(ch, bar, b, p, dur, vel * v, **kw)

    def p(self, ch, bar, s, beat=0., vel=.7, tr=0, atk=.06, rel=.15, port=.05, vib=(18, 5.2, .25), gate=1., leg=.72,
          scoop=0., swell=.15, pan=0., cresc=(1., 1.), **kw):
        """一口氣/一弓的樂句。以連續頻率曲線合成，音與音之間有滑移與換弓凹陷。"""
        c = self.trk.CH[ch]
        ns = parse(s) if isinstance(s, str) else list(s)
        spb = self.spb
        b0 = bar * 4 + beat
        tot = sum(x[1] for x in ns) * spb
        n = int((tot + rel * 2.5 + .05) * SR)
        t = np.arange(n) / SR
        first = next((x[0] for x in ns if x[0] is not None), None)
        if first is None:
            return
        semi = np.full(n, first + tr, float)
        dep = np.zeros(n)
        pts = [(0., 0.)]
        tt, prev, on = 0., None, False
        for i, (m, d, v, sl) in enumerate(ns):
            L = d * spb
            if m is None:
                prev, on = None, False
                tt += L
                continue
            m = m + tr
            x0 = tt / max(tot, 1e-6)
            lv = vel * v * self._v(b0 + tt / spb) * (cresc[0] + (cresc[1] - cresc[0]) * x0) * (1 + self.rng.normal(0, .04))
            nxt = i + 1 < len(ns) and ns[i + 1][0] is not None and gate >= .98
            if prev is None or not on:
                semi[int(tt * SR):] = m
                if scoop:
                    k = np.clip((t - tt) / .09, 0, 1)
                    semi += np.where(t >= tt, -scoop * (1 - k) ** 2, 0) * (t < tt + .09)
                a0 = min(atk, L * .6)
                pts += [(tt, 0.), (tt + a0, lv * (1 - swell * .5))]
            else:
                w = (L * .45 if sl else port)
                k = np.clip((t - tt + (0 if sl else w / 2)) / w, 0, 1)
                semi += np.where(t >= tt - w, (m - prev) * k * k * (3 - 2 * k), 0)
                pts += [(tt, lv * (leg if not sl else .95)), (tt + min(.05, L * .4), lv * (1 - swell * .4))]
            pts.append((max(tt + L * .45, pts[-1][0] + .002), lv * (1 + swell * .4)))
            if L > .3 and vib:
                k = np.clip((t - tt - vib[2]) / .35, 0, 1) * (t >= tt) * (t < tt + L + rel)
                dep = np.maximum(dep * (t < tt), k)
            e = tt + L * min(gate, 1.)
            if nxt:
                on = True
            else:
                pts += [(max(e - min(.03, L * .2), pts[-1][0] + .001), lv * (1 - swell * .3)), (e + rel * .6, lv * .25), (e + rel * 1.8, 0.)]
                on = False
            self.midi.append((ch, b0 + tt / spb, d * min(gate, 1.), m, min(lv, 1.15)))
            prev = m
            tt += L
        pts.sort()
        a = np.interp(t, [q[0] for q in pts], [q[1] for q in pts])
        a = smooth(a, 9)
        a[-240:] *= np.linspace(1, 0, 240)
        if vib:
            rate = vib[1] * (1 + .05 * slownoise(n, 1, self.rng))
            dep = smooth(dep, 50)
            semi = semi + dep * vib[0] / 100 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
        y = SUSTAIN[c.inst](mtof(semi), a, self.rng, **{**c.p, **kw})
        self._pan = pan
        t0 = b0 * spb + self.rng.normal(0, .004)
        self._put(ch, y, max(t0, 0) if not self.loop and b0 == 0 else t0)
        self._pan = 0.

    def bed(self, ch, bands, pts=((0, 1.), (99, 1.)), depth=.6, width=.9):
        """整段長的環境底：數條噪音帶各自慢慢起伏。bands=[(Hz, 倍頻程寬, 增益, 每段起伏次數)]。
        噪音在快速 FFT 長度上產生，循環段再以一秒等功率交疊把頭尾接成環。"""
        n = self.N
        xf = SR if self.loop else 0
        L = sfft.next_fast_len(n + xf, real=True)
        fr = np.maximum(sfft.rfftfreq(L, 1 / SR), 1)
        t = np.arange(n) / n
        out = np.zeros((n, 2))
        for f, bw, g, cyc in bands:
            sh = np.exp(-.5 * (np.log2(fr / f) / bw) ** 2).astype(np.float32)
            com = self.rng.standard_normal(L, np.float32)
            x = np.stack([com * (1 - width) + self.rng.standard_normal(L, np.float32) * width for _ in (0, 1)], 1)
            y = sfft.irfft(sfft.rfft(x, axis=0) * sh[:, None], L, axis=0)
            z = y[:n].astype(float)
            if xf:
                w = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
                z[:xf] = z[:xf] * w + y[n:n + xf] * np.sqrt(1 - w * w)
            z /= np.sqrt((z ** 2).mean()) + 1e-12
            cyc = max(1, round(cyc * (1 if self.loop else self.bars / 16)))
            ph = self.rng.uniform(0, 6.28, 4)
            m = (np.sin(2 * np.pi * cyc * t + ph[0]) + .6 * np.sin(2 * np.pi * (cyc * 2 + 1) * t + ph[1]) + .4 * np.sin(2 * np.pi * (cyc * 3 + 2) * t + ph[2])) / 2
            for c, s in ((0, 1), (1, -1)):
                pm = np.sin(2 * np.pi * (cyc + 1) * t + ph[3]) * .35 * s
                out[:, c] += g * z[:, c] * np.maximum(1 + depth * m + pm, .05)
        e = np.interp(np.arange(n) / SR / self.spb / 4, [p[0] for p in pts], [p[1] for p in pts])
        if not self.loop:
            e = e * np.clip((n - np.arange(n)) / SR / 2.0, 0, 1)
        self._put(ch, out * e[:, None] * .1, 0)

    def hole(self, bar, beat, dur, stems=None, depth=0.):
        """真的把聲音讓開的空拍：指定分軌的乾聲在此壓低，殘響留著。"""
        self.gates.append(((bar * 4 + beat) * self.spb, dur * self.spb, stems, depth))

    def mark(self, bar, txt):
        self.marks.append((bar, txt))



def gate_env(sec, stem):
    if not sec.gates:
        return None
    g = np.ones(sec.N)
    for t0, d, stems, depth in sec.gates:
        if stems is None or stem in stems:
            i, j = int(t0 * SR), int((t0 + d) * SR)
            g[max(0, i):min(sec.N, j)] = depth
            if sec.loop and j > sec.N:
                g[:j - sec.N] = depth
    if not sec.loop:
        return smooth(g, 14)
    k = 4800                                            # 循環段：平滑時也要繞回，否則接點會有階差
    return smooth(np.concatenate([g[-k:], g, g[:k]]), 14)[k:-k]


# ---------- 整曲 ----------

def render(trk, sections, stems):
    """sections=[(名, 小節, 循環?, 尾音秒)]。回傳 {段名: (Section, {分軌: (N,2) float32})}。增益固定，不做限幅。"""
    secs = {}
    for name, bars, loop, tail in sections:
        s = Section(trk, name, bars, loop, tail)
        getattr(trk, name)(s)
        s._cache = {}
        secs[name] = s
    gains = {}
    for ch, c in trk.CH.items():
        z = [blocks(s.buf[ch]) for s in secs.values() if ch in s.buf]
        if not z:
            raise RuntimeError(f'{trk.ID} 聲部 {ch} 沒有使用')
        z = np.concatenate(z)
        z = z[z > z.max() * 10 ** -1.4]
        gains[ch] = 10 ** ((c.lv - (-.691 + 10 * np.log10(z.mean()))) / 20)
    ir = make_ir(**trk.SPACE)
    P = SR                                              # 零相位 EQ 的前後餘裕
    out = {}
    for name, s in secs.items():
        n = s.N
        L = sfft.next_fast_len(n + len(ir) + 2 * P, real=True)
        fr = sfft.rfftfreq(L, 1 / SR)
        IR = sfft.rfft(ir.astype(np.float32), L, axis=0) * curve(fr, (('hp', 110, 2), ('pk', 1900, -2.5, .8)))[:, None]
        st = {}

        def back(X):
            y = sfft.irfft(X, L, axis=0)
            if not s.loop:
                return y[P:P + n].copy()
            r = np.zeros((n, 2), np.float32)
            idx = -P                                    # y[0] 對應循環位置 -P
            k = 0
            while k < L:
                i = (idx + k) % n
                m = min(L - k, n - i)
                r[i:i + m] += y[k:k + m]
                k += m
            return r
        for stem in stems:
            D = np.zeros((len(fr), 2), np.complex64)
            W = np.zeros((len(fr), 2), np.complex64)
            for ch, c in trk.CH.items():
                if c.stem != stem or ch not in s.buf:
                    continue
                x = np.zeros((L, 2), np.float32)
                x[P:P + n] = s.buf.pop(ch) * gains[ch]
                if c.width != 1:
                    m = x.mean(1, keepdims=True)
                    x = m + (x - m) * c.width
                X = sfft.rfft(x, axis=0) * curve(fr, c.eq + (('hp', 32, 3),), c.body)[:, None]
                D += X
                W += X * c.rev
            y, w = back(D), back(W * IR)
            g = gate_env(s, stem)
            if g is not None:
                y = y * g[:, None].astype(np.float32)
                w = w * (g[:, None] * trk.__dict__.get('GATE_WET', .5) + 1 - trk.__dict__.get('GATE_WET', .5)).astype(np.float32)
            y = y + w
            if not s.loop:
                m = min(int(1.0 * SR), n)
                y[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None].astype(np.float32)
            st[stem] = y.astype(np.float32)
        out[name] = (s, st)
    lv = getattr(trk, 'STEM_LV', None)                  # 分軌目標響度：以第一段 (循環) 量測，所有段共用
    if lv:
        ref = out[sections[0][0]][1]
        for k in stems:
            g = np.float32(10 ** ((lv[k] - lufs(blocks(ref[k]))) / 20))
            for _, st in out.values():
                st[k] = st[k] * g
    return out
