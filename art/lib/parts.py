"""場景共用零件。先用 face() 把座標換到方塊的一面：x 由左到右、y 向上、z=0 為外框線，配件全部放在 z≤0。"""
import math
import numpy as np
from meshkit import *
def face(g, rect, sd):
    x, z, w, d = rect; o, a, L = {'S': ((x, 0, z + d), 0, w), 'N': ((x + w, 0, z), 180, w), 'W': ((x, 0, z), -90, d), 'E': ((x + w, 0, z + d), 90, d)}[sd]; g.T = tr(*o) @ rot('Y', a); return L
def home(g): g.T = Matrix.Identity(4)
def screws(g, pts, r=.016, m='P_Steel', ax=(0, 0, 1)): [g.lathe(p, ax, [(-.004, r), (.007, r), (.011, r * .7)], m, 6, (False, True)) for p in pts]
def panel(g, x0, y0, x1, y1, z, m, t=.03, c=.012, sc=.07, r=.014):
    """鎖在 z 面上的薄板，四角螺絲。"""
    g.box((x0, y0, z - .01), (x1, y1, z + t), m, c)
    if sc: screws(g, [(x, y, z + t) for x in (x0 + sc, x1 - sc) for y in (y0 + sc, y1 - sc)], r)
def louvre(g, x0, y0, x1, y1, z, n, fr='P_Teal', bk='P_Black', sl='P_Grip', d=.05):
    g.box((x0, y0, z - .01), (x1, y1, z + .004), bk, 0); [g.box(a, b, fr, .008) for a, b in (((x0 - .05, y0 - .05, z - .01), (x1 + .05, y0, z + d)), ((x0 - .05, y1, z - .01), (x1 + .05, y1 + .05, z + d)), ((x0 - .05, y0, z - .01), (x0, y1, z + d)), ((x1, y0, z - .01), (x1 + .05, y1, z + d)))]; h = (y1 - y0) / n
    for i in range(n): y = y0 + (i + .5) * h; g.extrude([(z + .004, y + h * .3), (z + .012, y + h * .34), (z + d - .008, y - h * .26), (z + d - .014, y - h * .32)], x0, x1, sl, 'x')
def door(g, x0, y0, x1, y1, z, m, hinge=0, handle=True, t=.035, seam='P_Black', nh=2, inset=True):
    """櫃門：hinge=0 左鉸鏈、1 右鉸鏈。"""
    g.box((x0 - .02, y0 - .02, z - .01), (x1 + .02, y1 + .02, z + .008), seam, 0); g.box((x0, y0, z), (x1, y1, z + t), m, .012); hx, kx = (x0, x1) if not hinge else (x1, x0); s = 1 if not hinge else -1
    if inset and x1 - x0 > .5 and y1 - y0 > .8: g.box((x0 + .09, y0 + .1, z + t - .002), (x1 - .09, y1 - .1, z + t + .01), m, .008)
    for i in range(nh): y = y0 + (y1 - y0) * (.15 + .7 * i / max(1, nh - 1)); g.lathe((hx, y - .06, z + t - .004), (0, 1, 0), [(0, .017), (.12, .017)], 'P_Steel', 10)
    if handle: k = kx - s * .1; ym = min(y0 + (y1 - y0) * .5, 1.25); g.box((k - .026, ym - .11, z + t), (k + .026, ym + .11, z + t + .014), 'P_Black', .005); g.sweep([(k, ym - .08, z + t + .012), (k, ym - .07, z + t + .05), (k, ym + .07, z + t + .05), (k, ym + .08, z + t + .012)], .011, 'P_Grip', 8)
def gauge(g, x, y, z, r=.09, a=30, dial='M_Cream', bez='P_Grip'):
    g.lathe((x, y, z - .01), (0, 0, 1), [(0, r), (.05, r), (.058, r * .9), (.044, r * .86)], bez, 28, (True, False)); g.lathe((x, y, z + .034), (0, 0, 1), [(0, r * .87), (.0005, r * .86)], dial, 28, (False, True)); T = g.T.copy()
    for i in range(9): g.T = T @ tr(x, y, z + .035) @ rot('Z', 120 - i * 30); g.box((-.004 * r / .09, r * .62, 0), (.004 * r / .09, r * .78, .0012), 'M_Black', 0)
    g.T = T @ tr(x, y, z + .037) @ rot('Z', a); g.box((-.004 * r / .09, -r * .2, 0), (.004 * r / .09, r * .66, .002), 'M_Black', 0); g.T = T
def buttons(g, x, y, z, n=4, d=.09, ms=('P_Yellow', 'P_Cream', 'P_Black')): [g.lathe((x + i * d, y, z), (0, 0, 1), [(0, d * .27), (.012, d * .27), (.022, d * .19)], ms[i % len(ms)], 16, (False, True)) for i in range(n)]
def ebox(g, x0, y0, x1, y1, z, m='P_Cream', d=.16, lab=None, conduits=2):
    """牆面配電箱。"""
    g.box((x0, y0, z), (x1, y1, z + d), m, .012); g.box((x0 + .03, y0 + .03, z + d - .004), (x1 - .03, y1 - .03, z + d + .018), m, .008); g.box((x1 - .1, (y0 + y1) / 2 - .07, z + d + .016), (x1 - .06, (y0 + y1) / 2 + .07, z + d + .04), 'P_Black', .005); [g.lathe((x0, y, z + d), (0, 1, 0), [(0, .014), (.08, .014)], 'P_Steel', 8) for y in (y0 + .1, y1 - .18)]
    if lab: g.text(lab, ((x0 + x1) / 2 - .02, y1 - (y1 - y0) * .25, z + d + .0185), min(.11, (x1 - x0) * .2), 'M_Black', d=.002)
def pipe(g, pts, r, m, clamp=None, z=None, n=12, flange=()):
    """帶彎頭的管線；clamp 為固定座間距，z 為所貼牆面的 z。"""
    P = [V(p) for p in pts]; Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u = (a - b).normalized(); w = (c - b).normalized(); k = min(r * 3, (a - b).length * .45, (c - b).length * .45); [Q.append(b + u * k * (1 - t) ** 2 + w * k * t ** 2) for t in (0, .25, .5, .75, 1)]
    Q.append(P[-1]); g.sweep([tuple(q) for q in Q], r, m, n)
    if clamp:
        for a, b in zip(P, P[1:]):
            L = (b - a).length
            for i in range(int(L // clamp) + (L > clamp * .6)):
                p = a.lerp(b, (i + .5) / max(1, int(L // clamp) + (L > clamp * .6))); d = (b - a) / L; g.ring(tuple(p - d * .025), tuple(d), r * .98, r * 1.22, .05, 'P_Iron', n, .004)
                if z is not None and p.z - z < .6: g.box((p.x - (.03 if abs(d.x) < .5 else .025), p.y - .03, z), (p.x + (.03 if abs(d.x) < .5 else .025), p.y + .03, p.z - r * .8), 'P_Iron', .004)
    for p, d in flange: g.ring(tuple(V(p) - V(d) * .02), d, r * .98, r * 1.55, .04, m, 24, .006)
def blockbase(g, rect, H=3.2, base='P_Teal', cap='P_Teal', core='M_PaintGrey', i=.3, h0=.22, h1=.14, post='P_Teal', pw=.34, edge='P_Yellow', fill=True):
    """實體方塊的骨架：滿版底座與頂蓋、四角柱、內縮核心。"""
    x, z, w, d = rect; home(g); g.box((x, 0, z), (x + w, h0, z + d), base, .025); g.box((x, H - h1, z), (x + w, H, z + d), cap, .03)
    if edge: g.box((x + .02, h0 - .002, z + .02), (x + w - .02, h0 + .035, z + d - .02), edge, .01)
    if fill: g.box((x + i, h0, z + i), (x + w - i, H - h1 + .01, z + d - i), core, 0, 'tb')
    if post: [g.box((a, h0, b), (a + pw, H - h1 + .005, b + pw), post, .02) for a in (x + .015, x + w - pw - .015) for b in (z + .015, z + d - pw - .015)]
def lamp(L=2.4, m='M_TubeCool', drop=1.2):
    """吊掛長條日光燈，沿 x，原點在燈管高度中央。"""
    g = G(); g.extrude([(-.17, .1), (-.11, .17), (.11, .17), (.17, .1), (.165, .09), (-.165, .09)], -L / 2, L / 2, 'P_Cream', 'x', .004); g.box((-L / 2 + .1, .16, -.06), (L / 2 - .1, .22, .06), 'P_TealDark', .006)
    for z in (-.075, .075): g.lathe((-L / 2 + .05, .035, z), (1, 0, 0), [(0, .024), (L - .1, .024)], m, 12); [g.box((s * (L / 2 - .035) - .02, .005, z - .035), (s * (L / 2 - .035) + .02, .1, z + .035), 'P_Cream', .005) for s in (-1, 1)]
    [g.sweep([(s * L * .35, .2, 0), (s * L * .35, drop, 0)], .008, 'P_Iron', 5, False) for s in (-1, 1)]; return g
# ---------- 植栽與遠景 ----------
def leaf(g, p, az, L, w, up, droop, m, fold=.25):
    """一片葉：四段中肋、兩側微折，雙面材質只用一層面。"""
    d = V((math.cos(az), 0, math.sin(az))); s = V((-d.z, 0, d.x)); p = V(p); c = []; 
    for t, k in ((0, .12), (.3, .85), (.65, 1.), (1, .04)): q = p + d * L * t * math.cos(up) + V((0, L * (math.sin(up) * t - droop * t * t), 0)); u = V((0, w * k * fold, 0)); c += [q - s * w * k * .5 + u, q, q + s * w * k * .5 + u]
    g.add(c, [(j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3) for j in range(3) for i in range(2)], m, False)
def facade(x, y, n, n2):
    """遠景樓面：3 m 一格的窗與陽台帶。"""
    u, v = x % 3, y % 3; w = step(.5, .53, u) * (1 - step(2.2, 2.23, u)) * step(1.0, 1.03, v) * (1 - step(2.3, 2.33, v)); m = 1 - (step(1.3, 1.33, u) * (1 - step(1.37, 1.4, u))); b = 1 - step(.1, .13, v); r = ((x // 3) * 7 + (y // 3) * 13) % 5; return [(w * m, '#2b3a40', -w * .02, -.35), (w * m * (r == 2), '#6d6a58', 0, .2), (b * .5, '#5c6464', b * .01, 0)]
def block_house(g, x, z, w, d, h, m, roof='M_Roofs', kind=0):
    """低模鄰房：界外遠景。"""
    g.box((x, -.3, z), (x + w, h, z + d), m, 0, 'b'); g.box((x - .15, h, z - .15), (x + w + .15, h + .35, z + d + .15), 'M_Concrete', .02)
    if kind == 1: g.extrude([(x - .4, h + .3), (x + w + .4, h + .3), (x + w / 2, h + .3 + w * .28)], z - .4, z + d + .4, roof, 'z')
    elif kind == 2: g.box((x + w * .2, h + .35, z + d * .2), (x + w * .6, h + 2.6, z + d * .7), m, 0, 'b'); [g.sweep([(x + w * .8 + a, h + .3, z + d * .5 + b), (x + w * .8 + a, h + 1.4, z + d * .5 + b)], .04, 'M_Frame', 5) for a in (-.5, .5) for b in (-.5, .5)]; g.lathe((x + w * .8, h + 1.4, z + d * .5), (0, 1, 0), [(0, .7), (1.3, .7), (1.5, .3)], 'M_Tank', 16)
def tree(g, x, z, h, m, seed=0, trunk='M_Wood', n=5):
    """塊面樹冠：幾團不規則球。"""
    r_ = np.random.default_rng(seed); g.sweep([(x, -.3, z), (x + .15, h * .3, z), (x, h * .6, z + .1)], [.035 * h, .028 * h, .015 * h], trunk, 7)
    for i in range(n):
        a = i * 2.4; c = V((x + math.cos(a) * h * .17, h * (.55 + .32 * r_.random()), z + math.sin(a) * h * .17)); R = h * (.17 + .08 * r_.random()); k = 9; j = r_.random((6, k)) * .3 + .82; g.loft([[(c.x + R * math.sin(f) * math.cos(t) * j[q][e], c.y - R * .8 * math.cos(f), c.z + R * math.sin(f) * math.sin(t) * j[q][e]) for e, t in enumerate(np.linspace(0, math.tau, k + 1)[:-1])] for q, f in enumerate(np.linspace(.25, math.pi - .25, 6))], m)
