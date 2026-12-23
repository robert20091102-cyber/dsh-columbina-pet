"""D 組配樂離線渲染引擎：樂譜 DSL、取樣音源（FluidSynth）、自製物理／模態合成、混音、循環回捲。

所有處理在「正規化增益」之後都是線性、分軌各自獨立，因此同一狀態的分軌相加＝母帶。
"""
import ctypes, ctypes.util, re, struct, zlib
import numpy as np
from scipy import signal
from scipy.fft import rfft, irfft, next_fast_len

SR = 48000
PRE = SR            # 線性緩衝的前置空間，容納提前起奏
TAIL = 9 * SR       # 尾音空間
SF = {'fl': '/usr/share/sounds/sf2/FluidR3_GM.sf2',
      'ms': '/usr/share/sounds/sf3/MuseScore_General_Full.sf3'}
_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']


def P(n):
    """音名轉 MIDI 編號，C4=60。"""
    if not isinstance(n, str):
        return n
    m = re.match(r'^([A-G])([#b]*)(-?\d)$', n)
    return _N[m[1]] + m[2].count('#') - m[2].count('b') + 12 * (int(m[3]) + 1)


def hz(p): return 440.0 * 2 ** ((P(p) - 69) / 12)
def db(x): return 10 ** (x / 20)
def seed(*a): return np.random.default_rng(zlib.crc32('|'.join(map(str, a)).encode()))


# 取樣樂器起音補償（毫秒）：量到的峰值延遲，提前觸發讓聽感落在拍上
EARLY = {('ms', 0, 49): 120, ('ms', 20, 49): 120, ('ms', 0, 48): 70, ('ms', 0, 42): 90, ('ms', 0, 43): 60, ('ms', 0, 41): 60, ('ms', 20, 44): 60,
         ('ms', 0, 71): 18, ('ms', 0, 69): 22, ('ms', 0, 73): 30, ('ms', 0, 60): 35, ('ms', 0, 45): 14, ('ms', 0, 32): 8, ('ms', 0, 110): 60, ('fl', 0, 77): 40}


# ───────────────────────── 樂譜 ─────────────────────────
class Part:
    """一個聲部。lvl 是單獨播放時的目標響度（LUFS），靠量測自動對齊，不靠音源原始音量。"""
    def __init__(s, trk, name, stem, inst, lvl=-24, pan=0., width=.6, dist=.25, hp=40, lp=None,
                 peaks=(), human=5, vhuman=4, sat=0., auto=None, gm=None, cresc=False, lim=None):
        s.__dict__.update(locals()); s.notes = []; s.ccs = []; s.bends = []
        s.rng = seed(trk.id, name)

    def n(s, beat, dur, pitch, vel=72):
        total = s.trk.bars * 4
        for q in (pitch if isinstance(pitch, (list, tuple)) else [pitch]):
            s.notes.append((beat % total, dur, P(q), int(np.clip(vel, 8, 120))))
        return s

    def line(s, bar, text, vel=72, art=.92, shape=0, tr=0):
        """bar 從 1 起算；'D4:1 A4:.5 r:2'，'|' 只供閱讀。shape>0 句中漸強再放。"""
        toks = [t for t in text.replace('|', ' ').split()]
        b = (bar - 1) * 4.; ln = sum(float(t.split(':')[1]) for t in toks); b0 = b
        for t in toks:
            a, d = t.split(':'); d = float(d)
            if a != 'r':
                v = vel + shape * np.sin(np.pi * (b - b0 + d / 2) / ln)
                s.n(b, d * art, [P(x) + tr for x in a.split('+')], v)
            b += d
        assert abs((b - b0) % 4) < 1e-6 or abs((b - b0) % 4 - 4) < 1e-6, (s.trk.id, s.name, bar, b - b0)
        return s

    def pat(s, bar, text, pitch, vel=70, step=.25, dur=None, accent=16, ghost=-26):
        """節奏格：X 重音 x 一般 o 輕 . 空；pitch 可為固定值或 f(第幾擊, 拍)。"""
        k = 0
        for i, c in enumerate(text.replace(' ', '').replace('|', '')):
            if c != '.':
                bt = (bar - 1) * 4 + i * step
                q = pitch(k, bt) if callable(pitch) else pitch
                s.n(bt, dur or step * .9, q, vel + {'X': accent, 'x': 0, 'o': ghost}[c]); k += 1
        return s

    def swell(s, beat, dur, lo=50, hi=110, peak=.5):
        """CC11 弧線：漸入、頂點、放掉；管樂、弓弦換氣用。"""
        if beat < 0: beat += s.trk.bars * 4
        for i in range(17):
            x = i / 16
            y = np.sin(np.pi / 2 * x / peak) if x < peak else np.cos(np.pi / 2 * (x - peak) / (1 - peak))
            s.ccs.append((beat + dur * x, int(lo + (hi - lo) * max(0, y))))
        return s

    def bend(s, beat, dur, a, b):
        """滑音：a→b（半音）。"""
        if beat < 0: beat += s.trk.bars * 4
        for i in range(25):
            x = i / 24; x = x * x * (3 - 2 * x)
            s.bends.append((beat + dur * i / 24, a + (b - a) * x))
        return s


class Track:
    def __init__(s, id, title, bpm, beat, key, room, harmony, bars=32, **meta):
        s.id, s.title, s.bpm, s.beat, s.key, s.room, s.harmony, s.bars = id, title, bpm, beat, key, room, harmony, bars
        s.L = beat * 4 * bars; s.parts = []; s.beds = []; s.meta = meta; s.stems = []

    def part(s, name, stem, inst, **k):
        p = Part(s, name, stem, inst, **k); s.parts.append(p); s._st(stem); return p

    def bed(s, name, stem, fn, **k):
        """持續質地：整段以週期訊號產生，首尾天然相接。"""
        s.beds.append(dict(name=name, stem=stem, fn=fn, lvl=-32, pan=0., width=1., rev=.3, auto=None) | k); s._st(stem)

    def _st(s, st):
        if st not in s.stems: s.stems.append(st)

    def ch(s, bar): return s.harmony[((bar - 1) // 2) % len(s.harmony)]


# ───────────────────────── 自製音源（單音，單聲道） ─────────────────────────
def modal(f, ratios, amps, decs, dur, att=.0008, click=0., rng=None, drop=0.):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for i, (r, a, d) in enumerate(zip(ratios, amps, decs)):
        fr = f * r
        if fr > 18000: continue
        ph = 2 * np.pi * (fr * t + (drop * fr * .02 * (1 - np.exp(-t / .02)) if drop else 0))
        y += a * np.sin(ph + .7 * i) * np.exp(-t / d)
    if click:
        c = rng.standard_normal(n) * np.exp(-t / .0025); b, a = signal.butter(2, [600, 6000], 'band', fs=SR)
        y += click * signal.lfilter(b, a, c)
    return y * np.minimum(1, t / att) * np.minimum(1, (dur - t) / .01)


def ks(f, dur, vel, rng, damp=.5, t60=3., pick=.18, body=((190, 5, 2), (430, 4, 3), (900, 3, 2)), soft=5000):
    """Karplus-Strong 撥弦：雙弦微失諧、撥弦位置梳狀、箱體共鳴。"""
    n = int(dur * SR); out = np.zeros(n)
    for det, g in ((1., 1.), (1.0016, .55)):
        per = SR / (f * det); N = int(per - 1.); fr = per - 1. - N
        g60 = 10 ** (-3 * per / SR / t60)
        fir = np.convolve([damp / 2, 1 - damp, damp / 2], [1 - fr, fr]) * g60
        a = np.zeros(N + 5); a[0] = 1; a[N:N + 4] = -fir
        ex = np.zeros(n); m = int(per)
        burst = rng.uniform(-1, 1, m); b0, a0 = signal.butter(1, min(soft * (.35 + .65 * vel), 20000), fs=SR)
        burst = signal.lfilter(b0, a0, burst); burst -= burst.mean(); ex[:m] = burst
        k = max(1, int(per * pick)); ex[k:] -= ex[:-k].copy() * .9
        out += g * signal.lfilter([1], a, ex)
    for fc, gd, q in body: out = peak(out, fc, gd, q)
    t = np.arange(n) / SR
    return out * np.minimum(1, (dur - t) / .03)


def peak(x, fc, gain, q=1.):
    A = 10 ** (gain / 40); w = 2 * np.pi * fc / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return signal.lfilter(b / a[0], a / a[0], x, axis=0)


def syn(name, p, dur, v, rng):
    """v: 0–1 力度。名稱對應樂器。"""
    f = hz(p); br = .35 + .65 * v
    if name == 'tick':      # 錶芯：小而乾的木質／黃銅顆粒，非正弦蜂鳴
        return v * modal(f, [1, 1.62, 2.71, 4.1], [1, .6 * br, .35 * br, .2 * br], [.016, .011, .007, .004], .09, click=.35, rng=rng)
    if name == 'woodbar':   # 調音木條 1:4:9.5
        return v * modal(f, [1, 3.98, 9.4, 15.8], [1, .32 * br, .12 * br * br, .05 * br], [.26 * (300 / f) ** .4, .07, .03, .015], .9, click=.10 * br, rng=rng)
    if name == 'knock':     # 低音木箱敲擊，乾短、貼耳
        return v * modal(f, [1, 1.51, 2.42, 3.87, 6.2], [1, .6, .4 * br, .28 * br, .14 * br], [.085, .055, .035, .022, .012], .3, click=.30 * br, rng=rng, drop=1.5)
    if name == 'bamboo':    # 竹筒
        return v * modal(f, [1, 2.02, 2.91, 5.3, 8.2], [1, .35, .30 * br, .16 * br, .07 * br], [.15, .08, .06, .03, .015], .6, click=.22 * br, rng=rng)
    if name == 'shard':     # 碎金屬片，短
        r = np.array([1, 1.483, 2.117, 2.93, 3.71, 4.87]) * (1 + .012 * rng.standard_normal(6))
        return v * modal(f, r, [1, .8, .62 * br, .45 * br, .3 * br, .2 * br], [.16, .11, .085, .06, .04, .03], .7, att=.0015, click=.12, rng=rng)
    if name == 'hull':      # 壓扁車殼：低沉、有體積，起音放軟，避免爆破感
        y = modal(f, [1, 1.47, 2.09, 2.76, 3.9, 5.2, 7.1], [1, .62, .5, .34 * br, .24 * br, .15 * br, .08 * br],
                  [.75, .5, .4, .3, .2, .13, .08], 2.4, att=.006, click=.05, rng=rng, drop=1.)
        return v * np.tanh(1.4 * y) / 1.4
    if name == 'press':     # 壓機：木砧＋鐵床的重音，慢起音
        y = modal(f, [1, 1.5, 2.02, 3.1, 4.6, 6.4], [1, .55, .5, .3 * br, .2 * br, .1 * br], [.32, .24, .18, .11, .07, .04], 1.2, att=.009, click=.04, rng=rng, drop=2.)
        return v * np.tanh(1.6 * y) / 1.6
    if name == 'lathe':     # 車床：悶撥金屬弦＋細刮擦，規律 16 分
        y = ks(f, .30, v, rng, damp=.72, t60=.22, pick=.3, body=((520, 5, 2), (1500, 4, 2)), soft=3600)
        t = np.arange(len(y)) / SR; nz = rng.standard_normal(len(y)) * np.exp(-t / .028)
        b, a = signal.butter(2, [1500, 5200], 'band', fs=SR); nz = signal.lfilter(b, a, nz)
        return v * (y / (np.abs(y).max() + 1e-9) + .30 * br * nz * np.minimum(1, t / .004))
    if name == 'mute':      # 悶音撥弦
        y = ks(f, .5, v, rng, damp=.6, t60=.42, pick=.22, body=((260, 4, 1.5), (780, 4, 2)), soft=4200)
        return v * y / (np.abs(y).max() + 1e-9)
    if name == 'ruan':      # 低阮：圓、箱體中低頻厚
        y = ks(f, min(dur + 1.1, 3.2), v, rng, damp=.46, t60=2.1, pick=.2, body=((165, 5, 1.6), (380, 5, 2.2), (820, 4, 2.2), (2600, -4, 1)), soft=5200)
        return v * y / (np.abs(y).max() + 1e-9)
    if name == 'glass':     # 玻璃／水珠，軟槌
        return v * modal(f, [1, 2.32, 4.25, 6.63], [1, .22 * br, .09 * br, .03 * br], [.9 * (700 / f) ** .5, .35, .16, .07], 2.2, att=.004)
    if name == 'pipe':      # 閉管：奇次泛音＋窄帶空氣，慢起
        n = int((dur + .7) * SR); t = np.arange(n) / SR; y = np.zeros(n)
        vib = .0022 * np.sin(2 * np.pi * 4.3 * t + rng.uniform(0, 6)) * np.clip((t - .5) / .8, 0, 1)
        ph = 2 * np.pi * f * np.cumsum(1 + vib) / SR
        for k, a in ((1, 1.), (3, .30), (5, .13 * br), (7, .05 * br), (2, .06)): y += a * np.sin(k * ph)
        nz = rng.standard_normal(n); air = 0
        for k, a in ((1, 1.), (3, .8), (5, .5)):
            b, aa = signal.iirpeak(f * k, 9 * k ** .5, fs=SR); air = air + a * signal.lfilter(b, aa, nz)
        y += .55 * air
        env = np.minimum(1, t / .11) ** 1.4 * np.where(t < dur, 1, np.exp(-(t - dur) / .14))
        return v * y * env * np.minimum(1, (n / SR - t) / .02)
    if name == 'chiff':     # 瓶口起奏氣流：有音高的短噪音，跟著音符，不成呼吸聲
        n = int(.16 * SR); t = np.arange(n) / SR; nz = rng.standard_normal(n); y = 0
        for k, a in ((1, .7), (2, 1.), (3, .6), (5, .4)):
            b, aa = signal.iirpeak(min(f * k, 15000), 7, fs=SR); y = y + a * signal.lfilter(b, aa, nz)
        return v * y * np.minimum(1, t / .012) * np.exp(-t / .035)
    if name == 'brush':     # 刷過窗格：帶玻璃格子顆粒的長刷
        n = int(max(dur, .15) * SR); t = np.arange(n) / SR; x = t / t[-1]; nz = rng.standard_normal(n)
        lo = signal.lfilter(*signal.butter(2, [900, 2600], 'band', fs=SR), nz)
        hi = signal.lfilter(*signal.butter(2, [2600, 7500], 'band', fs=SR), nz)
        grain = .72 + .28 * np.sin(2 * np.pi * (11 * x + 4 * x * x) * max(dur, .3))
        return v * (lo * (1 - x) + .8 * hi * x) * np.sin(np.pi * x ** .75) ** 1.5 * grain
    if name == 'frame':     # 框鼓：圓鈍，不作腳步或爆聲
        y = modal(f, [1, 1.59, 2.14, 2.65, 3.6], [1, .5, .34, .22 * br, .12 * br], [.30, .17, .12, .08, .05], .9, att=.004, click=.05, rng=rng, drop=2.)
        return v * y
    if name == 'rail':      # 遠處輪軌：低而悶的雙擊
        return v * modal(f, [1, 1.7, 2.6, 4.1, 5.9], [1, .6, .42, .25, .12], [.12, .09, .06, .04, .03], .45, att=.007, rng=rng, drop=1.)
    raise KeyError(name)


# ───────────────────────── 質地床（週期性） ─────────────────────────
def pnoise(L, rng, shape):
    """週期噪音：shape(f)→振幅。"""
    F = np.fft.rfftfreq(L, 1 / SR); n = len(F)
    X = (rng.standard_normal(n) + 1j * rng.standard_normal(n)) * shape(F); X[0] = 0
    y = irfft(X, L); return y / (np.sqrt(np.mean(y ** 2)) + 1e-12)


def tube_bed(trk, events, rng, bw=2.2, airbw=26., air=.35, odd=(1, .5, .3, .14, .07)):
    """管腔：每個音高一條奇次共鳴的窄帶噪音流，音符只控制其緩慢開合。events=(拍,長,音,力度0–1,左右)"""
    L = trk.L; out = np.zeros((L, 2)); by = {}
    for e in events: by.setdefault(P(e[2]), []).append(e)
    for p, ev in by.items():
        f0 = hz(p)
        def shp(F, b):
            y = np.zeros_like(F)
            for i, a in enumerate(odd):
                fc = f0 * (2 * i + 1); w = b * (1 + .5 * i); y += a / np.sqrt(1 + ((F - fc) / w) ** 2) ** 3 / np.sqrt(w)
            return y
        def both(F):                             # 窄帶音核＋較寬空氣，合成單一頻譜形狀
            lo, hi = shp(F, bw), shp(F, airbw); return np.sqrt((lo / np.linalg.norm(lo)) ** 2 + (air * hi / np.linalg.norm(hi)) ** 2)
        for c in (0, 1):
            y = pnoise(L, rng, both)
            env = np.zeros(L)
            for (b, d, _, v, pan) in ev:
                n = int(d * trk.beat); w = np.sin(np.pi * np.arange(n) / n) ** 1.2 * v
                g = np.sqrt(.5 * (1 + (pan if c else -pan)))
                env[(int(b * trk.beat) + np.arange(n)) % L] += w * g
            out[:, c] += y * env
    return out


def noise_bed(trk, rng, shape, env=None):
    L = trk.L; a = pnoise(L, rng, shape); b = pnoise(L, rng, shape); c = pnoise(L, rng, shape)
    y = np.stack([.7 * a + .7 * b, .7 * a + .7 * c], 1)
    if env is not None: y *= env(np.arange(L) / trk.beat)[:, None]
    return y


# ───────────────────────── 取樣音源 ─────────────────────────
class Fluid:
    def __init__(s):
        l = s.l = ctypes.CDLL(ctypes.util.find_library('fluidsynth') or 'libfluidsynth.so.3')
        v = ctypes.c_void_p
        for f, r, a in (('new_fluid_settings', v, []), ('new_fluid_synth', v, [v]),
                        ('fluid_settings_setnum', int, [v, ctypes.c_char_p, ctypes.c_double]),
                        ('fluid_settings_setint', int, [v, ctypes.c_char_p, ctypes.c_int]),
                        ('fluid_synth_sfload', int, [v, ctypes.c_char_p, ctypes.c_int]),
                        ('fluid_synth_program_select', int, [v] + [ctypes.c_int] * 4),
                        ('fluid_synth_noteon', int, [v] + [ctypes.c_int] * 3), ('fluid_synth_noteoff', int, [v] + [ctypes.c_int] * 2),
                        ('fluid_synth_cc', int, [v] + [ctypes.c_int] * 3), ('fluid_synth_pitch_bend', int, [v] + [ctypes.c_int] * 2),
                        ('fluid_synth_pitch_wheel_sens', int, [v] + [ctypes.c_int] * 2), ('fluid_synth_system_reset', int, [v]),
                        ('fluid_synth_set_interp_method', int, [v, ctypes.c_int, ctypes.c_int]),
                        ('fluid_synth_write_float', int, [v, ctypes.c_int, v, ctypes.c_int, ctypes.c_int, v, ctypes.c_int, ctypes.c_int])):
            g = getattr(l, f); g.restype = ctypes.c_int if r is int else r; g.argtypes = a
        st = l.new_fluid_settings()
        l.fluid_settings_setnum(st, b'synth.sample-rate', float(SR)); l.fluid_settings_setnum(st, b'synth.gain', .4)
        for k, x in ((b'synth.reverb.active', 0), (b'synth.chorus.active', 0), (b'synth.polyphony', 256), (b'synth.dynamic-sample-loading', 1)):
            l.fluid_settings_setint(st, k, x)
        s.st = st; s.y = l.new_fluid_synth(st); s.id = {}
        l.fluid_synth_set_interp_method(s.y, -1, 7)

    def close(s):
        for f, x in ((s.l.delete_fluid_synth, s.y), (s.l.delete_fluid_settings, s.st)): f.restype = None; f.argtypes = [ctypes.c_void_p]; f(x)

    def render(s, inst, ev, n):
        """ev: [(sample, kind, a, b)] → (n,2)"""
        l, y = s.l, s.y; sf, bank, prog = inst
        if sf not in s.id: s.id[sf] = l.fluid_synth_sfload(y, SF[sf].encode(), 0)
        l.fluid_synth_system_reset(y); want = n; n += -n % 64      # 補滿 64-sample 區塊，否則殘塊會讓下一聲部的時間隨工作順序漂移
        assert l.fluid_synth_program_select(y, 0, s.id[sf], bank, prog) == 0, inst
        l.fluid_synth_pitch_wheel_sens(y, 0, 12); l.fluid_synth_cc(y, 0, 7, 100); l.fluid_synth_cc(y, 0, 11, 110)
        buf = np.zeros((n, 2), np.float32); pos = 0; base = buf.ctypes.data
        def adv(to):
            nonlocal pos
            while pos < to:
                m = min(to - pos, 8192); q = ctypes.c_void_p(base + pos * 8)
                l.fluid_synth_write_float(y, m, q, 0, 2, q, 1, 2); pos += m
        for t, k, a, b in sorted(ev, key=lambda e: (e[0], e[1])):
            adv(min(int(t), n))
            if k == 0: l.fluid_synth_noteoff(y, 0, a)
            elif k == 1: l.fluid_synth_cc(y, 0, 11, a)
            elif k == 2: l.fluid_synth_pitch_bend(y, 0, int(np.clip(8192 + a / 12 * 8192, 0, 16383)))
            else: l.fluid_synth_noteon(y, 0, a, b)
        adv(n); return buf[:want].astype(np.float64)


# ───────────────────────── 空間 ─────────────────────────
ROOMS = {  # RT60（低,中,高）、前延遲、早期反射、總亮度
    'pump': dict(rt=(3.2, 2.5, .9), pre=.024, er=(.017, .031, .047, .071, .096), lp=5200),
    'works': dict(rt=(1.9, 1.5, .7), pre=.014, er=(.011, .019, .028, .043, .062), lp=6500),
    'green': dict(rt=(1.1, 1.3, .9), pre=.009, er=(.006, .011, .017, .026, .037), lp=9000),
    'yard': dict(rt=(1.0, 1.1, .6), pre=.035, er=(.038, .083, .127, .19), lp=5500),
    'platform': dict(rt=(2.6, 2.1, .8), pre=.022, er=(.015, .029, .052, .088, .13), lp=5800),
    'tea': dict(rt=(2.4, 2.3, 1.1), pre=.045, er=(.041, .097, .163, .27), lp=6800),
}


def ir(room):
    r = ROOMS[room]; rng = seed('ir', room); n = int(max(r['rt']) * 1.25 * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    com = rng.standard_normal(n)
    for c in (0, 1):
        nz = .45 * com + .89 * rng.standard_normal(n); y = 0
        for (lo, hi), rt, g in zip(((60, 350), (350, 2500), (2500, r['lp'] * 1.4)), r['rt'], (.8, 1., .55)):
            y = y + g * signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), nz) * 10 ** (-3 * t / rt)
        y *= np.minimum(1, t / .03); p = int(r['pre'] * SR); y = np.concatenate([np.zeros(p), y])[:n]
        y /= np.sqrt(np.sum(y ** 2))
        for i, e in enumerate(r['er']):
            k = int(e * SR * (1 + .07 * (c if i % 2 else -c))); y[k] += .32 * .72 ** i * (1 if i % 2 == c else .75)
        out[:, c] = signal.sosfilt(signal.butter(1, r['lp'], fs=SR, output='sos'), y)
        out[int(n - .05 * SR):, c] *= np.linspace(1, 0, n - int(n - .05 * SR))
    return out / np.sqrt(np.sum(out ** 2) / 2)


def conv(x, h):
    n = next_fast_len(len(x) + len(h)); return irfft(rfft(x, n, axis=0) * rfft(h, n, axis=0), n, axis=0)[:len(x)]


def floor(x):
    """−240 dB 底噪，防止濾波器落入 denormal 而慢百倍；遠低於 24-bit。"""
    return x + 1e-12 * np.random.default_rng(0).standard_normal(len(x))[:, None]


def kweight(x):
    x = floor(x); y = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    return signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)


def lufs(x, gate=True):
    y = kweight(x); h = SR // 10; n = len(y) // h
    p = (y[:n * h] ** 2).reshape(n, h, -1).mean(1).sum(1); c = np.cumsum(np.r_[0, p]); b = (c[4:] - c[:-4]) / 4
    b = b[b > 10 ** ((-70 + .691) / 10)]
    if not len(b): return -99.
    if gate: b = b[b > b.mean() * .1]
    return -.691 + 10 * np.log10(b.mean())


def mastering_curve(n):
    """線性、零相位：30 Hz 以下收掉；中央聲像在 1.3–3.8 kHz 退 3 dB 留給現場音效。回傳 (mid, side)"""
    F = np.fft.rfftfreq(n, 1 / SR); hp = 1 / np.sqrt(1 + (32 / np.maximum(F, 1e-3)) ** 6)
    air = 1 / np.sqrt(1 + (F / 17500) ** 8)
    dip = 1 - (1 - db(-3)) * np.exp(-.5 * (np.log2(np.maximum(F, 1) / 2200) / .75) ** 2)
    return hp * air * dip, hp * air


def master_eq(x):
    M, S = mastering_curve(len(x)); X = rfft(x, axis=0); m, s = (X[:, 0] + X[:, 1]) / 2 * M, (X[:, 0] - X[:, 1]) / 2 * S
    return irfft(np.stack([m + s, m - s], 1), len(x), axis=0)


def wrap(x, L):
    y = x[PRE:PRE + L].copy(); y[-PRE:] += x[:PRE]; t = x[PRE + L:]; y[:len(t)] += t; return y


def place(x, pan, width):
    m, s = x.mean(1), (x[:, 0] - x[:, 1]) / 2 * width; a = (pan + 1) * np.pi / 4
    return np.stack([(m + s) * np.cos(a), (m - s) * np.sin(a)], 1) * np.sqrt(2)


def auto_curve(auto, trk, idx):
    """auto=[(小節, dB)…]，首尾相接。"""
    if not auto: return None
    b = idx / (4 * trk.beat) + 1; xs = [a for a, _ in auto]; ys = [g for _, g in auto]
    return db(np.interp((b - 1) % trk.bars + 1, xs + [xs[0] + trk.bars], ys + [ys[0]], period=None))


_fl = None
def render_part(trk, p):
    global _fl
    n = PRE + trk.L + TAIL; B = trk.beat; el = EARLY.get(p.inst, 0) * SR // 1000; buf = np.zeros((n, 2)); rng = p.rng
    if isinstance(p.inst, tuple):
        _fl = Fluid(); ev = []                  # 每聲部用全新合成器：不留任何前一聲部的狀態，重渲染才會位元一致
        for (b, d, q, v) in p.notes:
            t = PRE - el + b * B + rng.normal(0, p.human) * SR / 1000; vv = int(np.clip(v + rng.normal(0, p.vhuman), 8, 122))
            ev += [(t, 3, q, vv), (t + max(d * B, 600) - 40 + (el if d < 1 else 0), 0, q, 0)]
        ev += [(PRE + b * B, 1, c, 0) for b, c in p.ccs] + [(PRE + b * B, 2, s, 0) for b, s in p.bends]
        buf = _fl.render(p.inst, ev, n); _fl.close(); _fl = None
    else:
        cache = {}
        for i, (b, d, q, v) in enumerate(p.notes):
            vv = np.clip(v + rng.normal(0, p.vhuman), 8, 122); key = (q, round(d, 2), int(vv) // 8, i % 3)
            if key not in cache:
                x = syn(p.inst, q, d * B / SR, (key[2] * 8 + 4) / 127, rng); cache[key] = x
            x = cache[key]; t = int(PRE + b * B + rng.normal(0, p.human) * SR / 1000)
            buf[t:t + len(x)] += x[:n - t, None]
    buf = floor(buf)
    if p.hp: buf = signal.sosfilt(signal.butter(2, p.hp, 'high', fs=SR, output='sos'), buf, axis=0)
    if p.lp: buf = signal.sosfilt(signal.butter(2, p.lp, fs=SR, output='sos'), buf, axis=0)
    for f, g, q in p.peaks: buf = peak(buf, f, g, q)
    if p.sat:                                    # 小喇叭可辨：低音補諧波
        k = p.sat / (np.percentile(np.abs(buf), 99.7) + 1e-9); buf = np.tanh(buf * k) / k
    buf = place(buf, p.pan, p.width); buf *= db(p.lvl - lufs(buf))
    pk = np.abs(buf).max(); lim = db(p.lim if p.lim is not None else -9.)
    if pk > lim:                                 # 單聲部軟頂，只碰尖端
        a = np.abs(buf); th = lim * .6; buf = np.where(a > th, np.sign(buf) * (th + (lim - th) * np.tanh((a - th) / (lim - th))), buf)
    c = auto_curve(p.auto, trk, np.arange(n) - PRE)
    if c is not None: buf *= c[:, None]
    return buf


def render(trk, stems=None):
    """回傳 {分軌: 循環段(L,2)}, {分軌: 含前置與尾音的線性段}。"""
    L = trk.L; h = ir(trk.room); loops, lin = {}, {}
    for st in stems or trk.stems:
        dry = np.zeros((PRE + L + TAIL, 2)); send = np.zeros_like(dry)
        for p in (q for q in trk.parts if q.stem == st):
            if not p.notes: raise ValueError(f'{trk.id}/{p.name} 沒有音符')
            x = render_part(trk, p); d = p.dist
            if d > .3:
                x = signal.sosfilt(signal.butter(1, 15000 * (1 - d) ** 1.4 + 2200, fs=SR, output='sos'), x, axis=0)
            dry += x * (1 - .72 * d); send += x * (.03 + .85 * d)
        x = dry + conv(send, h); lo = wrap(x, L)
        for b in (b for b in trk.beds if b['stem'] == st):
            y = b['fn'](trk, seed(trk.id, b['name'])); y = place(y, b['pan'], b['width']); y *= db(b['lvl'] - lufs(y))
            c = auto_curve(b['auto'], trk, np.arange(L))
            if c is not None: y *= c[:, None]
            H = np.zeros((L, 2)); H[:len(h)] = h
            y = y * (1 - .5 * b['rev']) + irfft(rfft(y, axis=0) * rfft(H, axis=0), L, axis=0) * b['rev']
            lo += y; idx = np.arange(len(x)) - PRE
            fade = np.clip(idx / (2 * trk.beat), 0, 1) * np.clip((L + 1.5 * SR - idx) / (1.5 * SR), 0, 1)
            x += y[idx % L] * (np.sin(np.pi / 2 * fade) ** 2)[:, None]
        loops[st] = master_eq(lo); lin[st] = x.astype(np.float32)
    return loops, lin


# ───────────────────────── 檔案 ─────────────────────────
def write_wav(path, x, loop=None):
    """24-bit PCM WAV；loop=(起,訖) 寫入 smpl 區塊（訖為含尾，標準定義）。"""
    q = np.clip(np.round(x * 8388607), -8388608, 8388607).astype('<i4')
    raw = q.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes(); raw += b'\0' * (len(raw) % 2)
    ex = b''
    if loop:
        ex = b'smpl' + struct.pack('<I9I6I', 60, 0, 0, round(1e9 / SR), 60, 0, 0, 0, 1, 0, 0, 0, loop[0], loop[1] - 1, 0, 0)
    with open(path, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', 36 + len(ex) + len(raw)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 6, 6, 24))
        f.write(ex + b'data' + struct.pack('<I', len(raw)) + raw)


def read_wav(path):
    d = open(path, 'rb').read(); i = 12
    while d[i:i + 4] != b'data': i += 8 + struct.unpack('<I', d[i + 4:i + 8])[0]
    n = struct.unpack('<I', d[i + 4:i + 8])[0]; a = np.frombuffer(d, np.uint8, n, i + 8).reshape(-1, 3)
    v = np.zeros((len(a), 4), np.uint8); v[:, 1:] = a; return (v.view('<i4').reshape(-1, 2) >> 8) / 8388607


GMSYN = dict(tick=115, woodbar=12, knock=117, bamboo=12, shard=14, hull=47, press=116, lathe=28, mute=28, ruan=24,
             glass=8, pipe=75, chiff=121, brush=126, frame=116, rail=117)
def write_midi(trk, path):
    """工程用 MIDI：拍格對齊、未加人味偏移；自製音源以最接近的 GM 音色代掛。"""
    D = 960
    def vl(n):
        assert n >= 0; o = [n & 127]; n >>= 7
        while n: o.insert(0, n & 127 | 128); n >>= 7
        return bytes(o)
    def chunk(ev):
        ev.sort(key=lambda e: (e[0], e[1])); o = b''; t = 0
        for a, _, m in ev: o += vl(a - t) + m; t = a
        o += vl(max(0, trk.bars * 4 * D - t)) + b'\xff\x2f\0'; return b'MTrk' + struct.pack('>I', len(o)) + o
    us = round(trk.beat / SR * 1e6)
    tr = [chunk([(0, 0, b'\xff\x51\x03' + us.to_bytes(3, 'big')), (0, 0, b'\xff\x58\x04\x04\x02\x18\x08'),
                 (0, 0, b'\xff\x06' + vl(9) + b'LoopStart'), (trk.bars * 4 * D, 0, b'\xff\x06' + vl(7) + b'LoopEnd')])]
    for i, p in enumerate(trk.parts):
        c = i % 15; c += c >= 9; nm = f'{p.stem}/{p.name}'.encode(); g = p.inst[2] if isinstance(p.inst, tuple) else GMSYN[p.inst]
        ev = [(0, 0, b'\xff\x03' + vl(len(nm)) + nm), (0, 1, bytes([0xC0 | c, g])), (0, 1, bytes([0xB0 | c, 101, 0])),
              (0, 1, bytes([0xB0 | c, 100, 0])), (0, 1, bytes([0xB0 | c, 6, 12]))]
        for b, d, q, v in p.notes:
            ev += [(round(b * D), 3, bytes([0x90 | c, q, v])), (round(min(b + d, trk.bars * 4) * D) - 1, 2, bytes([0x80 | c, q, 0]))]
        ev += [(round(b * D), 2, bytes([0xB0 | c, 11, x])) for b, x in p.ccs if b <= trk.bars * 4]
        for b, x in p.bends:
            if b > trk.bars * 4: continue
            w = int(np.clip(8192 + x / 12 * 8192, 0, 16383)); ev.append((round(b * D), 2, bytes([0xE0 | c, w & 127, w >> 7])))
        tr.append(chunk(ev))
    open(path, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 1, len(tr), D) + b''.join(tr))
