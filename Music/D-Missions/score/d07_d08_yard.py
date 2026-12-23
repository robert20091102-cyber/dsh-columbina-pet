"""D07／D08 外環廢料場。110 BPM、E 小調。"""
from common import *
HARM = H("""
Em9no3 E2 | B3 E4 F#4 B4
Em9no3 E2 | B3 E4 F#4 B4
C5add9 C2 | G3 D4 G4 C5
C5add9 C2 | G3 D4 G4 C5
Am9no3 A1 | A3 E4 B4 E5
Am9no3 A1 | A3 E4 B4 E5
B7sus4 B1 | F#3 A3 E4 F#4
B7sus4 B1 | F#3 A3 E4 F#4
Em9no3 E2 | B3 E4 F#4 B4
G5add9 G2 | G3 D4 A4 D5
A/C# C#2 | G3 E4 A4 E5
C5add9 C2 | G3 D4 G4 C5
Am9no3 A1 | A3 E4 B4 E5
F#m7no3 F#1 | F#3 C#4 E4 A4
B7sus4 B1 | F#3 A3 E4 F#4
B5 B1 | F#3 B3 F#4 B4
""")
# 南面缺的那一音（各和弦三度或解決音）
THIRD = ['G3', 'G3', 'E4', 'E4', 'C4', 'C4', 'D4', 'D4', 'G3', 'B3', 'C#4', 'E4', 'C4', 'A3', 'D4', 'D4']
B110 = 26182

def scrap(t, busy):
    """兩旁料堆互答：左問右答，中央不擠。"""
    pt = {0: ('..x..x....x.....', '......x..x....o.'), 1: ('x..o..x.........', '........x..x..x.'), 2: ('..x..x....o.....', '.........x..x...'), 3: ('....x..o..x.....', 'o.........o.x.x.')}
    for side, pan in ((0, -.74), (1, .74)):
        p = t.part('shard_' + 'LR'[side], 'scrap', 'shard', lvl=-30.5, dist=.24, pan=pan, width=0, hp=700, lp=8500, human=6)
        q = t.part('bracket_' + 'LR'[side], 'scrap', 'woodbar', lvl=-30, dist=.3, pan=pan * .8, width=0, hp=250)
        for bar in range(1, 33):
            s = pt[(bar - 1) % 4][side]
            p.pat(bar, s, lambda k, b, bar=bar: (P('E6'), P('B5'), P('D6'), P('F#6'))[(k + bar + side) % 4], 62)
            if busy or bar % 2 == side: q.pat(bar, s[2:] + '..', lambda k, b, c=t.ch(bar): fold(c['up'][k % 3], 64, 76), 50)

def hull(t, lvl=-23.5):
    p = t.part('hull', 'hull', 'hull', lvl=lvl, dist=.24, pan=.06, width=0, hp=34, human=3)
    q = t.part('hull_bass', 'hull', ('ms', 0, 32), lvl=-26.5, dist=.12, width=.3, sat=1., lp=3500)
    for bar in range(1, 33):
        r = fold(t.ch(bar)['bass'], 30, 42); p.n((bar - 1) * 4, 3, fold(r, 36, 48), 86 if bar % 4 == 1 else 74); q.n((bar - 1) * 4, 3.4, r, 80)

def pulse(t, stem, moving):
    p = t.part('mute_guitar', stem, 'mute', lvl=-25.5, dist=.14, pan=-.2, width=0, hp=120, human=4)
    q = t.part('mute_octave', stem, ('ms', 0, 45), lvl=-29, dist=.28, pan=.28, width=.6, hp=160)
    for bar in range(1, 33):
        c = t.ch(bar); r = fold(c['bass'], 47, 59); u = [r, fold(c['up'][1], 52, 64), fold(c['up'][2], 55, 67)]
        s = ('X.x.x.x.x.x.x.x.', 'X.x.x.xxx.x.x.x.')[bar % 2] if moving else ('X.x.x.o.x.x.o.x.', 'X.o.x.x.o.x.x.o.')[bar % 2]
        p.pat(bar, s, lambda k, b, u=u: (u[0], u[1], u[2], u[1], u[0], u[2])[k % 6], 66, dur=.4)
        q.pat(bar, '......x.......x.' if not moving else '..x...x...x...x.', lambda k, b, u=u: u[1 + k % 2] + 12, 60, dur=.3)

def south(t, complete):
    p = t.part('open_chord', 'south_open', ('ms', 0, 49), lvl=-29, dist=.52, pan=.1, width=1., hp=170, lp=5200)
    pads(p, t, lambda c: c['up'][:3], 56, sw=(50, 100))
    if complete:
        q = t.part('missing_third', 'south_complete', ('ms', 0, 60), lvl=-28, dist=.4, pan=-.08, width=.6, hp=170, lp=5000)
        v = t.part('third_strings', 'south_complete', ('ms', 20, 49), lvl=-32, dist=.5, pan=.1, width=.9, hp=220)
        for x, tr in ((q, 0), (v, 0)):
            for i, n in enumerate(THIRD):
                x.n(i * 8, 7.5, P(n) + tr, 62); x.swell(i * 8, 7.5, 52, 106, .4)

def eh(t, lines, pan):
    c = t.part('english_horn', 'lead', ('ms', 0, 69), lvl=-24, dist=.36, pan=pan, width=.4, hp=160, lp=7000)
    for bar, s in lines: winds(c, bar, s, 68)

def d07():
    t = Track('D07', '外環廢料場／北位', 110, B110, 'E 小調', 'yard', HARM)
    scrap(t, 0); hull(t); pulse(t, 'pulse', 0); south(t, 0)
    eh(t, ((2, 'r:1 B4:1 A4:.5 F#4:.5 E4:1 | E4:3 r:1'), (6, 'r:2 G4:1 A4:1 | G4:1 D4:2 r:1'), (9, 'r:1 E4:1 B4:2 | A4:1 E4:2 r:1'), (13, 'r:2 E4:1 F#4:1 | A4:1.5 F#4:.5 E4:1 r:1'),
           (18, 'r:2 B4:1 F#4:1 | A4:2 D4:1 r:1'), (22, 'r:2 E4:1 A4:1 | G4:2.5 r:1.5'), (25, 'r:1 A4:1 B4:1 E4:1 | E4:2.5 r:1.5'), (29, 'r:1 E4:.5 F#4:.5 A4:2 | F#4:3 r:1')), .14)
    t.states = {'north_idle': ['scrap', 'hull', 'pulse', 'south_open', 'lead']}
    return t

def d08():
    t = Track('D08', '廢料場／南位', 110, B110, 'E 小調', 'yard', HARM)
    scrap(t, 1); hull(t); pulse(t, 'mid_register', 1); south(t, 1)
    for nm, prog, tr, lvl, pan in (('crane_cello', 42, 12, -25.5, -.1), ('crane_bass', 43, 0, -27, .1)):
        p = t.part(nm, 'crane_bow', ('ms', 0, prog), lvl=lvl, dist=.24, pan=pan, width=.5, hp=36, lp=4200, sat=.5)
        for i, c in enumerate(HARM):                                   # 每兩小節一長弓，尾端往下一根音走半弓
            r = fold(c['bass'], 28, 40) + tr; nx = fold(HARM[(i + 1) % 16]['bass'], 28, 40) + tr
            p.n(i * 8, 5.8, r, 74).swell(i * 8, 5.8, 44, 114, .55); p.n(i * 8 + 6, 1.8, fold(c['up'][0], r + 3, r + 15) if nx == r else r + (2 if nx > r and (r + 2) % 12 in (0, 2, 4, 6, 7, 9, 11) else 0), 62).swell(i * 8 + 6, 1.9, 56, 96, .5)
    eh(t, ((3, 'r:1 E4:1 F#4:1 B4:1 | A4:1.5 F#4:.5 E4:1 r:1'), (7, 'r:1 G4:1 D5:1 C5:1 | G4:2.5 r:1.5'), (11, 'r:1 C5:1 B4:1 A4:1 | E4:2.5 r:1.5'), (15, 'r:2 A4:1 F#4:1 | E4:2.5 r:1.5'),
           (19, 'B4:1 D5:1 A4:1.5 r:.5 | r:4'), (23, 'r:1 D4:1 G4:1 C5:1 | B4:.5 G4:1.5 r:2'), (27, 'r:2 A4:1 C#5:1 | A4:2.5 r:1.5'), (30, 'r:2 F#4:1 E4:1 | F#4:3 r:1')), -.14)
    core = ['scrap', 'hull', 'mid_register', 'south_open', 'lead']
    t.states = {'landed_south': core + ['crane_bow', 'south_complete'], 'hoisting': core + ['crane_bow'], 'overhead': ['scrap', 'hull', 'south_open', 'crane_bow', 'lead'],
                'hover': ['scrap', 'hull', 'south_open', 'crane_bow'], 'back_north': core}
    return t
