"""11 山口總調度場：風化米灰、暗橄欖、稻草黃；六座出線塔與山脊。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
F = {"id": "dispatch", "name": "山口總調度場", "size": [76, 64], "cut": 10, "p": [38, 56], "out": [61, 53], "obj": [[12, 32], [64, 29]], "e": [[38, 10]], "wall": [[6, 20, 5, 5], [65, 39, 5, 5]], "low": [[19, 43, 6, 2], [51, 19, 6, 2]], "air": [[15, 15], [60, 14], [59, 47], [17, 48]]}
SIZE = dict(Room=(76, 64), D=(16, 18), C=(48, 100), B=(44, 120), B2=(44, 120), A=(34, 106)); OFF = offsets(SIZE, 38)
CRAG, MOSS = [f'Crag#{c}' for c in ('8f9189', '9b9587', '838781', 'a39c8d', '8a8b7f')], 'LeafD#858a68'   # 山壁：同一張石材放大三倍，逐塊換色
CO, COL_, COD, COX = 'Conc#b5ad9c', 'Conc#c4bdac', 'Conc#99917f', 'Conc#7b7466'; OL, OLL, OLD = 'Paint#5b6150', 'Paint#747a64', 'Paint#42473b'; SW_, SWL, SWD = 'Paint#c2a45c', 'Paint#d2b878', 'Paint#94804c'; FL, FLL, FLD, FLX = 'Deck#a19a8b', 'Deck#b0a999', 'Deck#878071', 'Deck#6d675b'; IR, IRL, IRD = 'Metal#77756c', 'Metal#94928a', 'Metal#54534c'; TIM, TIMD = 'Wood#7d705e', 'Wood#5f5547'; RK, RKL, RKD = 'Stone#8c8a80', 'Stone#a09d92', 'Stone#6e6d65'; CAR, CARL = 'Paint#aaa38f', 'Paint#c2bba6'; YEL = SW_
def setup(T, extra=()):
    n = lambda t, w=230: (w, 60, d_text(t, '#e6dfcb', bold=2, pad=.08)); q = lambda t: (110, 110, d_text(t, '#4a4a3e', '#c4bdac', .12, 2, .1)); b = lambda t: (120, 160, d_text(t, '#4a4a3e', None, .04, 3, .12))
    I = BASE + [('gate', *n('山口總調度場', 340)), ('hump', *n('六線匯流坪', 260)), ('link', *n('山口聯絡橋', 260)), ('snow', *n('雪崩防護廊', 260)), ('cars', *n('避難列車廊', 260)), ('last', *n('末車 往外線')), ('sw1', *n('西轉轍室')), ('sw2', *n('東轉轍室'))] + [(f'n{i + 1}', *q(t)) for i, t in enumerate('一二三四五六')] + [(f't{i + 1}', *b(t)) for i, t in enumerate('一二三四五六')] + [('board', 280, 180, d_text('發車\n末車 等到最後一位\n其他班次 已走', '#d9c890', '#3b4036', .08, 1, .05, border='#747a64')), ('names', 150, 170, d_text('車上名單\n陳家 四口\n阿婆 帶貓\n司機 留到最後', '#4a4a3e', '#d9d2bf', .08, 0, .05)), ('carno', 150, 50, d_text('末 〇一', '#4a4a3e', None, .06, 2, .08))]
    library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Conc', 'Stone', 'Crag', 'Wood', 'City', 'Glass'] + list(extra), decal_atlas(T, I), sky('#7f9db3', '#cdd8dc', '#e8ebe8', seed=113, cover=.62, low='#a9b6bb'))
# ---------- 牆 ----------
def stonewall(g, L, i=0, H=3.6, drop=.4):
    """路塹擋牆：米灰混凝土板、暗橄欖壓頂與護欄。"""
    m = L / 2; g.box((-m, -drop, -.8), (m, H - .3, -.2), COX, 0); k = max(1, round(L / 2.1))
    for a in range(k): x0, x1 = -m + L * a / k + .02, -m + L * (a + 1) / k - .02; [g.box((x0, y0, -.3), (x1, y1, -.05 - .025 * ((a + i + j) % 3)), shade((CO, COL_)[(a * 3 + i + j) % 5 == 0], .94 + .04 * ((a + i * 2 + j) % 4)), .035) for j, (y0, y1) in enumerate(((.3, H * .52), (H * .52 + .04, H - .32)))]
    g.box((-m, -drop, -.3), (m, .28, .0), COD, .03); g.box((-m, H - .34, -.9), (m, H, .04), OL, .04); g.box((-m - .13, -drop, -.34), (-m + .13, H - .02, .04), COD, .04); i % 3 == 1 and g.decal('streak', (0, H - .75, -.02), 1.1, .9)
def rail(g, L, i=0, drop=.3, H=1.15):
    m = L / 2; g.box((-m, -drop, -.28), (m, .3, .0), shade(CO, .95 + .04 * (i % 2)), .04); [g.box((-m + a * L - .05, .25, -.19), (-m + a * L + .05, H, -.09), OLD, .01) for a in (.02, .5, .98)]; g.box((-m, H - .1, -.23), (m, H, -.05), OL, .02); g.box((-m, .68, -.17), (m, .75, -.11), OLL, .01)
def portal(g, W, z, nw=3.7, H=5.5, sign=None, face=1, d=.6):
    c = W / 2; [g.box((c + s * (nw + .5) - .5, -.2, z - d), (c + s * (nw + .5) + .5, H + .7, z + d), COL_, .08) for s in (-1, 1)]; [g.box((c + s * (nw + .5) - .56, y, z - d - .05), (c + s * (nw + .5) + .56, y + .4, z + d + .05), OL, .04) for s in (-1, 1) for y in (.2, H - .9)]; g.box((c - nw - 1.1, H, z - d * .9), (c + nw + 1.1, H + .95, z + d * .9), OL, .06); g.box((c - nw - 1.5, H + .93, z - d - .45), (c + nw + 1.5, H + 1.15, z + d + .45), COD, .04)
    if sign: q = z + face * (d * .9 + .05); g.box((c - 1.8, H + .12, min(z, q)), (c + 1.8, H + .82, max(z, q)), OLD, .03); g.decal(sign, (c, H + .47, q), 2.6 if sign != 'gate' else 3.3, .6, 'Decal#ffffff', 's' if face > 0 else 'n')
def ends(g, p, n, s, fn=stonewall, nw=3.7, **k):
    W, D = p.W, p.D; c = W / 2; e = nw + 1.; [run(g, q, 4., fn, **k) for q in ([(0, 0.9), (c - e, 0.9)], [(c + e, 0.9), (W, 0.9)], [(W, D - 0.9), (c + e, D - 0.9)], [(c - e, D - 0.9), (0, D - 0.9)])]; portal(g, W, .65, nw, 5.5, n, -1); portal(g, W, D - .65, nw, 5.5, s, 1)
def lamp(g, x, y, z, s=1., m='LampWarm#ffdca6'): g.box((x - .22 * s, y, z - .1 * s), (x + .22 * s, y + .26 * s, z + .1 * s), OLD, .02); g.box((x - .18 * s, y + .03, z - .12 * s), (x + .18 * s, y + .2 * s, z + .12 * s), m, .01)
def yardlamp(g, x, z, y=0, ry=0, H=7.4): g.at(x, y, z, ry); g.box((-.24, -.1, -.24), (.24, .6, .24), COD, .04); g.cyl((0, .5, 0), (0, H, 0), .09, OL, 8); g.box((-.08, H - .1, -.1), (.08, H + .06, 1.5), OL, .02); g.box((-.2, H - .2, .9), (.2, H, 1.6), OLD, .03); g.box((-.16, H - .23, .96), (.16, H - .19, 1.54), 'Paint#e2dac4', 0); g.pop()
def rails(x, z0, z1, m='Deck#5f574c', mh='Metal#45443f', g=1.435): return [(rect(x + s * g / 2 - .16, z0, x + s * g / 2 + .16, z1), m) for s in (-1, 1)] + [(rect(x + s * g / 2 - .045, z0, x + s * g / 2 + .045, z1), mh) for s in (-1, 1)]
def sleepers(x, z, n=5, m=TIMD, w=2.5): return [(rect(x - w / 2, z + .62 * k, x + w / 2, z + .62 * k + .26), shade(m, .92 + .05 * (k % 3))) for k in range(n)]
# ---------- 掩體與道具 ----------
def switchroom(g, r, i=0):
    """邊線轉轍室 5×5×3.2。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .3, d), COX, .04); g.box((.17, .28, .17), (w - .17, 1.15, d - .17), CO, .05); g.box((.2, 1.1, .2), (w - .2, 2.78, d - .2), COL_, .04); g.box((0, 2.74, 0), (w, 2.96, d), OL, .05); g.box((.25, 2.94, .25), (w - .25, 3.2, d - .25), OLD, .06); [g.box((a - .13, .28, b - .13), (a + .13, 2.76, b + .13), OL, .03) for a in (.18, w - .18) for b in (.18, d - .18)]
    for a, n, zz in ((d - .2, 's', 1), (.2, 'n', -1)): g.box((.7, 1.3, min(a, a + zz * .06)), (w - .7, 2.5, max(a, a + zz * .06)), OLD, .02); [g.box((.8 + 1.24 * k, 1.4, min(a, a + zz * .08)), (1.9 + 1.24 * k, 2.4, max(a, a + zz * .08)), 'Mirror#6b7273' if (k + i) % 3 else 'Paint#d8c792', .01) for k in range(3)]; g.decal(('sw1', 'sw2')[i], (w / 2, 2.62, a + zz * .012), 1.3, .3, 'Decal#4a4a3e', n)
    for a, s in ((.2, -1), (w - .2, 1)): b0, b1 = sorted((a, a + s * .06)); g.box((b0, .3, 1.7), (b1, 2.45, 2.8), OL, .02); g.box((b0, 1.5, 3.3), (b1, 2.3, 4.3), 'Mirror#6b7273', .01); g.box((min(a, a + s * .12), 1.25, 2.55), (max(a, a + s * .12), 1.33, 2.7), IRL, .01)
    g.pop()
def switchbox(g, r, i=0):
    """平躺的轉轍機箱 6×2×.95。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .16, d), COX, .03); g.box((.1, .14, .1), (w - .1, .5, d - .1), OLD, .04)
    for k in range(3): a = .1 + k * (w - .2) / 3; g.extrude([(a + .03, .46), (a + (w - .2) / 3 - .03, .46), (a + (w - .2) / 3 - .12, .95), (a + .12, .95)], .16, d - .16, (OL, OLL, OL)[(k + i) % 3], 'z', .05); [g.box((a + .4, .56, zz), (a + 1.4, .74, zz + .05), SWD if k == 1 else OLD, .01) for zz in (.12, d - .17)]
    [g.cyl((q, .3, d / 2), (q + s * .12, .3, d / 2), .24, IRD, 14, .02) for q, s in ((.12, -1), (w - .12, 1))]; g.pop()
def coach(g, L=18., lit=(), W=2.9, H=3.3, m=CAR, seed=0, under=True, name=None):
    """車廂，原點在軌面中心，沿 z。車底可看穿。"""
    w, l = W / 2, L / 2; P = lambda z: [(-w, 1.05, z), (w, 1.05, z), (w, H * .86 + .6, z), (w * .72, H + .6, z), (-w * .72, H + .6, z), (-w, H * .86 + .6, z)]; g.loft([P(l), P(-l)], m); g.box((-w * .74, H + .56, -l + .3), (w * .74, H + .74, l - .3), OLL, .03); g.box((-w - .03, 1.05, -l + .02), (w + .03, 1.42, l - .02), OL, .02); r = np.random.default_rng(seed)
    n = max(3, round(L / 2.1))
    for s in (-1, 1):
        g.box((min(s * w, s * (w + .03)), 2.0, -l + .25), (max(s * w, s * (w + .03)), 2.1, l - .25), SW_, 0)
        for k in range(n):
            z = -l + L * (k + .5) / n; d = k in (0, n - 1); a, b = sorted((s * (w - .02), s * (w + .045)))
            if d: g.box((a, 1.2, z - .5), (b, 3.25, z + .5), OLL, .02); g.box((b - .02, 2.3, z - .3), (b + (.012 if s > 0 else 0), 3.05, z + .3), 'Mirror#626a6a', .0) if s > 0 else g.box((a - .012, 2.3, z - .3), (a + .02, 3.05, z + .3), 'Mirror#626a6a', .0)
            else: g.box((a, 2.25, z - .62), (b, 3.1, z + .62), 'LampWarm#ffd592' if k in lit else ('Mirror#626a6a', 'Mirror#575e60', OLD)[int(r.random() * 2.4)], .02); g.box((a, 2.14, z - .72), (b + 0, 2.25, z + .72), CARL, .01)
    for q in (-1, 1): z = q * l; g.box((-.55, 1.25, min(z, z + q * .16)), (.55, 3.3, max(z, z + q * .16)), OLD, .03); [g.box((s * 1.0 - .28, 2.3, min(z, z + q * .04)), (s * 1.0 + .28, 3.0, max(z, z + q * .04)), 'Mirror#626a6a', .01) for s in (-1, 1)]; g.box((-.16, .8, min(z, z + q * .5)), (.16, 1.1, max(z, z + q * .5)), IRD, .03); [g.cyl((s * .85, 1.0, z), (s * .85, 1.0, z + q * .4), .16, IRD, 10, .02) for s in (-1, 1)]
    if under:
        [g.box((s * .72 - .1, .82, -l + .3), (s * .72 + .1, 1.08, l - .3), OLD, .01) for s in (-1, 1)]
        for zc in (-l + 3, l - 3): [g.extrude([(-1.5, .5), (-1.1, .36), (1.1, .36), (1.5, .5), (1.2, .82), (-1.2, .82)], s * 1.02 - .07, s * 1.02 + .07, OLD, 'x', .02) if False else g.box((s * 1.02 - .07, .38, zc - 1.6), (s * 1.02 + .07, .8, zc + 1.6), OLD, .04) for s in (-1, 1)]; [g.lathe((s * .72, .46, zc + q), (s, 0, 0), [(-.02, .46), (.04, .46), (.12, .4), (.12, .01)], IR, 16, (True, False)) for s in (-1, 1) for q in (-1.05, 1.05)]; [g.cyl((-.7, .46, zc + q), (.7, .46, zc + q), .08, IRD, 8) for q in (-1.05, 1.05)]
        [g.box((s * .62 - .36, .42, z - .8), (s * .62 + .36, .9, z + .8), (OL, OLL)[k % 2], .04) for k, (s, z) in enumerate(((-1, -1.4), (1, 1.2)))]
def sigbox(g, x, z, y=0, w=3.4, d=2.6, H=3.2, ry=0, i=0):
    """信號箱：混凝土座、橄欖門、線管。"""
    g.at(x, y, z, ry); g.box((-w / 2, -.1, -d / 2), (w / 2, .3, d / 2), COX, .04); g.box((-w / 2 + .1, .28, -d / 2 + .1), (w / 2 - .1, H - .3, d / 2 - .1), (CO, COL_)[i % 2], .05); g.box((-w / 2 - .08, H - .34, -d / 2 - .08), (w / 2 + .08, H, d / 2 + .08), OL, .05); n = max(1, round(w / 1.2)); q = (w - .5) / n
    for zz, f in ((d / 2 - .1, 1), (-d / 2 + .1, -1)): [g.box((-w / 2 + .25 + q * k + .04, .45, min(zz, zz + f * .07)), (-w / 2 + .25 + q * (k + 1) - .04, H - .55, max(zz, zz + f * .07)), (OL, OLL)[(k + i) % 2], .02) for k in range(n)]; [g.box((-w / 2 + .25 + q * (k + 1) - .22, 1.2, min(zz, zz + f * .12)), (-w / 2 + .25 + q * (k + 1) - .14, 1.5, max(zz, zz + f * .12)), IRL, .01) for k in range(n)]
    g.decal(f'n{i % 6 + 1}', (0, H - .17, d / 2 + .085), .26, .26); g.pop()
def bumper(g, x, z, y=0, ry=0): g.at(x, y, z, ry); g.box((-1.3, 0, -.5), (1.3, .9, .5), COD, .06); g.box((-1.5, .7, -.62), (1.5, 1.15, -.4), TIM, .04); [g.box((s * .75 - .2, .74, -.7), (s * .75 + .2, 1.1, -.6), SW_, .03) for s in (-1, 1)]; g.pop()
def rack(g, x, z, y=0, ry=0): g.at(x, y, z, ry); [g.box((a - .05, -.22, b - .045), (a + .05, 1.5, b + .045), OL, .012) for a in (-1.47, 0, 1.47) for b in (-.37, .37)]; [g.box((-1.5, h, -.45), (1.5, h + .07, .45), OLD, .01) for h in (.2, 1.4)]; [g.beam((-1.4, .4 + .16 * k, -.2 + .15 * (k % 3)), (1.4, .4 + .16 * k, -.2 + .15 * (k % 3)), .13, .13, (IR, TIM, IRL)[k % 3], .01) for k in range(5)]; g.pop()
def bench(g, x, z, y=0, ry=0): g.at(x, y, z, ry); [g.box((-1.1, .42, a), (1.1, .5, a + .13), TIM, .015) for a in (-.3, -.13, .04)]; g.box((-1.1, .62, -.42), (1.1, .9, -.34), TIM, .015); [g.box((s * .85 - .05, 0, -.42), (s * .85 + .05, .9 if False else .45, .2), OLD, .015) or g.box((s * .85 - .04, .4, -.44), (s * .85 + .04, .88, -.36), OLD, .01) for s in (-1, 1)]; g.pop()
WC = (OL, CO, SWD)
def canopy(g, x0, x1, z0, z1, y=4.6, post=None, n=None, m=OLL):
    """月臺雨棚：單柱、雙翼頂、天花木條。"""
    c = (x0 + x1) / 2 if post is None else post; n = n or max(2, round((z1 - z0) / 6) + 1)
    for z in np.linspace(z0 + .6, z1 - .6, n): g.box((c - .17, -.1, z - .17), (c + .17, y, z + .17), OL, .03); g.box((c - .3, -.1, z - .3), (c + .3, .5, z + .3), COD, .04); g.beam((c, y - .1, z), (x0 + .2, y + .42, z), .16, .24, OL, .02); g.beam((c, y - .1, z), (x1 - .2, y + .42, z), .16, .24, OL, .02)
    k = max(1, round((z1 - z0) / 4)); Z = np.linspace(z0, z1, k + 1)
    for i, (a, b) in enumerate(zip(Z, Z[1:])): [g.beam(((c + q) / 2, y + .32 + .02, (a + b) / 2 - (b - a) / 2 + .02), ((c + q) / 2, y + .34, (a + b) / 2 + (b - a) / 2 - .02), abs(q - c), .1, shade(m, .94 + .05 * ((i + (q > c)) % 3)), .0, (-(.26 if q > c else -.26) / abs(q - c) * 2 * .5, 1, 0)) for q in (x0, x1)]
# ---------- 地標與山口 ----------
TW = ((-66, -44, 34), (-30, -78, 45), (4, -96, 38), (74, -98, 50), (108, -76, 36), (142, -42, 43))
def outtower(g, x, z, H, k):
    """出線塔：收分混凝土塔身、橄欖色瞭望層、稻草黃號牌；高低不齊。"""
    P = lambda a, y: [(x - a, y, z - a * .9), (x + a, y, z - a * .9), (x + a, y, z + a * .9), (x - a, y, z + a * .9)][::-1]; a0 = 4.6; g.loft([P(a0 + 1.6, -14), P(a0 + 1, 2)], COX); g.loft([P(a0, 2), P(2.9, H * .72)], CO); g.box((x - 5.2, H * .72, z - 4.9), (x + 5.2, H * .72 + .8, z + 4.9), COD, .12); g.box((x - 4.5, H * .72 + .8, z - 4.2), (x + 4.5, H * .9, z + 4.2), OL, .12); g.box((x - 4.62, H * .76 + .8, z - 4.32), (x + 4.62, H * .76 + 2.4, z + 4.32), OLD, .05); [g.box((x + q - .1, H * .76 + .75, z - 4.4), (x + q + .1, H * .76 + 2.45, z + 4.4), OLL, 0) for q in np.linspace(-4.2, 4.2, 6)]
    g.box((x - 5.6, H * .9, z - 5.2), (x + 5.6, H * .9 + .7, z + 5.2), COL_, .12); g.box((x - 1.6, H * .9 + .6, z - 1.5), (x + 1.6, H * .97, z + 1.5), CO, .1); g.cyl((x, H * .97, z), (x, H + 1.5, z), .16, OLD, 6)
    [g.loft([[(x + s * t(2) - .5, 2, z + 4.3), (x + s * t(2) + .5, 2, z + 4.3), (x + s * t(2) + .5, 2, z + 3.6), (x + s * t(2) - .5, 2, z + 3.6)], [(x + s * 2.5 - .4, H * .72, z + 2.85), (x + s * 2.5 + .4, H * .72, z + 2.85), (x + s * 2.5 + .4, H * .72, z + 2.2), (x + s * 2.5 - .4, H * .72, z + 2.2)]], COL_) for s in (-1, 1) for t in (lambda y: 4.1,)]; yb = H * .5; g.box((x - 1.9, yb - 2.5, z + 3.2), (x + 1.9, yb + 2.5, z + 4.0), SWL, .08); g.decal(f't{k + 1}', (x, yb, z + 4.0), 2.9, 3.9)
def scenery(p, o, lod=1):
    SW = shared(p); T = lambda f, *a: (lambda g: (g.push(tr(-o[0], 0, -o[1])), f(g), g.pop(), g)[-1])(G())
    def towers(g): [outtower(g, *t, k) for k, t in enumerate(TW)]
    p.put(T(towers), 'Landmark_OutTowers', SW, grad=(0, 46, .86, 1.05))
    def back(g, P, h):   # 岩壁內襯：塊縫之間看到的是暗岩面而不是空洞
        for a, b in zip(P, P[1:]): L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; q = lambda p, y, e: (p[0] + dz * 9.5 + dx * e, y, p[1] - dx * 9.5 + dz * e); y1, y2 = h(*a) * .74, h(*b) * .74; f = [q(a, -3, -3), q(b, -3, 3), q(b, y2, 3), q(a, y1, -3)]; g.quad(f, 'Crag#6e6d65'); g.quad(f[::-1], 'Crag#6e6d65')
    def cliffs(g):
        back(g, [(-17, -46), (-13, -8), (-15, 40), (-10, 70), (6, 78), (12, 120), (10, 180), (11, 250), (15, 330), (14, 412)][::-1], lambda x, z: 15 + 7 * math.sin(z * .021) + (8 if z < 60 else 0)); back(g, [(97, -46), (93, -4), (96, 38), (92, 74), (72, 84), (66, 124), (66, 186), (66, 252), (62, 330), (63, 412)], lambda x, z: 11 + 6 * math.sin(z * .018 + 2) + (10 if z < 60 else 0))
        cliff(g, [(-17, -46), (-13, -8), (-15, 40), (-10, 70), (6, 78), (12, 120), (10, 180), (11, 250), (15, 330), (14, 412)][::-1], lambda x, z: 15 + 7 * math.sin(z * .021) + (8 if z < 60 else 0), RK, 5, 9, 4, .3, -3, 2.2, MOSS, 12, worn=CRAG, bush='LeafD#6d7553'); cliff(g, [(97, -46), (93, -4), (96, 38), (92, 74), (72, 84), (66, 124), (66, 186), (66, 252), (62, 330), (63, 412)], lambda x, z: 11 + 6 * math.sin(z * .018 + 2) + (10 if z < 60 else 0), RK, 6, 9, 4, .3, -3, 2.2, MOSS, 12, worn=CRAG, bush='LeafD#6d7553')
    p.put(T(cliffs), 'PassCliffs', SW, grad=(-2, 26, .82, 1.08)); g = G()   # 山脊
    r = np.random.default_rng(8); X = np.linspace(-330, 400, 74); Z = np.linspace(-150, -330, 16)
    H = lambda x, k: (26 + 46 * (1 - math.exp(-((x - 38) / 95) ** 2)) + 13 * math.sin(x * .045 + 1) + 8 * math.sin(x * .11)) * [0, .12, .26, .4, .54, .67, .8, .9, 1, .96, .86, .74, .6, .45, .3, .15][k] - 12 + (k > 0) * 9 * (r.random() - .5); Q = [[V((x - o[0] + 6 * (r.random() - .5), H(x, k), z - o[1] + 6 * (r.random() - .5))) for x in X] for k, z in enumerate(Z)]
    for i in range(len(Z) - 1):
        for j in range(len(X) - 1): a, b, c, d = Q[i][j], Q[i][j + 1], Q[i + 1][j + 1], Q[i + 1][j]; [g.add(t, [(0, 1, 2)], shade((RKD, RK, RKL)[min(2, int((t[0].y + 12) / 26))], .9 + .05 * ((i * 2 + j * 3 + q) % 5)), False) for q, t in enumerate(([a, b, c], [a, c, d]))]
    p.put(g, 'Ridge', SW, grad=(-10, 60, .9, 1.12)); g = G(); g.push(tr(-o[0], 0, -o[1]))   # 山口地面、出線軌、扇形軌道
    hol = [rect(16.2, 182.2, 59.8, 301.8)]; fan = [([(x0 - 1, 0), (x0 + 1, 0), (tx + 1.4, tz + 10), (tx - 1.4, tz + 10)], 'Conc#7f7969') for x0, (tx, tz, _) in zip((10, 21, 32, 44, 55, 66), TW)]; ground(g, rect(-330, -150, 400, 520), 'Conc#8f8b7c', [([(-190, -150), (260, -150), (120, 20), (-44, 20)], 'Conc#99937f')] + fan + [(blob(x, z, a, b, k), 'LeafD#7f8268') for k, (x, z, a, b) in enumerate(((-90, 60, 40, 60), (170, 70, 46, 60), (-70, 220, 40, 90), (150, 250, 50, 90), (-20, -60, 14, 10), (100, -60, 14, 10)))], y=-.3, holes=hol, step=34); g.tint = []; g.quad([(15, -6, 303), (61, -6, 303), (61, -6, 181), (15, -6, 181)], COX); g.pop(); p.put(g, 'PassGround', SW)
    skydome(p, (38 - o[0], 0, 160 - o[1]), SW, R=470)
