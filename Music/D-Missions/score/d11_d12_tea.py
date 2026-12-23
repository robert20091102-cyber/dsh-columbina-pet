"""D11／D12 茶山引水閘。96 BPM、E 羽調式（宮＝G：E G A B D，無偏音）。"""
from common import *
HARM = H("""
E5 E2 | B3 E4 G4 B4
E5 E2 | B3 E4 G4 D5
Asus A1 | A3 D4 E4 A4
E5 E2 | B3 E4 G4 B4
G6 G1 | B3 D4 G4 E5
D5 D2 | A3 D4 G4 A4
Bsus B1 | B3 E4 A4 B4
E5 E2 | B3 E4 G4 B4
E5 E2 | B3 E4 G4 D5
G6 G1 | B3 D4 G4 B4
Asus A1 | A3 D4 E4 G4
D5 D2 | A3 D4 G4 A4
G6 G1 | B3 D4 G4 E5
Asus A1 | A3 D4 E4 A4
Bsus B1 | B3 E4 A4 B4
Bsus B1 | A3 E4 A4 B4
""")
B96 = 30000
PEN = [q for q in range(24, 100) if q % 12 in (4, 7, 9, 11, 2)]
def pstep(p, k): return PEN[PEN.index(p) + k]

def bamboo(t, stem, off, lvl=-25, sparse=False):
    """西閘：竹音二拍短句。off=0 先手（一、二拍）／2 後手（三、四拍）。"""
    p = t.part('bamboo' + ('_late' if off else ''), stem, 'bamboo', lvl=lvl, dist=.2, pan=-.6, width=0, hp=180)
    q = t.part('bamboo_marimba' + ('_late' if off else ''), stem, ('fl', 0, 12), lvl=lvl - 5, dist=.3, pan=-.5, width=.3, hp=180)
    F = (((0, 0, 78), (.5, 1, 60), (.75, 2, 62), (1, 3, 74)), ((0, 3, 76), (.5, 2, 58), (1, 1, 68), (1.5, 0, 56)), ((0, 2, 76), (.25, 3, 56), (.5, 2, 60), (1, 0, 72)), ((0, 1, 74), (.75, 2, 60), (1, 0, 68)))
    for bar in range(1, 33):
        if sparse and bar % 2 == 0: continue
        r = fold(t.ch(bar)['up'][1], 64, 76)
        for o, k, v in F[(bar - 1) % 4]: p.n((bar - 1) * 4 + off + o, .3, pstep(r, k), v); q.n((bar - 1) * 4 + off + o, .3, pstep(r, k), v - 8)

def ruan(t, stem, off, lvl=-24, sparse=False):
    """東閘：低阮二拍短句。"""
    p = t.part('low_ruan' + ('_late' if off else ''), stem, 'ruan', lvl=lvl, dist=.18, pan=.58, width=0, hp=70)
    F = (((0, 0, 84), (.5, 2, 62), (1, 1, 72), (1.5, 0, 58)), ((0, 0, 80), (.75, 1, 58), (1, 2, 70)), ((0, 2, 78), (.5, 1, 60), (1, 0, 74), (1.75, 0, 46)), ((0, 0, 82), (1, 2, 64), (1.5, 1, 60)))
    for bar in range(1, 33):
        if sparse and bar % 2: continue
        r = fold(t.ch(bar)['bass'], 43, 55)
        for o, k, v in F[(bar - 1) % 4]: p.n((bar - 1) * 4 + off + o, .6, pstep(r, k), v)

def court(t, stem, flow):
    p = t.part('frame_drum', stem, 'frame', lvl=-27, dist=.3, pan=.04, width=0, hp=45, human=4)
    q = t.part('upright', stem, ('ms', 0, 32), lvl=-25, dist=.12, width=.3, sat=.9, lp=4200)
    k = t.part('wood_fish', stem, 'woodbar', lvl=-31, dist=.4, pan=.2, width=0, hp=250)
    for bar in range(1, 33):
        c = t.ch(bar); r = fold(c['bass'], 31, 43); b = (bar - 1) * 4
        for o, v in (((0, 76), (2.5, 52)) if bar % 2 else ((0, 66), (3, 54))): p.n(b + o, .8, fold(r, 40, 52), v)
        q.n(b, 1.8 if not flow else .9, r, 80)
        if flow: q.n(b + 1.5, .9, fold(c['up'][1], r + 4, r + 16), 60).n(b + 2.5, 1.2, r + 12, 64)
        elif bar % 2 == 0: q.n(b + 2, 1.6, fold(c['up'][1], r + 4, r + 16), 60)
        for o in (1, 3): k.n(b + o, .2, 'E5' if o == 1 else 'B4', 56)

def d11():
    t = Track('D11', '茶山引水閘／兩道閘輪', 96, B96, 'E 羽調式', 'tea', HARM)
    court(t, 'courtyard', 0)
    bamboo(t, 'west_bamboo_first', 0); ruan(t, 'east_ruan_second', 2); ruan(t, 'east_ruan_first', 0); bamboo(t, 'west_bamboo_second', 2)
    s = t.part('far_fiddle', 'high_slide', ('ms', 0, 110), lvl=-27, dist=.78, pan=-.12, width=.5, hp=220, lp=4200)
    for bar, a, z, d in ((2, 'E4', 'G4', 3), (6, 'A4', 'E4', 3), (9, 'D5', 'B4', 3.5), (12, 'G4', 'A4', 3), (15, 'E4', 'B4', 4), (18, 'D5', 'E5', 3), (22, 'G4', 'D4', 3), (25, 'E5', 'B4', 4), (28, 'A4', 'D5', 3), (31, 'B4', 'A4', 4)):
        b = (bar - 1) * 4 + 1; iv = P(z) - P(a); s.n(b, d, a, 70).swell(b, d, 40, 112, .5); s.bends.append((b - .05, 0)); s.bend(b + d * .3, d * .4, 0, iv); s.bends.append((b + d + 1.4, 0))
    k = t.part('koto', 'lead', ('ms', 0, 107), lvl=-24.5, dist=.28, pan=.14, width=.5, hp=130)
    for bar, x in ((3, 'r:1 B4:.5 D5:.5 E5:2 | D5:.5 B4:1.5 r:2'), (7, 'r:2 G4:.5 A4:.5 B4:1 | E4:2 r:2'), (11, 'r:1 A4:.5 G4:.5 D4:2 | r:1 D4:.5 G4:.5 A4:2'), (15, 'B4:.5 G4:.5 E4:3 | r:4'), (19, 'r:1 B4:.5 A4:.5 G4:1 D4:1 | B3:2 r:2'),
                   (23, 'r:2 A4:.5 D5:.5 A4:1 | G4:2 r:2'), (26, 'r:1 E4:.5 G4:.5 B4:2 | A4:.5 D5:1.5 r:2'), (29, 'r:1 B4:.5 A4:.5 E4:2 | r:2 D4:.5 E4:.5 A4:1 | B4:2 r:2')): k.line(bar, x, 72, shape=6)
    core = ['courtyard', 'lead']
    t.states = {'both_west_first': core + ['west_bamboo_first', 'east_ruan_second'], 'both_east_first': core + ['east_ruan_first', 'west_bamboo_second'], 'west_only': core + ['west_bamboo_first'], 'east_only': core + ['east_ruan_first'],
                'high_fight': core + ['west_bamboo_first', 'east_ruan_second', 'high_slide'], 'no_gate': core}
    return t

XIAO = ((2, 'r:2 B3:1 D4:1 | E4:3 r:1'), (4, 'G4:1.5 A4:.5 B4:1.5 r:.5 | A4:1 G4:1 D4:1.5 r:.5'), (7, 'r:1 E4:1 G4:1 B4:1 | D5:2 B4:1 r:1'), (9, 'r:1 B4:1 D5:1 E5:1 | D5:1.5 B4:.5 G4:1.5 r:.5'), (12, 'r:2 A4:1 G4:1 | E4:2 A4:1 r:1'), (14, 'B4:1.5 A4:.5 E4:1.5 r:.5 | G4:1 B4:1 E4:1.5 r:.5'),
        (17, 'r:1 E4:1 B4:1.5 r:.5 | r:1 G4:1 B4:1 D5:1'), (19, 'E5:2 D5:1 B4:1 | G4:2.5 r:1.5'), (21, 'r:1 A4:1 G4:.5 E4:.5 D4:1 | E4:2.5 r:1.5'), (23, 'r:1 D5:1 A4:1 G4:1 | A4:2.5 r:1.5'), (25, 'B4:1 D5:1 E5:1.5 r:.5 | D5:1 B4:1 G4:1.5 r:.5'), (27, 'r:1 A4:1 D5:1.5 B4:.5 | A4:2.5 r:1.5'), (29, 'r:1 B4:1 A4:1 E4:1 | G4:1 A4:1 B4:1.5 r:.5'), (31, 'A4:1.5 G4:.5 E4:1.5 r:.5 | r:4'))
def d12():
    t = Track('D12', '茶山／供水後護送', 96, B96, 'E 羽調式', 'tea', HARM)
    court(t, 'courtyard', 1)
    x = t.part('xiao_flute', 'xiao', ('ms', 0, 73), lvl=-24, dist=.34, pan=.08, width=.4, hp=180, lp=4800); y = t.part('xiao_bamboo', 'xiao', ('fl', 0, 77), lvl=-32, dist=.42, pan=.14, width=.4, hp=200, lp=5000)
    for bar, s in XIAO: winds(x, bar, s, 62); winds(y, bar, s, 56)
    for b, d, q, v in list(x.notes):                                  # 長音入音時由下方輕推上來
        if d > 1.4: x.bend(b, .22, -.6, 0); y.bend(b, .22, -.6, 0)
    h = t.part('harp_flow', 'flow', ('ms', 0, 46), lvl=-26, dist=.28, pan=-.2, width=.6, hp=130); r = t.part('ruan_flow', 'flow', 'ruan', lvl=-28, dist=.24, pan=.25, width=0, hp=90)
    for bar in range(1, 33):
        u = t.ch(bar)['up']; b = (bar - 1) * 4
        for i, k in enumerate((0, 1, 2, 3, 2, 1, 2, 1) if bar % 2 else (0, 2, 1, 3, 2, 3, 1, 2)): h.n(b + i * .5, 1.1, u[k], 58 + (10 if i % 4 == 0 else 0) + 6 * np.sin(2 * np.pi * (bar - 1) / 4 + i / 4))
        for o, k in ((0, 0), (1.5, 1), (3, 2)): r.n(b + o, .8, fold(u[k], 50, 62), 62)
    bamboo(t, 'sides_echo', 0, -30, True); ruan(t, 'sides_echo', 2, -29, True)
    s = t.part('strings', 'bed', ('ms', 0, 49), lvl=-30, dist=.5, width=1., hp=140, lp=5000); pads(s, t, lambda c: c['up'][:3], 54, sw=(54, 100))
    c = t.part('escort_cello', 'escort', ('ms', 0, 45), lvl=-26, dist=.2, pan=-.12, width=.5, hp=70, sat=.5); m = t.part('escort_drum', 'escort', 'frame', lvl=-27.5, dist=.3, pan=.12, width=0, hp=50)
    for bar in range(1, 33):
        q = fold(t.ch(bar)['bass'], 43, 55); f = fold(t.ch(bar)['up'][0], q + 3, q + 15)
        c.pat(bar, 'X.x...x.X...x.x.', lambda k, b, q=q, f=f: (q, q, f, q, f, q)[k % 6], 70, dur=.4); m.pat(bar, 'x.....x...x.....' if bar % 2 else 'x.....x.....x...', fold(q, 40, 52), 62)
    core = ['courtyard', 'xiao', 'flow', 'sides_echo', 'bed']
    t.states = {'peaceful': core, 'friendly_escort': core + ['escort'], 'stand_still': ['courtyard', 'bed', 'xiao']}
    return t
