"""10 倒懸鑄造井：淡磚紅耐火材、冷灰鋼、陶土白；高懸的半截鑄環。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
F = {"id": "foundry", "name": "倒懸鑄造井", "size": [56, 56], "cut": 12, "p": [28, 49], "out": [11, 40], "obj": [[11, 25], [44, 32]], "e": [[28, 10]], "wall": [[8, 32, 5, 4], [43, 20, 5, 4]], "low": [[16, 16, 4, 2], [36, 38, 4, 2]], "air": [[28, 28], [19, 23], [35, 30]]}
SIZE = dict(Room=(56, 56), D=(16, 18), C=(42, 92), B=(40, 106), B2=(40, 106), A=(34, 92)); OFF = offsets(SIZE, 28)
BK, BKL, BKD, BKX = 'Conc#b08a7b', 'Conc#c09c8c', 'Conc#94705f', 'Conc#75594d'; WT, WTL, WTD = 'Conc#cbc0b0', 'Conc#d8cebf', 'Conc#b0a596'; ST, STL, STD = 'Paint#747d84', 'Paint#8d969b', 'Paint#525b63'; DK, DKL = 'Paint#434b52', 'Paint#5f686e'; FL, FLL, FLD, FLX = 'Deck#99948d', 'Deck#aaa59d', 'Deck#7f7a74', 'Deck#66615c'; IR, IRL, IRD = 'Metal#7b8186', 'Metal#9ca2a5', 'Metal#555b60'; CAR, CARL, CARD = 'Paint#8f867c', 'Paint#a59c91', 'Paint#6c655e'; YEL = 'Paint#c1964b'
def setup(T, extra=()):
    n = lambda t, w=230: (w, 60, d_text(t, '#e4dccd', bold=2, pad=.08)); q = lambda t: (110, 110, d_text(t, '#4c4540', '#cbc0b0', .12, 2, .1))
    I = BASE + [('gate', *n('倒懸鑄造井', 300)), ('hoist', *n('懸吊車間')), ('canal', *n('冷卻渠')), ('back', *n('爐背高線')), ('yard', *n('廢模堆場')), ('out', *n('救援貨門')), ('cradle', *n('托車架 空載', 250)), ('unlock', *n('解鎖臺')), ('trans', *n('運輸接頭')), ('n1', *q('一')), ('n2', *q('二')), ('n3', *q('三')), ('dial', 128, 128, d_text('承重\n 0 噸', '#4a4541', '#d8cebf', .06, 2, .2, border='#525b63')), ('board', 260, 170, d_text('今日吊裝\n一、二號 停\n三號 空輪對\n勿站吊物下', '#e4dccd', '#4b5258', .08, 1, .05, border='#8d969b')), ('nut', 200, 110, d_text('螺帽請放回托盤\n飄走要登記', '#4c4540', '#d8cebf', .08, 1, .06)), ('patch', 120, 60, d_text('補 七號陶板', '#5c524a', None, .06, 0, .06))]
    library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Conc', 'City', 'Glass'] + list(extra), decal_atlas(T, I), sky('#7391a4', '#c9d0ce', '#e9e6dc', seed=107, cover=.72, low='#a5aeb0'))
# ---------- 牆 ----------
def sw(g, L, i=0, H=5.2, glass=True, drop=.4):
    """安全窗牆：陶土白腰牆、粗灰鋼窗框、霧面玻璃。"""
    m = L / 2; g.box((-m, -drop, -.62), (m, 1.02, .0), shade((WT, WTL)[i % 4 == 1], .97 + .04 * (i % 3)), .05); g.box((-m, -drop, -.02), (m, .22, .05), DK, .02); g.box((-m, .98, -.68), (m, 1.14, .05), ST, .03); g.box((-m - .17, -drop, -.7), (-m + .17, H, .08), ST, .05); g.box((-m, H - .72, -.62), (m, H, .02), STD, .04)
    k = max(1, round(L / 2.2)); [g.box((-m + L * a / k - .07, 1.12, -.42), (-m + L * a / k + .07, H - .7, -.22), DK, .02) for a in range(1, k)]
    glass and g.quad([(-m + .17, 1.14, -.33), (m - .17, 1.14, -.33), (m - .17, H - .72, -.33), (-m + .17, H - .72, -.33)], 'Glass#b4c0c2')
def bw(g, L, i=0, H=5., drop=.4, rib=True):
    """耐火磚牆：大塊錯縫、灰鋼立柱與壓頂。"""
    m = L / 2; g.box((-m + .012, -drop, -.7), (m - .012, H - .3, -.16), BKX, 0); n = max(2, round((H - .6) / 1.15)); h = (H - .62) / n
    for r in range(n):
        k = max(1, round(L / 1.9)); o = .5 * ((r + i) % 2); X = [0, *[(a + o) / k for a in range(0 if o else 1, k)], 1]
        for a, b in zip(X, X[1:]): j = (i * 7 + r * 5 + int(a * k * 3)) % 9; g.box((-m + a * L + .02, .3 + r * h + .02, -.3), (-m + b * L - .02, .3 + (r + 1) * h - .02, -.05 - .025 * (j % 3)), WT if j == 4 and r > 0 else shade((BK, BKL)[j % 4 == 0], .92 + .035 * (j % 5)), .035)
    g.box((-m, -drop, -.3), (m, .32, .0), DKL, .03); g.box((-m, H - .34, -.85), (m, H, .04), ST, .04); rib and g.box((-m - .17, -drop, -.4), (-m + .17, H + .04, .08), STD, .03)
def rail(g, L, i=0, drop=.3, H=1.15):
    m = L / 2; g.box((-m, -drop, -.3), (m, .34, .0), shade(WT, .95 + .04 * (i % 2)), .04); [g.box((-m + a * L - .05, .3, -.2), (-m + a * L + .05, H, -.1), STD, .01) for a in (.02, .5, .98)]; g.box((-m, H - .1, -.24), (m, H, -.06), YEL, .02); g.box((-m, .66, -.18), (m, .74, -.12), ST, .01)
def hallw(g, L, i=0, H=10., drop=.3):
    """車間高牆：磚腰、灰鋼柱、上段霧面窗帶。"""
    bw(g, L, i, 3.4, drop, False); m = L / 2; g.box((-m, 3.3, -.6), (m, H, -.3), shade(STD, .98 + .05 * (i % 3)), .02); g.box((-m + .3, 3.7, -.34), (m - .1, 6.0, -.2), shade(ST, .95 + .05 * ((i * 2) % 3)), .03); g.box((-m + .3, 6.4, -.34), (m - .1, H - .8, -.24), 'Mirror#797d7c' if i % 4 else 'Mirror#666b6b', 0); [g.box((-m + .3 + (L - .4) * q / 3 - .05, 6.4, -.3), (-m + .3 + (L - .4) * q / 3 + .05, H - .8, -.18), DK, 0) for q in range(4)]; g.box((-m - .22, -drop, -.4), (-m + .22, H, .1), ST, .05); g.box((-m, H - .2, -.7), (m, H + .1, .13), DK, .03)
def portal(g, W, z, nw=3.7, H=5.5, sign=None, face=1, d=.7):
    c = W / 2; [g.box((c + s * (nw + .65) - .65, -.2, z - d), (c + s * (nw + .65) + .65, H + .9, z + d), WT, .09) for s in (-1, 1)]; [g.box((c + s * (nw + .65) - .71, y, z - d - .06), (c + s * (nw + .65) + .71, y + .36, z + d + .06), ST, .04) for s in (-1, 1) for y in (.3, H - .9)]; g.box((c - nw - 1.36, H, z - d * .92), (c + nw + 1.36, H + 1.1, z + d * .92), BK, .07); g.box((c - nw - 1.45, H + 1.08, z - d - .1), (c + nw + 1.45, H + 1.34, z + d + .1), STD, .04)
    if sign: q = z + face * (d * .92 + .05); g.box((c - 1.8, H + .2, min(z, q)), (c + 1.8, H + .92, max(z, q)), DK, .03); g.decal(sign, (c, H + .56, q), 3.1 if sign == 'gate' else 2.4, .62, 'Decal#ffffff', 's' if face > 0 else 'n')
def ends(g, p, n, s, fn=bw, nw=3.7, **k):
    W, D = p.W, p.D; c = W / 2; e = nw + 1.3; [run(g, q, 4., fn, **k) for q in ([(0, 0.85), (c - e, 0.85)], [(c + e, 0.85), (W, 0.85)], [(W, D - 0.85), (c + e, D - 0.85)], [(c - e, D - 0.85), (0, D - 0.85)])]; portal(g, W, .75, nw, 5.5, n, -1); portal(g, W, D - .75, nw, 5.5, s, 1)
def lamp(g, x, y, z, s=1.): g.box((x - .3 * s, y, z - .1 * s), (x + .3 * s, y + .22 * s, z + .1 * s), DK, .02); g.box((x - .26 * s, y - .02, z - .12 * s), (x + .26 * s, y + .15 * s, z + .12 * s), 'Lamp#e8ece6', .01)
# ---------- 掩體與道具 ----------
def fixture(g, r, i=0):
    """夾具塔座 5×4×3.2：陶白底座、四根夾柱、中段空心夾口。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .34, d), DK, .05); g.box((.1, .3, .1), (w - .1, 1.25, d - .1), WT, .09); g.box((0, 2.62, 0), (w, 3.2, d), ST, .08); g.box((1.05, 1.2, .8), (w - 1.05, 2.66, d - .8), BKD, .03)
    [g.box((a - .34, 1.2, b - .34), (a + .34, 2.66, b + .34), STL, .06) for a in (.55, w - .55) for b in (.55, d - .55)]; [g.lathe((w / 2 + s * .9, 1.93, zz), (0, 0, f), [(0, .42), (.34, .42), (.42, .3), (.42, .01)], [ST, IRL, IRD], 18, (False, True)) for s in (-1, 1) for zz, f in ((d - .82, 1), (.82, -1))]; [g.box((.4, y, zz), (w - .4, y + .16, zz + .05), DKL, .01) for y in (.55,) for zz in (.06, d - .11)]; g.decal(('n1', 'n2')[i], (w / 2, 2.92, d + .002), .44, .44); g.decal(('n1', 'n2')[i], (w / 2, 2.92, -.002), .44, .44, 'Decal#ffffff', 'n'); g.decal('streak', (w - 1.3, 2.86, d + .003), 1.2, .6); [g.box((a, .34, d / 2 - .8), (b, 1.0, d / 2 + .8), BK, .04) for a, b in ((.03, .2), (w - .2, w - .03))]; g.pop()
def presslow(g, r, i=0):
    """壓模座 4×2×.95。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .26, d), DK, .04); g.box((.08, .24, .08), (w - .08, .72, d - .08), (WT, WTL)[i], .06); g.box((0, .7, 0), (w, .84, d), ST, .04); [g.box((a - .62, .82, .3), (a + .62, .95, d - .3), BKD, .04) for a in (.85, w - .85)]; g.box((w / 2 - .3, .82, .2), (w / 2 + .3, .95, d - .2), DKL, .03); [g.box((a, .34, zz), (a + .5, .62, zz + .06), BK, .02) for a in (.5, w - 1.0) for zz in (.04, d - .1)]; g.pop()
def mould(g, x, z, y=0, ry=0, s=1., k=0):
    """鑄模：上下砂箱、半圓型腔、耳軸。"""
    g.push(tr(x, y, z) @ rot('Y', ry) @ scl(s, s, s)); w, d, h = 1.6, 1.15, 1.0; m = (BK, WT, BKD, ST)[k % 4]; [g.box((a - .16, -.24, -d), (a + .16, .22, d), 'Paint#6b5a4b', .02) for a in (-1.0, 1.0)]; g.box((-w, .2, -d), (w, .2 + h, d), m, .07); g.box((-w - .1, .2 + h - .16, -d - .1), (w + .1, .2 + h, d + .1), STD, .02)
    if k % 3: g.box((-w, .22 + h, -d), (w, .2 + 2 * h, d), shade(m, .93), .07); g.box((-w - .1, .2 + h + .02, -d - .1), (w + .1, .36 + h, d + .1), ST, .02); [g.cyl((q * w, .2 + h * 1.55, 0), (q * (w + .3), .2 + h * 1.55, 0), .15, IRL, 12, .02) for q in (-1, 1)]; g.lathe((0, .2 + 2 * h, 0), (0, 1, 0), [(0, .34), (.1, .34), (.1, .22), (.02, .2)], [DK, DK, FLX], 14, (False, True))
    else: P = [(.95 * math.cos(t), .2 + h - .0 - .62 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]; g.box((-1.15, .2 + h - .01, -.78), (1.15, .2 + h + .03, .78), WTL, .01); [g.quad([(a[0], .24 + h, -.55 + .0), (b[0], .24 + h, -.55), (b[0], .24 + h, .55), (a[0], .24 + h, .55)], shade(BKX, .55 + .9 * abs((a[0] + b[0]) / 2))) for a, b in zip(P, P[1:])]
    [g.box((q * (w + .0) - .04, .45, -.3), (q * (w + .0) + .04, .85, .3), YEL if k % 4 == 1 else DKL, .02) for q in (-1, 1)]; g.pop()
def wheelset(g, x, y, z, ry=0, m=IR):
    """空輪對：兩輪一軸，y 為軸心高。"""
    g.at(x, y, z, ry); g.cyl((-1.05, 0, 0), (1.05, 0, 0), .1, IRL, 12); [g.lathe((s * .72, 0, 0), (s, 0, 0), [(-.02, .5), (.03, .5), (.04, .44), (.16, .43), (.16, .33), (.09, .3), (.09, .17), (.2, .16), (.2, .01)], [m, m, IRL, m, IRD, IRD, m, m], 24, (True, False)) for s in (-1, 1)]; [g.box((s * 1.0 - .14, -.16, -.18), (s * 1.0 + .14, .18, .18), DK, .03) for s in (-1, 1)]; g.pop()
def bogie(g, x, y, z, ry=0):
    g.at(x, y, z, ry); [wheelset(g, 0, .5, q) for q in (-1.15, 1.15)]; [g.extrude([(-1.9, .5), (-1.4, .35), (1.4, .35), (1.9, .5), (1.9, .72), (1.0, .95), (-1.0, .95), (-1.9, .72)], s * 1.14 - .09, s * 1.14 + .09, DKL, 'x', .02) for s in (-1, 1)]; g.box((-1.2, .62, -.3), (1.2, .92, .3), STD, .04); [g.lathe((s * .85, .9, 0), (0, 1, 0), [(0, .2), (.26, .2)], IRD, 12) for s in (-1, 1)]; g.pop()
def carbody(g, L=20., W=2.9, H=3.1):
    """整節貨客車身，原點在車底中心，沿 z。暖灰低彩度，車底有梁、箱、風缸。"""
    w, l = W / 2, L / 2; P = lambda z: [(-w, 0, z), (w, 0, z), (w, H * .82, z), (w * .82, H, z), (-w * .82, H, z), (-w, H * .82, z)]; g.loft([P(l)[::1], P(-l)[::1]], CAR); g.box((-w - .04, .18, -l + .02), (w + .04, .5, l - .02), CARD, .02); g.box((-w * .8, H - .02, -l + .4), (w * .8, H + .1, l - .4), CARL, .03)
    for s in (-1, 1):
        [g.box((min(s * w, s * (w + .03)), 1.25, z - .62), (max(s * w, s * (w + .03)), 2.1, z + .62), DK if (k * 3 + s) % 5 else 'Mirror#767a78', .02) for k, z in enumerate(np.linspace(-l + 3.6, l - 3.6, 8))]; [g.box((min(s * w, s * (w + .05)), .5, z - .55), (max(s * w, s * (w + .05)), 2.35, z + .55), CARL, .03) for z in (-l + 1.6, l - 1.6)]; [g.box((min(s * w, s * (w + .025)), 2.32, a), (max(s * w, s * (w + .025)), 2.42, b), WTD, 0) for a, b in ((-l + .1, l - .1),)]
    [g.box((q - .12, -.34, -l + .3), (q + .12, .02, l - .3), DK, .02) for q in (-.7, .7)]; [g.box((-w + .1, -.26, z - .1), (w - .1, .02, z + .1), STD, .01) for z in np.linspace(-l + .8, l - .8, 11)]; [g.box((s * .95 - .34, -.75, z - 1.0), (s * .95 + .34, -.2, z + 1.0), (ST, STD)[k % 2], .05) for k, (s, z) in enumerate(((-1, -3.6), (1, -2.4), (-1, .4), (1, 3.4)))]; [g.cyl((s * .3, -.5, z - 1.1), (s * .3, -.5, z + 1.1), .22, STL, 12, .04) for s, z in ((1, 1.0), (-1, 3.2))]; [g.box((-.18, -.28, q * l - (.1 if q > 0 else .5)), (.18, .06, q * l + (.5 if q > 0 else .1)), IRD, .03) for q in (-1, 1)]
def dial(g, x, y, z, n='s', r=.42):
    v = dict(s=(0, 0, 1), n=(0, 0, -1), e=(1, 0, 0), w=(-1, 0, 0))[n]; g.lathe((x, y, z), v, [(0, r + .08), (.09, r + .08), (.1, r), (.06, r - .02), (.06, .01)], [ST, ST, DK, WTL], 24, (False, True)); q = V((x, y, z)) + V(v) * .068; g.decal('dial', tuple(q), r * 1.6, r * 1.6, 'Decal#ffffff', n)
def slinghook(g, x, y0, y1, z): g.cyl((x, y1, z), (x, y0 + .6, z), .05, IRD, 6); g.box((x - .22, y0 + .2, z - .16), (x + .22, y0 + .7, z + .16), ST, .04); g.lathe((x, y0 + .22, z), (0, -1, 0), [(0, .08), (.22, .07), (.3, .02)], IRL, 8)
def rack(g, x, z, y=0, ry=0): g.at(x, y, z, ry); [g.box((a - .05, -.22, b - .045), (a + .05, 1.9, b + .045), ST, .012) for a in (-1.47, 0, 1.47) for b in (-.37, .37)]; [g.beam((a, .35, -.37), (a, .92, .37), .03, .05, STD) or g.beam((a, 1.72, -.37), (a, 1.14, .37), .03, .05, STD) for a in (-1.47, 1.47)]; [g.box((-1.5, h, -.45), (1.5, h + .07, .45), STD, .01) for h in (.18, 1.0, 1.8)]; shelfgoods(g, (STL, BKD, WTD, YEL), .7, .25, 1.07, int(abs(x) + abs(z)) % 5); g.pop()
WC = (ST, WTD, BKD)
# ---------- 地標與井 ----------
def castring(g, cx=40., cy=37., cz=-13., R=14., r=10.4):
    """半截鑄環：約 215° 的厚環，一端斷面參差，偏向東側；橫跨鑄井的龍門吊梁。"""
    a0, a1 = math.radians(158), math.radians(-62); n = 26; T = np.linspace(a0, a1, n + 1); c = lambda t, q: (cx + q * math.cos(t), cy + q * math.sin(t)); rot_ = lambda P: [(x, y, cz + d + (x - cx) * .22) for x, y, d in P]; S = lambda t, k=0: rot_([(*c(t, r), 1.9), (*c(t, R - .7), 2.3), (*c(t, R), 1.5), (*c(t, R), -1.5), (*c(t, R - .7), -2.3), (*c(t, r), -1.9)])
    for i, (u, v) in enumerate(zip(T, T[1:])): g.loft([S(u), S(v)], shade((WT, WTL, WT, WTD)[i % 4], .96), (i == 0, i == n - 1), True); i % 4 == 2 and g.loft([rot_([(*c(q, r - .3), 2.2), (*c(q, R + .4), 2.6), (*c(q, R + .4), -2.6), (*c(q, r - .3), -2.2)]) for q in (u, u + (v - u) * .42)], ST)
    for t, k in ((a0 + .05, 3), (a1 - .05, 4)): [g.beam((*c(t, r + .6 + j * .8), cz + (c(t, r)[0] - cx) * .22), (*c(t + (.09 if t > 0 else -.09) * (1 + j % 2), r + .7 + j * .8), cz + (c(t, r)[0] - cx) * .22), .5, 1.6, BKD, .08) for j in range(k)]
    [g.cyl((x, 56.6, cz + (x - cx) * .22), (x, cy + math.sqrt(R * R - (x - cx) ** 2) - .5, cz + (x - cx) * .22), .22, DK, 8) for x in (33.5, 40, 46.5)]; [g.box((x - .9, cy + math.sqrt(R * R - (x - cx) ** 2) - .9, cz + (x - cx) * .22 - 2.7), (x + .9, cy + math.sqrt(R * R - (x - cx) ** 2) + .8, cz + (x - cx) * .22 + 2.7), ST, .1) for x in (33.5, 40, 46.5)]
    for z in (-15.6, -10.4): g.box((-21.6, 56.4, z - .8), (85.6, 59.0, z + .8), ST, .1)
    [g.box((x - 1.5, 54.6, -21.6), (x + 1.5, 56.6, -2.2), STD, .1) for x in (-20.2, 84.2)]
    [g.box((x - .5, 56.8, -15), (x + .5, 58.4, -11), STD, .05) for x in np.linspace(-14, 78, 9)]; g.box((29, 55.0, -17), (51, 56.5, -9), DKL, .15); g.box((36, 58.9, -16.6), (44, 62.4, -9.4), BK, .15); g.box((35.7, 62.3, -17), (44.3, 62.9, -9), STD, .08)
    for x, s in ((-20, -1), (84, 1)): [g.beam((x + s * 5, -8, z), (x + s * .4, 57, z * .62 - 5), 2.1, 2.4, ST, .1) for z in (-24, 2)]; [g.beam((x + s * (5 - y * .075), y, -23.4 + y * .1), (x + s * (5 - y * .075), y + 2, 1.4 - y * .1), .7, .9, STD, .05) for y in (12, 26, 40)]
def casing(g):
    """井殼：北、東、西三面的磚造鑄井內壁，南面敞開。往下 28 m，往上 26 m。"""
    Q = [(-21, 60), (-21, -10), (3, -36), (53, -36), (77, -10), (77, 60)]
    def pan(g, L, i=0):
        m = L / 2; Y = (-28, -14, -2, 11, 24); g.box((-m, -28, -2.6), (m, 26, -1.0), BKX, 0)
        for r, (a, b) in enumerate(zip(Y, Y[1:])): j = (i * 3 + r * 5) % 7; ym = (a + b - .6) / 2; [g.box((x0, y0, -1.2), (x1, y1, -.35 - .05 * ((i + r + q) % 3)), WTD if (i * 5 + r * 3 + q) % 13 == 4 else shade((BKD, BK, BK, BKL)[r], .88 + .035 * ((j + q * 2) % 5)), .1) for q, (x0, x1, y0, y1) in enumerate(((-m + .5, .1 + (i % 3 - 1) * .9 - .04, a + .3, ym - .04), (.1 + (i % 3 - 1) * .9 + .04, m - .3, a + .3, ym - .04), (-m + .5, -.4 + (i % 2) * 1.6 - .04, ym + .04, b - .9), (-.4 + (i % 2) * 1.6 + .04, m - .3, ym + .04, b - .9)))]; g.box((-m, b - .9, -1.4), (m, b + .3, .25), (STD, DKL, DKL, ST)[r], .08)
        for r, y in ((1, -11), (2, 1.2), (3, 14)):
            if (i + r) % 3 == 1: g.box((-2.3, y, -.7), (2.3, y + 5.6, .1), WTD, .14); g.box((-1.7, y + .5, -.2), (1.7, y + 5.0, .2), DK, .08); [g.box((-1.4, y + 1.2 + 1.2 * k, .18), (1.4, y + 1.5 + 1.2 * k, .28), STD, .03) for k in range(3)]
        g.box((-m - .6, -28, -1.6), (-m + .6, 27.4, .7), ST, .1); g.box((-m, 24, -3.2), (m, 26.2, .5), WTD, .12); [g.box((-m + .2 + L * q / 3 - .08, 26.2, .0), (-m + .2 + L * q / 3 + .08, 27.4, .2), STD, 0) for q in range(3)]; g.box((-m, 27.3, -.02), (m, 27.5, .22), YEL, .0)
    run(g, Q, 9., pan); g.quad([(-30, -28, 66), (86, -28, 66), (86, -28, -44), (-30, -28, -44)], 'Paint#403a37'); g.box((-21, -28, 56.4), (77, -.6, 58.2), BKX, 0); [g.beam((28 + 26 * math.cos(t), -1.4, 28 + 26 * math.sin(t)), (28 + 50 * math.cos(t), -5.2, 28 + 48 * math.sin(t)), 1.4, 1.8, STD, .08) for t in np.radians((180, 200, 222, 248, 270, 292, 318, 340, 360, 158, 22))]
    for z0, z1 in ((-24, -23),): pass
    for y in (-20, -9): [g.box((q - .4, y, -34.7), (q + .4, y + .3, -34.4), 'Lamp#cfd6d2', 0) for q in np.arange(8, 52, 9)]
def land(g, o):
    X = lambda x0, z0, x1, z1: [(x - o[0], z - o[1]) for x, z in rect(x0, z0, x1, z1)]; H = [X(-21, -36, 77, 57.6), X(7, 74, 49, 165.9), X(8, 166.1, 48, 272)]; ground(g, X(-190, -170, 246, 500), 'Conc#9a9189', [(X(-60, z, 120, z + .5), 'Conc#857c75') for z in (110, 190, 300, 390)] + [(X(x, 60, x + 8, 420), 'Conc#877f79') for x in (-34, 74)] + [([(a - o[0], b - o[1]) for a, b in blob(x, z, a_, b_, k)], 'Conc#8b827a') for k, (x, z, a_, b_) in enumerate(((-60, 120, 20, 12), (100, 210, 24, 16), (-50, 320, 22, 18)))], y=-.42, holes=H, step=30); g.tint = []; g.quad([(q - o[0], -5.6, z - o[1]) for q, z in ((5, 273), (51, 273), (51, 73), (5, 73))], BKX)
def works(g):
    """廠區：兩側停爐廠房、鋸齒屋頂、矮煙囪（都比鑄環低）。"""
    r = np.random.default_rng(4)
    for k, (x, z, w, d, h) in enumerate(((-34, 92, 26, 40, 13), (86, 98, 30, 44, 15), (-40, 150, 30, 46, 11), (90, 168, 28, 60, 12), (-36, 220, 26, 56, 14), (88, 246, 30, 50, 10), (-34, 300, 28, 60, 11), (84, 318, 26, 56, 13), (-70, 40, 40, 60, 16), (126, 40, 40, 64, 15))):
        g.box((x - w / 2, -.6, z - d / 2), (x + w / 2, h, z + d / 2), shade((BKD, 'Conc#a39a91', BK)[k % 3], .98), .15, 'b'); n = max(3, round(d / 9)); s = 1 if x < 28 else -1
        for i in range(n): a, b = z - d / 2 + d * i / n, z - d / 2 + d * (i + 1) / n; g.extrude([(x - w / 2 + .2, h), (x + w / 2 - .2, h), (x + w / 2 - .2, h + .5), (x - w / 2 + .2, h + .5)], a, b, STD, 'z') if False else g.loft([[(q, h - .1, a), (q, h + 3.2, a + .5), (q, h - .1, b)][::sg] for q, sg in ((x - w / 2 + .3, 1), (x + w / 2 - .3, 1))], (STD, DKL)[(i + k) % 2])
        xi = x + s * w / 2; [g.box((xi - .12, 2.2, z - d / 2 + d * (i + .5) / n - 1.5), (xi + .12, h - 2.4, z - d / 2 + d * (i + .5) / n + 1.5), 'Mirror#6f7370' if (i + k) % 3 else DK, 0) for i in range(n)]; g.box((min(xi, xi + s * .3), h - 1.2, z - d / 2), (max(xi, xi + s * .3), h - .4, z + d / 2), ST, 0)
        if k in (0, 3, 5, 8): g.lathe((x - s * 6, h, z + d * .3), (0, 1, 0), [(0, 2.2), (11, 1.6), (11.2, 1.9), (12.2, 1.9), (12.2, 1.3)], [BK, STD, STD, STD], 16, (False, True))
def scenery(p, o, lod=1):
    SW = shared(p); T = lambda f, *a: (lambda g: (g.push(tr(-o[0], 0, -o[1])), f(g), g.pop(), g)[-1])(G()); p.put(T(castring), 'Landmark_CastRing', SW, grad=(20, 60, .9, 1.05)); p.put(T(casing), 'FoundryShaft', SW, grad=(-26, 16, .5, 1.05)); p.put(T(works), 'Works', SW, grad=(0, 14, .84, 1.04)); g = G(); land(g, o); p.put(g, 'Ground_Outer', SW); g = G(); hills(g, 28 - o[0], 150 - o[1], 300, 42, ['LeafD#a7afaf', 'LeafD#b5bcbb', 'LeafD#c0c6c4'], -3, 56, 9, rough=.7); p.put(g, 'FarHills', SW); skydome(p, (28 - o[0], 0, 150 - o[1]), SW, R=440)
