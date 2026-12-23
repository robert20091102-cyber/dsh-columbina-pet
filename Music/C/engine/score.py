"""C 組記譜、排程與混音。核心取自 Music/B/engine/score.py（同一套環形渲染與響度校準），擴充：
六分軌、五段可接樂段、B/B2 共用低音、B2 專用空間、2 小節接點、D 單次版。
循環段用環形緩衝：尾音、回音、殘響都繞回段首，檔案首尾相接就是連續波形。
"""
import re
import zlib
import numpy as np
from scipy import fft as sfft
from scipy.signal import lfilter
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from .synth import SR, SUSTAIN, STRUCK, mtof, smooth, slownoise
from . import color  # noqa: F401  註冊 C 組地形音色

STEMS = ('field', 'low', 'tick', 'drive', 'inner', 'lead')
STEM_ZH = dict(field='場域', low='低音', tick='輕拍', drive='重拍', inner='內聲', lead='前景')
SPARSE = ('field', 'low', 'tick')                   # 戰鬥暫停時留下的分軌
SECTIONS = (('A', 16, True), ('B', 16, True), ('B2', 16, True), ('C', 16, True), ('D', 8, True), ('Dout', 8, False))
SEC_ZH = dict(A='普通兵試探', B='主路', B2='岔路', C='精英', D='整隊', Dout='整隊單次版（接首領）')
TAIL = dict(Dout=6.0)
CELL = 2                                            # 可接下一段的單位 (小節)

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

    def __init__(self, stem, inst, lv, pan=0., rev=.2, eq=(), far=0., gm=0, drum=None, echo=None, body=None, width=1., drive=0., **p):
        assert stem in STEMS
        if far:      # 距離：高頻先被空氣吃掉，直達聲少、殘響多
            eq = tuple(eq) + (('lp', 1400 + 12000 * (1 - far) ** 1.6, 1),)
            rev = rev + .9 * far
        self.__dict__.update(stem=stem, inst=inst, lv=lv, pan=pan, rev=rev, eq=tuple(eq), gm=gm, drum=drum, echo=echo,
                             body=body, width=width, drive=drive, p=p)


# ---------- 頻域工具 (環形) ----------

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


def blocks(x, win=.4, hop=.1):
    """K 加權後的分塊能量。"""
    y = np.asarray(x, np.float64)
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], y, axis=0)
    y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    e = np.sum(y ** 2, 1)
    c = np.concatenate([[0], np.cumsum(e)])
    w, h = int(win * SR), int(hop * SR)
    i = np.arange(0, max(1, len(e) - w), h)
    return (c[np.minimum(i + w, len(e))] - c[i]) / w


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
    for f, d, g in modes:                           # 管壁共鳴：峰值增益約 1+3g，左右近同相，單聲道不抵消
        ph = rng.uniform(0, 6)
        for c in (0, 1):
            ir[:, c] += 3 * g * 13.8 / (d * SR) * 2 * np.sin(2 * np.pi * f * t + ph + (.35 if c else -.35)) * np.exp(-6.9 * t / d)
    return ir


# ---------- 段落 ----------

class Section:
    def __init__(self, trk, name, bars, loop):
        self.trk, self.name, self.bars, self.loop = trk, name, bars, loop
        self.spb = 60 / trk.BPM
        self.mus = int(round(bars * 4 * self.spb * SR))
        self.N = self.mus + (0 if loop else int(TAIL[name] * SR))
        self.buf, self.midi, self.marks = {}, [], []
        self.rng = np.random.default_rng(zlib.crc32(f'{trk.ID}{name.replace("Dout", "D")}'.encode()))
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
            self._cache[key] = STRUCK[c.inst](float(mtof(m)), ds, max(round(vel, 1), .1), r, **q)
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
        P = SR
        L = sfft.next_fast_len(n + 2 * P, real=True)
        fr = np.maximum(sfft.rfftfreq(L, 1 / SR), 1)
        t = np.arange(n) / n
        out = np.zeros((n, 2))
        ext = np.arange(-P, n + P) % n               # 環形延伸後濾波，段首段尾仍然相接
        for f, bw, g, cyc in bands:
            sh = np.exp(-.5 * (np.log2(fr / f) / bw) ** 2)
            z = np.zeros((n, 2))
            com = self.rng.standard_normal(n)
            for c in (0, 1):
                X = sfft.rfft((com * (1 - width) + self.rng.standard_normal(n) * width)[ext], L)
                z[:, c] = sfft.irfft(X * sh, L)[P:P + n]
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

    # ---- 樣式 ----
    def pat(self, ch, bars, pat, p, vel=.7, dur=.25, step=.25, pans=(0.,), beat=0., **kw):
        """節奏字串，X 重 x 中 o 輕 , 影子 . 休止；字串循環鋪滿 bars。p 可為單音、清單 (逐擊輪替) 或 {小節: 音}。"""
        pat = pat.replace(' ', '').replace('|', '')
        lv = dict(X=1., x=.75, o=.5)
        lv[','] = .3
        b0, b1 = bars if isinstance(bars, tuple) else (0, bars)
        k = 0
        for i in range(int(round((b1 - b0) * 4 / step))):
            c = pat[i % len(pat)]
            if c == '.':
                continue
            t = i * step
            if isinstance(p, dict):
                q = p[max(x for x in p if x <= b0 + t / 4)]
            elif isinstance(p, (list, tuple)):
                q = p[k % len(p)]
            else:
                q = p
            self.n(ch, b0, t + beat, q, dur, vel * lv[c], pan=pans[k % len(pans)], **kw)
            k += 1

    def arp(self, ch, bar, chords, pat, vel=.7, dur=.5, step=.25, pans=(0.,), per=1, **kw):
        """分解和弦：chords 每 per 小節一個 'D3 F3 A3 …'；pat 用 a b c d e 選和弦音，大寫為重音，. 休止。"""
        pat = pat.replace(' ', '').replace('|', '')
        n = int(round(4 / step))
        k = 0
        for i in range(len(chords) * per * n):
            c = pat[i % len(pat)]
            if c == '.':
                continue
            q = chords[i // (n * per)].split()
            j = 'abcdefgh'.index(c.lower())
            self.n(ch, bar, i * step, pitch(q[j % len(q)]) + 12 * (j // len(q)), dur, vel * (1 if c.isupper() else .72), pan=pans[k % len(pans)], **kw)
            k += 1

    def pad(self, ch, bar, chords, vel=.6, spread=.6, atk=.7, rel=.9, stagger=.0, **kw):
        """和聲墊：chords=[(拍長, 'D3 F3 A3')…]，同位置的聲部各自連成一條線。"""
        v = [(d, c.split()) for d, c in chords]
        n = max(len(c) for _, c in v)
        for i in range(n):
            seq = [(pitch(c[i]) if i < len(c) and c[i] != 'r' else None, d, 1., False) for d, c in v]
            x = 0 if n == 1 else 2 * i / (n - 1) - 1
            self.p(ch, bar, seq, stagger * i, vel, pan=spread * x, atk=atk, rel=rel, **{**dict(port=.12, swell=.1), **kw})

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
    return smooth(g, 14) if sec.gates else None


# ---------- 整張長圖 ----------

def render(trk):
    """回傳 {段名: (Section, {分軌: (N,2) float32})}。所有段落、分軌共用同一組增益；混音＝六分軌相加。"""
    secs = {}
    for name, bars, loop in SECTIONS:
        s = Section(trk, name, bars, loop)
        if name == 'B':                             # 共用低音：獨立亂數，B2 直接取用同一份波形
            keep, s.rng = s.rng, np.random.default_rng(zlib.crc32(f'{trk.ID}lowB'.encode()))
            trk.low_B(s)
            low = {k: v.copy() for k, v in s.buf.items()}
            lowmidi = list(s.midi)
            assert all(trk.CH[k].stem == 'low' for k in low), 'low_B 只能放低音聲部'
            s.rng = keep
        if name == 'B2':
            s.buf.update({k: v.copy() for k, v in low.items()})
            s.midi += lowmidi
        n0 = {k: v.copy() for k, v in s.buf.items()}
        getattr(trk, 'D' if name == 'Dout' else name)(s)
        if name in ('B', 'B2'):
            assert all(np.array_equal(s.buf[k], n0[k]) for k in s.buf if trk.CH[k].stem == 'low'), '低音只能寫在 low_B'
        s._cache = {}
        secs[name] = s
    gains = {}
    for ch, c in trk.CH.items():                    # 逐聲部校準，全圖同一增益
        z = [blocks(s.buf[ch]) for k, s in secs.items() if ch in s.buf and k != 'Dout']
        if not z:
            raise RuntimeError(f'{trk.ID} 聲部 {ch} 沒有使用')
        z = np.concatenate(z)
        z = z[z > z.max() * 10 ** -1.4]
        gains[ch] = 10 ** ((c.lv - (-.691 + 10 * np.log10(z.mean()))) / 20)
    ir0 = make_ir(**trk.SPACE)
    ir2 = make_ir(**{**trk.SPACE, **getattr(trk, 'SPACE_B2', {})})
    out = {}
    P = max(len(ir0), len(ir2)) + SR                # 環形延伸：前面接上段尾，FFT 用快速長度，取回原長等於環形摺積
    for name, s in secs.items():
        n = s.N
        P_, E = min(P, n), SR                       # 前後都延伸：EQ 為零相位，段尾也要看得到段首
        L = sfft.next_fast_len(n + P_ + E, real=True)
        fr = sfft.rfftfreq(L, 1 / SR)

        def F(x):
            y = np.zeros((L, 2), np.float32)
            y[P_:P_ + n] = x
            if s.loop:
                y[:P_] = x[-P_:]
                y[P_ + n:P_ + n + E] = x[:E]
            return sfft.rfft(y, axis=0)

        def I(X):
            return sfft.irfft(X, L, axis=0)[P_:P_ + n]

        def spec(ir):
            y = np.zeros((L, 2), np.float32)
            y[:len(ir)] = ir
            return sfft.rfft(y, axis=0) * eq_curve(fr, (('hp', 110, 2), ('pk', 1900, -2.5, .8)))[:, None]
        I0 = spec(ir0)
        I2 = spec(ir2) if name == 'B2' and hasattr(trk, 'SPACE_B2') else I0
        hp = eq_curve(fr, (('hp', 30, 3),))
        mid_cut = eq_curve(fr, (('pk', 2000, -6.0, .8),))[:, None]     # 對講帶：只削中間聲像，兩側不動
        air = eq_curve(fr, getattr(trk, 'TONE', (('hs', 2200, 7.), ('pk', 300, -1.5, .7), ('pk', 55, -1.5, .8))))[:, None]              # 手機小喇叭的清晰度
        st = {}
        for stem in STEMS:
            Dr = np.zeros((len(fr), 2), np.complex64)
            We = np.zeros_like(Dr)
            for ch, c in trk.CH.items():
                if c.stem != stem or ch not in s.buf:
                    continue
                x = s.buf.pop(ch) * np.float32(gains[ch])
                if c.drive:
                    k = c.drive / (np.max(np.abs(x)) + 1e-9)
                    x = np.tanh(x * k) / k
                cur = hp * eq_curve(fr, c.eq) if c.eq else hp
                if c.body:
                    cur = cur * body_curve(fr, c.body)
                X = F(x) * cur[:, None]
                if c.echo:
                    bt, fb, g = c.echo
                    w = np.exp(-2j * np.pi * fr * bt * s.spb) * fb * eq_curve(fr, (('lp', 3200, 1), ('hp', 200, 1)))
                    X = X + (w / (1 - w))[:, None] * g / fb * X[:, ::-1]
                if c.width != 1:
                    M = X.mean(1, keepdims=True)
                    X = M + (X - M) * c.width
                Dr += X
                We += X * c.rev
            g = gate_env(s, stem)
            if g is not None:
                d, w = I(Dr) * g[:, None], I(We) * (g[:, None] * .5 + .5)
                Dr, We = F(d), F(w)
            Y = Dr + We * (I0 if stem == 'low' else I2)
            M = Y.mean(1, keepdims=True)
            Y = Y - M + M * mid_cut
            st[stem] = I(Y if stem == 'low' else Y * air).astype(np.float32)
        w = getattr(trk, 'WIDTH', {}).get(name)     # 段內立體寬度曲線 [(小節, 寬度)…]
        if w:
            e = np.interp(np.arange(n) / SR / s.spb / 4, [p[0] for p in w], [p[1] for p in w])[:, None]
            for k in st:
                if k != 'low':
                    m = st[k].mean(1, keepdims=True)
                    st[k] = m + (st[k] - m) * e
        out[name] = (s, st)
    G = 10 ** ((trk.LUFS - lufs(blocks(sum(out['C'][1].values())))) / 20)
    # 峰值：全圖共用一個靜態增益；只有最尖的瞬間才用六分軌共用的增益包絡
    ceil = 10 ** (-1.8 / 20)
    env, info = {}, {}
    for name, (s, st) in out.items():
        pk = np.max(np.abs(sum(st.values()) * G), 1)
        w = int(.004 * SR)
        mode = 'wrap' if s.loop else 'nearest'
        g = np.minimum(1, ceil / np.maximum(pk, 1e-9))
        g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1, mode=mode), w, mode=mode)
        g2 = minimum_filter1d(g, int(.06 * SR), mode=mode)
        env[name] = np.minimum(g, uniform_filter1d(g2, int(.06 * SR), mode=mode))
    env['B'] = env['B2'] = np.minimum(env['B'], env['B2'])
    for name, (s, st) in out.items():
        fade = np.ones(s.N)
        if not s.loop:
            m = int(1.5 * SR)
            fade[-m:] = np.cos(np.linspace(0, np.pi / 2, m)) ** 2
        for k in st:
            st[k] = np.round(st[k] * (G * env[name] * fade)[:, None] * 8388607).astype(np.int32)     # 24-bit 整數；混音為整數相加
        info[name] = dict(limit_db=float(20 * np.log10(env[name].min())), limited_pct=float((env[name] < .98).mean() * 100))
    return out, info
