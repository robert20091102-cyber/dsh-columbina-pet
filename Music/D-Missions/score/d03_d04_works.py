"""D03／D04 軸承修配廠。100 BPM、A 小調。"""
from common import *
HARM = H("""
Am9 A1 | E3 A3 C4 B4
Am A1 | E3 A3 C4 E4
Fmaj7 F2 | F3 A3 C4 E4
Am/E E2 | E3 A3 C4 E4
Dm7 D2 | F3 A3 C4 D4
Am A1 | E3 A3 C4 E4
G6 G1 | D3 G3 B3 E4
Em7 E2 | D3 G3 B3 E4
Am A1 | E3 A3 C4 E4
C/G G1 | E3 G3 C4 E4
Fmaj7 F2 | F3 A3 C4 E4
Em7 E2 | D3 G3 B3 E4
Dm9 D2 | F3 A3 C4 E4
Bm7b5 B1 | D3 A3 B3 F4
Esus4 E2 | E3 A3 B3 E4
E5 E2 | E3 B3 E4 B4
""")
B100 = 28800

def lathe(t, stem, wall=False, full=False):
    """車床：左側工間。wall=True 為隔牆輪廓版（同一演奏、同一時基，只剩低頻與殘響）。"""
    kw = dict(dist=.62, lp=420, width=0, lvl=-31) if wall else dict(dist=.16, lp=7500, width=0, lvl=-25)
    p = t.part('lathe_string' + ('_wall' if wall else ''), stem, 'lathe', pan=-.5 if wall else -.72, hp=90, human=2, vhuman=3, **kw)
    for bar in range(1, 33):
        c = t.ch(bar); a = fold(c['up'][0], 52, 64); e = fold(c['up'][1], 57, 69)
        for i in range(16):
            v = (74 if i % 4 == 0 else 56 if i % 2 == 0 else 42) + 6 * np.sin(2 * np.pi * (bar - 1 + i / 16) / 4)
            if bar % 8 == 0 and i >= 12: continue                       # 每八小節停一拍換料
            p.n((bar - 1) * 4 + i * .25, .22, e if i % 8 in (3, 6) else a, v)
    if full:
        q = t.part('lathe_shard', stem, 'shard', lvl=-33, dist=.3, pan=-.62, width=0, hp=500, lp=6500)
        for bar in range(1, 33): q.pat(bar, '....x.......x..o' if bar % 2 else '....x.....o.x...', lambda k, b: P('A5') + (0, 7, 3)[k % 3], 58)

def press(t, stem, wall=False, full=False):
    """壓機：右側工間。兩小節一組重音，低而鈍。"""
    kw = dict(dist=.6, lp=300, width=0, lvl=-28) if wall else dict(dist=.2, lp=5200, width=0, lvl=-22.5)
    p = t.part('press' + ('_wall' if wall else ''), stem, 'press', pan=.5 if wall else .7, hp=45, human=2, vhuman=2, **kw)
    for bar in range(1, 33):
        c = t.ch(bar); r = fold(c['bass'], 40, 52)
        for o, v in (((0, 92), (2.5, 64)) if bar % 2 else ((0, 82), (2, 60), (3, 70))):
            if not (bar % 8 == 0 and o >= 3): p.n((bar - 1) * 4 + o, .6, r, v)
    if full:
        q = t.part('press_wood', stem, 'woodbar', lvl=-28, dist=.25, pan=.62, width=0, hp=150)
        for bar in range(1, 33): q.pat(bar, '..x...x.....x...' if bar % 2 else '..x.....x.o.....', lambda k, b, c=t.ch(bar): fold(c['up'][(k + 1) % 4], 62, 74), 62)

def bass(t, stem, open_):
    p = t.part('upright', stem, ('ms', 0, 32), lvl=-23.5, dist=.1, width=.25, sat=.9, lp=4500, pan=.05)
    for bar in range(1, 33):
        c = t.ch(bar); n = t.ch(bar % 32 + 1); r = fold(c['bass'], 33, 45); f = fold(c['up'][1], r + 4, r + 16); b = (bar - 1) * 4
        if open_: ev = ((0, .9, r, 84), (1.5, .45, r, 62), (2, .9, f, 70), (3, .45, r + 12, 64), (3.5, .4, fold(n['bass'], 33, 45) + (2 if bar % 2 else -2) if bar % 2 == 0 else r, 50))
        else: ev = ((0, 1.2, r, 82), (1.5, .4, r, 56), (2.75, .8, f, 62)) if bar % 2 else ((0, .8, r, 76), (3, .7, f, 58))
        for o, d, q, v in ev:
            if q % 12 in (0, 2, 4, 5, 7, 9, 11): p.n(b + o, d, q, v)

def wood(t, stem, open_):
    """貼耳低木：幾乎無殘響，短。"""
    p = t.part('near_wood', stem, 'knock', lvl=-24.5, dist=0, width=0, pan=-.06, human=4, hp=60)
    A = ('X..x..x...x.o...', 'x..x..X.....x.o.', 'X..x..x...x.o.x.', 'x..X....x.......')
    Bp = ('X..x..x.o.x.x...', 'x..x..X...o.x.x.', 'X..x..x.o.x.x.x.', 'x..X..x.x...o...')
    for bar in range(1, 33):
        c = t.ch(bar); r = fold(c['bass'], 45, 57); f = fold(c['up'][1], 50, 62)
        p.pat(bar, (Bp if open_ else A)[(bar - 1) % 4], lambda k, b, r=r, f=f: (r, f, r, r + 12 if r < 50 else r)[k % 4], 70)

def d03():
    t = Track('D03', '軸承修配廠／兩間工場', 100, B100, 'A 小調', 'works', HARM)
    lathe(t, 'lathe_open'); lathe(t, 'lathe_wall', wall=True); press(t, 'press_open'); press(t, 'press_wall', wall=True)
    wood(t, 'wood_near', 0); bass(t, 'bass', 0)
    p = t.part('low_celli', 'bed', ('ms', 0, 49), lvl=-30, dist=.5, width=.8, lp=3000, hp=90)
    pads(p, t, lambda c: [fold(c['up'][0], 48, 60), fold(c['up'][2], 55, 67)], 56, sw=(44, 96))
    c = t.part('bassoon', 'lead', ('ms', 0, 70), lvl=-24, dist=.3, pan=.12, width=.4, hp=90, lp=6000)
    for bar, s in ((2, 'r:2 E3:.5 A3:.5 B3:1 | C4:2 B3:.5 A3:.5 r:1'), (6, 'r:1.5 C4:.5 B3:1 A3:1 | E3:2.5 r:1.5'), (9, 'r:1 F3:1 A3:1 C4:1 | D4:1.5 C4:.5 A3:1 r:1'),
                   (13, 'r:.5 B3:.5 D4:1 B3:1 G3:1 | A3:2 r:2'), (17, 'E3:.5 A3:.5 C4:1 E4:1.5 r:.5 | D4:1 C4:1 A3:1 r:1'), (21, 'r:2 C4:1 A3:1 | F3:1.5 E3:.5 F3:1 r:1'),
                   (25, 'r:1 D4:1.5 C4:.5 A3:1 | F3:2.5 r:1.5'), (27, 'r:2 B3:1 A3:1 | F3:2 D3:1 r:1'), (30, 'r:1 A3:1 B3:2 | E3:2.5 r:1.5')): winds(c, bar, s, 68)
    core = ['wood_near', 'bass', 'bed', 'lead']
    t.states = {'in_lathe_room': ['lathe_open', 'press_wall'] + core, 'in_press_room': ['lathe_wall', 'press_open'] + core}
    return t

def d04():
    t = Track('D04', '修配廠／捲門開啟', 100, B100, 'A 小調', 'works', HARM)
    lathe(t, 'lathe_open', full=True); press(t, 'press_open', full=True); wood(t, 'wood_near', 1); bass(t, 'bass', 1)
    p = t.part('strings', 'bed', ('ms', 0, 49), lvl=-29, dist=.45, width=.9, lp=5000, hp=120)
    pads(p, t, lambda c: [fold(c['up'][0], 48, 60), c['up'][2], fold(c['up'][3], 64, 76)], 58, sw=(48, 100))
    # 生產恢復：每四小節末一條斷奏答句
    LINES = ['r:.5 E4:.5 A4:.5 B4:.5 C5:.5 r:.5 A4:.5 r:.5', 'r:.5 C5:.5 B4:.5 A4:.5 E4:.5 r:.5 G4:.5 r:.5', 'r:.5 A4:.5 C5:.5 D5:.5 C5:.5 r:.5 A4:.5 r:.5', 'r:.5 B4:.5 G4:.5 E4:.5 D4:.5 r:.5 E4:.5 r:.5',
             'r:.5 E4:.5 G4:.5 C5:.5 E5:.5 r:.5 C5:.5 r:.5', 'r:.5 B4:.5 D5:.5 B4:.5 G4:.5 r:.5 E4:.5 r:.5', 'r:.5 A4:.5 F4:.5 A4:.5 B4:.5 r:.5 D5:.5 r:.5', 'r:.5 B4:.5 E4:.5 B4:.5 E5:.5 r:.5 E4:.5 r:.5']
    for nm, inst, lvl, tr, pan in (('stacc_strings', ('ms', 0, 48), -25, 0, -.3), ('stacc_pizz', ('ms', 0, 45), -26, 0, .25), ('stacc_cl', ('ms', 0, 71), -28, -12, .38)):
        a = t.part(nm, 'answer', inst, lvl=lvl, dist=.24, pan=pan, width=.6, hp=140)
        for i, s in enumerate(LINES): a.line(4 * i + 4, s, 82, art=.42, tr=tr)
    c = t.part('bassoon', 'lead', ('ms', 0, 70), lvl=-24.5, dist=.28, pan=-.12, width=.4, hp=90, lp=6500)
    q = t.part('viola_dbl', 'lead', ('ms', 0, 41), lvl=-29, dist=.42, pan=.3, width=.5, hp=180, lp=6000)
    for bar, s in ((1, 'r:1 A3:1 C4:1 E4:1 | D4:1.5 C4:.5 A3:1 r:1'), (5, 'r:1 C4:1 F4:1 E4:1 | C4:2.5 r:1.5'), (9, 'F4:1.5 E4:.5 D4:1 C4:1 | A3:2 r:2'), (13, 'r:.5 B3:.5 D4:1 E4:1.5 D4:.5 | B3:2 r:2'),
                   (17, 'r:1 A3:.5 C4:.5 E4:1.5 r:.5 | G4:1.5 E4:.5 C4:1 r:1'), (21, 'r:1 F4:1 E4:1 C4:1 | A3:2.5 r:1.5'), (25, 'E4:1.5 F4:.5 E4:1 D4:1 | A3:2.5 r:1.5'), (29, 'r:1 E4:1 D4:1 B3:1 | A3:1 B3:2 r:1')):
        winds(c, bar, s, 70); winds(q, bar, s, 62)
    core = ['lathe_open', 'press_open', 'wood_near', 'bass', 'bed', 'lead']
    t.states = {'production': core + ['answer'], 'door_open': core}
    return t
