"""09 守橋軍械要塞：暖黑鋼、耐火板、載重塔、鐵橋與峽谷。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
F = {"id": "keep", "name": "守橋軍械要塞", "size": [46, 44], "cut": 5, "p": [23, 37], "out": [38, 35], "obj": [[37, 17], [9, 27]], "e": [[23, 9]], "wall": [[5, 16, 4, 6], [37, 23, 4, 6]], "low": [[12, 31, 4, 2], [30, 11, 4, 2]]}
SIZE = dict(Room=(46, 44), D=(16, 18), C=(36, 88), B=(42, 112), B2=(42, 112), A=(34, 98)); OFF = offsets(SIZE, 23)
ST, STL, STD = 'Paint#4d4641', 'Paint#665d55', 'Paint#383330'; RU, RUL, RUD = 'Paint#7b4335', 'Paint#93594a', 'Paint#5c332a'; FB, FBL, FBD, FBX = 'Conc#b8aa8f', 'Conc#c8bba2', 'Conc#9a8d76', 'Conc#7a705f'; FL, FLL, FLD, FLX = 'Plate#8d8a85', 'Plate#9d9a94', 'Plate#75726e', 'Plate#5c5956'; CU, CUL, CUD = 'Metal#9c7c52', 'Metal#b89766', 'Metal#6f583a'; IR, IRL, IRD = 'Metal#6e6862', 'Metal#8d867d', 'Metal#4b4641'; ROCK, ROCL = 'Stone#7a6c5e', 'Stone#8f8070'; VY = -46.
def setup(T, extra=()):
    n = lambda t, w=230: (w, 60, d_text(t, '#d9c49a', bold=2, pad=.08)); q = lambda t: (110, 110, d_text(t, '#4a3a26', '#b3925f', .12, 2, .1))
    I = BASE + [('gate', *n('守橋軍械要塞', 340)), ('fort', *n('機砲堡')), ('forge', *n('鑄刀班工場')), ('head', *n('橋頭檢查')), ('belly', *n('橋腹吊運線')), ('lift', *n('守橋班貨梯')), ('out', *n('救援出口')), ('n1', *q('壹')), ('n2', *q('貳')), ('n3', *q('參')), ('shift', 260, 170, d_text('守橋班 輪值\n早 林 孫 高\n晚 周 許 何\n夜 空一位', '#e6d8b8', '#3c3530', .1, 1, .04, border='#9c7c52')), ('note', 130, 150, d_text('便當放長凳\n鐘壞了\n敲兩下就好\n老高', '#454039', '#d6ccb4', .1, 0, .06)), ('tag', 90, 40, d_text('壹 參', '#4a3a26', '#b3925f', .1, 1, .1))]
    library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Conc', 'Stone', 'Flow'] + list(extra), decal_atlas(T, I), sky('#5f7694', '#b4b6ba', '#e4d2ba', seed=94, cover=.8, low='#8f8a88'))
# ---------- 牆 ----------
def rivets(g, L, y, z, n=None, r=.035, m=IRL): [g.lathe((x, y, z), (0, 0, 1), [(0, r), (.02, r * .7)], m, 6, (False, True)) for x in np.linspace(-L / 2 + .25, L / 2 - .25, n or max(2, round(L / .7)))]
def blast(g, L, i=0, H=4.6, drop=.4, out=True):
    """防爆壁：黑鋼座、耐火板面、鐵鏽紅腰帶、厚壓頂；外側有扶壁。"""
    m = L / 2; g.box((-m, -drop, -.75), (m, H - .3, -.16), STD, 0); g.box((-m, -drop, -.2), (m, .62, .0), ST, .03); k = max(1, round(L / 2.1)); w = (L - .1) / k
    for a in range(k): x = -m + .05 + w * a; [g.box((x + .02, y0, -.2), (x + w - .02, y1, -.055 - .02 * ((a + i + j) % 2)), shade((FB, FBL)[(a * 3 + i + j) % 5 == 0], .94 + .05 * ((a + i * 2 + j) % 3)), .03) for j, (y0, y1) in enumerate(((.66, 2.1), (2.14, H - .72)))]
    g.box((-m, H - .7, -.2), (m, H - .3, -.02), RU, .02); g.box((-m, H - .32, -.95), (m, H, .05), ST, .04); g.box((-m - .16, -drop, -.3), (-m + .16, H - .28, .03), ST, .03); [g.box((-m - .1, y, .02), (-m + .1, y + .1, .055), CU, .01) for y in (.8, H - 1.0)]
    if out: g.extrude([(-.7, -drop), (-1.9, -drop), (-1.2, H * .6), (-.7, H * .8)], -.3, .3, ST, 'x', .04)
def parapet(g, L, i=0, drop=.6, H=1.25):
    """橋面鋼護欄：封板加壓頂。"""
    m = L / 2; g.box((-m + .02, -drop, -.24), (m - .02, .86, -.08), (ST, STL)[i % 3 == 0], .02); g.box((-m, .82, -.32), (m, .95, .0), RU, .02); g.box((-m, H - .1, -.27), (m, H, -.05), IR, .025); [g.box((a - .05, .9, -.22), (a + .05, H - .06, -.1), IRD, .01) for a in (-m + .3, 0, m - .3)]; g.box((-m - .1, -drop, -.34), (-m + .1, H + .06, .02), STD, .02)
def hall(g, L, i=0, H=8., drop=.2):
    """工場牆：耐火板腰、黑鋼柱、上段高窗。"""
    m = L / 2; g.box((-m, -drop, -.5), (m, H, -.2), STD, 0); g.box((-m, -drop, -.24), (m, .5, 0), ST, .03); g.box((-m + .16, .54, -.24), (m, 2.9, -.06), shade((FB, FBL)[i % 4 == 1], .94 + .05 * (i % 3)), .03); g.box((-m, 2.94, -.24), (m, 3.2, -.02), RU, .02); g.box((-m + .3, 3.4, -.24), (m - .14, H - 2.6, -.12), STL, .03); g.box((-m - .2, -drop, -.3), (-m + .2, H, .06), ST, .04)
    g.box((-m + .4, H - 2.3, -.24), (m - .24, H - .6, -.17), 'Paint#c9b48e' if i % 3 else 'Paint#a89678', 0); [g.box((-m + .4 + (L - .64) * k / 3 - .04, H - 2.3, -.2), (-m + .4 + (L - .64) * k / 3 + .04, H - .6, -.12), STD, 0) for k in range(4)]; g.box((-m + .3, H - 1.5, -.2), (m - .14, H - 1.42, -.1), STD, 0)
def portal(g, W, z, nw=3.7, H=5.5, sign=None, face=1, d=.7):
    """要塞門框：厚黑鋼、銅牌。"""
    c = W / 2; [g.box((c + s * (nw + .6) - .6, -.2, z - d), (c + s * (nw + .6) + .6, H + .9, z + d), ST, .07) for s in (-1, 1)]; [g.box((c + s * (nw + .6) - .66, y, z - d - .05), (c + s * (nw + .6) + .66, y + .26, z + d + .05), RU, .03) for s in (-1, 1) for y in (.5, H - .8)]; g.box((c - nw - 1.3, H, z - d * .9), (c + nw + 1.3, H + 1.0, z + d * .9), STL, .06); g.box((c - nw - 1.4, H + .98, z - d - .1), (c + nw + 1.4, H + 1.2, z + d + .1), STD, .04)
    if sign: q = z + face * (d * .9 + .05); g.box((c - 1.7, H + .16, min(z, q)), (c + 1.7, H + .84, max(z, q)), STD, .03); g.decal(sign, (c, H + .5, q), 2.4 if sign != 'gate' else 3.2, .58, 'Decal#ffffff', 's' if face > 0 else 'n')
def ends(g, p, n, s, fn=blast, nw=3.7, **k):
    W, D = p.W, p.D; c = W / 2; e = nw + 1.2; [run(g, q, 4., fn, **k) for q in ([(0, 1.2), (c - e, 1.2)], [(c + e, 1.2), (W, 1.2)], [(W, D - 1.2), (c + e, D - 1.2)], [(c - e, D - 1.2), (0, D - 1.2)])]; portal(g, W, 1.05, nw, 5.5, n, -1); portal(g, W, D - 1.05, nw, 5.5, s, 1)
# ---------- 掩體與道具 ----------
def press(g, r, i=0):
    """包甲液壓機 4×6×3.2。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .5, d), STD, .06); g.box((.12, .48, .12), (w - .12, 1.3, d - .12), ST, .06); g.box((0, 2.5, 0), (w, 3.2, d), ST, .08); g.box((.5, 1.28, .7), (w - .5, 2.52, d - .7), IRD, 0); [g.cyl((a, 1.2, b), (a, 2.6, b), .3, IRL, 18) for a in (.62, w - .62) for b in (.75, d - .75)]; [g.cyl((a, 1.2, b), (a, 1.5, b), .42, CU, 18, .03) for a in (.62, w - .62) for b in (.75, d - .75)]
    [g.box((min(a, b), 1.42, d / 2 - 1.5), (max(a, b), 2.4, d / 2 + 1.5), RU, .05) for a, b in ((.1, .6), (w - .1, w - .6))]; [g.box((w / 2 - .95, 1.42, min(a, b)), (w / 2 + .95, 2.4, max(a, b)), RU, .05) for a, b in ((.1, .8), (d - .1, d - .8))]
    [g.decal(('n1', 'n2')[i], (w / 2, 1.92, zz), .7, .7, 'Decal#ffffff', n) for zz, n in ((d - .1, 's'), (.1, 'n'))]; [g.box((a - .02, y, .3), (a + .02, y + .1, d - .3), CUD, 0) for a in (.01, w - .01) for y in (2.78,)]; [g.lathe((a, .9, b), (s, 0, 0), [(0, .07), (.04, .05)], CU, 6, (False, True)) for a, s in ((.12, -1), (w - .12, 1)) for b in np.linspace(.6, d - .6, 6)]; g.decal('streak', (w / 2 + .9, 2.7, d + .001), 1.4, .9); g.pop()
def steelblock(g, r, i=0):
    """收起的鋼墩 4×2×.95。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .2, d), STD, .03)
    for k in range(3): a = .06 + k * (w - .04) / 3; b = a + (w - .04) / 3 - .1; g.extrude([(a, .18), (b, .18), (b, .8), (b - .12, .95), (a + .12, .95), (a, .8)], .06, d - .06, (ST, STL, ST)[k], 'z', .03); g.box((a + .25, .4, 0), (b - .25, .62, d), CU if k == 1 else IRD, .02); g.box((a + .3, .93, .5), (b - .3, .95, d - .5), RU, 0, 't')
    [g.decal('hazard', (w / 2, .1, zz), 3.6, .15, 'Decal#b39a72', n) for zz, n in ((d + .001, 's'), (-.001, 'n'))]; g.pop()
def shiftboard(g, x, y, z, n='s', w=1.9): g.decal('shift', (x, y, z), w, w * .655, 'Decal#ffffff', n, .01)
def lamp(g, x, y, z, s=1., lit=True): g.box((x - .16 * s, y, z - .1 * s), (x + .16 * s, y + .3 * s, z + .1 * s), IRD, .02); g.box((x - .12 * s, y + .05 * s, z - .13 * s), (x + .12 * s, y + .24 * s, z + .13 * s), 'LampWarm#ffd49a' if lit else 'Paint#d8c49a', .01)
def hedgehog(g, x, z, y=0, ry=0, s=1.3, m=RU): g.at(x, y + s * .56, z, ry); [g.beam(V(a) * s, V(a) * -s, .17, .17, m, .015) for a in ((.8, .55, .1), (-.35, .55, .75), (-.4, .55, -.72))]; [g.box((q - .16, -.16, w - .16), (q + .16, .16, w + .16), IRD, .02) for q, w in ((0, 0),)]; g.pop()
def kniferest(g, x, z, y=0, ry=0, L=6.):
    """橫木拒馬：重樑、交叉鋼樁與防撞座。"""
    g.at(x, y, z, ry); g.box((-L / 2, .72, -.16), (L / 2, 1.04, .16), RU, .03); [g.beam((a + s * .1, 0, -.75 * s), (a - s * .1, 1.7, .72 * s), .13, .13, IRD, .01) for a in np.linspace(-L / 2 + .5, L / 2 - .5, round(L / 1.1)) for s in (-1, 1)]; [g.box((a - .4, 0, -.55), (a + .4, .42, .55), FBD, .05) for a in (-L / 2 + .2, L / 2 - .2)]; [g.box((a - .3, .7, -.19), (a + .3, 1.06, .19), 'Paint#ab8a4e', .02) for a in (-L * .25, L * .25)]; g.pop()
def shellrack(g, x, z, y=0, ry=0): g.at(x, y, z, ry); g.box((-1.5, 0, -.45), (1.5, .14, .45), STD, .02); [g.box((a - .05, .1, -.42), (a + .05, 1.52, .42), ST, .015) for a in (-1.47, 0, 1.47)]; [g.box((-1.5, h, -.45), (1.5, h + .06, .45), IRD, .01) for h in (.72, 1.44)]; [g.lathe((-1.2 + .34 * k, h, 0), (0, 1, 0), [(0, .12), (.38, .12), (.5, .08), (.56, .02)], [CU, CUL, RU], 10, (False, True)) for k in range(8) if k not in (3, 6) for h in (.14, .78)]; g.pop()
# ---------- 地標與橋 ----------
def pane(g, x, y, z, ax, s, w=1., h=1.3, lit=False):
    """小窗：四邊窗框外凸、窗面內收、上簷下台；ax 為朝向軸，s 為朝外方向。"""
    def b(u0, v0, u1, v1, d0, d1, m, e=0):
        d0, d1 = sorted((d0 * s, d1 * s)); g.box(*(((x + u0, y + v0, z + d0), (x + u1, y + v1, z + d1)) if ax == 'z' else ((x + d0, y + v0, z + u0), (x + d1, y + v1, z + u1))), m, e)
    a = w / 2; b(-a, 0, a, h, -.3, .05, 'Paint#c9a877' if lit else 'Mirror#3c4247', 0); [b(p - .07, -.07, p + .07, h + .07, -.3, .17, STL) for p in (-a, a)]; [b(-a - .07, q - .07, a + .07, q + .07, -.3, .17, STL) for q in (0, h)]; b(-.03, 0, .03, h, -.2, .1, STD, 0); b(-a - .16, h + .06, a + .16, h + .16, -.3, .34, STD, .02); b(-a - .14, -.17, a + .14, -.07, -.3, .27, STD, .02)
def loadtower(g, x, z, s):
    """載重塔：黑鋼厚塔身、收分、頂端向內側伸出短吊臂。s 為朝場心方向（±1）。"""
    P = lambda w, d, y: [(x - w / 2, y, z - d / 2), (x + w / 2, y, z - d / 2), (x + w / 2, y, z + d / 2), (x - w / 2, y, z + d / 2)]; B = ((13, 17, -8, 13, 17, 2, STD), (12, 16, 2, 10.4, 13.6, 15, ST), (10, 13, 15, 8.4, 11, 28, ST), (10.6, 13.4, 28, 11.4, 14.4, 33, STL))
    for w0, d0, y0, w1, d1, y1, m in B: g.loft([P(w0, d0, y0)[::-1], P(w1, d1, y1)[::-1]], m)
    for y, w, d in ((2, 12.6, 16.6), (15, 10.8, 14), (28, 10.8, 13.6), (33, 12, 15)): g.box((x - w / 2, y - .35, z - d / 2), (x + w / 2, y + .35, z + d / 2), RU, .08)
    for q in (-1, 1):
        [g.beam((x + a * 1.0, 2.4, z + q * 8.0), (x + a * .82, 14.8, z + q * 6.7), .5, .4, STL, .04, (0, 0, 1)) for a in (-5, -1.7, 1.7, 5)]; [g.beam((x + a, 15.4, z + q * 6.4), (x + a * .84, 27.7, z + q * 5.4), .45, .36, STL, .04, (0, 0, 1)) for a in (-4.2, 0, 4.2)]; [pane(g, x + a, y, z + q * (8.02 - (y + 1.3 - 2) * .1), 'z', q, 1.1, 1.3, (int(y) + int(a)) % 3 == 0) for y in (6.5, 10.5) for a in (-3.3, 0, 3.3)]; [g.beam((x - 5.6 + (y - 2) * .06, y, z + q * (8.02 - (y - 2) * .1)), (x + 5.6 - (y - 2) * .06, y, z + q * (8.02 - (y - 2) * .1)), .07, .1, STD, 0) for y in (4.9, 9.2, 13.2)]
    xi = x + s * 5.9; [g.beam((x + s * 6.2, 2.4, z + b), (x + s * 5.1, 14.8, z + b * .86), .4, .5, STL, .04, (1, 0, 0)) for b in (-6.4, -2.2, 2.2, 6.4)]; [pane(g, x + s * (6.02 - (y - .7) * .0615), y, z + b, 'x', s, 1.1, 1.3, b < 0) for y in (7, 11) for b in (-4.3, 0, 4.3)]; [g.beam((x + s * (6.02 - (y - 2) * .0615), y, z - 7.8 + (y - 2) * .1), (x + s * (6.02 - (y - 2) * .0615), y, z + 7.8 - (y - 2) * .1), .07, .1, STD, 0) for y in (5.4, 9.7, 13.2)]
    fx = lambda y: x + s * (5.2 - (y - 15) * .0615); [g.beam((fx(15.4), 15.4, z + b), (fx(27.7), 27.7, z + b * .86), .36, .45, STL, .04, (1, 0, 0)) for b in (-5.2, -1.8, 1.8, 5.2)]
    for y in (18.2, 21.4, 24.6): h = 6.5 - (y - 15) * .077; g.beam((fx(y), y, z - h), (fx(y), y, z + h), .07, .1, STD, 0); [g.beam((x - 5.2 + (y - 15) * .06, y, z + q * h), (x + 5.2 - (y - 15) * .06, y, z + q * h), .07, .1, STD, 0) for q in (-1, 1)]
    [pane(g, fx(19.6), 19, z + b, 'x', s, 1.0, 1.2, b < 0) for b in (-3.4, 3.4)]
    g.box((x - 5, 33.3, z - 6), (x + 5, 36.4, z + 6), ST, .1); g.box((x - 5.4, 36.3, z - 6.4), (x + 5.4, 36.9, z + 6.4), STD, .06); [g.box((x - 3.6 + k * 2.6, 34.2, z + q * 6.02 - .05), (x - 2.0 + k * 2.6, 35.6, z + q * 6.02 + .05), 'Paint#c9a877', .02) for k in range(3) for q in (-1, 1)]
    g.box((min(x + s * 4, x + s * 13), 34, z - 5.6), (max(x + s * 4, x + s * 13), 35.6, z - 3.6), RU, .08); g.beam((x + s * 12, 34, z - 4.6), (x + s * 5, 29, z - 4.6), .5, .6, STL, .03); [g.box((x + s * a - .5, 33.2, z - 5.1), (x + s * a + .5, 34.1, z - 4.1), IRD, .04) for a in (8, 12)]
def barracks(g):
    """兩側牆後的要塞本體：階梯狀防爆樓、窗洞與排煙管，越靠南越低。"""
    for s, x in ((-1, -2.6), (1, 54.2)):
        for k, (z0, z1, w, H) in enumerate(((21.5, 31, 9, 12.4), (31, 40, 7.4, 9.2), (40, 47, 8.6, 11))):
            a, b = sorted((x, x + s * w)); z0 += .02; g.box((a, -6, z0), (b, H, z1), shade((FBD, FBX, FBD)[k], .92), .1); g.box((a - .25, H - .1, z0 - .2), (b + .25, H + .55, z1 + .2), ST, .06); g.box((min(x, x - s * .16), H - 1.5, z0 + .1), (max(x, x - s * .16), H - 1.0, z1 - .1), RU, .03); n = 3
            [pane(g, x, y, z0 + (z1 - z0) * (i + .5) / n, 'x', -s, 1.5, 1.05, (i * 2 + k + (s > 0)) % 4 == 1) for i in range(n) for y in (6.6,) + ((9.4,) if H > 11.8 else ())]; [g.box((min(x, x - s * .34), 5.0, z - .3), (max(x, x - s * .34), H - .1, z + .3), ST, .04) for z in (z0 + .3, z1 - .3)]
        xx = x + s * 4; g.cyl((xx, 9, 35), (xx, 15.4, 35), .7, RUD, 14); g.cyl((xx, 15.2, 35), (xx, 15.9, 35), .95, STD, 14, .04); g.box((min(xx, xx + s * 3), 12.8, 25), (max(xx, xx + s * 3), 14.6, 28.4), STL, .08); [g.beam((x - s * .5, 5.6, z), (x - s * .5, 11.4, z), .16, .16, CUD) for z in (30.2, 30.6)]
def ridgeland(g, o):
    """峽谷與山脊：橋面以下是深谷，北方一座山脊夾在兩塔之間。"""
    def h(X, Z):
        d = np.abs(Z - 110); W = np.abs(X - 23); y = VY + 46 * smooth(140, 330, d) + 6 * np.sin(X * .03) * np.sin(Z * .023) + 34 * smooth(120, 260, W) * (.75 + .25 * np.sin(Z * .021 + X * .01)); return y + 3 * np.sin(X * .17 + Z * .13)
    ground(g, [(x - o[0], z - o[1]) for x, z in rect(-330, -360, 380, 560)], ROCK, [([(x - o[0], z - o[1]) for x, z in rect(-330, 92, 380, 128)], 'Flow#7c8583')], lambda x, z: np.where((z + o[1] > 92) & (z + o[1] < 128) & (np.abs(x + o[0] - 23) < 130), VY - 1, h(x + o[0], z + o[1])), step=17); g.tint = []
def ridge(g, o):
    """兩塔之間的山脊：層狀岩壁、斜切主稜，不做圓錐。"""
    r = np.random.default_rng(6); X = np.linspace(-92, 138, 47); Z = np.linspace(-84, -250, 30); GX, GZ = np.meshgrid(X, Z); ax = 23 + 26 * np.sin((GZ + 84) * .021) * .6; d = np.abs(GX - ax - .18 * (GZ + 170)); dep = np.clip((-GZ - 84) / 150, 0, 1)
    tri = lambda q: 1 - 2 * np.abs(q - np.floor(q + .5)); H = (18 + 78 * np.sin(np.clip(dep * 1.25, 0, 1) * math.pi / 2)) * np.clip(1 - (d / (56 + 44 * dep)) ** .82, 0, 1); rid = tri(GX / 34 + GZ / 90) * .55 + tri(GX / 15 - GZ / 38 + .3) * .3 + r.random(GX.shape) * .22; H = H * (.66 + .5 * rid); st = 7.5; q = H / st; H = st * (np.floor(q) + np.clip((q - np.floor(q)) * 2.6, 0, 1)); H = -30 + H * 1.14; GX = GX + r.uniform(-1.6, 1.6, GX.shape); GZ = GZ + r.uniform(-1.6, 1.6, GZ.shape)
    n, m = GX.shape; P = [V((float(GX[i, j] - o[0]), float(H[i, j]), float(GZ[i, j] - o[1]))) for i in range(n) for j in range(m)]; FF, M = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, e = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
            for t in ((a, b, c), (a, c, e)): ys = [P[k][1] for k in t]; fl = max(ys) - min(ys); FF.append(t); M.append(ROCL if fl < 3.4 else shade(ROCK, .8 + .07 * ((i // 2 + j // 3) % 4)) if ys[0] < 34 else shade('Stone#8b8480', .84 + .06 * ((i // 2 + j // 3) % 4)))
    g.add(P, FF, M, False)
def scenery(p, o, lod=1):
    SW = shared(p); g = G(); g.push(tr(-o[0], 0, -o[1])); loadtower(g, -8.4, 11, 1); loadtower(g, 54.4, 11, -1); g.pop(); p.put(g, 'Landmark_LoadTowers', SW, grad=(-8, 36, .84, 1.06)); g = G(); ridgeland(g, o); p.put(g, 'Gorge_Land', SW, grad=(VY, 0, .8, 1.05)); g = G(); ridge(g, o); p.put(g, 'Ridge', SW, grad=(-20, 70, .9, 1.12)); g = G(); g.push(tr(-o[0], 0, -o[1])); barracks(g); g.pop(); p.put(g, 'Fortress_Backdrop', SW, grad=(-6, 14, .84, 1.05))
    g = G(); g.push(tr(-o[0], 0, -o[1])); g.box((3, -8.4, -22), (43, -4.4, 372), STD, .1, 'n')   # 橋身：箱梁、側板梁、拱肋與橋墩
    for x, s in ((-1.4, -1), (47.4, 1)):
        g.box((x - .5, -7.6, -22), (x + .5, -1.0, 372), ST, .06); [g.box((x - .9, y, -22), (x + .9, y + .35, 372), RU, .03) for y in (-1.2, -7.8)]; [g.box((x + s * .45 - .2, -7.4, z - .15), (x + s * .45 + .2, -1.1, z + .15), STL, .02) for z in range(-20, 372, 6)]
        for c in (22, 110, 198, 286):   # 下承拱
            Q = [(x + s * .2, -9 - 26 * (abs(t) ** 2), c + 42 * t) for t in np.linspace(-1, 1, 11)]; [g.beam(a, b, 1.3, 1.7, RUD, .06) for a, b in zip(Q, Q[1:])]; [g.beam(q, (q[0], -7.6, q[2]), .45, .45, ST, 0) for q in Q if q[1] < -9.6]
    [g.box((-1.2, y, z - .3), (47.2, y + .6, z + .3), ST, .04, 'b') for z in range(-18, 372, 12) for y in (-6.6,)]; [g.loft([[(a, y, z - b), (c, y, z - b), (c, y, z + b), (a, y, z + b)][::-1] for y, a, c, b in ((VY - 6, 2, 44, 6), (-34, 5, 41, 4.4), (-12, -2, 48, 3.6), (-8.2, -2.6, 48.6, 3.6))], FBD) for z in (-22, 66, 154, 242, 330)]; g.pop(); p.put(g, 'IronBridge', SW, grad=(-40, 0, .8, 1.04))
    g = G(); hills(g, 23 - o[0], 110 - o[1], 340, 62, ['Stone#8a7b6c', 'Stone#998b7c', 'Stone#a99b8c'], -50, 56, 5, lambda a: .6 if 225 < a < 315 else 1.1, rough=.8); p.put(g, 'FarHills', SW); skydome(p, (23 - o[0], 0, 120 - o[1]), SW, R=470)
