"""08 風切驗車場：聲屏牆、驗車尺架、押運車、匝道高架。北側是主線車道，東側有一道高架橋。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib')]
from parts import *
F = {"id": "weigh", "name": "風切驗車場", "size": [60, 46], "cut": 5, "p": [30, 39], "out": [51, 37], "obj": [[12, 14], [48, 12]], "e": [[31, 9]], "wall": [[6, 21, 6, 4], [48, 23, 6, 4]], "low": [[17, 29, 5, 2], [38, 15, 5, 2]]}
SIZE = dict(Room=(60, 46), D=(16, 18), C=(36, 80), B=(40, 112), B2=(40, 112), A=(28, 104)); OFF = offsets(SIZE, 30)
# 淺暖水泥、暗銅紅車皮、茶灰隔音板、少量黑黃磨痕
CO, COL_, COD, COX = 'Conc#b1a797', 'Conc#bfb6a7', 'Conc#8b8275', 'Conc#6d665b'; RD, RDL, RDD, RDX = 'Deck#8f8b84', 'Deck#a59f95', 'Deck#7a766f', 'Deck#67635c'; COP, COPD, COPL = 'Paint#7e4a3a', 'Paint#5e382e', 'Paint#94604c'; TEA, TEAD, TEAL_ = 'Paint#877d6e', 'Paint#645c51', 'Paint#a1978a'; WHT, WHD = 'Paint#d6d0c2', 'Paint#b9b2a3'; BLK, YEL = 'Paint#3c3a37', 'Paint#ad8c48'; STE, STD, ALU = 'Metal#8b8a84', 'Metal#5b5b58', 'Metal#a9a69c'; GRS = 'LeafD#8a8a68'
def setup(T, extra=()):
    n = lambda t, w=230: (w, 60, d_text(t, '#e4ddcc', bold=2, pad=.08)); k = lambda t: (120, 60, d_text(t, '#3d3a36', bold=3, pad=.05, wr=.2))
    I = BASE + [('gate', *n('風切驗車場', 300)), ('ramp', *n('交疊匝道')), ('weigh', *n('空載磅房')), ('chase', *n('空車左線')), ('pit', *n('檢車地槽')), ('exit', *n('人員撤離')), ('m2', *k('2.0')), ('m3', *k('3.0')), ('m4', *k('4.0')), ('m45', *k('4.5')), ('no5', 150, 150, d_text('五', '#cdc3ae', bold=4, pad=.05, wr=.25)), ('seal', 330, 46, d_text('封 第五簽字人 封', '#7a3b30', '#ded6c2', .1, 1, .08)), ('esc', 300, 100, d_text('押運 07', '#d8cdb8', bold=2, pad=.06, wr=.1)), ('empty', *n('空車位')), ('note', 130, 150, d_text('下午換班\n鐵盒清點七件\n門別全開\n風大', '#454039', '#d6ccb4', .1, 0, .06)), ('zero', 200, 80, d_text('空載歸零', '#4a463f', '#cfc7b4', .1, 1, .08))]
    library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Conc', 'City'] + list(extra), decal_atlas(T, I), sky('#93a9b3', '#d9d3c6', '#e6dfd0', seed=83, cover=.8, low='#b3aca0'))
# ---------- 零件 ----------
def sound(g, L, i=0, H=3.6, drop=.0, lip=True):
    """茶灰隔音牆：水泥基座、H 柱、橫向吸音板、內傾頂板；偶有一塊換新。"""
    r = np.random.default_rng(i * 3 + 1); m = L / 2; g.box((-m, -max(drop, .25), -.42), (m, .72, .0), COL_, .035); g.box((-m + .1, .69, -.27), (m - .1, H - .03, -.17), shade(TEA, .62), 0, 'b'); g.box((-m, .14, -.02), (m, .24, .018), COD, 0, 'nb'); g.box((-m - .11, .6, -.4), (-m + .11, H + .05, -.02), TEAD, .02); n = max(2, round((H - .75) / .55)); h = (H - .75) / n
    for k in range(n): c = TEAL_ if (i * 7 + k * 3) % 11 == 4 else shade(TEA, .92 + .07 * ((i + k) % 3)); g.box((-m + .13, .75 + h * k + .015, -.32), (m - .13, .75 + h * (k + 1) - .015, -.1), c, .03); g.box((-m + .3, .75 + h * k + h * .42, -.1), (m - .3, .75 + h * k + h * .58, -.085), shade(c, .8), 0, 'nb')
    g.box((-m - .187, -max(drop, .25) + .01, -.39), (-m + .187, .7, -.012), shade(COL_, .9), 0, 'b'); g.box((-m - .24, .66, -.3), (-m + .24, H - .04, -.14), shade(TEA, .5), 0, 'b')   # 轉折處的柱腳與襯板，補住張開的縫
    if lip: g.push(tr(0, H, -.21) @ rot('X', 24)); g.box((-m + .06, 0, -.07), (m - .06, .62, .05), TEAD if i % 4 else TEAL_, .03); g.pop()
def rail(g, L, i=0, drop=.3, H=1.15):
    """車道護欄：水泥腳座加兩道圓角鋼管。"""
    m = L / 2; g.extrude([(-.34, -drop), (-.34, .52), (-.12, .52), (-.03, .2), (0, -drop)], -m + .008, m - .008, COL_, 'x', .02); [g.box((a - .06, .5, -.3), (a + .06, H, -.16), TEAD, .015) for a in (-m + .3, m - .3)]; [g.cyl((-m, y, -.2), (m, y, -.2), .055, WHD if (i % 6) else YEL, 10, caps=(False, False)) for y in (.8, H - .03)]
def ruler(g, x, z, H, s=.9, face=1):
    """驗車尺柱：白柱，刻度收在柱面。"""
    g.box((x - s, -.2, z - s), (x + s, 1.0, z + s), CO, .08); g.box((x - s * .62, 1.0, z - s * .62), (x + s * .62, H, z + s * .62), WHT, .07); f = z + face * s * .62
    for k in range(int((H - 1.6) / .5)): l = s * (.9 if k % 4 == 0 else .5); y = 1.5 + k * .5; g.box((x - s * .55, y, min(f - .04 * face, f + .02 * face)), (x - s * .55 + l, y + .09, max(f - .04 * face, f + .02 * face)), BLK, 0)
    g.box((x - s * .74, 1.0, z - s * .74), (x + s * .74, 1.34, z + s * .74), YEL, .03); g.box((x - s * .72, H - .6, z - s * .72), (x + s * .72, H, z + s * .72), WHD, .05)
def gauge(g, x0, x1, z, H=20.):
    """地標：橫跨車道的白色驗車尺架。"""
    ruler(g, x0, z, H, 1.5); ruler(g, x1, z, H, 1.5); L = x1 - x0; [g.box((x0 - 2, y, z + s - .3), (x1 + 2, y + .7, z + s + .3), WHT, .05) for y in (H - .2, H + 2.9) for s in (-1.1, 1.1)]; n = round(L / 5)
    for k in range(n): a, b = x0 + L * k / n, x0 + L * (k + 1) / n; [g.beam((a, H + (.5 if k % 2 else 2.9), z + s), (b, H + (2.9 if k % 2 else .5), z + s), .26, .26, WHD, 0, (0, 0, 1), 'ns') for s in (-1.1, 1.1)]; g.box((a - .16, H + .4, z - .9), (a + .16, H + 3.0, z + .9), WHD, .02)
    for k in range(1, n): a = x0 + L * k / n; l = 2.6 if k % 4 == 0 else 1.5 if k % 2 == 0 else .9; g.box((a - .14, H - .2 - l, z + .9), (a + .14, H - .15, z + 1.2), WHT, .02)   # 垂下的標尺，長短刻
    for f in (.24, .76): a = x0 + L * f; g.box((a - 2.1, H - 3.0, z - .8), (a + 2.1, H - 1.0, z + .8), COP, .08); g.box((a - 1.7, H - 2.7, z + .8), (a + 1.7, H - 1.3, z + .86), BLK, .02); [g.box((a - .1 + s * 1.3, H - 1.05, z - .1), (a + .1 + s * 1.3, H - .1, z + .1), STD, 0) for s in (-1, 1)]
    g.box((x0 - 1.4, H + 3.6, z - .7), (x0 + 1.4, H + 4.9, z + .7), WHD, .06); g.box((x0 + 1.6, .0, z - .8), (x0 + 2.3, H, z - .6), STD, 0) if False else None
def truck(g, L=13., side=1, door=True):
    """押運車：暗銅紅裝甲廂、短車頭、六軸輪。+x 為車頭；門在 +z 側中央，door=False 時留門洞。"""
    w, y0, y1 = 1.35, .95, 3.75; b0, b1 = -L / 2, L / 2 - 3.3; dx, dw = -1.0, 1.5
    g.box((b0 + .1, .55, -w * .8), (L / 2 - .4, .98, w * .8), STD, .04); [g.box((a, y0, -w), (b, y1, w), COP, .1) for a, b in ((b0, dx - dw), (dx + dw, b1))]; g.box((dx - dw - .05, y0, -w), (dx + dw + .05, y1, -w + .14), COP, .02); g.box((dx - dw - .05, y1 - .3, -w), (dx + dw + .05, y1, w), COP, .03); g.box((dx - dw - .05, y0, -w), (dx + dw + .05, y0 + .16, w), COPD, .02); [g.box((dx + s * dw - (.05 if s > 0 else .02), y0 + .16, -w + .14), (dx + s * dw + (.02 if s > 0 else .05), y1 - .3, w - .06), COPD, 0) for s in (-1, 1)]
    for a in np.arange(b0 + .55, b1 - .3, 1.1): [g.box((a - .07, y0 + .12, s * w - (.02 if s > 0 else .06)), (a + .07, y1 - .16, s * w + (.06 if s > 0 else .02)), COPL if s > 0 else COPD, .015) for s in (-1, 1) if s < 0 or abs(a - dx) > dw + .1]
    g.box((b0 - .02, y1 - .02, -w * .94), (b1, y1 + .14, w * .94), COPD, .03); [g.box((a, y1 + .12, -.5), (a + .9, y1 + .34, .5), COPD, .03) for a in (b0 + 1.2, b0 + 5.6)]; [g.box((b0 - .07, y0 + .2, s * .06 if s > 0 else -w + .16), (b0 + .02, y1 - .25, w - .16 if s > 0 else -.06), COPL, .03) for s in (-1, 1)]; [g.cyl((b0 - .12, y0 + .3, s * .3), (b0 - .12, y1 - .35, s * .3), .03, ALU, 6) for s in (-1, 1)]
    c = b1 + .12; g.extrude([(c, .8), (L / 2, .8), (L / 2, 1.9), (L / 2 - .5, 3.05), (L / 2 - .9, 3.2), (c, 3.2)], -w * .96, w * .96, COPD, 'z', .08); g.quad([(L / 2 - .03, 2.0, w * .8), (L / 2 - .03, 2.0, -w * .8), (L / 2 - .5, 3.0, -w * .78), (L / 2 - .5, 3.0, w * .78)], 'Mirror#454c50'); [g.quad([(c + .6, 2.05, s * w * .97), (L / 2 - .45, 2.05, s * w * .97), (L / 2 - .75, 2.95, s * w * .97), (c + .6, 2.95, s * w * .97)][::s], 'Mirror#454c50') for s in (-1, 1)]; g.box((L / 2 - .1, .7, -w * .98), (L / 2 + .16, 1.05, w * .98), STD, .04); [g.box((L / 2 - .01, 1.2, s * .95 - .2), (L / 2 + .05, 1.45, s * .95 + .2), 'Paint#e3dcc8', .02) for s in (-1, 1)]
    for a in (b0 + 1.2, b0 + 2.35, b0 + 3.5, b1 - .7, L / 2 - 1.3): [wheel(g, a, s * w * .96, s, .52, .36) for s in (-1, 1)]
    F, W1 = L / 2, w * .97; rake = lambda y: F - max(0, y - 1.9) * .5 / 1.15   # 車頭：窗框、雨刷、格柵、車門、後照鏡、踏階
    g.beam((F + .01, 1.95, -w * .84), (F + .01, 1.95, w * .84), .1, .07, COP, .01); [g.beam((F + .0, 1.96, s * w * .84), (F - .5, 3.04, s * w * .81), .07, .08, COP, .01) for s in (-1, 0, 1)]; [g.beam((F + .03, 2.0, q), (F - .22, 2.62, q + .5), .025, .02, BLK, 0) for q in (-.95, .2)]
    g.box((F - .02, 1.18, -.68), (F + .05, 1.78, .68), COP, .03); [g.box((F + .03, 1.25 + .1 * k, -.6), (F + .075, 1.3 + .1 * k, .6), STD, .008) for k in range(5)]; [g.box((F - .02, 1.14, s * .95 - .27), (F + .04, 1.51, s * .95 + .27), STD, .03) for s in (-1, 1)]; [g.box((F + .16, .8, s * .8 - .12), (F + .2, .95, s * .8 + .12), 'Paint#c99a52', .01) for s in (-1, 1)]; g.box((F + .15, .78, -.26), (F + .185, .96, .26), WHD, .01)
    for s in (-1, 1):
        z = s * W1; bx = lambda x0, y0_, x1, y1_, d, m, e=.01: g.box((x0, y0_, min(z - s * .02, z + s * d)), (x1, y1_, max(z - s * .02, z + s * d)), m, e)
        [bx(p_, 1.0, p_ + .025, 3.0, .012, BLK, 0) for p_ in (c + .5, F - .42)]; bx(c + .5, .98, F - .4, 1.005, .012, BLK, 0); bx(c + .56, 1.96, F - .46, 2.04, .03, COP); bx(c + .66, 1.62, c + .92, 1.7, .06, ALU); bx(c + .55, 1.12, F - .5, 1.24, .025, COPL)
        [g.beam((F - .34, y_, z), (F - .1, y_ + .02, z + s * .34), .035, .035, STD, 0) for y_ in (2.1, 2.75)]; g.box((F - .17, 2.05, z + s * .34 - .13), (F - .07, 2.85, z + s * .34 + .13), COPD, .03); g.quad([(F - .172, 2.1, z + s * .34 + .1), (F - .172, 2.1, z + s * .34 - .1), (F - .172, 2.8, z + s * .34 - .1), (F - .172, 2.8, z + s * .34 + .1)], ALU)
        g.box((c + .55, .42, min(z - s * .3, z + s * .02)), (c + 1.35, .5, max(z - s * .3, z + s * .02)), STE, .01); g.box((c + .55, .72, min(z - s * .3, z)), (c + 1.35, .78, max(z - s * .3, z)), STE, .01)
        for a in (b0 + 1.2, b0 + 2.35, b0 + 3.5, b1 - .7, L / 2 - 1.3): g.loft([[(a + (.62 + q) * math.cos(u), .52 + (.62 + q) * math.sin(u), z + s * k) for q, k in ((0, -.16), (0, .1), (.07, .1), (.07, -.16))][::1 if s > 0 else -1] for u in np.linspace(.08, math.pi - .08, 9)], COPD)   # 輪拱
        g.box((b0 + 4.5, .42, min(z - s * .5, z - s * .06)), (b0 + 5.7, .94, max(z - s * .5, z - s * .06)), STE, .08); [g.box((b0 + q, .4, min(z - s * .52, z - s * .04)), (b0 + q + .07, .97, max(z - s * .52, z - s * .04)), STD, .01) for q in (4.72, 5.4)]; g.box((b0 + .1, .3, min(z - s * .55, z)), (b0 + .14, .95, max(z - s * .55, z)), 'Rubber#2f3133', 0)
        [g.box((q, y1 - .12, min(z, z + s * .055)), (q + .16, y1 - .05, max(z, z + s * .055)), 'Paint#c99a52', .01) for q in (b0 + .3, b0 + 4.6, b1 - .5)]; [g.box((q, y_, min(s * w - s * .06, s * w + s * .05)), (q + .2, y_ + .2, max(s * w - s * .06, s * w + s * .05)), STD, .02) for q in (b0 - .02, b1 - .18) for y_ in (y0 - .02, y1 - .18)]
    [g.box((b0 + 2.05, y0 + .5, min(s * w, s * (w + .035))), (b0 + 2.95, y0 + 1.25, max(s * w, s * (w + .035))), 'Paint#8a5a49', .02) for s in (-1, 1)]; [g.cyl((q, 3.2, 0), (q, 3.3, 0), .09, STD, 14) for q in (c + 1.0,)]; g.box((c + .5, 3.18, -.9), (c + .75, 3.32, .9), COPD, .03); [g.box((c + .74, 3.2, q - .14), (c + .79, 3.3, q + .14), 'Paint#d9cfb8', .01) for q in (-.6, 0, .6)]
    [g.box((b0 + .78, 2.6, min(s * w, s * (w + .075))), (b0 + 2.42, 3.2, max(s * w, s * (w + .075))), COP, .015) for s in (-1, 1)]; [g.decal('esc', (b0 + 1.6, 2.9, s * (w + .078)), 1.5, .5, 'Decal#ffffff', 's' if s > 0 else 'n') for s in (-1, 1)]
def door_leaf(g, lo=True, hi=True, gap=0.):
    """車門：上下兩截的切線固定；hi、lo 可分別輸出。原點在門洞左下角，面朝 +z。"""
    W, H = 3.0, 2.36; a, b = .82, 1.42   # 切線左右高
    if lo: g.extrude([(.02, .02), (W - .02, .02), (W - .02, b - gap), (.02, a - gap)], -.09, .05, COPL, 'z', .015); g.box((.3, .2, .05), (W - .3, .3, .08), COPD, .01); g.box((.36, .36, .05), (.7, .52, .09), ALU, .01)
    if hi: g.extrude([(.02, a), (W - .02, b), (W - .02, H), (.02, H)], -.09, .05, COPL, 'z', .015); g.box((.3, H - .32, .05), (W - .3, H - .22, .08), COPD, .01); g.box((W - .62, 1.62, .05), (W - .32, 1.98, .1), ALU, .015)
def ironbox(g, x, y, z, ry=0, m='Paint#6b675e'): g.at(x, y, z, ry); g.box((-.26, 0, -.19), (.26, .3, .19), m, .025); g.box((-.28, .24, -.21), (.28, .33, .21), shade(m, 1.15), .02); g.box((-.05, .14, .19), (.05, .24, .215), YEL, .005); g.pop()
def powerhouse(g, r, i=0):
    """無窗配電間 6×4×3.2。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .36, d), COX, .04); g.box((.1, .34, .1), (w - .1, 2.88, d - .1), COL_, .05); g.box((0, 2.84, 0), (w, 3.2, d), TEAD, .05); [g.box((a, .36, b), (a + .24, 2.86, b + .24), CO, .03) for a in (.02, w - .26) for b in (.02, d - .26)]
    for zz, f in ((d - .1, 1), (.1, -1)): [g.box((a, .5, min(zz - .02, zz + f * .07)), (a + 1.5, 2.5, max(zz - .02, zz + f * .07)), c, .03) for a, c in ((.7, TEA), (2.4, shade(TEA, .92)))]; [g.box((a + .15, .8 + .2 * k, min(zz, zz + f * .09)), (a + 1.35, .87 + .2 * k, max(zz, zz + f * .09)), TEAD, 0) for a in (.7, 2.4) for k in range(7)]; g.box((4.3, .8, min(zz - .02, zz + f * .09)), (5.4, 2.3, max(zz - .02, zz + f * .09)), WHD if i else TEAL_, .03); g.box((4.42, 1.9, min(zz, zz + f * .1)), (4.7, 2.14, max(zz, zz + f * .1)), BLK, 0)
    for xx, f in ((.1, -1), (w - .1, 1)): g.box((min(xx - .02, xx + f * .06), .5, 1.2), (max(xx - .02, xx + f * .06), 2.5, 2.8), TEA, .03); [g.cyl((xx + f * .03, .4, b), (xx + f * .03, 2.84, b), .05, STE, 8) for b in (.6, .8)]
    [g.decal('hazard', (w / 2, .19, zz), 5.4, .24, 'Decal#b8a27a', n) for zz, n in ((d + .001, 's'), (-.001, 'n'))]; g.decal('streak', (1.6, 2.3, d - .098), 1.4, 1.1); g.pop()
def rack(g, r, i=0):
    """縮回的檢車架 5×2×.95：滾輪床、收折臂。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .16, d), COX, .03); [g.box((0, .16, b), (w, .74, b + .24), TEA, .03) for b in (0, d - .24)]; [g.box((a, .16, .24), (a + .2, .66, d - .24), TEAD, .02) for a in (0, w / 2 - .1, w - .2)]; [g.cyl((a, .56, .26), (a, .56, d - .26), .13, ALU, 12) for a in np.arange(.55, w - .3, .56) if abs(a - w / 2) > .24]; g.box((.3, .74, .02), (w - .3, .95, .28), WHD, .03); g.box((.3, .74, d - .28), (w - .3, .95, d - .02), WHD, .03); [g.box((a, .72, .2), (a + .5, .9, d - .2), STE, .03) for a in (.7, w - 1.2)]; [g.decal('hazard', (w / 2, .45, zz), 2.6, .22, 'Decal#b8a27a', n) for zz, n in ((d + .001, 's'), (-.001, 'n'))]; g.pop()
def lane(xs, z0, z1, m=RDL, a=1.4, b=9., w=.09): return [(rect(x - w, z, x + w, z + a), m) for x in xs for z in np.arange(z0, z1 - a, b)]
def slabs(x0, z0, x1, z1, sx, sz, m, seed=0, j=.05, jm=None):
    r = np.random.default_rng(seed); nx, nz = max(1, round((x1 - x0) / sx)), max(1, round((z1 - z0) / sz)); X, Z = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1); M = [(rect(X[i], Z[k], X[i + 1], Z[k + 1]), shade(m, 1 - j + 2 * j * r.random())) for i in range(nx) for k in range(nz)]; jm = jm or shade(m, .82)
    return M + [(rect(x - .035, z0, x + .035, z1), jm) for x in X[1:-1]] + [(rect(x0, z - .035, x1, z + .035), jm) for z in Z[1:-1]]
def headgate(g, W, z, nw=3.7, H=5.5, sign=None, face=1):
    """段落端口：白色窄門架。"""
    c = W / 2; [ruler(g, c + s * (nw + .5), z, H + .4, .5, face) for s in (-1, 1)]; g.box((c - nw - 1.0, H, z - .34), (c + nw + 1.0, H + .7, z + .34), WHD, .05)
    if sign: q = z + face * .36; g.box((c - 1.6, H + .04, min(z, q)), (c + 1.6, H + .66, max(z, q)), TEAD, .02); g.decal(sign, (c, H + .35, q), 2.1, .52, 'Decal#ffffff', 's' if face > 0 else 'n')
def ends(g, p, n, s, H=3.4, nw=3.7):
    W, D = p.W, p.D; c = W / 2; e = nw + 1.; [run(g, q, 4., sound, H=H) for q in ([(0, 0.42), (c - e, 0.42)], [(c + e, 0.42), (W, 0.42)], [(W, D - 0.42), (c + e, D - 0.42)], [(c - e, D - 0.42), (0, D - 0.42)])]; headgate(g, W, .55, nw, 5.5, n, -1); headgate(g, W, D - .55, nw, 5.5, s, 1)
def lamp(g, x, z, y=0, ry=0, H=7.): g.at(x, y, z, ry); g.box((-.22, -.1, -.22), (.22, .55, .22), COD, .04); g.sweep([(0, .4, 0), (0, H - 1, 0), (0, H - .2, .4), (0, H, 1.5)], [.1, .08, .065, .05], TEAD, 8); g.box((-.16, H - .07, 1.2), (.16, H + .06, 2.2), WHD, .03); g.box((-.12, H - .09, 1.3), (.12, H - .06, 2.1), 'Paint#e8dfc9', 0); g.pop()
def flex(g, x, z, y=0, ry=0): g.at(x, y, z, ry); g.lathe((0, 0, 0), (0, 1, 0), [(0, .16), (.05, .16), (.07, .06), (.8, .045), (.84, .02)], [BLK, BLK, COP, COP], 10); g.pop()
def parked(g, x, z, y=0, ry=0, m=COPD, seed=0):
    """棄置的平板拖車：掩體高度。"""
    g.at(x, y, z, ry); g.box((-2.6, .62, -1.1), (2.6, .82, 1.1), STD, .03); g.box((-2.6, .8, -1.15), (2.6, .9, 1.15), m, .03); [wheel(g, a, s * 1.05, s, .4, .28) for a in (-1.7, -.8) for s in (-1, 1)]; [g.box((2.0, 0, s * .6 - .08), (2.16, .7, s * .6 + .08), STE, .02) for s in (-1, 1)]; stack(g, -.9, 0, .9, seed, 4, (TEA, WHD, TEAD)); g.pop()
# ---------- 共用外景 ----------
def scenery(p, o, lod=1):
    SW = shared(p); T = lambda P: [(x - o[0], z - o[1]) for x, z in P]; g = G(); g.push(tr(-o[0], 0, -o[1])); gauge(g, -13, 73, -15); g.pop(); p.put(g, 'Landmark_Gauge', SW, grad=(0, 24, .88, 1.05))
    Bz = [rect(10 - o[0], 144 - o[1], 50 - o[0], 256 - o[1]), rect(12 - o[0], 64 - o[1], 48 - o[0], 144 - o[1])]
    g = G(); ground(g, T(rect(-130, -90, 190, 470)), GRS, [(blob(x - o[0], z - o[1], a, b, k), 'LeafD#7c7e5f') for k, (x, z, a, b) in enumerate(((-30, 120, 16, 40), (-50, 260, 24, 50), (90, 60, 20, 30), (-34, 380, 20, 40), (110, 300, 26, 60)))] + [(T(rect(-130, -30, 190, -.6)), RDD), (T(rect(-14, -.6, 74, 62)), CO), (T(rect(2, 60, 58, 366)), COD), (T(rect(6, 366, 54, 470)), RDD)] + [(T(rect(-130, z, 190, z + .3)), CO) for z in (-29.4, -21, -12, -1.2)] + [(T(rect(x, z, x + 2, z + .16)), RDL) for z in (-25, -17, -7) for x in range(-128, 188, 10)], step=30, y=-.14, holes=Bz); g.tint = []; p.put(g, 'GroundPlane', SW)
    g = G(); g.push(tr(-o[0], 0, -o[1]))   # 主線聲屏、東側高架
    run(g, [(-120, -30), (180, -30)], 12, sound, H=4.2, lip=False); [run(g, q, 12, sound, H=3.2, lip=False) for q in ([(-14, 366), (-14, 64)], [(66, 64), (66, 100)])]; X = 74.
    g.extrude([(X - 5, 8.6), (X + 5, 8.6), (X + 5, 9.9), (X + 5.2, 9.9), (X + 5.2, 10.9), (X + 4.9, 10.9), (X + 4.9, 10), (X - 4.9, 10), (X - 4.9, 10.9), (X - 5.2, 10.9), (X - 5.2, 9.9), (X - 5, 9.9)][::-1], 96, 470, COL_, 'z'); [g.box((X - 5.3, 9.55, z), (X - 5.0, 9.85, z + 7.6), COD, 0) for z in range(98, 466, 8)]
    for z in range(104, 470, 22): g.box((X - 1.4, -.4, z - 1.1), (X + 1.4, 7.6, z + 1.1), CO, .1); g.extrude([(X - 4.6, 8.6), (X - 4.6, 8.0), (X - 1.4, 6.8), (X + 1.4, 6.8), (X + 4.6, 8.0), (X + 4.6, 8.6)], z - 1.2, z + 1.2, CO, 'z', .06)
    [lamp(g, X - 4.6, z, 10.8, 90, 6) for z in range(112, 460, 44)]; g.pop(); p.put(g, 'Viaduct_SoundWalls', SW, grad=(0, 11, .84, 1.04))
    town(p, o, lambda x, z: not (-26 < x < 96 and -42 < z < 480), Y=-1, R=230, seed=21, pal=('City#d2cabd', 'City#c6beb1', 'City#d9d2c5', 'City#bdb4a6', 'City#c9c4ba'), roofs=('Conc#a29a8d', 'Conc#b1a99b', 'Conc#968e82'), hmax=30, step=22, box=(-230, 290, -230, 640), name='City', parent=SW) if False else None
    r = np.random.default_rng(21); g = G()
    for x0 in np.arange(-210, 280, 24):
        for z0 in np.arange(-200, 620, 26):
            a = r.random(8); x, z = x0 + 8 * a[0], z0 + 8 * a[1]
            if (-40 < x < 104 and -58 < z < 490) or a[2] > .62 or (120 < z < 330 and 0 < x < 60): continue
            w, l, h = 9 + 7 * a[3], 9 + 9 * a[4], 7 + 24 * a[5] ** 2; m = ('City#cfc7ba', 'City#c2baad', 'City#d6cfc2', 'City#b7aea0')[int(a[6] * 3.99)]; g.box((x - w / 2 - o[0], -1, z - l / 2 - o[1]), (x + w / 2 - o[0], h, z + l / 2 - o[1]), {'*': m, 't': 'Conc#a1998c'}, 0, 'b'); a[7] > .5 and g.box((x - w * .2 - o[0], h, z - l * .2 - o[1]), (x + w * .15 - o[0], h + 2.4, z + l * .1 - o[1]), m, 0, 'b')
    p.put(g, 'City', SW, grad=(-1, 20, .82, 1.04)); g = G(); hills(g, 30 - o[0], 170 - o[1], 330, 34, ['LeafD#97998a', 'LeafD#a6a698', 'LeafD#b4b2a5'], -12, 56, 9); p.put(g, 'FarHills', SW); skydome(p, (30 - o[0], 0, 160 - o[1]), SW, R=470)
