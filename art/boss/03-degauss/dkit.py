"""03 轉播塔：帶櫃、消磁櫃、雙叉天線、室內牆、山丘。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
F = {"id": "degauss", "name": "轉播塔・消磁檔案廳", "size": [46, 42], "cut": 3, "p": [23, 35], "out": [38, 35], "obj": [[8, 10], [39, 23]], "e": [[22, 7]], "wall": [[10, 15, 5, 5], [31, 22, 5, 5]], "low": [[8, 27, 6, 2], [30, 11, 6, 2]], "air": [[23, 18], [28, 28]]}
SIZE = dict(Room=(46, 42), D=(16, 18), C=(32, 78), B=(36, 88), B2=(36, 88), A=(30, 92)); OFF = offsets(SIZE, 23)
# 煤灰藍、灰白搪瓷、暗棗吸音布、掌心大小的橘
COAL, CDK, CLT = 'Paint#50606f', 'Paint#38454f', 'Paint#6a7a87'; ENA, ENB, END = 'Gloss#d2d5d1', 'Gloss#b4bcbc', 'Gloss#98a3a6'; MAR, MRD = 'Cloth#6a434a', 'Cloth#573840'; ORG = 'Paint#d0813c'; PERF = 'Paint#c4c3b8'; FLR, FLL, FLD, FJ = 'Deck#868f93', 'Deck#a0a6a5', 'Deck#6f7a80', 'Metal#5b676d'; WARM = 'LampWarm#ffd9a0'; COOL = 'Lamp#dfeaf0'; WHT = 'Paint#d5d8d6'
FORK = 23., -8.
def d_perf(d, w, h, im):
    """分組孔：每組 4×3 孔，組與組之間留白，遠看合成單色。"""
    k = w / 24
    for gx in range(4):
        for gy in range(int(h / (k * 6))):
            for i in range(4):
                for j in range(3): x, y = (gx * 6 + 1.6 + i) * k, (gy * 6 + 1.8 + j) * k; d.ellipse((x - k * .3, y - k * .3, x + k * .3, y + k * .3), fill=(84, 92, 96, 150))
def d_gauge(d, w, h, im):
    d.ellipse((2, 2, w - 3, h - 3), fill='#e2dfd2', outline='#3a464e', width=int(w * .07)); c = w / 2
    for i in range(9): a = math.radians(210 - i * 30); d.line((c + math.cos(a) * w * .3, c - math.sin(a) * w * .3, c + math.cos(a) * w * .39, c - math.sin(a) * w * .39), fill='#3a464e', width=int(w * .025))
    d.line((c, c, c + w * .24, c - w * .2), fill='#a4503c', width=int(w * .04)); d.ellipse((c - w * .05, c - w * .05, c + w * .05, c + w * .05), fill='#3a464e')
def d_meter(d, w, h, im):
    d.rounded_rectangle((2, 2, w - 3, h - 3), 10, fill='#33414b')
    for i in range(3): x = w * (.05 + i * .32); d.rounded_rectangle((x, h * .14, x + w * .27, h * .6), 6, fill='#d9d6c6'); d.arc((x + w * .03, h * .24, x + w * .24, h * .9), 200, 340, fill='#3a464e', width=4); d.line((x + w * .135, h * .56, x + w * (.09 + .04 * i), h * .27), fill='#a4503c', width=4)
    for i in range(8): x = w * (.1 + i * .115); d.ellipse((x - h * .06, h * .74, x + h * .06, h * .86), fill=('#8b979c', '#c9c3b0')[i % 3 == 0])
def setup(T, extra=(), leaf=True):
    I = BASE + [('perf', 256, 256, d_perf), ('gauge', 110, 110, d_gauge), ('meter', 300, 120, d_meter), ('hall', 420, 70, d_text('消磁檔案廳', '#e3e0d4', bold=3, pad=.06)), ('listen', 230, 60, d_text('監聽室 B', '#e3e0d4', bold=2, pad=.08)), ('store', 260, 60, d_text('雙層帶庫', '#e3e0d4', bold=2, pad=.08)), ('sort', 260, 60, d_text('分揀所 →', '#e3e0d4', bold=2, pad=.08)), ('mast', 300, 60, d_text('拉線坡 徒步上行', '#e3e0d4', bold=2, pad=.08)), ('watch', 250, 100, d_text('進櫃前取下手錶', '#4a3a2c', '#d8c08a', .12, 1, .1)), ('lab1', 90, 60, d_text('丙 三', '#3a464e', '#d9d6c6', .1, 1)), ('lab2', 90, 60, d_text('待 銷', '#8a4a3a', '#d9d6c6', .1, 1)), ('m1', 110, 110, d_text('一', '#ffffff', bold=3, pad=.05, wr=.15)), ('m2', 110, 110, d_text('二', '#ffffff', bold=3, pad=.05, wr=.15)), ('note', 130, 150, d_text('夜班\n老趙 小滿\n最後一卷\n別消', '#3f4c55', '#dcd8c8', .1, 0, .06)), ('out', 200, 60, d_text('緊急出口', '#3a3426', bold=2, pad=.08)), ('fix', 230, 60, d_text('天線維修臺', '#e3e0d4', bold=2, pad=.08)), ('torn', 120, 80, d_text(' ', '#ffffff', '#ded9c8', .1, 1, .55))]
    library(T, ['Paint', 'Conc', 'Deck', 'Metal', 'Cloth', 'Gloss', 'Rubber', 'Net', 'LeafD'] + list(extra), decal_atlas(T, I), sky('#5b7690', '#dcd6cb', '#ece6da', seed=33, cover=.72, low='#8797a4'))
# ---------- 帶櫃 ----------
BOX = ['Paint#8b959a', 'Paint#6e7c86', 'Paint#a5a59a', 'Paint#5d6a75', 'Paint#4a5661', 'Paint#73555a', 'Paint#b8b6aa']; SH = (.16, .76, 1.36, 1.96, 2.56)
def tape(g, L, i=0, H=3.2, dep=.85, closed=None):
    """帶櫃模組：前緣 z=0、往 −z 進深。內容物另由 fill() 做，隱藏即為空櫃。"""
    c = (ENB, ENB, COAL, ENB, END)[i % 5]; a, b = -L / 2 + .005, L / 2 - .005; g.box((a, 0, -dep), (b, .12, -.03), INKD, .01); g.box((a, .1, -dep), (b, H - .08, -dep + .05), 'Paint#5c6973', 0); [g.box((x - .035, .1, -dep + .01), (x + .035, H - .05, 0), c, .012) for x in (a + .046, 0, b - .046)]; g.box((a, H - .12, -dep - .004), (b, H, .02), shade(c, .92), .015)
    for y in SH: g.box((a + .05, y - .04, -dep + .04), (b - .05, y, -.012), shade(c, .9), .006)
    shut = i % 6 == 4 if closed is None else closed
    if shut:
        for s in (-1, 1): g.box((s * .04, .14, -.06), (s * (L / 2 - .05), H - .14, -.0), COAL, .02); g.box((s * .16, 1.3, 0), (s * .2, 1.75, .045), ENA, .01); g.decal('lab1', (s * L * .27, 2.1, 0), .3, .2); [g.box((s * (L * .27 - .2), .4 + k * .1, 0), (s * (L * .27 + .2), .43 + k * .1, .012), CDK, 0) for k in range(4)]
    else: [g.box((x - .2, y - .038, -.012), (x + .2, y - .002, .003), 'Paint#c9c6b8', 0) for y in SH[1:4] for x in (-L / 4, L / 4)]
def fill(g, L, i=0, H=3.2, dep=.85, dens=.82, closed=None, seed=0):
    if i % 6 == 4 if closed is None else closed: return
    r = np.random.default_rng(i * 7 + 1 + seed)
    for y in SH:
        for x0, x1 in ((-L / 2 + .09, -.05), (.05, L / 2 - .09)):
            x = x0
            while x < x1 - .1:
                w = min(x1 - x, .16 + .34 * r.random()); h = min(H - .15 - y, (.34, .4, .46, .4)[int(r.random() * 3.99)])
                if r.random() < dens: g.box((x + .006, y, -dep + .12), (x + w - .006, y + h, -.06 - .1 * r.random()), BOX[int(r.random() * 6.99)], 0, 'bn')
                elif r.random() < .22: g.box((x + .02, y, -.3), (x + .14, y + .09, -.1), ORG, .008)
                x += w
def reel(g, at, ax, r=.6, t=.1, m='Paint#6b5a52', hub=ENB):
    g.lathe(at, ax, [(0, r), (.012, r), (.012, r * .96), (t - .012, r * .96), (t - .012, r), (t, r)], [ENB, ENB, m, ENB, ENB], 20); g.lathe(at, ax, [(t, r * .34), (t + .02, r * .34), (t + .02, r * .12)], hub, 12, (False, True))
    a = V(ax).normalized(); u = a.orthogonal().normalized(); w = a.cross(u)   # 帶盤三個鏤孔，露出裡面的帶色
    for k in range(3): c = V(at) + (u * math.cos(k * 2.094 + .5) + w * math.sin(k * 2.094 + .5)) * r * .64; g.lathe(c, ax, [(t - .004, r * .2), (t + .003, r * .2)], shade(m, .62), 10, (False, True))
def degausser(g, r, num='m1'):
    """半抽出的消磁櫃 5×5×3.2：後半是櫃體，前半是抽出的帶架，四面都有操作理由。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); H = 3.2; g.box((0, 0, 0), (w, .16, d), INKD, .03); g.box((.06, .15, .06), (w - .06, 3.02, 2.9), COAL, .05); g.box((0, 2.98, 0), (w, H, d), ENB, .05); g.box((.0, .15, d - .42), (w, 3.0, d - .02), ENA, .05); g.box((.3, .15, 2.85), (w - .3, 3.0, d - .35), CDK, 0, 'bt')
    for s, xx, f in ((1, w, 'e'), (-1, 0, 'w')):   # 側面：抽出段露出整排大帶盤，後半是線圈與儀表
        q = lambda k: xx - s * k; [g.box((q(.02), y, 2.88), (q(.3), y + .06, d - .4), ALUM, .01) for y in (.24, 1.12, 2.0, 2.86)]
        for j in range(3):
            for k in range(3): reel(g, (q(.3 - .13 * (k % 2)), .72 + j * .88, 3.2 + k * .5), (s, 0, 0), .39, .1, ('Paint#6b5a52', 'Paint#58646d', 'Paint#73555a')[(j + k) % 3]) if (j * 3 + k) % 5 != 3 else None
        g.ring((q(.15), 1.72, 1.5), (s, 0, 0), .72, 1.02, .135, 'Paint#8c6d57', 28); g.ring((q(.15), 1.72, 1.5), (s, 0, 0), 1.0, 1.12, .11, ENB, 28); g.lathe((q(.07), 1.72, 1.5), (s, 0, 0), [(0, .7), (.03, .7)], CDK, 24, (False, True)); g.decal(num, (q(.035), 1.72, 1.5), .8, .8, 'Decal#d2d5d1', f); [g.beam((q(.12), 1.72 + 1.0 * math.sin(a), 1.5 + 1.0 * math.cos(a)), (q(.12), 1.72 + 1.22 * math.sin(a), 1.5 + 1.22 * math.cos(a)), .1, .16, IRON) for a in (.785, 2.356, 3.927, 5.498)]; g.pipe([(q(.05), .3, .4), (q(.05), 2.6, .4), (q(.05), 2.6, .2)], .045, YELO, 8)
    g.box((.9, .95, d - .04), (w - .9, 1.08, d - .012), INKD, 0); g.box((.7, 1.22, d - .04), (w - .7, 1.34, d - .0), ALLT, 0); [g.box((a - .06, .98, d - .1), (a + .06, 1.4, d), IRON, .015) for a in (1.0, w - 1.0)]; g.decal('gauge', (1.0, 2.35, d - .02), .62, .62); g.decal('watch', (3.3, 2.4, d - .02), 1.5, .6); g.decal('chip', (2.5, 1.2, d - .02), 1.5, .42, 'Decal#ffffff'); g.box((.5, .3, d - .04), (w - .5, .7, d - .0), COAL, 0)
    for k in range(2): a = .3 + k * 2.25; g.box((a, .3, .02), (a + 2.1, 2.8, .1), CLT, .02); [g.box((a + .3, .6 + j * .16, .0), (a + 1.8, .66 + j * .16, .03), CDK, 0) for j in range(6)]; g.box((a + 1.8, 1.7, .0), (a + 1.86, 2.2, .03), ENA, 0); g.decal('lab1', (a + .6, 2.3, .02), .5, .33, 'Decal#ffffff', 'n')
    g.pop()
def reelcart(g, r):
    """金屬帶盤車 6×2×0.95：平放三大盤，車輪收在輪廓內。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); [g.cyl((a, .13, b - .06), (a, .13, b + .06), .13, RUBB, 12) for a in (.4, 3, 5.6) for b in (.25, d - .25)]; g.box((.02, .2, .02), (w - .02, .38, d - .02), COAL, .03); g.box((.12, .37, .12), (w - .12, .66, d - .12), CDK, .0); [g.box((a, .36, b), (a + .1, .72, b + .1), ENB, .01) for a in (.005, 1.96, 3.94, w - .105) for b in (.005, d - .105)]; g.box((0, .66, 0), (w, .76, d), ENB, .025)
    for k in range(3): reel(g, (1.02 + k * 1.98, .76, d / 2), (0, 1, 0), .88, .17, ('Paint#6b5a52', 'Paint#58646d', 'Paint#73555a')[k])
    for s, zz, f in ((1, d, 's'), (-1, 0, 'n')): [reel(g, (.75 + k * .9, .52, zz - s * .13), (0, 0, s), .13, .05, 'Paint#6b5a52') for k in range(6)]; g.box((.1, .24, zz - s * .02), (w - .1, .34, zz + 0), ALLT, 0)
    g.pop()
# ---------- 室內牆 ----------
def iwall(g, L, i=0, H=5.6, low=ENB, mid=MAR, up=COAL, quilt=True):
    """室內牆：下段搪瓷、中段吸音布、上段煤灰藍，壁柱收邊。內側面約 z=0。"""
    g.box((-L / 2, 0, -.4), (L / 2, .16, .0), INKD, .01); g.box((-L / 2, .15, -.4), (L / 2, 1.06, -.05), low, .015); g.box((-L / 2, 1.05, -.4), (L / 2, 1.13, .0), ENA if low == ENB else ENB, .012); m = L / 2
    [g.box((a + .03, 1.16, -.35), (a + m - .03, 3.36, -.07), mid if (i + k) % 5 else shade(mid, .88), .05) for k, a in enumerate((-m, 0))] if quilt else g.box((-m, 1.13, -.4), (m, 3.38, -.08), mid, .0); quilt and g.box((-m, 1.1, -.4), (m, 3.4, -.32), INKD, 0); g.box((-m, 3.38, -.4), (m, 3.5, -.01), ENB, .012); g.box((-m, 3.49, -.4), (m, H, -.12), up, .0); g.box((-m - .12, 0, -.38), (-m + .12, H + .012 + .004 * (i % 3), .05), CDK, .02)
    if i % 3 == 1: g.box((-.8, H - 1.0, -.13), (.8, H - .72, .1), CDK, .02); g.box((-.72, H - 1.015, -.08), (.72, H - .98, .06), COOL, 0)
    if i % 4 == 2 and H > 5: g.decal('streak', (0, H - .9, -.12), L * .8, 1.6)
def ceiling(g, x0, z0, x1, z1, H, beams=4., slit=(), m=COAL, bm=CDK, t=.3):
    """屋頂板＋梁；slit [(x0, z0, x1, z1)] 天窗開口，單層不重疊。"""
    xs = sorted({x0, x1, *[a for s in slit for a in (s[0], s[2])]}); zs = sorted({z0, z1, *[a for s in slit for a in (s[1], s[3])]}); ins = lambda x, z: any(s[0] < x < s[2] and s[1] < z < s[3] for s in slit)
    for y, n in ((H, 1), (H + t, 0)): g.sheet((x0, y, z0), (1, 0, 0), (0, 0, 1) if n else (0, 0, 1), [x - x0 for x in xs], [z - z0 for z in zs], lambda u, v: ins(u + x0, v + z0), m if n else 'Conc#8c9696') if n else g.sheet((x0, y, z1), (1, 0, 0), (0, 0, -1), [x - x0 for x in xs], [z1 - z for z in zs[::-1]], lambda u, v: ins(u + x0, z1 - v), 'Conc#8c9696')
    for s in slit:
        a, b, c, d = s; [g.box((p, H - .02, q), (p2, H + t + .25, q2), ENB, .015) for p, q, p2, q2 in ((a - .14, b, a, d), (c, b, c + .14, d), (a - .14, b - .14, c + .14, b), (a - .14, d, c + .14, d + .14))]; n = max(1, round((d - b) / 3)); [g.box((a, H + t, b + (d - b) * k / n - .04), (c, H + t + .12, b + (d - b) * k / n + .04), CLT, .01) for k in range(1, n)]; g.box(((a + c) / 2 - .04, H + t + .01, b), ((a + c) / 2 + .04, H + t + .11, d), CLT, .01)
    n = max(1, round((z1 - z0) / beams))
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n; xx = [x0] + sorted(a for s in slit if s[1] < z < s[3] for a in (s[0] - .14, s[2] + .14)) + [x1]; [g.box((a, H - .4, z - .14), (b, H + .02, z + .14), bm, .02, 'we') for a, b in zip(xx[::2], xx[1::2])]
def shell(g, x0, z0, x1, z1, H, y=-1.5, m='Conc#97a1a4', skip='', step=9.):
    """建築外皮：四面牆，外掛桁架柱。"""
    t = .35
    for k, (a, b, c, d) in dict(w=(x0 - t, z0, x0, z1), e=(x1, z0, x1 + t, z1), n=(x0 - t, z0 - t, x1 + t, z0), s=(x0 - t, z1, x1 + t, z1 + t)).items():
        if k not in skip: g.box((a, y, b), (c, H + .7, d), m, .03)
    for s, x in ((-1, x0 - t - .55), (1, x1 + t + .55)):
        if ('w' if s < 0 else 'e') in skip: continue
        for z in np.arange(z0 + step / 2, z1, step): [g.box((x + a - .07, y, z + b - .07), (x + a + .07, H + .3, z + b + .07), ALDK, 0) for a in (-.4, .4) for b in (-.4, .4)]; [g.beam((x - s * .4 * (-1) ** k, yy, z), (x + s * .4 * (-1) ** k, yy + 1.8, z), .07, .07, ALDK) for k, yy in enumerate(np.arange(y + .3, H - 1.6, 1.8))]
# ---------- 地標：劈開屋頂的雙叉天線 ----------
def fork(p, o, lod=0):
    """單座桁架塔在屋頂高度分成兩叉；叉尖帶橫向振子。所有路段同一組世界座標。"""
    g = G(); g.push(tr(FORK[0] - o[0], 0, FORK[1] - o[1])); m, k = 'Paint#84929a', 'Paint#6f7e87'; n = 5 if lod else 9; truss(g, (0, -2, 0), (0, 15.5, 0), (8., 6.4), k, 4 if lod else 6, .34)
    for s in (-1, 1):
        P = [(s * 2.0, 15, 0), (s * 2.5, 38, 0), (s * 10, 50, 0), (s * 10.4, 88, 0)]; [truss(g, a, b, w, m, q, .36 if lod else .22) for a, b, w, q in zip(P, P[1:], ((1.7, 1.7), (1.7, 2.8), (2.8, 1.5)), (6 if lod else 11, 3, 5 if lod else 9))]
        [g.beam(a, b, c, c, k, 0, (0, 0, 1)) for a, b, c in zip(P, P[1:], (.5, 1.0, 1.0))]
        for y, l in ((57, 6.4), (66, 5.4), (75, 4.4), (84, 3.4)): [g.beam((s * 10.2, y, -l), (s * 10.2, y, l), .4, .4, WHT), g.beam((s * 10.2 - l * .6, y + .8, 0), (s * 10.2 + l * .6, y + .8, 0), .4, .4, WHT)]; g.box((s * 10.2 - 1.3, y - 3, -1.3), (s * 10.2 + 1.3, y - 1.8, 1.3), 'Paint#7a4c50', 0)
        g.lathe((s * 10.4, 88, 0), (0, 1, 0), [(0, .6), (4, .4), (11, .08)], WHT, 8); g.lathe((s * 2.4, 27.5 + s * 2.5, 1.0), (0, -.05, 1), [(0, .3), (.4, 1.1), (.8, 1.5)], WHT, 16, (True, False)); g.lathe((s * 2.4, 27.5 + s * 2.5, 1.0), (0, -.05, 1), [(.43, 1.0), (.78, 1.4)], 'Paint#9aa5aa', 16, (True, False))
    g.box((-3.6, 14.2, -3.6), (3.6, 15.4, 3.6), k, .1); [g.beam((-2.4, y, 0), (2.4, y, 0), .3, .5, k, .02) for y in (24, 33, 41)]
    g.pop(); p.put(g, 'Landmark_Fork', shared(p), grad=(0, 60, .84, 1.06))
def scenery(p, o, lod=1, **_):
    """塔所在的山坡、遠山與小草。整組放在 SharedWorld，各段內容相同。"""
    SW = shared(p); fork(p, o, lod); R = [(OFF[k][0], OFF[k][1], OFF[k][0] + SIZE[k][0], OFF[k][1] + SIZE[k][1]) for k in SIZE if k != 'B2'] + [(-3, -3, 54, 43)]; r = np.random.default_rng(5); g = G(); g.push(tr(-o[0], 0, -o[1]))
    def dist(X, Z): return np.minimum.reduce([np.hypot(np.maximum(np.maximum(a - X, X - c), 0), np.maximum(np.maximum(b - Z, Z - d), 0)) for a, b, c, d in R])
    def h(X, Z): d = np.maximum(dist(X, Z) - 4, 0); return -.12 - 2.1 * np.exp(-((X - 56) ** 2 + (Z - 38) ** 2) / 130) - .03 * d - .0009 * d * d + smooth(8, 50, d) * (1.4 * np.sin(X * .05 + 1) + 1.1 * np.sin(Z * .043 + X * .02))
    b = OFF['B']; ground(g, rect(-150, -150, 196, 470), 'LeafD#7b8468', [(rect(a - 5, b_ - 5, c + 5, d + 5), 'Conc#8f9793') for a, b_, c, d in R], h, step=11, holes=[rect(b[0], b[1], b[0] + 36, b[1] + 88)]); g.tint = []
    for k in range(120):
        X, Z = -60 + 170 * r.random(), -60 + 440 * r.random(); d = float(dist(np.array([X]), np.array([Z]))[0])
        if 6 < d < 70: tuft(g, X, one(h, X, Z) - .05, Z, 2.2 + 1.5 * r.random(), k, ('LeafD#8a8f6c', 'LeafD#6f7a60', 'LeafD#9a9474')[k % 3], 6)
    g.pop(); p.put(g, 'HillGround', SW); g = G(); hills(g, 23 - o[0], 160 - o[1], 330, 44, ['LeafD#6c7a74', 'LeafD#7a8781', 'LeafD#88948f'], -40, 56, 7); p.put(g, 'FarHills', SW); skydome(p, (23 - o[0], 0, 160 - o[1]), SW, R=470)
