"""06 茶山引水閘。python build_bamboo.py → bamboo.glb、bamboo.blend。場地座標：x 東、y 上、z 南，原點在西北角地面。
Pivot_Wheel_L / Pivot_Wheel_R 的轉軸是各自的 z 軸（面朝南）。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; from parts import *; import meshkit
F = {"id": "bamboo", "name": "茶山引水閘", "size": [56, 52], "p": [28, 45], "out": [8, 45], "obj": [[11, 15], [44, 15]], "e": [[28, 8]], "wall": [[5, 22, 8, 4], [43, 26, 8, 4], [20, 6, 3, 5], [33, 6, 3, 5]], "low": [[19, 30, 5, 2], [32, 30, 5, 2]], "air": [[19, 21], [36, 24], [22, 42], [34, 12]]}
st = Stage(__file__, 'bamboo', F, ('Floor', 'Walls', 'Blocks', 'Exterior')); st.fixmats = ('P_Concrete', 'P_Grey'); st.nfix = 2; D = math.radians
Q, Q2, PT, W, W2, CU, S, B, I, X, Y = 'P_Stone', 'P_StoneB', 'P_Patch', 'P_Wood', 'P_WoodRed', 'P_Copper', 'P_Steel', 'P_Bright', 'P_Iron', 'P_Black', 'P_Yellow'; q_ = dict(edge=.75, grime=.55, streak=.35, dirt='#2a322c')
procs({Q: ('#6f7f7a', .74, dict(wear='#a3aea6', primer='#87958e', **q_)), Q2: ('#5f706e', .72, dict(wear='#97a39c', primer='#788883', **q_)), PT: ('#b0ab98', .8, dict(wear='#cfcab8', primer='#a19c89', **q_)), W: ('#5b4331', .62, dict(edge=.7, wear='#a58460', primer='#6d523b', grime=.45, streak=.4)), W2: ('#6f4a35', .55, dict(edge=.8, wear='#bb8e63', primer='#7f5a40', grime=.35, streak=.2)), CU: ('#b87848', .38, dict(metal=.55, edge=.9, wear='#e0a878', primer='#5f8a7c', grime=.35, streak=.5)), 'P_Grip2': ('#c09a62', .22, dict(metal=.7, edge=.5, wear='#edd3a2', grime=.12, streak=0))})
st.flats(M_Void=('#10181a', .95, 0), M_Moss=('#4c5f43', .95, 0), M_TeaA=('#4b6a45', .95, 0), M_TeaA2=('#6d6a4c', .95, 0), M_TeaB=('#587662', .95, 0), M_TeaB2=('#727a66', .95, 0), M_TeaC=('#6c8a83', .95, 0), M_TeaC2=('#83938b', .95, 0), M_HillD=('#8299a0', 1., 0), M_HillE=('#9fb1b9', 1., 0)); pbr('M_WinWarm', color='#ffdca0', rough=.4, emit=('#ffc173', 2.2)); pbr('M_Lantern', color='#ffe2ae', rough=.6, emit=('#ffbf6e', 4.5)); pbr('M_Bamboo', rough=.6, vcol=True, double=True)
# ---------- 可拼貼表面 ----------
def ashlar_(w, h, g_, col, dh=.004):
    def f(x, y, n, n2):
        k = (y // h).astype(int); xx = x + w * .5 * (k % 2) + (n - .5) * .03; yy = y + (n2 - .5) * .02; e = np.minimum(np.minimum(xx % w, w - xx % w), np.minimum(yy % h, h - yy % h)); q = 1 - step(g_, g_ * 2.6, e); c = ((xx // w).astype(int) * 7 + k * 5) % 9; cr = (1 - step(.002, .005, np.abs(n - .5))) * step(.52, .62, n2)
        return [((c == 2) * .28, '#8b9a93', .0008 * (c == 2), 0), ((c == 5) * .3, '#39474a', -.0006 * (c == 5), -.04), ((c == 7) * .16, '#74806f', 0, 0), (cr * .7, '#222b2b', -.002 * cr, .1), (q * .85, col, -dh * q, .15)]
    return f
fl = dict(var=.12, rough=.6, bump=.0016, stain='#46564c'); st.surf('M_Floor', '#68736c', tile=6., seed=11, pattern=ashlar_(1.2, .75, .006, '#222c2a'), size=PX, **fl); st.surf('M_Inlay', '#7c8a82', .1, 3., 12, .6, .0012, '#59695e', pattern=ashlar_(.75, .8, .006, '#2b3633'))
st.surf('M_Concrete', '#6c7873', .12, 3., 23, .85, .002, '#4a5a50', streaks=.35, pattern=ashlar_(1., .5, .006, '#33403c')); st.surf('M_Frame', '#4d3a2c', .1, 2., 24, .65, .0005, '#33291f', streaks=.3); st.surf('M_Plaster', '#cfccbd', .07, 5., 25, .88, .0015, '#8f9688', streaks=.5)
def planks(p):
    def f(x, y, n, n2): e = np.minimum(x % p, p - x % p); q = 1 - step(.004, .01, e); c = (x // p).astype(int) * 5 % 7; return [((c == 2) * .2, '#8a6b4e', 0, 0), ((c == 4) * .25, '#33251b', 0, 0), (step(.5, .62, n2) * .15, '#a08360', 0, 0), (q * .9, '#17120e', -.005 * q, .2)]
    return f
st.surf('M_Plank', '#5f4735', .16, 2., 26, .68, .001, '#3b3027', streaks=.5, pattern=planks(.2)); st.surf('M_RoofBase', '#3d4a4c', .1, 2., 27, .7, .001, '#2d3a35')
def ripple(x, y, n, n2): r = lambda cx, cy, l: np.sin(np.hypot(x - cx, y - cy) * l); h = (np.sin(math.tau * (x * 3 + np.sin(math.tau * y / 2) * .25)) * .4 + np.sin(math.tau * (y * 2.5 + np.sin(math.tau * x) * .15)) * .3); return [(np.clip(h, 0, 1) * .16, '#7fa59f', h * .006, 0)]
st.surf('M_Water', '#1f3a3a', .06, 2., 28, .07, .0002, pattern=ripple); st.surf('M_Ground', '#3f4c3a', .2, 6., 29, .97, .006, '#2f3a2c')
# ---------- 地面：低色調石板、不連續水輪磨痕、A／B 兩種水紋 ----------
nz = fbm(256, 256, 7, 5, 31); N2 = lambda x, z: nz[np.clip(np.asarray(z) / 52 * 255, 0, 255).astype(int), np.clip(np.asarray(x) / 56 * 255, 0, 255).astype(int)]; near = lambda x, z, r: np.hypot(np.maximum(np.maximum(r[0] - x, x - r[0] - r[2]), 0), np.maximum(np.maximum(r[1] - z, z - r[1] - r[3]), 0))
def tint(x, z):
    k = .92 + .3 * (N2(x, z) - .5)
    for r in F['wall'] + F['low']: k = k - .16 * np.clip(1 - near(x, z, r) / 1.6, 0, 1)
    return k
big = fbm(PX, PX, 11, 6, 41)
def rough(X, Z, r0): b = big[(Z / 52 * (PX - 1)).astype(int), (X / 56 * (PX - 1)).astype(int)]; return np.clip(r0 - .46 * step(.5, .66, b), .1, .95)   # 積水反光
def ringmark(dx, dz, c, r, m, ed, px):
    """淡色水輪磨痕：兩圈擦痕與輪葉短刮痕，分成幾段，中間斷開。"""
    K = len(dx); n = fbm(K, K, 16, 5, 51); R = np.hypot(dx, dz); a = np.arctan2(dz, dx); seg = np.zeros_like(R)
    for a0, w, k in ((-2.5, .62, 1.), (-1.0, .5, .8), (.15, .36, .9), (1.35, .7, 1.), (2.75, .3, .7)): d = np.abs((a - a0 + math.pi) % math.tau - math.pi); seg = np.maximum(seg, (1 - step(w * .75, w, d)) * k)
    b = lambda r0, w: (1 - step(w * .5, w, np.abs(R - r0 - (n - .5) * .12))); pad = (np.abs((a * 24 / math.tau) % 1 - .5) < .1) * step(4.45, 4.5, R) * (1 - step(5.25, 5.3, R)); q = np.clip(np.maximum(np.maximum(b(5.35, .2), b(4.4, .12) * .8), pad * .6) * seg * (.45 + 1.1 * step(.35, .65, n)), 0, 1) * ed
    return mix(c, rgb('#a9b5a9'), q * .5), np.clip(r - q * .1, .05, 1), m, -.0012 * q
def waves(kind):
    def f(dx, dz, c, r, m, ed, px):
        K = len(dx); n = fbm(K, K, 14, 5, 52 + kind); fade_ = (1 - step(2.6, 3.4, np.maximum(np.abs(dx), np.abs(dz)))); cx = np.floor(dx / 1.2); inb = step(.07, .1, np.minimum(np.abs(dx % 1.2), 1.2 - np.abs(dx % 1.2)))
        if not kind: v = np.abs(np.sin((dz + .13 * np.sin(dx * math.tau / 1.2)) * math.pi / .25)); q = step(.9, .97, v) * inb * ((cx + 40) % 2 == 0)   # A：順流橫波，隔塊刻
        else:   # B：迎流的同心半圓
            u = (dx % 1.2) - .6; w = (dz % .75); rr = np.hypot(u, w - .75); q = step(.86, .96, np.abs(np.sin(rr * math.pi / .15))) * (rr < .6)
        q = q * fade_ * step(.36, .5, n); return mix(c, rgb('#8fa39a'), q * .6), np.clip(r + q * .1, .05, 1), m, -.003 * q
    return f
def cell(x, z): return 'M_Inlay' if (x < 5 and 23.2 < z < 24.8) or (x > 51 and 27.2 < z < 28.8) or (x < 1.6 and 42 < z < 48) else None
st.floor(tint, rough, {1.6}, {23.2, 24.8, 27.2, 28.8, 42., 48.}, cell, patches=[('Wheel', 28, 20, 12, ringmark), ('FlowA', 11, 15, 7, waves(0)), ('FlowB', 44, 15, 7, waves(1))]); st.kerb(h=.16, gaps=[('W', 42, 48), ('N', 24, 32)])
# ---------- 屋頂 ----------
def roof(g, x0, x1, z0, z1, ye, yr, up, axis='x', th=.1, pitch=.28, ends=True, m='M_RoofBase', tile=Q2, seg=20, r=.055):
    """硬山微翹瓦頂：軸向為屋脊方向，坡面內凹，兩端脊與簷微翹。"""
    L0, L1, a0, a1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); c = (a0 + a1) / 2; hw = (a1 - a0) / 2; P = (lambda u, y, v: (u, y, v)) if axis == 'x' else (lambda u, y, v: (v, y, u)); us = np.linspace(L0, L1, seg + 1); e = lambda u: abs((u - (L0 + L1) / 2) / ((L1 - L0) / 2)) ** 4
    Yv = lambda u, t: ye + (yr - ye) * t ** 1.28 + up * e(u) * (1 - .25 * t); ts = np.linspace(0, 1, 6)
    for s in (-1, 1):
        secs = [[P(u, Yv(u, t), c + s * hw * (1 - t)) for t in ts] + [P(u, Yv(u, t) - th, c + s * hw * (1 - t)) for t in ts[::-1]] for u in us]; g.loft(secs, m)
        n = round((L1 - L0) / pitch); [g.sweep([P(u, Yv(u, t) + r * .35, c + s * (hw * (1 - t) - (.012 if t == 0 else 0))) for t in np.linspace(0, .97, max(2, min(4, round(hw))))], r, tile, 5 if hw < 1 else 6) for u in L0 + (np.arange(n) + .5) * (L1 - L0) / n]
    rd = [P(u, Yv(u, 1) + r * 1.1, c) for u in us]; g.sweep(rd, r * 1.9, tile, 8)
    if ends:
        for u, s in ((L0, -1), (L1, 1)):
            for w in (-1, 1): g.sweep([P(u - s * r * 1.3, Yv(u, t) + r * .9, c + w * hw * (1 - t) * .985) for t in np.linspace(0, 1, 6)], r * 1.35, tile, 8)
# ---------- 青石閘墩 ----------
def ashlar(g, r, H, niche=None, seed=1, rows=6):
    """四面倒角石塊砌成，補過的塊用不同石色；niche=(面, a0, a1, y0, y1)。"""
    rg = np.random.default_rng(seed); x, z, w, d = r; ch = (H - .3) / rows; t = .5; j = .012; cram = []
    g.box((x + .3, .0, z + .3), (x + w - .3, H - .06, z + d - (.95 if niche else .3)), 'M_Void', 0, 'b')
    for sd in 'NSWE':
        L = face(g, r, sd); o = 0 if sd in 'NS' else t
        for i in range(rows):
            y0, y1 = i * ch, (i + 1) * ch; cuts = [o, L - o]; p = o + (.55 + .5 * rg.random() if i % 2 else 1.0 + .4 * rg.random())
            while p < L - o - .55: cuts.append(p); p += .8 + rg.random() * .75
            iv = [(max(a, o), b) for a, b in zip(sorted(cuts)[:-1], sorted(cuts)[1:])]
            if niche and sd == niche[0]:
                _, n0, n1, h0, h1 = niche
                if y1 > h0 + .02 and y0 < h1 - .02: iv = [q for a, b in iv for q in ((a, min(b, n0)), (max(a, n1), b)) if q[1] - q[0] > .02]
            for a, b in iv:
                k = rg.random(); m = PT if k < .1 else Q2 if k < .42 else Q; dd = rg.random() * .025; g.box((a + j / 2, y0 + j / 2, -t), (b - j / 2, y1 - j / 2, -dd - .004), m, .022)
                if m == PT and b - a > .5 and b < L - .3 and sd in 'NS': cram.append((sd, b, (y0 + y1) / 2, dd))
    for sd, b, y, dd in cram: face(g, r, sd); g.extrude([(b - .13, y - .045), (b, y - .016), (b + .13, y - .045), (b + .13, y + .045), (b, y + .016), (b - .13, y + .045)], -.06, -.002, CU, 'z', .004)   # 銅錠榫
    home(g); n = round(w / 1.33); [g.box((x + i * w / n + .004, H - .3 + .006, z), (x + (i + 1) * w / n - .004, H, z + d), Q if i % 3 else Q2, .035) for i in range(n)]
def pier(r, side, seed):
    """閘墩：南面凹龕裝絞盤閘輪，近渠一側是木閘板。"""
    g = G(); x, z, w, d = r; cx = w / 2; ashlar(g, r, 3.2, ('S', cx - 1.35, cx + 1.35, .1, 2.9), seed); g.T = tr(x + cx, 0, z + d)   # 局部：z=0 為南面
    g.box((-1.36, .0, -.95), (1.36, .1, -.02), Q, .02); g.box((-1.62, 2.62, -.9), (1.62, 2.9, -.01), PT, .03); [g.box((s * 1.36 - (0 if s > 0 else .14), .1, -.9), (s * 1.36 + (.14 if s > 0 else 0), 2.62, -.02), Q2, .02) for s in (-1, 1)]; g.box((-1.3, .1, -.93), (1.3, 2.62, -.88), 'M_Concrete', 0, 'b')
    for s in (-1, 1):   # 木架：立柱、橫梁、穿榫與銅包角
        g.box((s * 1.12 - .11, .1, -.86), (s * 1.12 + .11, 2.6, -.6), W, .014); g.box((s * 1.12 - .125, .1, -.875), (s * 1.12 + .125, .34, -.585), CU, .008); g.box((s * 1.12 - .125, 2.42, -.875), (s * 1.12 + .125, 2.61, -.585), CU, .008); [g.lathe((s * 1.12 + a, y, -.587), (0, 0, 1), [(0, .012), (.007, .009)], 'P_Grip2', 8, (False, True)) for a in (-.08, .08) for y in (.16, .28, 2.47, 2.56)]
    for y in (.5, 2.2): g.box((-1.2 + .19, y, -.82), (1.01, y + .17, -.64), W2, .012); [g.box((s * 1.12 - .04, y + .025, -.64), (s * 1.12 + .04, y + .145, -.545), W2, .008) or g.box((s * 1.12 - .06, y + .07, -.585), (s * 1.12 + .06, y + .095, -.56), W, .004) for s in (-1, 1)]
    g.box((-.26, 1.2, -.84), (.26, 1.8, -.58), W, .02); g.lathe((0, 1.5, -.58), (0, 0, 1), [(0, .2), (.03, .2), (.05, .15)], CU, 28, (False, True)); g.lathe((0, 1.5, -.88), (0, 0, 1), [(0, .075), (.45, .075)], S, 20)
    g.box((-.06, .12, -.8), (.06, 2.58, -.7), I, .006) if False else None; g.box((.36, .67, -.8), (.46, 2.2, -.7), S, .005); [g.box((.33, .74 + i * .085, -.79), (.365, .78 + i * .085, -.71), S, .004) for i in range(17)]; g.lathe((.17, 1.02, -.8), (0, 0, 1), [(0, .16), (.1, .16)], S, 24); g.box((.1, 2.24, -.63), (.72, 2.33, -.61), 'P_Grip2', .004); g.text(('左閘' if side == 'W' else '右閘') + '　開　閉', (.41, 2.255, -.6095), .06, 'M_Black', d=.002)
    home(g); L = face(g, r, side); m = L / 2   # 木閘板面向引水渠
    g.box((m - .95, .0, -.03), (m + .95, 2.7, -.0 - .002), 'M_Void', 0) if False else None
    return g
def sluice(r, side):
    """近渠側的木閘門：嵌在石墩表面內側 4 公分。"""
    g = G(); L = face(g, r, side); m = L / 2; [g.box((m + s * .98 - .11, .02, -.2), (m + s * .98 + .11, 2.75, -.002), W, .012) for s in (-1, 1)]; g.box((m - 1.25, 2.55, -.2), (m + 1.25, 2.78, -.0), W, .015); [g.box((m - .87 + i * .29, .05, -.16), (m - .87 + (i + 1) * .29 - .008, 2.05, -.035), W2 if i % 3 else W, .01) for i in range(6)]; [g.box((m - .87, y, -.06), (m + .87, y + .14, -.012), CU, .006) for y in (.35, 1.6)]; [g.lathe((m - .75 + i * .3, y + .07, -.012), (0, 0, 1), [(0, .02), (.008, .014)], 'P_Grip2', 8, (False, True)) for i in range(6) for y in (.35, 1.6)]
    [g.box((m + s * .98 - .12, y, -.21), (m + s * .98 + .12, y + .16, .0), CU, .005) for s in (-1, 1) for y in (.02, 2.38)]; [g.box((m + a - .035, 2.05, -.12), (m + a + .035, 2.56, -.06), S, .006) for a in (-.4, .4)]; home(g); return g
def wheel():
    """絞盤閘輪：八輻、銅箍輪轂、磨亮的外伸握柄。原點在軸心，轉軸為 z。"""
    g = G(); n = 8
    for i in range(n):   # 輪圈八段拼接，接縫木榫
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n; k = 5; T_ = np.linspace(a0 + .006, a1 - .006, k + 1); g.loft([[(q * math.cos(t), q * math.sin(t), h) for q, h in ((.7, -.05), (.84, -.05), (.855, -.035), (.855, .035), (.84, .05), (.7, .05), (.685, .035), (.685, -.035))] for t in T_], W2 if i % 2 else W)
    [g.T.__setitem__(slice(None), g.T) if False else None for _ in ()]
    for i in range(n):
        a = (i + .5) * math.tau / n; g.T = rot('Z', math.degrees(a)); g.lathe((0, 0, 0), (1, 0, 0), [(.12, .046), (.2, .05), (.38, .036), (.56, .046), (.7, .036)], W2, 14); g.lathe((0, 0, 0), (1, 0, 0), [(.85, .028), (.87, .036), (.9, .026), (.96, .031), (1.05, .035), (1.12, .031), (1.145, .02), (1.15, .001)], 'P_Grip2', 18, (True, False)); g.box((.672, -.05, -.056), (.868, .05, .056), CU, .006); [g.lathe((.77, b, .056), (0, 0, 1), [(0, .012), (.006, .008)], 'P_Grip2', 8, (False, True)) for b in (-.028, .028)]
        g.T = rot('Z', math.degrees(i * math.tau / n)); g.box((.75, -.05, .049), (.79, .05, .06), X, .003)
    home(g); g.lathe((0, 0, 0), (0, 0, 1), [(-.09, .1), (-.085, .17), (-.06, .185), (.06, .185), (.085, .17), (.09, .14), (.12, .13), (.135, .1), (.14, .05), (.145, .001)], CU, 32, (True, False)); [g.lathe((.155 * math.cos(q), .155 * math.sin(q), .086), (0, 0, 1), [(0, .013), (.008, .009)], 'P_Grip2', 8, (False, True)) for q in np.arange(8) * math.tau / 8]; return g
# ---------- 木構閘機房 ----------
def gatehouse(i):
    """3 × 5 × 3.2 m。原點在西北角。木架填板、銅包角、穿榫，屋脊兩端微翹，全部收在外形內。"""
    g = G(); w, d = 3., 5.; e = .14; g.box((.02, 0, .02), (w - .02, .3, d - .02), Q, .03); g.box((e + .1, .3, e + .1), (w - e - .1, 2.6, d - e - .1), 'M_Plank', 0, 'tb'); r = (0, 0, w, d)
    for a in (e, w - e - .22):
        for b in (e, d - e - .22, d / 2 - .11): g.box((a, .3, b), (a + .22, 2.55, b + .22), W, .014); g.box((a - .012, .3, b - .012), (a + .232, .5, b + .232), CU, .008); g.box((a - .012, 2.3, b - .012), (a + .232, 2.42, b + .232), CU, .006)
    for y0, y1, m in ((.5, .66, W2), (1.32, 1.45, W2), (2.42, 2.6, W)):
        for a in (e + .03, w - e - .19): g.box((a, y0, e + .2), (a + .16, y1, d - e - .2), m, .01)
        for b in (e + .03, d - e - .19): g.box((e + .2, y0, b), (w - e - .2, y1, b + .16), m, .01)
    for a, s in ((e, -1), (w - e, 1)): [g.box(*[tuple(map(float, p)) for p in ((min(a, a + s * .07), y, b - .035), (max(a, a + s * .07), y + .1, b + .035))], W2, .006) or g.box((min(a + s * .03, a + s * .05), y - .03, b - .012), (max(a + s * .03, a + s * .05), y + .13, b + .012), W, .003) for y in (.53, 1.335) for b in (e + .11, d / 2, d - e - .11)]   # 出頭榫與木楔
    for sd in 'NS':
        L = face(g, r, sd); g.box((.95, .3, -.235), (2.05, 2.4, -.12), W, .01); [g.box((1.0 + k * .53, .34, -.15), (1.47 + k * .53 + .04, 2.34, -.095), 'M_Plank', .008) for k in (0, 1)]; [g.box((1.02 + k * .53, y, -.1), (1.45 + k * .53 + .04, y + .07, -.082), CU, .004) for k in (0, 1) for y in (.5, 2.1)]; [g.ring((1.45 + k * .13, 1.25, -.088), (0, 0, 1), .035, .052, .012, 'P_Grip2', 18, .003) for k in (0, 1)]
    for sd in 'WE':
        L = face(g, r, sd)
        for c0 in (.62, 2.93): g.box((c0, 1.5, -.235), (c0 + 1.45, 2.36, -.2), 'M_WinWarm', 0); [g.box((c0 + q - .014, 1.48, -.215), (c0 + q + .014, 2.38, -.17), W, .003) for q in np.linspace(.0, 1.45, 8)]; [g.box((c0, y - .014, -.21), (c0 + 1.45, y + .014, -.165), W, .003) for y in (1.5, 1.78, 2.07, 2.36)]; [g.box((c0 + a, b, -.225), (c0 + a + .07, c, -.15), W2, .005) for a, b, c in ((-.07, 1.44, 2.42), (1.45, 1.44, 2.42))]
    home(g); roof(g, .06, w - .06, .06, d - .06, 2.56, 2.99, .06, 'z', .08, .24, seg=14, r=.04)
    for z in (.2, d - .26): g.extrude([(.3, 2.5), (w - .3, 2.5), (w - .3, 2.62), (w / 2, 2.92), (.3, 2.62)], z, z + .06, 'M_Plank', 'z')
    f = [f'{"東" if i else "西"}閘機房']; g.T = tr(w / 2, 0, d - .095); g.box((-.5, 2.44, 0), (.5, 2.6, .03), W2, .008); g.text(f[0], (0, 2.475, .031), .1, 'M_Cream', d=.002); home(g); return g
def trough():
    """雙槽石渠 5 × 2 × 0.95：石槽、中肋、銅包角，水面在槽內。"""
    g = G(); L, w = 5., 2.; [g.box((.12 + i * 1.19, 0, .12), (.12 + (i + 1) * 1.19 - .008, .16, w - .12), Q2, .015) for i in range(4)]
    for z0, z1 in ((.006, .2), (w - .2, w - .006), (w / 2 - .1, w / 2 + .1)): n = 4; [g.box((i * L / n + .004, .14, z0), ((i + 1) * L / n - .004, .944, z1), (Q, Q2, Q, PT)[(i + int(z0 * 3)) % 4], .028) for i in range(n)]
    for x0 in (0, L - .2): [g.box((x0 + .006, .14, a), (x0 + .194, .944, b), Q, .028) for a, b in ((.204, w / 2 - .104), (w / 2 + .104, w - .204))]
    for a, b in ((.18, w / 2 - .08), (w / 2 + .08, w - .18)): g.box((.18, .3, a), (L - .18, .34, b), Q2, 0); g.box((.19, .5, a + .01), (L - .19, .8, b - .01), 'M_Water', 0, 'b')
    for x in (0, L):
        for z in (0, w): s, t = (1 if x == 0 else -1), (1 if z == 0 else -1); p = lambda a, y0, b, y1, c, e: g.box((min(x + s * a, x + s * b), y0, min(z + t * c, z + t * e)), (max(x + s * a, x + s * b), y1, max(z + t * c, z + t * e)), CU, .005); p(.0, .6, .3, .945, .0, .016); p(.0, .6, .016, .945, .017, .3); p(.0, .938, .3, .95, .0, .19); p(.0, .938, .19, .95, .19, .3)
    [g.box((L / 2 - .3 + a, .8, z), (L / 2 - .1 + a, .87, z + .02), 'M_Moss', .006) for a, z in ((-.9, .2), (.7, .2), (.3, w / 2 + .1), (1.3, w / 2 + .1))]; [g.extrude([(x - .13, .55), (x - .035, .6), (x + .035, .6), (x + .13, .55), (x + .13, .69), (x + .035, .64), (x - .035, .64), (x - .13, .69)], z0, z0 + .012, CU, 'z', .003) for x in (L / 4, L / 2, L * .75) for z0 in (-.0, w - .012)]; return g
w = F['wall']; PL, PR_ = st.put(pier(w[0], 'W', 3), 'Pier_L', 'Blocks', angle=30), st.put(pier(w[1], 'E', 8), 'Pier_R', 'Blocks', angle=30); SL, SR = st.put(sluice(w[0], 'W'), 'Sluice_L', 'Blocks'), st.put(sluice(w[1], 'E'), 'Sluice_R', 'Blocks')
WL = st.put(wheel(), 'Pivot_Wheel_L', 'Blocks', (9, 1.5, 25.72), angle=32); WR = st.inst('Pivot_Wheel_R', WL, 'Blocks', (47, 1.5, 29.72)); G1, G2 = st.put(gatehouse(0), 'Gatehouse_W', 'Blocks', (20, 0, 6)), st.put(gatehouse(1), 'Gatehouse_E', 'Blocks', (33, 0, 6)); T1 = st.put(trough(), 'Low_Trough_W', 'Blocks', (19, 0, 30)); T2 = st.inst('Low_Trough_E', T1, 'Blocks', (32, 0, 30))
# ---------- 界外：院牆、引水渠、正堂、西門 ----------
def wallrun(g, a, b, H=2.5, ry=0, at=(0, 0, 0), win=()):
    """白灰院牆，頂上小瓦脊；局部 x 沿牆、z=0 為朝場內的面。"""
    g.T = tr(*at) @ rot('Y', ry); g.box((a, -.3, -.42), (b, .7, 0), 'M_Concrete', .03); g.box((a, .7, -.38), (b, H, -.05), 'M_Plaster', 0, 'tb'); T_ = g.T.copy(); roof(g, a, b, -.62, .2, H - .02, H + .3, 0, 'x', .06, .26, False, seg=2, r=.045)
    for x in win: g.T = T_ @ tr(x, 0, 0); g.ring((0, 1.62, -.06), (0, 0, 1), .5, .6, .05, W, 36, .008); g.lathe((0, 1.62, -.052), (0, 0, 1), [(0, .5), (.004, .499)], 'M_Void', 36, (False, True)); [g.box((q - .018, 1.62 - (.25 - q * q) ** .5, -.05), (q + .018, 1.62 + (.25 - q * q) ** .5, -.015), W, .004) for q in (-.3, -.1, .1, .3)]; [g.box((-(.25 - q * q) ** .5, 1.62 + q - .018, -.045), ((.25 - q * q) ** .5, 1.62 + q + .018, -.02), W, .004) for q in (-.22, .22)]
    home(g)
def court():
    g = G(); wallrun(g, -.9, 23.6, 2.5, 0, (0, 0, -.5), (4, 9, 14, 19)); wallrun(g, 32.4, 56.9, 2.5, 0, (0, 0, -.5), (37, 42, 47, 52)); wallrun(g, -56.9, .9, 2.7, 180, (0, 0, 52.5), (-51, -43, -35, -21, -13, -5))
    wallrun(g, -22.6, .9, 2.5, 90, (-.5, 0, 0), (-5, -11, -17)); wallrun(g, -41.6, -25.4, 2.5, 90, (-.5, 0, 0), (-30, -36)); wallrun(g, -52.9, -48.4, 2.5, 90, (-.5, 0, 0)); wallrun(g, -.9, 26.6, 2.5, -90, (56.5, 0, 0), (5, 11, 17, 23)); wallrun(g, 29.4, 52.9, 2.5, -90, (56.5, 0, 0), (34, 40, 46)); return g
def lantern(g, x, y, z):
    g.lathe((x, y, z), (0, 1, 0), [(-.24, .06), (-.22, .13), (-.1, .175), (.1, .175), (.22, .13), (.24, .06)], 'M_Lantern', 16); [g.lathe((x, y + a, z), (0, 1, 0), [(0, .1), (.05, .1)], W, 14) for a in (-.27, .22)]; g.sweep([(x, y + .26, z), (x, y + .5, z)], .012, I, 5, False)
def water():
    """東西引水渠：石渡槽架在界外，穿牆落進牆內 0.45 m 深的石斗（界線外側）。"""
    g = G()
    for s, x, z in ((-1, 0, 24), (1, 56, 28)):
        g.T = tr(x, 0, z) @ rot('Y', 0 if s > 0 else 180); g.box((.42, -.3, -1.45), (1.1, 3.5, 1.45), Q, .05)
        for a in (-.62, .5): g.box((.3, 2.55, a), (34, 3.25, a + .12), 'M_Concrete', .02)
        g.box((.3, 2.4, -.62), (34, 2.62, .62), 'M_Concrete', .02); g.box((.28, 2.6, -.5), (34, 3.02, .5), 'M_Water', 0, 'b'); [g.box((q - .4, -3, -.55), (q + .4, 2.42, .55), 'M_Concrete', .04) for q in (6, 12, 18, 24, 30)]; [g.box((q - .55, 2.1, -.7), (q + .55, 2.42, .7), Q2, .04) for q in (6, 12, 18, 24, 30)]
        g.box((.16, 2.36, -.66), (.5, 2.62, .66), Q, .03); [g.box((.16, 2.6, a), (.5, 3.3, a + .16), Q, .03) for a in (-.66, .5)]; g.box((.4, 3.28, -.72), (.95, 3.62, .72), Q2, .04)
        g.loft([[(.3 - .1 * t - .02, 3.02 - 2.3 * t ** 1.6 - (0 if t else .0), b), (.34 - .1 * t - .02, 3.02 - 2.3 * t ** 1.6, b)][::1] + [(.34 - .1 * t - .02, 3.02 - 2.3 * t ** 1.6 - .05, -b), (.3 - .1 * t - .02, 3.02 - 2.3 * t ** 1.6 - .05, -b)] for t, b in ((0, .48), (.3, .47), (.6, .45), (1, .43))], 'M_Water') if False else g.box((.2, .6, -.46), (.24, 3.0, .46), 'M_Water', 0)
        g.box((.03, 0, -1.3), (.12, .8, 1.3), Q, .02); [g.box((.12, 0, a), (.44, .8, a + .16), Q, .02) for a in (-1.3, 1.14)]; g.box((.12, .3, -1.14), (.44, .68, 1.14), 'M_Water', 0, 'b'); [g.box((.02, .62, a), (.15, .81, a + .2), CU, .006) for a in (-1.31, 1.11)]
    home(g); return g
def hall():
    """北側正堂：台基、木柱隔扇、微翹屋脊；門扇透暖光。"""
    g = G(); g.box((12, -.3, -13), (44, .75, -3.4), 'M_Concrete', .04); [g.box((24.2, -.3, -3.4 + i * .34), (31.8, .75 - (i + 1) * .19, -3.4 + (i + 1) * .34), Q, .02) for i in range(3)]; g.box((24, -.3, -2.4), (32, .0, -.5), 'M_Inlay', 0); xs = np.linspace(14, 42, 8); g.box((14, .75, -11.6), (42, 4.6, -6.2), 'M_Plank', 0, 'b')
    for x in xs: g.lathe((x, .75, -4.4), (0, 1, 0), [(0, .3), (.14, .3), (.2, .2), (3.6, .18)], W2, 18); g.box((x - .16, .75, -6.35), (x + .16, 4.5, -6.05), W, .02); g.box((x - .1, 3.7, -6.3), (x + .1, 3.95, -3.8), W, .015); g.box((x - .14, 3.6, -4.55), (x + .14, 3.78, -3.7), W2, .02)
    g.box((13.6, 3.9, -4.55), (42.4, 4.25, -4.25), W, .02); g.box((13.8, 3.35, -4.47), (42.2, 3.52, -4.33), W2, .012)
    for a, b in zip(xs[:-1], xs[1:]):
        n = 4; p = (b - a - .32) / n
        for i in range(n): x = a + .16 + i * p; g.box((x + .05, 1.7, -6.22), (x + p - .05, 3.35, -6.16), 'M_WinWarm' if 24 < x < 31 or i % 3 == 1 else 'M_Void', 0); [g.box((x + q - .025, .8, -6.2), (x + q + .025, 3.5, -6.1), W, .005) for q in (.03, p - .03)]; g.box((x + .05, .85, -6.19), (x + p - .05, 1.65, -6.12), W2, .01); [g.box((x + .05, y, -6.17), (x + p - .05, y + .03, -6.12), W, 0) for y in np.linspace(1.68, 3.35, 7)]; [g.box((x + q, 1.7, -6.17), (x + q + .025, 3.35, -6.126), W, 0) for q in np.linspace(.05, p - .08, 4)[1:-1]]
    roof(g, 12.2, 43.8, -14.2, -2.9, 4.25, 7.4, .5, 'x', .2, .42, seg=28, r=.1); [g.extrude([(-13.2, 4.3), (-3.9, 4.3), (-8.55, 7.1)], x, x + .1, 'M_Plaster', 'x') for x in (13.2, 42.7)]; g.box((26.3, 3.5, -4.22), (29.7, 4.35, -4.12), W2, .015); g.text('茶山引水閘', (28, 3.72, -4.118), .5, 'M_Cream', d=.012); [lantern(g, x, 3.05, -3.95) for x in (18, 22, 34, 38)]
    for s in (0, 1): x0 = 23.4 if not s else 32.; g.box((x0, 0, -1.1), (x0 + .6, 3., -.5), Q, .03); g.box((x0 - .05, 2.95, -1.15), (x0 + .65, 3.12, -.45), Q2, .02); g.lathe((x0 + .3, 3.1, -.8), (0, 1, 0), [(0, .22), (.1, .25), (.4, .22), (.5, .1), (.6, .02)], Q, 14)
    return g
def westgate():
    """西側出口門樓：全部在界外 x < -0.05。"""
    g = G(); [g.box((-1.1, 0, z - .2), (-.45, 3.9, z + .2), W, .02) or g.box((-1.13, 0, z - .23), (-.42, .4, z + .23), CU, .01) or g.box((-1.13, 3.0, z - .23), (-.42, 3.15, z + .23), CU, .008) for z in (41.8, 48.2)]; g.box((-1.05, 3.4, 40.9), (-.5, 3.75, 49.1), W2, .02); [g.box((-.98, 3.44, z - .06), (-.56, 3.7, z + .06), W, .01) for z in (40.75, 49.25)]; g.box((-.95, 3.95, 41.), (-.6, 4.15, 49.), W, .015)
    roof(g, -2.3, .0 - .06, 40.2, 49.8, 3.95, 4.75, .22, 'z', .1, .28, seg=20, r=.055); g.T = tr(-.44, 0, 45) @ rot('Y', 90); g.box((-1.1, 2.72, 0), (1.1, 3.36, .06), W2, .015); g.text('茶徑', (0, 2.86, .062), .36, 'M_Cream', d=.008); home(g)
    for z, s in ((42.05, -1), (47.95, 1)): g.box((-3.9, .06, z - .05), (-1.1, 3.2, z + .05), 'M_Plank', .01); [g.box((-3.91, y, z - .07), (-1.09, y + .12, z + .07), CU, .006) for y in (.5, 1.7, 2.8)]; g.ring((-3.5, 1.4, z - s * .07), (0, 0, 1), .09, .12, .02, 'P_Grip2', 18, .004); lantern(g, -.3, 2.45, z - s * .55)
    g.box((-16, -.3, 42), (-.5, .0, 48), 'M_Inlay', 0, 'b'); return g
CO, WA, HL, WG = st.put(court(), 'Court_Walls', 'Walls'), st.put(water(), 'Aqueducts', 'Walls'), st.put(hall(), 'Main_Hall', 'Exterior'), st.put(westgate(), 'Exit_WestGate', 'Walls')
# ---------- 竹林：疏、中、密三種叢，重複擺放 ----------
def spray(g, p, az, L, up):
    """一簇五葉：葉身相連成一片，受光一致；只有外緣露出葉尖。"""
    d = V((math.cos(az) * math.cos(up), math.sin(up), math.sin(az) * math.cos(up))); s = V((-math.sin(az), 0, math.cos(az))); f = lambda a, l: p + (d * math.cos(a) + s * math.sin(a)) * L * l + V((0, -.28 * L * l * l, 0)); P = [p]
    for i, (a, l) in enumerate(((-1.05, .72), (-.5, .95), (.02, 1.08), (.52, .92), (1.02, .7))): P += ([f(a - .27, .42)] if i else [f(a - .16, .3)]) + [f(a, l)]
    P.append(f(1.18, .3)); g.add(P, [(0, i, i + 1) for i in range(1, len(P) - 1)], 'M_Bamboo', False)
def clump(n, lv, R, H, seed, L):
    """一叢竹：竿粗細不一；葉子收成幾團，團與團之間留空，少畫細枝。"""
    g = G(); r = np.random.default_rng(seed)
    for i in range(n):
        a = i / n * 6.28 + r.random(); q = R * (.2 + .6 * r.random() ** .5); x, z = q * math.cos(a), q * math.sin(a); h = H * (1.02 - .38 * (i / max(1, n - 1)) + .04 * r.random()); b = a + r.normal() * .5; k = .05 + .07 * r.random(); P = lambda t: V((x + math.cos(b) * h * k * t ** 2.4, h * t * (1 - .06 * t * t), z + math.sin(b) * h * k * t ** 2.4)); T_ = np.linspace(0, 1, 6); f = (1.45, .7, 1.05)[i % 3]; g.sweep([P(t) for t in T_], [f * .058 * (1 - .8 * t) + .006 for t in T_], 'M_Bamboo', 5, False)
        for j, t in enumerate(((.46, .68, .93), (.6, .9), (.42, .56, .95))[i % 3]):   # 葉團：上小下大，同竿相疊、異竿留空
            p = P(t); az = b + j * 2.3 + r.normal() * .4; w = (1.7 - 1.05 * t) * (.85 + .4 * r.random()); e = p + V((math.cos(az) * w * .55, w * .12, math.sin(az) * w * .55)); g.sweep([p, e], [.016, .007], 'M_Bamboo', 3, False)
            for c in range(lv): v_ = (c + .5) / lv; q = c * 2.4 + az + r.normal() * .25; f = w * .3 * (1 - abs(2 * v_ - 1) * .6); spray(g, e + V((math.cos(q) * f, w * (.55 - .95 * v_), math.sin(q) * f)), q, L * (.8 + .4 * r.random()) * (.7 + .4 * w), D(4 - 52 * v_ + r.normal() * 7))
    return g
def bcol(o):
    me = o.data; r = np.random.default_rng(4); n = len(me.vertices); co = np.array([v.co[:] for v in me.vertices]); q = np.random.default_rng(2).random(4096)
    return vcolor(o, lambda p: lin('#33503c') + (lin('#86a35c') - lin('#33503c')) * (np.clip(p[:, 1:2] / 13, 0, 1) ** 1.1 * .5 + .2 + .12 * q[(np.floor(p[:, 0] * .8) * 31 + np.floor(p[:, 1] * .7) * 17 + np.floor(p[:, 2] * .8) * 7).astype(int) % 4096][:, None]))
CL = [bcol(st.put(clump(*a), f'Bamboo_{n}', 'Exterior', (0, 0, 0), angle=60)) for n, a in (('Sparse', (3, 4, 1.4, 12.5, 1, 1.2)), ('Mid', (4, 5, 1.6, 11., 2, 1.3)), ('Dense', (5, 5, 1.8, 9.5, 3, 1.35)))]
rg = np.random.default_rng(12); PLC = [(2, -4.6, 3), (2, -5.4, 8), (1, -4.2, 13), (2, -7.5, 16), (1, -4.4, 30), (0, -4.3, 35), (1, -7.2, 33), (2, -6., 52), (1, -3.6, 55.5), (0, -8.8, 40.), (2, -9, 5), (2, -9.6, 11), (1, -11, 20), (1, 1.5, -4), (2, 6.5, -5.4), (0, 9.6, -4.), (1, 3.5, -9), (0, 47.5, -4.2), (1, 53, -4.4), (0, 51, -8.2), (1, 60.4, 2), (0, 60.2, 8), (0, 61.4, 14), (1, 60.3, 20.5), (0, 60.6, 34), (1, 61, 39.5), (2, 60.6, 45), (2, 61.4, 51), (1, 65, 6), (1, 66, 36), (2, 65, 48), (1, 6, 57), (2, 14, 56.6), (1, 23, 57.4), (0, 31, 56.8), (1, 39, 57), (2, 47, 56.6), (2, 54, 57.5)]
for i, (k, x, z) in enumerate(PLC):
    s = .85 + .35 * rg.random()
    if i in (0, 13, 17): o = CL[{0: 2, 13: 1, 17: 0}[i]]
    else: st.inst(f'Bamboo_{i:02d}', CL[k], 'Exterior', (x, -.3, z), rg.random() * 360, (s, s, s)); continue
    o.location = conv((x, -.3, z))
# ---------- 遠景茶山：一層層退進灰藍 ----------
def hills():
    g = G(); g.quad([(-150, -.32, 150), (206, -.32, 150), (206, -.32, -190), (-150, -.32, -190)], 'M_Ground')
    def ridge(z0, base, amp, rows, rise, dz, ma, mb, seed, x0=-120, x1=176, n=70):
        """梯田狀茶壟：每一階一條圓壟，剖面沿等高線走。"""
        r = np.random.default_rng(seed); ph = r.random(5) * 6.28; X_ = np.linspace(x0, x1, n); f = lambda x: .5 + .5 * sum(a * math.sin(x * k + p) for a, k, p in zip((.45, .3, .17, .08), (.021, .043, .09, .19), ph)); H_ = np.array([base + amp * max(.05, f(x)) for x in X_]); prev = None
        for s in range(rows):
            t0, t1 = s / rows, (s + 1) / rows; Y0, Y1 = H_ * t0 ** .9, H_ * t1 ** .9; zz = z0 - dz * s; w_ = dz * .62; hh = (Y1 - Y0); V_ = []
            for i, x in enumerate(X_): wob = 1.2 * math.sin(x * .07 + s * .5 + ph[0]); V_ += [(x, Y0[i] - .4, zz + wob), (x, Y0[i] + hh[i] * .55, zz - w_ * .12 + wob), (x, Y0[i] + hh[i] * .95 + .25, zz - w_ * .5 + wob), (x, Y1[i], zz - w_ + wob), (x, Y1[i] - .1, zz - dz + wob - .5)]
            Fh = [(i * 5 + k, (i + 1) * 5 + k, (i + 1) * 5 + k + 1, i * 5 + k + 1) for i in range(n - 1) for k in range(3)]; g.add([V(p) for p in V_], Fh, ma, False); g.add([V(p) for p in V_], [(i * 5 + 3, (i + 1) * 5 + 3, (i + 1) * 5 + 4, i * 5 + 4) for i in range(n - 1)], mb, False)
    ridge(-24, 3, 9, 9, 1, 2.6, 'M_TeaA', 'M_TeaA2', 5); ridge(-52, 9, 13, 9, 1, 3.4, 'M_TeaB', 'M_TeaB2', 9); ridge(-86, 16, 18, 8, 1, 4.4, 'M_TeaC', 'M_TeaC2', 14)
    for z, b, a, m, sd in ((-128, 26, 26, 'M_HillD', 3), (-165, 36, 34, 'M_HillE', 7)):
        r = fbm(4, 256, 3, 5, sd)[1]; X_ = np.linspace(-360, 416, 110); Y_ = b + a * (np.interp(np.linspace(0, 255, 110), np.arange(256), r) * 1.6 - .5); g.add([V(p) for x, y in zip(X_, Y_) for p in ((x, -1, z), (x, max(y, 6), z - 8))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(109)], m, False)
    for s in (-1, 1):   # 兩翼近坡，把引水渠接上茶山
        for k in range(5): x0 = 28 + s * (50 + k * 5.5); y0, y1 = k * 1.7 - .4, (k + 1) * 1.7; zs = np.linspace(-34, 100, 40); wob = lambda z: 1.6 * math.sin(z * .08 + k); q = [V((x0 + s * a + s * wob(z), b, z)) for z in zs for a, b in ((0, y0), (.6, y0 + 1.5), (2.2, y1 + .35), (3.6, y1), (6, y1 - .1))]; f = [(i * 5 + c, (i + 1) * 5 + c, (i + 1) * 5 + c + 1, i * 5 + c + 1) if s > 0 else (i * 5 + c, i * 5 + c + 1, (i + 1) * 5 + c + 1, (i + 1) * 5 + c) for i in range(39) for c in range(4)]; g.add(q, [p for j, p in enumerate(f) if j % 4 < 3], 'M_TeaA', False); g.add(q, [p for j, p in enumerate(f) if j % 4 == 3], 'M_TeaA2', False)
    return g
st.put(hills(), 'Tea_Hills', 'Exterior', angle=50)
st.atlas('Pier', [PL, PR_, SL, SR], big=2); st.atlas('Works', [WL, G1, G2, T1]); st.atlas('Hall', [HL, WA, WG, CO])
st.spec['blocks'] = [dict(node=n, rect=r, h=3.2) for n, r in zip(('Pier_L', 'Pier_R', 'Gatehouse_W', 'Gatehouse_E'), w)] + [dict(node='Low_Trough_W', rect=F['low'][0], h=.95), dict(node='Low_Trough_E', rect=F['low'][1], h=.95)]
st.spec['pivots'] = [dict(node='Pivot_Wheel_L', axis=[0, 0, 1], at=[9, 1.5, 25.72]), dict(node='Pivot_Wheel_R', axis=[0, 0, 1], at=[47, 1.5, 29.72])]
st.life(['tea', 'store', 'plants', 'wash', 'work', 'rest', 'notice', 'pipe', 'ride'], 7, 14, keep=[(28, 0)]); st.export('bamboo.glb', [st.root]); st.finish()
