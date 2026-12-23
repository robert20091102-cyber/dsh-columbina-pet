"""09 短途補給車與三組載荷。python build_hauler.py →
hauler.glb（空車）、hauler_Cargo_Parts.glb、hauler_Cargo_Food.glb、hauler_Cargo_Scrap.glb、hauler.blend。
車頭朝 -Z，左側為 -X。車的原點在地面中心，載荷原點在 Dock_Bed 接合面中心。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; import meshkit
meshkit.SCALE[0] = .8; st = Stage(__file__, 'hauler'); F, T, C, Y, S, B, R, I, X, GR = 'P_TealDark', 'P_Teal', 'P_Cream', 'P_Yellow', 'P_Steel', 'P_Bright', 'P_Tyre', 'P_Iron', 'P_Black', 'P_Grip'; W, WD, SL, CV, RAW, RU, V1, V2, V3 = 'P_Web', 'P_Wood', 'P_Slat', 'P_Canvas', 'P_Raw', 'P_Rust', 'P_Leaf', 'P_Root', 'P_Fruit'
procs({R: ('#23272a', .88, dict(edge=.5, wear='#4a4d4b', primer='#33373a', grime=.55, streak=0)), W: ('#c8bfa6', .92, dict(edge=.3, wear='#ded7c4', primer='#b5ac93', grime=.4, streak=0)), WD: ('#6d5a44', .85, dict(edge=.8, wear='#a08a6c', primer='#57483a', grime=.5, streak=.1)), SL: ('#b79a6e', .8, dict(edge=.6, wear='#d8c39a', primer='#94784f', grime=.4, streak=.1)), CV: ('#7d8468', .95, dict(edge=.5, wear='#a5aa8c', primer='#666c54', grime=.4, streak=.15)), RAW: ('#8f979b', .42, dict(metal=.75, edge=.5, wear='#c6cccd', primer='#777f84', grime=.45, streak=.25)), RU: ('#6f4a38', .82, dict(metal=.15, edge=.8, wear='#a9a7a0', primer='#8a5a3c', grime=.4, streak=.25)), V1: ('#6f9a4c', .7, dict(edge=.5, wear='#a9c47c', primer='#567d3c', grime=.2, streak=0)), V2: ('#c98a4b', .75, dict(edge=.3, wear='#dba56b', primer='#a86f3a', grime=.4, streak=0)), V3: ('#b4553f', .5, dict(edge=.2, wear='#c97a58', primer='#9a4434', grime=.2, streak=0))})
proc('P_Brown', '#5c4636', .55, edge=.5, wear='#8a6f58', primer='#4a382b', grime=.35, streak=0); st.flats(); pbr('M_Glass', color='#9db4b8', rough=.06, alpha=.3, double=True); pbr('M_HeadLight', color='#fff3d6', rough=.2, emit=('#fff0c8', 2.2)); pbr('M_TailLight', color='#8f2f25', rough=.25, emit=('#a3281c', .5)); pbr('M_Amber', color='#d98a2c', rough=.25, emit=('#d9821c', .6)); D = math.radians
def scr(g, pts, ax, r=.012, m=S): [g.lathe(p, ax, [(-.003, r), (.006, r), (.009, r * .75)], m, 6, (False, True)) for p in pts]
ZF, ZR, RW = -1.68, 1.42, .39   # 前後輪心與輪半徑
# ---------- 駕駛室 ----------
FR = [(.42, -2.44), (.6, -2.47), (.95, -2.49), (1.2, -2.485), (1.38, -2.47), (1.44, -2.455), (2.2, -2.27), (2.29, -2.24), (2.36, -2.16), (2.405, -2.0)]; WX = [(.42, .97), (.6, .995), (.95, 1.0), (1.2, 1.0), (1.38, .985), (1.44, .975), (2.2, .9), (2.29, .885), (2.36, .82), (2.405, .68)]; ZB = -1.0
def outline(y, off=0., zb=ZB, zcut=None):
    """駕駛室水平截面；索引固定：0-6 右前角、7-13 左前角、14-18 左後角、19-23 右後角。"""
    f = np.interp(y, *zip(*FR)); w = np.interp(y, *zip(*WX)); t = max(0, (y - 2.29) / .115); rb = ZB - t * .22 if zcut is None else zcut; r, q = .16, .07; o = []
    for i in range(7): a = D(i * 15); o.append((w - r + r * math.cos(a), f + r - r * math.sin(a)))
    for i in range(7): a = D(90 + i * 15); o.append((-w + r + r * math.cos(a), f + r - r * math.sin(a)))
    for i in range(5): a = D(180 + i * 22.5); o.append((-w + q + q * math.cos(a), rb - q - q * math.sin(a)))
    for i in range(5): a = D(270 + i * 22.5); o.append((w - q + q * math.cos(a), rb - q - q * math.sin(a)))
    cx, cz = 0, (f + rb) / 2; k = lambda v, c, h: c + (v - c) * (1 - off / h); return [(k(x, cx, w), y, k(z, cz, (rb - f) / 2)) for x, z in o]
def cab():
    g = G(); g.loft([outline(y) for y in (.93, 1.06, 1.2)], F); g.loft([outline(1.2, -.006), outline(1.215, -.009), outline(1.245, -.009), outline(1.26, -.004)], Y); g.loft([outline(1.25), outline(1.38), outline(1.415, .004), outline(1.42, .02)], C); g.loft([outline(1.39, .05), outline(1.424, .05)], X)
    g.loft([outline(y, zcut=-2.12) for y in (.42, .6, .95)], F)      # 前下段
    for s in (-1, 1):
        arch = [(ZF + .47 * math.cos(a), RW + .47 * math.sin(a)) for a in np.linspace(D(7), D(173), 19)]; g.extrude([(-1.0, .94), (-1.0, .45)] + arch + [(-2.2, .45), (-2.2, .94)], *sorted((s * .62, s * 1.0)), F, 'x', .008); g.sweep([(s * 1.0, y, z) for z, y in arch], .026, GR, 10); g.quad([(s * .62, .3, -1.2), (s * .62, .3, -2.15), (s * .62, .95, -2.15), (s * .62, .95, -1.2)][::s], X)
    # 立柱、車頂
    ys = [1.415, 1.8, 2.16]
    for a, b in ((0, 7), (7, 14), (14, 19), (19, 24)):
        idx = list(range(a, b)); 
        def pil(y):
            o, n = outline(y), outline(y, .055); e = []
            if a == 14: idx2 = idx; o = o[:14] + [(p[0], p[1], p[2]) for p in o[14:]]
            return [o[i] for i in idx] + [n[i] for i in reversed(idx)]
        g.loft([pil(y) for y in ys], C)
    for s in (-1, 1): g.box((s * .9 - .035, 1.41, -1.24), (s * .9 + .02, 2.17, -1.07), C, .008) if False else None
    g.loft([outline(2.14, .06), outline(2.14, 0), outline(2.29), outline(2.36), outline(2.405), outline(2.42, .12)], C); g.loft([outline(2.15, -.022), outline(2.162, -.03), outline(2.178, -.03), outline(2.19, -.02)], C)
    # 後圍板（留小後窗）
    g.box((-.86, 1.41, -1.05), (.86, 1.62, -1.005), C, .004); [g.box(tuple(sorted((s * .5, s * .86))[:1]) + (1.6, -1.05), tuple(sorted((s * .5, s * .86))[1:]) + (2.16, -1.005), C, .004) for s in (-1, 1)]
    # 玻璃與膠條
    def pane(i, j, y0, y1, off=.022):
        a, b, c, d = outline(y0, off)[i], outline(y0, off)[j], outline(y1, off)[j], outline(y1, off)[i]; g.add([V(a), V(b), V(c), V(d)], [(0, 1, 2, 3)], 'M_Glass', False); q = [V(p) for p in (a, b, c, d)]; m = sum(q, V()) / 4; g.sweep([tuple(p) for p in q], .014, X, 8, closed=True)
    pane(6, 7, 1.42, 2.14); pane(13, 14, 1.42, 2.14); pane(23, 0, 1.42, 2.14); g.add([V(p) for p in ((-.5, 1.62, -1.03), (.5, 1.62, -1.03), (.5, 2.14, -1.03), (-.5, 2.14, -1.03))], [(0, 1, 2, 3)], 'M_Glass', False)
    # 車室：儀表台、座椅、方向盤（左駕）
    g.extrude([(-2.38, 1.42), (-2.08, 1.42), (-2.05, 1.48), (-2.14, 1.545), (-2.36, 1.52)], -.84, .84, X, 'x', .015); g.box((-.62, 1.5, -2.14), (-.24, 1.6, -2.06), X, .02); [g.lathe((x, 1.55, -2.06), (0, 0, 1), [(0, .036), (.004, .034)], 'M_Cream', 20, (False, True)) for x in (-.5, -.36)]
    c = V((-.43, 1.62, -1.92)); a = V((0, .82, .57)).normalized(); u = a.cross(V((1, 0, 0))); g.sweep([tuple(c + V((1, 0, 0)) * .19 * math.cos(q) + u * .19 * math.sin(q)) for q in np.linspace(0, math.tau, 33)[:-1]], .013, GR, 8, closed=True); [g.sweep([tuple(c - a * .02), tuple(c + V((1, 0, 0)) * .19 * math.cos(D(q)) + u * .19 * math.sin(D(q)))], .009, S, 6) for q in (0, 180, 270)]; g.sweep([tuple(c), tuple(c - a * .2)], .02, X, 10)
    for x in (-.43, .43): g.T = tr(x, 1.4, -1.22) @ rot('X', 8); g.rbox((-.24, 0, -.07), (.24, .48, .05), .07, 'P_Brown', 'z', .025); g.rbox((-.13, .5, -.05), (.13, .66, .04), .05, 'P_Brown', 'z', .02); [g.sweep([(q, .46, 0), (q, .54, 0)], .008, S, 6) for q in (-.06, .06)]; [g.box((-.2 + i * .1, .04, .045), (-.12 + i * .1, .44, .06), 'P_Brown', .008) for i in range(5)]; g.T = Matrix.Identity(4)
    # 車門：右門原廠、左門補過
    for s in (-1, 1):
        x = 1.0; P = [(-2.22, .985), (-1.06, .985), (-1.06, 1.375), (-2.24, 1.375)]; P2 = [(-2.235, .972), (-1.045, .972), (-1.045, 1.385), (-2.255, 1.385)]; m = Y if s < 0 else F
        g.extrude(P2, *sorted((s * .964, s * 1.002)), X, 'x'); g.extrude([(-2.22, .985), (-1.06, .985), (-1.06, 1.195), (-2.23, 1.195)], *sorted((s * .98, s * 1.012)), m, 'x', .004); g.extrude([(-2.23, 1.255), (-1.06, 1.255), (-1.06, 1.375), (-2.24, 1.375)], *sorted((s * .97, s * 1.009)), m if s < 0 else C, 'x', .004); g.box((min(s * .98, s * 1.017), 1.198, -2.23), (max(s * .98, s * 1.017), 1.252, -1.06), Y if s > 0 else C, .004)
        g.box((min(s * 1.0, s * 1.018), 1.28, -1.24), (max(s * 1.0, s * 1.018), 1.345, -1.1), X, .006); g.sweep([(s * 1.012, 1.325, -1.225), (s * 1.045, 1.325, -1.215), (s * 1.045, 1.325, -1.125), (s * 1.012, 1.325, -1.115)], .009, B, 8)
        for y in (1.05, 1.31): g.lathe((s * 1.022, y - .045, -2.24), (0, 1, 0), [(0, .016), (.028, .016), (.03, .0135), (.032, .016), (.058, .016), (.06, .0135), (.062, .016), (.09, .016)], S, 12); g.box((min(s * 1.0, s * 1.018), y - .035, -2.22), (max(s * 1.0, s * 1.018), y + .035, -2.13), S, .004); scr(g, [(s * 1.018, y + d, -2.155) for d in (-.02, .02)], (s, 0, 0), .007, B)
        # 後照鏡
        g.sweep([(s * .985, 1.46, -2.36), (s * 1.13, 1.52, -2.42), (s * 1.17, 1.6, -2.42), (s * 1.17, 1.98, -2.4), (s * 1.12, 2.06, -2.36), (s * .925, 2.1, -2.26)], .011, X, 8); g.rbox((s * 1.18 - .085, 1.6, -2.4), (s * 1.18 + .085, 1.95, -2.345), .035, GR, 'z', .012); g.rbox((s * 1.18 - .07, 1.617, -2.348), (s * 1.18 + .07, 1.933, -2.342), .025, B, 'z', .001); [g.box((s * 1.17 - .022, y - .015, -2.425), (s * 1.17 + .022, y + .015, -2.395), S, .003) for y in (1.68, 1.87)]
        g.box((min(s * .7, s * 1.02), .36, -1.17), (max(s * .7, s * 1.02), .4, -1.0), S, .006); [g.box((min(s * .74, s * 1.0), .398, -1.15 + i * .045), (max(s * .74, s * 1.0), .406, -1.13 + i * .045), B, .002) for i in range(4)]
    g.extrude([(-1.98, 1.02), (-1.42, 1.01), (-1.36, 1.05), (-1.37, 1.17), (-1.95, 1.18), (-2.0, 1.14)], -1.017, -1.006, RAW, 'x', .002); scr(g, [(-1.017, y, z) for z in np.linspace(-1.93, -1.43, 6) for y in (1.04, 1.155)], (-1, 0, 0), .007, B)
    # 車頭：格柵、頭燈、方向燈、牌照、雨刷座
    g.rbox((-.5, .72, -2.503), (.5, .9, -2.44), .03, X, 'z', .006); [g.box((-.47, .742 + i * .036, -2.515), (.47, .757 + i * .036, -2.49), S, .003) for i in range(4)]
    for s in (-1, 1): p = (s * .72, .8, -2.47); g.lathe(p, (0, 0, -1), [(0, .125), (.035, .125), (.045, .115), (.045, .098), (.02, .095)], S, 32, (True, False)); g.lathe((s * .72, .8, -2.488), (0, 0, -1), [(0, .097), (.012, .085), (.02, .055), (.023, .001)], 'M_HeadLight', 28, (False, False)); g.rbox((s * .72 - .09, 1.0, -2.51), (s * .72 + .09, 1.06, -2.47), .02, 'M_Amber', 'z', .008); g.rbox((s * .72 - .1, .99, -2.5), (s * .72 + .1, 1.07, -2.46), .025, X, 'z', .003)
    g.text('電力 17', (0, 1.055, -2.4985), .11, 'M_Cream', rot('Y', 180), .003); g.rbox((-1.06, .4, -2.55), (1.06, .59, -2.46), .04, X, 'z', .015); [g.box((s * .5 - .05, .38, -2.44), (s * .5 + .05, .56, -2.2), I, .006) for s in (-1, 1)]; g.box((-.17, .44, -2.556), (.17, .55, -2.549), 'M_Cream', .002); g.text('補-0417', (0, .495, -2.5575), .06, 'M_Black', rot('Y', 180), .001); [g.sweep([(s * .75, .47, -2.54), (s * .75, .47, -2.548 + .0), (s * .75, .43, -2.549), (s * .75, .4, -2.53)], .014, Y, 8) for s in (-1, 1)]; [g.box((s * .97 - .06, .42, -2.552), (s * .97 + .06, .57, -2.5), Y, .006) for s in (-1, 1)]
    g.lathe((0, 1.4, -2.462), (0, .24, -.97), [(0, .03), (.03, .028), (.034, .02)], X, 14)
    # 車頂：警示燈與舊燈架
    g.box((-.36, 2.415, -1.72), (.36, 2.43, -1.6), X, .004); [g.lathe((x, 2.428, -1.66), (0, 1, 0), [(0, .055), (.012, .055), (.014, .045), (.055, .043), (.07, .03)], m, 20) for x, m in ((-.26, 'M_Amber'), (.26, 'M_Amber'))]; [g.sweep([(s * .74, 2.36, -2.0), (s * .74, 2.44, -1.98), (s * .74, 2.44, -1.36), (s * .74, 2.36, -1.34)], .014, X, 8) for s in (-1, 1)]; g.sweep([(.8, 2.3, -1.12), (.84, 2.34, -1.1), (.84, 2.45, -1.1)], .006, X, 6); return g
def wiper():
    """單雨刷：原點在轉軸，繞擋風玻璃法線；單位旋轉＝停在斜位。"""
    g = G(); g.lathe((0, 0, .0), (0, 0, -1), [(0, .02), (.018, .02), (.024, .014)], B, 14); g.sweep([(0, 0, -.012), (-.1, .06, -.03), (-.33, .24, -.026)], [.009, .007, .006], S, 8); a, b = V((-.16, .47, -.012)), V((-.5, .02, -.012)); g.sweep([tuple(a), tuple(b)], .006, X, 6); g.sweep([tuple(a + V((0, 0, .007))), tuple(b + V((0, 0, .007)))], .004, GR, 6); g.sweep([tuple(a.lerp(b, .25)), (-.33, .245, -.028), tuple(a.lerp(b, .75))], .004, S, 6); return g
def wheel(dual):
    """車輪：原點在輪心，軸向 X，外側朝 +X。"""
    g = G()
    for x0 in ((-.12,) if not dual else (-.26, .0)):
        w = .24; p = [(x0 + .03, .235), (x0 + .008, .25), (x0 - .004, .3), (x0 + .004, .345), (x0 + .025, .372), (x0 + .04, .377), (x0 + .078, .381), (x0 + .08, .368), (x0 + .092, .368), (x0 + .094, .382), (x0 + w - .094, .382), (x0 + w - .092, .368), (x0 + w - .08, .368), (x0 + w - .078, .381), (x0 + w - .04, .377), (x0 + w - .025, .372), (x0 + w - .004, .345), (x0 + w + .004, .3), (x0 + w - .008, .25), (x0 + w - .03, .235)]; g.lathe((0, 0, 0), (1, 0, 0), p, R, 64, (False, False))
        for i in range(40): g.T = rot('X', i * 9 + (0 if x0 else 4)); [g.box((x0 + a, .372, -.016), (x0 + b, .39, .016), R, .003) for a, b in ((.008, .076), (.098, w - .098), (w - .076, w - .008))]; g.T = Matrix.Identity(4)
        g.lathe((0, 0, 0), (1, 0, 0), [(x0 + .028, .19), (x0 + .024, .238), (x0 + .034, .246), (x0 + .05, .236), (x0 + w - .05, .236), (x0 + w - .034, .246), (x0 + w - .024, .238), (x0 + w - .028, .19)], C, 40, (False, False))
    o = .24 if dual else .12; k = o - (.12 if dual else .035)   # 輪碟面
    g.lathe((0, 0, 0), (1, 0, 0), [(k - .012, .001), (k - .012, .228)], X, 40, (False, False)); g.lathe((0, 0, 0), (1, 0, 0), [(k - .01, .236), (k, .23), (k + .004, .2), (k + .022, .165), (k + .022, .1), (k + .01, .09), (k + .01, .001)], C, 40, (False, False)); g.lathe((0, 0, 0), (-1, 0, 0), [(.0 if dual else .06, .236), (.0 if dual else .06, .001)], X, 40, (False, False))
    if dual: g.lathe((0, 0, 0), (1, 0, 0), [(o - .026, .2352), (k - .005, .2325)], C, 40, (False, False))
    for i in range(6): a = D(i * 60); g.T = rot('X', i * 60); g.rbox((k + .0215, .118, -.0) if False else (k + .004, .183, -.03), (k + .0145, .213, .03), .012, 'P_Black', 'x', .001); g.T = Matrix.Identity(4); b = D(i * 60 + 30); g.lathe((k + .02, .132 * math.cos(b), .132 * math.sin(b)), (1, 0, 0), [(0, .017), (.004, .017), (.005, .0125), (.02, .0125), (.024, .008)], B, 6)
    g.lathe((k + .008, 0, 0), (1, 0, 0), [(0, .075), (.05, .07), (.06, .058), (.064, .03)], S, 24); return g
def chassis():
    g = G(); BED = .94
    for s in (-1, 1):
        g.extrude([(s * .42, .54), (s * .36, .54), (s * .36, .56), (s * .4, .57), (s * .4, .69), (s * .36, .7), (s * .36, .72), (s * .42, .72)], -2.25, 2.4, X, 'z'); g.box((s * .42 - .03, .72, -.9), (s * .42 + .03, .84, 2.42), I, .006)
        for z0, w in ((ZF, .33), (ZR, .5)):   # 板簧與避震
            for i in range(4): l = w * (1 - i * .2); g.sweep([(s * .47, .5 - .012 * i - .07 * (1 - (q / w) ** 2) + .02, z0 + q) for q in np.linspace(-l, l, 9)], .008, I, 4); 
            g.box((s * .47 - .05, .38, z0 - .05), (s * .47 + .05, .47, z0 + .05), I, .006); [g.box((s * .44 - .02, .48, z0 + q * w - .025), (s * .47 + .03, .66, z0 + q * w + .025), I, .006) for q in (-1, 1)]; g.lathe((s * .52, .42, z0 + .1), (0, 1, .1), [(0, .025), (.13, .025), (.131, .034), (.27, .034)], Y, 14)
        # 後輪罩：左為原色、右為未上漆金屬
        m = RAW if s > 0 else F; a = np.linspace(D(8), D(172), 21); o = [(ZR + .5 * math.cos(q), RW + min(.5 * math.sin(q), .46)) for q in a]; n = [(ZR + .488 * math.cos(q), RW + min(.488 * math.sin(q), .448)) for q in a]; g.extrude(o + n[::-1], *sorted((s * .6, s * 1.085)), m, 'x'); g.sweep([(s * 1.085, y, z) for z, y in o], .011, m, 8); [g.box((min(s * .42, s * .62), .74, ZR + q - .02), (max(s * .42, s * .62), .78, ZR + q + .02), I, .004) for q in (-.3, .3)]
        if s > 0: scr(g, [(s * 1.05, RW + .5 * math.sin(q) + .0, ZR + .5 * math.cos(q)) for q in (D(20), D(40), D(140), D(160))], (0, 0, 1), .001) if False else None; scr(g, [(x, RW + .46, ZR + z) for x in (.66, 1.03) for z in (-.1, 0, .1)], (0, 1, 0), .009, B)
        g.box((min(s * .62, s * 1.06), .17, ZR + .52), (max(s * .62, s * 1.06), .52, ZR + .532), GR, .004); g.box((min(s * .7, s * .98), .2, ZR + .53), (max(s * .7, s * .98), .25, ZR + .536), 'M_Cream', .001)
        # 側防護欄
        [g.box((min(s * 1.0, s * 1.03), y, -.86), (max(s * 1.0, s * 1.03), y + .05, .86), C if y > .5 else Y, .008) for y in (.42, .6)]; [g.box((min(s * .42, s * .985), .64, z - .025), (max(s * .42, s * .985), .68, z + .025), I, .005) or g.box((s * .985 - .015, .42, z - .025), (s * .985 + .015, .68, z + .025), I, .004) for z in (-.7, .1, .78)]
    for z in (-2.0, -1.1, -.3, .5, 2.0, 2.36): g.box((-.38, .57, z - .035), (.38, .68, z + .035), X, .006)
    for z, r in ((ZF, .045), (ZR, .055)): g.lathe((-.6, RW, z), (1, 0, 0), [(0, r), (1.2, r)], I, 16)
    g.lathe((-.0, RW, ZR - .17), (0, 0, 1), [(0, .06), (.05, .13), (.13, .16), (.22, .16), (.3, .13), (.33, .06)], I, 24); g.sweep([(0, .5, -.95), (0, RW + .02, ZR - .15)], .04, S, 14); g.box((-.3, .46, -2.1), (.3, .92, -1.15), X, .04); g.box((-.2, .4, -1.2), (.2, .74, -.75), I, .05)
    g.rbox((-.96, .42, -.62), (-.5, .74, .0), .07, S, 'z', .02); [g.box((-.97, .415, z - .02), (-.49, .75, z + .02), X, .003) for z in (-.5, -.12)]; g.lathe((-.85, .74, -.31), (0, 1, 0), [(0, .035), (.025, .035)], X, 16); g.box((.52, .44, -.66), (.96, .74, -.1), C, .02); g.box((.955, .47, -.63), (.968, .71, -.13), F, .006); g.box((.964, .57, -.42), (.978, .61, -.34), B, .004)
    g.sweep([(.24, .5, -1.1), (.28, .46, -.6), (.28, .46, .2), (.3, .5, .85)], .032, RU, 12); g.lathe((.28, .46, -.45), (0, 0, 1), [(0, .04), (.03, .09), (.5, .09), (.53, .04)], RU, 20); g.sweep([(.3, .5, .85), (.3, .66, 1.1), (.3, .66, 1.75), (.3, .5, 2.1), (.3, .47, 2.4)], .028, RU, 12)
    # 載貨平台：木板面、鋼邊、綁環
    for z in np.arange(-.8, 2.45, .46): g.box((-1.0, .84, z - .03), (1.0, .905, z + .03), I, .004)
    for i in range(10): x = -.99 + i * .198; g.box((x + .003, .905, -.86), (x + .195, BED, 2.42), WD, .004)
    for s in (-1, 1): g.box((s * 1.03 - .04, .85, -.88), (s * 1.03 + .04, .95, 2.45), S, .008); g.box((s * 1.055 - .018, .95, -.86), (s * 1.055 + .018, 1.24, 2.41), F, .008); [g.box((s * 1.078 - .012, .87, z - .03), (s * 1.078 + .012, 1.25, z + .03), I, .004) for z in (-.8, 0, .8, 1.6, 2.36)]; [g.ring((s * 1.034, 1.06, z), (s, 0, 0), .022, .032, .008, B, 14, .002) if False else g.box((s * 1.03 - .012, 1.05, z - .03), (s * 1.03 + .012, 1.1, z + .03), S, .004) for z in (-.4, .4, 1.2, 2.0)]; g.text('重建補給', (s * 1.0745, 1.09, .4), .13, 'M_Cream', rot('Y', 90 * s), .002)
    g.box((-1.07, .85, 2.41), (1.07, .94, 2.46), S, .008); g.box((-1.07, .94, -.9), (1.07, 1.06, -.86), F, .006); [g.box((x - .03, .94, -.91), (x + .03, 1.86, -.85), F, .008) for x in (-1.04, -.35, .35, 1.04)]; [g.box((-1.06, y, -.905), (1.06, y + .05, -.855), F, .008) for y in (1.4, 1.81)]; g.box((-1.03, 1.06, -.888), (1.03, 1.4, -.872), F, .002)
    for s in (-1, 1): g.box((s * .82 - .19, .64, 2.4), (s * .82 + .19, .8, 2.45), X, .008); [g.rbox((s * .82 + a - .05, .665, 2.448), (s * .82 + a + .05, .775, 2.468), .02, m, 'z', .006) for a, m in ((-.115 * s, 'M_Cream'), (0, 'M_Amber'), (.115 * s, 'M_TailLight'))]; g.box((s * .82 - .02, .78, 2.38), (s * .82 + .02, .86, 2.42), I, .003)
    g.box((-.6, .5, 2.4), (.6, .6, 2.47), Y, .01); [g.box((x - .04, .55, 2.3), (x + .04, .72, 2.42), I, .005) for x in (-.4, .4)]; g.box((-.17, .67, 2.44), (.17, .78, 2.447), 'M_Cream', .001); g.box((-.17, .67, 2.41), (.17, .78, 2.441), X, .002); g.text('補-0417', (0, .725, 2.4485), .06, 'M_Black', None, .001); return g
def tailgate():
    """尾板：原點在下緣鉸軸，繞 X；單位旋轉＝關上，+90 度＝向後放平。"""
    g = G(); g.box((-1.035, .015, -.018), (1.035, .3, .018), F, .008); [g.box((x - .03, -.012, .016), (x + .03, .3, .032), I, .004) or g.lathe((x - .05, 0, .01), (1, 0, 0), [(0, .016), (.1, .016)], B, 12) for x in (-.8, 0, .8)]; [g.box((s * .98 - .03, .2, .016), (s * .98 + .03, .25, .04), B, .004) for s in (-1, 1)]; g.text('17', (-.4, .16, .0195), .14, 'M_Cream', None, .002); g.extrude([(.15, .05), (.7, .05), (.7, .25), (.15, .25)], .017, .0195, Y, 'z'); [g.extrude([(.2 + i * .1, .05), (.25 + i * .1, .05), (.31 + i * .1, .25), (.26 + i * .1, .25)], .019, .0205, X, 'z') for i in range(4)]; return g
H = place('hauler', None, st.col); o = {}
def A(k, g, par, loc=(0, 0, 0), sm=32): o[k] = st.put(g, k, par, loc, sm); return o[k]
A('Hauler_Cab', cab(), H); A('Hauler_Chassis', chassis(), H); wp = A('Pivot_Wiper', wiper(), H, (0, 1.408, -2.492)); wp.rotation_euler = (D(14), 0, 0)
o['fl'] = st.put(wheel(False), 'Pivot_Wheel_FR', H, (.9, RW, ZF)); f2 = st.inst('Pivot_Wheel_FL', o['fl'], H, (-.9, RW, ZF), 180); o['rl'] = st.put(wheel(True), 'Pivot_Wheel_RR', H, (.82, RW, ZR)); st.inst('Pivot_Wheel_RL', o['rl'], H, (-.82, RW, ZR), 180)
A('Pivot_Tailgate', tailgate(), H, (0, .955, 2.44)); st.empty('Dock_Bed', H, (0, .94, .78), rx=-90)
# ---------- 載荷：原點在底面中心，佔 1.9 × 3.0 m ----------
def skid(m=I):
    g = G(); [g.box((s * .8 - .06, 0, -1.45), (s * .8 + .06, .08, 1.45), m, .008) for s in (-1, 1)]; g.box((-.06, 0, -1.45), (.06, .08, 1.45), m, .008); [g.box((-.94, .08, z - .05), (.94, .11, z + .05), m, .005) for z in np.linspace(-1.4, 1.4, 8)]; return g
def tote(m):
    """周轉箱 0.6 × 0.42 × 0.36，原點在底面中心。"""
    g = G(); o_ = lambda k: rrect(.58 + k, .4 + k, .05, 3); P = rrect(.6, .42, .05, 3); g.layers(P, [(0, .028), (.02, .02), (.29, .006)], m, 'y', (True, True)); g.layers(P, [(.285, .0), (.3, -.006), (.325, -.006), (.335, .002)], m, 'y'); [g.box((s * .16 - .045, .335 - .002, z - .05), (s * .16 + .045, .347, z + .05), m, .004) for s in (-1, 1) for z in (-.09, .09)]
    for s in (-1, 1): [g.box((-.22 + i * .11, .04, s * .196 - .006), (-.2 + i * .11, .27, s * .205 + .004), m, .003) for i in range(5)]; g.rbox((s * .3 - .012, .2, -.07), (s * .3 + .004, .25, .07), .01, X, 'x', .003)
    g.box((-.08, .1, .2), (.08, .2, .2125), 'M_Cream', .001); return g
def straps(ys, zs, w=.93):
    g = G()
    for z in zs:
        h = ys(z); p = [(-w - .01, .02), (-w - .012, h - .03), (-w + .02, h + .006), (w - .02, h + .006), (w + .012, h - .03), (w + .01, .02)]
        for a, b in zip(p[:-1], p[1:]): a, b = V((a[0], a[1], z)), V((b[0], b[1], z)); n = (b - a).cross(V((0, 0, 1))).normalized() * .003; q = V((0, 0, .025)); g.add([a - n - q, a + n - q, a + n + q, a - n + q, b - n - q, b + n - q, b + n + q, b - n + q], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], W)
        g.box((w + .006, h * .45, z - .035), (w + .045, h * .45 + .14, z + .035), S, .006); g.box((w + .035, h * .45 + .04, z - .025), (w + .06, h * .45 + .17, z + .025), Y, .005); [g.box((s * (w + .01) - .012, .0, z - .04), (s * (w + .01) + .012, .06, z + .04), S, .004) for s in (-1, 1)]
    return g
c1 = place('Cargo_Parts', None, st.col); A('Parts_Skid', skid(), c1); A('Tote_Teal', tote(T), c1, (-.61, .11, -1.2)); A('Tote_Cream', tote(C), c1, (0, .11, -1.2)); A('Tote_Yellow', tote(Y), c1, (.61, .11, -1.2)); keys = ['Tote_Teal', 'Tote_Cream', 'Tote_Yellow']; n = 0
for l in range(3):
    for iz in range(6 if l < 2 else 3):
        for ix in range(3):
            if l == 0 and iz == 0: continue
            n += 1; kk = keys[(ix * 2 + iz + l) % 3 if (ix + iz * 2 + l) % 4 else 0]; st.inst(f'Tote_{n:02d}', o[kk], c1, ((ix - 1) * .61, .11 + l * .345, -1.2 + iz * .48), 0)
A('Parts_Straps', straps(lambda z: 1.147 if z < .1 else .802, (-1.08, -.36, .6, 1.08)), c1)
def crate():
    """有空隙的蔬果木筐 0.6 × 0.44 × 0.3，原點在底面中心。"""
    g = G(); [g.box((a * .285 - .015, 0, b * .205 - .015), (a * .285 + .015, .3, b * .205 + .015), SL, .003) for a in (-1, 1) for b in (-1, 1)]
    for y in (.02, .12, .22): [g.box((-.3, y, s * .222 - .006), (.3, y + .06, s * .222 + .002 + .004), SL, .002) for s in (-1, 1)]; [g.box((s * .302 - .005, y, -.215), (s * .302 + .005, y + .06, .215), SL, .002) for s in (-1, 1)]
    [g.box((-.28 + i * .115, .012, -.215), (-.18 + i * .115, .022, .215), SL, .002) for i in range(5)]; return g
def ball(g, p, r, m, sq=.9, n=12, lobes=0, seed=0):
    ks = 7; g.loft([[(p[0] + r * math.sin(f) * math.cos(a) * (1 + .07 * math.sin(a * lobes + seed)), p[1] - r * sq * math.cos(f), p[2] + r * math.sin(f) * math.sin(a) * (1 + .07 * math.sin(a * lobes + seed))) for a in np.linspace(0, math.tau, n + 1)[:-1]] for f in np.linspace(.12, math.pi - .12, ks)], m)
def veg(kind):
    """筐內作物：只做露出上緣的一層。"""
    g = G(); rg = np.random.default_rng(kind + 3); g.box((-.27, .05, -.19), (.27, .17, .19), (V1, V2, V3)[kind], .03)
    if kind == 0:
        for ix in range(3):
            for iz in range(2): p = V((-.18 + ix * .18, .225, -.09 + iz * .18)); ball(g, p, .085, V1, .85, 14, 5, ix + iz); 
            for iz in range(2):
                p = V((-.18 + ix * .18, .225, -.09 + iz * .18))
                for k in range(5): a = k * 1.257 + ix; d = V((math.cos(a), 0, math.sin(a))); t = V((-d.z, 0, d.x)); q = [p + d * .07 + V((0, -.05, 0)) - t * .04, p + d * .07 + V((0, -.05, 0)) + t * .04, p + d * .105 + V((0, .03, 0)) + t * .055, p + d * .1 + V((0, .085, 0)), p + d * .105 + V((0, .03, 0)) - t * .055]; g.quad([q[0], q[1], q[2], q[4]], V1, True); g.quad([q[4], q[2], q[3]], V1, True);
    elif kind == 1: [g.sweep([(x - .08, y, z), (x, y + .008, z + .01), (x + .1, y - .004, z)], [.014, .03, .036], V2, 9) for x, y, z in [(-.16 + .17 * (i % 3), .19 + .045 * (i // 6), -.15 + .06 * (i % 6)) for i in range(12)]]
    else: [ball(g, (-.21 + .105 * (i % 5) + rg.normal() * .006, .2 + .012 * (i % 2), -.14 + .094 * (i // 5)), .05, V3, .92, 10) for i in range(20)]
    return g
c2 = place('Cargo_Food', None, st.col); A('Food_Skid', skid(WD), c2); A('Crate', crate(), c2, (-.62, .11, -1.2)); [A(f'Veg_{k}', veg(i), o['Crate'] if i == 0 else c2) for i, k in enumerate(('Cabbage', 'Carrot', 'Tomato'))]; n = 0; first = {}
for l in range(3):
    for iz in range(6):
        for ix in range(3):
            if l == 2 and (iz < 3 or iz == 5): continue
            top = l == 2 or (l == 1 and iz in (0, 1, 2, 5)); p = ((ix - 1) * .62, .11 + l * .3, -1.2 + iz * .48)
            if (l, iz, ix) != (0, 0, 0): n += 1; st.inst(f'Crate_{n:02d}', o['Crate'], c2, p)
            if top or ix != 1:
                k = ('Cabbage', 'Carrot', 'Tomato')[(iz + ix + l) % 3]; v = o[f'Veg_{k}']
                if k not in first: first[k] = 1; v.parent = c2; v.location = conv(p)
                else: st.inst(f'Veg_{k}_{n:02d}', v, c2, p)
def canvas():
    """帆布與三道彎架：蓋住前半，後半露出菜筐。"""
    g = G(); arc = lambda z, k=0.: [(-.955 - k, .12, z), (-.957 - k, .62, z)] + [((.957 + k) * -math.cos(a), .74 + (.5 + k) * math.sin(a) ** .8, z) for a in np.linspace(.12, math.pi - .12, 15)] + [(.957 + k, .62, z), (.955 + k, .12, z)]
    for z in (-1.42, -.78, -.12): g.sweep(arc(z), .016, S, 8)
    zs = np.linspace(-1.47, -.02, 25); P = []; N = len(arc(0)); wv = lambda z, i: .02 + .018 * math.sin(z * 9.8 + 1.4) ** 2 * -1 + .006 * math.sin(i * 1.7 + z * 14)
    for sgn in (0, 1):
        for z in zs:
            q = arc(z, wv(z, 1) + (.0 if sgn else .008)); P += [V((x, y + (.03 * math.sin(z * 11 + (x > 0) * 2) if i in (0, N - 1) else .004 * math.sin(i * 2.1 + z * 13)), zz)) for i, (x, y, zz) in enumerate(q)]
    M = len(zs); fs = [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(M - 1) for i in range(N - 1)]; k = M * N; fs2 = [tuple(reversed([v + k for v in f])) for f in fs]; e = [(j * N, (j + 1) * N, (j + 1) * N + k, j * N + k) for j in range(M - 1)] + [((j + 1) * N + N - 1, j * N + N - 1, j * N + N - 1 + k, (j + 1) * N + N - 1 + k) for j in range(M - 1)] + [(i + 1, i, i + k, i + 1 + k) for i in range(N - 1)] + [((M - 1) * N + i, (M - 1) * N + i + 1, (M - 1) * N + i + 1 + k, (M - 1) * N + i + k) for i in range(N - 1)]
    g.add(P, fs + fs2 + e, CV); r = [(x, y, z) for z in (.04,) for x, y, _ in arc(z, .012)]; g.sweep([(x, y + .012, .0 + .012 * math.sin(i * 1.3)) for i, (x, y, z) in enumerate(r)], .045, CV, 10)
    for z in (-1.2, -.95, -.6, -.35): [g.sweep([(s * .985, .2, z), (s * .99, .1, z + .02), (s * .95, .05, z)], .005, W, 6) or g.ring((s * .992, .19, z), (s, 0, 0), .009, .018, .004, B, 10, .001) for s in (-1, 1)]
    return g
A('Food_Canvas', canvas(), c2); A('Food_Straps', straps(lambda z: 1.02 if z < 1. else .72, (.48, )), c2)
c3 = place('Cargo_Scrap', None, st.col); g = skid(); [g.box((s * .9 - .035, .09, z - .05), (s * .9 + .035, .78, z + .05), Y, .008) for s in (-1, 1) for z in (-1.0, 1.0)]; [g.box((-.9, .11, z - .05), (.9, .17, z + .05), WD, .006) for z in (-1.0, 0, 1.0)]; A('Scrap_Cradle', g, c3)
def hbeam(L):
    g = G(); [g.box((-.09, y, -L / 2), (.09, y + .014, L / 2), RU, .003) for y in (0, .186)]; g.box((-.006, .01, -L / 2), (.006, .19, L / 2), RU); return g
def bundle(L, r, rows, m, seed):
    """短管捆：兩道鋼束帶箍緊。原點在底面中心。"""
    g = G(); rg = np.random.default_rng(seed); pts = []; 
    for j, k in enumerate(rows): pts += [((i - (k - 1) / 2) * 2 * r, r + j * r * 1.732) for i in range(k)]
    for x, y in pts: a, b = -L / 2 + rg.random() * .16, L / 2 - rg.random() * .16; g.sweep([(x, y, a), (x, y, b)], r * .99, m, 14, 1, False, True, r * .82) if False else tube(g, x, y, a, b, r * .99, m)
    from scipy.spatial import ConvexHull
    cl = [(x + r * 1.03 * math.cos(q), y + r * 1.03 * math.sin(q)) for x, y in pts for q in np.linspace(0, math.tau, 13)[:-1]]; h = [cl[i] for i in ConvexHull(np.array(cl)).vertices]
    for z in (-L * .27, L * .27): g.extrude(h, z - .018, z + .018, B, 'z'); p = max(h, key=lambda q: q[1]); g.box((p[0] - .03, p[1] - .004, z - .024), (p[0] + .03, p[1] + .012, z + .024), S, .003)
    return g
def tube(g, x, y, a, b, r, m): g.lathe((x, y, a), (0, 0, 1), [(.0, r * .8), (0, r), (b - a, r), (b - a, r * .8), (b - a - .25, r * .8)], m, 14, (False, True)); g.lathe((x, y, a), (0, 0, 1), [(.25, .001), (.25, r * .8), (0, r * .8)], m, 14, (False, False))
def angles(L, n, seed):
    g = G(); rg = np.random.default_rng(seed)
    for i in range(n): d = rg.random() * .3; g.extrude([(-.11 + i * .012, i * .028), (.09 + i * .012, i * .028), (.09 + i * .012, i * .028 + .012), (-.098 + i * .012, i * .028 + .012), (-.098 + i * .012, i * .028 + .19), (-.11 + i * .012, i * .028 + .19)], -L / 2 + d, L / 2 - rg.random() * .3, RU if i % 2 else S, 'z', .001)
    return g
A('H_Beam', hbeam(2.5), c3, (-.68, .17, .05)); st.inst('H_Beam_2', o['H_Beam'], c3, (-.48, .17, -.1)); st.inst('H_Beam_3', o['H_Beam'], c3, (-.58, .37, .16), 1.5); A('Pipe_Bundle', bundle(2.4, .06, (5, 4, 3), S, 1), c3, (.02, .17, 0)); A('Pipe_Bundle_Yellow', bundle(1.7, .045, (6, 5, 4), Y, 2), c3, (.1, .47, -.25)); A('Rebar_Bundle', bundle(2.75, .022, (9, 10, 9, 8, 7), RU, 3), c3, (.62, .17, .08)); A('Angle_Iron', angles(2.1, 7, 5), c3, (.6, .38, .2)); st.inst('Pipe_Bundle_3', o['Pipe_Bundle_Yellow'], c3, (-.5, .57, .35), 4)
A('Scrap_Bands', straps(lambda z: .8, (-.62, .55), .9), c3)
T1 = ['Hauler_Cab', 'Hauler_Chassis', 'Pivot_Wiper', 'fl', 'rl', 'Pivot_Tailgate']; T2 = ['Parts_Skid'] + keys + ['Parts_Straps']; T4 = ['Scrap_Cradle', 'H_Beam', 'Pipe_Bundle', 'Pipe_Bundle_Yellow', 'Rebar_Bundle', 'Angle_Iron', 'Scrap_Bands']; T3 = [k for k in o if k not in T1 + T2 + T4]
w_ = ['Hauler_Chassis', 'fl', 'rl']; st.fix = ('Hauler_Cab', 'Hauler_Chassis'); st.nfix = 3
import life   # 長途車的生活痕跡：副駕座的保溫瓶與毯子、儀表板上的便當與膠帶、換過色的車門板、纏帶
CB = o['Hauler_Cab']; stick = life.stick; stick(st, CB, (3, 1.12, -1.62), (0, 1.12, -1.62), .3, .2, 'plate', 'P_YellowDull', 0, 'Story_DoorPlate'); stick(st, CB, (-3, 1.12, -1.62), (0, 1.12, -1.62), .24, .16, 'plate', 'P_Grey', 0, 'Story_DoorPlate_L'); stick(st, CB, (.62, .98, -4), (.62, .98, 0), .035, .2, 'tape', 'P_Cloth', 35, 'Story_NoseTape')
life.story(st, 'Story_Cab', CB, [(life.mug, .3, 1.548, -2.2, 40, .8), (life.tape, .62, 1.548, -2.2, 0, .8), (life.thermos, .12, 1.425, -1.45, 0, .85), (life.blankets, .5, 1.425, -1.25, 0, .62), (life.lunchbox, .5, 1.61, -1.25, 15, .7)])
st.atlas('Hauler', [o[k] for k in T1 if k not in w_]); st.atlas('HaulerUnder', [o[k] for k in w_]); st.atlas('CargoParts', [o[k] for k in T2]); st.atlas('CargoFood', [o[k] for k in T3]); st.atlas('CargoScrap', [o[k] for k in T4]); f = ['hauler.glb'] + [f'hauler_Cargo_{k}.glb' for k in ('Parts', 'Food', 'Scrap')]
st.spec['dims'] = [dict(file=f[0], node='hauler', size=[2.2, 2.5, 5.1], ground=1)] + [dict(file=a, node=a[7:-4], size=[1.9, None, 3.0], ground=1) for a in f[1:]]
st.spec['pivots'] = [dict(node=f'Pivot_Wheel_{n}', axis=[1, 0, 0], at=[x, RW, z]) for n, x, z in (('FL', -.9, ZF), ('FR', .9, ZF), ('RL', -.82, ZR), ('RR', .82, ZR))] + [dict(node='Pivot_Tailgate', axis=[1, 0, 0], at=[0, .955, 2.44]), dict(node='Pivot_Wiper'), dict(node='Dock_Bed', at=[0, .94, .78])]
for a, r in zip(f, (H, c1, c2, c3)): st.export(a, [r])
for i, r in enumerate((c1, c2, c3)): r.location = conv((3.2 + i * 2.6, 0, .78))
st.finish()
