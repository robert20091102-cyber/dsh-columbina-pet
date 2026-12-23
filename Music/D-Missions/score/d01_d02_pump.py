"""D01／D02 北渠舊泵站。84 BPM、D 小調。"""
from common import *
HARM = H("""
Dm9 D2 | D3 A3 E4 F4
Dm/C C2 | D3 A3 D4 F4
Bbmaj7 Bb1 | D3 A3 D4 F4
Gm6 G1 | D3 Bb3 E4 G4
Dm D2 | D3 A3 D4 F4
F/A A1 | C3 A3 C4 F4
Gm9 G1 | D3 Bb3 F4 A4
A7sus4 A1 | E3 A3 D4 G4
Bbmaj7 Bb1 | D3 A3 D4 F4
C6 C2 | E3 A3 C4 G4
Dm/F F2 | D3 A3 D4 F4
Gm7 G1 | D3 Bb3 D4 F4
Ebmaj7 Eb2 | D3 Bb3 D4 G4
Gm/D D2 | D3 Bb3 D4 G4
Asus4 A1 | E3 A3 D4 E4
A5 A1 | E3 A3 E4 A4
""")
B84 = 34286

def tube_ev(t, dens=1.):
    ev = []
    for i, c in enumerate(HARM):
        r = c['bass'] + (12 if c['bass'] < 33 else 0)
        ev.append((i * 8 - 1.5, 10.5, r, .9, -.35)); ev.append((i * 8 + 1.5, 8, c['up'][1], .55 * dens, .5))
        if i % 2: ev.append((i * 8 + 3, 6.5, c['up'][2], .32 * dens, -.6))
    return ev

def bassline(t, stem, dens):
    p = t.part('bass_pizz', stem, ('ms', 0, 32), lvl=-24.5, dist=.14, width=.3, sat=.8, lp=5000)
    q = t.part('nylon', stem, ('fl', 0, 24), lvl=-25.5, dist=.24, pan=-.28, width=.5, hp=110, peaks=((2200, -3, .8),))
    for bar in range(1, 33):
        c = t.ch(bar); b = (bar - 1) * 4; r = c['bass']; r = r if r >= 31 else r + 12; f = r + 7 if (r + 7) % 12 in (0, 2, 4, 5, 7, 9, 10) else r + 12; u = c['up']
        if bar % 2:
            p.n(b, 1.4, r, 84).n(b + 1.5, .9, f, 60)
            if dens: p.n(b + 2.5, 1.3, r + 12, 66)
            for o, x, v in ((.5, u[0], 54), (1, u[1], 60), (2, u[2], 66), (3, u[1], 52)) if dens else ((1, u[1], 58), (2, u[2], 64)): q.n(b + o, 1.6, x, v)
        else:
            p.n(b, 1.2, r, 78)
            if dens or bar % 4 == 0: p.n(b + 2.5, .8, f, 62)
            if bar % 8: p.n(b + 3.5, .45, r, 46)
            for o, x, v in ((.5, u[1], 52), (1.5, u[3], 62), (2.5, u[2], 55)) if dens else ((1.5, u[3], 58),): q.n(b + o, 1.8, x, v)

def clock(t, stem, lvl):
    """偏心錶針：每分鐘刻度均勻，但輪軸偏心，左右距離與早晚按 8 拍週期微幅擺動。"""
    for side, pan in ((0, -.55), (1, .55)):
        p = t.part('tick_' + 'LR'[side], stem, 'tick', lvl=lvl, dist=.18, pan=pan, width=0, human=1, vhuman=2, hp=300)
        for i in range(side, 256, 2):
            b = i * .5; ph = 2 * np.pi * b / 8; off = .045 * np.sin(ph + side * .9)
            acc = {0: 26, 3: 14, 6: 18, 11: 12, 14: 8}.get(i % 16, 0)
            p.n(b + off, .1, (P('D6') if side else P('A5')) + (5 if i % 16 == 0 else 0), 52 + acc + 9 * np.sin(ph))

def d01():
    t = Track('D01', '北渠舊泵站／找人', 84, B84, 'D 小調', 'pump', HARM)
    t.bed('tube_air', 'tube', lambda t, r: tube_bed(t, tube_ev(t), r), lvl=-29, rev=.45)
    p = t.part('pipe_breath', 'tube', 'pipe', lvl=-32, dist=.7, pan=.35, width=0)
    for bar in (2, 8, 14, 20, 26, 30): p.n((bar - 1) * 4 + 1, 4.5, t.ch(bar)['up'][2] , 60)
    bassline(t, 'pluck', 1); clock(t, 'clock', -28.5)
    # 兩名工人的互補木音：同一條旋律拆成高低兩軌，單開都完整，合起來才咬合
    hi = t.part('wood_high', 'worker_high', 'woodbar', lvl=-25, dist=.2, pan=.5, width=0, hp=200)
    lo = t.part('wood_low', 'worker_low', 'woodbar', lvl=-24, dist=.2, pan=-.5, width=0, hp=90)
    for bar in range(1, 33):
        c = t.ch(bar); up = [fold(x, 69, 82) for x in (c['up'][1], c['up'][3], c['up'][2])]; dn = [fold(x, 50, 62) for x in (c['up'][0], c['up'][1], c['up'][2])]
        hp_ = ('..x...X...o.x...', '..X..o....x...X.', '..x...X.....x.o.', '..X...o.x.......')[(bar - 1) % 4]
        lp_ = ('X...x...x.....x.', 'x.....x.X...o...', 'X...x.....x...x.', 'x...X.........o.')[(bar - 1) % 4]
        hi.pat(bar, hp_, lambda k, b, u=up, z=bar: u[(k + z) % 3], 66); lo.pat(bar, lp_, lambda k, b, u=dn, z=bar: u[(k * 2 + z) % 3], 70)
    for bar in (9, 21): lo.n((bar - 1) * 4 + 3, .4, 'D4', 72); hi.n(bar * 4, .4, 'A4', 74)   # 記憶點只留前兩音
    c = t.part('clarinet', 'lead', ('ms', 0, 71), lvl=-24, dist=.38, pan=.14, width=.4, hp=120, lp=6500)
    for bar, s in ((3, 'r:1 D4:1 A4:2 | G4:1 F4:1 r:2'), (6, 'r:2 F4:1 E4:1 | D4:3 r:1'), (11, 'A3:1 C4:1 F4:2 | E4:.5 D4:.5 C4:2 r:1'),
                   (14, 'r:1 D4:1 G4:1 A4:1 | G4:1.5 E4:.5 D4:1 r:1'), (17, 'r:2 D4:1 F4:1 | A4:2.5 r:1.5 | G4:1 E4:1 C4:1.5 r:.5'),
                   (21, 'A4:1.5 G4:.5 F4:1.5 r:.5'), (23, 'r:1 Bb3:1 D4:1 F4:1 | G4:3 r:1'), (26, 'G4:1 F4:.5 Eb4:.5 D4:2 | Bb3:3 r:1'),
                   (29, 'r:1 A3:1 D4:2 | E4:3 r:1'), (32, 'r:2 A3:1.5 r:.5')): winds(c, bar, s, 66)
    t.states = {'full': ['tube', 'pluck', 'clock', 'worker_high', 'worker_low', 'lead'], 'search': ['tube', 'pluck', 'clock', 'lead'],
                'worker_A': ['tube', 'pluck', 'clock', 'worker_high', 'lead'], 'worker_B': ['tube', 'pluck', 'clock', 'worker_low', 'lead']}
    return t

def d02():
    t = Track('D02', '泵站／重啟或拆泵', 84, B84, 'D 小調', 'pump', HARM)
    t.bed('tube_low', 'tube', lambda t, r: tube_bed(t, tube_ev(t, .5), r), lvl=-31, rev=.45)
    bassline(t, 'pluck', 0); clock(t, 'clock', -30)
    # 重啟：高音像水般順著音階往下走，兩道水接力
    SC = {i: [2, 4, 5, 7, 9, 10, 0] for i in range(16)}; SC[12] = SC[13] = [2, 3, 5, 7, 9, 10, 0]
    for nm, inst, pan, off, lvl in (('water_harp', ('ms', 0, 46), -.4, 0, -25), ('water_glass', 'glass', .45, 4, -29)):
        w = t.part(nm, 'restart_water', inst, lvl=lvl, dist=.34, pan=pan, width=.5, hp=220, peaks=((2400, -2, .8),))
        for i, c in enumerate(HARM):
            sc = [q for q in range(60, 90) if q % 12 in SC[i]]; top = min((q for q in sc if q % 12 == c['up'][3] % 12 and q >= 76), default=79)
            if off: top = min((q for q in sc if q % 12 == c['up'][2] % 12 and q >= 72), default=74)
            k = sc.index(top); last = i % 4 == 3
            for j in range(8 if last else 9):
                w.n(i * 8 + off * .75 + .5 + j * .5, .9 if j < 8 else 2, sc[max(0, k - j)], 48 + 20 * np.sin(np.pi * (j + 1) / 10) + (6 if j % 2 else 0))
    s = t.part('water_strings', 'restart_water', ('ms', 20, 49), lvl=-32, dist=.55, width=.9, hp=200)
    pads(s, t, lambda c: [P('Bb4') if c['bass'] % 12 == 3 else P('D5')], 52)
    # 拆泵：低弦提早半拍起，鋪在和弦之前；上方只留一口空管
    for nm, inst, tr, lvl, pan in (('contrabass', ('ms', 0, 43), 0, -26, .1), ('cello', ('ms', 0, 42), 12, -26, -.12)):
        x = t.part(nm, 'teardown_low', inst, lvl=lvl, dist=.3, pan=pan, width=.6, sat=.5, lp=4200, hp=35)
        for i, c in enumerate(HARM):
            r = c['bass']; r = r if r >= 31 else r + 12; nx = HARM[(i + 1) % 16]['bass']; nx = nx if nx >= 31 else nx + 12
            x.n(i * 8 - .5, 5.4, r + tr, 74).swell(i * 8 - .5, 5.4, 46, 112, .4)
            if tr: x.n(i * 8 + 5, 1.2, r + tr + (7 if (r + 7) % 12 in SC[i] else 12), 60).n(i * 8 + 6.2, 1.1, r + tr + (2 if (r + 2) % 12 in SC[i] else 1), 56).swell(i * 8 + 5, 2.4, 50, 92, .5)
    e = t.part('empty_pipe', 'teardown_pipe', 'pipe', lvl=-28, dist=.5, pan=.42, width=0)
    for bar in (2, 6, 10, 14, 18, 22, 28, 31): e.n((bar - 1) * 4 + 2, 2.6, fold(t.ch(bar)['up'][1], 55, 67), 66)
    c = t.part('clarinet', 'lead', ('ms', 0, 71), lvl=-24.5, dist=.4, pan=-.14, width=.4, hp=120, lp=6200)
    for bar, s in ((4, 'r:2 F4:1 E4:1 | D4:3 r:1'), (8, 'r:1 E4:1 G4:1 E4:1 | D4:3 r:1'), (13, 'r:1 D4:1 A4:2 | G4:1 F4:.5 D4:1.5 r:1'), (19, 'E4:1.5 G4:.5 C4:2 | r:4'),
                   (22, 'r:2 D4:1 F4:1 | D4:1 Bb3:2 r:1'), (25, 'r:1 G4:1.5 F4:.5 Eb4:1 | D4:3 r:1'), (30, 'r:2 E4:1 D4:1 | E4:2.5 r:1.5')): winds(c, bar, s, 62)
    t.states = {'restart': ['tube', 'pluck', 'clock', 'restart_water', 'lead'], 'teardown': ['tube', 'pluck', 'clock', 'teardown_low', 'teardown_pipe', 'lead'],
                'undecided': ['tube', 'pluck', 'clock', 'lead'], 'evac_no_victory': ['tube', 'pluck', 'clock']}
    return t
