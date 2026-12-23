"""每個提示段輸出一份 type-1 MIDI（480 PPQ，標 108 BPM，拍為準可任意變速），一軌＝一分軌。"""
import os, struct, sys
import engine as e
from score import CUES

GM = dict(piano=0, glock=9, marimba=12, viola=41, cello=42, bass=43, harp=46, ep=4)
ART = dict(trem=44, pizz=45); DR = dict(slit=[77, 77, 76, 76], tumba=[64], bdrum=[36])


def vlq(n):
    o = [n & 127]; n >>= 7
    while n: o.append(n & 127 | 128); n >>= 7
    return bytes(reversed(o))


def trk(ev):
    ev.sort(key=lambda x: (x[0], x[1])); b = b''; t = 0
    for a, _, d in ev: b += vlq(a - t) + d; t = a
    b += vlq(0) + b'\xff\x2f\x00'; return b'MTrk' + struct.pack('>I', len(b)) + b


def meta(k, s): s = s.encode() if isinstance(s, str) else s; return bytes([255, k]) + vlq(len(s)) + s


def write(cid, out, bpm=108):
    c = CUES[cid]; T = lambda b: max(int(round(b * 480)), 0); end = T(c['beats'] if not c['secs'] else c['secs'] * bpm / 60)
    head = [(0, 0, meta(3, cid)), (0, 0, meta(0x51, struct.pack('>I', round(6e7 / bpm))[1:])), (0, 0, meta(0x58, bytes([4, 2, 24, 8]))), (0, 0, meta(0x59, bytes([2, 0])))]
    if c['loop']: head += [(0, 0, meta(6, 'loopStart')), (end, 0, meta(6, 'loopEnd'))]
    trs = [trk(head)]
    for st, s in c['stems'].items():
        by = {}
        for q in s['notes']: by.setdefault((q['i'], q['a'] if q['a'] in ART else ''), []).append(q)
        for ch, ((i, a), ns) in enumerate(by.items()):
            ch = 9 if i in DR else min(ch, 8); ev = [(0, 0, meta(3, f'{st} / {i} {a or ns[0]["a"]}'))]
            if ch != 9: ev.append((0, 0, bytes([0xC0 | ch, ART.get(a, GM[i])])))
            for q in ns:
                m = (DR[i][min(max(q['m'], 0), len(DR[i]) - 1)] if i in DR else q['m']); b = q['b'] + q.get('delay', 0) * bpm / 60; d = q['d'] or q.get('sec', .5) * bpm / 60; v = max(int(q['v'] * 127), 1)
                ev += [(T(b), 2, bytes([0x90 | ch, m, v])), (max(T(b + d), T(b) + 10), 1, bytes([0x80 | ch, m, 0]))]
            trs.append(trk(ev))
    os.makedirs(out, exist_ok=True); open(os.path.join(out, cid + '.mid'), 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 1, len(trs), 480) + b''.join(trs))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(e.ROOT, 'midi')
    for k in CUES:
        if k != 'HOST_DEMO': write(k, out)
