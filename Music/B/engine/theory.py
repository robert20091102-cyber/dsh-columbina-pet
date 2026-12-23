#!/usr/bin/env python3
"""讀回 MIDI 檢查：各段有沒有音、離調音占比、小節是否重複過度、主題音是否落在該落的拍。  python engine/theory.py B01 ..."""
import collections
import glob
import os
import struct
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
SCALE = dict(B01='D E F G A Bb C C#', B02='C# D# E F# G# A B B#', B03='F# G# A B C# D E E#', B04='B C# D E F# G A A#', B05='E G A B D', B06='G Bb C D F',
             B07='A C D E G', B08='D E F G A B C', B09='C D Eb F G Ab Bb B', B10='Eb F Gb Ab Bb Cb Db D', B11='B C# D E F# G A A#', B12='D E F G A Bb C C# F# B')


def pcs(s):
    return {(PC[x[0]] + x.count('#') - x[1:].count('b')) % 12 for x in s.split()}


def read(path):
    d = open(path, 'rb').read()
    n = struct.unpack('>H', d[10:12])[0]
    p, tr = 14, []
    for _ in range(n):
        L = struct.unpack('>I', d[p + 4:p + 8])[0]
        e, q, t, ev, name = p + 8 + L, p + 8, 0, [], ''
        while q < e:
            v = 0
            while True:
                b = d[q]; q += 1
                v = v << 7 | b & 127
                if b < 128:
                    break
            t += v
            st = d[q]; q += 1
            if st == 255:
                k = d[q]; q += 1
                v = 0
                while True:
                    b = d[q]; q += 1
                    v = v << 7 | b & 127
                    if b < 128:
                        break
                if k == 3:
                    name = d[q:q + v].decode()
                q += v
            elif st >> 4 == 12:
                q += 1
            else:
                if st >> 4 == 9:
                    ev.append((t / 480, st & 15, d[q], d[q + 1]))
                q += 2
        tr.append((name, ev))
        p = e
    return tr


for tid in sys.argv[1:]:
    tr = read(glob.glob(f'{ROOT}/out/{tid}_*/{tid}.mid')[0])
    ok = pcs(SCALE[tid])
    print(f'{tid}：{sum(len(e) for _, e in tr)} 音，{len(tr) - 1} 聲部')
    for name, ev in tr[1:]:
        if not ev:
            print('   空聲部', name)
            continue
        if ev[0][1] == 9:
            continue
        bad = [e for e in ev if e[2] % 12 not in ok]
        if bad:
            print(f'   {name} 離調 {len(bad)}/{len(ev)}：', sorted(collections.Counter(int(b[0] // 4) + 1 for b in bad).items())[:8], sorted({b[2] for b in bad}))
    for a, b, lab in ((4, 36, 'p1'), (38, 70, 'p2')):
        bars = collections.defaultdict(set)
        for name, ev in tr[1:]:
            if '主題' in name:
                for t, c, m, v in ev:
                    if a * 4 <= t < b * 4:
                        bars[int(t // 4)].add((round(t % 4 * 12), m))
        pat = [frozenset(bars[i]) for i in range(a, b)]
        eight = len({tuple(pat[i:i + 8]) for i in range(0, 32, 8)})
        print(f'   {lab} 主題：不同小節 {len(set(pat))}/32，不同八小節樂段 {eight}/4，空小節 {sum(not p for p in pat)}')
