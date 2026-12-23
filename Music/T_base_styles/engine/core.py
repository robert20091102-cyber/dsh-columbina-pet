"""離線算譜引擎：音符 → (SoundFont 取樣 | 自寫合成) → 分軌 → 分層 → 環形循環。
所有運算都是固定亂數種子，同一份程式每次輸出相同。"""
import os, re, hashlib, subprocess, tempfile, zlib
import numpy as np, mido, pyloudnorm, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, sosfiltfilt

SR = 48000
PRE = 0.5            # 每軌算譜前留 0.5 秒，容納提早的人性化起音
TAIL = 7.0
SF2 = os.environ.get('T_SF2', '/usr/share/sounds/sf2/MuseScore_General_Full.sf2')
CACHE = os.environ.get('T_CACHE', os.path.join(tempfile.gettempdir(), 'T_base_cache'))
os.makedirs(CACHE, exist_ok=True)

_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def P(s):
    if isinstance(s, (int, float, np.integer)): return s
    m = re.fullmatch(r'([A-G])([#b]*)(-?\d)', s)
    if not m: raise ValueError(s)
    return _N[m[1]] + m[2].count('#') - m[2].count('b') + 12 * (int(m[3]) + 1)
def hz(p): return 440.0 * 2 ** ((p - 69) / 12)
def db(x): return 10 ** (x / 20)
def seed(*a): return np.random.default_rng(zlib.crc32(repr(a).encode()))

def filt(x, kind, fc, order=2):
    return sosfilt(butter(order, fc, kind, fs=SR, output='sos'), x, axis=0)

def peak_eq(x, f, gain, q):
    A = 10 ** (gain / 40); w = 2 * np.pi * f / SR; a = np.sin(w) / (2 * q); c = np.cos(w)
    b = np.array([1 + a * A, -2 * c, 1 - a * A]); d = np.array([1 + a / A, -2 * c, 1 - a / A])
    return sosfilt(np.r_[b / d[0], d / d[0]][None], x, axis=0)

def lufs(x):
    if len(x) < SR // 2: x = np.pad(x, ((0, SR // 2 - len(x)), (0, 0)))
    v = pyloudnorm.Meter(SR).integrated_loudness(x)
    return v if np.isfinite(v) else -90.0

def st_max(x, win=3.0):
    """短期響度最大值（3 秒窗）。"""
    n = int(win * SR); h = SR // 2
    m = pyloudnorm.Meter(SR, block_size=0.4)
    return max(lufs(x[i:i + n]) for i in range(0, max(1, len(x) - n + 1), h))

def true_peak(x):
    from scipy.signal import resample_poly
    return 20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=0))) + 1e-9)

def make_ir(sd, rt=(1.6, 1.3, 0.7), pre=0.018, early=0.5):
    """三頻段衰減的殘響脈衝；左右不相關，寬而不佔正中央。"""
    r = seed('ir', sd); n = int((max(rt) * 1.1 + 0.1) * SR); t = np.arange(n) / SR
    out = np.zeros((n, 2))
    bands = [('lowpass', 350), ('bandpass', (350, 3500)), ('highpass', 3500)]
    for (k, fc), rr in zip(bands, rt):
        nz = filt(r.standard_normal((n, 2)), k, fc)
        out += nz * (10 ** (-3 * t / rr))[:, None]
    out *= np.minimum(1, t / 0.012)[:, None]
    out /= np.sqrt((out ** 2).sum(0)).mean()
    for _ in range(9):
        i = int(r.uniform(0.004, 0.055) * SR); out[i, r.integers(2)] += early * r.uniform(.15, .4) * r.choice([-1, 1])
    p = int(pre * SR)
    return np.vstack([np.zeros((p, 2)), out]) * 0.7

class Note:
    __slots__ = ('b', 'd', 'p', 'v', 'o')
    def __init__(s, b, d, p, v, o): s.b, s.d, s.p, s.v, s.o = b, d, p, v, o

class Part:
    def __init__(s, form, name, inst, lvl=-24, pan=0., send=-14, layer='L1', width=.7, hp=None, lp=None,
                 hum=6, vh=5, eq=None, tr=0, detune=None, post=None, pk=-7.0):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.notes = []; s.ex = []; s.auto = []
    def n(s, b, d, p, v=80, **o):
        for q in ([p] if not isinstance(p, (list, tuple)) else p): s.notes.append(Note(b, d, P(q), v, o))
        return s
    def seq(s, b, txt, v=80, leg=.95, **o):
        """字串記譜：'D4/1.5 A4/.5:60 r/1 D3+A3/2'；回傳結束拍。"""
        for tok in txt.split():
            m = re.fullmatch(r'([^/]+)/([\d.]+)(?::(\d+))?', tok); d = float(m[2])
            if m[1] != 'r': s.n(b, d * leg, m[1].split('+'), int(m[3]) if m[3] else v, **o)
            b += d
        return b
    def hits(s, b, pos, d=.2, p=60, v=80, **o):
        for x in pos:
            if isinstance(x, tuple): s.n(b + x[0], d, x[2] if len(x) > 2 else p, x[1], **o)
            else: s.n(b + x, d, p, v, **o)
        return s
    def expr(s, *pts): s.ex += pts; return s          # (拍, 0..127) 線性內插的力度表情
    def fade(s, *pts): s.auto += pts; return s        # (拍, dB) 線性內插的音量自動化

class Form:
    """一個可算譜的段落。loop=True 時尾音折回開頭，可無縫循環。"""
    def __init__(s, trk, beats, loop=True, tag='loop', tail=TAIL):
        s.trk, s.beats, s.loop, s.tag, s.tail, s.parts, s.cues = trk, beats, loop, tag, tail, {}, []
    def part(s, name, *a, **k):
        if name not in s.parts: s.parts[name] = Part(s, name, *a, **k)
        return s.parts[name]
    def cue(s, beat, txt): s.cues.append((beat, txt))
    @property
    def spb(s): return 60 / s.trk['bpm']
    def sw(s, b):
        """八分微搖擺：只移動反拍，不動正拍。"""
        r = s.trk.get('swing', .5)
        if r == .5: return b
        i = np.floor(b); f = b - i
        return i + (f / .5 * r if f < .5 else r + (f - .5) / .5 * (1 - r))
    def n(s): return int(round(s.beats * s.spb * SR))

    # ---- 單軌 ----
    def _render_part(s, p):
        N = s.n(); tot = int(PRE * SR) + N + int(s.tail * SR); r = seed(s.trk['id'], p.name)
        ev = []
        for x in sorted(p.notes, key=lambda x: (x.b, x.p)):
            t0 = s.sw(x.b) * s.spb; t1 = s.sw(x.b + x.d) * s.spb
            j = float(np.clip(r.normal(0, p.hum / 2000), -.012, .012)) if not x.o.get('tight') else 0
            ev.append((max(-PRE + .01, t0 + j) + PRE, max(.03, t1 - t0), x.p + p.tr, int(np.clip(x.v + r.normal(0, p.vh / 2), 8, 127)), x.o))
        if not ev: return np.zeros((tot, 2))
        if isinstance(p.inst, tuple): y = s._sf(p, ev, tot)
        else:
            y = np.zeros((tot + SR * 4, 2))
            for i, (t, d, pi, v, o) in enumerate(ev):
                a = p.inst(hz(pi), d, v / 127, seed(s.trk['id'], p.name, i), **{k: q for k, q in o.items() if k != 'tight'})
                if a.ndim == 1: a = np.repeat(a[:, None], 2, 1)
                i0 = int(t * SR); m = min(len(a), len(y) - i0); y[i0:i0 + m] += a[:m]
            y = y[:tot]
        f = min(SR // 2, tot); y[-f:] *= np.linspace(1, 0, f)[:, None]
        return y

    def _sf(s, p, ev, tot):
        kind, bank, prog = p.inst[:3]; rate = p.inst[3] if len(p.inst) > 3 else 1  # rate=.5：高八度取樣放慢一倍，做更大的管體
        mf = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mf.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=1000000)); E = []; drum = bank == 128
        chans = [9] if drum else [c for c in range(16) if c != 9]; shift = 12 * np.log2(1 / rate)
        use = {}; expr17 = (17 <= bank <= 18) or bank in (21, 26, 31, 41, 51)
        def ch(pitch, i, o):
            if drum: return 9
            if p.detune: return chans[int(pitch) % 12]
            if 'bend' in o: return chans[1 + i % 13]
            return chans[0]
        chset = sorted({ch(e[2], i, e[4]) for i, e in enumerate(ev)})
        for c in chset:
            if not drum: E.append((0, 0, mido.Message('control_change', channel=c, control=0, value=bank)))
            E.append((0, 1, mido.Message('program_change', channel=c, program=prog)))
            for cc, v in ((101, 0), (100, 0), (6, 12), (38, 0), (7, 110), (91, 0), (93, 0), (11, 127), (2, 90)):
                E.append((0, 2, mido.Message('control_change', channel=c, control=cc, value=v)))
        bv = lambda st: int(np.clip(st / 12 * 8192, -8192, 8191))
        if p.ex:
            pts = sorted(p.ex); bs = [(q[0] * s.spb + PRE) for q in pts]; vs = [q[1] for q in pts]
            for t in np.arange(0, tot / SR, .04):
                v = int(np.clip(np.interp(t, bs, vs), 1, 127))
                for c in chset: E.append((t / rate * rate, 3, mido.Message('control_change', channel=c, control=2 if expr17 else 11, value=v)))
        for i, (t, d, pi, v, o) in enumerate(ev):
            c = ch(pi, i, o); q = pi + shift; k = int(round(q))
            if p.detune: E.append((max(0, t - .004), 4, mido.Message('pitchwheel', channel=c, pitch=bv(p.detune(int(pi)) / 100))))
            if 'bend' in o:
                bt = [a for a, _ in o['bend']]; bs_ = [a for _, a in o['bend']]
                for tt in np.arange(0, d, .01): E.append((t + tt, 4, mido.Message('pitchwheel', channel=c, pitch=bv(float(np.interp(tt, bt, bs_))))))
            E.append((t, 6, mido.Message('note_on', channel=c, note=k, velocity=v)))
            E.append((t + d, 5, mido.Message('note_off', channel=c, note=k, velocity=0)))
        E.append((tot / SR + .2, 9, None)); last = 0
        for t, _, m in sorted(E, key=lambda e: (round(e[0] * 1000 * rate), e[1])):
            tk = int(round(t * 1000 * rate)); 
            if m is None: tr.append(mido.MetaMessage('end_of_track', time=max(0, tk - last)))
            else: tr.append(m.copy(time=max(0, tk - last)))
            last = max(last, tk)
        import io; bio = io.BytesIO(); mf.save(file=bio); raw = bio.getvalue()
        h = hashlib.sha1(raw + os.path.basename(SF2).encode() + b'v1').hexdigest(); w = f'{CACHE}/{h}.npy'
        if not os.path.exists(w):
            mid = f'{CACHE}/{h}.{os.getpid()}.mid'; wav = mid + '.wav'; open(mid, 'wb').write(raw)
            subprocess.run(['fluidsynth', '-n', '-i', '-q', '-R', '0', '-C', '0', '-g', '0.5', '-r', str(SR), '-O', 'float', '-T', 'wav',
                            '-o', 'synth.dynamic-sample-loading=1', '-F', wav, SF2, mid], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            a, _ = sf.read(wav, dtype='float32', always_2d=True); os.remove(wav); os.remove(mid)
            np.save(w + f'.{os.getpid()}.npy', a); os.replace(w + f'.{os.getpid()}.npy', w)
        a = np.load(w).astype(float)
        if rate != 1:
            from scipy.signal import resample_poly
            a = resample_poly(a, int(round(1 / rate)), 1, axis=0)
        return np.vstack([a[:tot], np.zeros((max(0, tot - len(a)), 2))])

    def _curve(s, pts, tot):
        pts = sorted(pts); t = np.arange(tot) / SR - PRE
        return np.interp(t, [b * s.spb for b, _ in pts], [v for _, v in pts])

    def render(s, mid_dip=-3.5, only=None):
        """回傳 {分軌名: (n,2)}，已含殘響與中央讓位 EQ；全線性，分軌相加＝成品。"""
        N = s.n(); pre = int(PRE * SR); ir = make_ir(s.trk['id'], **s.trk.get('ir', {})); out = {}
        for p in s.parts.values():
            if only and p.name not in only: continue
            if not p.notes: continue
            y = s._render_part(p); tot = len(y)
            if p.hp: y = filt(y, 'highpass', p.hp)
            if p.lp: y = filt(y, 'lowpass', p.lp)
            for e in p.eq or []: y = peak_eq(y, *e)
            if p.post: y = p.post(y, s)
            m, sd = y.mean(1), (y[:, 0] - y[:, 1]) / 2 * p.width
            g = db(p.lvl - lufs(y))
            th = (p.pan + 1) * np.pi / 4; L, R = np.cos(th) * 2 ** .5, np.sin(th) * 2 ** .5
            y = np.stack([(m + sd) * L, (m - sd) * R], 1) * g
            c = db(p.pk); a = np.abs(y); y = np.where(a > c * .6, np.sign(y) * c * (.6 + .4 * np.tanh((a / c - .6) / .4)), y)   # 單軌起音軟削，免得成品要靠限幅器壓
            if p.auto: y *= db(s._curve(p.auto, tot))[:, None]
            if p.send > -60:
                w = np.stack([fftconvolve(y.mean(1) * .6 + y[:, c] * .4, ir[:, c])[:tot] for c in (0, 1)], 1)
                y = y + filt(w, 'highpass', 140) * db(p.send)
            mm = y.mean(1); sd = (y[:, 0] - y[:, 1]) / 2            # 正中央 2 kHz 附近讓給遊戲音效
            mm = peak_eq(mm, 2100, mid_dip, .7); sd = peak_eq(sd, 1900, 3.5, .5); y = np.stack([mm + sd, mm - sd], 1); y = filt(y, 'highpass', 30)
            if s.loop:
                z = y[pre:pre + N].copy(); z[-pre:] += y[:pre]
                tl = y[pre + N:]
                for i in range(0, len(tl), N): c = tl[i:i + N]; z[:len(c)] += c
            else: z = y[pre:]
            out[p.name] = z
        return out

    def midi(s, path):
        """匯出乾淨量化、每聲部一軌的 MIDI，可直接拖進任何 DAW。"""
        mf = mido.MidiFile(ticks_per_beat=480); t0 = mido.MidiTrack(); mf.tracks.append(t0)
        q = s.trk['bpm']; num, den = s.trk['sig']
        t0.append(mido.MetaMessage('track_name', name=f"{s.trk['id']} {s.tag}")); t0.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(q)))
        t0.append(mido.MetaMessage('time_signature', numerator=num, denominator=den)); l = 0
        for b, c in sorted(s.cues): t0.append(mido.MetaMessage('marker', text=c.encode('utf8').decode('latin1'), time=int(b * 480) - l)); l = int(b * 480)
        ci = 0
        for p in s.parts.values():
            if not p.notes: continue
            tr = mido.MidiTrack(); mf.tracks.append(tr); drum = isinstance(p.inst, tuple) and p.inst[1] == 128
            c = 9 if drum else [x for x in range(16) if x != 9][ci % 15]; ci += not drum
            tr.append(mido.MetaMessage('track_name', name=f'{p.layer} {p.name}'))
            if isinstance(p.inst, tuple):
                if not drum: tr.append(mido.Message('control_change', channel=c, control=0, value=p.inst[1]))
                tr.append(mido.Message('program_change', channel=c, program=p.inst[2]))
            else: tr.append(mido.MetaMessage('text', text='custom synth: ' + p.inst.__name__))
            E = []
            for x in p.notes:
                k = int(np.clip(round(x.p + p.tr), 0, 127)); a = int(round(s.sw(x.b) * 480)); e = max(a + 10, int(round(s.sw(x.b + x.d) * 480)))
                E += [(a, 1, mido.Message('note_on', channel=c, note=k, velocity=int(np.clip(x.v, 1, 127)))), (e, 0, mido.Message('note_off', channel=c, note=k))]
            l = 0
            for a, _, m in sorted(E, key=lambda e: e[:2]): tr.append(m.copy(time=max(0, a - l))); l = max(l, a)
        mf.save(path)

def limiter(x, ceil=-1.5, look=.004, rel=.09):
    """只給試聽成品用的透明限幅；分軌與遊戲循環不經過它。"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    from scipy.signal import resample_poly
    c = db(ceil); pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:len(x) * 4].reshape(-1, 4).max(1)
    n = int(look * SR); need = np.minimum(1, c / np.maximum(maximum_filter1d(pk, 2 * n + 1), 1e-9))
    g = uniform_filter1d(need, n); a = np.exp(-1 / (rel * SR)); from .synths import release
    return x * release(g, a)[:, None]
