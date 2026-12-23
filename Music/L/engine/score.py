"""L 組排程與混音。記譜、音色與空間沿用同一委託 B 組的引擎 (bscore.py、synth.py，原樣複製)，
這裡換掉：段落與分軌由各曲自訂；循環長度含大質數時補零到快速長度再環狀摺回；總增益為固定值，不做動態壓限。"""
import struct
import zlib
import numpy as np
from scipy import fft as sfft
from . import bscore
from .bscore import SR, blocks, lufs, eq_curve, body_curve, make_ir, gate_env, pitch, parse   # noqa: F401
from .synth import SUSTAIN   # noqa: F401
TPQ = 480


class Ch(bscore.Ch):
    def __init__(self, stem, inst, lv, pan=0., rev=.2, eq=(), gm=0, drum=None, echo=None, body=None, width=1., drive=0., **p):
        self.__dict__.update(stem=stem, inst=inst, lv=lv, pan=pan, rev=rev, eq=tuple(eq), gm=gm, drum=drum, echo=echo, body=body, width=width, drive=drive, p=p)


class Section(bscore.Section):
    def __init__(self, trk, name, bars, loop, tail=0.):
        self.trk, self.name, self.bars, self.loop = trk, name, bars, loop
        self.spb = 60 / trk.BPM
        self.mus = int(round(bars * 4 * self.spb * SR))
        self.N = self.mus + int(tail * SR)
        self.buf, self.midi, self.marks, self.gates, self._cache = {}, [], [], [], {}
        self.rng = np.random.default_rng(zlib.crc32(f'{trk.ID}{getattr(trk, "SEED_AS", {}).get(name, name)}'.encode()))
        self.arc_pts = [(0, 1.)]


def smooth_len(n):
    for p in (2, 3, 5, 7):
        while n % p == 0:
            n //= p
    return n == 1


class Space:
    """環狀頻域處理。N 不是快速長度時，補零到 M，把超出的尾巴摺回開頭、濾波前振摺回結尾。非循環段不摺。"""

    def __init__(s, sec, ir):
        s.N, s.loop = sec.N, sec.loop
        s.pre = SR // 2
        need = s.N + len(ir) + 6 * SR + s.pre
        s.M = s.N if s.loop and smooth_len(s.N) else sfft.next_fast_len(need, real=True)
        s.fr = sfft.rfftfreq(s.M, 1 / SR)
        h = np.zeros((s.M, 2), np.float32)
        for k in range(0, len(ir), s.M):
            seg = ir[k:k + s.M]
            h[:len(seg)] += seg
        s.IR = sfft.rfft(h, axis=0)

    def fwd(s, x):
        return sfft.rfft(x, s.M, axis=0, workers=2)

    def inv(s, X):
        y = sfft.irfft(X, s.M, axis=0, workers=2).astype(np.float32)
        if s.M == s.N:
            return y
        out = y[:s.N].copy()
        if s.loop:
            tail = y[s.N:s.M - s.pre]
            for k in range(0, len(tail), s.N):
                q = tail[k:k + s.N]
                out[:len(q)] += q
            out[s.N - s.pre:] += y[s.M - s.pre:]
        return out


def render(trk):
    """→ ({段: (Section, {分軌: (N,2)})}, 總增益 dB)。同曲所有段落共用聲部增益與總增益；混音＝分軌直接相加。"""
    secs = {}
    for name, bars, loop, tail in trk.SECTIONS:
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
    out = {}
    for name, s in secs.items():
        sp = Space(s, ir)
        fr = sp.fr
        tone = eq_curve(fr, getattr(trk, 'TONE', (('hs', 2400, 6.), ('pk', 320, -1.2, .7), ('pk', 55, -1.5, .8))))[:, None]
        room = sp.IR * eq_curve(fr, (('hp', 110, 2), ('pk', 1900, -2.5, .8)))[:, None]
        st = {}
        for stem in trk.STEMS:
            dry = np.zeros((len(fr), 2), np.complex64)
            wet = np.zeros_like(dry)
            for ch, c in trk.CH.items():
                if c.stem != stem or ch not in s.buf:
                    continue
                X = sp.fwd(s.buf.pop(ch) * np.float32(gains[ch]))
                cur = eq_curve(fr, c.eq + (('hp', 30, 3),))
                if c.body:
                    cur = cur * body_curve(fr, c.body)
                X *= cur[:, None]
                if c.width != 1:
                    m = X.mean(1, keepdims=True)
                    X = m + (X - m) * np.float32(c.width)
                dry += X
                wet += X * np.float32(c.rev)
            if stem in getattr(trk, 'DIP', ()):          # 中央與語音帶讓位給現場音效
                dry *= eq_curve(fr, (('pk', 1900, -3., .8),))[:, None]
            g = gate_env(s, stem)
            if g is None:
                st[stem] = sp.inv((dry + wet * room) * tone)
            else:
                st[stem] = sp.inv(dry * tone) * g[:, None] + sp.inv(wet * room * tone)
            if not s.loop:
                m = min(int(1. * SR), s.N - s.mus) if s.N > s.mus else 240
                st[stem][-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None].astype(np.float32)
        out[name] = (s, st)
    for pair in getattr(trk, 'EQUAL', ()):               # 兩側角色等響
        for name, (s, st) in out.items():
            L = [lufs(blocks(st[k])) for k in pair]
            for k, l in zip(pair, L):
                st[k] *= np.float32(10 ** ((sum(L) / len(L) - l) / 20))
    ref, stems = trk.REF
    G = 10 ** ((trk.LUFS - lufs(blocks(sum(out[ref][1][k] for k in stems)))) / 20)
    pk = max(np.abs(sum(st.values())).max() for _, st in out.values())
    G2 = min(G, 10 ** (-1.2 / 20) / pk)                  # 峰值不夠就整曲降，不壓縮
    for _, st in out.values():
        for k in st:
            st[k] *= np.float32(G2)
    return out, float(20 * np.log10(G2 / G))


def vlq(n):
    b = [n & 127]
    while n > 127:
        n >>= 7
        b.append(n & 127 | 128)
    return bytes(b[::-1])


def midi(trk, s, path):
    """單段 MIDI：每聲部一軌"""
    def chunk(ev):
        ev.sort(key=lambda e: (e[0], e[1]))
        d, last = b'', 0
        for t, _, m in ev:
            d += vlq(t - last) + m
            last = t
        d += b'\0\xff\x2f\0'
        return b'MTrk' + struct.pack('>I', len(d)) + d

    def text(k, t):
        b = t.encode()
        return bytes([255, k]) + vlq(len(b)) + b
    end = s.bars * 4 * TPQ
    head = [(0, 0, text(3, f'{trk.ID} {trk.TITLE} {s.name}')), (0, 0, b'\xff\x51\x03' + int(round(6e7 / trk.BPM)).to_bytes(3, 'big')), (0, 0, b'\xff\x58\x04\x04\x02\x18\x08')]
    if s.loop:
        head += [(0, 1, text(6, 'loopStart')), (end, 1, text(6, 'loopEnd'))]
    head += [(b * 4 * TPQ, 2, text(1, t)) for b, t in s.marks]
    tr, free, k = [chunk(head)], [c for c in range(16) if c != 9], 0
    for ch, c in trk.CH.items():
        ns = [e for e in s.midi if e[0] == ch]
        if not ns or (c.gm is None and c.drum is None):
            continue
        cc = 9 if c.drum else free[k % 15]
        k += 0 if c.drum else 1
        ev = [(0, 0, text(3, f'{trk.STEMS[c.stem]} {ch}'))]
        if not c.drum:
            ev.append((0, 1, bytes([192 | cc, c.gm])))
        for _, b, d, m, v in ns:
            key = c.drum or int(np.clip(round(m), 0, 127))
            a = int(round(max(b, 0) * TPQ))
            z = max(a + 10, int(round((max(b, 0) + d) * TPQ)))
            if s.loop:
                a, z = a % end, min(a % end + z - a, end)
            ev += [(a, 3, bytes([144 | cc, key, int(np.clip(v * 105, 1, 127))])), (z, 2, bytes([128 | cc, key, 0]))]
        tr.append(chunk(ev))
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 1, len(tr), TPQ) + b''.join(tr))
