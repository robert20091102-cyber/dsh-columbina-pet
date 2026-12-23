"""10 第一人稱救援器材。python build_rescue.py → rescue_LinkPlug.glb、rescue_TowReel.glb、rescue_RescueCase.glb、rescue.blend。
LinkPlug、TowReel 原點在握點（Grip）；RescueCase 原點在底面中心。插頭前端朝 -Z。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; import meshkit
meshkit.SCALE[0] = .15; st = Stage(__file__, 'rescue'); IV, R, BL, S, B, W, X, F, Y = 'P_Ivory', 'P_Rubber', 'P_Clip', 'P_Steel', 'P_Bright', 'P_Web', 'P_Black', 'P_Foam', 'P_Yellow'
procs({IV: ('#d9d2be', .42, dict(edge=.45, wear='#f0ecdf', primer='#c9c1ab', grime=.3, streak=.05, var=.07)), BL: ('#2f6fa8', .38, dict(edge=.45, wear='#8fb4d1', primer='#4b83b3', grime=.2, streak=0)), W: ('#c8bfa6', .92, dict(edge=.3, wear='#ded7c4', primer='#b5ac93', grime=.35, streak=0)), F: ('#33383a', .97, dict(edge=.2, wear='#474d4f', primer='#383e40', grime=.15, streak=0)), 'P_Tape': ('#b9b39c', .6, dict(edge=.6, wear='#8f8a77', primer='#a7a08a', grime=.35, streak=0))}); st.flats(); D = math.radians
def scr(g, pts, ax, r=.0032, m=B):
    for p in pts: g.lathe(p, ax, [(-.001, r), (.0008, r), (.0014, r * .8)], m, 12, (False, True)); g.lathe(V(p) + V(ax).normalized() * .00142, ax, [(0, r * .42), (.00005, r * .4)], 'M_Black', 6, (False, True))
def dee(r, z, flat=.62, k=22, sx=1., sy=1., dy=0.):
    """D 形防呆截面：圓弧在上，平面在下。"""
    a0 = math.asin(-flat); p = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(a0, math.pi - a0, k)]; return [(x * sx, y * sy + dy, z) for x, y in p]
# ---------- LinkPlug ----------
ZM = -.058   # 接合面
def plug():
    g = G(); g.loft([dee(.0205, ZM + .004), dee(.0205, ZM - .024), dee(.0195, ZM - .0255), dee(.0172, ZM - .0255), dee(.0172, ZM - .008)], S, (True, True))   # 金屬 D 殼
    for x, y in ((-.0085, .004), (0, .0095), (.0085, .004), (-.006, -.0055), (.006, -.0055)): g.lathe((x, y, ZM - .0085), (0, 0, -1), [(0, .0022), (.012, .0022), (.0135, .0013)], B, 10, (False, True))
    g.loft([dee(.0265, ZM), dee(.0282, ZM + .0015), dee(.0282, ZM + .009), dee(.0268, ZM + .0105)], X)       # 前緣黑膠圈＝接合面
    z = np.linspace(ZM + .0095, .03, 26); q = lambda t: 1 - .1 * math.exp(-((t + .012) / .011) ** 2) - .085 * math.exp(-((t - .012) / .01) ** 2); g.loft([dee(.0272, t, sx=q(t), sy=1 - (1 - q(t)) * .35) for t in z], IV)   # 殼身：兩側凹陷指槽
    zb = np.linspace(-.0215, .0215, 24); g.loft([dee(.0268, zb[0] - .0006, sx=q(zb[0]), sy=.985)] + [dee(.0281, t, sx=q(t), sy=(1 - (1 - q(t)) * .35)) for t in zb] + [dee(.0268, zb[-1] + .0006, sx=q(zb[-1]), sy=.985)], R)   # 指槽處一圈包膠
    zz = [(.028, .0282), (.0295, .0292), (.05, .0285)]; k = .05; secs = [dee(r, z_) for z_, r in zz]
    for i in range(6): r = .0265 - i * .0024; t = .052 + i * .0062; secs += [dee(r - .0022, t, .62 + i * .06), dee(r - .0022, t + .0014, .62 + i * .06), dee(r, t + .0024, .62 + i * .06), dee(r - .0006, t + .0056, .62 + i * .06)]
    g.loft(secs, R); g.lathe((0, 0, .086), (0, 0, 1), [(0, .0078), (.0145, .0078), (.016, .0066)], X, 16)      # 橡膠護套與出線
    g.box((-.012, .0258, .0225), (.012, .0287, .0282), 'P_Tape', .0008); scr(g, [(s * .0115, -.0168, z_) for s in (-1, 1) for z_ in (-.04, .02)], (0, -1, 0), .0026); g.box((-.004, -.0178, -.036), (.004, -.0165, .012), Y, .0006); g.text('LINK 2', (0, .02872, .0268), .0036, 'M_Black', rot('X', -90), .0002)
    for s in (-1, 1): g.box((s * .0085, .0225, -.032), (s * .0125, .0355, -.02), IV, .001); 
    return g
def latch():
    """斜向鎖扣：原點在銷軸，繞局部 X；單位旋轉＝扣住。"""
    g = G(); g.lathe((-.0135, 0, 0), (1, 0, 0), [(0, .0018), (.027, .0018)], B, 10); g.extrude([(-.0425, -.0045), (-.0405, -.0068), (-.0385, -.0045), (-.036, -.0025), (-.004, -.0035), (.004, -.004), (.021, .0025), (.0225, .0052), (.019, .0062), (.003, .0032), (-.034, .002), (-.0415, -.0008)], -.0078, .0078, BL, 'x', .0008); [g.box((-.006, .0035 + i * .0009, .006 + i * .0035), (.006, .0052 + i * .0009, .0075 + i * .0035), BL, .0004) for i in range(4)]; return g
def socket():
    """母座：原點在接合面中心，局部 -Z 為插入方向。"""
    g = G(); o = rrect(.074, .078, .01, 5, 0, .004); n = len(o); inn = [(.0212 * a[0] / .0205, .0212 * a[1] / .0205) for a in [(p[0], p[1]) for p in dee(.0205, 0, k=n)]]; ang = lambda p: math.atan2(p[1], p[0]); o.sort(key=ang); inn.sort(key=ang)
    sec = lambda L, z, k=1.: [(x * k, y * k + (1 - k) * .004, z) for x, y in L]; g.loft([sec(inn, -.03), sec(inn, -.0008), sec(inn, 0, 1.03), sec(o, 0, .975), sec(o, -.0014), sec(o, -.0085), sec(o, -.0095, .975), sec(o, -.0095, .72), sec(o, -.036, .7), sec(o, -.038, .64)], X)
    g.box((-.0112, .0292, -.006), (.0112, .0345, .0048), S, .001); scr(g, [(a * .0305, .004 + b * .0315, 0) for a in (-1, 1) for b in (-1, 1)], (0, 0, 1), .0036)
    for x, y in ((-.0085, .004), (0, .0095), (.0085, .004), (-.006, -.0055), (.006, -.0055)): g.ring((x, y, -.0298), (0, 0, 1), .0025, .0036, .006, B, 12, .0004)
    g.lathe((0, .004, -.037), (0, 0, -1), [(0, .013), (.008, .013), (.0095, .0105), (.018, .0105)], R, 18); return g
# ---------- TowReel ----------
CY = -.176   # 捲筒中心在握點下方
def reel():
    g = G(); c = (0, CY)
    for s in (-1, 1):
        d = lambda t: s * t; ringp = lambda r, z: [(r * math.cos(a), CY + r * math.sin(a), z) for a in np.linspace(0, math.tau, 65)[:-1]]
        L = [(.143, .033), (.1435, .031), (.154, .0305), (.158, .0335), (.1575, .0405), (.153, .0425), (.146, .0405), (.143, .037)]; L = L[::-1] if s < 0 else L
        P = [V(p) for r, z in L for p in ringp(r, d(z))]; k = len(L); g.add(P, [(j * 64 + i, j * 64 + (i + 1) % 64, (j + 1) % k * 64 + (i + 1) % 64, (j + 1) % k * 64 + i) for j in range(k) for i in range(64)], R)   # 包膠外圈
        for i in range(5): a = D(90 + i * 72); u = V((math.cos(a), math.sin(a), 0)); w = V((-math.sin(a), math.cos(a), 0)); o = V((0, CY, 0)); g.loft([[tuple(o + u * r + w * (h * q) + V((0, 0, d(z)))) for h, z in ((-1, .034), (1, .034), (1, .0385), (.72, .0402), (-.72, .0402), (-1, .0385))] for r, q in ((.034, .016), (.06, .011), (.12, .0125), (.146, .021))], IV)
        g.ring((0, CY, d(.034) if s > 0 else -.0415), (0, 0, 1), .012, .04, .0075, IV, 40, .0015); scr(g, [(.032 * math.cos(D(a)), CY + .032 * math.sin(D(a)), d(.0415)) for a in range(54, 414, 72)], (0, 0, s), .003)
    for a in (22, 158, 202, 338, 270): p = V((.151 * math.cos(D(a)), CY + .151 * math.sin(D(a)), -.034)); g.lathe(p, (0, 0, 1), [(0, .0052), (.068, .0052)], S, 12)
    for s in (-1, 1): g.box((s * .06 - .012, -.031, -.034), (s * .06 + .012, -.0215, .034), IV, .002)   # 提把座
    for x in (-.045, .045): g.box((x - .02, CY - .16, -.044), (x + .02, CY - .1475, .044), R, .003)        # 落地腳墊
    g.box((.1, CY - .115, -.031), (.128, CY - .087, .031), X, .003); g.box((.112, CY - .118, -.027), (.12, CY - .084, .027), B, .001)   # 出帶口
    g.box((-.045, CY - .095, .0402), (-.005, CY - .078, .0412), 'P_Tape', .0004) if False else None
    g.box((.024, CY + .06, .0315), (.05, CY + .085, .0445), X, .002); return g
def handle():
    g = G()
    for s in (-1, 1): g.sweep([(s * .06, -.026, 0), (s * .06, -.012, 0), (s * .054, -.0025, 0), (s * .044, 0, 0)], [.008, .0078, .0074, .0072], S, 12); g.lathe((s * .06, -.026, -.0125), (0, 0, 1), [(0, .006), (.025, .006)], B, 6)
    n = 15; g.sweep([(x, .0008 * math.cos(x * 60), 0) for x in np.linspace(-.048, .048, n)], [.0095, .0115] + [.0118 - .0012 * (i % 2) for i in range(n - 4)] + [.0115, .0095], R, 16); return g
def spool():
    """捲筒與扁帶：原點在軸心，繞局部 Z。"""
    g = G(); g.lathe((0, 0, -.029), (0, 0, 1), [(0, .045), (.0015, .047), (.0565, .047), (.058, .045)], IV, 40); [g.ring((0, 0, z), (0, 0, 1), .044, .083, .0022, X, 48, .0008) for z in (-.0292, .027)]; g.lathe((0, 0, -.043), (0, 0, 1), [(0, .0095), (.001, .0105), (.085, .0105), (.086, .0095)], B, 20)
    a = np.linspace(0, math.tau * 13, 13 * 40 + 1); rr = .048 + .0052 * a / math.tau; P = []   # 十三圈扁帶，一條連續螺旋
    for t, r in zip(a, rr):
        for z, h in ((-.025, 0), (.025, 0), (.0252, .0022), (-.0252, .0022)): w = .0009 * math.sin(t * 1.7 + r * 300); P.append(V(((r + h) * math.cos(t), (r + h) * math.sin(t), z + w)))
    n = len(a); g.add(P, [(j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i) for j in range(n - 1) for i in range(4)] + [(3, 2, 1, 0), tuple(range(n * 4 - 4, n * 4))], W)
    for z, s in ((.0422, 1), (-.0422, -1)): g.lathe((0, 0, z), (0, 0, s), [(0, .0165), (.004, .0165), (.005, .015)], X, 6)
    return g
def crank():
    g = G(); g.lathe((0, 0, .001), (0, 0, 1), [(0, .013), (.006, .013), (.007, .0115)], BL, 24); g.loft([[(x, y, z) for x, z in ((-w, .002), (w, .002), (w, .0062), (w * .7, .0075), (-w * .7, .0075), (-w, .0062))] for y, w in ((.004, .009), (.05, .0065), (.072, .0085), (.078, .006))], BL); g.lathe((0, .068, .006), (0, 0, 1), [(0, .0035), (.004, .0035)], B, 12); g.lathe((0, .068, .0095), (0, 0, 1), [(0, .0075), (.002, .0088), (.015, .008), (.026, .009), (.029, .0068)], R, 20); return g
def pin():
    """插銷：原點在銷尖停止面，沿局部 +Z 拉出 14 mm 解鎖。"""
    g = G(); g.lathe((0, 0, -.013), (0, 0, 1), [(0, .0028), (.002, .004), (.018, .004)], B, 14); g.lathe((0, 0, .0045), (0, 0, 1), [(0, .0072), (.0012, .0082), (.008, .0082), (.0095, .007)], BL, 20); q = np.linspace(0, math.tau, 25)[:-1]; g.sweep([(.0105 * math.cos(a), -.0085 + .0105 * math.sin(a), .0165) for a in q], .0013, B, 8, closed=True); g.lathe((0, 0, .0135), (0, 0, 1), [(0, .0036), (.0045, .0036)], B, 10); return g
def tail():
    """帶頭與掛鉤：原點在出帶口。"""
    g = G(); P = [(.0, 0), (.012, -.004), (.02, -.02), (.021, -.045)]; g.loft([[(x + n[0] * h, y + n[1] * h, z) for z, h in ((-.024, 0), (.024, 0), (.024, .0022), (-.024, .0022))] for (x, y), n in zip(P, ((0, 1), (.55, .83), (.95, .3), (1, 0)))], W); g.box((.0185, -.05, -.026), (.0255, -.034, .026), S, .0015); [g.box((.0255, -.047 + i * .0045, -.018), (.0262, -.0455 + i * .0045, .018), Y, .0002) for i in range(3)]
    a = np.linspace(D(100), D(-200), 17); g.sweep([(.022, -.05, 0), (.022, -.056, 0)] + [(.022, -.073 + .0155 * math.sin(q), .0155 * math.cos(q) - .0) for q in a], [.004, .0042] + [.0042] * 13 + [.0036, .003, .0024, .0016], B, 10); return g
# ---------- RescueCase ----------
CW, CD, H0, H1 = .54, .316, .128, .21
def case():
    g = G(); o = rrect(CW, CD, .034, 7, 0, -.012); cc = 5; q = [(.012 * (1 - math.cos(i / cc * math.pi / 2)), .012 * (1 - math.sin(i / cc * math.pi / 2))) for i in range(cc + 1)]
    g.layers(o, [(a, b) for a, b in q] + [(H0 - .0065, 0), (H0 - .006, -.0015), (H0 - .0015, -.0015), (H0, 0), (H0, .0045), (H0 - .004, .0055), (.03, .0055)], [IV] * (len(q) + 1) + [X] * 3 + [IV] * 4, 'y')
    # 泡棉內襯：三個凹槽
    us = [-.262, -.24, -.06, -.035, .095, .12, .24, .262]; vs = [-.15, -.128, .015, .105, .128]; L = (1, 3, 5); hole = lambda u, v: any(us[i] < u < us[i + 1] for i in L) and -.128 < v < .105; g.sheet((0, H0 - .012, 0), (1, 0, 0), (0, 0, -1), us, [-v for v in reversed(vs)], lambda u, v: hole(u, -v), F, .07, None, F)
    for i in L: g.quad([(us[i], H0 - .08, .105), (us[i + 1], H0 - .08, .105), (us[i + 1], H0 - .08, -.128), (us[i], H0 - .08, -.128)], F)
    # 包膠軟角
    for sx in (-1, 1):
        for sz in (-1, 1): corner(g, sx, sz, .004, H0 - .016)
    [g.rbox((s * .19 - .035, -.0, z - .02), (s * .19 + .035, .006, z + .02), .008, R, 'y', .0015) for s in (-1, 1) for z in (-.12, .096)]
    for x in (-.15, .15): g.lathe((x - .03, H0, -.1755), (1, 0, 0), [(0, .0052), (.0145, .0052)], S, 12); g.lathe((x + .0155, H0, -.1755), (1, 0, 0), [(0, .0052), (.0145, .0052)], S, 12); g.box((x - .03, H0 - .035, -.1735), (x - .0155, H0 - .001, -.1695), S, .0008); g.box((x + .0155, H0 - .035, -.1735), (x + .03, H0 - .001, -.1695), S, .0008)
    f = CD / 2 - .012; [g.box((x - .026, H0 - .052, f - .001), (x + .026, H0 - .02, f + .004), X, .0012) for x in (-.165, .165)]; [g.lathe((x + s * .0215, H0 - .036, f + .0075), (s, 0, 0), [(-.002, .005), (.0035, .005)], S, 12) for x in (-.165, .165) for s in (-1, 1)]
    for s in (-1, 1): g.box((s * .07 - .011, H0 - .058, f - .001), (s * .07 + .011, H0 - .026, f + .006), X, .0012); g.lathe((s * .07 - .009, H0 - .042, f + .009), (1, 0, 0), [(0, .0062), (.018, .0062)], X, 14)
    g.box((.02, .046, f - .0005), (.052, .078, f + .0008), Y, .0003) if False else None; g.box((-.262 - .0088, .045, -.05), (-.2695, .085, .03), 'P_Tape', .0003); return g
def corner(g, sx, sz, y0, y1):
    """轉角包膠：沿圓角外擴 2.2 mm 的厚片，中段有三道止滑溝。"""
    a = np.linspace(0, math.pi / 2, 9); cx, cz, r = CW / 2 - .034, CD / 2 - .034, .034; pt = lambda k: [(sx * (cx + r * 1 + k), sz * (cz - .022) - .012)] + [(sx * (cx + (r + k) * math.cos(t)), sz * (cz + (r + k) * math.sin(t)) - .012) for t in a] + [(sx * (cx - .022), sz * (cz + r + k) - .012)]
    out, inn = pt(.0024), pt(-.002); P = out + inn[::-1]; ys = [y0, y1]; L = [(y0, .0012), (y0 + .0015, 0)]
    for i in range(3): y = y0 + (y1 - y0) * (.38 + i * .12); L += [(y - .003, 0), (y - .0018, .001), (y + .0018, .001), (y + .003, 0)]
    g.layers(P, L + [(y1 - .0015, 0), (y1, .0012)], R, 'y')
def lid():
    """上蓋：原點在鉸軸；繞局部 X，單位旋轉＝關閉。"""
    g = G(); oy, oz = H0, -.1755; g.T = tr(0, -oy, -oz); o = rrect(CW, CD, .034, 7, 0, -.012); cc = 5; q = [(.014 * (1 - math.cos(i / cc * math.pi / 2)), .014 * (1 - math.sin(i / cc * math.pi / 2))) for i in range(cc + 1)]
    g.layers(o, [(H1 - a, b) for a, b in q] + [(H0 + .0085, 0), (H0 + .008, -.0015), (H0 + .0025, -.0015), (H0 + .0008, 0), (H0 + .0008, .0048), (H0 + .004, .006), (H1 - .014, .006)], [IV] * (len(q) + 1) + [X] * 3 + [F] * 4, 'y')
    for sx in (-1, 1):
        for sz in (-1, 1): corner(g, sx, sz, H0 + .014, H1 - .013)
    for i in range(3): g.rbox((-.2 + i * .15, H1 - .001, -.12), (-.1 + i * .15, H1 + .0015 - .0015, .09), .012, IV, 'y', .001) if False else None
    for z in (-.1, -.085, .062, .077): g.box((-.2, H1 - .002, z - .003), (.2, H1 - .0002 + .0002, z + .003), IV, .001) if False else None
    g.rbox((-.09, H1 - .002, -.055), (.09, H1 + .0006, .03), .01, 'P_Tape', 'y', .0004); g.text('救援 RESCUE 04', (0, H1 + .0008, -.012), .017, 'M_Black', rot('X', -90), .0003); g.box((-.23, H1 - .002, -.03), (-.2, H1 + .0005, .01), Y, .0003); [g.rbox((-.225, H1 - .002, z - .006), (.225, H1 + .0012, z + .006), .005, IV, 'y', .0008) for z in (-.118, -.094, .058, .082)]
    for x in (-.15, .15): g.lathe((x - .0145, H0, -.1755), (1, 0, 0), [(0, .0052), (.029, .0052)], S, 12); g.box((x - .0145, H0 + .001, -.1735), (x + .0145, H0 + .034, -.1695), S, .0008); scr(g, [(x + s * .008, H0 + .024, -.1735) for s in (-1, 1)], (0, 0, -1), .0026)
    f = CD / 2 - .012; [g.extrude([(f - .001, H0 + .014), (f + .0075, H0 + .017), (f + .0085, H0 + .023), (f + .005, H0 + .023), (f - .001, H0 + .021)], x - .018, x + .018, S, 'x', .0006) for x in (-.165, .165)]; return g
def clasp():
    """搭扣：原點在下方銷軸，繞局部 X；單位旋轉＝扣緊，往 +X 轉開。"""
    g = G(); g.lathe((-.019, 0, 0), (1, 0, 0), [(0, .0032), (.038, .0032)], B, 12); g.extrude([(-.0035, -.012), (.0035, -.014), (.007, -.008), (.0068, .03), (.0062, .056), (.0045, .0605), (-.0002, .0605), (.0004, .056), (.0018, .05), (.0028, .02), (-.0025, .006)], -.018, .018, BL, 'x', .0012); [g.box((-.012, -.004 + i * .0045, .0062), (.012, -.0022 + i * .0045, .0078), BL, .0004) for i in range(4)]; return g
def grip():
    """提柄：原點在兩端銷軸連線，繞局部 X；單位旋轉＝往下收平，-90 度＝立起。"""
    g = G()
    for s in (-1, 1): g.lathe((s * .07 - .0125, 0, 0), (1, 0, 0), [(0, .0036), (.025, .0036)], B, 10); g.sweep([(s * .07, 0, 0), (s * .07, -.018, .002), (s * .064, -.03, .003), (s * .054, -.034, .003)], [.0055, .006, .0062, .0062], X, 12)
    n = 15; g.sweep([(x, -.034, .003) for x in np.linspace(-.057, .057, n)], [.0068, .0078] + [.0082 - .0009 * (i % 2) for i in range(n - 4)] + [.0078, .0068], R, 14); return g
o = {}
def A(k, g, par, loc=(0, 0, 0)): o[k] = st.put(g, k, par, loc, 32); return o[k]
P_, T_, C_ = (place(n, None, st.col) for n in ('LinkPlug', 'TowReel', 'RescueCase'))
A('LinkPlug_Body', plug(), P_); A('Pivot_Latch', latch(), P_, (0, .0318, -.026)); dk = st.empty('LinkPlug_Dock', P_, (0, 0, ZM), ry=180); st.empty('LinkPlug_Grip', P_); so = A('Socket', socket(), P_, (0, 0, ZM)); st.empty('Socket_Dock', so, (0, 0, 0))
A('TowReel_Frame', reel(), T_); A('TowReel_Handle', handle(), T_); A('Pivot_Spool', spool(), T_, (0, CY, 0)); A('Pivot_Crank', crank(), o['Pivot_Spool'], (0, 0, .0465)); A('Slide_Pin', pin(), T_, (.037, CY + .0725, .0445)); A('TowReel_StrapEnd', tail(), T_, (.121, CY - .1, 0)); st.empty('TowReel_Grip', T_); st.empty('TowReel_Dock_Ground', T_, (0, CY - .16, 0), rx=90); st.empty('TowReel_Dock_Hang', T_, (0, CY, -.0425), ry=180)
A('RescueCase_Base', case(), C_); A('Pivot_Lid', lid(), C_, (0, H0, -.1755)); f = CD / 2 - .012; A('Pivot_Clasp_L', clasp(), C_, (-.165, H0 - .036, f + .0075)); st.inst('Pivot_Clasp_R', o['Pivot_Clasp_L'], C_, (.165, H0 - .036, f + .0075)); A('Pivot_Handle', grip(), C_, (0, H0 - .042, f + .009)); st.empty('RescueCase_Grip', o['Pivot_Handle'], (0, -.034, .003)); st.empty('RescueCase_Dock', C_, (0, 0, 0), rx=90)
from life import stick   # 使用痕跡：箱蓋補片與檢修標籤、框架纏帶
stick(st, o['Pivot_Lid'], (.17, 1, .06), (.17, 0, .06), .09, .06, 'plate', 'P_Grey', 6, 'Story_LidPlate'); stick(st, o['Pivot_Lid'], (-.17, 1, -.04), (-.17, 0, -.04), .06, .075, 'tag', 'P_Paper', -7, 'Story_CheckTag'); stick(st, o['RescueCase_Base'], (1, .06, .04), (0, .06, .04), .02, .07, 'tape', 'P_YellowDull', 30, 'Story_CornerTape')
st.atlas('RescueSmall', [o[k] for k in ('LinkPlug_Body', 'Pivot_Latch', 'Socket', 'TowReel_Frame', 'TowReel_Handle', 'Pivot_Spool', 'Pivot_Crank', 'Slide_Pin', 'TowReel_StrapEnd')]); st.atlas('RescueCase', [o[k] for k in ('RescueCase_Base', 'Pivot_Lid', 'Pivot_Clasp_L', 'Pivot_Handle')])
a, b, c = (f'rescue_{n}.glb' for n in ('LinkPlug', 'TowReel', 'RescueCase')); st.spec['dims'] = [dict(file=a, node='LinkPlug_Body', size=[.056, .05, .19]), dict(file=a, node='Socket'), dict(file=b, node='TowReel_Frame', size=[.32, .32, None]), dict(file=b, node='TowReel'), dict(file=c, node='RescueCase', size=[.54, .21, .34])]
st.spec['pivots'] = [dict(node='Pivot_Latch', axis=[1, 0, 0]), dict(node='LinkPlug_Dock'), dict(node='LinkPlug_Grip', at=[0, 0, 0]), dict(node='Pivot_Spool', axis=[0, 0, 1]), dict(node='Pivot_Crank'), dict(node='Slide_Pin'), dict(node='TowReel_Grip', at=[0, 0, 0]), dict(node='Pivot_Lid', axis=[1, 0, 0]), dict(node='Pivot_Clasp_L', axis=[1, 0, 0]), dict(node='Pivot_Clasp_R', axis=[1, 0, 0]), dict(node='Pivot_Handle', axis=[1, 0, 0]), dict(node='RescueCase_Grip')]; st.spec['mates'] = [['LinkPlug_Dock', 'Socket_Dock', 1]]
for q, r, x in ((a, P_, -.45), (b, T_, 0), (c, C_, .5)): st.export(q, [r])
P_.location = conv((-.45, .02, 0)); C_.location = conv((.5, 0, 0)); T_.location = conv((0, .336, 0)); st.finish()
