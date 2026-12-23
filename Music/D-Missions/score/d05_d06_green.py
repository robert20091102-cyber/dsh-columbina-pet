"""D05／D06 七巷舊溫室。76 BPM、G 大調；枯葉版借 G 小調六級（Eb）。"""
from common import *
HARM = H("""
G G2 | D3 G3 B3 D4
G/B B1 | D3 G3 B3 D4
Cadd9 C2 | E3 G3 C4 D4
G G2 | D3 G3 B3 D4
Em7 E2 | D3 G3 B3 E4
Cmaj7 C2 | E3 G3 B3 E4
Am7 A1 | E3 G3 C4 E4
Dsus4 D2 | D3 A3 D4 G4
G G2 | D3 G3 B3 D4
D7sus4 D2 | D3 G3 C4 A4
Em7 E2 | D3 G3 B3 E4
Cmaj7 C2 | E3 G3 B3 E4
Am7 A1 | E3 G3 C4 E4
G/B B1 | D3 G3 B3 D4
C6 C2 | E3 A3 C4 G4
Dsus4 D2 | D3 A3 D4 G4
""")
WILT = H("""
Gm G2 | D3 G3 Bb3 D4
Gm/Bb Bb1 | D3 G3 Bb3 D4
Cm9 C2 | Eb3 G3 C4 D4
Gm G2 | D3 G3 Bb3 D4
Ebmaj7 Eb2 | D3 G3 Bb3 Eb4
Cm7 C2 | Eb3 G3 Bb3 Eb4
Am7b5 A1 | Eb3 G3 C4 Eb4
Dsus4 D2 | D3 A3 D4 G4
Gm G2 | D3 G3 Bb3 D4
D7sus4 D2 | D3 G3 C4 A4
Ebmaj7 Eb2 | D3 G3 Bb3 Eb4
Cm7 C2 | Eb3 G3 Bb3 Eb4
Am7b5 A1 | Eb3 G3 C4 Eb4
Gm/Bb Bb1 | D3 G3 Bb3 D4
Cm6 C2 | Eb3 A3 C4 G4
Dsus4 D2 | D3 A3 D4 G4
""")
B76 = 37895
def gap(b): return b % 16 >= 13.9          # 每四小節最後兩拍不起音：留白

def pluck(t, wilt):
    h = t.part('nylon', 'pluck', ('ms', 0, 24), lvl=-24.5 if not wilt else -25, dist=.2, pan=-.22, width=.5, hp=80, peaks=((2400, -2, .8),))
    b2 = t.part('low_pluck', 'pluck', ('ms', 0, 32), lvl=-27, dist=.15, width=.3, sat=.8, lp=4000)
    A = ((0, 0, 62), (1, 1, 54), (1.5, 2, 60), (2, 3, 66), (3, 2, 50), (3.5, 1, 46)); Bp = ((.5, 1, 52), (1, 2, 60), (2, 3, 62), (2.5, 2, 52), (3, 1, 50))
    for bar in range(1, 33):
        c = t.ch(bar); b = (bar - 1) * 4; r = c['bass']; r = r if r >= 31 else r + 12
        if bar % 2: b2.n(b, 2.6, r, 76)
        elif not wilt or bar % 4 == 0: b2.n(b, 1.2, r, 60)
        pt = A if bar % 2 else Bp
        for i, (o, k, v) in enumerate(pt):
            if gap(b + o) or (wilt and i % 2 and bar % 4): continue
            h.n(b + o, 2.0, c['up'][k], v)

def brush(t, wilt):
    """刷過窗格：左右窗輪流，第 2、4 拍為長刷，細刷給拍點。"""
    for side, pan in ((0, -.6), (1, .6)):
        p = t.part('pane_' + 'LR'[side], 'brush', 'brush', lvl=-32 if not wilt else -34, dist=.22, pan=pan, width=0, human=8, hp=700)
        for bar in range(1, 33):
            b = (bar - 1) * 4
            for o, d, v in ((1, .8, 74), (3, .8, 66), (0, .22, 40), (2, .22, 46), (2.5, .22, 34)):
                if gap(b + o) or (wilt and d < .5) or int(o + bar) % 2 != side: continue
                p.n(b + o - .05, d, 'A5', v)

GREEN = ((1, 'r:1 B4:1 D5:1.5 E5:.5 | D5:2 B4:1 r:1'), (3, 'A4:1 G4:1 B4:2 | D5:1.5 r:2.5'), (5, 'r:1 E5:1 D5:.5 C5:.5 G4:1 | D5:2.5 r:1.5'), (7, 'G4:1 A4:.5 B4:.5 D5:2 | B4:1.5 r:2.5'),
         (9, 'r:1 G4:1 B4:1 D5:1 | E5:2 D5:1 r:1'), (11, 'C5:1.5 B4:.5 G4:2 | E4:1.5 r:2.5'), (13, 'r:1 A4:1 C5:1 E5:1 | D5:1.5 C5:.5 A4:1 r:1'), (15, 'G4:1 A4:1 D5:2 | A4:1.5 r:2.5'),
         (17, 'B4:1 D5:1 G5:2 | E5:1 D5:1 B4:1 r:1'), (19, 'A4:1 D5:1 G5:1.5 E5:.5 | D5:1.5 r:2.5'), (21, 'r:1 E5:1 G5:1 E5:1 | D5:2 B4:1 r:1'), (23, 'C5:1 E5:1 D5:1 B4:1 | G4:1.5 r:2.5'),
         (25, 'A4:1 C5:1 E5:1.5 D5:.5 | C5:2 A4:1 r:1'), (27, 'B4:1 D5:1 B4:2 | G4:1.5 r:2.5'), (29, 'r:1 A4:1 G4:1 E4:1 | G4:3 r:1'), (31, 'A4:1.5 G4:.5 A4:2 | D4:1.5 r:2.5'))
# 同一句的枯葉版：輪廓相同、低一個八度左右、每句提早收
BROWN = ((1, 'r:1 Bb3:1 D4:1.5 Eb4:.5 | D4:1.5 r:2.5'), (5, 'r:1 Eb4:1 D4:.5 C4:.5 G3:1 | D4:1.5 r:2.5'), (9, 'r:1 G3:1 Bb3:1 D4:1 | Eb4:1.5 r:2.5'), (13, 'r:1 A3:1 C4:1 Eb4:1 | D4:1 r:3'),
         (17, 'Bb3:1 D4:1 G4:1.5 r:.5 | r:4'), (21, 'r:1 Eb4:1 G4:1 Eb4:1 | D4:1.5 r:2.5'), (25, 'A3:1 C4:1 Eb4:1.5 r:.5 | r:4'), (29, 'r:1 A3:1 G3:1.5 r:.5 | r:4'))

def d05():
    t = Track('D05', '七巷舊溫室／綠苗', 76, B76, 'G 大調', 'green', HARM)
    w = t.part('ocarina', 'bottle', ('ms', 0, 79), lvl=-24, dist=.26, pan=.12, width=.4, hp=180, lp=7000)
    v = t.part('bottle', 'bottle', 'pipe', lvl=-30, dist=.3, pan=.2, width=0, hp=150)
    a = t.part('mouth_air', 'bottle', 'chiff', lvl=-36, dist=.2, pan=.16, width=0, hp=300, lp=9000)
    for bar, s in GREEN: winds(w, bar, s, 66)
    for b, d, q, x in w.notes: v.n(b, d * .96, q - 12, x - 6); a.n(b - .06, .1, q, x)
    pluck(t, 0); brush(t, 0)
    # 三個工作點：根（G）→五（D）→六（E），各自成形、同時不撞
    for st, inst, q, lvl, pan, seq in (('work_root', ('fl', 0, 108), 'G', -27, -.45, (0, 2.5)), ('work_fifth', ('ms', 0, 12), 'D', -27, .45, (1, 3)), ('work_sixth', ('ms', 0, 11), 'E', -29, 0, (1.5, 3.5))):
        p = t.part({'G': 'kalimba', 'D': 'marimba', 'E': 'vibes'}[q], st, inst, lvl=lvl, dist=.24, pan=pan, width=.4, hp=120)
        for bar in range(1, 33):
            for i, o in enumerate(seq):
                b = (bar - 1) * 4 + o
                if not gap(b): p.n(b, .9, q + ('4' if (i + bar) % 2 else '5' if q != 'G' else '4'), 68 - 14 * i)
    core = ['bottle', 'pluck', 'brush']
    t.states = {'all_tended': core + ['work_root', 'work_fifth', 'work_sixth'], 'untouched': core, 'one_tended': core + ['work_root'], 'two_tended': core + ['work_root', 'work_fifth']}
    return t

def d06():
    t = Track('D06', '溫室／枯葉', 76, B76, 'G 大調借小調六級', 'green', WILT)
    w = t.part('clarinet_low', 'bottle_wilt', ('ms', 0, 71), lvl=-23.8, dist=.34, pan=.1, width=.4, hp=120, lp=3800)
    v = t.part('bottle_soft', 'bottle_wilt', ('ms', 0, 79), lvl=-31, dist=.45, pan=.2, width=.4, hp=120, lp=2600)
    for bar, s in BROWN: winds(w, bar, s, 58); winds(v, bar, s, 52)
    pluck(t, 1); brush(t, 1)
    s = t.part('sixth_cello', 'minor_sixth', ('ms', 0, 42), lvl=-28, dist=.42, pan=-.1, width=.5, hp=70, lp=3500)
    for bar, q, d in ((5, 'Eb3', 5), (9, 'Eb3', 6), (11, 'Eb3', 5), (13, 'Eb3', 5), (21, 'Eb3', 6), (23, 'Eb3', 5), (25, 'Eb3', 6), (29, 'Eb3', 5)):
        s.n((bar - 1) * 4, d, q, 64).n((bar - 1) * 4 + d, 1.6, 'D3', 54).swell((bar - 1) * 4, d + 1.6, 48, 108, .4)
    t.states = {'wilted': ['bottle_wilt', 'pluck', 'brush', 'minor_sixth']}
    return t
