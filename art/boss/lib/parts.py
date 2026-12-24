"""各場地共用零件：護欄、圍牆、燈、箱桶、植栽、桁架、山丘、遠城，以及房間定位點與收尾。顏色由各場地傳入。"""
from kit import *
CONC, CODK, COLT = 'Conc#a3a8a5', 'Conc#7c8483', 'Conc#c2c5bf'; TEAL, TEDK, YELO, OLDW, INKD = 'Paint#38565b', 'Paint#294247', 'Paint#c1964b', 'Paint#d6d2c1', 'Paint#2c363b'; ALUM, ALDK, ALLT, IRON = 'Metal#a6b3b8', 'Metal#76858c', 'Metal#c2ccce', 'Metal#56646a'; RUBB = 'Rubber#2b3235'
BASE = [('hazard', 384, 48, d_hazard()), ('arrow', 70, 170, d_arrow()), ('tire', 128, 384, d_tire()), ('streak', 256, 170, d_streak()), ('chip', 120, 120, d_chip()), ('stop', 150, 150, d_text('停', '#ffffff', bold=5, pad=.05, wr=.5)), ('slow', 96, 230, d_text('慢\n行', '#ffffff', bold=5, pad=.04, wr=.45))]
one = lambda h, x, z: float(np.ravel(h(np.ravel(x).astype(float), np.ravel(z).astype(float)))[0])
# ---------- 排列 ----------
def run(g, path, L, fn, h=None, start=0, **k):
    """沿折線排模組；局部 +z 為路徑右側＝場內。高度跟地形。"""
    for x, z, ry, l, i in along(path, L): g.push(tr(x, one(h, x, z) if h else 0, z) @ rot('Y', ry)); fn(g, l, i + start, **k); g.pop()
def rr(L, W, r, k=4, dx=0): return [(dx + a * (L / 2 - r) + r * math.cos(math.radians(q + 90 * i / k)), b * (W / 2 - r) + r * math.sin(math.radians(q + 90 * i / k))) for a, b, q in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(k + 1)]
def cutrect(W, D, c): return [(c, 0), (W - c, 0), (W, c), (W, D - c), (W - c, D), (c, D), (0, D - c), (0, c)] if c else rect(0, 0, W, D)
def near(x, z, r): return np.hypot(np.maximum(np.maximum(r[0] - x, x - r[0] - r[2]), 0), np.maximum(np.maximum(r[1] - z, z - r[1] - r[3]), 0))
def walltint(W=None): return lambda x, z: (1 + .05 * np.sin(x * .23 + z * .11) + .035 * np.sin(z * .5 - x * .13)) * (1 - .1 * np.clip(1 - np.minimum(x, W - x) / 1.6, 0, 1))
def roomtint(F, k=1.):
    """房間地面的大塊明暗：掩體腳邊與牆邊略暗。"""
    W, D = F['size']; c = F.get('cut', 0)
    def f(x, z):
        q = 1 + .05 * np.sin(x * .23 + z * .11) + .035 * np.sin(z * .5 - x * .13)
        for r in F['wall'] + F['low']: q = q - .1 * k * np.clip(1 - near(x, z, r) / 1.4, 0, 1)
        e = np.minimum.reduce([x, W - x, z, D - z] + ([(x + z - c) / 1.414, (W - x + z - c) / 1.414, (x + D - z - c) / 1.414, (W - x + D - z - c) / 1.414] if c else [])); return q - .1 * k * np.clip(1 - e / 1.6, 0, 1)
    return f
def lines(xs, zs, W, D, m, t=.03): return [(rect(x - t, 0, x + t, D), m) for x in xs] + [(rect(0, z - t, W, z + t), m) for z in zs]
def dash(x, D, m, a=4., b=8., z0=1., w=.07): return [(rect(x - w, z, x + w, z + a), m) for z in np.arange(z0, D - a, b)]
# ---------- 小物 ----------
def wheel(g, x, z, sd, r=.5, w=.32, y=0):
    g.cyl((x, y + r, z - sd * w), (x, y + r, z), r, RUBB, 18, .05); g.lathe((x, y + r, z - sd * .02), (0, 0, sd), [(.021, r * .62), (.05, r * .6), (.05, r * .5), (.028, r * .3), (.075, r * .2), (.075, .001)], [ALUM, ALUM, IRON, IRON, ALLT], 14, (False, False))
def jersey(g, L, h=.95, m=COLT, w=.32, stripe=True, sc=YELO):
    g.extrude([(-w, 0), (-w, h), (-.15, h), (-.12, .36 * h / .95), (0, .2), (0, 0)], -L / 2 + .012, L / 2 - .012, m, 'x', .015)
    if stripe: g.quad([(-L / 2 + .06, h * .55, -.128), (L / 2 - .06, h * .55, -.128), (L / 2 - .06, h * .78, -.137), (-L / 2 + .06, h * .78, -.137)], sc)
def plant(g, x, y, z, s=1., seed=0, m='LeafD#64865c'):
    r = np.random.default_rng(seed); g.lathe((x, y, z), (0, 1, 0), [(0, .07 * s), (.14 * s, .1 * s), (.16 * s, .11 * s)], ('Paint#a9674a', 'Paint#5d7f86')[seed % 2], 10); tuft(g, x, y + .15 * s, z, s, seed, m)
def tuft(g, x, y, z, s=1., seed=0, m='LeafD#7d8b62', n=9):
    """塊面葉叢或草叢。"""
    r = np.random.default_rng(seed + 50)
    for k in range(n): a = k * 2.4 + r.random(); l = s * (.2 + .16 * r.random()); u = .7 + .6 * r.random(); d = V((math.cos(a), 0, math.sin(a))); q = V((-d.z, 0, d.x)); b = V((x, y, z)); c = b + d * l * .5 * math.cos(u) + V((0, l * .7 * math.sin(u) + .05 * s, 0)); t = b + d * l * math.cos(u) + V((0, l * math.sin(u), 0)); g.add([b, c + q * l * .22, t, c - q * l * .22], [(0, 1, 2, 3)], shade(m, .85 + .35 * r.random()), False)
def barrel(g, x, z, y=0, m=YELO): g.lathe((x, y, z), (0, 1, 0), [(0, .27), (.03, .3), (.3, .3), (.33, .315), (.36, .3), (.62, .3), (.65, .315), (.68, .3), (.9, .3), (.93, .27)], m, 14)
def block(g, x, z, y=0, ry=0, L=2.2, m=COLT, c=YELO): g.at(x, y, z, ry); g.extrude([(-.3, 0), (.3, 0), (.3, .14), (.14, .34), (.1, 1.0), (-.1, 1.0), (-.14, .34), (-.3, .14)], -L / 2, L / 2, m, 'x', .03); g.box((-.35, .97, -.115), (.35, 1.03, .115), c, .015); g.pop()
WOODCRATE = [False]   # 木料場地（06、07）設 True：木箱保留木紋，其餘場地一律是上漆的箱
def crate(g, x, y, z, w=1.0, h=.62, d=.7, m='Paint#5f7a80', ry=0):
    m = m if WOODCRATE[0] and m[:4] == 'Wood' else 'Paint#' + m.split('#')[1]
    g.at(x, y, z, ry); g.box((-w / 2, 0, -d / 2), (w / 2, h, d / 2), m, .025); [g.box((-w / 2 - .012, h * k, -d / 2 - .012), (w / 2 + .012, h * k + .05, d / 2 + .012), shade(m, .8), .008) for k in (.12, .8)]; g.box((-.16, h * .5, d / 2 - .01), (.16, h * .62, d / 2 + .012), INKD, 0); g.pop()
def bag(g, x, y, z, w=.7, d=.5, h=.42, m='Cloth#8f7f66', ry=0, strap='Paint#5b4a3c'):
    """布面行李：圓角箱身、兩道皮帶與扣、提把、四角護片。"""
    g.at(x, y, z, ry); g.rbox((-w / 2, .02, -d / 2), (w / 2, h, d / 2), min(.07, h * .2), m, 'z', .035, 4); g.rbox((-w / 2 - .006, h * .6, -d / 2 - .006), (w / 2 + .006, h * .6 + .02, d / 2 + .006), .03, shade(m, .62), 'y', .004, 2)
    for a in (-w * .27, w * .27): g.box((a - .025, .012, -d / 2 - .012), (a + .025, h + .012, d / 2 + .012), strap, .006); g.box((a - .035, h * .66, d / 2 + .008), (a + .035, h * .66 + .06, d / 2 + .024), 'Metal#9a8f78', .005)
    g.pipe([(-.1, h, 0), (-.09, h + .06, 0), (.09, h + .06, 0), (.1, h, 0)], .013, strap, 6, .03); [g.box((a * w / 2 - .03, .012, b * d / 2 - .03), (a * w / 2 + .03, .08, b * d / 2 + .03), shade(strap, .85), .01) for a in (-1, 1) for b in (-1, 1)]; g.pop()
def shelfgoods(g, C, q, y0, y1, seed=0):
    """層架貨物：帶蓋零件箱、法蘭疊、線捲、短管束；C 三色，q 層高內可用高度，y0／y1 上下層面。"""
    for j, (y, L) in enumerate(((y0, ((-1.02, 'box', .66, .46), (-.3, 'flange', .2, 0), (.5, 'box', .74, .5), (1.16, 'coil', .2, 0))), (y1, ((-1.08, 'tray', .56, .2), (-.4, 'coil', .2, 0), (.42, 'tubes', .66, 0), (1.12, 'box', .5, .34))))):
        for i, (x, t, w, h) in enumerate(L):
            m = C[(i + j + seed) % len(C)]
            if t == 'box': crate(g, x, y, .02, w, h, .62, m, (i * 5 + seed * 3) % 7 - 3)
            elif t == 'tray': g.box((x - w / 2, y, -.28), (x + w / 2, y + .03, .28), shade(m, .8), .004); [g.box((x - w / 2, y, s * .28 - .012), (x + w / 2, y + h, s * .28 + .012), m, .005) or g.box((x + s * w / 2 - .012, y, -.28), (x + s * w / 2 + .012, y + h, .28), m, .005) for s in (-1, 1)]; [g.lathe((x - .16 + .16 * k, y + .03, -.12 + .24 * (k % 2)), (0, 1, 0), [(0, .07), (.09 + .03 * (k % 2), .07), (.09 + .03 * (k % 2), .035), (.03, .03)], 'Metal#7d7f80', 8) for k in range(3)]
            elif t == 'flange': [g.lathe((x + .012 * (k % 2), y + .055 * k, .0), (0, 1, 0), [(0, w), (.045, w), (.05, w * .94), (.05, w * .45)], ['Metal#6d7072', 'Metal#8d9192', 'Metal#7a7d7e'], 14, (False, k == 5)) for k in range(6)]
            elif t == 'coil': coil(g, x, .02, y, w, 4, 'Paint#8a6d52', .04)
            else: [g.cyl((x - w / 2, y + .05 + .085 * r, -.2 + .1 * c + .05 * r), (x + w / 2, y + .05 + .085 * r, -.2 + .1 * c + .05 * r), .047, ('Metal#777b7d', 'Metal#8a7462')[(r + c) % 3 == 0], 8) for r in range(3) for c in range(5 - r)]; [g.box((x + a - .02, y, -.26), (x + a + .02, y + .28, .27), 'Paint#5b4a3c', .004) for a in ()]
def stack(g, x, z, y=0, seed=0, ry=0, C=('Paint#5f7a80', 'Paint#7c8b8c', 'Paint#6b8288')):
    """木箱堆：高約 1.3 m，可當掩體；底下墊木向下 .2 m，放在斜坡上也不懸空。"""
    g.at(x, y, z, ry); [g.box((x + a - .07, -.2, -.36), (x + a + .07, .03, .4), 'Paint#6b5a4b', .012) for x in (-.55, .56) for a in (-.4, 0, .4)]; crate(g, -.55, 0, 0, 1.05, .64, .8, C[0]); crate(g, .56, 0, .04, 1.05, .64, .8, C[1], 4); crate(g, -.4 + .1 * (seed % 3), .64, 0, 1.0, .6, .74, C[2], -6); g.pop()
def cones(g, L, y=0): [(g.box((x - .2, y, z - .2), (x + .2, y + .035, z + .2), INKD, .01), g.lathe((x, y + .03, z), (0, 1, 0), [(0, .15), (.22, .11), (.36, .08), (.62, .03)], ['Paint#b9713f', OLDW, 'Paint#b9713f'], 12)) for x, z in L]
def trolley(g, x, z, ry=0, y=0, box=True, m=YELO):
    g.at(x, y, z, ry); [g.box((-.65, h, -.36), (.65, h + .05, .36), ALUM, .012) for h in (.24, .82)]; [g.cyl((a, .2, b), (a, .9, b), .02, TEAL, 6) for a in (-.6, .6) for b in (-.32, .32)]; g.pipe([(-.62, .86, -.3), (-.86, 1.08, -.3), (-.86, 1.08, .3), (-.62, .86, .3)], .022, m, 8, .08); [g.cyl((a, .1, b - .03), (a, .1, b + .03), .1, RUBB, 10) for a in (-.5, .5) for b in (-.3, .3)]; box and crate(g, 0, .29, 0, .9, .4, .55); g.pop()
def lampost(g, x, z, y=0, ry=0, H=8., m=TEAL, glow='Paint#efe6cf', head=ALLT):
    g.at(x, y, z, ry); g.box((-.2, 0, -.2), (.2, .5, .2), COLT, .04); g.sweep([(0, .4, 0), (0, H - 1.2, 0), (0, H - .3, .3), (0, H, 1.1), (0, H + .05, 1.9)], [.1, .075, .07, .06, .05], m, 8); g.box((-.14, H - .04, 1.6), (.14, H + .08, 2.5), head, .03); g.box((-.1, H - .06, 1.7), (.1, H - .035, 2.4), glow, 0); g.box((-.12, 1.1, .06), (.12, 1.6, .16), OLDW, .015); g.pop()
def pipes(g, L, y, z, m=TEAL, r=.09, clamp=1.2, k=YELO): g.cyl((-L / 2, y, z), (L / 2, y, z), r, m, 10, caps=(False, False)); [g.box((x - .05, y - r - .03, z - r - .05), (x + .05, y + r + .03, z + r + .02), k, .01) for x in np.arange(-L / 2 + .4, L / 2, clamp)]
def boulder(g, x, y, z, rx, ry, rz, m, seed=0, n=9, k=5):
    """塊面岩石：低面數、分大面。"""
    r = np.random.default_rng(seed); S = []
    for j in range(k + 1): t = j / k; w = (.86, 1., .94, .72, .42, .12)[min(5, round(t * 5))]; S.append([(x + rx * w * math.cos(a) * (1 + .22 * (q - .5)), y + ry * t, z + rz * w * math.sin(a) * (1 + .22 * (q2 - .5))) for a, q, q2 in zip(np.linspace(0, math.tau, n + 1)[:-1] + r.random() * .5, r.random(n), r.random(n))])
    g.loft(S, m)
def truss(g, p, q, w, m, n=8, t=.12, k=None):
    """四弦桿格構柱／梁：p→q，邊長 w（可給 (起, 訖)）。"""
    p, q = V(p), V(q); d = (q - p); u = d.cross(V((0, 0, 1)) if abs(d.normalized().z) < .9 else V((1, 0, 0))).normalized(); v = d.normalized().cross(u); w = w if isinstance(w, tuple) else (w, w); C = lambda f, i: p + d * f + (u * ((-1, 1, 1, -1)[i]) + v * ((-1, -1, 1, 1)[i])) * (w[0] * (1 - f) + w[1] * f) / 2; k = k or shade(m, .92)
    for i in range(4):
        g.beam(C(0, i), C(1, i), t, t, m, 0, v); j = (i + 1) % 4
        for s in range(n): a, b = (i, j) if s % 2 else (j, i); g.beam(C(s / n, a), C((s + 1) / n, b), t * .55, t * .55, k, 0, v, 'ns'); g.beam(C((s + 1) / n, i), C((s + 1) / n, j), t * .5, t * .5, k, 0, v, 'ns')
# ---------- 東亞屋頂、石砌、民房、船 ----------
def hiproof(g, x0, z0, x1, z1, y, rise, m, ov=1.2, lift=.6, edge=None, tiles=0, n=6, top=.93, curve=1.35, ridge=None):
    """四坡屋頂：簷口微翹、坡面內凹。tiles 為瓦壟間距，0 表示不做。"""
    x0, z0, x1, z1 = x0 - ov, z0 - ov, x1 + ov, z1 + ov; half = min(x1 - x0, z1 - z0) / 2; lv = (0, .3, .65, 1.); edge = edge or shade(m, .72)
    def pt(t, sx, sz):   # sx、sz 在 0–1
        a = half * top * t; X0, X1, Z0, Z1 = x0 + a, x1 - a, z0 + a, z1 - a; u = min(sx, 1 - sx) * (x1 - x0); v = min(sz, 1 - sz) * (z1 - z0); return (X0 + (X1 - X0) * sx, y + rise * t ** curve + lift * (1 - t) ** 2 * max(0, 1 - math.hypot(u, v) / (half * .9)) ** 2, Z0 + (Z1 - Z0) * sz)
    E = [i / n for i in range(n)]; P = [(e, 0) for e in E] + [(1, e) for e in E] + [(1 - e, 1) for e in E] + [(0, 1 - e) for e in E]; S = [[pt(t, *q) for q in P] for t in lv]; g.loft(S, m); lo = [(a, b - .24, c) for a, b, c in [pt(.02, *q) for q in P]]; g.loft([lo, [(a, b + .03, c) for a, b, c in [pt(.004, *q) for q in P]]], edge, (True, False))
    a = half * top; r = ridge or shade(m, .82); ax = x1 - x0 >= z1 - z0; p, q = ((x0 + a, (z0 + z1) / 2), (x1 - a, (z0 + z1) / 2)) if ax else (((x0 + x1) / 2, z0 + a), ((x0 + x1) / 2, z1 - a)); w = half * (1 - top) + .12; g.box((min(p[0], q[0]) - (w * 0 if ax else w), y + rise - .12, min(p[1], q[1]) - (w if ax else 0)), (max(p[0], q[0]) + (0 if ax else w), y + rise + .38, max(p[1], q[1]) + (w if ax else 0)), r, .05)
    [g.sweep([V(pt(t, *c)) + V((0, .05, 0)) for t in (0, .3, .65, 1.)], .13, r, 6) for c in ((0, 0), (1, 0), (1, 1), (0, 1))]
    if tiles:
        for k in range(1, int((x1 - x0) / tiles)):
            s = k * tiles / (x1 - x0)
            for sz in (0, 1): g.sweep([V(pt(t, s, sz)) + V((0, .02, 0)) for t in (0, .3, .65, 1.)], .06, shade(m, 1.08), 4, False)
        for k in range(1, int((z1 - z0) / tiles)):
            s = k * tiles / (z1 - z0)
            for sx in (0, 1): g.sweep([V(pt(t, sx, s)) + V((0, .02, 0)) for t in (0, .3, .65, 1.)], .06, shade(m, 1.08), 4, False)
def masonry(g, L, i=0, H=2.4, m='Stone#c4b9a0', y0=0., th=.6, cap=None, row=.95, col=1.7, seed=0, k=.75):
    """大塊石砌牆：少數石塊凸出並換一階明暗。內側面 z=0。"""
    r = np.random.default_rng(i * 13 + seed); g.box((-L / 2, y0, -th), (L / 2, H, -.05), m, 0, 'b'); n = max(1, round((H - y0) / row)); h = (H - y0) / n
    for j in range(n):
        c = max(1, round(L / col)); w = L / c; s = (j % 2) * .5 * w
        for q in range(c + (j % 2)):
            a, b = max(-L / 2, -L / 2 + q * w - s), min(L / 2, -L / 2 + (q + 1) * w - s)
            if b - a > .3 and r.random() < k: g.box((a + .02, y0 + j * h + .02, -.06), (b - .02, y0 + (j + 1) * h - .02, -.045 + .05 * r.random()), shade(m, .9 + .2 * r.random()), .012, 'n')
    if cap: g.box((-L / 2, H - .02, -th - .08), (L / 2, H + .2, .08), cap, .03)
def house(g, x, z, w, d, h, y=0, ry=0, wall='Conc#c9c3b2', roof='Paint#5f6b6c', trim='Paint#6e5244', seed=0, ov=.9, tiles=0, face='s'):
    """民房：素牆、木框門窗、四坡瓦頂。只做朝路的一面細節。"""
    r = np.random.default_rng(seed); g.at(x, y, z, ry); g.box((-w / 2, -1.2, -d / 2), (w / 2, h, d / 2), wall, 0, 'b'); g.box((-w / 2 - .06, -1.2, -d / 2 - .06), (w / 2 + .06, .5, d / 2 + .06), shade(wall, .82), .02, 'b'); [g.box((a - .1, 0, d / 2 - .06), (a + .1, h, d / 2 + .08), trim, .015) for a in np.linspace(-w / 2 + .12, w / 2 - .12, max(2, round(w / 2.6) + 1))]; g.box((-w / 2, h - .35, d / 2 - .05), (w / 2, h - .1, d / 2 + .1), trim, .015); n = max(1, round(w / 2.6)); c = w / n
    for k in range(n):
        a = -w / 2 + (k + .5) * c
        if r.random() < .3: g.box((a - .55, 0, d / 2 - .02), (a + .55, 2.1, d / 2 + .05), shade(trim, .8), .015)
        else: g.box((a - .7, .95, d / 2 - .02), (a + .7, 2.1, d / 2 + .04), 'Mirror#73828a' if r.random() < .6 else 'Paint#b9ab8c', .0); [g.box((a + b - .03, .95, d / 2 + .03), (a + b + .03, 2.1, d / 2 + .07), trim, 0) for b in (-.7, 0, .7)]; g.box((a - .78, .86, d / 2), (a + .78, .96, d / 2 + .14), trim, .01)
    hiproof(g, -w / 2, -d / 2, w / 2, d / 2, h, min(w, d) * .32, roof, ov, .35, tiles=tiles, n=4); g.pop()
def hull(g, L, W, H, side, bottom, deck, sheer=.5, n=9, bow=.62, keel=.0):
    """木船殼：沿 x 放樣，船底在 y=0，甲板在 H；sheer 為首尾翹起。回傳甲板高與半寬函式。"""
    ww = lambda t: W / 2 * max(.12, 1 - abs(2 * t - 1) ** 2.6 * bow - (.0 if t < .5 else 0)); hh = lambda t: H + sheer * abs(2 * t - 1) ** 2.4; kk = lambda t: keel + (H * .55) * max(0, abs(2 * t - 1) - .55) ** 1.4 * 1.6; S = []
    for t in np.linspace(0, 1, n): x = (t - .5) * L * (1 + 0); a, h, k = ww(t), hh(t), kk(t); S.append([(x, h, -a), (x, k + (h - k) * .45, -a * .97), (x, k, -a * .72), (x, k, a * .72), (x, k + (h - k) * .45, a * .97), (x, h, a)])
    g.loft(S, [side, bottom, bottom, bottom, side, deck]); tt = np.linspace(0, 1, n * 2 - 1); [g.sweep([((t - .5) * L, hh(t) + .05, s * (ww(t) - .02)) for t in tt], .09, shade(side, .75), 6) for s in (-1, 1)]; [g.sweep([((t - .5) * L, kk(t) + (hh(t) - kk(t)) * .47, s * (ww(t) * .97 + .01)) for t in tt], .07, shade(side, .85), 5) for s in (-1, 1)]; return hh, ww
def awning(g, x0, x1, w, y, h, m='Cloth#b8a888', n=8, rib='Wood#7d6650'):
    """船篷：半圓篾篷，內外兩面。"""
    A = [(w / 2 * math.cos(a), y + h * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]; k = max(1, round((x1 - x0) / 1.3))
    for j in range(k):
        a, b = x0 + (x1 - x0) * j / k, x0 + (x1 - x0) * (j + 1) / k; e = .03 * (j % 2)
        for (z0, y0), (z1, y1) in zip(A, A[1:]): g.quad([(a, y0 + e, z0), (a, y1 + e, z1), (b, y1 + e, z1), (b, y0 + e, z0)], shade(m, 1.04 if j % 2 else .94))
    [g.sweep([(x, b + .02, a) for a, b in A], .045, rib, 5) for x in np.linspace(x0, x1, max(2, k // 2 + 1))]
def sampan(g, x, z, y=0, ry=0, L=8., W=2.1, seed=0, side='Wood#8a6f58', cloth='Cloth#b8a888', roof=True, tilt=0):
    """舢舨：y 為水面高。"""
    g.push(tr(x, y - .35, z) @ rot('Y', ry) @ rot('X', tilt)); hh, ww = hull(g, L, W, .85, side, shade(side, .7), shade(side, .82), .5); roof and awning(g, -L * .2, L * .2, W * .92, .85, 1.15, cloth); g.box((L * .27, .85, -W * .3), (L * .34, 1.15, W * .3), shade(side, 1.1), .02); g.cyl((-L * .3, 1.0, W * .2), (L * .2, 1.25 if not roof else 2.2, W * .3), .03, 'Wood#b79a72', 6); g.pop()
def coil(g, x, z, y=0, r=.55, n=4, m='Paint#a08c6a', t=.07):
    """盤繩。"""
    [g.ring((x, y + k * t * 1.7, z), (0, 1, 0), r - t * 2 - .02 * (k % 2), r - .03 * (k % 2), t * 1.9, shade(m, .92 + .08 * (k % 2)), 18) for k in range(n)]
def chunk(g, b, t, m, top=None):
    """不規則岩塊：底、頂各 n 點（順序相同）；依形心自動朝外。top 為頂面材質。"""
    P, Q = [V(q) for q in b], [V(q) for q in t]; n = len(P); c = (sum(P, V((0, 0, 0))) + sum(Q, V((0, 0, 0)))) / (2 * n)
    for k, q in enumerate([Q, P] + [[P[a], P[(a + 1) % n], Q[(a + 1) % n], Q[a]] for a in range(n)]):
        e = sum(((q[a] - c).cross(q[(a + 1) % len(q)] - c) for a in range(len(q))), V((0, 0, 0))); mid = sum(q, V((0, 0, 0))) / len(q); q = q if e.dot(mid - c) > 0 else q[::-1]; g.add(q, [tuple(range(len(q)))], (top or shade(m, 1.14)) if k == 0 else m if k < 2 else shade(m, (1, 1.06, .95, 1.03, .97, 1)[(k - 2) % 6]), False)
def walk(path, w, r, joints=False):
    """沿折線走，回傳 (x, z, 方向x, 方向z, 半寬)。joints 會在轉折處補一塊。"""
    p = None
    for a, b in zip(path, path[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); u = 0
        if joints and p: q = (d[0] + p[0], d[1] + p[1]); l = math.hypot(*q) or 1; q = (q[0] / l, q[1] / l); yield a[0] + q[1] * -.12 * w, a[1] + q[0] * .12 * w, q[0], q[1], w * .5
        p = d
        while u < L - 1e-3: e = min(L, u + w * (.65 + .8 * r.random())); e = L if L - e < w * .5 else e; m = (u + e) / 2; yield a[0] + d[0] * m, a[1] + d[1] * m, d[0], d[1], (e - u) / 2; u = e
def cliff(g, path, H, m, seed=0, step=7., rows=5, lean=.3, y0=-4., rough=2.2, snow=None, top=8., back=True, worn=None, bush=None):
    """分層塊狀岩壁：path 右側為露出面，逐層往左後退縮；snow 給色時岩階覆薄雪或苔草。
    worn 給一組岩色時，每塊挑色、頂緣風化削圓；bush 給色時岩階長矮灌木。"""
    r = np.random.default_rng(seed)
    for j in range(rows):
        for x, z, dx, dz, w in walk(path, step * (1 + .1 * j), r, True):
            hh = (H(x, z) if callable(H) else H) - y0; ya, yb = y0 + hh * j / rows - hh * .06 * (j > 0), y0 + hh * (j + 1 + (r.random() - .5) * (.6 if j < rows - 1 else 1.1)) / rows; ox, oz = dz, -dx; f = hh * j / rows * lean + rough * (r.random() - .35) * (1 if j else .5); w2 = w * (1.12 + .12 * r.random()); tw = (r.random() - .5) * .42 * w
            Q = lambda u, v, y: (x + dx * u + ox * v, y, z + dz * u + oz * v); s = hh / rows * lean * (.25 + .9 * r.random()); D = f + top + hh * lean; k0, k1 = w2 * (.12 + .3 * r.random()), w2 * (.12 + .3 * r.random()); c0, c1 = w * .25 * r.random(), w * .25 * r.random(); sl = hh / rows * .22 * (r.random() - .5)
            if worn:
                mm = worn[int(r.random() * len(worn))]; mm = shade(mm, .86 + .06 * j + .16 * r.random()); ym = lambda q: ya + (yb - ya) * q; A = [(-w2, f + tw + k0 * 1.1), (-w2 + k0, f + tw * .8), (w2 - k1, f - tw * .8), (w2, f - tw + k1 * 1.1), (w2, D), (-w2, D)]; q1, q2 = .3 + .25 * r.random(), .8 + .1 * r.random(); e = min(1.5, w * .3) * (.6 + .6 * r.random()); u_ = (1, 1, -1, -1, -1, 1); b_ = (1, 1, 1, 1, 0, 0)
                R_ = [[Q(u + u_[i] * a * (1. if i in (0, 3) else .7), v + b_[i] * c, ym(q) + (sl if i in (2, 3, 4) else -sl) * q) for i, (u, v) in enumerate(A)] for a, c, q in ((0, 0, 0), (-.1, s * q2 + .02 - .2 * q1, q2), (e, s + e * 1.15, 1.))]
                [chunk(g, R_[i], R_[i + 1], shade(mm, (.98, 1.1)[i]), (shade(snow, .9 + .14 * r.random()) if snow and r.random() < .75 else shade(mm, 1.18)) if i == 1 else None) for i in range(2)]
                if bush and r.random() < .2: [boulder(g, *(lambda P: (P[0], yb - .25, P[2]))(Q((r.random() - .5) * w, f + s + e + .6 + .9 * r.random(), 0)), .7 + .7 * r.random(), .8 + .8 * r.random(), .7 + .6 * r.random(), shade(bush, .85 + .3 * r.random()), int(r.random() * 999), 6, 3) for _ in range(1 + int(r.random() * 2))]
                continue
            chunk(g, [Q(-w2, f + tw + k0 * 1.1, ya), Q(-w2 + k0, f + tw * .8, ya), Q(w2 - k1, f - tw * .8, ya), Q(w2, f - tw + k1 * 1.1, ya), Q(w2, D, ya), Q(-w2, D, ya)], [Q(-w2 + c0, f + s + tw + k0 * 1.1, yb - sl), Q(-w2 + k0 + c0, f + s + tw * .8, yb - sl), Q(w2 - k1 - c1, f + s - tw * .8, yb + sl), Q(w2 - c1, f + s - tw + k1 * 1.1, yb + sl), Q(w2, D, yb + sl), Q(-w2, D, yb - sl)], shade(m, .8 + .3 * r.random()), shade(snow, .92 + .1 * r.random()) if snow and r.random() < .8 else None)
def crag(g, path, y0, y1, m, seed=0, w=2.2, row=1.5, depth=1.1, rough=.4, snow=None, over=0.):
    """場邊岩面：塊面都退在 path 之後，不侵入右側走道。"""
    r = np.random.default_rng(seed); n = max(1, round((y1 - y0) / row))
    for j in range(n):
        for x, z, dx, dz, h in walk(path, w * (1 + .15 * (j % 2)), r):
            a, b = [y0 + (y1 - y0) * k / n for k in (j, j + 1)]; last = j == n - 1; b += (r.random() * .5 if last else .15); f, s = .02 + rough * r.random(), .2 * r.random(); Q = lambda u, v, y: (x + dx * u + dz * v, y, z + dz * u - dx * v); e = .06; k = min(h * .4, .12 + .3 * r.random()); D = depth + over * last; t = .1 * r.random()
            chunk(g, [Q(-h - e, f + k * .8, a), Q(-h - e + k, f, a), Q(h + e - k, f + t, a), Q(h + e, f + t + k * .8, a), Q(h + e, D, a), Q(-h - e, D, a)], [Q(-h + .05, f + s + k * .8, b), Q(-h + k + .05, f + s, b), Q(h - k - .05, f + s + t, b - t), Q(h - .05, f + s + t + k * .8, b - t), Q(h, D, b - t), Q(-h, D, b)], shade(m, .82 + .3 * r.random()), snow if last else None)
def crock(g, x, z, a, b, y0, H, m, seed=0, snow=None):
    """大岩石：幾塊切面岩互相疊靠。"""
    r = np.random.default_rng(seed)
    for k, (u, v, s, h) in enumerate(((0, 0, .82, 1), (.36, .3, .6, .72), (-.4, .22, .56, .56), (.1, -.42, .62, .8), (-.22, -.3, .5, .42))):
        A = sorted(np.linspace(0, math.tau, 8)[:-1] + r.random(7) * .5); R = [.86 + .22 * r.random() for _ in A]; tilt = (r.random() - .5, r.random() - .5); q = lambda f, y, w: [(x + a * (u + s * f * R[i] * math.cos(t)) , y + w * (tilt[0] * math.cos(t) + tilt[1] * math.sin(t)), z + b * (v + s * f * R[i] * math.sin(t))) for i, t in enumerate(A)]; yh = y0 + (H - y0) * h; ym = y0 + (yh - y0) * (.45 + .2 * r.random()); c = shade(m, .84 + .26 * r.random()); chunk(g, q(1, y0, 0), q(.94, ym, .5), c); chunk(g, q(.95, ym, .5), q(.56 + .14 * r.random(), yh, .5), shade(c, 1.06), snow if h > .6 else None)
def cavetop(g, x0, z0, x1, z1, y, m, seed=0, n=3.2, j=.7):
    """岩洞頂：朝下的起伏塊面，最低點為 y。"""
    r = np.random.default_rng(seed); X, Z = [np.linspace(a, b, max(2, round((b - a) / n) + 1)) for a, b in ((x0, x1), (z0, z1))]; f = y if callable(y) else (lambda x, z: y); P = [[V((a, f(a, b) + j * r.random(), b)) for b in Z] for a in X]
    for i in range(len(X) - 1):
        for k in range(len(Z) - 1): q = [P[i][k], P[i + 1][k], P[i + 1][k + 1], P[i][k + 1]]; [g.add(t if (t[1] - t[0]).cross(t[2] - t[0]).y < 0 else t[::-1], [(0, 1, 2)], shade(m, .8 + .25 * r.random()), False) for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]])]
def snowcap(g, x0, z0, x1, z1, y, rise, ov, cut=.45, m='Snow#c3cbce', lift=.35, **k):
    """屋頂薄雪：比屋面略縮、略高，露出簷口。"""
    h = min(x1 - x0, z1 - z0) / 2 + ov; h2 = h - cut; hiproof(g, x0, z0, x1, z1, y + rise * (cut / h / .93) ** 1.35 + k.get('up', .1), rise * h2 / h, m, ov - cut, lift * .5, m, n=k.get('n', 4))
def planks(x0, z0, x1, z1, w, m, seed=0, along='x', L=(5, 11), j=.10, gap=.0, jm=None):
    """木板鋪面的標記：每排依長度分段、逐片換明暗，回傳給 ground() 的 marks。"""
    r = np.random.default_rng(seed); M = []; a0, a1, b0, b1 = (x0, x1, z0, z1) if along == 'x' else (z0, z1, x0, x1); n = max(1, round((b1 - b0) / w)); w = (b1 - b0) / n; R = lambda a, b, c, d: rect(a, c, b, d) if along == 'x' else rect(c, a, d, b)
    for i in range(n):
        a = a0 - r.random() * L[0]
        while a < a1: b = a + L[0] + (L[1] - L[0]) * r.random(); u, v = max(a, a0), min(b, a1); v - u > .2 and M.append((R(u, v, b0 + i * w, b0 + (i + 1) * w), shade(m, 1 - j + 2 * j * r.random()))); a = b
        jm and M.append((R(a0, a1, b0 + i * w - .02, b0 + i * w + .02), jm))
    return M
def retain(g, p, q, h, y0, m, cap, step=2., over=.02):
    """擋土面：p→q，朝路徑右側，頂緣跟 h；大塊石與壓頂。"""
    n = max(1, round(math.hypot(q[0] - p[0], q[1] - p[1]) / step)); r = np.random.default_rng(int(abs(p[0] * 7 + p[1]))); pt = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); d = V((q[0] - p[0], 0, q[1] - p[1])).normalized(); nn = V((-d.z, 0, d.x)); H = lambda t: one(h, *pt(t)) if callable(h) else h
    for i in range(n):
        a, b = i / n, (i + 1) / n; (xa, za), (xb, zb) = pt(a), pt(b); ya, yb = H(a) + over, H(b) + over; A, B = V((xa, y0, za)), V((xb, y0, zb)); g.add([A, B, V((xb, yb, zb)), V((xa, ya, za))], [(0, 1, 2, 3)], shade(m, .94 + .1 * r.random()), False); lo = min(ya, yb) - .28
        k = max(1, round((lo - y0) / .9))
        for j in range(k):
            if r.random() < .62 and lo - y0 > .5: u, w = y0 + (lo - y0) * j / k + .03, y0 + (lo - y0) * (j + 1) / k - .03; c = A.lerp(B, .5); g.push(Matrix.Translation(V((c.x, 0, c.z))) @ rot('Y', -math.degrees(math.atan2(d.z, d.x)))); l = (B - A).length / 2 - .04; g.box((-l, u, -.02), (l, w, .03 + .05 * r.random()), shade(m, .9 + .2 * r.random()), .015, 'n'); g.pop()
        cap and g.beam(V((xa, ya - .1, za)) - nn * .1, V((xb, yb - .1, zb)) - nn * .1, .36, .22, cap, .02)
def sack(g, x, y, z, m, ry=0, w=.45, d=.31, h=.27, seed=0):
    """沙包：中段鼓、兩端收成縫邊，上面被壓得微凹。"""
    r = np.random.default_rng(seed); f = r.random(4) * 6; S = []
    for t in (-1, -.93, -.78, -.42, 0, .42, .78, .93, 1):
        u = abs(t); e = max(.0, 1 - u ** 3.2); hz = d * (.74 + .26 * e) * (1 + .04 * math.sin(3 * t + f[0])); hy = h * (.09 if u == 1 else .16 if u > .9 else .3 + .2 * e); yc = max(hy, h * (.34 + .16 * e)) - .004
        S.append([(t * w * (1 + (.03 * math.cos(a * 2) if u > .9 else 0)), yc + hy * math.copysign(abs(math.sin(a)) ** .72, math.sin(a)) * (1 - (.1 * math.exp(-(t * 2.2) ** 2) * (math.sin(a) > .6))), hz * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) + .012 * math.sin(4 * t + f[1])) for a in np.linspace(0, math.tau, 13)[:-1]])
    g.at(x, y, z, ry); g.loft(S, m); g.pop()
def sacks(g, x, z, y=0, ry=0, m='Cloth#bfae8a'): g.at(x, y, z, ry); [sack(g, a, b, c, shade(m, k), q, seed=i) for i, (a, b, c, k, q) in enumerate(((-.45, 0, 0, 1, 2), (.45, 0, .03, .92, -3), (0, .235, 0, 1.05, 3), (-.02, .47, .02, .96, -5), (-.5, 0, .62, .9, -2), (.42, 0, .64, 1.02, 4), (0, .235, .6, .95, -4)))]; g.pop()
def basket(g, x, z, y=0, r=.34, m='Wood#a88f72', full='Paint#8f9ca0'): g.lathe((x, y, z), (0, 1, 0), [(0, r * .75), (r * .9, r), (r * .95, r * .9), (r * .8, r * .85)], [m, shade(m, .85), full], 10)
def handcart(g, x, z, y=0, ry=0, WOOD='Wood#80796e', WDL='Wood#97907f', WDK='Wood#57524b', BRZ='Metal#8b7d63', REED='Cloth#a08a68'):
    g.at(x, y, z, ry); g.box((-1.0, .52, -.5), (1.0, .62, .5), WOOD, .02); [g.box((-1.0, .62, s * .5 - .03), (1.0, .9, s * .5 + .03), WDL, .015) for s in (-1, 1)]; [g.beam((-.9, .56, s * .42), (-2.1, .74, s * .36), .07, .07, WDK) for s in (-1, 1)]
    for s in (-1, 1): g.ring((.15, .42, s * .62 - .03), (0, 0, 1), .33, .42, .07, WDK, 18); g.cyl((.15, .42, s * .62 - .05), (.15, .42, s * .62 + .06), .07, BRZ, 8); [g.beam((.15 - .36 * math.cos(a), .42 - .36 * math.sin(a), s * .62), (.15 + .36 * math.cos(a), .42 + .36 * math.sin(a), s * .62), .04, .04, WOOD) for a in (0, 1.047, 2.094)]
    g.box((-.6, .62, -.36), (.5, 1.1, .36), WDL, .03); g.box((-.7, 1.06, -.42), (.6, 1.12, .42), REED, .02); g.pop()
# ---------- 遠景 ----------
def shared(p):
    """共用外景群組：各段內容相同、世界座標一致；多段同時載入時只留一份。"""
    if 'SharedWorld' not in p.g: p.group('SharedWorld', 'Exterior')
    return 'SharedWorld'
def skydome(p, at=None, parent='Exterior', **k): p.put(dome(**k), 'Sky', parent, at or (p.W / 2, 0, p.D / 2))
def hills(g, cx, cz, R, H, m, y0=-2., n=56, seed=0, gap=None, rows=3, rough=.5, lift=None):
    """環狀山影：R 內半徑、H 高；gap(角度°)→高度倍率，用來壓低某個方向。角度 0＝東、90＝南、270＝北。"""
    r = np.random.default_rng(seed); ph = r.random(6) * 6.28; P = []; K = []
    for i in range(n):
        a = i / n * math.tau; hh = 1 + rough * (.5 * math.sin(3 * a + ph[0]) + .35 * math.sin(7 * a + ph[1]) + .3 * math.sin(13 * a + ph[2])) + .12 * (r.random() - .5); hh = max(.12, hh) * H * (gap(math.degrees(a)) if gap else 1); row = [(cx + R * math.cos(a), y0, cz + R * math.sin(a))]
        for j in range(1, rows + 1): f = j / rows; w = 1 + .1 * (r.random() - .5); row.append((cx + (R + H * 1.5 * f * w) * math.cos(a + .02 * j), y0 + hh * math.sin(f * math.pi / 2) ** .9 * (1 + .14 * (r.random() - .5)), cz + (R + H * 1.5 * f * w) * math.sin(a + .02 * j)))
        P.append(row)
    mm = m if isinstance(m, (list, tuple)) else [m] * rows
    for i in range(n):
        for j in range(rows): a, b, c, d = P[i][j], P[(i + 1) % n][j], P[(i + 1) % n][j + 1], P[i][j + 1]; g.add([V(a), V(b), V(c), V(d)], [(0, 1, 2), (0, 2, 3)] if (i + j) % 2 else [(0, 1, 3), (1, 2, 3)], shade(mm[j], .93 + .14 * r.random()), False)
def town(p, o, keep, Y=-24., R=220, seed=11, pal=('City#c3cbcc', 'City#d3d3c9', 'City#b3bfc4', 'City#c9c5b6', 'City#a7b4bb'), roofs=('Conc#8f9a9c', 'Conc#a4a8a2', 'Conc#7f8d92'), hmax=26, step=19, box=(-320, 380, -260, 560), name='City', cap=1., parent='Exterior'):
    """遠城：keep(x, z)→False 的格子不放。世界座標，各段一致。"""
    cx, cz = o[0] + p.W / 2, o[1] + p.D / 2; r = np.random.default_rng(seed); g = G(); g.push(tr(-o[0], 0, -o[1]))
    for x0 in np.arange(box[0], box[1], step):
        for z0 in np.arange(box[2], box[3], step):
            a = r.random(7); x, z = x0 + (a[0] - .5) * 5, z0 + (a[1] - .5) * 5; d = math.hypot(x - cx, z - cz)
            if d > R or not keep(x, z) or a[6] > cap: continue
            w, l = step * (.42 + a[2] * .32), step * (.42 + a[3] * .32); h = 6 + (hmax - 6) * a[4] ** 2; m = pal[int(a[5] * (len(pal) - .01))]; g.box((x - w / 2, Y, z - l / 2), (x + w / 2, Y + h, z + l / 2), {'*': m, 't': roofs[int(a[1] * 2.99)]}, 0, 'b')
            if d < 140: g.box((x - w / 2 - .25, Y + h - .3, z - l / 2 - .25), (x + w / 2 + .25, Y + h + .35, z + l / 2 + .25), roofs[int(a[0] * 2.99)], 0, 'b'); a[3] > .5 and g.box((x - w * .2, Y + h + .3, z - l * .25), (x + w * .15, Y + h + 2.2, z + l * .1), m, 0, 'b'); a[2] > .55 and g.lathe((x + w * .3, Y + h + .3, z + l * .25), (0, 1, 0), [(0, .9), (1.6, .9), (1.8, .4)], 'Metal#9fb0b8', 10, (False, True))
    g.f and p.put(g, name, parent, grad=(Y, Y + 20, .78, 1.04))
# ---------- 定位點 ----------
def mobs(p, seg, mob=(), elite=(), h=None):
    for k, L in (('Mob', mob), ('Elite', elite)): [p.pt(f'{k}_{seg}_{i + 1}', x, z, one(h, x, z) if h else (q[0] if q else 0), role=r) for i, (x, z, r, *q) in enumerate(L)]
def rally(p, L=None):
    for n, x, z in L or (('Rally_Rin', 5.4, 6.2), ('Rally_Bastion', 10.8, 6.0), ('Rally_Vesper', 5.2, 9.6), ('Rally_Iris', 10.6, 9.8), ('Rally_Player', 8, 11.4), ('Rally_Drone', 8, 5.2), ('Rally_Wounded', 3.0, 12.6)): p.pt(n, x, z, ry=180)
def roompoints(p, F, boss, gate, exit_, covers, gather=None, extra=()):
    """gate=(寬, 高, 樞紐名)、exit_=(x, z, 寬, 高)；covers 節點名依 wall+low 順序。"""
    W, D = F['size']; x, z = F['p']; p.pt('P_Player', x, z, ry=180); [p.pt(f'P_Ally_{i + 1}', x + a, z + b, ry=180) for i, (a, b) in enumerate(((-4, 0), (4, 0), (-2, 2.5), (2, 2.5)))]; [p.pt(f'P_Boss_{i + 1}', *q, boss=boss if isinstance(boss, str) else boss[i]) for i, q in enumerate(F['e'])]; [p.pt(f'Obj_{i + 1}', *q, radius=2) for i, q in enumerate(F['obj'])]; p.pt('Out', *F['out']); [p.pt(f'Air_{i + 1}', *q, note='飛行參考投影，不是平台') for i, q in enumerate(F.get('air', ()))]; [p.pt(f'Landing_{i + 1}', *q) for i, q in enumerate(F.get('landing', ()))]
    p.pt('Gate', x, D, width=gate[0], height=gate[1], pivot=gate[2]); p.pt('Gather', *(gather or (x, D - 5.5)), size=[14, 9]); p.pt('Exit', exit_[0], exit_[1], width=exit_[2], height=exit_[3]); p.pt('In', x, D, width=6, height=5, facing='S'); [p.pt(n, *q) for n, *q in extra]; p.limit(cutrect(W, D, F.get('cut', 0))); p.meta['cover'] = [dict(node=n, rect=r, h=h) for n, r, h in zip(covers, F['wall'] + F['low'], [3.2] * len(F['wall']) + [.95] * len(F['low']))]; p.export(); p.save()
def offsets(SIZE, gx):
    """由南門 x 與各段尺寸推出世界位移（接點都在各段中央）。"""
    R = SIZE['Room']; o = {'Room': (0, 0), 'Seal': (0, 0)}; z = R[1]
    for s in ('D', 'C', 'B', 'A'):
        if s in SIZE: o[s] = (gx - SIZE[s][0] / 2, z); z += SIZE[s][1]
        if s == 'B' and 'B2' in SIZE: o['B2'] = (gx - SIZE['B2'][0] / 2, o['B'][1])
    return o
