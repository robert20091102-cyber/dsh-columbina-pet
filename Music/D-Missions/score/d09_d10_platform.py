"""D09／D10 折返線月台。104 BPM、B 小調。"""
from common import *
HARM = H("""
Bm9 B1 | F#3 B3 D4 C#5
Bm/A A1 | F#3 B3 D4 F#4
Gmaj7 G1 | D3 B3 D4 F#4
Em9 E2 | G3 B3 D4 F#4
Bm B1 | F#3 B3 D4 F#4
F#m7 F#1 | C#3 A3 E4 F#4
G6 G1 | D3 B3 D4 E4
Asus4 A1 | E3 A3 D4 E4
Bm B1 | F#3 B3 D4 F#4
D/A A1 | F#3 A3 D4 F#4
Gmaj7 G1 | D3 B3 D4 F#4
Em9 E2 | G3 B3 D4 F#4
C#m7b5 C#2 | G3 B3 E4 G4
G/B B1 | G3 B3 D4 G4
F#sus4 F#1 | F#3 B3 C#4 F#4
F#5 F#1 | F#3 C#4 F#4 C#5
""")
B104 = 27692
def half_gap(b): return b % 4 >= 3.4       # 空車門的半拍：每小節最後半拍不起音

def wheels(t, near):
    """遠輪：鋼軌接縫的雙擊加低頻滾動，全程隔著距離；有節奏感但不像腳步。"""
    p = t.part('rail_joint', 'wheels', 'rail', lvl=-28 if not near else -30, dist=.62, pan=-.3, width=0, hp=55, lp=1500, human=2)
    q = t.part('rail_far', 'wheels', 'rail', lvl=-32, dist=.75, pan=.45, width=0, hp=70, lp=1100, human=2)
    for bar in range(1, 33):
        r = fold(t.ch(bar)['bass'], 42, 54)
        for o in (0, 2):
            b = (bar - 1) * 4 + o; p.n(b, .3, r, 78).n(b + .25, .3, r + 7 if (r + 7) % 12 != 8 else r, 60)
            if bar % 2: q.n(b + 1, .3, r + 12, 60).n(b + 1.25, .3, r + 12, 46)
    def sh(F): return np.exp(-.5 * (np.log2(np.maximum(F, 1) / 105) / .7) ** 2) + .10 * np.exp(-.5 * (np.log2(np.maximum(F, 1) / 620) / .5) ** 2)
    t.bed('rolling', 'wheels', lambda t, r: noise_bed(t, r, sh, lambda b: .75 + .25 * np.sin(2 * np.pi * b / 2 - .6) * (.6 + .4 * np.sin(2 * np.pi * b / 32))), lvl=-36, rev=.35)

def bass(t, stem, gap, lvl=-24):
    p = t.part('upright', stem, ('ms', 0, 32), lvl=lvl, dist=.1, width=.3, sat=.9, lp=4500)
    for bar in range(1, 33):
        c = t.ch(bar); r = fold(c['bass'], 30, 42); f = fold(c['up'][1], r + 3, r + 15); b = (bar - 1) * 4
        for o, d, q, v in (((0, .9, r, 82), (1.5, .8, f, 62), (2.5, .7, r + 12, 60)) if gap else ((0, .7, r, 86), (1, .4, r, 60), (1.5, .4, f, 66), (2.5, .4, r, 70), (3, .4, r + 12, 62), (3.5, .4, f, 56))): p.n(b + o, d, q, v)

def d09():
    t = Track('D09', '折返線月台／護送上車', 104, B104, 'B 小調', 'platform', HARM)
    wheels(t, 0); bass(t, 'drive', 0)
    # 兩段短音：左車門問、右車門答，各兩個音
    A = t.part('door_left', 'calls', ('ms', 0, 12), lvl=-26, dist=.26, pan=-.6, width=.3, hp=160); A2 = t.part('door_left_reed', 'calls', ('ms', 0, 71), lvl=-29, dist=.34, pan=-.5, width=.3, hp=160, lp=5000)
    D = t.part('door_right', 'calls', ('ms', 0, 12), lvl=-26, dist=.26, pan=.6, width=.3, hp=160); D2 = t.part('door_right_reed', 'calls', ('ms', 0, 70), lvl=-29, dist=.34, pan=.5, width=.3, hp=120, lp=5000)
    for bar in range(1, 33):
        u = t.ch(bar)['up']; b = (bar - 1) * 4; a, c = fold(u[1], 66, 78), fold(u[2], 66, 78); e, f = fold(u[3], 61, 73), fold(u[1], 61, 73)
        if bar % 4 in (1, 2):
            for x in (A, A2): x.n(b + .5, .35, a, 72).n(b + 1, .6, c, 78)
        if bar % 4 in (1, 2, 3):
            for x in (D, D2): x.n(b + 2.5, .35, e, 68).n(b + 3, .6, f, 74)
    mg = t.part('drive_mute', 'drive', 'mute', lvl=-27.5, dist=.14, pan=-.22, width=0, hp=130)   # 悶撥給 16 分顆粒，弓弦只負責厚度
    v = t.part('drive_strings', 'drive', ('ms', 0, 48), lvl=-29, dist=.26, pan=-.15, width=.8, hp=150, lp=6500, human=6)
    z = t.part('drive_pizz', 'drive', ('ms', 0, 45), lvl=-27, dist=.2, pan=.3, width=.6, hp=140)
    for bar in range(1, 33):
        u = [fold(x, 54, 66) for x in t.ch(bar)['up'][:3]]
        v.pat(bar, 'X.oxx.oxX.oxx.x.' if bar % 4 else 'X.oxx.oxX...x...', lambda k, b, u=u: u[(0, 0, 1, 2, 1, 0, 2, 1, 0, 1)[k % 10]], 66, dur=.18)
        mg.pat(bar, 'X.oxx.oxX.oxx.x.' if bar % 4 else 'X.oxx.oxX...x...', lambda k, b, u=u: u[(0, 0, 1, 2, 1, 0, 2, 1, 0, 1)[k % 10]], 64, dur=.3)
        z.pat(bar, 'x.....x.....x...', lambda k, b, u=u: u[k % 3] + 12, 62, dur=.3)
    # 護盾開口：多次普攻打破與反擊破盾共用；只有「打開了」的亮層，不分打法
    s = t.part('opening_trem', 'shield_open', ('ms', 20, 44), lvl=-31, dist=.45, pan=0, width=1., hp=260, lp=7500)
    pads(s, t, lambda c: [fold(c['up'][2], 69, 81), fold(c['up'][1], 64, 76)], 60, sw=(64, 104))
    h = t.part('opening_harp', 'shield_open', ('ms', 0, 46), lvl=-28, dist=.3, pan=.35, width=.6, hp=220)
    for bar in range(1, 33): h.pat(bar, 'x.x.x.x.x.......' if bar % 2 else '..x.x.x.........', lambda k, b, u=t.ch(bar)['up']: fold(u[(k + 1) % 4], 66, 78) + 12 * (k > 2), 58, dur=.8)
    c = t.part('horn', 'lead', ('ms', 0, 60), lvl=-24, dist=.42, pan=.1, width=.5, hp=110, lp=5500)
    for bar, x in ((3, 'r:1 B3:1 D4:1 F#4:1 | E4:1 D4:2 r:1'), (7, 'r:2 G4:1 F#4:1 | D4:2.5 r:1.5'), (11, 'r:1 A3:1 C#4:1 E4:1 | F#4:2.5 r:1.5'), (15, 'r:1 E4:1 D4:1 A3:1 | E4:2.5 r:1.5'),
                   (17, 'r:1 F#4:1.5 D4:.5 B3:1 | A3:1 D4:2 r:1'), (21, 'r:1 D4:1 G4:1 F#4:1 | D4:2.5 r:1.5'), (25, 'r:1 E4:1.5 G4:.5 E4:1 | D4:1 B3:1.5 r:1.5'), (29, 'r:2 B3:1 C#4:1 | F#4:2.5 r:1.5')): winds(c, bar, x, 70)
    core = ['wheels', 'calls', 'drive', 'lead']
    t.states = {'escort': core, 'shield_down': core + ['shield_open'], 'approach': ['wheels', 'calls']}
    return t

def d10():
    t = Track('D10', '月台／回程留一節', 104, B104, 'B 小調', 'platform', HARM)
    wheels(t, 1); bass(t, 'bass', 1, -25)
    p = t.part('strings', 'bed', ('ms', 0, 49), lvl=-29.5, dist=.5, width=1., hp=130, lp=5000); pads(p, t, lambda c: c['up'][:3], 56)
    g = t.part('nylon', 'bed', ('ms', 0, 24), lvl=-27.5, dist=.22, pan=-.25, width=.5, hp=110)
    for bar in range(1, 33):
        u = t.ch(bar)['up']
        for i, (o, k) in enumerate(((.5, 0), (1, 1), (1.5, 2), (2, 3), (3, 1)) if bar % 2 else ((.5, 1), (1.5, 3), (2, 2), (2.5, 1))): g.n((bar - 1) * 4 + o, 1.2, u[k], 56 + 5 * (i % 3))
    # 先載工班／先載泵：兩組獨立、可逆，疊起來互相讓位
    c = t.part('crew_wood', 'crew_first', 'woodbar', lvl=-26.5, dist=.2, pan=-.5, width=0, hp=180); c2 = t.part('crew_pizz', 'crew_first', ('ms', 0, 45), lvl=-28, dist=.24, pan=-.38, width=.5, hp=150)
    m = t.part('pump_marimba', 'pump_first', ('ms', 0, 12), lvl=-26, dist=.22, pan=.48, width=.4, hp=70, lp=5000); m2 = t.part('pump_cello', 'pump_first', ('ms', 0, 42), lvl=-29, dist=.34, pan=.35, width=.5, hp=70, lp=3500)
    for bar in range(1, 33):
        u = t.ch(bar)['up']; hi = [fold(x, 66, 78) for x in u[1:4]]; lo = [fold(x, 45, 57) for x in u[:3]]
        c.pat(bar, '..x...x.....x...' if bar % 2 else '..x.x.......x...', lambda k, b, h=hi: h[k % 3], 66); c2.pat(bar, '......x.........' if bar % 2 else '....x...........', hi[1] - 12, 60, dur=.4)
        m.pat(bar, 'x...x...x.x.....' if bar % 2 else 'x...x.....x.....', lambda k, b, l=lo: l[(0, 1, 2, 1)[k % 4]], 68, dur=.8)
        if bar % 2: m2.n((bar - 1) * 4, 6.8, lo[0], 58).swell((bar - 1) * 4, 6.8, 50, 98, .4)
    # 二聲部：第一聲部的句子刻意在半途停下；列車重回，第二聲部接完。
    # 第 19 小節是本組唯一的完整 D4 A4 B4 F#4（四分、八分、八分、二分），由兩人各奏一半，缺一人就不完整。
    a = t.part('voice1_clarinet', 'voice1', ('ms', 0, 71), lvl=-24, dist=.34, pan=-.2, width=.4, hp=130, lp=6500)
    b = t.part('voice2_flute', 'voice2', ('ms', 0, 73), lvl=-24, dist=.34, pan=.22, width=.4, hp=200, lp=8000)
    for bar, x in ((2, 'r:1 F#4:1 B4:1 r:1'), (4, 'A4:1 F#4:1 D4:1 r:1'), (6, 'r:1 D4:1 G4:1 r:1'), (8, 'G4:1 F#4:1 E4:1 r:1'), (10, 'r:1 F#4:1 B4:1 r:1'), (12, 'A4:1 E4:1 C#4:1 r:1'), (14, 'r:1 D4:1 E4:1 r:1'), (16, 'r:1 E4:1 D4:1 r:1'),
                   (19, 'D4:1 A4:.5 r:2.5'), (22, 'r:1 B4:1 A4:1 r:1'), (24, 'G4:1 F#4:1 E4:1 r:1'), (26, 'r:1 G4:1 E4:1 r:1'), (28, 'D4:1 G4:1 B4:1 r:1'), (30, 'r:1 C#4:1 F#4:1 r:1')): winds(a, bar, x, 66)
    for bar, x in ((3, 'r:3 D5:1 | r:4'), (4, 'r:2 B4:1 A4:1 | G4:2 r:2'), (7, 'r:2 B4:1 D5:1 | r:4'), (8, 'r:3 D5:1 | D5:2 B4:1 r:1'), (11, 'C#5:1 A4:2 r:1'), (12, 'r:2 E5:1 C#5:1 | B4:2.5 r:1.5'), (15, 'E5:1.5 D5:.5 A4:1 r:1'),
                   (17, 'D5:1.5 C#5:.5 B4:1 r:1'), (19, 'r:1.5 B4:.5 F#4:2'), (21, 'r:2 B4:1 D5:1 | r:3 F#5:1 | D5:2 r:2'), (25, 'r:1 B4:1 E5:1 G4:1 | r:4'), (27, 'r:2 D5:1 B4:1 | r:3 D5:1 | C#5:2 B4:1 r:1'), (31, 'C#5:1 F#5:2 r:1')): winds(b, bar, x, 64)
    for q in t.parts:                                                 # 保證半拍真的空著（長音與聲部延續不算起音）
        if q.stem in ('bass', 'crew_first', 'pump_first') or q.name == 'nylon': assert not any(half_gap(n[0]) for n in q.notes), q.name
    core = ['wheels', 'bass', 'bed', 'voice1']
    t.states = {'all_returned': core + ['crew_first', 'pump_first', 'voice2'], 'one_car_waiting': core, 'crew_first': core + ['crew_first'], 'pump_first': core + ['pump_first'], 'both_loaded_waiting': core + ['crew_first', 'pump_first']}
    return t
