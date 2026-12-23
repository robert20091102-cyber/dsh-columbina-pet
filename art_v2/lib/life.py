"""生活與維修小景。每組以牆根為原點：x 沿牆、y 上、z 朝場內，深度不超過 0.46 m。
放置只用場地邊界到外牆之間的 0.5 m 牆根帶，不進走道；自動避開出口、門窗與既有設備。"""
import math
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from meshkit import G, V, tr, rot, pbr
from style import SCALE, paint
X, Yx, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
class A:
    """帶局部座標的零件寫法。"""
    def __init__(s, g, x=0, z=.24, ry=0, y=0): s.g = g; s.x, s.z, s.y, s.ry = x, z, y, ry
    def __enter__(s): s.o = s.g.T.copy(); s.g.T = s.o @ tr(s.x, s.y, s.z) @ rot('Y', s.ry); return s.g
    def __exit__(s, *a): s.g.T = s.o
# ---------- 單件 ----------
def kettle(g, m='P_TealLight'): g.lathe((0, 0, 0), Yx, [(0, .075), (.015, .09), (.09, .085), (.13, .05), (.14, .045)], m, 14); g.lathe((0, .14, 0), Yx, [(0, .04), (.012, .03), (.02, .012), (.035, .014), (.042, .006)], 'P_Black', 10); g.sweep([(.07, .05, 0), (.12, .09, 0), (.14, .135, 0)], [.018, .012, .009], m, 8); g.sweep([(-.06, .12, 0), (-.05, .2, 0), (.05, .2, 0), (.06, .12, 0)], .006, 'P_Black', 6)
def mug(g, m='P_Cream'): g.lathe((0, 0, 0), Yx, [(0, .034), (.004, .038), (.082, .04)], m, 12, (True, False)); g.lathe((0, 0, 0), Yx, [(.082, .04), (.082, .036), (.07, .036)], 'P_TealDark', 12, (False, True)); g.sweep([(.036, .068, 0), (.062, .06, 0), (.06, .03, 0), (.036, .02, 0)], .005, m, 6)
def thermos(g, m='P_RedDull'): g.lathe((0, 0, 0), Yx, [(0, .05), (.01, .056), (.22, .056), (.25, .04)], m, 14); g.lathe((0, .25, 0), Yx, [(0, .036), (.045, .034), (.05, .028)], 'P_Cream', 12); g.ring((0, .03, 0), Yx, .05, .0585, .018, 'P_Steel', 14, .002)
def lunchbox(g): [g.rbox((-.09, i * .056, -.06), (.09, i * .056 + .05, .06), .03, m, c=.004) for i, m in enumerate(('P_Grey', 'P_Grey', 'P_Steel'))]; g.sweep([(-.094, .02, 0), (-.094, .19, 0), (.094, .19, 0), (.094, .02, 0)], .004, 'P_Black', 6)
def radio(g): g.rbox((-.13, 0, -.045), (.13, .15, .045), .02, 'P_YellowDull', 'z', .006); g.box((-.11, .025, .044), (.02, .125, .05), 'P_Black', .003); [g.box((-.105, .036 + i * .016, .049), (.015, .042 + i * .016, .053), 'P_Grey', 0) for i in range(5)]; [g.lathe((.075, y, .045), Z, [(0, .02), (.014, .018)], 'P_Cream', 10) for y in (.045, .1)]; g.sweep([(.1, .15, -.02), (.2, .4, -.02)], .003, 'P_Steel', 5)
def stool(g, m='P_YellowDull', h=.42): g.box((-.17, h - .035, -.13), (.17, h, .13), m, .008); [g.box((sx * .135 - .018, 0, sz * .1 - .018), (sx * .135 + .018, h - .035, sz * .1 + .018), m, .004) for sx in (-1, 1) for sz in (-1, 1)]; [g.box((-.117, .14, z - .01), (.117, .17, z + .01), m, .003) for z in (-.1, .1)]
def crate(g, w=.5, h=.3, d=.36, m='P_YellowDull', full=None):
    n = 3; b = h / n
    for i in range(n): [g.box((-w / 2, i * b + .006, z - .008), (w / 2, (i + 1) * b - .006, z + .008), m, .003) for z in (-d / 2 + .008, d / 2 - .008)]; [g.box((x - .008, i * b + .006, -d / 2 + .016), (x + .008, (i + 1) * b - .006, d / 2 - .016), m, .003) for x in (-w / 2 + .008, w / 2 - .008)]
    [g.box((x - .02, 0, z - .012), (x + .02, h + .004, z + .012), m, .003) for x in (-w / 2 + .036, w / 2 - .036) for z in (-d / 2 + .028, d / 2 - .028)]; g.box((-w / 2 + .016, .01, -d / 2 + .016), (w / 2 - .016, .025, d / 2 - .016), m, 0); full and g.box((-w / 2 + .02, .03, -d / 2 + .045), (w / 2 - .02, h * .82, d / 2 - .045), full, .02)
def pot(g, seed=1, r=.12, m='P_Clay'):
    g.lathe((0, 0, 0), Yx, [(0, r * .7), (r * 1.5, r * .95), (r * 1.52, r * 1.06), (r * 1.8, r * 1.08)], m, 14, (True, False)); g.lathe((0, r * 1.62, 0), Yx, [(0, r * 1.0), (.004, r * .5)], 'P_Seam', 12, (False, True)); g.lathe((0, r * 1.8, 0), Yx, [(0, r * 1.08), (0, r * .96), (-r * .2, r * .94)], m, 14, (False, False)); rng = np.random.default_rng(seed)
    for i in range(15):
        a = i * 2.4 + rng.uniform(-.3, .3); L = rng.uniform(1.2, 1.75) * r; up = rng.uniform(.5, 1.5); d = V((math.cos(a), 0, math.sin(a))); s = d.cross(V(Yx)); o = V((0, r * 1.6, 0)); w = r * .3; p1 = o + d * L * .45 + V((0, L * up * .62, 0)); p2 = o + d * L + V((0, L * up * .7, 0)); P = [o + s * w * .3, o - s * w * .3, p1 + s * w, p1 - s * w, p2]; k = (P[2] - P[0]).cross(P[3] - P[0]).normalized() * .0008
        g.add([*P, *[q - k for q in P]], [(0, 2, 3, 1), (2, 4, 3), (6, 8, 7, 5), (8, 9, 7)], 'P_Leaf' if i % 3 else 'P_LeafLight', False)
def jerry(g, m='P_TealLight'): g.rbox((-.17, 0, -.08), (.17, .42, .08), .04, m, 'z', .012); g.box((-.12, .1, .079), (.12, .34, .086), m, .004); g.sweep([(-.1, .41, 0), (-.08, .47, 0), (.05, .47, 0), (.07, .41, 0)], .011, m, 6); g.lathe((.125, .41, 0), Yx, [(0, .028), (.03, .026)], 'P_Black', 10)
def bucket(g, m='P_Grey'): g.lathe((0, 0, 0), Yx, [(0, .1), (.24, .14), (.245, .147), (.255, .147)], m, 16, (True, False)); g.lathe((0, 0, 0), Yx, [(.255, .147), (.255, .138), (.18, .128)], m, 16, (False, False)); g.lathe((0, .18, 0), Yx, [(0, .128), (.001, .06)], 'P_TealDark', 16, (False, True)); g.sweep([(-.145, .24, 0), (-.12, .13, .11), (0, .1, .155), (.12, .13, .11), (.145, .24, 0)], .004, 'P_Steel', 5)
def sack(g, m='P_Cloth', w=.44, h=.2): g.rbox((-w / 2, 0, -.15), (w / 2, h, .15), .09, m, 'x', .03); [g.box((s * w / 2 - .035 * (s > 0), h * .3, -.1), (s * w / 2 + .035 * (s < 0), h * .7, .1), m, .008) for s in (-1, 1)]
def jar(g, r=.17, m='P_Clay'): g.lathe((0, 0, 0), Yx, [(0, r * .6), (r * .5, r * .95), (r * 1.2, r), (r * 1.8, r * .7), (r * 1.95, r * .62), (r * 2.05, r * .7)], m, 16); g.lathe((0, r * 2.05, 0), Yx, [(0, r * .74), (r * .2, r * .7), (r * .34, r * .2)], 'P_Cloth', 14); g.ring((0, r * 1.88, 0), Yx, r * .6, r * .7, .02, 'P_RedDull', 14, .003)
def lantern(g, glow='M_LifeGlow'): g.lathe((0, 0, 0), Yx, [(0, .085), (.03, .085), (.05, .06)], 'P_TealDark', 12); g.lathe((0, .05, 0), Yx, [(0, .05), (.05, .062), (.12, .05)], glow, 10); g.lathe((0, .17, 0), Yx, [(0, .06), (.03, .07), (.055, .03), (.07, .03)], 'P_TealDark', 12); [g.sweep([(math.cos(a) * .072, .03, math.sin(a) * .072), (math.cos(a) * .076, .1, math.sin(a) * .076), (math.cos(a) * .062, .18, math.sin(a) * .062)], .003, 'P_Steel', 5) for a in np.arange(4) * math.tau / 4 + .4]; g.sweep([(-.06, .2, 0), (-.05, .3, 0), (.05, .3, 0), (.06, .2, 0)], .004, 'P_Steel', 5)
def toolbox(g, m='P_RedDull'): g.box((-.22, 0, -.1), (.22, .17, .1), m, .01); g.box((-.225, .17, -.105), (.225, .21, .105), m, .012); g.sweep([(-.09, .21, 0), (-.08, .255, 0), (.08, .255, 0), (.09, .21, 0)], .009, 'P_Black', 6); [g.box((x - .02, .14, .099), (x + .02, .19, .112), 'P_Steel', .003) for x in (-.13, .13)]
def gear(g, r=.14, t=.05, m='P_Iron', n=14):
    P = [(r * k * math.cos(a), r * k * math.sin(a)) for i in range(n) for a, k in ((i / n * math.tau, .86), ((i + .2) / n * math.tau, 1), ((i + .5) / n * math.tau, 1), ((i + .7) / n * math.tau, .86))]; g.add([V((x, y, z)) for z in (0, t) for x, y in P], [tuple(range(len(P)))[::-1], tuple(range(len(P), 2 * len(P)))] + [(i, (i + 1) % len(P), (i + 1) % len(P) + len(P), i + len(P)) for i in range(len(P))], m); g.ring((0, 0, t), Z, r * .2, r * .42, .02, 'P_Steel', 14, .004)
def tyre(g, r=.3, w=.16): g.lathe((0, 0, 0), Z, [(0, r * .6), (0, r * .9), (.03, r), (w - .03, r), (w, r * .9), (w, r * .6)], 'P_Rubber', 20, (False, False)); g.lathe((0, 0, 0), Z, [(.01, r * .62), (.03, r * .5), (w * .4, r * .45), (w * .4, r * .12), (w * .55, r * .1)], 'P_Grey', 18, (True, True)); g.lathe((0, 0, 0), Z, [(w, r * .6), (w * .5, r * .56)], 'P_Black', 18, (False, False))
def tape(g, m='P_YellowDull'): g.ring((0, 0, 0), Yx, .035, .055, .045, m, 14, .003)
def coil(g, r=.2, m='P_TealLight', turns=4): g.sweep([((r - .004 * i / 8) * math.cos(i / 12 * math.tau), .016 + .03 * i / 12, (r - .004 * i / 8) * math.sin(i / 12 * math.tau)) for i in range(12 * turns + 1)], .015, m, 6)
def umbrella(g, m='P_RedDull'): g.lathe((0, .02, 0), Yx, [(0, .006), (.05, .012), (.12, .03), (.55, .042), (.62, .012)], m, 8); g.sweep([(0, .62, 0), (0, .8, 0)], .008, 'P_YellowDull', 6); g.sweep([(0, .8, 0), (.02, .85, 0), (.06, .85, 0), (.075, .81, 0)], .01, 'P_YellowDull', 6)
def broom(g): g.sweep([(0, .35, 0), (.02, 1.35, -.1)], .012, 'P_Bamboo', 6); g.add([V(p) for p in ((-.13, 0, -.03), (.13, 0, -.03), (.13, 0, .03), (-.13, 0, .03), (-.025, .4, -.02), (.025, .4, -.02), (.025, .4, .02), (-.025, .4, .02))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'P_Bamboo'); [g.box((-.03, y, -.024), (.03, y + .014, .024), 'P_RedDull', 0) for y in (.33, .37)]
def coat(g, m='P_YellowDull'):
    n = 9
    for s in (1, -1):
        P = []; w_ = [(1.0, .1), (.93, .2), (.75, .2), (.35, .24), (0, .28)]
        for y, w in w_: P += [V((-w + 2 * w * i / (n - 1), y, (.035 + (1 - y) * .035 * (1 + .6 * (i % 2))) * (1 if s > 0 else .3))) for i in range(n)]
        F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(4) for i in range(n - 1)]; g.add(P, F if s > 0 else [f[::-1] for f in F], m, False); Q = [*(Q if s < 0 else []), *P]
    N_ = 5 * n; rim = [*range(0, N_, n), *range(N_ - n + 1, N_), *range(N_ - 1 - n, 0, -n), *range(n - 2, 0, -1)]; g.add(Q, [(a, b, b + N_, a + N_)[::-1] for a, b in zip(rim, rim[1:] + rim[:1])], m, False)   # 前後片收邊
    [g.sweep([(s * .17, .92, .03), (s * .27, .7, .05), (s * .28, .42, .06)], [.05, .05, .055], m, 7) for s in (-1, 1)]; [g.box((-.006 + .0, y, .07 + (1 - y) * .03), (.012, y + .02, .082 + (1 - y) * .03), 'P_Black', 0) for y in (.4, .6, .8)]
def cloth(g, w=.36, h=.5, m='P_Cloth', stripe='P_RedDull'): [g.box((-w / 2, -h * k, z), (w / 2, .0, z + .008), m, .003) for z, k in ((.008, 1), (-.016, .75))]; g.box((-w / 2, -.004, -.016), (w / 2, .008, .016), m, .003); [g.box((-w / 2 - .001, -h * k, .0155), (w / 2 + .001, -h * k + .02, .018), stripe, 0) for k in (.9, .8)]
def slippers(g, m='P_Denim'): [(g.rbox((x - .045, 0, -.12), (x + .045, .02, .12), .04, 'P_Cloth', c=.004), g.box((x - .046, .02, .0), (x + .046, .055, .09), m, .015)) for x in (-.06, .06)]
def blankets(g): [g.rbox((-.24 + .008 * i, i * .075, -.17), (.24 - .006 * i, i * .075 + .07, .17), .03, m, 'x', .008) for i, m in enumerate(('P_Denim', 'P_Cloth', 'P_RedDull', 'P_Cloth'))]
def bedroll(g, m='P_TealLight'): g.lathe((-.3, .11, 0), X, [(0, .09), (.02, .11), (.58, .11), (.6, .09)], m, 14); [g.ring((x, .11, 0), X, .1, .118, .03, 'P_YellowDull', 14, .003) for x in (-.18, .15)]; g.lathe((.3, .11, 0), X, [(0, .06), (.004, .058)], 'P_Cloth', 12)
def books(g, n=5, seed=2):
    rng = np.random.default_rng(seed); y = 0
    for i in range(n): t = rng.uniform(.02, .04); w = rng.uniform(.17, .22); a = rng.uniform(-.02, .02); g.box((-w / 2 + a, y, -.08), (w / 2 + a, y + t, .08), ('P_Denim', 'P_RedDull', 'P_YellowDull', 'P_TealLight', 'P_Cloth')[i % 5], .002); g.box((-w / 2 + a + .004, y + .004, .079), (w / 2 + a - .004, y + t - .004, .0815), 'P_Paper', 0); y += t + .0005
def bicycle(g):
    for x in (-.52, .52): g.ring((x, .33, -.015), Z, .3, .33, .03, 'P_Rubber', 28, .006); g.ring((x, .33, -.01), Z, .288, .301, .02, 'P_Steel', 28, .002); [g.sweep([(x, .33, 0), (x + .29 * math.cos(a), .33 + .29 * math.sin(a), 0)], .003, 'P_Steel', 4) for a in np.arange(8) * math.tau / 8]; g.lathe((x, .33, -.05), Z, [(0, .02), (.1, .02)], 'P_Steel', 8)
    F = 'P_TealLight'; bb, st, hd = (-.08, .3, 0), (-.2, .75, 0), (.36, .78, 0); [g.sweep(p, r, F, 8) for p, r in (((bb, st), .017), ((bb, (.39, .68, 0)), .019), (((-.17, .66, 0), hd), .016), ((bb, (-.52, .33, .035)), .01), ((st, (-.52, .33, .035)), .009), (((.35, .86, 0), (.42, .6, 0), (.5, .38, .03), (.52, .33, .035)), .014))]
    g.rbox((-.33, .8, -.07), (-.08, .85, .07), .04, 'P_Black', c=.01); g.sweep([st, (-.21, .8, 0)], .011, 'P_Steel', 6); g.sweep([(.35, .85, 0), (.35, .95, 0)], .011, 'P_Steel', 6); g.sweep([(.22, .97, -.19), (.33, .97, -.17), (.37, .95, 0), (.33, .97, .17), (.22, .97, .19)], .01, 'P_Steel', 6); [g.sweep([(.24, .97, s * .187), (.15, .965, s * .195)], .015, 'P_Black', 6) for s in (-1, 1)]; g.ring((bb[0], bb[1], .02), Z, .06, .085, .012, 'P_Iron', 16, .002); [g.sweep([(bb[0], bb[1], s * .05), (bb[0] + s * .12, bb[1] - s * .1, s * .06)], .009, 'P_Steel', 6) for s in (-1, 1)]
    g.box((-.76, .7, -.09), (-.42, .715, .09), 'P_Steel', .003); [g.sweep([(-.52, .33, s * .045), (-.6, .7, s * .08)], .005, 'P_Steel', 5) for s in (-1, 1)]
    with A(g, -.59, 0, 0, .716): crate(g, .3, .18, .22, 'P_YellowDull', 'P_Cloth')
    g.sweep([(-.08, .3, .03), (.0, .0, .16)], .008, 'P_Steel', 5)
def sheets(g, seed=3):
    """靠牆的備用鋼板與舊門板。"""
    rng = np.random.default_rng(seed)
    for i, m in enumerate(('P_Grey', 'P_TealLight', 'P_YellowDull', 'P_Cream')): w, h = rng.uniform(.5, .8), rng.uniform(.9, 1.5) - i * .1; o = g.T.copy(); g.T = o @ tr(rng.uniform(-.12, .12), .003, .16 + i * .045) @ rot('X', -5.5); g.box((-w / 2, 0, 0), (w / 2, h, .022), m, .004); [g.lathe((x, y, .021), Z, [(0, .012), (.006, .009)], 'P_Steel', 6) for x in (-w / 2 + .05, w / 2 - .05) for y in (.06, h - .06)]; g.T = o
def pipes(g):
    for i, (x, r, h, m) in enumerate(((-.3, .045, 1.9, 'P_Grey'), (-.18, .06, 2.1, 'P_TealLight'), (-.03, .04, 1.7, 'P_Steel'), (.09, .055, 2.0, 'P_Grey'), (.24, .035, 1.5, 'P_Clay'))): g.sweep([(x, 0, .3 - .02 * i), (x + .03 * (i - 2), h, .06)], r, m, 10, inner=r * .72)
def shelf(g, w=1.2, ys=(.12, .62, 1.12, 1.6), d=.38):
    [g.box((x - .015, 0, z - .015), (x + .015, ys[-1] + .12, z + .015), 'P_TealLight', .003) for x in (-w / 2 + .015, w / 2 - .015) for z in (.03, d)]; [g.box((-w / 2, y - .02, .015), (w / 2, y, d + .015), 'P_Grey', .003) for y in ys]
def board(g, w=1.1, h=.75, seed=1):
    """布告板：任務表、日曆、小孩的畫、手繪地圖。"""
    g.box((-w / 2, 0, 0), (w / 2, h, .025), 'P_YellowDull', .005); g.box((-w / 2 + .04, .04, .024), (w / 2 - .04, h - .04, .03), 'P_Cloth', 0); rng = np.random.default_rng(seed); x = -w / 2 + .14
    while x < w / 2 - .12:
        for y in ((.2, .5) if h > .62 else (h / 2 + .01,)):
            pw, ph = rng.uniform(.14, .2), rng.uniform(.16, .24); o = g.T.copy(); g.T = o @ tr(x + rng.uniform(-.01, .01), y + rng.uniform(-.02, .02), .0305) @ Matrix.Rotation(math.radians(rng.normal(0, 4)), 4, 'Z'); k = rng.integers(4); g.box((-pw / 2, -ph / 2, 0), (pw / 2, ph / 2, .002), 'P_Paper', 0)
            if k == 0: [g.box((-pw / 2 + .02, ph / 2 - .04 - j * .026, .0018), (pw / 2 - .02 - .03 * (j % 2), ph / 2 - .034 - j * .026, .0028), 'P_Seam', 0) for j in range(5)]
            elif k == 1: g.box((-pw / 2, ph / 2 - .05, .0018), (pw / 2, ph / 2, .003), 'P_RedDull', 0); [g.box((-pw / 2 + .02 + a * .026, -ph / 2 + .02 + b * .026, .0018), (-pw / 2 + .034 + a * .026, -ph / 2 + .034 + b * .026, .0028), 'P_Seam', 0) for a in range(4) for b in range(3)]
            elif k == 2: g.add([V((-.05, -.05, .003)), V((.05, -.05, .003)), V((.05, .01, .003)), V((-.05, .01, .003))], [(0, 1, 2, 3)], 'P_RedDull', False); g.add([V((-.06, .01, .0032)), V((.06, .01, .0032)), V((0, .06, .0032))], [(0, 1, 2)], 'P_TealLight', False)
            else: g.sweep([(-pw * .35, -ph * .3, .003), (-.01, 0, .003), (.02, ph * .1, .003), (pw * .35, ph * .3, .003)], .003, 'P_TealDark', 4)
            g.lathe((0, ph / 2 - .012, .002), Z, [(0, .008), (.008, .006)], 'P_RedDull', 6); g.T = o
        x += .23
def rail(g, w=.9, hooks=5): g.box((-w / 2, 0, 0), (w / 2, .06, .02), 'P_YellowDull', .004); [g.sweep([(-w / 2 + .08 + i * (w - .16) / (hooks - 1), .03, .018), (-w / 2 + .08 + i * (w - .16) / (hooks - 1), .02, .07), (-w / 2 + .08 + i * (w - .16) / (hooks - 1), .05, .08)], .005, 'P_Steel', 5) for i in range(hooks)]
def tools(g): 
    for x, L, m in ((-.3, .3, 'P_Steel'), (-.12, .24, 'P_Iron'), (.1, .34, 'P_Steel'), (.3, .28, 'P_Iron')): g.box((x - .012, -L, .06), (x + .012, 0, .074), m, .003); g.ring((x, -L - .015, .058), Z, .014, .032, .018, m, 10, .002); g.box((x - .015, -.02, .056), (x + .015, .03, .078), 'P_RedDull', .003)
# ---------- 小景（寬度、函式） ----------
def tea(g):
    with A(g, -.55): stool(g)
    with A(g, .1): crate(g, .62, .4, .38); g.box((-.33, .404, -.2), (.33, .424, .2), 'P_YellowDull', .004)
    for x, z, y, ry, f in ((.0, .2, .424, 20, kettle), (.2, .3, .424, 60, mug), (.31, .19, .424, -30, lambda q: mug(q, 'P_TealLight')), (-.13, .3, .424, 0, tape), (.68, .22, 0, 0, thermos), (.62, .33, 0, 15, slippers)):
        with A(g, x, z, ry, y): f(g)
    with A(g, .1, .0, 0, 1.35): board(g, .8, .7, 4)
def work(g):
    with A(g, 0, 0): shelf(g, 1.5, (.12, .62, 1.12))
    for x, y, f in ((-.45, .12, toolbox), (.1, .12, lambda q: crate(q, .4, .22, .28, full='P_Iron')), (.52, .12, jerry), (-.5, .62, lambda q: crate(q, .36, .2, .26, 'P_TealLight', 'P_Clay')), (-.05, .62, books), (.35, .62, radio), (.62, .62, tape), (-.5, 1.12, lambda q: coil(q, .14, 'P_RedDull')), (0, 1.12, lantern), (.3, 1.12, lunchbox), (.58, 1.12, mug)):
        with A(g, x, .21, 0, y): f(g)
    with A(g, 0, 0, 0, 1.95): rail(g, 1.0); tools(g)
def parts(g):
    with A(g, -.55, 0): sheets(g)
    with A(g, .3, .1): g.box((-.32, 0, 0), (.32, .1, .3), 'P_YellowDull', .006)
    for x, z, y, r in ((.14, .16, .24, .14), (.4, .18, .22, .12)):
        with A(g, x, z, 0, y): gear(g, r)
    with A(g, .85, .13, 0, .3): tyre(g)
    with A(g, .27, .3, 20, .1): tape(g)
def rest(g):
    with A(g, -.55): crate(g, .56, .34, .38); g.box((-.29, .344, -.19), (.29, .36, .19), 'P_YellowDull', .004)
    with A(g, -.55, .24, 0, .36): blankets(g)
    with A(g, .12): bedroll(g)
    with A(g, .15, .22, 0, .2): bedroll(g, 'P_Denim')
    with A(g, .62, .3, 10): slippers(g)
    with A(g, .62, .16): lantern(g)
    with A(g, .1, 0, 0, 1.75): rail(g, 1.1)
    with A(g, -.2, .02, 0, .8): coat(g)
    with A(g, .42, .06, 0, 1.75): cloth(g)
def plants(g):
    g.box((-.75, .3, .04), (.75, .33, .4), 'P_YellowDull', .005); [g.box((x - .02, 0, z - .02), (x + .02, .3, z + .02), 'P_YellowDull', .004) for x in (-.7, 0, .7) for z in (.07, .37)]
    for i, (x, y, r, m) in enumerate(((-.55, .33, .12, 'P_Clay'), (-.2, .33, .1, 'P_TealLight'), (.12, .33, .13, 'P_Clay'), (.48, .33, .11, 'P_Grey'), (-.4, 0, .09, 'P_Grey'), (.35, 0, .1, 'P_Clay'))):
        with A(g, x, .22, i * 50, y): pot(g, i + 3, r, m)
    with A(g, .95): bucket(g)
    with A(g, -.95, .2, 15): sack(g, h=.18, w=.3)
def store(g):
    for x, y, f in ((-.7, 0, lambda q: crate(q, .5, .32, .36, full='P_LeafLight')), (-.7, .325, lambda q: crate(q, .5, .3, .36, 'P_TealLight', 'P_Cloth')), (-.12, 0, sack), (-.1, .2, sack), (-.13, .4, lambda q: sack(q, 'P_Paper')), (.38, 0, jar), (.76, 0, lambda q: jar(q, .15, 'P_TealLight'))):
        with A(g, x, .23, 3, y): f(g)
    with A(g, .57, 0, 0, 1.25): rail(g, .7, 4)
    for x, m in ((.35, 'P_LeafLight'), (.52, 'P_RedDull'), (.72, 'P_LeafLight')):
        with A(g, x, .075, 0, 1.0): [g.lathe((.02 * math.sin(i * 2.4), .24 - i * .035, .02 * math.cos(i * 2.4)), Yx, [(-.028, .006), (0, .03), (.026, .008)], m, 7) for i in range(9)]
def wash(g):
    with A(g, -.5): g.box((-.3, .5, -.18), (.3, .53, .18), 'P_Grey', .005); [g.box((x - .018, 0, z - .018), (x + .018, .5, z + .018), 'P_TealLight', .004) for x in (-.27, .27) for z in (-.15, .15)]; g.lathe((0, .53, 0), Yx, [(0, .1), (.09, .165), (.1, .172)], 'P_Cream', 18, (True, False)); g.lathe((0, .53, 0), Yx, [(.1, .172), (.098, .16), (.05, .13)], 'P_Cream', 18, (False, False)); g.lathe((0, .578, 0), Yx, [(0, .131), (.001, .05)], 'P_TealLight', 18, (False, True))
    for x, z, y, f in ((.05, .24, 0, bucket), (.4, .2, 0, broom), (-.68, .2, .53, mug), (.75, .22, 0, lambda q: coil(q, .19)), (-.5, .24, 0, jerry)):
        with A(g, x, z, 0, y): f(g)
    with A(g, -.5, 0, 0, 1.5): rail(g, .8, 4)
    with A(g, -.6, .06, 0, 1.5): cloth(g)
    with A(g, -.28, .06, 0, 1.5): cloth(g, .22, .34, 'P_Cream', 'P_Denim')
def ride(g):
    with A(g, 0, .24, 0): bicycle(g)
    with A(g, .98, .12): umbrella(g)
    with A(g, .3, 0, 0, 1.45): rail(g, .8, 4)
    with A(g, .1, .02, 0, .52): pass
    with A(g, .48, .06, 0, 1.45): cloth(g, .26, .36, 'P_Denim', 'P_Cloth')
def pipe(g):
    with A(g, -.45, 0): pipes(g)
    with A(g, .15, .22, 0): jerry(g)
    with A(g, .55, .22, 8): toolbox(g)
    with A(g, .55, .22, -5, .272): tape(g)
    with A(g, .5, 0, 0, 1.3): board(g, .7, .55, 9)
def notice(g):
    with A(g, 0, 0, 0, 1.2): board(g, 1.5, .85, 7)
    with A(g, -.5): stool(g, 'P_TealLight')
    with A(g, .1, .2): lantern(g)
    with A(g, .5): stool(g)
    with A(g, .5, .22, 30, .42): books(g, 3)
SETS = dict(tea=(1.75, tea), work=(1.7, work), parts=(2.3, parts), rest=(1.75, rest), plants=(2.3, plants), store=(2.0, store), wash=(1.95, wash), ride=(2.2, ride), pipe=(1.8, pipe), notice=(1.6, notice))
def glow():
    if not bpy.data.materials.get('M_LifeGlow'): pbr('M_LifeGlow', color='#f3d9a4', rough=.6, emit=('#ffcf8a', 1.4))
# ---------- 放置 ----------
def free(objs, W, D, f=.5, step=.1, H=2., off=0.):
    """四面牆根帶中，沒有任何物件、背後有牆的區段。回傳 {側: [(起, 迄)]}。"""
    bpy.context.view_layer.update(); P, F, b = [], [], 0; Q = []
    for o in objs:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); P.append(np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)); F.append(t.reshape(-1, 3) + b); b += len(c)
    P, F = np.vstack(P), np.vstack(F); bv = BVHTree.FromPolygons([tuple(p) for p in P], F.tolist()); out = {}
    for side in 'NSWE':
        L = W if side in 'NS' else D; n = int(L / step); ok = np.ones(n, bool); S = {'N': lambda q, d: (q, d), 'S': lambda q, d: (q, D - d), 'W': lambda q, d: (d, q), 'E': lambda q, d: (W - d, q)}[side]; dr = {'N': (0, 0, -1), 'S': (0, 0, 1), 'W': (-1, 0, 0), 'E': (1, 0, 0)}[side]; al = (1, 0, 0) if side in 'NS' else (0, 0, 1)
        hy = np.zeros(n); T = P[F]; dep, u = {'N': (T[..., 2], T[..., 0]), 'S': (D - T[..., 2], T[..., 0]), 'W': (T[..., 0], T[..., 2]), 'E': (W - T[..., 0], T[..., 2])}[side]   # 牆根帶裡任何面佔到的區段都算有東西
        for a, b_ in zip(*((v / step) for v in (lambda m: (u[m].min(1), u[m].max(1)))((dep.max(1) > -f + off + .03) & (dep.min(1) < .1) & (T[..., 1].max(1) > .24) & (T[..., 1].min(1) < H)))): ok[max(0, int(a) - 1):max(0, int(b_) + 2)] = False
        for i in range(n):
            q = (i + .5) * step; g_ = [bv.ray_cast(Vector((*S(q, d)[:1], .4, S(q, d)[1])), Vector((0, -1, 0)), .6) for d in (-.05, -.25, -.44)]
            if any(h[0] is None or h[0][1] < -.09 or h[0][1] > .22 for h in g_): ok[i] = False; continue
            hy[i] = round(max(h[0][1] for h in g_), 3)
            for y in (.06, .3, .6, .95, 1.3, 1.7, H):
                y += max(hy[i], 0)
                x, z = S(q, .25); h = bv.ray_cast(Vector((x, y, z)), Vector(dr), 1.2)
                if h[0] is None or not f - off - .035 < h[3] - .25 < f + .06: ok[i] = False; break
                for d in (-.42 + off, -.28, -.12, -.03):
                    x, z = S(q, d); h = bv.ray_cast(Vector((x, y, z)), Vector(al), step)
                    if h[0] is not None: ok[i] = False; break
                if not ok[i]: break
        r, a = [], None
        for i in range(n + 1):
            if i < n and ok[i] and (a is None or abs(hy[i] - hy[a]) < .004): a = i if a is None else a
            elif a is not None: r.append((a * step, i * step, max(hy[a], 0))); a = None
        out[side] = [(max(p, .6), min(q, L - .6), y) for p, q, y in r if q - p > 1.6]
    return out
def furnish(st, sets, seed=1, gap=2.6, limit=14, f=.5, keep=(), off=0.):
    """把小景輪流排進空位；keep 為要避開的點（出口、入口），半徑 3 m；off 為牆面橫檔凸出的深度，小景往前讓開並壓薄。"""
    glow(); rng = np.random.default_rng(seed); objs = [o for o in st.col.objects]; fr = free(objs, st.W, st.D, f, off=off); cnt = 0; me = {}; put = []; L = []
    for side, R in fr.items():
        for a, b, y0 in R:
            q = a
            while q < b: L.append((side, q, b, y0)); q += 6 + rng.uniform(0, 4)
    L = [L[i] for i in rng.permutation(len(L))]; end = {}
    for side, q, b, y0 in L:
        if cnt >= limit: break
        for k in range(len(sets)):
            n = sets[(cnt + k) % len(sets)]; w, fn = SETS[n]
            if q + w > b: continue
            c = q + w / 2; pos, ry = st.side(side, c, y0, off + .004, f)
            if any(math.hypot(pos[0] - p[0], pos[2] - p[1]) < 3.4 for p in keep) or any(s == side and abs(c - o) < (w + ow) / 2 + gap for s, o, ow in put): continue
            if n not in me: g = G(); g.T = Matrix.Diagonal((1, 1, 1 - off * 2.1, 1)); fn(g); off and [g.box((x - .02, 0, .0), (x + .02, 1.95, .03), 'P_YellowDull', 0) for x in (-.62, .62)]; off and g.box((-.6, 1.9, .002), (.6, 1.94, .028), 'P_YellowDull', 0); g.T = Matrix.Identity(4); o = st.put(g, f'Life_{n}', 'Life', pos); o.rotation_euler = (0, 0, math.radians(ry)); me[n] = o; paint(o)
            else: st.inst(f'Life_{n}_{cnt}', me[n], 'Life', pos, ry)
            put.append((side, c, w)); cnt += 1; break
    getattr(st, 'spec', {}).__setitem__('life', [[s, round(c, 2), w] for s, c, w in put])
    print('生活小景', cnt, {s: [round(c, 1) for t, c, _ in put if t == s] for s in 'NSWE'}, flush=True); return put
# ---------- 道具用：貼合表面的補片 ----------
def stick(st, o, at, to, w, h, kind='plate', mat='P_YellowDull', turn=0, name=None):
    """從 at 朝 to 打一條線，在 o 的表面貼一塊 w × h 的補片，跟著曲面走，只高出 0.8 mm。kind：plate 鐵片＋鉚釘、cloth 布＋縫線、tape 膠帶、tag 標籤。"""
    from meshkit import conv
    me = o.data; me.calc_loop_triangles(); bpy.context.view_layer.update(); bv = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [t.vertices[:] for t in me.loop_triangles]); Mi = o.matrix_world.inverted(); a, b = Mi @ Vector(conv(at)), Mi @ Vector(conv(to)); d = (b - a).normalized(); up = Vector((0, 0, 1)) if abs(d.z) < .8 else Vector((0, 1, 0)); u = d.cross(up).normalized(); v = u.cross(d).normalized(); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); u, v = u * c + v * s, v * c - u * s; back = lambda p: Vector((p.x, p.z, -p.y))
    def P(x, y, e=.0008):
        h_ = bv.ray_cast(a + u * x + v * y, d, 5.)
        if h_[0] is None: raise ValueError(f'{o.name} 補片落空 {at}')
        return back(h_[0] - d * e)
    n = 2 if w < .06 else 4; Z_ = [[bv.ray_cast(a + u * x + v * y, d, 5.) for x in np.linspace(-w / 2, w / 2, n + 1)] for y in np.linspace(-h / 2, h / 2, n + 1)]
    if any(q[0] is None for r in Z_ for q in r): raise ValueError(f'{o.name} 補片落空 {at}')
    D_ = np.array([[q[3] for q in r] for r in Z_]); k_ = max(np.abs(np.diff(D_, 2, axis=0)).max() / h, np.abs(np.diff(D_, 2, axis=1)).max() / w) * n
    if k_ > .3: raise ValueError(f'{o.name} 補片跨到凹凸 {name} {at} {k_:.2f}')
    g = G(); X_, Y_ = np.linspace(-w / 2, w / 2, n + 1), np.linspace(-h / 2, h / 2, n + 1); g.add([P(x, y) for y in Y_ for x in X_], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat, False)
    m_ = n + 1; rim = [*range(m_), *[k * m_ + n for k in range(1, m_)], *range(m_ * m_ - 2, n * m_ - 1, -1), *[k * m_ for k in range(n - 1, 0, -1)]]; xy = [(X_[k % m_], Y_[k // m_]) for k in rim]; R_ = len(rim); g.add([P(x, y) for x, y in xy] + [P(x, y, -.0006) for x, y in xy], [(k, k + R_, (k + 1) % R_ + R_, (k + 1) % R_) for k in range(R_)], mat, False)   # 四周收邊
    def dash(x0, y0, x1, y1, t, m, e=.0014): q = Vector((x1 - x0, y1 - y0)).normalized() * t; k = Vector((-q.y, q.x)); g.add([P(x0 - k.x, y0 - k.y, e), P(x1 - k.x, y1 - k.y, e), P(x1 + k.x, y1 + k.y, e), P(x0 + k.x, y0 + k.y, e)], [(0, 1, 2, 3)], m, False)
    i = min(w, h) * .12; t = max(.0012, min(w, h) * .02)
    if kind == 'cloth':
        for s_ in (-1, 1):
            for k in range(6): q = -w / 2 + w * (k + .25) / 6; dash(q, s_ * (h / 2 - i), q + w / 12, s_ * (h / 2 - i), t, 'P_Paper'); q = -h / 2 + h * (k + .25) / 6; dash(s_ * (w / 2 - i), q, s_ * (w / 2 - i), q + h / 12, t, 'P_Paper')
    elif kind == 'plate': [dash(sx * (w / 2 - i) - t * 1.6, sy * (h / 2 - i), sx * (w / 2 - i) + t * 1.6, sy * (h / 2 - i), t * 1.6, 'P_Steel') for sx in (-1, 1) for sy in (-1, 1)]
    elif kind == 'tag': dash(-w / 2, h / 2 - i * 1.2, w / 2, h / 2 - i * 1.2, i, 'P_RedDull'); [dash(-w * .38, h * (.12 - k * .17), w * (.36 - .1 * (k % 2)), h * (.12 - k * .17), t, 'P_Seam') for k in range(3)]
    q = st.put(g, name or f'Story_{kind}_{o.name}', None, (0, 0, 0)); q.parent = o
    N = Vector(q.data.polygons[0].normal)   # 面朝外
    if N.dot(d) > 0: q.data.flip_normals()
    return q
def story(st, name, parent, items):
    """把小物件擺在指定位置：items＝[(函式, x, y, z, 轉角, 縮放)]，座標同 parent。"""
    glow(); g = G()
    for f, x, y, z, ry, k in items: g.T = tr(x, y, z) @ rot('Y', ry) @ Matrix.Scale(k, 4); f(g)
    return st.put(g, name, parent)
