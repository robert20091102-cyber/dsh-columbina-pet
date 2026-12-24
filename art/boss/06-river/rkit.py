"""06 懸江水府：六道閘肋、石欄、繫纜座、河面與兩岸。東側是高水位的靜水，西側是壩下急流。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
WOODCRATE[0] = True
F = {"id": "river", "name": "懸江水府", "size": [60, 48], "cut": 9, "p": [30, 41], "out": [50, 36], "obj": [[10, 17], [50, 27]], "e": [[30, 8]], "wall": [[6, 23, 5, 5], [49, 14, 5, 5]], "low": [[15, 33, 5, 2], [40, 11, 5, 2]]}
SIZE = dict(Room=(60, 48), D=(16, 18), C=(44, 80), B=(40, 102), B2=(40, 102), A=(38, 94)); OFF = offsets(SIZE, 30)
# 帶砂的赭白石、黑銅、曬淡的褐紅漆、灰藍濁水
ST, STL, STD, STW = 'Stone#c8bca3', 'Stone#d6ccb6', 'Stone#a69b86', 'Stone#8d8778'; PV, PVL, PVD, PVJ = 'Deck#c0b6a1', 'Deck#d3cab6', 'Deck#a59c8a', 'Deck#dfd7c4'; BRZ, BRD, BRL = 'Metal#6b6353', 'Metal#4d4941', 'Metal#8f8468'; RED, RDK, RDL = 'Paint#8f5f50', 'Paint#74493f', 'Paint#a87766'; TILE_ = 'Paint#566364'; WOOD, WDK, WDL = 'Wood#8a6f58', 'Wood#66523f', 'Wood#a88f72'; REED = 'Cloth#b5a583'; HI, LO, FOAM = 'Flow#8b9ba1', 'Flow#7c8f96', 'Flow#c9d2d1'; SAND, SNW, SNL = 'Deck#c4b08c', 'DeckWet#97866b', 'Deck#d2c1a0'; ROPE = 'Paint#a08c6a'; YH, YL = -1.6, -14.
RIBS = [-15., 3., 21., 39., 57., 75.]
def d_gaugepost(d, w, h, im):
    d.rectangle((0, 0, w, h), fill='#ddd6c4'); q = font(int(w * .42))
    for i in range(10): y = h * i / 10; d.rectangle((0, y, w * (.9 if i % 2 == 0 else .5), y + h * .022), fill='#74493f'); i % 2 == 0 and d.text((w * .5, y + h * .075), '一二三四五'[4 - i // 2], font=q, fill='#4d4941', anchor='mm')
def d_wave(d, w, h, im):
    """石上陰刻的水紋：低反差。"""
    for j in range(3):
        for i in range(5): x, y = w * (i + (j % 2) * .5) / 4.5, h * (.3 + .28 * j); [d.arc((x - r, y - r, x + r, y + r), 180, 360, fill=(110, 98, 80, 110), width=5) for r in (w * .1, w * .065)]
def setup(T, extra=()):
    I = BASE + [('gp', 80, 400, d_gaugepost), ('wave', 330, 130, d_wave), ('hall', 420, 110, d_text('懸江水府', '#dccfae', bold=3, pad=.08)), ('moor', 230, 60, d_text('繫泊 由此上岸', '#e3dcc8', bold=2, pad=.08)), ('gatec', 260, 70, d_text('分洪門', '#dccfae', bold=3, pad=.08)), ('street', 250, 60, d_text('沉箱水街', '#e3dcc8', bold=2, pad=.08)), ('cul', 250, 60, d_text('洩洪暗道', '#e3dcc8', bold=2, pad=.08)), ('beach', 250, 60, d_text('退潮船灘', '#e3dcc8', bold=2, pad=.08)), ('up', 120, 60, d_text('上游', '#5a4a3a', '#d8ccb0', .1, 1, .08)), ('down', 120, 60, d_text('下游', '#5a4a3a', '#d8ccb0', .1, 1, .08)), ('note', 130, 150, d_text('水退三尺\n先放空船\n傷者走東岸\n留燈', '#4a4338', '#ddd4bd', .1, 0, .06)), ('fish', 150, 80, d_text('今日有魚', '#74493f', '#ddd4bd', .1, 1, .08))] + [(f'n{i}', 100, 100, d_text(c, '#dccfae', bold=3, pad=.05, wr=.1)) for i, c in enumerate('一二三四五六')]
    library(T, ['Paint', 'Conc', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Stone', 'StoneWet', 'Wood', 'Flow'] + list(extra), decal_atlas(T, I), sky('#6f95ad', '#e2e2d8', '#f1ede2', seed=61, cover=.6, low='#a7b6bb'))
# ---------- 石欄、石牆 ----------
def rail(g, L, i=0, drop=1.2, solid=3):
    """連續石欄：石柱、石座、兩道銅管；鏤空處看得到水位。內側面 z=0。"""
    m = L / 2; g.box((-m, -drop, -.55), (m, .3, 0), shade(ST, .96 + .04 * (i % 2)), .03); g.box((-m - .24, .0, -.59), (-m + .24, 1.02, .035), STL, .04); g.box((-m - .29, 1.0, -.63), (-m + .29, 1.16, .07), ST, .04)
    if i % solid == 1: g.box((-m + .24, .28, -.44), (m - .24, .92, -.12), ST, .03); g.decal('wave', (0, .6, -.12), min(L * .5, 1.5), .55); g.box((-m + .2, .9, -.5), (m - .2, 1.04, -.06), STL, .025)
    else: [g.cyl((-m + .2, y, -.28), (m - .2, y, -.28), r, BRZ, 8, caps=(False, False)) for y, r in ((.58, .05), (.92, .075))]
def swall(g, L, i=0, H=2.4, drop=0.): masonry(g, L, i, H, ST, -drop, .6, STL); i % 2 == 0 and (g.box((-L / 2 - .3, -drop, -.7), (-L / 2 + .3, H + .05, .1), shade(ST, 1.04), .04), g.box((-L / 2 - .36, H, -.76), (-L / 2 + .36, H + .3, .16), BRZ, .04))
def lantern(g, x, y, z, s=1.): g.box((x - .16 * s, y, z - .16 * s), (x + .16 * s, y + .08 * s, z + .16 * s), BRD, .015); g.box((x - .11 * s, y + .08 * s, z - .11 * s), (x + .11 * s, y + .4 * s, z + .11 * s), 'Paint#dccba0', .01); [g.box((x + a - .02 * s, y + .06 * s, z + b - .02 * s), (x + a + .02 * s, y + .42 * s, z + b + .02 * s), BRD, 0) for a in (-.12 * s, .12 * s) for b in (-.12 * s, .12 * s)]; g.lathe((x, y + .4 * s, z), (0, 1, 0), [(0, .26 * s), (.05 * s, .26 * s), (.2 * s, .05 * s)], BRD, 8)
def post(g, x, z, y=0, H=2.6): g.box((x - .22, y - .1, z - .22), (x + .22, y + .35, z + .22), ST, .04); g.box((x - .08, y + .3, z - .08), (x + .08, y + H, z + .08), WDK, .015); g.box((x - .06, y + H - .2, z - .06), (x + .5, y + H - .1, z + .06), WDK, .01); lantern(g, x + .42, y + H - .62, z, .9)
def pile(g, x, z, y0, y1, r=.16, wet=None):
    g.cyl((x, y0, z), (x, y1, z), r, WOOD, 8, .02)
    if wet is not None: g.cyl((x, y0, z), (x, wet, z), r + .012, 'Wood#4f4538', 8)
def bollard(g, r, seed=0):
    """包銅繫纜座 5×5×3.2：石座、銅箍繫纜樁、兩道纏繩。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .5, d), STD, .06); g.box((.12, .48, .12), (w - .12, 1.15, d - .12), ST, .06); R = np.random.default_rng(seed)
    for k in range(4):
        g.push(tr(w / 2, 0, d / 2) @ rot('Y', 90 * k)); [g.box((-2.3 + j * 1.54, .56, 2.36), (-2.3 + j * 1.54 + 1.46, 1.08, 2.42 + .03 * R.random()), shade(ST, .92 + .18 * R.random()), .02, 'n') for j in range(3)]; g.pop()
    c = (w / 2, 1.14, d / 2); g.lathe(c, (0, 1, 0), [(0, 1.95), (.16, 1.95), (.2, 1.62), (.95, 1.5), (1.38, 1.62), (1.62, 2.05), (1.86, 2.2), (2.0, 2.12), (2.06, 1.7)], [BRD, BRZ, BRZ, BRZ, BRL, BRL, BRZ, BRZ], 28); [g.ring((w / 2, 1.42 + k * .2, d / 2), (0, 1, 0), 1.45, 1.7 + .03 * (k % 2), .17, shade(ROPE, (1, .88, 1.05)[k]), 28) for k in range(3)]
    g.cyl((.35, 1.95, d / 2), (w - .35, 1.95, d / 2), .2, BRZ, 14, .04); [g.lathe((a, 1.95, d / 2), (s, 0, 0), [(0, .2), (.05, .34), (.22, .34), (.26, .26)], BRL, 14) for a, s in ((.36, -1), (w - .36, 1))]; [g.lathe((w / 2 + 1.98 * math.cos(a), 1.22, d / 2 + 1.98 * math.sin(a)), (0, 1, 0), [(0, .09), (.09, .07), (.12, .02)], BRL, 8) for a in np.linspace(0, math.tau, 13)[:-1]]
    g.decal('chip', (w / 2, 2.2, d / 2 + 1.52), .9, .5); g.pop()
def cablebox(g, r):
    """橫臥纜盤箱 5×2×0.95：木框裡躺著一捲粗纜。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((.02, 0, .02), (w - .02, .14, d - .02), WDK, .02); [g.box((a, .0, 0), (a + .22, .95, d), WOOD, .025) for a in (0, w - .22)]; [g.box((.1, .8, b), (w - .1, .95, b + .16), WDL, .02) for b in (0, d - .16)]; [g.box((.1, .32, b), (w - .1, .46, b + .1), WOOD, .015) for b in (.02, d - .12)]; c = d / 2; g.lathe((.3, .52, c), (1, 0, 0), [(0, .41), (.1, .41), (.1, .3)], BRZ, 18); g.lathe((w - .4, .52, c), (1, 0, 0), [(0, .3), (0.001, .41), (.1, .41)], BRZ, 18)
    n = 15; [g.ring((.42 + k * (w - .84) / n, .52, c), (1, 0, 0), .2, .36 + .015 * (k % 2), (w - .84) / n * .94, shade(ROPE, .9 + .12 * (k % 3) / 2), 14) for k in range(n)]; g.pop()
# ---------- 地標：六道閘肋與長簷 ----------
def ribs(p, o, lod=0):
    g = G(); g.push(tr(-o[0], 0, -o[1])); PR = [(-3.6, -17.5), (-5.6, -1), (-6.4, 13.6), (-6.4, 16.6), (-19, 16.6), (-20, -17.5)]
    for i, x in enumerate(RIBS):
        g.extrude(PR, x - 2.2, x + 2.2, ST, 'x', .22); g.extrude([(-3.2, -17.5), (-5.0, -1), (-5.3, 6), (-7, 6), (-7, -17.5)], x - 1.3, x + 1.3, STL, 'x', .16); wet = -6. if x < 30 else -.7; k = lambda y: -3.6 - (y + 17.5) * 2 / 16.5
        g.extrude([(k(-17.5) + .06, -17.5), (k(wet) + .06, wet), (k(wet) - 8, wet), (-14, -17.5)], x - 2.26, x + 2.26, STW, 'x', 0); g.extrude([(-3.12, -17.5), (-3.2 - (wet + 17.5) * 1.8 / 16.5 + .06, wet), (-9, wet), (-9, -17.5)], x - 1.36, x + 1.36, STW, 'x', 0)
        for y, h in ((.4, .7), (12.4, .9)): zf = -5.6 - (y + 1) * .8 / 14.6; g.box((x - 2.34, y, -19.6), (x + 2.34, y + h, zf + .16), BRZ, .06)
        g.box((x - 1.0, 7.0, -7), (x + 1.0, 11.4, -5.82), RED, .08); g.box((x - 1.14, 6.8, -7), (x + 1.14, 7.0, -5.76), BRZ, .03); g.box((x - 1.14, 11.4, -7), (x + 1.14, 11.6, -5.76), BRZ, .03); g.decal(f'n{i}', (x, 9.3, -5.82), 1.5, 1.5)
        if not lod: [g.box((x + s * 2.2 - .5 * (s < 0), 14.0 + .8 * j, -6.4 - 1.2 + .7 * j), (x + s * 2.2 + .5 * (s > 0), 14.7 + .8 * j, -5.6 + .7 * j), WDK, .04) for s in (-1, 1) for j in range(3)]
    for i, (a, b) in enumerate(zip(RIBS, RIBS[1:])):
        x0, x1 = a + 2.2, b - 2.2; c = (x0 + x1) / 2; lift = 1.6 if i == 0 else 0.; y0 = (-1.0 if i == 0 else -4.5) + lift; g.box((x0, y0, -12.6), (x1, 8.6 + lift * .2, -12.0), RED, 0); [g.box((x0, y, -12.02), (x1, y + .5, -11.4), RDK, .04) for y in np.linspace(max(y0, -.2) + .1, 7.6, 4)]
        if not lod: [g.box((x0 + (x1 - x0) * k / 7 - .1, max(y0, -.6), -12.02), (x0 + (x1 - x0) * k / 7 + .1, 8.4, -11.75), RDL, .02) for k in range(1, 7)]; g.box((x0, y0, -12.0), (x1, y0 + .3, -11.7), BRZ, .02)
        g.box((x0, 8.5, -14), (x1, 9.3, -9.6), STL, .06); g.box((x0, 9.2, -13), (x1, 15.8, -10.8), shade(ST, .86), 0); g.box((x0, 9.25, -9.9), (x1, 10.1, -9.7), BRZ, .02); [g.box((x0 + (k + .5) * (x1 - x0) / 4 - .9, 10.9, -10.82), (x0 + (k + .5) * (x1 - x0) / 4 + .9, 13.9, -10.68), ('Mirror#667a82', 'Paint#b3a688', 'Mirror#667a82', 'Paint#a59a80')[(k + i) % 4], 0) for k in range(4)]; [g.box((x0 + k * (x1 - x0) / 4 - .16, 9.3, -10.9), (x0 + k * (x1 - x0) / 4 + .16, 15.8, -10.5), WDK, .03) for k in range(5)]; g.box((x0, 14.4, -10.9), (x1, 15.0, -10.4), RED, .03)
        if i == 0:   # 最西一孔開著：水從門底翻落壩下
            S = [(-11.7, -.6), (-10.2, -.75), (-9.0, -1.6), (-8.2, -4), (-7.4, -9), (-6.8, -14)]; [g.quad([(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], m) for (za, ya), (zb, yb), m in zip(S, S[1:], ('Flow#9fb0b4', 'Flow#b4c1c2', FOAM, 'Flow#d4dbd9', FOAM))]
    g.box((-18, 15.7, -19.5), (78, 16.8, -7.2), WDK, .05); hiproof(g, -18, -20, 78, -8., 16.8, 6.2, TILE_, 3.4, 1.1, BRZ, tiles=0 if lod else 1.6, n=8); g.box((8, 20.6, -17), (52, 27.2, -11), shade(ST, .92), .05); g.box((7.4, 21.6, -10.98), (52.6, 22.5, -10.4), RED, .04); [g.box((x - .22, 22.4, -11.1), (x + .22, 27.2, -10.6), RDK, .03) for x in np.linspace(8.4, 51.6, 9)]
    [g.box((8.6 + (k + .5) * 5.4 - 1.7, 23.2, -11.02), (8.6 + (k + .5) * 5.4 + 1.7, 25.9, -10.88), 'Mirror#667a82' if k % 3 else 'Paint#b3a688', 0) for k in range(8)]; hiproof(g, 8, -17, 52, -11, 27.2, 5.2, TILE_, 3.0, 1.3, BRZ, tiles=0 if lod else 1.6, n=8); g.box((25.5, 23.0, -10.9), (34.5, 25.4, -10.3), BRD, .06); g.decal('hall', (30, 24.2, -10.3), 8.2, 2.15)
    g.pop(); p.put(g, 'Landmark_GateRibs', shared(p), grad=(-14, 18, .8, 1.05))
# ---------- 河、壩體與兩岸 ----------
def boats(g, L):
    for i, (x, z, s, ry) in enumerate(L): sampan(g, x, z, YH, ry, 9 * s, 2.4 * s, i, (WOOD, 'Wood#7a6250', 'Wood#8f7a62')[i % 3], (REED, 'Cloth#a6937a', 'Cloth#94806b')[i % 3])
def ship(g, x, z, ry=0, s=1., sail=True, y=YH):
    """遠處的帆船。"""
    g.push(tr(x, y - .5, z) @ rot('Y', ry) @ scl(s, s, s)); hull(g, 20, 5, 2.4, WDK, RDK, WOOD, 1.2, 9); g.box((-7.5, 2.4, -1.7), (-3.4, 4.6, 1.7), WOOD, .04); hiproof(g, -7.5, -1.7, -3.4, 1.7, 4.6, 1.0, TILE_, .5, .2, n=3)
    for mx, h in ((1.5, 13), (6.5, 9.5)):
        g.cyl((mx, 2, 0), (mx, h + 1, 0), .16, WDK, 6)
        if sail:
            for k in range(5): a, b = 3.6 + (h - 4) * k / 5, 3.6 + (h - 4) * (k + 1) / 5 - .1; g.quad([(mx - 2.6, a, .15), (mx + 1.6, a, .5), (mx + 1.4 - .2 * k, b, .5), (mx - 2.5, b, .15)], shade('Cloth#b9a88c', .9 + .05 * k)); g.beam((mx - 2.7, b, .2), (mx + 1.6, b, .52), .08, .08, WDK)
        else: g.box((mx - 2.6, 3.4, -.2), (mx + 1.4, 4.2, .3), 'Cloth#b9a88c', .1)
    g.pop()
def scenery(p, o, lod=1, skip=()):
    SW = shared(p); ribs(p, o, lod); W, D = p.W, p.D; own = rect(0, 0, W, D); T = lambda P: [(x - o[0], z - o[1]) for x, z in P]; Bh = T(rect(10, 146, 50, 248)); r = np.random.default_rng(6)
    g = G(); ground(g, T(rect(51, -300, 520, 640)), HI, [(blob(110 - o[0], 60 - o[1], 60, 12, 1), 'Flow#97a6aa'), (blob(140 - o[0], 210 - o[1], 80, 14, 2), 'Flow#97a6aa'), (blob(90 - o[0], 330 - o[1], 40, 10, 3), 'Flow#97a6aa')], step=60, y=YH); p.put(g, 'River_East_StillWater', SW)
    g = G(); ground(g, T(rect(-260, -300, -2.4, 122)), LO, [(blob(-22 - o[0], z - o[1], 16, 3.4, k), FOAM if k % 2 else 'Flow#a9b7b9') for k, z in enumerate((-4, 18, 44, 70, 96))] + [(blob(-60 - o[0], z - o[1], 26, 3, k + 9), 'Flow#a9b7b9') for k, z in enumerate((-20, 30, 84))], step=40, y=YL); ground(g, T(rect(-2.4, -300, 51, -19)), LO, step=40, y=YL); p.put(g, 'River_West_Rapids', SW); g.tint = []
    # 壩頂與壩身；開口讓給各段
    DT = [(-3, -5), (63, -5), (63, 37.5), (52.5, 49.5), (54, 60), (54, 146), (-3, 146)]; g = G(); ground(g, T(DT), PVD, [(T(rect(-3, z, 63, z + .1)), PVJ) for z in range(52, 146, 8)], step=8, y=-.12); g.tint = []; HF = 14.; q = T([(-3, 146), (-3, -5)])
    face = lambda g, L, i=0, y0=-15., wet=-6.: (g.box((-L / 2, y0, -.02), (L / 2, -.2, 1.2), ST, 0, 'bs'), g.box((-L / 2, y0, -.1), (L / 2, wet, .4), STW, 0, 'bs'), g.box((-L / 2 - .5, y0, -.7), (L / 2 * 0 - L / 2 + .5, -.4, .4), STL, .06, 'bs'), g.box((-L / 2, -.6, -.3), (L / 2, -.1, .4), STL, .04), i % 3 == 1 and g.decal('streak', (L * .1, -2.6, -.03), L * .7, 4, 'Decal#ffffff', 'n', .02))
    run(g, q, 8., face); run(g, T([(63, -5), (63, 37.5), (52.5, 49.5), (54, 60), (54, 146)]), 8., lambda g, L, i=0: face(g, L, i, -4., -.7)); [g.box((x, y, z), (x + 3.4, y + .5, z + 3.4), STD, .06) for x, y, z in ()]; p.put(g, 'DamBody', SW)
    for z0 in () if lod else (60, 100): pass
    # 西岸陸地與水街民房
    A0 = T(rect(11, 248, 49, 342)); LW = [(-260, 122), (10, 122), (10, 146)] ; g = G(); land = T([(-260, 122), (-3, 122), (-3, 146), (51, 146), (51, 248), (11, 248), (11, 342), (64, 342), (64, 380), (90, 640), (-260, 640)]); hl = lambda x, z: -.14 + .0 * x + smooth(20, 120, -(x + o[0])) * 7 + smooth(40, 200, z + o[1] - 342) * 6; ground(g, land, 'LeafD#8d9070', [(T(rect(-40, 122, 10.9, 640)), 'Deck#b7a98c'), (T(rect(11, 342.02, 63, 380)), 'Deck#b7a98c')], hl, step=14, holes=[Bh]); g.tint = []; run(g, T([(-260, 122), (-3, 122)]), 12., lambda g, L, i=0: (g.box((-L / 2, -15, -1), (L / 2, -.2 + 0, .0), STD, 0, 'bs'), boulder(g, r.random() * 6 - 3, -15, -2, 4 + 2 * r.random(), 8 + 4 * r.random(), 3, 'Stone#94907f', i)) if i > 20 or 1 else 0); [g.quad([(xb - o[0], y0, 121.9 - o[1]), (xa - o[0], y0, 121.9 - o[1]), (xa - o[0], ya, 121.9 - o[1]), (xb - o[0], yb, 121.9 - o[1])], shade(STD, .9 + .05 * (k % 4))) for k, (xa, xb) in enumerate(zip(np.arange(-260, -3, 6.), np.append(np.arange(-254, -3, 6.), -3.))) for y0, ya, yb in ((-1., one(hl, xa - o[0], 122 - o[1]) + .25, one(hl, xb - o[0], 122 - o[1]) + .25),)]; p.put(g, 'WestBank', SW)
    g = G(); ground(g, T([(49, 248), (49, 342), (64, 342), (60, 300), (58, 248)]), SAND, [], lambda x, z: -1.5 * np.minimum(ramp(82, 67.5, z + o[1] - 248), ramp(10, 24.5, z + o[1] - 248)) - .12 - .06 * (x + o[0] - 49), step=6); g.tint = []; p.put(g, 'ShoalEast', SW)
    g = G(); R = np.random.default_rng(12)
    for k in range(34):
        X = -14 - 13 * (k % 3) - 3 * R.random(); Z = 134 + (k // 3) * 20 + 6 * R.random(); d = math.hypot(X - o[0] - W / 2, Z - o[1] - D / 2)
        y = one(hl, X - o[0], Z - o[1]); house(g, X - o[0], Z - o[1], 8 + 3 * R.random(), 6.5 + 2 * R.random(), 3.4 + (3 if R.random() < .35 else 0), y, 90, ('Conc#cfc6b2', 'Conc#bfb49d', 'Conc#d6cfbe')[k % 3], (TILE_, 'Paint#667071', 'Paint#5d5f5c')[k % 3], (RDK, WDK)[k % 2], k, tiles=0)
    g.f and p.put(g, 'BankHouses', SW, grad=(0, 5, .86, 1.03))
    g = G(); [ship(g, X - o[0], Z - o[1], ry, s) for X, Z, ry, s in ((118, 24, 20, 1.2), (150, 92, -14, 1.3), (104, 150, 8, 1.0), (172, 190, 24, 1.4), (126, 262, -20, 1.1), (190, -30, 10, 1.5)) if math.hypot(X - o[0] - W / 2, Z - o[1] - D / 2) < 210]; boats(g, [(X - o[0], Z - o[1], s, ry) for X, Z, s, ry in ((82, 12, 1, 30), (88, 70, 1, -12), (76, 122, 1.1, 78), (86, 206, 1, 20), (80, 300, 1, -35)) if math.hypot(X - o[0] - W / 2, Z - o[1] - D / 2) < 130]); g.f and p.put(g, 'DistantFleet', SW)
    g = G(); L = [(8, 58.5, 11, 8, 3.8, 0)]; [house(g, X - o[0], Z - o[1], w, d, h, -.12, ry, 'Conc#cfc6b2', TILE_, RDK, k, tiles=.8) for k, (X, Z, w, d, h, ry) in enumerate(L)]; p.put(g, 'DamStores', SW, grad=(0, 5, .86, 1.03))
    g = G(); hills(g, 30 - o[0], 120 - o[1], 330, 46, ['LeafD#7f8f86', 'LeafD#90a09a', 'LeafD#a3b0ab'], -16, 60, 4, lambda a: .45 if 300 < a or a < 60 else 1.1, rough=.7); p.put(g, 'FarHills', SW); skydome(p, (30 - o[0], 0, 120 - o[1]), SW, R=460)

def retain(g, p, q, h, y0, m=ST, cap=STL, step=2., over=.02):
    """擋土面：p→q，朝路徑右側，頂緣跟 h；大塊石與壓頂。"""
    n = max(1, round(math.hypot(q[0] - p[0], q[1] - p[1]) / step)); r = np.random.default_rng(int(abs(p[0] * 7 + p[1]))); pt = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); d = V((q[0] - p[0], 0, q[1] - p[1])).normalized(); nn = V((-d.z, 0, d.x)); H = lambda t: one(h, *pt(t)) if callable(h) else h
    for i in range(n):
        a, b = i / n, (i + 1) / n; (xa, za), (xb, zb) = pt(a), pt(b); ya, yb = H(a) + over, H(b) + over; A, B = V((xa, y0, za)), V((xb, y0, zb)); g.add([A, B, V((xb, yb, zb)), V((xa, ya, za))], [(0, 1, 2, 3)], shade(m, .94 + .1 * r.random()), False); lo = min(ya, yb) - .28
        k = max(1, round((lo - y0) / .9))
        for j in range(k):
            if r.random() < .62 and lo - y0 > .5: u, w = y0 + (lo - y0) * j / k + .03, y0 + (lo - y0) * (j + 1) / k - .03; c = A.lerp(B, .5); g.push(Matrix.Translation(V((c.x, 0, c.z))) @ rot('Y', -math.degrees(math.atan2(d.z, d.x)))); l = (B - A).length / 2 - .04; g.box((-l, u, -.02), (l, w, .03 + .05 * r.random()), shade(m, .9 + .2 * r.random()), .015, 'n'); g.pop()
        cap and g.beam(V((xa, ya - .1, za)) - nn * .1, V((xb, yb - .1, zb)) - nn * .1, .36, .22, cap, .02)
def gatepost(g, W, z, w=3.6, H=5.6, sign=None, face=1, m=ST, roof=True):
    """段落端口：兩座石墩＋木額，淨寬 2w、淨高 H。face=1 額字朝南。"""
    c = W / 2; [g.box((c + s * (w + .55) - .55, -.1, z - .55), (c + s * (w + .55) + .55, H + .1, z + .55), m, .06) for s in (-1, 1)]; [g.box((c + s * (w + .55) - .64, y, z - .64), (c + s * (w + .55) + .64, y + .3, z + .64), BRZ, .03) for s in (-1, 1) for y in (.6, H - .6)]; g.box((c - w - 1.3, H, z - .34), (c + w + 1.3, H + .5, z + .34), WDK, .04); g.box((c - w - .9, H + .5, z - .22), (c + w + .9, H + .95, z + .22), RED, .03); roof and hiproof(g, c - w - 1.1, z - .3, c + w + 1.1, z + .3, H + .95, .75, TILE_, .6, .3, BRZ, tiles=.6, n=5)
    if sign: zz = z + face * .36; g.box((c - 1.5, H - .02, min(z, zz)), (c + 1.5, H + .82, max(z, zz)), BRD, .03); g.decal(sign, (c, H + .4, zz), 2.6, .66, 'Decal#ffffff', 's' if face > 0 else 'n')
def basket(g, x, z, y=0, r=.34, m='Wood#a88f72', full='Paint#8f9ca0'): g.lathe((x, y, z), (0, 1, 0), [(0, r * .75), (r * .9, r), (r * .95, r * .9), (r * .8, r * .85)], [m, shade(m, .85), full], 10)
def handcart(g, x, z, y=0, ry=0):
    g.at(x, y, z, ry); g.box((-1.0, .52, -.5), (1.0, .62, .5), WOOD, .02); [g.box((-1.0, .62, s * .5 - .03), (1.0, .9, s * .5 + .03), WDL, .015) for s in (-1, 1)]; [g.beam((-.9, .56, s * .42), (-2.1, .74, s * .36), .07, .07, WDK) for s in (-1, 1)]
    for s in (-1, 1): g.ring((.15, .42, s * .62 - .03), (0, 0, 1), .33, .42, .07, WDK, 18); g.cyl((.15, .42, s * .62 - .05), (.15, .42, s * .62 + .06), .07, BRZ, 8); [g.beam((.15 - .36 * math.cos(a), .42 - .36 * math.sin(a), s * .62), (.15 + .36 * math.cos(a), .42 + .36 * math.sin(a), s * .62), .04, .04, WOOD) for a in (0, 1.047, 2.094)]
    g.box((-.6, .62, -.36), (.5, 1.1, .36), WDL, .03); g.box((-.7, 1.06, -.42), (.6, 1.12, .42), REED, .02); g.pop()
def netrack(g, x, z, y=0, ry=0, L=4., m='Cloth#8fa09c'):
    g.at(x, y, z, ry); [g.beam((a, 0, s * .5), (a, 2.1, 0), .07, .07, WOOD) for a in (-L / 2, L / 2) for s in (-1, 1)]; g.beam((-L / 2 - .2, 2.05, 0), (L / 2 + .2, 2.05, 0), .08, .08, WDL); n = 8
    for i in range(n): a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; ya, yb = [.55 + .3 * math.sin(t * 2.2 + x) for t in (a, b)]; g.quad([(a, ya, .28 + .06 * (i % 2)), (b, yb, .34 - .06 * (i % 2)), (b, 2.0, .05), (a, 2.0, .05)], shade(m, .92 + .1 * (i % 2)))
    [g.lathe((a, .56 + .3 * math.sin(a * 2.2 + x), .33), (1, 0, 0), [(-.07, .05), (0, .08), (.07, .05)], RDL, 6) for a in np.linspace(-L / 2 + .2, L / 2 - .2, 7)]; g.pop()
