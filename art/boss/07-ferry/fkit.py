"""07 雪渡斷橋臺：索塔、渡繩、木護板、岩壁、對岸村子。河谷在西側與北側，山壁在東側。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
WOODCRATE[0] = True; CRAG = [f'Crag#{c}' for c in ('5c554e', '676057', '55514d', '6e655a', '605b56')]; BLUF = [c.replace('Crag', 'Bluff') for c in CRAG]; CRK, CRKL, BLF = 'Crag#5f5850', 'Crag#746b60', 'Bluff#665f56'   # 岩壁逐塊換色
F = {"id": "ferry", "name": "雪渡斷橋臺", "size": [48, 56], "cut": 6, "p": [24, 49], "out": [9, 45], "obj": [[9, 31], [38, 20]], "e": [[24, 10]], "wall": [[5, 16, 5, 5], [38, 35, 5, 5]], "low": [[12, 39, 4, 2], [32, 15, 4, 2]], "air": [[16, 32], [26, 24], [33, 20]]}
SIZE = dict(Room=(48, 56), D=(16, 18), C=(38, 86), B=(32, 96), B2=(32, 96), A=(24, 84)); OFF = offsets(SIZE, 24)
# 冷灰杉木、褐黑岩壁、暖赭帆布、薄霜
FIR, FID, FIL, FIX = 'Wood#74736e', 'Wood#55544f', 'Wood#8e8b83', 'Wood#454542'; PL1, PL2, PL3 = 'Wood#605f5b', 'Wood#4c4b48', 'Wood#68635b'; RK, RKL, RKD = 'Stone#5a534c', 'Stone#756c62', 'Stone#453f3a'; CAN, CAD = 'Cloth#ae8353', 'Cloth#8c6a45'; SNO, SND = 'Snow#b9c2c6', 'Snow#a3adb2'; IRN, IRD, BRS = 'Metal#6d7274', 'Metal#4a5052', 'Metal#98886a'; ROPE = 'Paint#9a8a6c'; PATH, PATD, PATL = 'Deck#77726a', 'Deck#625e57', 'Deck#8b867d'; RIV = 'Flow#5f737d'; ICE = 'Snow#aebbc1'; YR = -4.2; SHIN = 'Wood#4b4a47'
def setup(T, extra=()):
    I = BASE + [('du', 170, 170, d_text('渡', '#c9b48a', bold=4, pad=.05, wr=.2)), ('name', 380, 90, d_text('雪渡斷橋臺', '#d8ccae', bold=3, pad=.08)), ('boat', 230, 60, d_text('接船 扶繩', '#e0d9c6', bold=2, pad=.08)), ('cave', 250, 60, d_text('岩洞 靠右慢行', '#e0d9c6', bold=2, pad=.08)), ('gale', 230, 60, d_text('風口 收傘', '#e0d9c6', bold=2, pad=.08)), ('bed', 260, 60, d_text('乾河床 冬令可行', '#e0d9c6', bold=2, pad=.08)), ('brk', 260, 60, d_text('斷橋 走西坡', '#e0d9c6', bold=2, pad=.08)), ('lane', 230, 60, d_text('避風村道', '#e0d9c6', bold=2, pad=.08)), ('note', 130, 150, d_text('對岸平安\n繩子先別砍\n接完最後一船\n再說', '#454039', '#d6ccb4', .1, 0, .06)), ('crewA', 150, 100, d_text('一船十二人\n傷者先', '#454039', '#d6ccb4', .1, 1, .08))]
    library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Stone', 'StoneWet', 'Wood', 'Snow', 'Flow', 'Crag', 'Bluff'] + list(extra), decal_atlas(T, I), sky('#6b8496', '#c3ccd0', '#d5dadb', seed=71, cover=.85, low='#7f909a'))
# ---------- 零件 ----------
def guard(g, L, i=0, drop=1.2, snow=True):
    """齊腰實木護板：直柱、三道厚板、壓頂。內側面 z=0。"""
    m = L / 2; [g.box((-m + .03, y, -.2), (m - .03, y + .3, -.06 - .02 * ((i + k) % 2)), shade(FIR, .9 + .07 * ((i + k) % 3)), .02) for k, y in enumerate((.08, .4, .72))]; g.box((-m, 1.02, -.32), (m, 1.14, .0), FIL, .025); g.box((-m - .13, -drop, -.42), (-m + .13, 1.3, -.02), FID, .03); snow and i % 2 == 0 and g.box((-m + .3, 1.13, -.31), (m - .5, 1.19, -.08), SNO, .03)
def pwall(g, L, i=0, H=2.7, drop=0., m=FIR, cap=True):
    """直板木牆：板寬不一、壁柱、斜撐在外。"""
    r = np.random.default_rng(i * 5 + 2); n = max(3, round(L / .62)); [g.box((-L / 2 + L * k / n + .012, -drop, -.2), (-L / 2 + L * (k + 1) / n - .012, H - .12 * r.random(), -.05 - .04 * r.random()), shade(m, .86 + .24 * r.random()), .015) for k in range(n)]; g.box((-L / 2, -drop, -.24), (L / 2, H - .16, -.18), FIX, 0); [g.box((-L / 2, y, -.06), (L / 2, y + .18, .02), FID, .02) for y in (.35, H - .75)]; g.box((-L / 2 - .15, -drop, -.42), (-L / 2 + .15, H + .15, .04), FID, .03); cap and g.box((-L / 2, H, -.5), (L / 2, H + .14, .12), SHIN, .03); cap and i % 3 != 1 and g.box((-L / 2 + .2, H + .13, -.48), (L / 2 - .3, H + .21, -.05), SNO, .04)
def lamp(g, x, y, z, s=1., lit=False): g.box((x - .13 * s, y, z - .13 * s), (x + .13 * s, y + .07 * s, z + .13 * s), IRD, .01); g.box((x - .1 * s, y + .07 * s, z - .1 * s), (x + .1 * s, y + .36 * s, z + .1 * s), 'LampWarm#ffcf8a' if lit else 'Paint#c8b48c', 0); [g.box((x + a * s - .015 * s, y + .05 * s, z + b * s - .015 * s), (x + a * s + .015 * s, y + .38 * s, z + b * s + .015 * s), IRD, 0) for a in (-.11, .11) for b in (-.11, .11)]; g.lathe((x, y + .36 * s, z), (0, 1, 0), [(0, .19 * s), (.12 * s, .08 * s), (.16 * s, .03 * s)], IRD, 8)
def post(g, x, z, y=0, ry=0, H=2.8, lit=True): g.at(x, y, z, ry); g.box((-.09, -.1, -.09), (.09, H, .09), FID, .02); g.box((-.06, H - .28, -.06), (.62, H - .16, .06), FID, .015); g.beam((.05, H - .75, 0), (.42, H - .26, 0), .06, .06, FID); lamp(g, .5, H - .74, 0, 1.1, lit); g.box((-.12, H, -.12), (.12, H + .06, .12), SNO, .02); g.pop()
def towerfoot(g, r, seed=0):
    """索塔石腳 5×5×3.2：大塊褐黑岩石砌座，頂上壓木枕。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .4, d), RKD, .06); g.box((.14, .38, .14), (w - .14, 2.75, d - .14), RK, .05); R = np.random.default_rng(seed)
    for k in range(4):
        g.push(tr(w / 2, 0, d / 2) @ rot('Y', 90 * k))
        for j in range(3):
            u = -2.33
            while u < 2.2: v = min(2.33, u + .9 + .9 * R.random()); v = 2.33 if 2.33 - v < .5 else v; g.box((u + .02, .42 + j * .77, 2.3), (v - .02, 1.16 + j * .77, 2.4 + .05 * R.random()), shade(RKL, .84 + .3 * R.random()), .03, 'n'); u = v
        g.pop()
    g.box((0, 2.72, 0), (w, 3.0, d), FID, .04); [g.box((.0, 2.98, a), (w, 3.2, a + .6), FIR, .03) for a in (.35, d - .95)]; [g.box((a, .4, -.0 + .02), (a + .12, 2.74, .16), IRN, .01) for a in (1.2, 3.7)]; [g.box((a, .4, d - .16), (a + .12, 2.74, d - .02), IRN, .01) for a in (1.2, 3.7)]; g.decal('du', (w / 2, 1.7, d - .04), 1.5, 1.5); g.pop()
def ropebox(g, r):
    """收繩箱 4×2×.95。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((.03, 0, .03), (w - .03, .72, d - .03), FIR, .03); [g.box((a, 0, 0), (a + .18, .74, d), FID, .02) for a in (0, w - .18)]; g.box((w / 2 - .09, 0, .035), (w / 2 + .09, .73, d - .035), FID, .02); g.box((0, .7, 0), (w, .8, d), FID, .02); [g.box((.06 + k * (w - .12) / 5 + .01, .79, .04), (.06 + (k + 1) * (w - .12) / 5 - .01, .95, d - .04), shade(FIL, .92 + .05 * (k % 3)), .02) for k in range(5)]; [g.ring((a, .44, d - .05), (0, 0, 1), .2, .29, .05, ROPE, 16) for a in (w * .27, w * .73)]; [g.ring((a, .44, 0), (0, 0, 1), .2, .29, .05, ROPE, 16) for a in (w * .27, w * .73)]; [g.box((w * .5 - .16, .5, zz), (w * .5 + .16, .66, zz + .06), BRS, .01) for zz in (.0, d - .06)]; g.pop()
def tower(g, b, t, w0, w1, n):
    """歪斜木索塔：四柱收分、橫檔與斜撐、塔頂滑輪架。b、t 為底與頂中心。"""
    b, t = V(b), V(t); C = lambda f, i: b.lerp(t, f) + V((((-1, 1, 1, -1)[i]) * (w0 * (1 - f) + w1 * f) / 2, 0, ((-1, -1, 1, 1)[i]) * (w0 * (1 - f) + w1 * f) / 2))
    for i in range(4):
        g.beam(C(0, i), C(1.02, i), .42, .42, FIR, .03, (0, 0, 1)); j = (i + 1) % 4
        for k in range(1, n + 1): g.beam(C(k / n, i), C(k / n, j), .24, .3, FID, .02); a, c = (i, j) if k % 2 else (j, i); (k + i) % 5 != 3 and g.beam(C((k - 1) / n, a), C(k / n, c), .16, .16, FIL, 0, (0, 0, 1) if i % 2 else (1, 0, 0))
    p = t + V((0, .3, 0)); g.box(p - V((w1 * .8, .2, w1 * .8)), p + V((w1 * .8, .2, w1 * .8)), FID, .04); [g.box(p + V((s * .5 - .1, .2, -.7)), p + V((s * .5 + .1, 1.5, .7)), FIR, .03) for s in (-1, 1)]; g.lathe(p + V((-.38, 1.0, 0)), (1, 0, 0), [(0, .62), (.12, .62), (.2, .5), (.56, .5), (.64, .62), (.76, .62)], IRN, 18); g.box(p + V((-1.1, 1.5, -1.1)), p + V((1.1, 1.7, 1.1)), SHIN, .04); g.box(p + V((-1.0, 1.69, -1.0)), p + V((.9, 1.8, .8)), SNO, .05); return p + V((0, 1.5, 0))
TW = [((7.5, 3.1, 18.5), (3.2, 27.5, 14.5), 3.6, 1.5, 7), ((40.5, 3.1, 37.5), (45.4, 17.5, 39.6), 3.4, 1.6, 4)]; FARP = [(6.5, 13.0, -86), (36, 10.5, -84)]
def sag(a, b, s, n=16): return [tuple(V(a).lerp(V(b), t) - V((0, s * 4 * t * (1 - t), 0))) for t in np.linspace(0, 1, n)]
def towers(p, o, lod=0):
    g = G(); g.push(tr(-o[0], 0, -o[1])); [tower(g, *q) for q in TW]
    for x, y, z in FARP: tower(g, (x, 1.5, z), (x + 1, y - 1.7, z), 2.6, 1.3, 3)   # 對岸小塔
    g.pop(); p.put(g, 'Landmark_RopeTowers', shared(p), grad=(0, 24, .84, 1.05))
def ropes(g, cut=False):
    """渡繩：tight 為兩塔到對岸的繩、引渡繩、塔纜；cut 為斷口垂向河面。世界座標。"""
    A, B = [V(q[1]) + V((0, 1.8, 0)) for q in TW]; fa, fb = [V(q) for q in FARP]; R = lambda P, r=.08, m=ROPE: g.sweep(P, r, m, 6, False)
    R(sag(A, (-6, YR + 3, 60), 2, 10), .06); R(sag(B, (62, 5, 62), 1, 10), .06)
    if not cut: R(sag(A, fa, 4.5), .09); R(sag(B, fb, 5), .09); R(sag((-.75, 2.2, 31), (-14, 3.4, -80), 2.4), .08)
    else:
        for q, l, m in ((A, 15, 1), (B, 9, -1)): R([tuple(q), tuple(q + V((-m * .7, -1.6, -1.0))), tuple(q + V((-m * 1.3, -l * .5, -1.3))), tuple(q + V((-m * 1.2, -l, -1.1)))], .09); e = q + V((-m * 1.2, -l, -1.1)); [g.beam(e, e + V((.35 * math.cos(a), -.6, .35 * math.sin(a))), .04, .04, shade(ROPE, 1.15)) for a in np.linspace(0, math.tau, 6)[:-1]]
        for q in (fa, fb): R([tuple(q), tuple(q + V((0, -3, 2.4))), tuple(q + V((0, q.y * -.75, 3.4)))], .09)
        R([(-.75, 2.2, 31), (-1.6, 1.2, 30.4), (-2.0, -1.4, 30), (-2.1, -4.0, 29.8)], .08)
def ferryboat(g, x, z, ry, L=11., W=3.4, cloth=CAN, roof=True):
    g.push(tr(x, YR - .45, z) @ rot('Y', ry)); hull(g, L, W, 1.5, FIR, FIX, FIL, .7, 11); roof and awning(g, -L * .28, L * .16, W * .84, 1.5, 1.5, cloth, rib=FID); [g.box((a, 1.5, -W * .34), (a + .4, 1.85, W * .34), FID, .02) for a in (L * .2, L * .3)]; g.cyl((L * .38, 1.6, 0), (L * .38, 3.8, 0), .06, FID, 8); lamp(g, L * .38, 3.0, .22, 1.1, True); coil(g, -L * .38, 0, 1.75, .42, 3, ROPE); g.pop()
def rockarch(): pass
def shouse(g, x, z, w, d, h, y=0, ry=0, seed=0, wall='Stone#7b7369', lit=None):
    """山村石木屋：石牆腳、木板壁、厚簷與薄雪。"""
    house(g, x, z, w, d, h, y, ry, wall, SHIN, FID, seed, 1.0); g.at(x, y, z, ry); snowcap(g, -w / 2, -d / 2, w / 2, d / 2, h, min(w, d) * .32, 1.0, .5 + .3 * (seed % 3), SNO, up=.07 + .12 * min(w, d) * .32); g.box((-w * .3, h + .4, -d * .1), (-w * .3 + .6, h + min(w, d) * .32 + .7, -d * .1 + .6), RKL, .04); lit and [g.box((lit - .55, 1.0, d / 2 + .04), (lit + .55, 2.0, d / 2 + .09), 'LampWarm#ffbf6b', 0), g.box((lit - .03, 1.0, d / 2 + .08), (lit + .03, 2.0, d / 2 + .12), FID, 0), g.box((lit - .55, 1.47, d / 2 + .08), (lit + .55, 1.53, d / 2 + .12), FID, 0)]; g.pop()
# ---------- 共用外景 ----------
def scenery(p, o, lod=1):
    SW = shared(p); towers(p, o, lod); T = lambda P: [(x - o[0], z - o[1]) for x, z in P]; r = np.random.default_rng(7)
    g = G(); ground(g, T(rect(-170, -150, 150, 420)), RIV, [(blob(x - o[0], z - o[1], a, b, k, j=.4), ICE) for k, (x, z, a, b) in enumerate([(-10 - 34 * r.random(), -60 + 400 * q / 26, 3 + 4 * r.random(), 2 + 2.4 * r.random()) for q in range(26)] + [(-6 + 64 * r.random(), -14 - 56 * r.random(), 3 + 4 * r.random(), 2 + 2 * r.random()) for q in range(12)])], step=40, y=YR); g.tint = []; p.put(g, 'River_Ice', SW)
    g = G(); cliff(g, T([(66, -22), (60, 10), (58, 48), (50, 70), (47, 110), (44, 160), (43, 256), (40, 300), (40, 350), (20, 372), (-20, 384)]), lambda x, z: 46, RK, 3, 8, 6, .34, YR - 1, 2.6, SND, 26, worn=CRAG); p.put(g, 'Cliff_East', SW, grad=(-4, 40, .8, 1.08)); g = G(); cliff(g, T([(-70, 400), (-62, 340), (-66, 300)]), 52, RK, 5, 10, 6, .4, YR - 1, 3, SND, 30, worn=CRAG); cliff(g, T([(-82, 300), (-84, 250), (-82, 206)]), 56, RK, 15, 10, 6, .4, 1, 3, SND, 30, worn=CRAG); cliff(g, T([(-66, 206), (-58, 140), (-66, 60), (-60, 0), (-70, -60), (-50, -118), (10, -126), (70, -118), (96, -60), (66, -22)]), lambda x, z: 60 + 10 * math.sin(x * .06 + z * .03), shade(RK, 1.12), 6, 11, 6, .42, YR - 1, 3.4, SND, 34, worn=CRAG); p.put(g, 'Cliff_FarBank', SW, grad=(-4, 50, .84, 1.1))
    # 對岸村子：北岸主村與西岸幾戶，只有一處窗燈
    g = G(); ground(g, T([(-46, -76), (8, -72), (60, -78), (74, -112), (-44, -112)]), 'Stone#6d665d', [(blob(x - o[0], z - o[1], 6, 3, k), SND) for k, (x, z) in enumerate(((-24, -86), (4, -92), (36, -88), (52, -96)))], step=14, y=1.4, skirt=7, sm=RKD); ground(g, T([(-60, 296), (-64, 206), (-90, 206), (-90, 300)]), 'Stone#6d665d', [(blob(-74 - o[0], z - o[1], 5, 4, z), SND) for z in (226, 258, 284)], step=14, y=1.4, skirt=7, sm=RKD); ground(g, T([(-41, 4), (-62, 2), (-62, 42), (-42, 40)]), 'Stone#6d665d', [(blob(-46 - o[0], z - o[1], 2.4, 3.4, z), SND) for z in (9, 31)], step=14, y=1.4, skirt=7, sm=RKD); g.tint = []; [shouse(g, x - o[0], z - o[1], w, 6.5, h, 1.4, ry, k, ('Stone#7b7369', 'Stone#857c70')[k % 2], lit) for k, (x, z, w, h, ry, lit) in enumerate(((-30, -86, 9, 3.2, 8, None), (-14, -92, 8, 3.4, -6, None), (0, -88, 9, 3.2, 4, None), (17, -93, 10, 5.4, 0, None), (31, -90, 8, 3.2, -8, None), (47, -88, 9, 3.4, -14, None), (-70, 222, 8, 3.2, 90, None), (-71, 240, 9, 5.2, 86, None), (-69, 262, 8, 3.2, 94, None), (-71, 282, 9, 3.4, 90, None), (-52, 14, 8, 3.2, 62, None), (-50, 24, 9, 3.4, 78, 2.0), (-54, 34, 8, 5.2, 92, None)))]; p.put(g, 'FarVillage', SW, grad=(0, 7, .86, 1.04))
    # 東岸坡台：路段坐在上面，西緣是塊石岸壁；B 有下沉帶，留洞
    WB = [(2, 57), (0, 110), (1, 160), (2, 200), (0, 256), (4, 300), (6, 342), (12, 362)]; g = G(); ground(g, T(WB + [(60, 372), (60, 57)]), 'Stone#6a635b', [(blob(x - o[0], z - o[1], a, b, k), SND) for k, (x, z, a, b) in enumerate(((3, 90, 2, 7), (44, 98, 2, 8), (3.4, 176, 2, 9), (4, 236, 2.4, 8), (8, 286, 2.6, 8), (8, 326, 2.4, 7), (38, 300, 1.6, 9), (24, 348, 9, 3)))], step=9, y=-.3, holes=[rect(8 - o[0], 160 - o[1], 40 - o[0], 256 - o[1])]); g.tint = []; crag(g, T(WB), YR - 1, -.28, RK, 21, 3.4, 1.7, 1.6, .5, SND); crag(g, T([(12, 362), (60, 372)]), YR - 1, -.28, RK, 22, 3.4, 1.7, 1.6, .5, SND); p.put(g, 'ShoreBank_East', SW, grad=(-5, 0, .8, 1.02))
    g = G(); W_ = 12.   # 斷橋：場外兩截橋面與殘墩
    g.push(tr(24 - o[0], 0, -o[1]))
    for a, b in ((-.7, -11), (-52, -74)):
        n = round(abs(b - a) / .8); [g.box((-W_ / 2 + .4 * r.random() * (k > n - 4 if a > -20 else k < 4), -.32, a - (k + 1) * .8 + .02), (W_ / 2 - .8 * r.random() * (k > n - 4 if a > -20 else k < 4), -.1, a - k * .8), shade(FIR, .85 + .25 * r.random()), .02) for k in range(n)]; [g.box((x - .25, -1.0, b + (-1.6 if a > -20 else 0)), (x + .25, -.3, a), FID, .04) for x in (-5, -1.7, 1.7, 5)]
    for z in (-7, -34, -56): [g.box((x - .9, YR - 2, z - .9), (x + .9, -1.4 if z != -34 else -2.6, z + .9), RKL, .12) for x in (-4.4, 4.4)]; g.box((-6, -1.7 if z != -34 else -2.9, z - .6), (6 if z != -34 else 1, -1.0 if z != -34 else -2.2, z + .6), FID, .05)
    [g.beam((x, -.4, -11), (x + d, -4.6, -14.5), .2, .4, FIR) for x, d in ((-4, 1), (3, -.6), (5, 1.4))]; g.pop(); p.put(g, 'BrokenBridge', SW, grad=(-4, 0, .84, 1.03)); g = G(); ferryboat(g, 34 - o[0], -40 - o[1], 74, 10, 3.2, CAD); ferryboat(g, -34 - o[0], 120 - o[1], 86, 10, 3.2, CAN); [boulder(g, x - o[0], YR - 1, z - o[1], a, 1.8 + a * .5, a * .9, RK, k) for k, (x, z, a) in enumerate(((-16, -30, 3), (-24, 40, 4), (-15, 90, 2.6), (62, -20, 5), (-20, 170, 3.4), (-14, 230, 3), (-22, 300, 4)))]; p.put(g, 'RiverBoats_Rocks', SW)
    skydome(p, (24 - o[0], 0, 120 - o[1]), SW, R=460)

# ---------- 路段共用 ----------
def swall(g, L, i=0, H=2.2, drop=.3):
    """避風石牆：乾砌塊石、厚壓頂、薄雪。"""
    r = np.random.default_rng(i * 7 + 3); g.box((-L / 2, -drop, -.55), (L / 2, H - .1, -.11), RKD, 0); n = max(1, round(H / .62))
    for j in range(n):
        u = -L / 2
        while u < L / 2 - .05: v = min(L / 2, u + .6 + .8 * r.random()); v = L / 2 if L / 2 - v < .4 else v; g.box((u + .015, H * j / n - .02 * (j == 0), -.2), (v - .015, H * (j + 1) / n - .03, -.03 - .04 * r.random()), shade(RKL, .82 + .32 * r.random()), .025, 'n'); u = v
    g.box((-L / 2, H - .12, -.62), (L / 2, H + .06, .03), RKL, .03); i % 3 != 2 and g.box((-L / 2 + .3 * r.random(), H + .05, -.6), (L / 2 - .5 * r.random(), H + .14, -.12), SNO, .04)
def portal(g, W, z, nw=3.6, H=5.4, sign=None, face=1):
    """段落端口：粗木門架、薄雪小頂；淨寬 2nw、淨高 H。"""
    c = W / 2; [g.box((c + s * (nw + .3) - .28, -.2, z - .28), (c + s * (nw + .3) + .28, H + .3, z + .28), FID, .05) for s in (-1, 1)]; [g.box((c + s * (nw + .3) - .42, -.1, z - .42), (c + s * (nw + .3) + .42, .4, z + .42), RKL, .05) for s in (-1, 1)]; g.box((c - nw - 1.2, H, z - .24), (c + nw + 1.2, H + .42, z + .24), FID, .04); g.box((c - nw - .8, H + .55, z - .16), (c + nw + .8, H + .82, z + .16), FIR, .03); [g.beam((c + s * (nw - .02), H - .7, z), (c + s * (nw - .8), H + .1, z), .16, .18, FIR) for s in (-1, 1)]; hiproof(g, c - nw - 1.0, z - .2, c + nw + 1.0, z + .2, H + .85, .6, SHIN, .7, .2, FID, n=4); snowcap(g, c - nw - 1.0, z - .2, c + nw + 1.0, z + .2, H + .85, .6, .7, .25, SNO)
    if sign: zz = z + face * .3; g.box((c - 1.5, H - .12, min(z, zz)), (c + 1.5, H + .62, max(z, zz)), SHIN, .03); g.decal(sign, (c, H + .25, zz), 2.5, .6, 'Decal#ffffff', 's' if face > 0 else 'n')
def ends(g, p, n, s, fn=pwall, nw=3.6, **k):
    W, D = p.W, p.D; c = W / 2; e = nw + .6; [run(g, q, 4., fn, **k) for q in ([(0, 0.62), (c - e, 0.62)], [(c + e, 0.62), (W, 0.62)], [(W, D - 0.62), (c + e, D - 0.62)], [(c - e, D - 0.62), (0, D - 0.62)])]; portal(g, W, .5, nw, 5.4, n, -1); portal(g, W, D - .5, nw, 5.4, s, 1)
def spool(g, x, z, y=0, ry=0, r=.75, w=1.1, m=ROPE): g.at(x, y + r, z, ry); [g.cyl((a, 0, 0), (a + s * .1, 0, 0), r, FIR, 20, .02) for a, s in ((-w / 2, 1), (w / 2, -1))]; g.cyl((-w / 2 + .1, 0, 0), (w / 2 - .1, 0, 0), r * .74, m, 20); [g.ring((a, 0, 0), (1, 0, 0), r * .72, r * .77, .07, shade(m, .82), 20) for a in np.linspace(-w / 2 + .2, w / 2 - .27, 5)]; g.pop()
def slabwreck(g, x, z, y=0, ry=0, L=6., H=3.4, seed=0):
    """倒靠牆邊的橋板：斜靠、板條參差、底端有墊木。局部 +z 朝場內。"""
    r = np.random.default_rng(seed); g.at(x, y, z, ry); g.push(tr(0, .1, 1.5) @ rot('X', -21)); n = round(H / .36); [g.box((-L / 2 + .5 * r.random(), k * .36 + .01, -.09), (L / 2 - .6 * r.random(), k * .36 + .35, .06), shade(FIL if k % 4 == 1 else FIR, .85 + .25 * r.random()), .02) for k in range(n)]; [g.box((a - .14, -.05, -.32), (a + .14, H + .2, -.08), FID, .03) for a in (-L * .34, 0, L * .34)]; [g.box((a - .2, .5 + 1.6 * j, .05), (a + .2, .66 + 1.6 * j, .1), IRN, .01) for a in (-L * .34, 0, L * .34) for j in range(2)]; g.pop(); [g.box((a - .16, 0, 1.2), (a + .16, .16, 2.0), FID, .02) for a in (-L * .3, L * .3)]; g.pop()
def mineframe(g, x0, x1, z, y0, y1, m=FID): [g.box((x - .2, y0 - .1, z - .2), (x + .2, y1, z + .2), m, .04) for x in (x0, x1)]; g.box((x0 - .35, y1 - .05, z - .24), (x1 + .35, y1 + .4, z + .24), m, .04); [g.beam((x, y1 - 1.0, z), (x + s * .95, y1 - .02, z), .18, .2, FIR) for x, s in ((x0, 1), (x1, -1))]
def deckmarks(x0, z0, x1, z1, m, seed=0, along='x', w=.8, j=.13): return planks(x0, z0, x1, z1, w, m, seed, along, (3, 7), j, jm=shade(m, .66))
