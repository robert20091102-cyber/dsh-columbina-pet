"""02 斷郵高架的零件：郵車、雙拱、隔音牆、護網、升降櫃、城市。世界座標以首領房西北角為原點，各路段用 OFF 換算。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from kit import *
OFF = dict(Room=(0, 0), D=(17, 44), C=(6, 62), B=(8, 134), B2=(8, 134), A=(12, 230)); SIZE = dict(Room=(50, 44), D=(16, 18), C=(38, 72), B=(34, 96), B2=(34, 96), A=(26, 86))
# 配色：月白天空、濕灰鋁板、靛青玻璃、米色郵袋布；工業區通用的深青灰、舊白、修補黃
ALU, ALD, ALL = 'Metal#a6b3b8', 'Metal#76858c', 'Metal#c2ccce'; IND, IDK, IGL = 'Paint#3d5370', 'Paint#2a3a50', 'Mirror#54708c'; CRM, OLD, TEA, TDK, YEL = 'Paint#d9d4c3', 'Paint#d6d2c1', 'Paint#38565b', 'Paint#294247', 'Paint#c1964b'; BAG, BGD = 'Cloth#cdbe9c', 'Cloth#ab9b78'; CON, COD, COL = 'Conc#a3a8a5', 'Conc#7c8483', 'Conc#c2c5bf'; INK, RUB, IRN = 'Paint#2c363b', 'Rubber#2b3235', 'Metal#56646a'; SKYG = 'Mirror#a9bfca'
MATS = ['Paint', 'Conc', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'City', 'Net', 'Gloss', 'LeafD']
def setup(T, extra=()):
    I = [('gate', 512, 84, d_text('風廊轉運庭', '#e9e4d2', bold=3, pad=.06)), ('to', 340, 60, d_text('往 折返線 ↗ 北渠', '#e9e4d2', pad=.08)), ('stop', 150, 150, d_text('停', '#ffffff', bold=5, pad=.05, wr=.5)), ('post', 110, 110, d_text('郵', '#ffffff', bold=4, pad=.06, wr=.2)), ('mail', 230, 62, d_text('外環郵務', '#ffffff', bold=2, pad=.08, wr=.2)), ('n07', 96, 60, d_text('07', '#ffffff', bold=3, pad=.06)), ('n12', 96, 60, d_text('12', '#ffffff', bold=3, pad=.06)), ('n03', 96, 60, d_text('03', '#ffffff', bold=3, pad=.06)),
         ('hazard', 384, 48, d_hazard()), ('arrow', 70, 170, d_arrow()), ('tire', 128, 384, d_tire()), ('streak', 256, 170, d_streak()), ('chip', 120, 120, d_chip()), ('chip2', 120, 120, d_chip('#8f9a9b', 6, .3)), ('duty', 190, 130, d_text('值班\n阿岑 · 老柯\n鑰匙在三號櫃', '#33434a', '#dcd6c2', .12, 0, .1)), ('late', 250, 90, d_text('斷橋以北 改走水路', '#3a3426', '#d5b25f', .1, 1, .15)), ('seal', 230, 40, d_text('封 · 外環郵務 · 封', '#8a5a4a', '#e2dcc8', .12, 1, .15)), ('w', 200, 60, d_text('限重 8 噸', '#ffffff', bold=2, pad=.06, wr=.2)), ('toll', 260, 74, d_text('收費口 2', '#e9e4d2', bold=2, pad=.08)), ('shut', 200, 74, d_text('暫停', '#d8b26a', bold=2, pad=.08)), ('lift', 230, 60, d_text('郵袋升降 A', '#e9e4d2', bold=2, pad=.08)), ('slow', 96, 230, d_text('慢\n行', '#ffffff', bold=5, pad=.04, wr=.45)), ('map', 190, 130, d_map()), ('bill', 100, 130, d_text('代收\n信件\n藥品', '#7a4636', '#e6dcc0', .14, 1, .08)), ('sg1', 60, 230, d_text('永\n豐\n五\n金', '#f0ead8', bold=2, pad=.05)), ('sg2', 64, 64, d_text('茶', '#f0ead8', bold=2, pad=.04)), ('sg3', 60, 120, d_text('修\n理', '#f0ead8', bold=2, pad=.05)), ('tally', 150, 90, d_text('正正正一', '#4a5a60', bold=1, pad=.1)), ('depot', 330, 56, d_text('北段車庫 進出減速', '#e9e4d2', bold=2, pad=.06)), ('route', 210, 60, d_text('17 逆向匝道', '#e9e4d2', bold=2, pad=.08)), ('insp', 210, 60, d_text('橋腹檢修道', '#e9e4d2', bold=2, pad=.08))]
    library(T, MATS + list(extra), decal_atlas(T, I), sky('#8fb2c8', '#e6ece9', '#f8f8f2', seed=21, cover=.7, low='#a9c0cd'))
def d_map():
    """手繪郵路圖。"""
    def f(d, w, h, im):
        d.rounded_rectangle((2, 2, w - 3, h - 3), 8, fill='#e4dfca'); P = [(.08, .75), (.28, .75), (.42, .5), (.62, .5), (.75, .28), (.92, .28)]; d.line([(x * w, y * h) for x, y in P], fill='#3d5370', width=9, joint='curve'); d.line([(.42 * w, .5 * h), (.5 * w, .85 * h), (.8 * w, .85 * h)], fill='#c1964b', width=7); [d.ellipse((x * w - 11, y * h - 11, x * w + 11, y * h + 11), fill='#e4dfca', outline='#38565b', width=5) for x, y in P + [(.8, .85)]]; d.line([(.66 * w, .4 * h), (.72 * w, .52 * h)], fill='#a4503c', width=8); d.line([(.72 * w, .4 * h), (.66 * w, .52 * h)], fill='#a4503c', width=8); d.text((w * .08, h * .1), '外環郵路', font=font(int(h * .15)), fill='#38464c')
    return f
# ---------- 車 ----------
def rr(L, W, r, k=4, dx=0): return [(dx + a * (L / 2 - r) + r * math.cos(math.radians(q + 90 * i / k)), b * (W / 2 - r) + r * math.sin(math.radians(q + 90 * i / k))) for a, b, q in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(k + 1)]
def wheel(g, x, z, sd, r=.5, w=.32):
    """sd：+1 朝 +z、−1 朝 −z。"""
    g.cyl((x, r, z - sd * w), (x, r, z), r, RUB, 18, .05); g.lathe((x, r, z - sd * .02), (0, 0, sd), [(.021, r * .62), (.05, r * .6), (.05, r * .5), (.028, r * .3), (.075, r * .2), (.075, .001)], [ALU, ALU, IRN, IRN, ALL], 14, (False, False))
def mailcar(g, L=13., W=2.9, H=3.2, low=IND, up=CRM, glass=IGL, num='n07', doors=(-.18, .3), wheels=True, broken=(), tag=True, sides=(1, -1), dirt=True):
    """廂型電軌郵車，實心、長度沿 x。側窗用 Mirror 材質，只映天光；材質可替換成真正的倒影。"""
    bay = 1.42; n = int((L - 2.2) // bay); X0 = -n * bay / 2; g.extrude(rr(L, W, .55), .3, 1.12, low, 'y', .03); g.extrude(rr(L - .12, W - .12, .5), .16, .32, INK, 'y'); g.extrude(rr(L + .03, W + .03, .56), 1.04, 1.13, YEL, 'y', .01)
    g.extrude(rr(L - .12, W - .12, .5), 1.1, 2.36, glass, 'y', caps=(False, False)); g.extrude(rr(L, W, .55), 2.34, 2.62, up, 'y', .02); P = lambda k, y: [(x, y, z) for x, z in rr(L - k * 2, W - k * 2, max(.12, .55 - k * .5))]; hi = shade(up, 1.05); g.loft([P(0, 2.61), P(.04, 2.72), P(.16, 2.84), P(.38, 2.92), P(.7, 2.95)], up, (False, True))
    for sd in sides:
        z = sd * (W / 2); f = 's' if sd > 0 else 'n'
        for i in range(n + 1): x = X0 + i * bay; g.box((x - .06, 1.1, z - sd * .1), (x + .06, 2.36, z - sd * .004), up, .012)
        for i in range(n):   # 窗：上緣橫桿與一道斜的淡色反光
            x = X0 + (i + .5) * bay; zz = z - sd * .055
            if i in broken: g.box((x - bay / 2 + .06, 1.13, zz - sd * .01), (x + bay / 2 - .06, 2.34, zz + sd * .012), 'Paint#39464e', 0); g.beam((x - .5, 1.5, zz + sd * .03), (x + .5, 1.9, zz + sd * .03), .03, .16, YEL, .01, (0, 1, 0)); continue
            g.box((x - bay / 2 + .06, 2.02, zz - sd * .03), (x + bay / 2 - .06, 2.05, zz + sd * .02), up, 0); g.quad([(x - .42 * sd, 1.14, zz + sd * .003), (x - .22 * sd, 1.14, zz + sd * .003), (x + .16 * sd, 2.0, zz + sd * .003), (x - .04 * sd, 2.0, zz + sd * .003)], shade(glass, 1.28))
        for q in doors:
            x = X0 + round((q + .5) * n) * bay + bay / 2; g.box((x - .68, .34, z - sd * .05), (x + .68, 2.4, z + sd * .012), INK, 0)
            for s in (-1, 1): g.box((x + s * .02, .38, z - sd * .02), (x + s * .64, 2.36, z + sd * .035), low, .02); g.box((x + s * .12, 1.0, z), (x + s * .54, 2.2, z + sd * .042), glass, .0); g.box((x + s * .06, 1.05, z + sd * .03), (x + s * .1, 1.5, z + sd * .075), YEL, .01)
            g.decal('chip', (x + .3, .72, z + sd * .036), .5, .45, 'Decal#ffffff', f)
        if wheels:
            for x in (-L * .34, L * .34): g.cyl((x, .5, z - sd * .37), (x, .5, z + sd * .006), .66, INK, 20); wheel(g, x, z + sd * .02, sd)
        g.box((-L / 2 + .7, .56, z - .01 * sd), (L / 2 - .7, .6, z + sd * .012), shade(low, 1.35), 0)
        if tag: g.decal('mail', (X0 + bay * (n - 1.6), .82, z), 1.35, .36, 'Decal#e6dfc9', f); g.decal('post', (X0 + bay * 1.1, .8, z), .46, .46, 'Decal#e6dfc9', f)
        if dirt: [g.decal('streak', (x, 2.0 - .0, z - sd * .0), 1.5, .6, 'Decal#ffffff', f, .012) for x in (-L * .25, L * .13)]
    for sd in (1, -1):
        x = sd * L / 2; f = 'e' if sd > 0 else 'w'; g.box((x - sd * .1, 1.14, -.06), (x - sd * .02, 2.34, .06), up, .01); g.box((x - sd * .04, 2.36, -.75), (x + sd * .03, 2.62, .75), INK, .02); g.decal(num, (x + sd * .03, 2.49, 0), .34, .21, 'Decal#e8d9a0', f); g.box((x - sd * .1, .3, -1.15), (x + sd * .12, .52, 1.15), INK, .04)
        for z in (-.92, .92): g.lathe((x - sd * .02, .8, z), (sd, 0, 0), [(0, .15), (.05, .15), (.06, .12), (.045, .001)], [INK, ALL, CRM], 14, (False, False)); g.box((x - sd * .02, .56, z - .13), (x + sd * .03, .62, z + .13), 'Paint#a4683f', .01)
        g.box((x - sd * .02, 1.22, -.8 * sd), (x + sd * .025, 1.25, .1 * sd), INK, 0)
    for x, w, h, m in ((-L * .28, 2., .22, ALU), (L * .1, 1.4, .18, up), (L * .33, 1.1, .25, ALU)): g.box((x - w / 2, 2.9, -.62), (x + w / 2, min(H, 2.95 + h), .62), m, .03); [g.box((x - w / 2 + .15 + i * .2, 2.98, -.635), (x - w / 2 + .25 + i * .2, 2.92 + h - .02, .635), INK, 0) for i in range(int(w / .2) - 1)]
def truck(g, open_=True, front=False, hang=0, story=False):
    """郵務廂車，車尾朝 −x、車頭朝 +x，長 6.6。front=False：前窗沒有玻璃，從車尾能看穿到天光。"""
    x0, xb, x1 = 0, 4.4, 6.6; w, h = 1.15, 2.85; g.box((x0, .62, -w), (xb, .78, w), INK, .02); g.box((x0, .4, -.5), (x1 - .4, .62, .5), IRN, .02)
    for s in (-1, 1): g.box((x0, .78, s * w), (xb, h - .08, s * (w - .05)), CRM, .015); g.box((x0 + .02, .95, s * w), (xb - .02, 1.3, s * (w + .012)), IND, 0); g.decal('mail', (2.4, 1.95, s * w), 2.2, .6, 'Decal#3d5370', 's' if s > 0 else 'n'); [g.box((x, .78, s * (w - .05)), (x + .05, h - .1, s * (w - .09)), ALU, 0) for x in np.arange(.4, xb, .8)]
    g.box((x0, h - .1, -w), (xb, h, w), ALL, .03); g.box((x0 - .02, h - .14, -w - .02), (x0 + .06, h + .02, w + .02), YEL, .015); [g.box((x0 - .02, .74, s * w - .04), (x0 + .06, h - .1, s * w + .04), YEL, .015) for s in (-1, 1)]; g.box((x0 - .3, .5, -w + .1), (x0 + .02, .62, w - .1), IRN, .02)
    # 駕駛室：框架式，前窗空
    c = IND; g.box((xb + .02, .5, -w + .04), (x1, .66, w - .04), INK, .02); [g.box((xb + .05, .6, s * (w - .04)), (x1 - .1, 1.45, s * (w - .1)), c, .02) for s in (-1, 1)]; g.box((x1 - .16, .5, -w + .04), (x1, 1.45, w - .04), c, .04); g.box((xb + .05, 2.42, -w + .06), (x1 - .55, 2.56, w - .06), c, .04)
    for s in (-1, 1): g.beam((x1 - .1, 1.42, s * (w - .1)), (x1 - .62, 2.46, s * (w - .13)), .1, .1, c, .015); g.box((xb + .05, 1.42, s * (w - .04)), (xb + .15, 2.46, s * (w - .12)), c, .01); g.lathe((x1 - .02, .95, s * .8), (1, 0, 0), [(0, .15), (.05, .14), (.03, .001)], [ALL, CRM], 14, (False, False)); g.beam((x1 - .3, 1.75, s * w), (x1 - .25, 1.75, s * (w + .32)), .03, .03, INK); g.box((x1 - .32, 1.6, s * (w + .26)), (x1 - .26, 1.95, s * (w + .44)), INK, .02)
    g.box((xb + .5, .66, -.95), (xb + 1.1, 1.05, -.1), BGD, .05); g.box((xb + .5, .66, .15), (xb + 1.1, 1.05, .95), BGD, .05); g.sweep([(x1 - .62 + .0, 1.42 + .17 * math.cos(a), .5 + .17 * math.sin(a)) for a in np.linspace(0, math.tau, 15)[:-1]], .016, INK, 6, closed=True)
    if front: g.quad([(x1 - .1, 1.45, w - .16), (x1 - .1, 1.45, -w + .16), (x1 - .6, 2.44, -w + .2), (x1 - .6, 2.44, w - .2)], IGL, double=True)
    for x in (1.0, 5.4):
        for s in (-1, 1): g.cyl((x, .46, s * (w - .3)), (x, .46, s * (w + .004)), .58, INK, 16); wheel(g, x, s * (w + .02), s, .46, .28)
    a = 105 if open_ else 0
    for s in (-1, 1):
        g.push(tr(x0 - .01, 0, s * w) @ rot('Y', s * a)); g.box((-.05, .8, 0), (0, h - .12, -s * (w - .02)), CRM, .012); g.box((-.075, 1.0, -s * .15), (-.05, 1.35, -s * (w - .15)), IND, .0); g.cyl((-.08, .9, -s * (w - .15)), (-.08, h - .25, -s * (w - .15)), .02, ALL, 8); g.pop()
def hollowcar(g, L=12., W=3., door=2.6):
    """開兩側門的空車廂，可橫向穿過：低地板 0.12 m、淨高 2.6 m。長度沿 x，門在中央。"""
    w = W / 2; H = 3.2; g.box((-L / 2, 0, -w), (L / 2, .12, w), INK, .02); fl = 'Metal#78858a'; g.box((-L / 2 + .1, .115, -w + .06), (L / 2 - .1, .125, w - .06), fl, 0); sp = [(-L / 2, -door / 2), (door / 2, L / 2)]
    for s in (-1, 1):
        for a, b in sp:
            g.box((a, .1, s * w), (b, 1.12, s * (w - .08)), IND, .015); g.box((a, 1.04, s * (w + .012)), (b, 1.13, s * (w - .09)), YEL, .01); g.box((a, 2.3, s * w), (b, 2.72, s * (w - .08)), CRM, .015); n = max(1, round((b - a) / 1.45)); [g.box((a + (b - a) * i / n - .05, 1.1, s * (w - .005)), (a + (b - a) * i / n + .05, 2.32, s * (w - .075)), CRM, .01) for i in range(n + 1)]
            for i in range(n):
                p, q = a + (b - a) * i / n + .05, a + (b - a) * (i + 1) / n - .05
                if (i + (s > 0) + (a > 0)) % 3: g.quad([(p, 1.12, s * (w - .04)), (q, 1.12, s * (w - .04)), (q, 2.31, s * (w - .04)), (p, 2.31, s * (w - .04))], 'Glass#7f9db4')
            g.decal('mail', ((a + b) / 2, .62, s * w), 1.5, .4, 'Decal#e6dfc9', 's' if s > 0 else 'n')
        g.box((-door / 2, 2.58, s * w), (door / 2, 2.73, s * (w - .1)), YEL, .015); [g.box((e * (door / 2 + .02), .14, s * (w + .03)), (e * (door / 2 + .72), 2.58, s * (w + .075)), IND, .02) for e in (-1, 1)]; [g.box((e * (door / 2 + .14), 1.1, s * (w + .021)), (e * (door / 2 + .6), 2.3, s * (w + .085)), IGL, 0) for e in (-1, 1)]; g.extrude([(s * w, .0), (s * w, .12), (s * (w + .7), .0)], -door / 2, door / 2, ALD, 'x')
    for e in (-1, 1): g.box((e * (L / 2 + .012), .105, -w + .012), (e * (L / 2 - .1), 1.2, w - .012), IND, .02); g.box((e * (L / 2 + .012), 2.3, -w + .012), (e * (L / 2 - .1), 2.74, w - .012), CRM, .02); [g.box((e * L / 2, 1.15, z - .06), (e * (L / 2 - .1), 2.35, z + .06), CRM, .01) for z in (-w + .06, 0, w - .06)]; g.quad([(e * (L / 2 - .05), 1.2, -w + .1), (e * (L / 2 - .05), 1.2, w - .1), (e * (L / 2 - .05), 2.32, w - .1), (e * (L / 2 - .05), 2.32, -w + .1)], 'Glass#7f9db4')
    P = lambda k, y: [(x, y, z) for x, z in rr(L - k * 2, W - k * 2, .2)]; g.loft([P(-.03, 2.7), P(-.03, 2.8), P(.1, 2.94), P(.4, 3.02)], CRM, (True, True)); g.box((-2.2, 3.0, -.6), (.2, 3.2, .6), ALU, .03)
    for e in (-1, 1): [g.box((e * (door / 2 + .5 + i * .95), .12, s * (w - .1)), (e * (door / 2 + 1.2 + i * .95), .55, s * (w - .62)), 'Paint#5e7285', .03) for i in range(3) for s in (-1, 1)]; [g.cyl((e * (door / 2 + .25), .12, s * .75), (e * (door / 2 + .25), 2.7, s * .75), .022, YEL, 8) for s in (-1, 1)]; g.cyl((e * (door / 2 + .1), 2.35, -.75), (e * (L / 2 - .2), 2.35, -.75), .018, YEL, 6); g.cyl((e * (door / 2 + .1), 2.35, .75), (e * (L / 2 - .2), 2.35, .75), .018, YEL, 6)
# ---------- 牆、護欄 ----------
def jersey(g, L, h=.95, m=COL, w=.32, stripe=True, back=True):
    """混凝土護欄模組：內側面 z=0，實體往 −z。底下埋 .3 m，坡道上逐段升降也不露縫；接頭柱補住轉折處張開的縫。"""
    g.box((-L / 2 - .15, -.3, -w + .025), (-L / 2 + .15, h - .025, -.165), shade(m, .86), 0, 'b')
    g.extrude([(-w, -.3), (-w, h), (-.15, h), (-.12, .36 * h / .95), (0, .2), (0, 0), (-.015, -.015), (-.015, -.3)], -L / 2 + .012, L / 2 - .012, m, 'x', .015)
    if stripe: g.quad([(-L / 2 + .06, h * .55, -.128), (L / 2 - .06, h * .55, -.128), (L / 2 - .06, h * .78, -.137), (-L / 2 + .06, h * .78, -.137)], YEL)
def plant(g, x, y, z, s=1., seed=0):
    """盆栽：陶盆、塊面葉叢。"""
    r = np.random.default_rng(seed); g.lathe((x, y, z), (0, 1, 0), [(0, .07 * s), (.14 * s, .1 * s), (.16 * s, .11 * s)], ('Paint#a9674a', 'Paint#5d7f86')[seed % 2], 10)
    for k in range(9): a = k * 2.4 + r.random(); l = s * (.2 + .16 * r.random()); u = .7 + .6 * r.random(); d = V((math.cos(a), 0, math.sin(a))); q = V((-d.z, 0, d.x)); b = V((x, y + .15 * s, z)); c = b + d * l * .5 * math.cos(u) + V((0, l * .7 * math.sin(u) + .05, 0)); t = b + d * l * math.cos(u) + V((0, l * math.sin(u), 0)); g.add([b, c + q * l * .22, t, c - q * l * .22], [(0, 1, 2, 3)], shade('LeafD#64865c', .85 + .35 * r.random()), False)
def noise(g, L, i=0, H=4.2, glass=True, base=True, broken=False, deco=True):
    """隔音牆模組：混凝土底座、橫向鋁板、上段靛青透光板。內側面 z=0，立柱往外。"""
    b = .95 if base else .2; base and jersey(g, L, b, COL, stripe=i % 2 == 0); top = H * .66 if glass else H; g.box((-L / 2 - .07, 0, -.34), (-L / 2 + .07, H + .1, -.12), TEA, .012); y = b; k = 0
    while y < top - .1:
        h = min(.42, top - y); m = (ALU, ALL, ALU, 'Metal#a7b2b5')[(k + i) % 4]
        if not (broken and k in (2, 3)): g.box((-L / 2 + .07, y + .012, -.27), (L / 2 - .07, y + h - .012, -.17), m, .025)
        y += h; k += 1
    g.box((-L / 2 + .05, top - .01, -.3), (L / 2 - .05, top + .08, -.14), TEA, .012)
    if glass: g.box((-L / 2 + .07, top + .08, -.235), (L / 2 - .07, H, -.205), 'Gloss#5f7f98' if i % 5 else 'Gloss#8ea6b2', 0); g.box((-L / 2 - .05, H, -.29), (L / 2 + .05, H + .08, -.15), TEA, .012)
    if i % 4 == 1: g.decal('streak', (0, b + .9, -.166), L * .8, 1.1, 'Decal#ffffff')
    if deco and base:   # 有人在用的痕跡：公告、配電箱、盆栽，全收在牆面凹處
        k = (i * 5 + 3) % 9
        if k == 0: g.box((-.75, 1.35, -.175), (.35, 2.15, -.11), TEA, .015); g.decal('map', (-.2, 1.75, -.11), 1.0, .68)
        elif k == 2: g.box((-.35, 1.2, -.175), (.25, 2.0, -.04), CRM, .02); g.box((.12, 1.5, -.05), (.17, 1.72, -.02), INK, .005); g.pipe([(-.05, 2.0, -.1), (-.05, top, -.1)], .025, YEL, 6); g.decal('bill', (.85, 1.6, -.17), .42, .55, 'Decal#ffffff')
        elif k == 5: [plant(g, x, .96, -.245, s, i + j) for j, (x, s) in enumerate(((-.7, .8), (-.25, 1.), (.35, .7)))]
        elif k == 7: g.decal('bill', (-.5, 1.65, -.17), .44, .58); g.box((.3, 1.0, -.2), (.95, 1.04, .0), 'Paint#b99a66', .01); g.lathe((.55, 1.04, -.1), (0, 1, 0), [(0, .05), (.1, .055)], CRM, 10); g.lathe((.75, 1.04, -.1), (0, 1, 0), [(0, .06), (.16, .06), (.2, .035)], 'Paint#5d8a78', 10)
def netf(g, L, i=0, H=4., base=True):
    """連續護網模組：低護欄＋淡灰網。網色接近天空，不和角色搶對比。"""
    base and jersey(g, L, .8, COL, stripe=False); y0 = .8 if base else .1; g.cyl((-L / 2, 0, -.2), (-L / 2, H, -.2), .05, ALD, 8, caps=(False, True)); [g.cyl((-L / 2, y, -.2), (L / 2, y, -.2), .028, ALU, 6, caps=(False, False)) for y in (y0 + .1, H - .03)]; g.quad([(-L / 2, y0 + .1, -.2), (L / 2, y0 + .1, -.2), (L / 2, H, -.2), (-L / 2, H, -.2)], 'Net#c3ced1')
def rail(g, L, i=0):
    """低護欄＋雙圓管，看得到橋外。"""
    jersey(g, L, .8, COL, stripe=i % 3 == 0); [g.box((x - .05, .78, -.26), (x + .05, 1.22, -.16), TEA, .012) for x in (-L / 2 + .06, 0, L / 2 - .06)]; g.cyl((-L / 2, 1.2, -.21), (L / 2, 1.2, -.21), .045, ALL, 8, caps=(False, False)); g.cyl((-L / 2, .98, -.21), (L / 2, .98, -.21), .03, ALU, 8, caps=(False, False))
def run(g, path, L, fn, h=None, start=0, **k):
    """沿折線排模組；局部 +z 為路徑右側＝場內。高度跟地形。"""
    for x, z, ry, l, i in along(path, L): g.push(tr(x, float(h(np.array([x]), np.array([z]))[0]) if h else 0, z) @ rot('Y', ry)); fn(g, l, i + start, **k); g.pop()
def lampost(g, x, z, y=0, ry=0, H=8.):
    g.at(x, y, z, ry); g.box((-.2, 0, -.2), (.2, .5, .2), COL, .04); g.sweep([(0, .4, 0), (0, H - 1.2, 0), (0, H - .3, .3), (0, H, 1.1), (0, H + .05, 1.9)], [.1, .075, .07, .06, .05], TEA, 8); g.box((-.14, H - .04, 1.6), (.14, H + .08, 2.5), ALL, .03); g.box((-.1, H - .06, 1.7), (.1, H - .035, 2.4), 'Paint#efe6cf', 0); g.box((-.12, 1.1, .06), (.12, 1.6, .16), CRM, .015); g.pop()
# ---------- 雙拱雨棚：地標 ----------
A1 = dict(cx=25., z0=-8., z1=-21., a=34., b=27., t0=180., t1=68., side=1); A2 = dict(cx=25., z0=-30., z1=-43., a=34., b=27., t0=0., t1=106., side=-1)   # 兩座各斷在拱頂附近，正面看交疊成一個完整的拱
def arch(g, P, lod=0, foot=-24.):
    cx, a, b = P['cx'], P['a'], P['b']; t0, t1 = P['t0'], P['t1']; n = 26 if not lod else 14; th = np.radians(np.linspace(t0, t1, n + 1)); pt = lambda t, r: (cx + (a + r) * math.cos(t), -1.5 + (b + r) * math.sin(t)); z0, z1 = P['z0'], P['z1']; r_ = np.random.default_rng(3 + int(t0)); UND, TOP, RIB = 'Paint#2f424b', 'Metal#b4c0c4', 'Paint#4d646d'
    zs = [z0, (z0 + z1) / 2, z1]; ex = math.radians(4 if t1 > t0 else -4)
    for k, z in enumerate(zs):   # 主肋：根部厚、頂端薄的箱形斷面，斷口各自長短不同
        T = np.append(th, th[-1] + ex * (.6 + .9 * r_.random())); S = []
        for i, t in enumerate(T): f = i / (len(T) - 1); d = 1.7 - 1.05 * f; w = .55 - .2 * f; p, q = pt(t, .1), pt(t, -d); S.append([(p[0], p[1], z + w), (p[0], p[1], z - w), (q[0], q[1], z - w), (q[0], q[1], z + w)])
        g.loft(S, [shade(RIB, 1.25), RIB, shade(RIB, .8), RIB])
        if not lod:   # 肋腹開的減重孔改用深色圓片表示
            for i in range(1, n - 1, 1): t = (th[i] + th[i + 1]) / 2; f = i / n; q = pt(t, -(1.7 - 1.05 * f) * .5); [g.lathe((q[0], q[1], z + s * (.55 - .2 * f + .004)), (0, 0, s), [(0, .3 - .1 * f), (.006, .3 - .1 * f)], shade(UND, .8), 10, (False, True)) for s in ((1, -1) if k in (0, 2) else (1,))]
    for i in range(n):   # 屋面：外鋁內深色，越靠斷口缺得越多
        t, u = th[i], th[i + 1]; f = i / n
        for j in range(4 if not lod else 2):
            m = 4 if not lod else 2; za, zb = z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m
            if f < .1 or r_.random() < max(0, (f - .72) * 2.6) or (f > .93 and j != 1): continue
            o = .16 + (r_.random() - .5) * .04; p, q = pt(t, o), pt(u, o); p2, q2 = pt(t, o + .12), pt(u, o + .12); e = .03; tp = shade(TOP, .94 + .12 * r_.random()); g.add([V((p[0], p[1], za - e)), V((q[0], q[1], za - e)), V((q[0], q[1], zb + e)), V((p[0], p[1], zb + e)), V((p2[0], p2[1], za - e)), V((q2[0], q2[1], za - e)), V((q2[0], q2[1], zb + e)), V((p2[0], p2[1], zb + e))], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], [UND, tp, shade(TOP, 1.1), UND, shade(TOP, .8), UND])
    for i in range(1, n + 1, 1 if not lod else 2): t = th[i]; p = pt(t, -.12); zz = z1 if i < n - 2 else z0 + (z1 - z0) * (.4 + .5 * r_.random()); g.beam((p[0], p[1], z0), (p[0], p[1], zz), .18, .3, UND, 0, (math.cos(t), math.sin(t), 0))
    if not lod:   # 前緣的靛青玻璃百葉與斷口垂下的鋼筋
        for i in range(3, n - 2): t = (th[i] + th[i + 1]) / 2; p, q = pt(th[i], .5), pt(th[i + 1], .5); p2, q2 = pt(th[i], -.1), pt(th[i + 1], -.1); g.quad([(p[0], p[1], z0 + .75), (p2[0], p2[1], z0 + .62), (q2[0], q2[1], z0 + .62), (q[0], q[1], z0 + .75)], 'Glass#6d8ba6', double=False) if (i * 7) % 5 else None
        for k in range(7): p = pt(th[-1] + ex * .5 * r_.random(), -.3); z = z0 + (z1 - z0) * (k + .5) / 7; l = 1 + 2.5 * r_.random(); s = P['side']; g.sweep([(p[0], p[1], z), (p[0] + s * l * .4, p[1] - l * .25, z), (p[0] + s * l * .55, p[1] - l * .9, z + .2)], .035, IRN, 5)
    x = pt(th[0], -.8)[0]; s = P['side']; g.box((x - 2.6, foot, z1 - 1.5), (x + 2.6, -1.2, z0 + 1.5), COD, .2); g.box((x - 1.9, -1.3, z1 - 1), (x + 1.9, 1.6, z0 + 1), COL, .15)
    if not lod: [g.lathe((x + s * 1.0, 1.6, z), (0, 1, 0), [(0, .34), (.25, .34), (.3, .2)], IRN, 8) for z in zs]
def landmark(p, o, lod=0):
    """地標節點；o 為該段的世界位移。"""
    for i, A in enumerate((A1, A2)): g = G(); g.push(tr(-o[0], 0, -o[1])); arch(g, A, lod); g.pop(); p.put(g, f'Landmark_Arch_{i + 1}', 'Exterior', grad=(-20, 25, .8, 1.06))
# ---------- 橋下城市 ----------
def city(p, o, R=230, seed=11):
    """同一座城市、同一組座標，各段只取附近的樓；中央北面壓低，讓首領背後是乾淨天光。"""
    cx, cz = o[0] + p.W / 2, o[1] + p.D / 2; r = np.random.default_rng(seed); g = G(); g.push(tr(-o[0], 0, -o[1])); Y = -24.; C = ['City#c3cbcc', 'City#d3d3c9', 'City#b3bfc4', 'City#c9c5b6', 'City#a7b4bb']; RF = ['Conc#8f9a9c', 'Conc#a4a8a2', 'Conc#7f8d92']
    for gx in range(-16, 18):
        for gz in range(-17, 27):
            a = r.random(7); x, z = 25 + gx * 19 + (a[0] - .5) * 5, 100 + (gz - 5) * 19 + (a[1] - .5) * 5
            if abs(x - 25) < 33 and z > -52 or abs(x - 25) < 44 and -56 < z < 6: continue
            d = math.hypot(x - cx, z - cz)
            if d > R or (d > 130 and a[6] < .25): continue
            w, l = 8 + a[2] * 6, 8 + a[3] * 6; north = z < 20 and abs(x - 25) < 26 + max(0, 20 - z) * .42; side = abs(x - 25) > 60 or z > 60; h = 8 + a[4] ** 2 * 13 + (0 if north else side * (9 + 14 * a[5] ** 2)); h = min(h, 19 + a[5] * 4) if north else h; m = C[int(a[5] * 4.99)]; g.box((x - w / 2, Y, z - l / 2), (x + w / 2, Y + h, z + l / 2), {'*': m, 't': RF[int(a[6] * 2.99)]}, 0, 'b')
            if d < 125 and a[4] < .75:   # 鐵皮加蓋與直式招牌
                q = ('Paint#5f8486', 'Paint#8c6a5c', 'Paint#6c8197', 'Paint#a7a48f')[int(a[2] * 3.99)]; e = w * (.3 + .3 * a[0]); g.box((x - w / 2 + .4, Y + h + .3, z - l / 2 + .5), (x - w / 2 + .4 + e, Y + h + 2.6, z + l / 2 - .8), 'City#c9c9be', 0, 'b'); g.extrude([(x - w / 2 - .1, Y + h + 2.5), (x - w / 2 + .9 + e, Y + h + 3.2), (x - w / 2 + .9 + e, Y + h + 3.35), (x - w / 2 - .1, Y + h + 2.65)], z - l / 2 + .1, z + l / 2 - .4, q, 'z')
                if a[0] > .45: sd = 1 if x < 25 else -1; X = x + sd * w / 2; c_ = ('Paint#8a5148', 'Paint#3f6d70', 'Paint#46607c')[int(a[3] * 2.99)]; n_ = ('sg1', 'sg2', 'sg3')[int(a[1] * 2.99)]; hh, ww = ((5.6, 1.5), (1.8, 1.8), (3.4, 1.7))[int(a[1] * 2.99)]; y1 = Y + h - 1; g.box((X, y1 - hh, z + l * .3), (X + sd * ww, y1, z + l * .3 + .3), c_, .04); g.decal(n_, (X + sd * ww / 2, y1 - hh / 2, z + l * .3 + .3), ww * .8, hh * .92, 'Decal#ffffff', 's', .02); g.decal(n_, (X + sd * ww / 2, y1 - hh / 2, z + l * .3), ww * .8, hh * .92, 'Decal#ffffff', 'n', .02)
            if d < 150: g.box((x - w / 2 - .25, Y + h - .3, z - l / 2 - .25), (x + w / 2 + .25, Y + h + .35, z + l / 2 + .25), RF[int(a[0] * 2.99)], 0, 'b'); a[4] >= .75 and g.box((x - w * .2, Y + h + .3, z - l * .25), (x + w * .15, Y + h + 2.2, z + l * .1), m, 0, 'b'); a[3] > .55 and g.lathe((x + w * .3, Y + h + .3, z + l * .25), (0, 1, 0), [(0, .9), (1.6, .9), (1.8, .4)], 'Metal#9fb0b8', 10, (False, True))
    s = R + 60; g.quad([(cx - s, Y, cz + s), (cx + s, Y, cz + s), (cx + s, Y, cz - s), (cx - s, Y, cz - s)], 'Conc#8b979a'); p.put(g, 'City', 'Exterior', grad=(-24, -4, .78, 1.04), tiles={'Conc': 40.})
def skydome(p): p.put(dome(), 'Sky', 'Exterior', (p.W / 2, 0, p.D / 2))
def girder(g, W, D, x0=0, z0=0, piers=(), top=-.02, sides='EW'):
    """橋體：箱梁、翼板與橋墩（都在走道下方與界外）。"""
    g.box((x0 - 1.2, top - .5, z0), (x0 + W + 1.2, top - .06, z0 + D), COD, 0, 'ns'); g.extrude([(x0 + W * .12, -.5), (x0 + W * .88, -.5), (x0 + W * .78, -3.2), (x0 + W * .22, -3.2)], z0 + .02, z0 + D - .02, CON, 'z')
    for z in piers: g.box((x0 + W * .3, -24, z - 1.3), (x0 + W * .7, -3.1, z + 1.3), CON, .2, 'b'); g.box((x0 + W * .18, -4.6, z - 1.6), (x0 + W * .82, -3.1, z + 1.6), COD, .15)
# ---------- 小物 ----------
def mailbag(g, x, y, z, s=1., seed=0, m=BAG, n=10):
    """束口郵袋：不規則的鼓肚。"""
    r = np.random.default_rng(seed); a0 = r.random() * 6; S = []
    for h, k in ((0, .7), (.12, 1.), (.4, 1.04), (.66, .82), (.8, .34), (.86, .3), (1., .46)): S.append([(x + s * .42 * k * math.cos(t + a0) * (1 + .12 * math.sin(3 * t + seed)), y + s * .95 * h, z + s * .34 * k * math.sin(t + a0) * (1 + .1 * math.cos(2 * t + seed))) for t in np.linspace(0, math.tau, n + 1)[:-1]])
    g.loft(S, m); g.lathe((x, y + s * .77, z), (0, 1, 0), [(0, s * .16), (s * .06, s * .16)], 'Paint#8a5a4a', 8)
def crate(g, x, y, z, w=1.0, h=.62, d=.7, m='Paint#5f7a80', ry=0):
    g.at(x, y, z, ry); g.box((-w / 2, 0, -d / 2), (w / 2, h, d / 2), m, .025); [g.box((-w / 2 - .012, h * k, -d / 2 - .012), (w / 2 + .012, h * k + .05, d / 2 + .012), shade(m, .8), .008) for k in (.12, .8)]; g.box((-.16, h * .5, d / 2 - .01), (.16, h * .62, d / 2 + .012), INK, 0); g.pop()
def trolley(g, x, z, ry=0, y=0, load=2):
    """郵務推車：兩層、四輪、黃色握把。"""
    g.at(x, y, z, ry); [g.box((-.65, h, -.36), (.65, h + .05, .36), ALU, .012) for h in (.24, .82)]; [g.cyl((a, .2, b), (a, .9, b), .02, TEA, 6) for a in (-.6, .6) for b in (-.32, .32)]; g.pipe([(-.62, .86, -.3), (-.86, 1.08, -.3), (-.86, 1.08, .3), (-.62, .86, .3)], .022, YEL, 8, .08); [g.cyl((a, .1, b - .03), (a, .1, b + .03), .1, RUB, 10) for a in (-.5, .5) for b in (-.3, .3)]; [mailbag(g, -.32 + i * .62, .87, 0, .72, i + 3) for i in range(load)]; load and crate(g, 0, .29, 0, .9, .4, .55); g.pop()
def chock(g, x, z, ry=0): g.at(x, 0, z, ry); g.extrude([(-.22, 0), (.22, 0), (.12, .2), (.02, .26)], -.18, .18, YEL, 'z', .02); g.pop()
