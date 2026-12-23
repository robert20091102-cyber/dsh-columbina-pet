"""A02–A06 共用時鐘：72 BPM、4/4、G 大調、32 小節；Gadd9｜D/F♯｜Em7｜Cmaj7 各兩小節 ×4 輪。1 拍 = 40000 samples。"""
from engine.core import *
BEAT = 40000; BARS = 32
def ch(b, c=('Gadd9', 'D/F#', 'Em7', 'Cmaj7')): return c[((b-1) % 8)//2]
CH = {'Gadd9': 'G2 D3 G3 B3 D4 A4', 'D/F#': 'F#2 D3 A3 D4 E4 F#4', 'Em7': 'E2 B2 G3 B3 D4 G4', 'Cmaj7': 'C3 G3 B3 E4 G4 B4'}

# ---- 最初那把琴：四輪變奏。旋律只給截尾的 D–A–B，完整句留給 A06 合約 ----
EP_MEL = """D4:1 A4:.5 B4:.5 r:2 | r:2 A4:.5!.85 G4:1.5 | r:1 F#4:1!.8 E4:.5 D4:1.5 | r:4 | B3:1 G4:.5 A4:.5 r:2 | r:1 B4:1 A4:.5 G4:1.5 | E4:1 B4:.5 G4:.5 r:2 | r:2 D4:.5!.7 E4:.5!.8 D4:1!.7
| r:.5 D4:.5 G4:.5 A4:.5 B4:2 | r:1 A4:.5 B4:.5 D5:2 | A4:1.5 F#4:.5 E4:2 | r:2 D4:.5!.8 E4:.5!.8 F#4:1 | G4:1.5 B4:.5 A4:2 | r:1 G4:.5 E4:.5 D4:2 | E4:1 G4:1 B4:1.5 A4:.5!.8 | G4:2.5 r:1.5
| r:1.5 B3:.5 D4:.5 A4:1.5 | r:4 | r:1.5 A3:.5 D4:.5 F#4:1.5 | r:2 E4:1!.8 D4:1!.7 | r:1.5 G3:.5 B3:.5 D4:1.5 | r:4 | r:1.5 G3:.5 B3:.5 E4:1.5 | r:1 D4:1!.8 E4:.5 G4:1.5
| G4:1 D5:.5 E5:.5 r:2 | r:1 D5:.5 B4:.5 A4:2 | r:4 | r:3 D4:.5!.7 E4:.5!.7 | G4:1 B4:.5 A4:.5 G4:2 | r:2 B3:.5!.8 D4:.5!.8 E4:1 | E4:1.5 D4:.5 B3:2 | r:4"""
EP_LH = """G2:4 | r:2 D3:2!.7 | F#2:4 | r:2 A2:2!.7 | E2:4 | r:2 B2:2!.7 | C2:4 | r:2 G2:2!.7
| G2:3 D3:1!.7 | G2:4!.8 | F#2:3 A2:1!.7 | F#2:4!.8 | E2:3 B2:1!.7 | E2:4!.8 | C2:3 G2:1!.7 | C3:2!.8 D3:2!.7
| G2:4 | r:3 B2:1!.6 | F#2:4 | r:3 D2:1!.6 | E2:4 | r:3 D2:1!.6 | C2:4 | r:4
| G2:4 | G2:4!.7 | F#2:4 | A2:4!.7 | E2:4 | D2:4!.7 | C2:4 | r:2 G2:2!.6"""
EP_RH = """D3+A3+B3:3 r:1 | r:4 | r:1 A3+D4:3 | r:2.5 A3+D4:1.5!.7 | G3+D4:3 r:1 | r:4 | r:1 E3+B3:3 | r:2.5 G3+B3:1.5!.7
| r:1 D3+B3:1.5 r:1.5 | r:1 G3+B3:1.5 r:1.5 | r:1 D3+A3:1.5 r:1.5 | r:1 A3+D4:1.5!.8 r:1.5 | r:1 G3+D4:1.5 r:1.5 | r:1 G3+B3:1.5!.8 r:1.5 | r:1 G3+B3:1.5 r:1.5 | r:2.5 E3+B3:1.5!.7
| D3+A3:4 | r:1 G3+B3:3!.7 | D3+A3:4 | r:1 A3+D4:3!.7 | B2+G3:4 | r:1 G3+B3:3!.7 | E3+G3:4 | r:1 E3+B3:3!.7
| r:2 D3+B3+D4:2 | r:4 | D3+A3+D4:3 r:1 | r:1 D3+A3:2!.7 r:1 | r:2 G3+D4:2 | r:4 | r:2 E3+G3:2 | r:1 E3+G3+B3:3!.7"""
def ep_core(mel=True, lh=True, rh=True, thin=False):
    kw = dict(pan=-.16, room={'room': -10, 'shop': -19}, eqs=[('pk', 330, -2.5, .8), ('pk', 230, -2.5, .7), ('pk', 1900, 2, .7)], human=(.007, .06), roll=.012, legato=1.12)
    a = Part('ep_mel', EP(age=4.5), vel=.62, gain=0, **kw).seq(1, EP_MEL) if mel else None
    b = Part('ep_lh', EP(age=4.5), vel=.5, gain=-5, **kw).seq(1, EP_LH) if lh else None
    c = Part('ep_rh', EP(age=4.5), vel=.4, gain=-6, **kw).seq(1, EP_RH) if rh else None
    return [p for p in (a, b, c) if p]
# ---- 很近的指腹撥弦：每輪換節奏，以和弦音索引書寫 ----
PL = {0: ("r:2 2:.5 4:.5!.9 3:1", "2:.5!.8 3:.5 r:3"), 1: ("0:1 r:.5 2:.5!.8 3:.5 r:1.5", "r:.5 2:.5!.8 3:.5 4:1 r:1.5"),
      2: ("0:.5 r:2.5 3:.5!.7 4:.5!.8", "3:1 2:.5!.8 4:.5 r:.5 3:.5!.8 2:1"), 3: ("r:1.5 2:.5 3:.5 4:1.5", "0:1!.9 r:1 3:1!.7 r:1")}
def idx(txt, bar, up=0):
    c = CH[ch(bar)].split(); return re.sub(r'(?<![:.\d!])(\d)(?=:)', lambda m: c[min(5, int(m[1])+up)], txt)
def pluck_core():
    p = Part('pluck', Pluck(soft=1.25, bright=.95), pan=.22, gain=-5, vel=.55, room={'room': -13}, eqs=[('hp', 70), ('pk', 210, -2, 1)], human=(.009, .09), legato=1.6)
    for b in range(1, 33): p.seq(b, idx(PL[(b-1)//8][(b-1) % 2], b))
    return p
# ---- A02 兩條互斥節奏軌 ----
def rhythm_recycle():
    """回收台：短齒。悶撥中提琴＋小木點，長短不均，每四小節缺一口。"""
    a = Part('teeth_pizz', Smp('vlap', ring=.45, rel=.05, bright=4200), pan=-.42, gain=-9, vel=.5, room={'room': -11}, eqs=[('hp', 160)], human=(.005, .1))
    c = Part('teeth_wood', One('wclick', 'pp|mp', bright=5200, rate=.8, hp=350), pan=.46, gain=-16, vel=.45, room={'room': -9}, human=(.004, .15))
    for b in range(1, 33):
        root = {'Gadd9': ('G3', 'D4'), 'D/F#': ('A3', 'D4'), 'Em7': ('G3', 'B3'), 'Cmaj7': ('G3', 'E4')}[ch(b)]
        if b % 4 == 0: a.seq(b, f"{root[0]}:.25 r:.5 {root[0]}:.25!.7 r:3"); c.seq(b, "r:1.5 C4:.25 r:2.25"); continue
        a.seq(b, f"{root[0]}:.25 r:.5 {root[0]}:.25!.7 r:.5 {root[1]}:.25!.9 r:.25 {root[0]}:.25!.8 r:.5 {root[0]}:.25!.6 r:.5 {root[1]}:.25!.7 r:.25" if b % 2 else f"r:.5 {root[0]}:.25!.7 r:.75 {root[1]}:.25!.9 r:.25 {root[0]}:.25 r:.75 {root[0]}:.25!.6 r:.75")
        c.seq(b, "r:.5 C4:.25!.7 r:.75 C4:.25 r:1.25 C4:.25!.7 r:.75" if b % 2 else "r:1 C4:.25!.8 r:1.75 C4:.25!.6 r:.75")
    return [a, c]
def rhythm_repair():
    """維修架：長氣。低音單簧管位置的長弓形力度，每兩小節一口，木琴只在起點輕碰一下。"""
    a = Part('longair_clar', Smp('clar', 1, atk=.35, rel=.55, bright=3200, shape=.55), pan=-.38, gain=-9, vel=.42, room={'room': -10, 'shop': -14}, eqs=[('hp', 90)])
    m = Part('longair_mallet', Smp('mar', bright=1700, ring=60), pan=.42, gain=-11, vel=.42, room={'room': -9, 'shop': -16})
    L = {'Gadd9': ('D3', 'B3'), 'D/F#': ('D3', 'A3'), 'Em7': ('E3', 'G3'), 'Cmaj7': ('E3', 'G3')}
    for i, b in enumerate(range(1, 33, 2)):
        x, y = L[ch(b)]; x, y = (y, x) if (i//4) % 2 else (x, y)
        a.add((b-1)*4, x, 3.5); a.add((b-1)*4+4, y, 3.2); m.add((b-1)*4, x, 4); m.add((b-1)*4+(6 if i % 2 else 4), y, 3, .34)
    return [a, m]
# ---- A03 增量：升降梯低音由下向上五度、遠處泛音；第一車到貨後才有右側第二把撥弦 ----
def inc03():
    cb = Part('elevator_cb', Smp('cb', 1, atk=.18, rel=.5, bright=2600, shape=.2), pan=.06, gain=-9, vel=.55, room={'room': -13, 'shop': -14}, eqs=[('hp', 32), ('pk', 180, 2, .8)], human=(.01, .04))
    for r in range(4):
        o = r*32
        if r % 2 == 0:
            cb.add(o, 'G1', 7.6, gliss=(3.5, 6.2, 7)); cb.add(o+8, 'D2', 7, .5); cb.add(o+16, 'E2', 7, .45); cb.add(o+24, 'C2', 6.8, .5)
        else:
            cb.add(o, 'G2', 7, .45); cb.add(o+8, 'F#2', 7, .45); cb.add(o+16, 'E2', 7, .45); cb.add(o+24, 'C2', 7.8, .55, gliss=(4, 6.8, 7))
    hv = Part('harmonic_vln', Smp('vln', 1, atk=.7, rel=1.4, bright=5200, shape=.5), pan=-.55, gain=-13, vel=.34, room={'dry': -9, 'far': -2}, eqs=[('hp', 700)])
    hh = Part('harmonic_harp', Smp('harp', bright=5200, ring=60), pan=.6, gain=-13, vel=.42, room={'dry': -8, 'far': -3}, eqs=[('hp', 600)])
    for t, n, d in [(4, 'D6', 6.5), (20, 'B5', 6), (40, 'A5', 6), (56, 'G5', 6), (66, 'B5', 5), (84, 'D6', 6), (104, 'F#5', 6), (120, 'E6', 5.5)]: hv.add(t, n, d)
    for t, n in [(7, 'A6'), (12, 'F#6'), (30, 'E6'), (38, 'D6'), (47, 'A6'), (61, 'B6'), (71, 'G6'), (78, 'D6'), (95, 'G6'), (102, 'D6'), (111, 'A6'), (117, 'B6')]: hh.add(t, n, 4)
    return [cb, hv, hh]
def answer03():
    p = Part('pluck2_answer', Smp('harp', bright=4200, ring=1.6, rel=.25), pan=.68, gain=-6, vel=.52, room={'room': -11, 'shop': -14}, eqs=[('hp', 110)], human=(.011, .08))
    T = """r:3 G4:.5!.8 D4:.5 | r:4 | r:3 A4:.5!.8 F#4:.5 | D4:1 r:3 | r:3 G4:.5!.8 E4:.5 | B3:1 r:3 | r:3 E4:.5 G4:.5!.8 | r:4
| r:4 | r:3 D4:.5!.8 G4:.5 | r:4 | r:2.5 A3:.5 D4:1 | r:4 | r:3 B3:.5!.8 E4:.5 | r:4 | r:2.5 G3:.5 E4:1
| r:4 | r:1.5 G4:.5 A4:.5!.9 D4:1.5 | r:4 | r:.5 A3:.5 D4:1 r:2 | r:4 | r:1.5 E4:.5 G4:.5!.9 B3:1.5 | r:4 | r:3 E4:.5 G4:.5!.8
| r:2.5 B3:.5 D4:1 | r:4 | r:2.5 F#4:.5!.8 A4:1 | r:1 D4:1 r:2 | r:3 E4:.5!.8 B3:.5 | r:4 | r:3 G4:.5!.8 E4:.5 | r:1.5 G3:.5 B3:.5 E4:1.5"""
    return [p.seq(1, T)]
# ---- A04 三班接句。每句標明誰吹；缺人時由下一班代吹 ----
TUNE = [('fl', 1, "r:2 B4:.5!.8 D5:.5 E5:1 | D5:2 r:2"), ('cl', 3, "r:3 D4:.5!.8 F#4:.5 | A4:1.5 F#4:.5 E4:1 D4:1"), ('bn', 5, "r:2 B2:.5!.8 E3:.5 G3:1 | B3:1.5 A3:.5!.9 G3:2"), ('fl', 7, "r:2 E5:1 D5:1 | B4:2.5 r:1.5"),
 ('bn', 9, "G3:3 A3:1 | B3:3 r:1"), ('cl', 11, "r:2 A4:1 B4:1 | A4:2.5 r:1.5"), ('fl', 13, "r:2 D5:1 E5:1 | G5:1.5 E5:.5 D5:2"), ('bn', 15, "G3:2 E3:2 | E3:1 G3:1 B3:1.5 r:.5"),
 ('cl', 17, "r:3 D4:.5!.8 G4:.5 | B4:1.5 A4:.5 G4:1 D4:1"), ('fl', 19, "F#4:1 r:3 | r:.5 A4:.5 D5:1 F#5:1 E5:1"), ('bn', 21, "r:4 | r:.5 E3:.5!.8 G3:.5 B3:.5 D4:1 B3:1"), ('cl', 23, "G3:1.5 r:2.5 | B4:3 r:1"),
 ('fl', 25, "r:2 B4:1 D5:1 | r:4"), ('cl', 26, "G4:2 D4:2"), ('bn', 27, "r:1 D3:1 F#3:1 A3:1 | D4:1.5 A3:1.5 r:1"), ('fl', 29, "r:2 D5:2 | B4:2.5 r:1.5"), ('bn', 31, "r:2 D3:1 E3:1 | G3:2 r:2"), ('cl', 32, "r:1 E4:.5!.8 G4:.5 A4:1 r:1")]
WW = {'fl': dict(inst=Smp('flutev', 1, atk=.05, rel=.16, bright=5200, shape=.28), pan=-.5, gain=-5), 'cl': dict(inst=Smp('clar', 1, atk=.045, rel=.15, bright=4600, shape=.25), pan=.48, gain=-4.5), 'bn': dict(inst=Smp('bsnv', 1, atk=.04, rel=.15, bright=4200, shape=.22), pan=-.2, gain=-4.5)}
def ww(who, name): return Part(name, vel=.55, room={'room': -12, 'shop': -12}, eqs=[('hp', 90)], human=(.012, .06), legato=1.02, **WW[who])
def trio():
    o = {k: ww(k, k) for k in WW}
    for w, b, t in TUNE: o[w].seq(b, t)
    return list(o.values())
COVER = {'fl': 'cl', 'cl': 'fl', 'bn': 'cl'}
def cover(gone):
    """缺 gone 時，由 COVER[gone] 代吹其樂句：長笛接單簧管同音高（低於 C4 則高八度）；單簧管接低音管一律高八度。"""
    w = COVER[gone]; p = ww(w, f'cover_{gone}_by_{w}'); p.vel = .48
    for g, b, t in TUNE:
        if g != gone: continue
        tr = 12 if gone == 'bn' else (12 if any(P(q) < 60 for q in re.findall(r'[A-G]#?\d(?=:)', t)) and w == 'fl' else 0); p.seq(b, t, tr=tr)
    return [p]
def tune_events(parts): return sorted((e['beat'], e['n'] % 12, e['dur']) for p in parts for e in p.ev)
def warm04():
    """食堂熱氣：木琴極弱滾奏與中提琴，和弦換氣點錯開。"""
    v = Part('warm_vla', Smp('vla', 1, atk=.6, rel=.9, bright=2400, shape=.4), pan=.3, gain=-12, vel=.36, room={'room': -12, 'shop': -9}, eqs=[('hp', 130)])
    m = Part('warm_mallet', Smp('mar', bright=1500, ring=2.), pan=-.35, gain=-14, vel=.4, room={'shop': -7}, human=(.02, .18))
    V = {'Gadd9': ('D3', 'B3'), 'D/F#': ('D3', 'A3'), 'Em7': ('E3', 'B3'), 'Cmaj7': ('E3', 'G3')}
    for i, b in enumerate(range(1, 33, 2)):
        x, y = V[ch(b)]; v.add((b-1)*4+(i % 3)*.5, x, 7-(i % 3)*.5); v.add((b-1)*4+1+(i % 2), y, 6)
        if i % 2 == 0:
            for k in range(10): m.add((b-1)*4+4+k*.25, x if k % 2 else y, .5, .16+.24*np.sin(np.pi*(k+.5)/10))
    return [v, m]
def night04():
    """夜間：同一條旋律改弓奏，中提琴接高句、大提琴接低句，力度減半。與三重奏互斥。"""
    a = Part('night_vla', Smp('vla', 1, atk=.16, rel=.4, bright=3000, shape=.35), pan=-.4, gain=-5, vel=.42, room={'room': -12, 'shop': -8}, human=(.015, .05), legato=1.05)
    b = Part('night_vc', Smp('celli', 1, atk=.16, rel=.4, bright=2600, shape=.35), pan=.4, gain=-5, vel=.42, room={'room': -12, 'shop': -8}, human=(.015, .05), legato=1.05)
    for w, br, t in TUNE: (b if w == 'bn' else a).seq(br, t, tr=-12 if w == 'fl' else 0)
    return [a, b]
# ---- A05 增量：毛氈鼓、低銅管、一顆會走遠的法國號 ----
def inc05():
    d = Part('felt_drum', Felt(), pan=0, gain=-11, vel=.55, room={'room': -14, 'shop': -15}, human=(.006, .08))
    for b in range(1, 33):
        if b % 8 == 0: continue
        if b % 2: d.add((b-1)*4, 'G1', 1, .6); d.add((b-1)*4+2.5, 'G1', 1, .34)
        else: d.add((b-1)*4+(1.5 if b % 4 == 0 else 2), 'G1', 1, .42)
    t = Part('low_brass', Smp('tbn', 1, atk=.28, rel=.6, bright=1900, shape=.45), pan=.34, gain=-12, vel=.4, room={'room': -12, 'shop': -9}, eqs=[('hp', 60)])
    L = {'Gadd9': 'D3', 'D/F#': 'D3', 'Em7': 'E3', 'Cmaj7': 'C3'}
    for i, b in enumerate(range(1, 33, 2)): t.add((b-1)*4+(0 if i % 4 else 1), L[ch(b)], 5.5 if i % 2 else 6.5)
    return [d, t]
def guard05(far):
    nm = 'guard_far' if far else 'guard_near'
    p = Part(nm, Smp('horn', 1, atk=.3, rel=.7, bright=1700 if far else 2900, shape=.5), pan=-.72 if far else -.36, gain=-15 if far else -11, vel=.42, room={'dry': -15, 'far': 0} if far else {'room': -12, 'shop': -10}, eqs=[('hp', 220 if far else 80)])
    H = {'Gadd9': 'B3', 'D/F#': 'A3', 'Em7': 'B3', 'Cmaj7': 'G3'}
    for i, b in enumerate(range(1, 33, 2)):
        if i in (3, 11): continue
        p.add((b-1)*4+1, H[ch(b)], 5.8)
    return [p]
# ---- A06 重新配器：取代 A03–A05 增量（互斥），把前四層改成留白的室內編制 ----
def inc06():
    hp = Part('re_harp', Smp('harp', bright=4300, ring=2), pan=.55, gain=-6, vel=.5, room={'room': -12, 'shop': -11}, eqs=[('hp', 110)])
    hp.seq(1, """r:3 G4:.5!.8 D4:.5 | r:4 | r:4 | D4:1 r:3 | r:3 G4:.5!.8 E4:.5 | r:4 | r:4 | r:4 | r:4 | r:3 D4:.5!.8 G4:.5 | r:4 | r:4 | r:4 | r:3 B3:.5!.8 E4:.5 | r:4 | r:2.5 G3:.5 E4:1
| r:4 | r:1.5 G4:.5 A4:.5!.9 D4:1.5 | r:4 | r:4 | r:4 | r:1.5 E4:.5 G4:.5!.9 B3:1.5 | r:4 | r:4 | r:2.5 B3:.5 D4:1 | r:4 | r:4 | r:4 | r:3 E4:.5!.8 B3:.5 | r:4 | r:4 | r:1.5 G3:.5 B3:.5 E4:1.5""")
    vp = Part('re_pizz', Smp('cellip', ring=1.6, rel=.15, bright=3200), pan=-.3, gain=-8, vel=.52, room={'room': -12, 'shop': -14})
    cb = Part('re_cb', Smp('cbp', ring=60, rel=.4, bright=2600), pan=.05, gain=-8, vel=.6, room={'room': -14}, eqs=[('pk', 170, 2, .8)])
    R = {'Gadd9': ('G1', 'D2', 'G2', 'D3'), 'D/F#': ('F#1', 'D2', 'A2', 'D3'), 'Em7': ('E1', 'B1', 'G2', 'B2'), 'Cmaj7': ('C2', 'G2', 'G2', 'E3')}
    for i, b in enumerate(range(1, 33, 2)):
        x, y, u, w = R[ch(b)]; o = (b-1)*4; cb.add(o, x, 3); cb.add(o+(5.5 if i % 2 else 6), y, 1.5, .42)
        vp.add(o+1.5, u, .5, .4); vp.add(o+2, w, .7); 
        if i % 4 != 3: vp.add(o+4.5, u, .5, .36); vp.add(o+5, w, .7, .46)
    ws = Part('re_woodwind', Smp('clar', 1, atk=.06, rel=.2, bright=3600, shape=.3), pan=.35, gain=-6, vel=.45, room={'room': -12, 'shop': -10}, eqs=[('hp', 90)])
    for w, b, t in TUNE:
        if (w, b) in (('cl', 3), ('cl', 17), ('cl', 32)): ws.seq(b, t)
    bn = Part('re_bassoon', Smp('bsnv', 1, atk=.05, rel=.2, bright=3400, shape=.3), pan=-.45, gain=-6, vel=.45, room={'room': -12, 'shop': -10})
    bn.seq(13, "r:2 B2:.5!.8 E3:.5 G3:1 | B3:1.5 A3:.5!.9 G3:2").seq(22, "r:.5 E3:.5!.8 G3:.5 B3:.5 D4:1 B3:1")
    hn = Part('re_horn', Smp('horn', 1, atk=.35, rel=.8, bright=2300, shape=.5), pan=-.55, gain=-11, vel=.4, room={'dry': -5, 'hall': -4}, eqs=[('hp', 90)])
    for b, n in [(9, 'D3'), (11, 'A3'), (15, 'G3'), (25, 'D3'), (31, 'E3')]: hn.add((b-1)*4, n, 6.5)
    d = Part('re_felt', Felt(), gain=-11, vel=.5, room={'room': -14, 'hall': -20})
    for b in range(1, 33, 4): d.add((b-1)*4, 'G1', 1, .58); d.add((b-1)*4+6, 'G1', 1, .36); d.add((b-1)*4+10.5, 'G1', 1, .3)
    return [hp, vp, cb, ws, bn, hn, d]
STN = {1: [(2, 'D4', 'G4'), (18, 'B3', 'E4')], 2: [(7, 'E4', 'G4'), (24, 'B3', 'G4')], 3: [(12, 'A3', 'D4'), (30, 'G3', 'B3')]}   # 每組為該四小節唯一的站點；第 13–16、25–28 小節全站沉默
def station(k):
    ins, pan, room, g = {1: (Smp('mar', bright=3000, ring=60), -.78, {'dry': -3, 'hall': -8}, -8), 2: (Smp('clars', bright=4200, ring=60), .8, {'dry': -4, 'hall': -8}, -9), 3: (Smp('horn', 1, atk=.05, rel=.35, bright=2000, shape=.3), -.6, {'dry': -9, 'far': -2}, -10)}[k]
    p = Part(f'station{k}', ins, pan=pan, gain=g, vel=.55, room=room)
    for b, x, y in STN[k]: o = (b-1)*4+(1 if k == 3 else 2); p.add(o, x, .9 if k == 3 else .5); p.add(o+(1 if k == 3 else .5), y, 1.6 if k == 3 else 1, .5)
    return [p]
def contract():
    """首份跨區合約：第 27 小節 D–A–B–F♯ 完整句，中提琴＋單簧管＋遠一點的法國號；第 29 小節由原本的電鋼琴 G 接住。"""
    o = []
    for k, ins, pan, g, rm in [('home_vla', Smp('vla', 1, atk=.07, rel=.4, bright=4200, shape=.2), -.32, -2, {'room': -12, 'shop': -9}), ('home_clar', Smp('clar', 1, atk=.05, rel=.35, bright=4200, shape=.2), .34, -3, {'room': -12, 'shop': -9}), ('home_horn', Smp('horn', 1, atk=.09, rel=.6, bright=2500, shape=.2), .05, -9, {'dry': -6, 'hall': -3})]:
        o.append(Part(k, ins, pan=pan, gain=g, vel=.6, room=rm, legato=1.04, human=(.006, .03)).seq(27, "D4:1 A4:.5 B4:.5 F#4:2", tr=-12 if k == 'home_horn' else 0))
    return o

MASTER = {'A02-A06': (-18.5, 'A02_lab_recycle')}
def build():
    s = Song('A02-A06', BEAT, BARS)
    stems = {'core_ep': ep_core(), 'core_pluck': [pluck_core()], 'rhythm_recycle': rhythm_recycle(), 'rhythm_repair': rhythm_repair(),
     'inc03_lift': inc03(), 'inc03_answer': answer03(), 'inc04_warm': warm04(), 'inc04_trio_fl': [trio()[0]], 'inc04_trio_cl': [trio()[1]], 'inc04_trio_bn': [trio()[2]],
     'inc04_cover_fl': cover('fl'), 'inc04_cover_cl': cover('cl'), 'inc04_cover_bn': cover('bn'), 'inc04_night_bowed': night04(),
     'inc05_wall': inc05(), 'inc05_guard_near': guard05(0), 'inc05_guard_far': guard05(1),
     'inc06_reorch': inc06(), 'inc06_station1': station(1), 'inc06_station2': station(2), 'inc06_station3': station(3), 'inc06_contract': contract()}
    core = ['core_ep', 'core_pluck']; i3 = ['inc03_lift', 'inc03_answer']; t = ['inc04_trio_fl', 'inc04_trio_cl', 'inc04_trio_bn']; i4 = ['inc04_warm']+t; i5 = ['inc05_wall', 'inc05_guard_near']; st = ['inc06_station1', 'inc06_station2', 'inc06_station3']
    mixes = {'A02_lab_recycle': core+['rhythm_recycle'], 'A02_lab_repair': core+['rhythm_repair'], 'A02_lab_blackout': ['core_ep'],
     'A03_outpost': core+i3, 'A03_outpost_before-first-truck': core+i3[:1], 'A04_settlement': core+i3+i4,
     'A04_settlement_night': core+i3[:1]+['inc04_warm', 'inc04_night_bowed'], 'A04_settlement_short-shift_no-bassoon': core+i3+['inc04_warm']+t[:2]+['inc04_cover_bn'],
     'A05_military': core+i3+i4+i5, 'A05_military_guard-outside': core+i3+i4+['inc05_wall', 'inc05_guard_far'], 'A06_region': core+['inc06_reorch']+st, 'A06_region_contract': core+['inc06_reorch']+st+['inc06_contract'],
     'INC03': i3, 'INC04': i4, 'INC05': i5, 'INC06': ['inc06_reorch']+st}
    return s, stems, mixes
