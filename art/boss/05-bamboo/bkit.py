"""05 茶山引水閘外圍路段：茶褐濕木、暖灰石、白牆灰瓦、遠山霧藍。鮮綠只留給墨竹，植物都降飽和。首領房另由 art/bamboo 提供。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
F = {"id": "bamboo", "name": "茶山引水閘", "size": [56, 52], "p": [28, 45], "out": [8, 45], "e": [[28, 8]]}
SIZE = dict(D=(16, 18), C=(38, 76), B=(36, 96), B2=(36, 96), A=(28, 88)); OFF = dict(D=(20, 53.4), C=(9, 71.4), B=(10, 147.4), B2=(10, 147.4), A=(14, 243.4))   # 首領房南院牆外面 z=53.1
ST, STL, STD, STX = 'Stone#a9a698', 'Stone#bab7a9', 'Stone#918f84', 'Conc#77766d'; PL, PLL, PLD = 'Conc#dcd8cd', 'Conc#e6e2d8', 'Conc#c0bbae'; WD, WDL, WDD, WDX = 'Wood#7d6552', 'Wood#957b64', 'Wood#5f4d40', 'Wood#493d35'; TL, TLL, TLD = 'Paint#6d7b7b', 'Paint#84918f', 'Paint#525f61'; CU, CUD = 'Metal#a58a63', 'Metal#7c684c'; FL, FLL, FLD, FLX = 'Deck#a3a297', 'Deck#b1b0a4', 'Deck#8b8b82', 'Deck#6c6d67'; EA, EAL, EAD = 'Deck#8f8472', 'Deck#a0957f', 'Deck#786e60'; TEA_, TEAL_, TEAD_ = 'LeafD#69755f', 'LeafD#7c876d', 'LeafD#57634f'; GR, GRD = 'LeafD#87907a', 'LeafD#757f6a'; WAT = 'DeckWet#7f9396'; PAPER = 'Paint#d9ccb0'
WC = (WD, WDL, TLD); ZW = .72
def setup(T, extra=()):
    n = lambda t, w=230: (w, 60, d_text(t, '#e6dcc4', bold=2, pad=.08)); q = lambda t: (110, 110, d_text(t, '#4a3d33', '#d9ccb0', .1, 2, .1))
    I = BASE + [('gate', *n('茶山引水閘', 300)), ('dry', *n('曬茶坪')), ('gallery', *n('雨廊對渡', 240)), ('sluice', *n('借山水道', 240)), ('canal', *n('枯渠茶埂', 240)), ('queue', 200, 170, d_text('等水 請排桶\n一戶 兩擔\n水來 敲鐘', '#4a3d33', '#ddd3bb', .08, 1, .06)), ('mend', 120, 200, d_text('扁擔\n修過\n三次', '#4a3d33', '#ddd3bb', .1, 1, .07)), ('batch', 200, 110, d_text('春茶 第三批\n翻曬 未時', '#4a3d33', '#ddd3bb', .08, 1, .06)), ('mark', 60, 300, d_text('四\n三\n二\n一', '#4a3d33', '#c9c3b3', .1, 1, .08))]
    library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Conc', 'Stone', 'Wood', 'Mirror', 'City'] + list(extra), decal_atlas(T, I), sky('#7f9cb0', '#d5dfdf', '#e9ecea', seed=105, cover=.42, low='#aab9ba'))
def tilecap(g, L, y, w=.62, m=TL):
    """牆頂雙坡瓦：瓦壟、脊、簷口。"""
    a = L / 2; g.extrude([(-w - .22 - .3, y), (w * .5 + .1 - .3 + .32, y), (-.3, y + .34)], -a, a, m, 'x', 0) if False else None
    for s in (-1, 1): P = [(-a, y + .36, -.32), (a, y + .36, -.32), (a, y - .02, -.32 + s * w), (-a, y - .02, -.32 + s * w)]; g.quad(P if s < 0 else P[::-1], m); n = max(1, round(L / .36)); [g.beam((-a + L * (k + .5) / n, y + .37, -.32 + s * .04), (-a + L * (k + .5) / n, y + .01, -.32 + s * (w + .02)), .11, .07, TLL if k % 5 == 2 else m, 0) for k in range(n)]
    g.quad([(-a, y - .03, -.32 - w), (a, y - .03, -.32 - w), (a, y - .03, -.32 + w), (-a, y - .03, -.32 + w)], WDD); g.box((-a, y + .3, -.44), (a, y + .5, -.2), TLD, .03)
def wwall(g, L, i=0, H=2.9, drop=.4, win=True):
    """院牆：石腳、白灰牆、灰瓦頂，間隔圓窗；與首領房院牆同一作法。"""
    m = L / 2; g.box((-m, -drop, -.66), (m, .62, .02), shade(ST, .95 + .04 * (i % 3)), .03); n = max(1, round(L / 1.3)); [g.box((-m + L * k / n + .02, .06, -.02), (-m + L * (k + 1) / n - .02, .58, .05), shade((ST, STL, STD)[(k + i) % 3], 1.), .02) for k in range(n)]; g.box((-m, .6, -.6), (m, H, -.04), shade(PL, .97 + .03 * (i % 2)), 0); g.box((-m, .6, -.62), (m, .72, .0), WDD, .02); g.box((-m, H - .16, -.62), (m, H + .02, .0), WD, .02); tilecap(g, L, H + .02)
    if win and i % 3 == 1: g.ring((0, 1.78, -.05), (0, 0, 1), .46, .58, .1, TLD, 20); g.lathe((0, 1.78, -.045), (0, 0, 1), [(0, .47), (0, .01)], WDX, 18, (False, False)); [g.box((a - .02, 1.78 - q, -.03), (a + .02, 1.78 + q, .02), WD, 0) for a, q in ((-.24, .39), (0, .46), (.24, .39))]; [g.box((-q, 1.78 + a - .02, -.03), (q, 1.78 + a + .02, .025), WD, 0) for a, q in ((-.2, .41), (.2, .41))]
    elif i % 5 == 3: g.decal('streak', (0, H - .75, -.035), .9, 1.)
def swall(g, L, i=0, H=2.4, drop=.4): masonry(g, L, i, H, ST, -drop, .6, STL)
def rail(g, L, i=0, drop=.3):
    """木欄：石座、方柱、銅包角與兩道橫木。"""
    a = L / 2; g.box((-a, -drop, -.34), (a, .16, .0), shade(ST, .95 + .05 * (i % 2)), .03); [g.box((-a + b * L - .08, .1, -.25), (-a + b * L + .08, 1.12, -.09), WD, .02) or g.box((-a + b * L - .1, 1.08, -.27), (-a + b * L + .1, 1.2, -.07), CUD, .02) for b in (.02, .5, .98)]; g.box((-a, .92, -.22), (a, 1.02, -.12), WDL, .02); g.box((-a, .42, -.21), (a, .5, -.13), WDL, .015)
def lattice(g, L, i=0, H=2.7, half=True):
    """半開格扇：柱間格扇，隔一扇收起；下段實板、上段疏格，頭部高度留素面。"""
    a = L / 2; g.box((-a, -.4, -.3), (a, .14, -.02), ST, .03); g.box((-a - .1, 0, -.28), (-a + .1, H + .3, -.06), WD, .02); g.box((-a, H + .02, -.26), (a, H + .24, -.08), WDD, .02)
    if half and i % 2: g.box((-a + .12, .12, -.22), (-a + .3, H, -.1), WDL, .02); g.box((-a + .3, .8, -.2), (a, .9, -.12), WDL, .01); return
    g.box((-a + .12, .14, -.22), (a - .02, .92, -.12), WDL, .02); g.box((-a + .12, .92, -.19), (a - .02, 2.02, -.15), PAPER, 0); n = max(2, round(L / .5)); [g.box((-a + .12 + (L - .14) * k / n - .025, 2.0, -.2), (-a + .12 + (L - .14) * k / n + .025, H, -.13), WD, 0) for k in range(n + 1)]; g.box((-a + .1, 1.98, -.23), (a, 2.08, -.11), WD, .01)
def lantern(g, x, y, z, s=1.): g.box((x - .16 * s, y, z - .16 * s), (x + .16 * s, y + .07 * s, z + .16 * s), WDD, .01); g.box((x - .12 * s, y + .07 * s, z - .12 * s), (x + .12 * s, y + .42 * s, z + .12 * s), 'Paint#e2d2a8', .01); g.lathe((x, y + .42 * s, z), (0, 1, 0), [(0, .27 * s), (.05 * s, .27 * s), (.2 * s, .04 * s)], WDD, 8)
def portal(g, W, z, nw=3.7, H=5.5, sign=None, face=1):
    c = W / 2; [g.box((c + s * (nw + .5) - .5, -.2, z - .55), (c + s * (nw + .5) + .5, 1.3, z + .55), ST, .06) for s in (-1, 1)]; [g.box((c + s * (nw + .45) - .3, 1.2, z - .3), (c + s * (nw + .45) + .3, H + .1, z + .3), WD, .05) for s in (-1, 1)]; [g.box((c + s * (nw + .45) - .36, y, z - .36), (c + s * (nw + .45) + .36, y + .24, z + .36), CUD, .02) for s in (-1, 1) for y in (1.3, H - .5)]; g.box((c - nw - 1.3, H, z - .28), (c + nw + 1.3, H + .5, z + .28), WDD, .04); g.box((c - nw - .7, H + .5, z - .16), (c + nw + .7, H + .95, z + .16), WD, .02); hiproof(g, c - nw - 1.0, z - .35, c + nw + 1.0, z + .35, H + .95, .85, TL, .65, .32, TLD, tiles=.55, n=5)
    if sign: q = z + face * .34; g.box((c - 1.7, H - .04, min(z, q)), (c + 1.7, H + .8, max(z, q)), WDX, .03); g.decal(sign, (c, H + .38, q), 3.0 if sign == 'gate' else 2.6, .62, 'Decal#ffffff', 's' if face > 0 else 'n')
def ends(g, p, n, s, fn=wwall, nw=3.7, **k):
    W, D = p.W, p.D; c = W / 2; e = nw + .95; [run(g, q, 4., fn, **k) for q in ([(0, ZW), (c - e, ZW)], [(c + e, ZW), (W, ZW)], [(W, D - ZW), (c + e, D - ZW)], [(c - e, D - ZW), (0, D - ZW)])]; portal(g, W, .62, nw, 5.5, n, -1); portal(g, W, D - .62, nw, 5.5, s, 1)
def gallery(g, x0, z0, x1, z1, y, H=3.6, sp=4., over=1., n=6):
    """雨廊：兩排木柱、梁、雙坡瓦頂。y 可隨 z 變。"""
    Y = y if callable(y) else (lambda z: y); k = max(1, round((z1 - z0) / sp)); Z = np.linspace(z0, z1, k + 1); c = (x0 + x1) / 2; hw = (x1 - x0) / 2; R_ = hw * .42
    for z in Z: [g.box((x - .3, Y(z) - .3, z - .3), (x + .3, Y(z) + .3, z + .3), ST, .04) or g.box((x - .15, Y(z) + .25, z - .15), (x + .15, Y(z) + H, z + .15), WD, .03) for x in (x0, x1)]; g.box((x0 - .5, Y(z) + H - .05, z - .13), (x1 + .5, Y(z) + H + .3, z + .13), WDD, .03); g.box((c - .1, Y(z) + H + .3, z - .1), (c + .1, Y(z) + H + R_ - .05, z + .1), WD, .01); [g.beam((x + s * .9, Y(z) + H, z), (x, Y(z) + H - .8, z), .1, .14, WDL) for x, s in ((x0, 1), (x1, -1))]
    for a, b in zip(Z, Z[1:]):
        ya, yb = Y(a) + H + .2, Y(b) + H + .2; a_, b_ = a - (.7 if a == Z[0] else 0), b + (.7 if b == Z[-1] else 0)
        [g.beam((x, ya - .05, a), (x, yb - .05, b), .2, .24, WD) for x in (x0, x1)]
        for s in (-1, 1):
            e = c + s * (hw + over); P = [(c, ya + R_, a_), (c, yb + R_, b_), (e, yb - .12, b_), (e, ya - .12, a_)]; U = [(p_[0], p_[1] + .14, p_[2]) for p_ in P]; g.quad(P if s < 0 else P[::-1], WDD); g.quad(U[::-1] if s < 0 else U, TL); g.quad([U[2], U[3], P[3], P[2]] if s < 0 else [U[3], U[2], P[2], P[3]], TLD); m = max(1, round((b_ - a_) / .55)); [g.beam((c + s * .1, ya + (yb - ya) * t + R_ + .16, a_ + (b_ - a_) * t), (e + s * .03, ya + (yb - ya) * t + .05, a_ + (b_ - a_) * t), .15, .08, TLL if q % 6 == 2 else TL, 0) for q in range(m) for t in ((q + .5) / m,)]
        g.beam((c, ya + R_ + .2, a_), (c, yb + R_ + .2, b_), .3, .26, TLD, .02)
def hedge(g, P, y, w=1.1, h=.95, m=TEA_, seed=0, fine=False):
    """修成圓頂的茶樹列：一截一截鼓起，葉塊換三階明暗。"""
    r = np.random.default_rng(seed); Y = y if callable(y) else (lambda x, z: y); q = []
    if fine: P = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(P, P[1:]) for t in (0, .5)] + [P[-1]]
    for (x, z) in P: w1 = w * (.86 + .26 * r.random()); h1 = h * (.86 + .24 * r.random()); q.append((x, z, w1, h1))
    S_ = []
    for k, (x, z, w1, h1) in enumerate(q): a, b = q[max(0, k - 1)], q[min(len(q) - 1, k + 1)]; d = V((b[0] - a[0], 0, b[1] - a[1])).normalized(); n = V((-d.z, 0, d.x)); e = .55 if k in (0, len(q) - 1) else 1; c = V((x, Y(x, z) - .05, z)); S_.append([c + n * w1 * u * e / 2 + V((0, h1 * v * (.8 + .2 * e), 0)) for u, v in ((-1.0, 0), (-1.12, .5), (-.72, .9), (0, 1.03), (.72, .9), (1.12, .5), (1.0, 0))])
    for a, b in zip(S_, S_[1:]): [g.quad([a[i], a[i + 1], b[i + 1], b[i]], shade((TEAD_, m, TEAL_, TEAL_, m, TEAD_)[i], .92 + .18 * r.random())) for i in range(6)]
    if fine:   # 葉叢：打散輪廓
        for (x, z, w1, h1) in q:
            for _ in range(3): u = r.random() - .5; tuft(g, x + u * w1 * .8, Y(x, z) + h1 * (.93 - .9 * abs(u) ** 1.6) - .06, z + (r.random() - .5) * 1.0, 1.25, int(r.random() * 1e6), (m, TEAL_, TEAD_)[_], 6)
    [g.add([V(v) for v in s], [tuple(range(7)) if f else tuple(range(6, -1, -1))], TEAD_) for s, f in ((S_[0], 0), (S_[-1], 1))]
def grove(g, x, z, y=0, h=9., n=9, seed=0, r0=1.6):
    """竹叢：降飽和的灰綠竹竿與成簇葉片，只當界外剪影。"""
    r = np.random.default_rng(seed + 7)
    for k in range(n):
        a, d = r.random() * 6.28, r0 * r.random() ** .5; b = V((x + d * math.cos(a), y - .2, z + d * math.sin(a))); H = h * (.7 + .4 * r.random()); t = V((math.cos(a), 0, math.sin(a))) * H * (.1 + .16 * r.random()); P = [b, b + V((0, H * .5, 0)) + t * .2, b + V((0, H * .85, 0)) + t * .6, b + V((0, H * .98, 0)) + t]; g.sweep(P, [.055, .05, .035, .015], shade('LeafD#7f8468', .9 + .25 * r.random()), 5)
        for j in range(13):
            u = .42 + .58 * r.random(); c = P[1].lerp(P[3], (u - .42) / .58) + V((0, H * .03, 0)); f = r.random() * 6.28
            for i in range(3): q = f + i * .8; dd = V((math.cos(q), -.35 - .4 * r.random(), math.sin(q))).normalized(); s = V((-dd.z, 0, dd.x)).normalized(); l = .8 + .9 * r.random(); g.add([c, c + dd * l * .45 + s * .17, c + dd * l, c + dd * l * .45 - s * .17], [(0, 1, 2, 3), (3, 2, 1, 0)], shade((TEA_, GRD, TEAL_)[(j + i) % 3], .9 + .25 * r.random()), False)
def bucket(g, x, z, y=0, s=1., full=False, tilt=0): g.push(tr(x, y, z) @ rot('Z', tilt)); g.lathe((0, 0, 0), (0, 1, 0), [(0, .2 * s), (.42 * s, .26 * s), (.42 * s, .23 * s), (.1 * s, .18 * s)], [WD, WDD, WDX], 12, (True, True)); [g.ring((0, q * s, 0), (0, 1, 0), (.2 + .06 * q / .42) * s, (.2 + .06 * q / .42 + .015) * s, .04, CUD, 12) for q in (.09, .31)]; g.sweep([(-.24 * s, .4 * s, 0), (-.2 * s, .66 * s, 0), (0, .74 * s, 0), (.2 * s, .66 * s, 0), (.24 * s, .4 * s, 0)], .018, WDL, 5); g.pop()
def pole(g, x, z, y=0, ry=0): g.at(x, y, z, ry); g.beam((-.85, .05, .28), (.85, 1.55, .02), .07, .05, WDL, .01); [g.beam((a, .05 + (a + .85) * .882, .28 - (a + .85) * .153), (a + .1, .05 + (a + .95) * .882, .28 - (a + .95) * .153), .11, .09, m, .01) for a, m in ((-.4, CU), (.0, 'Cloth#b9ab8c'), (.35, WDD))]; g.pop()
def trays(g, x, z, y=0, ry=0, n=7, s=1.):
    """靠牆疊放的竹篩。"""
    g.at(x, y, z, ry); r = np.random.default_rng(int(x * 7 + z)); [g.lathe((-.9 + .3 * k, .62 * s, .1 + .04 * k), V((.0, .3, .95)), [(0, .6 * s), (.07, .62 * s), (.07, .56 * s), (.03, .02)], ['Wood#a08a68', 'Wood#b19b78', 'Cloth#b5a584'], 18) for k in range(n)]; g.pop()
def teabasket(g, x, z, y=0, s=1.): basket(g, x, z, y, .36 * s, 'Wood#9a8468', TEAD_)
def jars(g, x, z, y=0, ry=0): g.at(x, y, z, ry); [g.lathe((a, 0, b), (0, 1, 0), [(0, .26 * s), (.3 * s, .4 * s), (.62 * s, .38 * s), (.78 * s, .24 * s), (.84 * s, .28 * s), (.86 * s, .02)], [m, m, m, shade(m, .8), WDL], 14) for a, b, s, m in ((-.5, 0, 1., 'Paint#7b6a58'), (.4, -.1, .9, 'Paint#8b8272'), (.05, .55, .7, 'Paint#6f6a60'))]; g.pop()
def waterwheel(g, x, y, z, R=4.4, w=1.3):
    """廢水車：輪面在 y–z 平面，轉軸沿 x；缺三片板、一根換新的輻條。"""
    n = 20; A = [k / n * math.tau for k in range(n)]; [g.ring((x + s * w / 2, y, z), (1, 0, 0), R - .34, R, .14, WD, 40) for s in (-1, 1)]; [g.ring((x + s * w / 2, y, z), (1, 0, 0), R * .45, R * .45 + .2, .1, WDD, 28) for s in (-1, 1)]
    [g.beam((x + s * w / 2, y, z), (x + s * w / 2, y + (R - .1) * math.sin(a), z + (R - .1) * math.cos(a)), .16, .16, WDL if k == 3 else WD, .02) for s in (-1, 1) for k, a in enumerate(A[::2])]; [g.beam((x - w / 2, y + (R - .1) * math.sin(a), z + (R - .1) * math.cos(a)), (x + w / 2, y + (R - .1) * math.sin(a), z + (R - .1) * math.cos(a)), .08, .56, WDL if k in (4, 5) else WD, .01, V((0, math.cos(a), -math.sin(a)))) for k, a in enumerate(A) if k not in (8, 9, 14)]; g.cyl((x - 2.7, y, z), (x + 2.7, y, z), .26, WDD, 14, .03); [g.cyl((x + s * .9 - .12, y, z), (x + s * .9 + .12, y, z), .42, CUD, 16, .02) for s in (-1, 1)]
def sluicehouse(g, x, z, H=16., w=8., d=7., seed=0):
    """木閘樓：青石閘墩、中空閘門、兩層木屋與重簷。"""
    g.at(x, 0, z); [g.box((s * w / 2 - 1.1, -1, -d / 2), (s * w / 2 + 1.1, H * .36, d / 2), ST, .15) for s in (-1, 1)]; [g.box((s * w / 2 - 1.2, H * .36 - .3, -d / 2 - .1), (s * w / 2 + 1.2, H * .36, d / 2 + .1), STL, .05) for s in (-1, 1)]; g.box((-w / 2 + 1, H * .12, -.2), (w / 2 - 1, H * .35, .2), WDD, .04); [g.box((-w / 2 + 1, H * .12 + k * .62, .18), (w / 2 - 1, H * .12 + k * .62 + .12, .3), CUD, .02) for k in range(6)]; y = H * .36; a, b = w / 2 + .9, d / 2; g.box((-a - .4, y, -b - .4), (a + .4, y + .35, b + .4), WDD, .05)
    for y0, y1, i in ((y + .35, H * .6, 0), (H * .66, H * .82, 1)): A, B = a - i * 1.1, b - i * .9; g.box((-A + .2, y0, -B + .2), (A - .2, y1, B - .2), PLD if i else PL, 0); [g.box((q * (A - .1) - .16, y0, r_ * (B - .1) - .16), (q * (A - .1) + .16, y1, r_ * (B - .1) + .16), WD, .02) for q in (-1, -.34, .34, 1) for r_ in (-1, 1)]; [g.box((-A, y1 - .4, r_ * (B - .1) - .14), (A, y1, r_ * (B - .1) + .14), WDD, .02) for r_ in (-1, 1)]; [g.box((q * A * .67 - .7, y0 + .7, r_ * (B - .17) - .03), (q * A * .67 + .7, y1 - .7, r_ * (B - .17) + .03), 'Paint#c9b98f' if (q + seed) % 3 == 0 else WDX, 0) for q in (-1, 0, 1) for r_ in (-1, 1)]; hiproof(g, -A, -B, A, B, y1, 1.5 if not i else 2.4, TL, 1.15, .6, TLD, tiles=.6, n=6)
    [g.cyl((q, H * .35, 0), (q, H * .5, 0), .06, CUD, 6) for q in (-1, 1)]; g.pop()
def scenery(p, o, lod=1):
    SW = shared(p); T = lambda f: (lambda g: (g.push(tr(-o[0], 0, -o[1])), f(g), g.pop(), g)[-1])(G())
    def tw(g): sluicehouse(g, 14, -26, 18.5, 8.5, 7.5, 0); sluicehouse(g, 43, -34, 20, 8.5, 7.5, 1)   # 地標：錯開半個屋身的雙閘樓
    p.put(T(tw), 'Landmark_TwinSluice', SW, grad=(0, 20, .88, 1.05))
    if 'RoomProxy' not in p.g: p.group('RoomProxy', SW)
    def yd(g):   # 房間代用外觀：從 D 的門洞看得見的庭院、院牆與主屋
        r = np.random.default_rng(3); X, Z = np.linspace(-.6, 56.6, 13), np.linspace(-1, 53.1, 15); ground(g, rect(-.6, -1, 56.6, 53.1), FL, [(rect(X[i], Z[k], X[i + 1], Z[k + 1]), shade(FL, .94 + .12 * r.random())) for i in range(12) for k in range(14)], step=9); g.tint = []; [run(g, q, 4.4, wwall) for q in ([(-.6, 52), (-.6, 0)], [(56.6, 0), (56.6, 52)], [(-.6, 0), (20, 0)], [(36, 0), (56.6, 0)])]; [run(g, q, 4.4, wwall, win=False) for q in ([(56.6, 52.4), (32.6, 52.4)], [(23.4, 52.4), (-.6, 52.4)])]; g.at(28, 0, -5.5); g.box((-12, -.2, -4), (12, .7, 4), ST, .08); g.box((-11, .7, -3), (11, 4.4, 2.4), PL, 0); [g.box((a - .17, .7, 2.3), (a + .17, 4.5, 2.7), WD, .03) for a in np.linspace(-11, 11, 8)]; [g.box((a - 1.2, 1.1, 2.4), (a + 1.2, 3.6, 2.5), 'Paint#c9b98f' if k in (2, 3, 4) else WDL, 0) for k, a in enumerate(np.linspace(-9.4, 9.4, 7))]; g.box((-11.4, 4.2, 2.2), (11.4, 4.6, 2.8), WDD, .03); hiproof(g, -11, -3, 11, 2.4, 4.6, 2.7, TL, 1.4, .6, TLD, tiles=.6, n=6); g.pop()
        [(g.box((x, 0, z), (x + w, 3.2 if w > 5.5 else .95, z + d), ST, .1)) for x, z, w, d in ((5, 22, 8, 4), (43, 26, 8, 4), (19, 30, 5, 2), (32, 30, 5, 2))]
    p.put(T(yd), 'RoomProxy_Courtyard', 'RoomProxy', grad=(0, 8, .9, 1.04))
    def terr(g):   # 茶山梯田：兩側一階一階退向霧裡
        r = np.random.default_rng(8)
        for s, X0 in ((-1, 0.), (1, 56.)):
            for k in range(6):
                f = lambda z, k: X0 + s * (9 + 10.5 * k + 3.2 * math.sin(z * .035 + k * .8) + 1.6 * math.sin(z * .09 + k)); Z = np.arange(-70, 371, 15.); y0, y1 = -.3 + 2.7 * k, -.3 + 2.7 * (k + 1)
                for a, b in zip(Z, Z[1:]): A0, B0, A1, B1 = f(a, k), f(b, k), f(a, k + 1) + s * .5, f(b, k + 1) + s * .5; q = [(A0, y0 - .4, a), (B0, y0 - .4, b), (B0 + s * .7, y1, b), (A0 + s * .7, y1, a)]; g.quad(q if s > 0 else q[::-1], shade(EAD if k < 4 else GRD, .95 + .12 * r.random())); q = [(A0 + s * .7, y1, a), (B0 + s * .7, y1, b), (B1, y1, b), (A1, y1, a)]; g.quad(q if s > 0 else q[::-1], shade(GR, .95 + .1 * r.random()))
                if k < 4:
                    for w in ((2.6, 5.4, 8.2) if k < 2 else (3.4, 7.2)): hedge(g, [(f(z, k) + s * w, z) for z in np.arange(-60, 361, 15 if k > 1 else 10.)], y1, 1.5, 1.1, seed=k * 9 + int(w) + (s > 0) * 50)
    p.put(T(terr), 'TeaTerraces', SW)
    def gv(g): [grove(g, x, z, 0 + 2.7 * q - .3, h, n, k) for k, (x, z, h, n, q) in enumerate(((-9, 20, 11, 11, 0), (-14, 46, 12, 10, 1), (67, 34, 12, 12, 1), (68, 88, 11, 10, 1), (-14, 118, 12, 12, 1), (69, 158, 12, 10, 1), (-15, 196, 11, 10, 1), (68, 226, 12, 12, 1), (-14, 262, 12, 12, 1), (68, 300, 11, 10, 1), (-14, 330, 11, 9, 1), (6, 62, 9, 8, 0), (50, 60, 9, 8, 0)))]; [house(g, x, z, 9, 6.5, 3.6, y, ry, PL, TL, WD, k, tiles=.8) for k, (x, z, y, ry) in enumerate(((-26, 78, 5.1, 90), (82, 128, 5.1, -90), (-27, 226, 5.1, 90), (83, 268, 5.1, -90)))]
    p.put(T(gv), 'GrovesAndFarms', SW, grad=(0, 14, .86, 1.05)); g = G(); g.push(tr(-o[0], 0, -o[1])); hol = [rect(14.1, 243.6, 41.9, 331.3), rect(10.1, 147.6, 45.9, 243.3), rect(9.1, 71.6, 46.9, 147.3), rect(20.1, 53.5, 35.9, 71.3), rect(-.5, -.9, 56.5, 53)]; ground(g, rect(-16, -76, 72, 376), GR, [(blob(x, z, a, b, k), GRD) for k, (x, z, a, b) in enumerate(((2, 110, 4, 24), (52, 180, 4, 30), (4, 300, 5, 20)))], y=-.32, holes=hol, step=30); g.tint = []; g.quad([(8, -6.5, 333), (48, -6.5, 333), (48, -6.5, 70), (8, -6.5, 70)], STX); g.pop(); p.put(g, 'ValleyGround', SW)
    g = G(); hills(g, 28 - o[0], 150 - o[1], 262, 74, ['Conc#93a6ab', 'Conc#a3b4b7', 'Conc#b4c2c4'], 6, 64, 5, rough=.75); hills(g, 28 - o[0], 150 - o[1], 340, 118, ['Conc#abbabe', 'Conc#b8c5c7', 'Conc#c6d0d0'], 6, 64, 15, rough=.8); p.put(g, 'MistHills', SW); skydome(p, (28 - o[0], 0, 150 - o[1]), SW, R=560)
def done(p): scenery(p, OFF[p.seg]); p.export(); p.save()
