"""12 主爐日晷宮：象牙絕緣陶板、煙紫搪瓷、暗啞香檳金、深色細木；晷針橫跨天窗。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
F = {"id": "sundial", "name": "主爐日晷宮", "size": [62, 58], "cut": 12, "p": [31, 50], "out": [31, 53], "obj": [[31, 9], [49, 29]], "e": [[31, 17]], "wall": [[7, 24, 5, 6], [50, 32, 5, 6]], "low": [[16, 39, 5, 2], [41, 17, 5, 2]], "air": [[16, 25], [46, 25], [31, 31]]}
SIZE = dict(Room=(62, 58), D=(16, 18), C=(46, 94), B=(44, 112), B2=(44, 112), A=(36, 102)); OFF = offsets(SIZE, 31)
IV, IVL, IVD, IVX = 'Conc#dcd5c8', 'Conc#e9e3d7', 'Conc#bdb5a8', 'Conc#948c82'; PU, PUL, PUD = 'Paint#776583', 'Paint#93819d', 'Paint#574a66'; CH, CHL, CHD = 'Metal#a8946f', 'Metal#bdaa86', 'Metal#7f6f54'; WD, WDL, WDD = 'Wood#5e4a3f', 'Wood#77604f', 'Wood#44352e'; FL, FLL, FLD, FLX = 'Tile#bbb5ac', 'Tile#c9c3b9', 'Tile#9b958d', 'Tile#7c766f'; INK_ = 'Paint#3c3642'
def setup(T, extra=()):
    n = lambda t, w=230: (w, 60, d_text(t, '#e6d9bd', bold=2, pad=.08)); q = lambda t: (110, 110, d_text(t, '#4a3d48', '#cfc4b0', .1, 2, .1))
    I = BASE + [('gate', *n('主爐日晷宮', 300)), ('court', *n('值班中庭')), ('hall', *n('停爐議廊')), ('fin', *n('冷卻片地下廊', 270)), ('street', *n('萬戶配電街', 260)), ('duty', *n('值班室')), ('maint', *n('維修接點')), ('n1', *q('甲')), ('n2', *q('乙')), ('n3', *q('丙'))] + [(f'd{i + 1}', 150, 56, d_text(t, '#4a3d48', '#dcd2c0', .08, 1, .08)) for i, t in enumerate(('河東里', '南門里', '舊港里', '山腳里', '醫院線', '學校線'))] + [('rota', 220, 200, d_text('今日值班\n甲班 林 高 許\n乙班 周 何 陳\n燈還亮著 不能走', '#e6d9bd', '#51455a', .08, 1, .05, border='#a8946f')), ('sign', 210, 140, d_text('停爐協議\n簽名 五席\n一席 未簽', '#4a3d48', '#dcd2c0', .08, 0, .05)), ('water', 120, 60, d_text('熱水 小心', '#4a3d48', '#dcd2c0', .08, 1, .08)), ('off', 130, 56, d_text('已熄 三區', '#e6d9bd', '#51455a', .06, 1, .08))]
    library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Conc', 'Stone', 'Wood', 'City', 'Glass'] + list(extra), decal_atlas(T, I), sky('#6f86b4', '#dccfd0', '#f3e4d6', seed=121, cover=.62, low='#a0959f'))
# ---------- 牆 ----------
def pw(g, L, i=0, H=15.4, drop=.4, lit=()):
    """大殿牆：窗下護臺、大塊玻璃、深木直櫺、煙紫橫帶、上層象牙陶板。"""
    m = L / 2; g.box((-m, -drop, -1.1), (m, .98, -.0), shade((IV, IVL)[i % 3 == 1], .98), .05); g.box((-m, .94, -1.14), (m, 1.1, .05), WD, .03); g.box((-m, -drop, -.03), (m, .24, .06), IVX, .02); [g.box((-m + .3 + (L - .6) * k / 2 + .08, .36, -.02), (-m + .3 + (L - .6) * (k + 1) / 2 - .08, .84, .03), IVL, .02) for k in range(2)]
    g.box((-m - .34, -drop, -1.2), (-m + .34, H, .12), IV, .1); g.box((-m - .4, 6.7, -1.26), (-m + .4, 7.5, .18), CH, .05); g.box((-m - .4, .0, -1.2), (-m + .4, .5, .17), IVX, .04)
    g.quad([(-m + .3, 1.1, -.6), (m - .3, 1.1, -.6), (m - .3, 6.8, -.6), (-m + .3, 6.8, -.6)], 'Glass#d9d2c6'); k = max(1, round(L / 2.8)); [g.box((-m + L * a / k - .06, 1.08, -.7), (-m + L * a / k + .06, 6.82, -.5), WDD, .015) for a in range(1, k)]; g.box((-m + .3, 4.96, -.68), (m - .3, 5.06, -.52), WDD, .01)
    g.box((-m, 6.8, -1.1), (m, 8.2, -.02), PU, .06); g.box((-m, 8.16, -1.14), (m, 8.36, .04), CHD, .02); g.box((-m, 8.34, -1.0), (m, H, -.5), IVX, 0); [g.box((-m + .36 + (L - .72) * q / 2 + .05, 8.6, -.56), (-m + .36 + (L - .72) * (q + 1) / 2 - .05, 12.0, -.2 - .04 * ((i + q) % 2)), shade((IV, IVL)[(i * 2 + q) % 5 == 0], .95 + .04 * ((i + q * 2) % 3)), .05) for q in range(2)]; g.box((-m + .5, 12.5, -.62), (m - .5, 14.4, -.44), 'Glass#d9d2c6', 0); g.box((-m + .3, 12.3, -.95), (m - .3, 14.6, -.85), 'Paint#c9c3cd', 0); [g.box((-m + .5 + (L - 1) * q / 3 - .05, 12.5, -.5), (-m + .5 + (L - 1) * q / 3 + .05, 14.4, -.36), WDD, 0) for q in range(4)]; g.box((-m, 14.7, -1.2), (m, H, .14), PUD, .05)
def cw(g, L, i=0, H=4.6, drop=.4):
    """廊牆：煙紫搪瓷腰、象牙陶板、細木壓條。"""
    m = L / 2; g.box((-m + .01, -drop, -.7), (m - .01, H - .3, -.2), IVX, 0); g.box((-m, -drop, -.28), (m, .24, .0), IVX, .02); k = max(1, round(L / 2.1)); w = L / k
    for a in range(k): x = -m + w * a; g.box((x + .03, .27, -.24), (x + w - .03, 1.2, -.05), shade(PU, .95 + .05 * ((a + i) % 3)), .03); g.box((x + .02, 1.34, -.24), (x + w - .02, H - .34, -.07 - .02 * ((a + i) % 2)), shade((IV, IVL)[(a * 3 + i) % 5 == 0], .95 + .035 * ((a * 2 + i) % 4)), .035)
    g.box((-m, 1.2, -.26), (m, 1.34, .0), WD, .02); g.box((-m, H - .34, -.8), (m, H, .04), WD, .04); g.box((-m - .12, -drop, -.34), (-m + .12, H - .02, .05), IVD, .03); g.box((-m - .14, 1.18, .02), (-m + .14, 1.36, .07), CH, .01)
def bal(g, L, i=0, drop=.3, H=1.12):
    m = L / 2; g.box((-m, -drop, -.3), (m, .2, .0), IVD, .03); g.box((-m, H - .14, -.27), (m, H, -.03), WD, .03); [g.lathe((-m + L * (a + .5) / max(2, round(L / .8)), .2, -.15), (0, 1, 0), [(0, .09), (.2, .11), (.5, .06), (.78, .09)], shade(IV, .96 + .04 * (a % 2)), 8, (False, False)) for a in range(max(2, round(L / .8)))]; g.box((-m - .14, -drop, -.33), (-m + .14, H + .08, .03), IV, .03)
def portal(g, W, z, nw=3.7, H=5.5, sign=None, face=1, d=.6):
    c = W / 2; [g.box((c + s * (nw + .55) - .55, -.2, z - d), (c + s * (nw + .55) + .55, H + .8, z + d), IVL, .1) for s in (-1, 1)]; [g.box((c + s * (nw + .55) - .61, y, z - d - .05), (c + s * (nw + .55) + .61, y + h, z + d + .05), m, .04) for s in (-1, 1) for y, h, m in ((0, .5, IVX), (H - .6, .3, CH))]; g.box((c - nw - 1.16, H, z - d * .9), (c + nw + 1.16, H + 1.05, z + d * .9), PU, .07); g.box((c - nw - 1.4, H + 1.03, z - d - .2), (c + nw + 1.4, H + 1.3, z + d + .2), WD, .05)
    if sign: q = z + face * (d * .9 + .05); g.box((c - 1.8, H + .16, min(z, q)), (c + 1.8, H + .88, max(z, q)), WDD, .03); g.decal(sign, (c, H + .52, q), 3.0 if sign == 'gate' else 2.4, .6, 'Decal#ffffff', 's' if face > 0 else 'n')
def ends(g, p, n, s, fn=cw, nw=3.7, **k):
    W, D = p.W, p.D; c = W / 2; e = nw + 1.1; [run(g, q, 4., fn, **k) for q in ([(0, 0.3), (c - e, 0.3)], [(c + e, 0.3), (W, 0.3)], [(W, D - 0.3), (c + e, D - 0.3)], [(c - e, D - 0.3), (0, D - 0.3)])]; portal(g, W, .65, nw, 5.5, n, -1); portal(g, W, D - .65, nw, 5.5, s, 1)
def col(g, x, z, y=0, H=5., r=.34, m=IV): g.box((x - r * 1.5, y - .1, z - r * 1.5), (x + r * 1.5, y + .34, z + r * 1.5), IVX, .05); g.lathe((x, y + .3, z), (0, 1, 0), [(0, r * 1.15), (.12, r), (H - .7, r * .86), (H - .62, r * 1.05), (H - .5, r * 1.05), (H - .5, r * .86), (H - .3, r * .86)], [CHD, m, CH, CH, CH, m], 14, (False, False)); g.box((x - r * 1.4, y + H - .06, z - r * 1.4), (x + r * 1.4, y + H + .2, z + r * 1.4), WD, .04)
def lantern(g, x, y, z, s=1.): g.lathe((x, y, z), (0, -1, 0), [(0, .05), (.06, .2 * s), (.1, .2 * s), (.44 * s, .17 * s), (.48 * s, .19 * s), (.54 * s, .02)], [WDD, WDD, 'LampWarm#e8b673', WDD, WDD], 10)
def lamp(g, x, y, z, s=1.): g.box((x - .16 * s, y, z - .14 * s), (x + .16 * s, y + .5 * s, z + .14 * s), WDD, .03); g.box((x - .11 * s, y + .07 * s, z - .16 * s), (x + .11 * s, y + .42 * s, z + .16 * s), 'LampWarm#e8b673', .01)
# ---------- 掩體與道具 ----------
def cabinet(g, r, i=0):
    """雙層配電櫃 5×6×3.2。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .22, d), IVX, .04); g.box((.12, .2, .12), (w - .12, 1.56, d - .12), IV, .05); g.box((.04, 1.54, .04), (w - .04, 1.72, d - .04), WD, .03); g.box((.2, 1.7, .2), (w - .2, 2.96, d - .2), PU, .05); g.box((0, 2.92, 0), (w, 3.2, d), WD, .06)
    for zz, f, n in ((d - .12, 1, 's'), (.12, -1, 'n')):
        for k in range(3): a = .28 + k * (w - .56) / 3; b = a + (w - .56) / 3 - .1; g.box((a, .36, min(zz, zz + f * .05)), (b, 1.44, max(zz, zz + f * .05)), IVL, .03); g.box((a + .1, 1.12, min(zz + f * .02, zz + f * .08)), (b - .1, 1.3, max(zz + f * .02, zz + f * .08)), WDD, .01); q = zz - f * .08; g.box((a, 1.84, min(q, q + f * .05)), (b, 2.8, max(q, q + f * .05)), PUL, .03); g.lathe(((a + b) / 2, 2.42, q + f * .05), (0, 0, f), [(0, .24), (.05, .24), (.05, .19), (.03, .01)], [CH, CH, IVL], 18, (False, True)); g.box(((a + b) / 2 - .16, 1.94, min(q + f * .02, q + f * .1)), ((a + b) / 2 + .16, 2.06, max(q + f * .02, q + f * .1)), CHL, .02)
    for xx, f in ((w - .12, 1), (.12, -1)):
        for k in range(3): a = .3 + k * (d - .6) / 3; b = a + (d - .6) / 3 - .1; g.box((min(xx, xx + f * .05), .36, a), (max(xx, xx + f * .05), 1.44, b), (IVL, IV)[k == 1], .03); q = xx - f * .08; g.box((min(q, q + f * .05), 1.84, a), (max(q, q + f * .05), 2.8, b), PUL if (k + i) % 3 else PUD, .03); [g.box((min(q + f * .02, q + f * .09), 2.0 + .2 * j, a + .3), (max(q + f * .02, q + f * .09), 2.08 + .2 * j, b - .3), WDD, .005) for j in range(4)]
    g.decal(('n1', 'n2')[i], (w / 2, 3.06, d + .002), .22, .22); g.pop()
def opdesk(g, r, i=0):
    """低矮操作席 5×2×.95。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .16, d), IVX, .03); g.box((.08, .14, .1), (w - .08, .7, d * .62), PU, .05); g.extrude([(.06, .68), (d * .66, .68), (d * .66, .76), (.5, .95), (.06, .95)], .04, w - .04, WD, 'x', .02); [g.box((.4 + 1.5 * k, .14, d - .62), (1.0 + 1.5 * k, .5, d - .08), WDL, .05) for k in range(3)]; [g.box((.42 + 1.5 * k, .48, d - .6), (.98 + 1.5 * k, .58, d - .1), ('Cloth#8a7a86', 'Cloth#a09480', 'Cloth#8a7a86')[k], .05) for k in range(3)]; [g.box((.5 + 1.5 * k, .3, .06), (1.4 + 1.5 * k, .56, .12), PUL, .02) for k in range(3)]; g.pop()
def desk(g, x, z, y=0, ry=0, i=0):
    """普通值班桌：杯子、檯燈、簿冊。"""
    g.at(x, y, z, ry); g.box((-.95, .72, -.45), (.95, .78, .45), WDL, .015); [g.box((s * .85 - .06, 0, -.4), (s * .85 + .06, .73, .4), WD, .02) for s in (-1, 1)]; g.box((-.85, .3, -.36), (.85, .72, -.3), WD, .01); g.box((.2, .78, -.2), (.75, .84, .2), (IVL, 'Cloth#8f9aa0', PUL)[i % 3], .01); g.lathe((-.6, .78, .1), (0, 1, 0), [(0, .05), (.11, .06), (.1, .045), (.02, .01)], (IVL, CH, PUL)[i % 3], 10, (True, False)); g.cyl((-.2, .78, -.25), (-.2, 1.12, -.25), .02, CHD, 6); g.lathe((-.2, 1.24, -.18), (0, -1, 0), [(0, .04), (.04, .1), (.14, .16)], PUD, 10, (True, False)); g.box((-.3, 0, .62), (.3, .44, 1.1), WD, .04); g.box((-.3, .42, 1.04), (.3, .95, 1.12), WD, .03); g.pop()
def book(g, x, y, m, h, w=.13, tilt=0):
    """線裝卷宗：書背在 -z 與 +z 兩面都看得到的硬殼、內縮的紙頁、書背標籤與兩道壓線。"""
    g.push(tr(x, y, 0) @ rot('Z', tilt)); g.box((.006, .008, -.215), (w - .006, h - .012, .2), 'Paint#c9bda4', 0); [g.box((a, 0, -.24), (a + .014, h, .22), m, .004) for a in (0, w - .014)]
    for s in (-1, 1):
        z = s * .23 - .01; g.box((0, 0, z - .012), (w, h, z + .012), m, .008); f = z + s * .014; [g.box((.004, h * k, min(z, f)), (w - .004, h * k + .012, max(z, f)), shade(m, .6), 0) for k in (.12, .86)]; g.box((.022, h * .5, min(z, f + s * .001)), (w - .022, h * .76, max(z, f + s * .001)), 'Paint#d8cbb0' if m != 'Paint#a8977a' else 'Paint#5c4a5c', 0)
    g.pop()
BOOKS = ('Paint#7a6386', 'Cloth#8f9aa0', 'Paint#a8977a', 'Cloth#8a6a5c', 'Paint#5f6f78')
def shelf(g, x, z, y=0, ry=0): g.at(x, y, z, ry); [g.box((a - .05, -.2, -.36), (a + .05, 2.0, .36), WD, .015) for a in (-1.42, 0, 1.42)]; [g.box((-1.45, h, -.38), (1.45, h + .06, .38), WDL, .01) for h in (.1, .75, 1.4, 1.98)]; [book(g, -1.3 + .17 * k + (.12 if k > 6 else 0), h, BOOKS[(k * 3 + int(h * 7)) % 5], .34 + .05 * ((k * 2 + int(h * 3)) % 4), .13 + .02 * (k % 2), -7 if (k * 5 + int(h * 7)) % 11 == 10 and k not in (6, 14) else 0) for h in (.16, .81, 1.46) for k in range(15) if (k * 5 + int(h * 7)) % 11 > 1]; g.pop()
def insul(g, x, z, y=0, H=6., r=1.1, n=7, m=IVL):
    """巨型陶瓷絕緣子（母排支柱）。"""
    P = [(0, r * .7)]; s = (H - .8) / n
    for k in range(n): a = .4 + s * k; P += [(a, r * .55), (a + s * .18, r), (a + s * .34, r * .96), (a + s * .62, r * .58)]
    P += [(H - .4, r * .55), (H - .38, r * .75), (H, r * .75)]; g.box((x - r * 1.05, y - .1, z - r * 1.05), (x + r * 1.05, y + .36, z + r * 1.05), IVX, .06); g.lathe((x, y, z), (0, 1, 0), P, [m] * (len(P) - 3) + [CHD, CH], 20, (False, True))
WC = (PU, IVD, WDL)
# ---------- 地標與城市 ----------
G0, G1 = (-15., 28.5, -13.), (80., 60., 44.)
def gnomon(g):
    """晷針：西北塔挑出、往東南上揚的巨針，象牙陶板與香檳金脊；天窗上方一律高於 26 m。"""
    a, b = V(G0), V(G1); d = (b - a).normalized(); u = d.cross(V((0, 1, 0))).normalized(); w = u.cross(d); L = (b - a).length; S = lambda t, k: [a + d * (t * L) + u * (x * k) + w * (y * k) for x, y in ((-1.5, -.5), (0, -2.0), (1.5, -.5), (1.15, 1.2), (0, 1.8), (-1.15, 1.2))][::-1]; T = np.linspace(-.12, .96, 10); K = [1.25 - .9 * max(0, t) for t in T]
    for i in range(9): g.loft([S(T[i], K[i]), S(T[i + 1], K[i + 1])], shade((IV, IVL)[i % 2], .98), (i == 0, i == 8)); i and g.loft([S(T[i] - .004, K[i] * 1.13), S(T[i] + .004, K[i] * 1.13)], CHD)
    g.loft([S(.96, K[-1]), S(1.03, .05)], CH); [g.beam(a + d * (L * t0) + w * 2.05 * k0, a + d * (L * t1) + w * 2.05 * k1, .7, .7, CH, .05) for t0, t1, k0, k1 in ((-.1, .4, 1.2, .9), (.4, .94, .9, .45))]
    P = lambda s, y: [(a.x - s, y, a.z - s), (a.x + s, y, a.z - s), (a.x + s, y, a.z + s), (a.x - s, y, a.z + s)][::-1]
    for s0, y0, s1, y1, m in ((8, -24, 7, 0, IVX), (6.4, 0, 5.4, 12, IV), (5.4, 12, 4.7, 24, IV), (5.5, 24, 5.5, 32, PU), (3.6, 32, 3.0, 36, IV)): g.loft([P(s0, y0), P(s1, y1)], m)
    [g.box((a.x - s, y, a.z - s), (a.x + s, y + h, a.z + s), m, .12) for s, y, h, m in ((6.9, -.3, .9, IVX), (5.7, 11.7, .7, CHD), (5.9, 23.5, .8, CHD), (6.1, 31.6, .8, WD), (3.4, 35.8, .6, WD))]; [g.box((a.x + q - .35, 1, a.z + 6.0 - y * .0), (a.x + q + .35, 11.6, a.z + 6.5), IVL, .06) for y in (0,) for q in (-4, 0, 4)]; [g.box((a.x + 6.0, 1, a.z + q - .35), (a.x + 6.5, 11.6, a.z + q + .35), IVL, .06) for q in (-4, 0, 4)]; [g.box((a.x + q - .6, y, a.z + 4.4), (a.x + q + .6, y + 2.4, a.z + 5.35), WDD, .04) for y in (14, 18.5) for q in (-2, 2)]; g.beam(a - d * 6 + V((0, 6, 0)), a + d * 22 + w * 1.2, .24, .24, CHD); 
FC = (31., -31.)
def furnace(g):
    """主爐：爐座、分段散熱片芯、頂冠。"""
    x, z = FC; g.lathe((x, -24, z), (0, 1, 0), [(0, 19), (22, 18), (22.4, 17), (25.6, 17), (25.6, 13)], [IVX, CHD, IV, IVX], 24, (False, True)); g.lathe((x, 1, z), (0, 1, 0), [(0, 8.6), (22, 8.0)], PUD, 24, (False, False)); [g.push(tr(x, 0, z) @ rot('Y', 360 * k / 24)) and (g.box((-.32, 1.8, 7.6), (.32, 21.6, 11.4), (IVD, IV)[k % 2], .06), g.pop()) for k in range(24)]; [g.ring((x, y, z), (0, 1, 0), 7.8, 11.7, .5, CHD, 24) for y in (7.6, 14.6)]; g.lathe((x, 21.4, z), (0, 1, 0), [(0, 12.6), (1.0, 12.8), (1.2, 12.0), (5.5, 9.4), (6.0, 9.8), (6.8, 9.6), (10.5, 5.2), (11, 5.4), (15, 4.6), (15.2, 5.2), (16, 5.0)], [CHD, CHD, PU, CH, CH, PU, CHD, IV, WD, WD], 24, (True, True)); [g.lathe((x + s * 19, -24, z - 4), (0, 1, 0), [(0, 4.2), (24, 3.6), (24.4, 4.0), (25, 4.0), (40, 2.6), (40.2, 3.0), (41, 3.0)], [IVX, CHD, CHD, IV, CHD, CHD], 18, (False, True)) for s in (-1, 1)]; [g.sweep([(x + s * 19, 10, z - 4), (x + s * 15, 13, z - 2), (x + s * 11, 13, z)], 1.1, CHD, 12, False) for s in (-1, 1)]
def shroud(g, opened=False):
    """主爐外罩八瓣：閉合貼身；展開時向外張、露出散熱片。"""
    x, z = FC
    for k in range(8):
        g.push(tr(x, 1.4, z) @ rot('Y', 45 * k + 22.5) @ tr(0, 0, 12.1) @ rot('X', 24 if opened else 0)); w0, w1 = 4.72, 4.72; g.box((-w0, 0, -.35), (w1, 19.6, .35), (PU, PUL)[k % 2 == 0 and False], .14); [g.box((-w0 - .06, y, -.42), (w1 + .06, y + .55, .5), CHD, .06) for y in (.0, 6.4, 12.8, 19.1)]; [g.box((q - 1.75, y + 1.0, .3), (q + 1.75, y + 5.0, .5), shade(PUL, .96 + .05 * ((k + j) % 2)), .1) for j, y in enumerate((.4, 6.9, 13.3)) for q in (-2.2, 2.2)]; [g.box((s * 4.5 - .22, 0, -.45), (s * 4.5 + .22, 19.7, .58), IV, .06) for s in (-1, 1)]; g.pop()
def terrace(g, o):
    X = lambda *r: [(x - o[0], z - o[1]) for x, z in rect(*r)]; ground(g, X(-34, -62, 96, 396), 'Conc#b7ad9b', [(X(-34, z, 96, z + .3), 'Conc#a09684') for z in range(-50, 390, 22)] + [(X(x, -62, x + .3, 396), 'Conc#a09684') for x in (-26, -12, 74, 88)], y=-.42, holes=[X(8, 76, 54, 169.9), X(9, 170.1, 53, 281.9), X(0, -10, 62, 57.9)], step=20, skirt=24, sm=IVD); g.tint = []; g.quad([(a - o[0], -6, b - o[1]) for a, b in ((6, 284), (56, 284), (56, 74), (6, 74))], IVX); g.quad([(a - o[0], -2.4, b - o[1]) for a, b in ((-2, 60), (64, 60), (64, -12), (-2, -12))], IVX)
    for x, s in ((-34, 1), (96, -1)):
        g.push(tr(-o[0], 0, -o[1])); [g.box((min(x, x + s * .7), -.5, z), (max(x, x + s * .7), .9, z + 10.6), IV, .06) for z in np.arange(-62, 390, 11)]; [g.box((min(x - s * .8, x + s * .2), -24, z - .8), (max(x - s * .8, x + s * .2), -.4, z + .8), IVX, .1) for z in np.arange(-56, 396, 22)]; [col(g, x + s * 8, z, -.42, 6.4, .42) or lantern(g, x + s * 8, 5.6, z + 1.0, 1.6) for z in np.arange(-40, 390, 36)]; g.pop()
def city(p, o, SW):
    """山下城市：每一區的亮窗是獨立節點，可分區熄燈。"""
    r = np.random.default_rng(12); B = G(); Lw = [G() for _ in range(5)]; [q.push(tr(-o[0], 0, -o[1])) for q in [B] + Lw]; pal = ('City#9a93a0', 'City#a79f9f', 'City#8c8a9c', 'City#b0a59c'); base = -17
    for i, x0 in enumerate(list(np.arange(-242, -48, 24)) + list(np.arange(118, 314, 24))):
        for j, z0 in enumerate(np.arange(-210, 470, 25)):
            a = r.random(8)
            if a[7] > .88: continue
            x, z = x0 + (a[0] - .5) * 7, z0 + (a[1] - .5) * 7; w, l, h = 11 + 6 * a[2], 11 + 7 * a[3], 9 + 17 * a[4] ** 1.6 + .05 * max(0, abs(x0 - 31) - 90); m = pal[int(a[5] * 3.99)]; B.box((x - w / 2, base - 1, z - l / 2), (x + w / 2, base + h, z + l / 2), {'*': m, 't': 'Conc#7c7480'}, 0, 'b'); a[6] > .5 and B.box((x - w * .2, base + h - .1, z - l * .2), (x + w * .25, base + h + 2.4, z + l * .22), 'Conc#8a8290', 0, 'b'); s = 1 if x < 30 else -1; k = int((z0 + 210) / 136.1); xx = x + s * (w / 2 + .06); g = Lw[k]
            for f in range(int((h - 2) / 3)):
                for q in range(int(l / 2.6)):
                    if r.random() < (.62 if k % 2 == 0 else .5): zz = z - l / 2 + 1.2 + 2.6 * q; y = base + 1.6 + 3 * f; g.quad([(xx, y, zz), (xx, y + 1.4, zz), (xx, y + 1.4, zz + 1.3), (xx, y, zz + 1.3)][::-s], ('LampWarm#c99a5c', 'LampWarm#d9b27a', 'LampWarm#b98a58')[(q + f) % 3])
    p.put(B, 'City_Blocks', SW, grad=(base, base + 18, .78, 1.05)); [p.put(g, f'CityLights_{k + 1}', SW) for k, g in enumerate(Lw)]; g = G(); ground(g, [(x - o[0], z - o[1]) for x, z in rect(-400, -340, 462, 620)], 'Conc#837c88', [([(x - o[0], z - o[1]) for x, z in rect(-400, z, 462, z + 5)], 'Conc#918994') for z in range(-300, 600, 100)], y=base, step=60); g.tint = []; p.put(g, 'City_Ground', SW)
def scenery(p, o, lod=1):
    SW = shared(p); T = lambda f, *a: (lambda g: (g.push(tr(-o[0], 0, -o[1])), f(g), g.pop(), g)[-1])(G()); p.put(T(gnomon), 'Landmark_Gnomon', SW, grad=(0, 60, .88, 1.05)); p.put(T(furnace), 'MainFurnace', SW, grad=(-10, 34, .84, 1.05)); g = G(); terrace(g, o); p.put(g, 'PalaceTerrace', SW); city(p, o, SW); g = G(); hills(g, 31 - o[0], 160 - o[1], 340, 74, ['Conc#8f8a9f', 'Conc#a09aab', 'Conc#b4abb4'], -26, 56, 15, rough=.7); p.put(g, 'FarHills', SW); skydome(p, (31 - o[0], 0, 160 - o[1]), SW, R=480)
