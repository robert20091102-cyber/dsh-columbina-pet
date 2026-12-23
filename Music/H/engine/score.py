"""譜面、排程、混音、輸出、量測。所有時間以拍計；拍→sample 用整數化換算。"""
import numpy as np, json, os, subprocess, re, struct
from scipy import signal, fft
from synth import SR, note, ir, rng_of, SUST
NAMES = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def pit(s):
    m = re.match(r'^([A-G])([#b]*)(-?\d)$', s); return 12 * (int(m[3]) + 1) + NAMES[m[1]] + m[2].count('#') - m[2].count('b')
def P(s, at=0., vel=.6, tr=0):
    """'D4:1 A4:.5@.7 r:1 [G2,D3]:4 |' → [(beat, midi, dur, vel)]；| 會檢查是否落在小節線（bar=4）。"""
    out, t = [], 0.
    for tok in s.split():
        if tok == '|': assert abs(t / P.bar - round(t / P.bar)) < 1e-6, f'小節不滿 {t}: {s[:80]}'; continue
        v = vel
        if '@' in tok: tok, x = tok.split('@'); v = float(x)
        p, d = tok.rsplit(':', 1); d = float(d)
        if p != 'r':
            for q in p.strip('[]').split(','): out.append((at + t, pit(q) + tr, d, v))
        t += d
    P.end = at + t
    return out
P.bar = 4
def shift(ev, b, vel=1., tr=0): return [(t + b, m + tr, d, v * vel) for t, m, d, v in ev]
def cut(ev, a, b): return [e for e in ev if a <= e[0] < b]
def rep(ev, n, every): return [e for i in range(n) for e in shift(ev, i * every)]

class Part:
    """一個樂器聲部。late=固定延遲秒數；wob=手工誤差秒數；ring=延音倍數（撥、擊弦）。"""
    def __init__(s, inst, ev, gain=0., pan=0., room='room', wet=-14., ring=0., late=0., wob=.004, dry=0., lpf=None):
        s.__dict__.update(locals()); del s.__dict__['s']
class Piece:
    def __init__(s, bpm, bar=4): s.bpm, s.bar = bpm, bar
    def smp(s, beat): return int(round(beat * 60 * SR / s.bpm))

def render(pc, parts, beats, tail=6.5):
    """線性渲染（含尾音），立體聲。每件樂器獨立擺位後，依空間類型合併做一次捲積。"""
    n = pc.smp(beats) + int(tail * SR); out = np.zeros((n, 2), np.float32); rooms = {}
    for pi, p in enumerate(parts):
        b = np.zeros(n); r = rng_of(p.inst, pi, len(p.ev)); spb = 60 / pc.bpm
        for i, (t, m, d, v) in enumerate(p.ev):
            sec = d * spb + p.ring; y = note(p.inst, int(m), round(sec, 3), round(min(1, v * r.uniform(.95, 1.05)), 2), i % 3)
            j = max(0, pc.smp(t) + int((p.late + r.uniform(-1, 1) * p.wob * (t > 0)) * SR)); k = min(len(y), n - j)
            if k > 0: b[j:j + k] += y[:k]
        if p.lpf: b = signal.sosfilt(signal.butter(2, p.lpf, 'low', fs=SR, output='sos'), b)
        b *= 10 ** (p.gain / 20); a = (p.pan + 1) * np.pi / 4; L, R = np.cos(a), np.sin(a); st = b[:, None] * np.array([L, R])
        if p.dry > -60: out += st * 10 ** (p.dry / 20)
        if p.wet > -60:
            q = rooms.setdefault(p.room, np.zeros((n, 2), np.float32)); q += (st * .7 + b[:, None] * .3) * 10 ** (p.wet / 20)
    for k, x in rooms.items():
        h = ir(k).astype(np.float32); N = fft.next_fast_len(n + len(h), real=True)
        out += fft.irfft(fft.rfft(x, N, axis=0, workers=1) * fft.rfft(h, N, axis=0, workers=1), N, axis=0)[:n]
    out = signal.sosfilt(signal.butter(2, 26, 'high', fs=SR, output='sos'), out.astype(np.float64), axis=0)
    f = int(1.2 * SR); out[-f:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, f)))[:, None]   # 只動尾音末端
    return out

def fold(x, L):
    """把超出循環長度的尾音摺回開頭。"""
    out = np.zeros((L, 2))
    for i in range(0, len(x), L): s = x[i:i + L]; out[:len(s)] += s
    return out
def build_main(pc, intro, loop, ib, lb, pre=2):
    """[前奏][循環第一遍][前 pre 小節再一次]；循環區 = [前奏+pre, 前奏+循環+pre)，構造上位元級無縫。"""
    I, L, Pn = pc.smp(ib * pc.bar), pc.smp(lb * pc.bar), pc.smp(pre * pc.bar); st = fold(loop, L); X = pc.smp(1)
    a = np.zeros((I + Pn, 2)); k = min(len(intro), len(a)); a[:k] += intro[:k] if ib else 0; a[I:] += loop[:Pn]
    w = np.linspace(0, 1, X)[:, None]; a[-X:] = a[-X:] * (1 - w) + st[Pn - X:Pn] * w
    return np.concatenate([a, st[Pn:], st[:Pn]]), I + Pn, I + L + Pn, st

# ---------- 量測 ----------
import pyloudnorm as pyln
def lufs(x):
    if len(x) < SR * .5: x = np.pad(x, ((0, SR), (0, 0)))
    return float(pyln.Meter(SR).integrated_loudness(x))
def tpeak(x): return float(20 * np.log10(np.abs(signal.resample_poly(x, 4, 1, axis=0)).max() + 1e-12))
def seam(x, a, b):
    """接縫：b→a 的跳接，與循環內部同尺度的二階差分比較。回傳倍率（<=1 表示不超過樂曲內部本來就有的起音）。"""
    y = np.concatenate([x[b - 2400:b], x[a:a + 2400]]).sum(1); d = np.abs(np.diff(y, 2)); inner = np.abs(np.diff(x[a:b].sum(1), 2))
    return float(d[2396:2402].max() / (inner.max() + 1e-12))
def measure(x, a=None, b=None):
    L = lufs(x); mono = x.mean(1); m2 = np.stack([mono, mono], 1); hpx = signal.sosfilt(signal.butter(4, 300, 'high', fs=SR, output='sos'), m2, axis=0)
    r = dict(sec=round(len(x) / SR, 3), samples=len(x), lufs=round(L, 1), tp=round(tpeak(x), 1), mono_delta=round(lufs(m2) - L, 1), phone_delta=round(lufs(hpx) - L, 1), dc=round(float(np.abs(x.mean(0)).max()), 6))
    if b: r['seam'] = round(seam(x, a, b), 3)
    return r
def clashes(evs, spb_min=.9):
    """不同聲部同時長鳴的小二度／大七／小九檢查，供作曲校對。"""
    res = []; fl = [(n, *e) for n, ev in evs.items() for e in ev]
    for i, a in enumerate(fl):
        for b in fl[i + 1:]:
            if a[0] == b[0]: continue
            ov = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]); iv = abs(a[2] - b[2])
            if ov >= spb_min and iv in (1, 13): res.append((a[0], b[0], max(a[1], b[1]), a[2], b[2], round(ov, 2)))
    return res

# ---------- 輸出 ----------
def wav(path, x, loop=None):
    """24-bit PCM，循環點寫入標準 smpl chunk（結束點為含端點格式）。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    q = np.clip(np.round(x * 8388607), -8388608, 8388607).astype('<i4'); raw = q.reshape(-1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    ck = b'fmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 6, 6, 24)
    if loop: ck += b'smpl' + struct.pack('<I9I6I', 60, 0, 0, int(1e9 / SR), 60, 0, 0, 0, 1, 0, 0, 0, loop[0], loop[1] - 1, 0, 0)
    ck += b'data' + struct.pack('<I', len(raw)) + raw + (b'\0' if len(raw) % 2 else b'')
    open(path, 'wb').write(b'RIFF' + struct.pack('<I', 4 + len(ck)) + b'WAVE' + ck)
def aac(path, x, br='128k'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', br, '-movflags', '+faststart', path], input=x.astype('<f4').tobytes(), check=True)
def mixat(L, items):
    out = np.zeros((L, 2))
    for at, x in items: k = min(len(x), L - at); out[at:at + k] += x[:k]
    return out
