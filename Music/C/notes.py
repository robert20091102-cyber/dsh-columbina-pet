#!/usr/bin/env python3
"""記譜檢查：列出調外音，以及同時持續半拍以上的小二度／大七度相撞。 python notes.py C01"""
import collections, glob, sys
import mido
NM = 'C C# D Eb E F F# G G# A Bb B'.split()
KEY = dict(C01='D E F G A Bb C C#', C02='C# D# E F# G# A B C', C03='F# G# A B C# D E F', C04='B C# D E F# G A Bb', C05='E G A B D', C06='G Bb C D F A Eb', C07='A C D E G',
           C08='D E F G A B C', C09='C D Eb F G G# Bb B', C10='Eb F F# G# Bb B C# D', C11='B C# D E F# G A Bb G# Eb', C12='D E F G A Bb C C# F# B Eb')
for tid in sys.argv[1:]:
    m = mido.MidiFile(glob.glob(f'out/{tid}_*/{tid}.mid')[0])
    ok = {NM.index(x) for x in KEY[tid].replace('D#', 'Eb').replace('A#', 'Bb').replace('Db', 'C#').replace('Gb', 'F#').split()}
    sec, notes = [], []
    for tr in m.tracks:
        t, on, name = 0, {}, tr.name
        for e in tr:
            t += e.time
            if e.type == 'marker' and 'Start' in e.text: sec.append((t / 480, e.text.split('_')[0]))
            if e.type == 'note_on' and e.velocity: on[e.note] = (t, e.velocity)
            elif e.type in ('note_off', 'note_on') and e.note in on and e.channel != 9:
                a, v = on.pop(e.note); notes.append((a / 480, t / 480, e.note, name, v))
    def where(b):
        s = [x for x in sec if x[0] <= b + 1e-6][-1]; return f'{s[1]}{int((b - s[0]) // 4) + 1}.{(b - s[0]) % 4 + 1:.1f}'
    out = collections.Counter()
    for a, z, n, nm, v in notes:
        if n % 12 not in ok: out[(NM[n % 12], nm, where(a))] += 1
    print('==', tid, '調外', list(out)[:12])
    cl = collections.OrderedDict()
    notes.sort()
    for i, (a, z, n, nm, v) in enumerate(notes):
        for b, y, q, nq, w in notes[i + 1:]:
            if b >= z: break
            d = abs(n - q); ov = min(z, y) - b
            if (d in (1, 13) or (d == 11 and ov >= 2)) and ov >= .5 and min(n, q) > 40 and v > 25 and w > 25:
                cl.setdefault((where(b), nm.split()[-1], nq.split()[-1], NM[n % 12] + str(n // 12 - 1), NM[q % 12] + str(q // 12 - 1)), round(ov, 1))
    print(len(cl), '  '.join(f'{k[0]}:{k[1]}{k[3]}×{k[2]}{k[4]}({v})' for k, v in cl.items()))
