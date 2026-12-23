"""記譜、排程與混音。
每段 (引入/一階/轉階/二階/脫戰) 各自渲染；循環段用環形緩衝：尾音、回音、殘響都繞回段首，
所以 loop 檔首尾相接就是連續波形，不需交叉淡化。
"""
import re
import zlib
import numpy as np
from scipy import fft as sfft
from scipy.signal import freqz
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from .synth import SR, SUSTAIN, STRUCK, mtof, smooth, slownoise

STEMS = ('field', 'pulse', 'theme', 'threat')      # 場域、脈搏、主題、威脅
STEM_ZH = dict(field='場域', pulse='脈搏', theme='主題', threat='威脅')
SECTIONS = (('intro', 4, False), ('p1', 32, True), ('trans', 2, False), ('p2', 32, True), ('out', 4, False))
SEC_ZH = dict(intro='封場引入', p1='一階循環', trans='轉階', p2='二階循環', out='脫戰')
TAIL = dict(intro=4.0, trans=4.0, out=7.0)          # 非循環段在音樂長度之後多留的尾音 (秒)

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
    """一個聲部。lv 是有聲片段的目標響度 (LUFS 尺度)，合成後自動校準，全曲五段共用同一增益。"""

    def __init__(self, stem, inst, lv, pan=0., rev=.2, eq=(), gm=0, drum=None, echo=None, body=None, width=1., drive=0., **p):
        assert stem in STEMS
        self.__dict__.update(stem=stem, inst=inst, lv=lv, pan=pan, rev=rev, eq=tuple(eq), gm=gm, drum=drum, echo=echo,
                             body=body, width=width, drive=drive, p=p)


# ---------- 頻域工具 (環形) ----------

_GRID = np.concatenate([[0], np.geomspace(5, SR / 2, 6000)])


def fast(fn):
    """在 6000 點對數網格上算曲線再內插，長段落省下大量時間；曲線平滑，誤差可忽略。"""
    def w(fr, *a):
        return np.interp(fr, _GRID, fn(_GRID, *a)).astype(np.float32) if len(fr) > 12000 else fn(fr, *a)
    return w


@fast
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


@fast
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


def kcurve(fr):
    """BS.1770 K 加權的幅度響應。"""
    w = 2 * np.pi * fr / SR
    return np.abs(freqz([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], w)[1]
                  * freqz([1, -2, 1], [1, -1.99004745483398, .99007225036621], w)[1])


def blocks(x):
    """K 加權能量，400 ms 窗、100 ms 步進 (以 100 ms 分幀 FFT 估計)。"""
    h = SR // 10
    m = len(x) // h
    X = sfft.rfft(np.asarray(x[:m * h], np.float32).reshape(m, h, 2), axis=1)
    k = kcurve(sfft.rfftfreq(h, 1 / SR)).astype(np.float32) ** 2
    e = np.einsum('mfc,f->m', X.real ** 2 + X.imag ** 2, k) * 2 / h ** 2
    return np.convolve(e, np.ones(4) / 4, 'valid')


def lufs(z):
    """整合響度 (兩級門限)。"""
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
    for f, d, g in modes:           # g = 該頻率的共鳴峰值倍率；左右只差一點相位，單聲道相容
        ph = rng.uniform(0, 6.28)
        for c in (0, 1):
            ir[:, c] += g * 27.6 / (d * SR) * np.sin(2 * np.pi * f * t + ph + (.35 if c else -.35)) * np.exp(-6.9 * t / d)
    return ir


# ---------- 段落 ----------

class Section:
    def __init__(self, trk, name, bars, loop):
        self.trk, self.name, self.bars, self.loop = trk, name, bars, loop
        self.spb = 60 / trk.BPM
        self.mus = int(round(bars * 4 * self.spb * SR))
        self.N = self.mus + (0 if loop else int(TAIL[name] * SR))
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
        """單一敲擊/撥奏音。bar 從 0 起；p 為音名、MIDI 音高，或大於 140 的 Hz (噪音中心頻率)。rev=True 時聲音倒放，尾端落在該拍。"""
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

    def bed(self, ch, bands, pts=((0, 1.), (99, 1.)), depth=.6, width=.8):
        """整段長的環境底：數條噪音帶各自慢慢起伏。bands=[(Hz, 倍頻程寬, 增益, 每段起伏次數)]。"""
        n = self.N
        fr = np.maximum(sfft.rfftfreq(n, 1 / SR), 1)
        t = np.arange(n) / n
        out = np.zeros((n, 2))
        for f, bw, g, cyc in bands:
            sh = np.interp(fr, _GRID, np.exp(-.5 * (np.log2(np.maximum(_GRID, 1) / f) / bw) ** 2)).astype(np.float32)
            z = np.zeros((n, 2))
            # 直接在頻域產生隨機相位的環形噪音
            R = [(self.rng.standard_normal(len(fr), np.float32) + 1j * self.rng.standard_normal(len(fr), np.float32)) for _ in range(3)]
            for c in (0, 1):
                z[:, c] = sfft.irfft((R[2] * (1 - width) + R[c] * width) * sh, n)
            z /= np.sqrt((z ** 2).mean()) + 1e-12
            cyc = max(1, round(cyc * (1 if self.loop else self.bars / 32)))
            ph = self.rng.uniform(0, 6.28, 4)
            m = (np.sin(2 * np.pi * cyc * t + ph[0]) + .6 * np.sin(2 * np.pi * (cyc * 2 + 1) * t + ph[1]) + .4 * np.sin(2 * np.pi * (cyc * 3 + 2) * t + ph[2])) / 2
            for c, s in ((0, 1), (1, -1)):
                pm = np.sin(2 * np.pi * (cyc + 1) * t + ph[3]) * .35 * s
                out[:, c] += g * z[:, c] * np.maximum(1 + depth * m + pm, .05)
        e = np.interp(np.arange(n) / SR / self.spb / 4, [p[0] for p in pts], [p[1] for p in pts])
        if not self.loop:
            e = e * np.clip((n / SR - np.arange(n) / SR) / 3.0, 0, 1)
        self._put(ch, out * e[:, None] * .1, 0)

    def hole(self, bar, beat, dur, stems=STEMS, depth=0.12):
        """真的把聲音讓開的空拍：指定分軌的乾聲在此壓低，殘響留著。"""
        self.gates.append(((bar * 4 + beat) * self.spb, dur * self.spb, stems, depth))

    def mark(self, bar, txt):
        self.marks.append((bar, txt))


def gate_env(sec, stem):
    g = np.ones(sec.N)
    for t0, d, stems, depth in sec.gates:
        if stem in stems:
            i, j = int(t0 * SR), int((t0 + d) * SR)
            g[max(0, i):min(sec.N, j)] = depth
    if not sec.gates:
        return None
    if sec.loop:                    # 包絡也要繞回段首，否則空拍貼著循環終點時會切斷第一拍
        w = SR // 10
        return smooth(np.concatenate([g[-w:], g, g[:w]]), 14)[w:-w].astype(np.float32)
    return smooth(g, 14).astype(np.float32)


# ---------- 整曲 ----------

def render(trk):
    """回傳 {段名: (Section, {分軌: (N,2)})}，已套用同一總增益；混音＝四分軌相加。"""
    secs = {}
    for name, bars, loop in SECTIONS:
        s = Section(trk, name, bars, loop)
        getattr(trk, name)(s)
        s._cache = {}
        secs[name] = s
    # 1. 逐聲部校準
    gains = {}
    for ch, c in trk.CH.items():
        z = [blocks(s.buf[ch]) for s in secs.values() if ch in s.buf]
        if not z:
            raise RuntimeError(f'{trk.ID} 聲部 {ch} 沒有使用')
        z = np.concatenate(z)
        z = z[z > z.max() * 10 ** -1.4]
        gains[ch] = 10 ** ((c.lv - (-.691 + 10 * np.log10(z.mean()))) / 20)
    # 2. 分軌
    ir = make_ir(**trk.SPACE)
    out = {}
    for name, s in secs.items():
        n = s.N
        fr = sfft.rfftfreq(n, 1 / SR)
        irf = np.zeros((n, 2))
        for k in range(0, len(ir), n):
            seg = ir[k:k + n]
            irf[:len(seg)] += seg
        IR = sfft.rfft(irf.astype(np.float32), axis=0)
        st = {}
        tone = eq_curve(fr, trk.TONE if hasattr(trk, 'TONE') else (('hs', 2400, 7.), ('pk', 320, -1.2, .7), ('pk', 55, -1.5, .8)))[:, None]
        room = IR * eq_curve(fr, (('hp', 110, 2), ('pk', 1900, -2.5, .8)))[:, None]
        for stem in STEMS:
            # 整條鏈都是線性的，留在頻域累加，最後每個分軌只做一兩次反轉換
            dry, wet = np.zeros((len(fr), 2), np.complex64), np.zeros((len(fr), 2), np.complex64)
            for ch, c in trk.CH.items():
                if c.stem != stem or ch not in s.buf:
                    continue
                x = s.buf.pop(ch) * np.float32(gains[ch])
                if c.drive:
                    k = np.float32(c.drive / (np.max(np.abs(x)) + 1e-9))
                    x = np.tanh(x * k) / k
                cur = eq_curve(fr, c.eq + (('hp', 30, 3),))
                if c.body:
                    cur = cur * body_curve(fr, c.body)
                X = sfft.rfft(x, axis=0)
                X *= cur[:, None]
                if c.echo:
                    bt, fb, g = c.echo
                    w = np.exp(-2j * np.pi * fr * bt * s.spb).astype(np.complex64) * fb * eq_curve(fr, (('lp', 3200, 1), ('hp', 200, 1)))
                    X += (w / (1 - w) * np.float32(g / fb))[:, None] * X[:, ::-1]
                if c.width != 1:
                    m = X.mean(1, keepdims=True)
                    X = m + (X - m) * np.float32(c.width)
                dry += X
                wet += X * np.float32(c.rev)
            wet *= room
            dry *= tone
            wet *= tone
            if stem in ('field', 'pulse'):       # 對講與救援聲的帶寬讓位
                q = eq_curve(fr, (('pk', 1900, -3.0, .7),))[:, None]
                dry *= q
                wet *= q
            g = gate_env(s, stem)
            if g is None:
                st[stem] = sfft.irfft(dry + wet, n, axis=0)
            else:                                # 空拍只收乾聲，殘響留在空間裡
                st[stem] = sfft.irfft(dry, n, axis=0) * g[:, None] + sfft.irfft(wet, n, axis=0)
        out[name] = (s, st)
    # 3. 總增益：以二階循環為準，峰值由四分軌共用的增益包絡處理
    z = blocks(sum(out['p2'][1].values()))
    G = 10 ** ((trk.LUFS - lufs(z)) / 20)
    ceil = 10 ** (-1.8 / 20)
    info = {}
    for name, (s, st) in out.items():
        mix = sum(st.values()) * G
        pk = np.max(np.abs(mix), 1)
        w = int(.004 * SR)
        g = np.minimum(1, ceil / np.maximum(pk, 1e-9))
        mode = 'wrap' if s.loop else 'nearest'
        g = minimum_filter1d(g, 2 * w + 1, mode=mode)
        g = uniform_filter1d(g, w, mode=mode)
        g2 = minimum_filter1d(g, int(.06 * SR), mode=mode)
        g = np.minimum(g, uniform_filter1d(g2, int(.06 * SR), mode=mode))
        fade = np.ones(s.N)
        if not s.loop:
            m = int(1.2 * SR)
            fade[-m:] = np.cos(np.linspace(0, np.pi / 2, m)) ** 2
        for k in st:
            st[k] = (st[k] * (G * g * fade)[:, None]).astype(np.float32)
        info[name] = dict(limit_db=float(20 * np.log10(g.min())), limited_pct=float((g < .98).mean() * 100))
    return out, info
