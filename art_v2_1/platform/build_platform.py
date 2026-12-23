"""05 折返線貨運月台。python build_platform.py → platform.glb、platform.blend。場地座標：x 東、y 上、z 南，原點在西北角地面。
全場不用紅色（留給首領特效）。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; from parts import *; import meshkit
F = {"id": "platform", "name": "折返線貨運月台", "size": [68, 54], "p": [34, 47], "out": [59, 47], "obj": [[15, 18], [48, 36]], "e": [[33, 11], [55, 9]], "wall": [[5, 11, 4, 18], [58, 14, 5, 14], [46, 39, 4, 15], [46, 24, 4, 9]], "low": [[13, 31, 7, 2], [32, 39, 6, 1]]}
st = Stage(__file__, 'platform', F, ('Floor', 'Walls', 'Blocks', 'Train', 'Exterior')); D = math.radians
WY, T, TD, C, Y, S, B, I, X, GR, R, PC = 'P_WarmDoor', 'P_Teal', 'P_TealDark', 'P_Cream', 'P_Yellow', 'P_Steel', 'P_Bright', 'P_Iron', 'P_Black', 'P_Grip', 'P_Rubber', 'P_Concrete'
procs({WY: ('#e2a63a', .38, dict(edge=.7, wear='#c9c6b6', primer='#9a7a3c', grime=.3, streak=.2)), 'P_Web': ('#c8bfa6', .92, dict(edge=.3, wear='#ded7c4', primer='#b5ac93', grime=.35, streak=0))}); procs({'P_Slate': ('#6b7674', .9, {}), 'P_Board': ('#8c8f8b', .9, {})}); st.flats(M_Void=('#0f1416', .9, 0)); pbr('M_Glass', color='#a9c2cc', rough=.1, alpha=.35, double=True); pbr('M_WinWarm', color='#ffdfa6', rough=.3, emit=('#ffcf86', 1.6)); pbr('M_LampWarm', color='#fff1d6', rough=.4, emit=('#ffd79a', 8.)); pbr('M_LampCool', color='#eef6ff', rough=.4, emit=('#d6e8ff', 7.)); pbr('M_Signal', color='#ffc65c', rough=.3, emit=('#ffb63c', 5.)); pbr('M_SignalG', color='#9ff0c0', rough=.3, emit=('#69e6a0', 4.)); pbr('M_Roofs', color='#54605f', rough=.9); pbr('M_Tank', color='#8a9796', rough=.4, metal=.6)
# ---------- 可拼貼表面 ----------
def crack(x, y, n, n2): return [((1 - step(.002, .0055, np.abs(n - .5))) * step(.52, .62, n2 * .4 + n * .6) * .7, '#3d4142', -.002 * (np.abs(n - .5) < .003), .1)]
def grid_(s_, w, col='#3a3f40'):
    def f(x, y, n, n2): q = 1 - step(w, w * 2.4, np.minimum(np.minimum(x % s_, s_ - x % s_), np.minimum(y % s_, s_ - y % s_))); k = (((x // s_) * 7 + (y // s_) * 11) % 5); return crack(x, y, n, n2) + [((k == 2) * .16, '#5a5f5d', 0, 0), ((k == 4) * .12, '#d8d6c8', 0, 0), (q * .8, col, -q * .003, .1)]
    return f
def track(x, y, n, n2):   # 枕木與軌縫都是平面材質；軌道中心在 x%3=1
    u = x - 1.; sl = (np.abs(y % .6 - .3) < .13) & (np.abs(u) < 1.22); e = 1 - step(.006, .014, np.abs(np.abs(y % .6 - .3) - .13)); fl_ = ((np.abs(u) > .63) & (np.abs(u) < .70)); bolt = np.minimum(np.hypot(np.abs(u) - .92, y % .6 - .3), np.hypot(np.abs(u) - .55, y % .6 - .3)); return crack(x, y, n, n2) + [(sl * .5, '#6e695e', 0, .05), (e * (np.abs(u) < 1.22) * .55, '#3c4040', -.002 * e, 0), ((1 - step(.03, .036, bolt)) * .7, '#3a3532', 0, -.1), (fl_ * .8, '#2a2e2f', -.001 * fl_, .1), (((np.abs(np.abs(u) - 1.42) < .012)) * .8, '#3a3f40', 0, .1)]
def tactile(x, y, n, n2): b = np.hypot(x % .1 - .05, y % .1 - .05); q = 1 - step(.02, .028, b); j = 1 - step(.004, .009, np.minimum(np.minimum(x % .4, .4 - x % .4), np.minimum(y % .4, .4 - y % .4))); w = step(.55, .66, n * .5 + n2 * .5); return [(w * .5, '#8d8a7c', 0, .05), (q * .25, '#e8c987', q * .003, 0), (j * .8, '#4a4a40', -j * .003, 0)]
def plate(x, y, n, n2):
    u, v = (x * 10) % 1, (y * 10) % 1; k = ((x * 10).astype(int) + (y * 10).astype(int)) % 2; a = np.where(k, np.abs(u - .5) * 3.2 + np.abs(v - .5) * 1.1, np.abs(u - .5) * 1.1 + np.abs(v - .5) * 3.2); q = 1 - step(.42, .5, a); return [(q * .5, '#c9ccc8', q * .002, -.1)]
def brick(w, h, col):
    def f(x, y, n, n2): xx = x + w * .5 * ((y // h).astype(int) % 2); q = 1 - step(.004, .009, np.minimum(np.minimum(xx % w, w - xx % w), np.minimum(y % h, h - y % h))); k = ((xx // w) * 5 + (y // h) * 3) % 7; g_ = (step(.62, .66, n) * step(.45, .5, n2)); return [((k == 3) * .18, '#9fa39a', 0, 0), (q * .7, col, -q * .002, .2), (g_ * .85, '#8d8c82', -g_ * .004, .35)]
    return f
def paint(x, y, n, n2): q = 1 - step(.62, .68, n * .5 + n2 * .5); return [(q * .92, '#d19a36', q * .0005, -.05)]
fl = dict(var=.12, rough=.62, bump=.0015, stain='#6e716e'); st.surf('M_Floor', '#868a86', tile=9., seed=11, pattern=grid_(3., .007), size=PX, **fl); st.surf('M_Paver', '#8f8f86', tile=6., seed=12, pattern=grid_(.6, .004), size=PX, **fl); st.surf('M_TrackBed', '#7b7f7c', tile=3., seed=13, pattern=track, size=PX, **fl); st.surf('M_Rail', '#aeb3b2', .06, 3., 14, .26, .0002, '#7a5f4c', metal=1.); st.surf('M_TileBand', '#d3cdb9', .06, 2.4, 15, .4, .0004, '#a9a390', pattern=brick(.3, .15, '#7f7d72')); st.surf('M_TileBlack', '#24282a', .1, 2.4, 16, .45, .0004, '#3c4040', pattern=brick(.3, .15, '#111414')); st.surf('M_Tactile', '#c2933f', .08, 1.6, 17, .6, .0006, pattern=tactile); st.surf('M_LinePaint', '#868a86', .1, 2., 18, .6, .001, pattern=paint); st.surf('M_Plate', '#7a8282', .1, 1., 19, .4, .0006, '#4d4a42', metal=.7, pattern=plate)
st.surf('M_Concrete', '#8d908a', .12, 3., 23, .82, .002, '#62665f', streaks=.35); st.surf('M_Frame', '#4a6463', .08, 2., 24, .5, .0004, '#4a4a40', chip='#7d8783', streaks=.2); st.surf('M_WallTile', '#cfcab8', .05, 2.4, 25, .35, .0004, '#9b9682', streaks=.25, pattern=brick(.3, .15, '#86857a')); st.surf('M_BoxTeal', '#5a7f80', .08, 3., 26, .5, .0004, '#3d4a48', chip='#5f6e6b', streaks=.35); st.surf('M_BoxCream', '#c9c4b0', .06, 3., 27, .5, .0004, '#8d7f68', chip='#7f7a6c', streaks=.35); st.surf('M_BoxYellow', '#b88a3e', .08, 3., 28, .5, .0004, '#7d6440', chip='#8a8a80', streaks=.35); st.surf('M_BoxGrey', '#a0aaaa', .08, 3., 29, .5, .0004, '#5d5348', chip='#a5aaa6', streaks=.35); st.surf('M_Plaster', '#a7aaa0', .09, 5., 30, .85, .002, '#7b8078', streaks=.35); st.surf('M_Facade', '#8f9490', .08, 6., 31, .85, .001, '#6a706c', streaks=.35, pattern=facade); st.surf('M_Ground', '#63645e', .2, 6., 32, .95, .006, '#4c4a44'); st.surf('M_Wood', '#7a6248', .15, 2., 33, .75, .001, '#54463a', streaks=.4)
# ---------- 地面 ----------
nz = fbm(256, 256, 7, 5, 31); N2 = lambda x, z: nz[np.clip(np.asarray(z) / 54 * 255, 0, 255).astype(int), np.clip(np.asarray(x) / 68 * 255, 0, 255).astype(int)]; near = lambda x, z, r: np.hypot(np.maximum(np.maximum(r[0] - x, x - r[0] - r[2]), 0), np.maximum(np.maximum(r[1] - z, z - r[1] - r[3]), 0))
def tint(x, z):
    k = .93 + .28 * (N2(x, z) - .5)
    for r in F['wall'] + F['low']: k = k - .15 * np.clip(1 - near(x, z, r) / 1.6, 0, 1)
    for c in (22, 37): k = k - .06 * np.exp(-((x - c) / 1.2) ** 2)
    return k
big = fbm(PX, PX, 13, 6, 41)
def rough(X, Z, r0): return np.clip(r0 - .36 * step(.52, .66, big), .14, .95)
BANDS = [(18.2, 19.1), (24.9, 25.8), (33.2, 34.1), (39.9, 40.8)]; TAC = [(17.4, 17.8), (41.2, 41.6)]; LN = [(50.2, 33.5, 64.2, 33.65), (64.05, 33.5, 64.2, 44.2), (64.05, 44.2, 68, 44.35), (50.2, 38.6, 56.2, 38.75), (56.05, 38.6, 56.2, 49.8), (56.05, 49.65, 68, 49.8)]
RLS = [(round(c + s * .7175 + a, 4), round(c + s * .7175 + a + .07, 4)) for c in (22, 37) for s, a in ((-1, -.07), (1, 0))]
def cell(x, z):
    for a, b in RLS:
        if a < x < b: return 'M_Rail'
    for a, b in BANDS:
        if a < x < b: return 'M_TileBlack' if z % 6 < 1.2 else 'M_TileBand'
    for a, b in TAC:
        if a < x < b: return 'M_Tactile'
    if abs(x - 22) < 1.44 or abs(x - 37) < 1.44: return 'M_TrackBed'
    for a, b, c, d in LN:
        if a < x < c and b < z < d: return 'M_LinePaint'
    if x > 66.8 and 45 < z < 49: return 'M_Tactile'
    return 'M_Paver' if x < 17.4 or x > 41.6 else None
xs = {v for q in RLS + BANDS + TAC for v in q} | {20.56, 23.44, 35.56, 38.44, 66.8} | {v for q in LN for v in (q[0], q[2])}; zs = {6. * i + a for i in range(9) for a in (0, 1.2)} | {v for q in LN for v in (q[1], q[3])} | {45., 49.}
st.floor(tint, rough, xs, zs, cell); st.kerb(h=.12, gaps=[('E', 44.9, 49.1), ('N', 20.4, 23.6), ('N', 35.4, 38.6), ('S', 20.4, 23.6), ('S', 35.4, 38.6)])
# ---------- 貨櫃與月台設備間 ----------
def corr(g, x0, x1, y0, y1, z, m, p=.28, d=.05):
    """面上的波紋鋼板：z 為凸面。"""
    n = max(1, round((x1 - x0) / p)); p = (x1 - x0) / n; q = []
    for i in range(n): x = x0 + i * p; q += [(x, z), (x + p * .32, z), (x + p * .5, z - d), (x + p * .82, z - d)]
    q.append((x1, z)); k = len(q); g.add([V((a, y, b)) for a, b in q for y in (y0, y1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k - 1)], m, False)
def container(g, r, m, trim, tag, doors='S', H=3.2):
    """鋼櫃撐滿指定矩形：角柱、上下框、波紋側板、櫃門。"""
    x, z, w, d = r; home(g); g.box((x + .004, 0, z + .004), (x + w - .004, .2, z + d - .004), trim, .02); g.box((x, 3.02, z), (x + w, H, z + d), trim, .02); g.box((x + .16, .2, z + .16), (x + w - .16, 3.03, z + d - .16), m, 0, 'tb'); [g.box((a, .18, b), (a + .2, 3.04, b + .2), trim, .015) for a in (x, x + w - .2) for b in (z, z + d - .2)]
    for a in (x, x + w - .24):
        for b in (z, z + d - .24): [g.box((a - 0, y, b - 0), (a + .24, y + .17, b + .24), I, .02) if False else None for y in (0, 3.03)]
    for sd in 'NSWE':
        L = face(g, r, sd)
        if sd == doors:
            g.box((.2, .2, -.16), (L - .2, 3.02, -.1), m, 0); hw = (L - .5) / 2
            for s in (0, 1):
                a = .24 + s * (hw + .02); g.box((a, .24, -.11), (a + hw, 2.98, -.06), m, .012); [g.box((a + .08, y, -.07), (a + hw - .08, y + .09, -.045), m, .01) for y in (.7, 1.45, 2.2)]
                for q in (.3, hw - .3): g.lathe((a + q, .28, -.03), (0, 1, 0), [(0, .018), (2.66, .018)], S, 10); [g.box((a + q - .05, y, -.06), (a + q + .05, y + .06, -.008), S, .006) for y in (.42, 1.6, 2.7)]; g.box((a + q - .02, 1.1, -.03), (a + q + .3 * (1 if q < 1 else -1), 1.14, -.012), S, .004)
                [g.lathe((a + (0 if not s else hw), y, -.05), (0, 1, 0), [(0, .022), (.14, .022)], S, 8) for y in (.4, 1.2, 2.0, 2.7)]
            g.text(tag, (L * .73, 2.42, -.058), .24, 'M_Black' if m in ('M_BoxCream', 'M_BoxYellow') else 'M_Cream', d=.003)
        else:
            corr(g, .2, L - .2, .2, 3.02, -.03, m); 
            if L > 6: g.box((L * .5 - 1.5, 1.75, -.035), (L * .5 + 1.5, 2.55, -.018), m, .004); g.text(tag, (L * .5, 1.96, -.0175), .44, 'M_Black' if m in ('M_BoxCream', 'M_BoxYellow') else 'M_Cream', d=.004)
            [g.box((q, .02, -.004) if False else (q, .05, -.02), (q + .5, .15, -.0), X, .002) for q in ((L * .28, L * .66) if L > 5 else ())]
    home(g)
def room(g, r, name, faces_, H=3.2):
    """月台設備間：磁磚牆身、鋼門、百葉、配電與路線板。"""
    x, z, w, d = r; g.box((x, 0, z), (x + w, .24, z + d), PC, .02); g.box((x, 2.94, z), (x + w, H, z + d), TD, .025); g.box((x + .12, .24, z + .12), (x + w - .12, 2.95, z + d - .12), 'M_WallTile', 0, 'tb'); [g.box((a, .22, b), (a + .22, 2.96, b + .22), T, .02) for a in (x + .01, x + w - .23) for b in (z + .01, z + d - .23)]
    for sd, L_ in faces_.items():
        L = face(g, r, sd); g.box((.23, .23, -.12), (L - .23, .34, -.05), TD, .008); g.box((.23, 2.6, -.12), (L - .23, 2.68, -.07), Y, .006); g.lathe((.3, 2.86, -.06), (1, 0, 0), [(0, .022), (L - .6, .022)], 'M_LampWarm' if sd in 'WS' else 'M_LampCool', 8)
        for k, a in L_:
            if k == 'door': g.box((a - .08, .24, -.12), (a + 1.08, 2.5, -.1), TD, .012); door(g, a, .3, a + 1., 2.42, -.105, T, 0, t=.03); g.text('設備間', (a + .5, 2.03, -.0635), .15, 'M_Cream', d=.002)
            elif k == 'louvre': louvre(g, a, 1.5, a + 1.5, 2.4, -.12, 9, TD, d=.06); panel(g, a, .45, a + 1.5, 1.3, -.12, T)
            elif k == 'box': ebox(g, a, 1.0, a + .8, 2.3, -.17, C, .06, '訊號'); pipe(g, [(a + .4, 1.0, -.07), (a + .4, .3, -.07)], .035, X, .5)
            elif k == 'board': g.box((a, 1.0, -.12), (a + 2.4, 2.4, -.05), C, .012); g.box((a + .06, 1.06, -.052), (a + 2.34, 2.34, -.047), 'M_Cream', 0); g.box((a + .06, 2.08, -.048), (a + 2.34, 2.34, -.044), T, 0); g.text('折返線　貨運月台', (a + 1.2, 2.15, -.0435), .14, 'M_Cream', d=.002); g.box((a + .25, 1.62, -.047), (a + 2.15, 1.66, -.043), T, 0); [g.lathe((a + .3 + i * .36, 1.64, -.047), (0, 0, 1), [(0, .055), (.006, .05)], Y if i == 3 else 'M_Black', 14, (False, True)) for i in range(6)]; [g.box((a + .22 + i * .36, 1.38, -.047), (a + .38 + i * .36, 1.5, -.045), 'M_Black', 0) for i in range(6)]
            elif k == 'rack': [g.box((a + i * .62, .5, -.12), (a + .56 + i * .62, 2.45, -.03), (C, T, C)[i], .012) or louvre(g, a + .1 + i * .62, .75, a + .46 + i * .62, 1.2, -.03, 5, (C, T, C)[i], d=.018) or [g.lathe((a + .14 + i * .62 + j * .12, 2.1, -.03), (0, 0, 1), [(0, .025), (.012, .02)], ('M_Signal', 'M_SignalG', 'M_Black')[(i + j) % 3], 10, (False, True)) for j in range(3)] for i in range(3)]
            elif k == 'pipes': [pipe(g, [(a + i * .16, .3, -.06), (a + i * .16, 2.6, -.06)], .045, (C, Y, S)[i], .8, -.12) for i in range(3)]
            elif k == 'sign': g.box((a, 1.5, -.12), (a + 1.6, 2.3, -.06), T, .012); g.text(name, (a + .8, 1.74, -.0595), .36, 'M_Cream', d=.004)
    home(g)
w = F['wall']; g = G(); container(g, (5, 11, 4, 12), 'M_BoxTeal', TD, '重建 0211'); container(g, (5, 23, 4, 6), 'M_BoxGrey', TD, '貨 07'); W1 = st.put(g, 'Wall_Container_W', 'Blocks')
g = G(); room(g, w[1], '東二', dict(W=[('sign', .6), ('door', 2.8), ('rack', 4.3), ('louvre', 6.8), ('board', 8.9), ('pipes', 12.1)], E=[('door', 1.), ('louvre', 3.), ('box', 5.6), ('rack', 7.6), ('louvre', 10.6)], N=[('louvre', .6), ('box', 3.)], S=[('door', .6), ('sign', 2.6)])); W2 = st.put(g, 'Wall_EquipmentRoom_E', 'Blocks')
g = G(); container(g, (46, 39, 4, 9), 'M_BoxYellow', TD, '修補 112', 'N'); container(g, (46, 48, 4, 6), 'M_BoxTeal', TD, '重建 0389', 'S'); W3 = st.put(g, 'Wall_Container_SE', 'Blocks')
g = G(); room(g, w[3], '側門', dict(W=[('board', .6), ('door', 3.5), ('rack', 5.0), ('pipes', 7.8)], E=[('louvre', .7), ('door', 3.), ('box', 4.8), ('sign', 6.4)], N=[('door', .6), ('box', 2.4)], S=[('sign', 1.2)])); W4 = st.put(g, 'Wall_EquipmentRoom_Mid', 'Blocks')
def buffer_(L, W):
    """矮防撞座：混凝土座、膠條護緣、木質座面與反光片。原點在西北角。"""
    g = G(); g.box((.1, 0, .1), (L - .1, .12, W - .1), X, 0); g.box((.07, .1, .07), (L - .07, .74, W - .07), PC, .04)
    for y in (.26, .54): g.layers(rrect(L, W, .16, 5, L / 2, W / 2), [(y, .03), (y + .03, 0), (y + .11, 0), (y + .14, .03)], R, 'y')
    n = round(L / 1.0); [g.box((.0 + (i + .5) * L / n - .09, .13, z0), (.0 + (i + .5) * L / n + .09, .22, z1), 'M_Signal' if False else Y, .004) for i in range(n) for z0, z1 in ((.045, .075), (W - .075, W - .045))]; g.box((.04, .74, .04), (L - .04, .82, W - .04), TD, .015); k = max(3, round((W - .16) / .16)); [g.box((.1, .815, .08 + i * (W - .16) / k + .012), (L - .1, .92, .08 + (i + 1) * (W - .16) / k - .012), 'M_Wood', .014) for i in range(k)]
    for x in (0., L - .1): g.box((x, .8, .0), (x + .1, .95, W), Y, .015)
    [g.box((x - .03, .8, .03), (x + .03, .945, W - .03), S, .008) for x in np.linspace(.1, L - .1, max(2, round(L / 2)) + 1)[1:-1]]; return g
B1, B2 = st.put(buffer_(7, 2), 'Low_Buffer_W', 'Blocks', (13, 0, 31)), st.put(buffer_(6, 1), 'Low_Buffer_S', 'Blocks', (32, 0, 39))
# ---------- 東側場外車廂：一扇暖黃車門朝出口 ----------
def train():
    """車廂 x 68.55–71.6、z 36.5–57.5；車內地板與月台齊平。門洞 z 45.4–48.6。"""
    g = G(); x0, x1, z0, z1, a, b = 68.56, 71.6, 36.5, 57.5, 45.4, 48.6; H = 3.15
    for p, q in ((z0, a - .02), (b + .02, z1)):
        g.box((x0 + .02, -.5, p), (x0 + .14, 1.0, q), T, 0); g.box((x0 + .02, 1.0, p), (x0 + .14, 1.12, q), WY, 0); g.box((x0 + .02, 2.2, p), (x0 + .14, H, q), C, 0); m = max(1, round((q - p) / 1.8)); L = (q - p) / m
        for i in range(m): c0, c1 = p + i * L, p + (i + 1) * L; g.box((x0 + .02, 1.12, c0), (x0 + .14, 2.2, c0 + .16), C, 0, 'tb'); g.box((x0 + .02, 1.12, c1 - .16), (x0 + .14, 2.2, c1), C, 0, 'tb'); g.quad([(x0 + .07, 1.12, c0 + .16), (x0 + .07, 1.12, c1 - .16), (x0 + .07, 2.2, c1 - .16), (x0 + .07, 2.2, c0 + .16)], 'M_WinWarm'); g.box((x0 + .03, 1.75, c0 + .16), (x0 + .09, 1.79, c1 - .16), GR, 0); [g.box((x0 + .0, y, c0 + .1), (x0 + .03, y + .05, c1 - .1), I if y < 2 else C, .005) for y in (.1, .55, 2.3)]
    g.extrude([(x0 + .02, H), (x0 + .1, H + .22), (x0 + .5, H + .42), (x1 - .5, H + .42), (x1 - .1, H + .22), (x1, H)], z0, z1, 'M_BoxGrey', 'z'); g.box((x1 - .1, -.5, z0), (x1, H, z1), T, 0); [g.box((x0 + .03, -.5, z), (x1, H, z + .12), T, 0) for z in (z0 - .01, z1 - .11)]; g.box((x0 - .02, H - .02, z0 - .02), (x0 + .16, H + .06, z1 + .02), GR, .01); g.box((x0 + .02, H - .3, a), (x0 + .14, H, b), WY, 0)
    # 門洞：踏板、防滑黃邊、門框、滑門、把手、張緊的牽引帶
    g.box((68.5, -.25, a - .1), (x1 - .1, 0.0, b + .1), 'M_Plate', 0, 'b'); g.box((68.5, -.02, a + .02), (68.72, .006, b - .02), Y, .002) if False else None; g.box((x0 + .0, -.3, a - .16), (x0 + .22, 2.95, a), WY, .015); g.box((x0 + .0, -.3, b), (x0 + .22, 2.95, b + .16), WY, .015); g.box((x0 - .005, 2.72, a - .17), (x0 + .225, 2.98, b + .17), WY, .015)
    for z, s in ((a, -1), (b, 1)):   # 滑門收在兩側外掛軌
        p, q = sorted((z + s * .12, z + s * 1.55)); g.box((x0 - .055, .06, p), (x0 - .01, 2.68, q), WY, .012); g.box((x0 - .062, 1.25, p + .3), (x0 - .05, 2.2, q - .3), 'M_WinWarm', .0); [g.box((x0 - .068, y, p + .24), (x0 - .05, y + .06, q - .24), GR, .004) for y in (1.19, 2.2)]; [g.box((x0 - .065, 1.2, u + .001), (x0 - .05, 2.25, u + .059), GR, .004) for u in (p + .24, q - .3)]; h = p + .12 if s > 0 else q - .12; g.sweep([(x0 - .055, .85, h), (x0 - .1, .87, h), (x0 - .1, 1.12, h), (x0 - .055, 1.14, h)], .012, GR, 8); [g.box((x0 - .062, y, p + .1), (x0 - .052, y + .1, q - .1), X, .002) for y in (.2, .38)]
        g.sweep([(x0 + .24, .75, z - s * .07), (x0 + .3, .8, z - s * .1), (x0 + .3, 1.75, z - s * .1), (x0 + .24, 1.8, z - s * .07)], .02, GR, 10)   # 扶手
    g.box((x0 - .07, 2.7, a - 1.6), (x0 + .02, 2.84, b + 1.6), GR, .012)
    P0, P1 = V((x1 - .12, 2.1, a + .25)), V((x1 - .12, 1.0, b - .25)); W_ = 'P_Web'; ax = (P1 - P0).normalized(); n_ = V((1, 0, 0)); u = ax.cross(n_).normalized() * .035; t_ = n_ * .004; g.add([P0 - u - t_, P0 + u - t_, P0 + u + t_, P0 - u + t_, P1 - u - t_, P1 + u - t_, P1 + u + t_, P1 - u + t_], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], W_)   # 牽引帶拉直
    for p in (P0, P1): g.box((p.x - .06, p.y - .09, p.z - .07), (p.x + .02, p.y + .09, p.z + .07), S, .01)
    m_ = P0.lerp(P1, .72); g.box((m_.x - .05, m_.y - .1, m_.z - .12), (m_.x + .01, m_.y + .1, m_.z + .12), Y, .012); g.sweep([(m_.x - .05, m_.y + .05, m_.z - .06), (m_.x - .1, m_.y + .12, m_.z), (m_.x - .05, m_.y + .05, m_.z + .06)], .01, S, 8)
    for z in (a - .1, b + .06): g.box((x0 + .14, 0, z), (x1 - .1, H, z + .04), C, 0)   # 隔間牆
    g.box((x0 + .14, 2.98, a - .1), (x1 - .1, 3.05, b + .1), C, 0); g.box((69.6, 2.95, 46.2), (70.6, 2.985, 47.8), 'M_LampWarm', 0); g.box((x1 - .13, .3, a + .1), (x1 - .1, .9, b - .1), T, .008); g.text('往外環', (x0 + .019, 3.055, 47), .13, 'M_Black', rot('Y', -90), .002)
    for z in (39., 42., 52., 55.): g.box((x0 + .3, -1.1, z - .5), (x1 - .3, -.5, z + .5), I, .03)
    return g
TRN = st.put(train(), 'Exit_TrainCar', 'Train')
def sill(): g = G(); g.quad([(68.0, 0, 49.1), (68.56, 0, 49.1), (68.56, 0, 44.9), (68.0, 0, 44.9)], 'M_Tactile'); return g
# ---------- 界外：西側月台棚、北端軌道、南端機廠門、東側圍欄 ----------
def rim():
    g = G()
    # 西牆：磁磚＋上段灰牆
    g.box((-.9, -.3, -.9), (-.5, 3.0, 54.5), 'M_WallTile', 0, 'b'); g.box((-.9, 3.0, -.9), (-.5, 5.2, 54.5), 'M_Plaster', 0, 'b'); g.box((-.95, 2.92, -.92), (-.44, 3.06, 54.92), T, .01); g.box((-.98, 5.15, -.95), (-.42, 5.35, 54.95), PC, .02)
    for i, z in enumerate(np.arange(2.5, 54, 5.45)):
        g.box((-.5, .12, z - .15), (-.26, 5.15, z + .15), 'M_Frame', .012); 
        if i % 2 == 0: g.box((-.49, 3.5, z + 1.5), (-.3, 4.7, z + 4.), 'M_WinWarm' if i % 4 == 0 else 'M_Void', 0); [g.box((-.5, 3.45, u), (-.26, 4.75, u + .08), TD, .006) for u in (z + 1.45, z + 2.7, z + 3.97)]; [g.box((-.5, y, z + 1.46), (-.264, y + .08, z + 4.04), TD, .006) for y in (3.45, 4.7)]
        else: g.box((-.5, 1.3, z + 1.2), (-.44, 2.5, z + 4.2), C, .01); g.T = tr(-.439, 0, 0) @ rot('Y', 90); g.text(('折返線', '貨 3 月台', '重建線')[i % 3], (-(z + 2.7), 1.72, 0), .42, 'M_Black', d=.004); home(g)
        g.box((-.5, 5.35, z - .1), (-.3, 5.95, z + .1), 'M_Frame', .01); g.box((-.42, 4.95, z - .6), (-.05, 5.05, z + .6), C, .01); g.box((-.38, 4.93, z - .55), (-.1, 4.955, z + .55), 'M_LampWarm', 0)
    # 南端：機廠門面
    g.box((-.9, -.3, 54.5), (68.9, 6.4, 54.9), 'M_Plaster', 0, 'b'); g.box((-.5, .0, 54.4), (68.5, 1.4, 54.52), 'M_WallTile', 0); g.box((-1., 6.35, 54.3), (69., 6.6, 55.), PC, .02)
    g.T = tr(0, 0, 54.4) @ rot('Y', 180)
    for c in (22, 37): g.box((-c - 2.4, 0, -.05), (-c + 2.4, 4.9, .02), T, 0); corr(g, -c - 2.2, -c + 2.2, .1, 4.6, .06, 'M_BoxGrey', .22, .03); [g.box((-c + s * 2.4 - .16, 0, -.05), (-c + s * 2.4 + .16, 5.0, .08), 'M_Frame', .012) for s in (-1, 1)]; g.box((-c - 2.6, 4.7, -.05), (-c + 2.6, 5.2, .09), Y, .012); g.text(f'{1 if c == 22 else 2} 股', (-c, 4.82, .092), .26, 'M_Black', d=.003); g.box((-c - 1.1, 5.32, 0), (-c + 1.1, 5.4, .1), C, .008); g.box((-c - 1.05, 5.28, .01), (-c + 1.05, 5.325, .09), 'M_LampWarm', 0)
    for q in np.arange(-65, -2, 7.4): (abs(-q - 22) > 3.4 and abs(-q - 37) > 3.4) and (g.box((q - .9, 2.4, -.02), (q + .9, 4.2, .04), TD, .01), g.box((q - .8, 2.5, .03), (q + .8, 4.1, .05), 'M_WinWarm' if int(q) % 3 == 0 else 'M_Void', 0), [g.box((q - .82 + i * .53, 2.5, .04), (q - .76 + i * .53, 4.1, .07), TD, 0) for i in range(4)])
    home(g)
    # 東側圍欄與棚柱（車廂以北）
    g.box((68.5, -.3, -.9), (68.8, .9, 36.4), 'M_Concrete', .02); [g.box((68.6 - .04, .85, z - .04), (68.6 + .04, 2.6, z + .04), 'M_Frame', .006) for z in np.arange(0, 36.5, 2.4)]; [g.box((68.57, y, -.5), (68.63, y + .06, 36.3), 'M_Frame', 0) for y in (1.3, 1.95, 2.55)]
    for z in np.arange(3, 57, 9.): g.box((72.6, -.3, z - .16), (72.92, 5.4, z + .16), 'M_Frame', .012); g.extrude([(68.9, 5.05), (72.7, 4.75), (76., 5.3), (76., 5.42), (72.7, 5.05), (68.9, 5.2)], z - .08, z + .08, 'M_Frame', 'z')
    g.extrude([(68.7, 5.2), (72.7, 5.05), (76.4, 5.45), (76.4, 5.53), (72.7, 5.14), (68.7, 5.29)], -1, 58, 'M_BoxGrey', 'z'); g.box((68.62, 5.02, -1), (68.72, 5.42, 58), TD, .01); [g.box((69.2, 5.02, z - .9), (69.5, 5.1, z + .9), 'M_LampWarm', 0) for z in np.arange(7.5, 57, 9.)]
    # 北端：矮牆、收起的平交柵與延伸軌道
    for a, b in ((-.5, 20.3), (23.7, 35.3), (38.7, 68.5)): g.box((a, -.3, -.9), (b, .95, -.5), 'M_Concrete', .02); [g.box((x - .04, .9, -.74), (x + .04, 2.4, -.66), 'M_Frame', .006) for x in np.linspace(a + .15, b - .15, max(2, round((b - a) / 2.4)))]; [g.box((a, y, -.73), (b, y + .06, -.67), 'M_Frame', 0) for y in (1.35, 1.9, 2.36)]
    for c in (22, 37):
        g.box((c - 1.7, .0, -.86), (c + 1.7, .12, -.74), I, .01); [g.box((c + s * 1.62 - .08, 0, -.9), (c + s * 1.62 + .08, 2.5, -.7), Y, .012) for s in (-1, 1)]; [g.box((c - 1.6, y, -.84), (c + 1.6, y + .1, -.76), Y if i % 2 else C, .01) for i, y in enumerate((.45, .95, 1.45, 1.95, 2.35))]; [g.box((c + q - .03, .1, -.83), (c + q + .03, 2.4, -.77), GR, .004) for q in np.arange(-1.2, 1.3, .4)]
        g.box((c - 1.8, -.4, -95), (c + 1.8, -.12, -.9), 'M_Ground', 0); [g.box((c + s * .7175 + (-.07 if s < 0 else 0), -.13, -95), (c + s * .7175 + (0 if s < 0 else .07), .0, -.5), 'M_Rail', 0) for s in (-1, 1)]; [g.box((c - 1.25, -.13, z - .13), (c + 1.25, -.08, z + .13), 'M_Wood', 0, 'b') for z in np.arange(-1.4, -45, -.65)]
    return g
RM = st.put(rim(), 'Platform_Rim', 'Walls')
# ---------- 遠樓三組：低層公寓／廊式中樓／細長高樓。每棟都收在原本的佔地與高度內 ----------
st.uvs['M_FacadeA'] = (9., 6.6); st.uvs['M_FacadeC'] = (3.0, 7.2)   # 同一張 M_Facade 貼圖，只改窗距：4.5 m 與 1.5 m
LOW = [(-26, -34, 16, 12, 10.4, 1), (-34, 2, 14, 16, 10.2, 0), (50, -30, 14, 12, 10.2, 1), (92, -10, 16, 14, 13.6, 0)]
MID = [(70, -36, 18, 12, 17.5, 1), (-30, 26, 13, 14, 18.5, 0), (-40, -78, 18, 14, 20.5, 0), (6, 72, 18, 12, 15, 0), (36, 74, 18, 12, 19.5, 1)]
TALL = [(-6, -84, 18, 14, 32.1, 1), (22, -92, 14, 14, 21.3, 0), (46, -88, 20, 14, 35.7, 1), (78, -80, 16, 14, 28.5, 0), (96, 14, 14, 16, 24.9, 0)]   # 高度取整層，窗列不被切到
def tank(g, x, z, y, r=.8, leg=1.2): [g.box((x + a - .05, y, z + b - .05), (x + a + .05, y + leg, z + b + .05), 'M_Frame', 0) for a in (-r * .7, r * .7) for b in (-r * .7, r * .7)]; g.lathe((x, y + leg, z), (0, 1, 0), [(0, r), (1.5, r), (1.8, r * .35)], 'M_Tank', 12)
def cap(g, x, z, w, d, y, t=.35, o=.15): g.box((x - o, y, z - o), (x + w + o, y + t, z + d + o), 'M_Concrete', .02)
def sealed(g, x, w, z, cells, ku, kv):   # 封窗：蓋住南面指定的窗格（欄從建物左緣數起、樓層從 0 起）
    i0 = math.ceil((x + .3) / (3 * ku) - .5 / 3)
    for i, j in cells: u, v = (i0 + i) * 3 * ku, j * 3 * kv; u + 2.2 * ku < x + w and g.quad([(u + .45 * ku, v + .95 * kv, z + .05), (u + 2.25 * ku, v + .95 * kv, z + .05), (u + 2.25 * ku, v + 2.35 * kv, z + .05), (u + .45 * ku, v + 2.35 * kv, z + .05)], 'P_Board')
def skyline(g):
    for n, (x, z, w, d, h, k) in enumerate(LOW):   # 低層公寓：寬窗、樓梯間突出、水塔架高
        g.box((x, -.3, z), (x + w, h, z + d), 'M_FacadeA', 0, 'b'); cap(g, x, z, w, d, h); sx = x + (w * .08 if k else w * .66); g.box((sx, h + .35, z + d * .25), (sx + w * .24, h + 2.9, z + d * .7), 'M_Concrete', 0, 'b'); tank(g, x + w * (.72 if k else .25), z + d * .5, h + .35); sealed(g, x, w, z + d, ([(1, 1), (0, 2)], [], [(1, 2)], [(1, 2), (2, 1)])[n], 1.5, 1.1)
    for x, z, w, d, h, k in MID:   # 廊式中樓：一端低兩層，橫向長窗；7 m 以下留白，讓人物頭肩後面安靜
        s = w * .62; a, b = ((x, s, h), (x + s, w - s, h - 5.6)) if k else ((x + w - s, s, h), (x, w - s, h - 5.6))
        for u, q, H_ in (a, b):
            g.box((u, -.3, z), (u + q, H_, z + d), 'M_Concrete', 0, 'b'); cap(g, u, z, q, d, H_, .3, .08)
            for y in np.arange(7., H_ - 1.6, 2.8): g.quad([(u + .7, y, z + d + .05), (u + q - .7, y, z + d + .05), (u + q - .7, y + 1.25, z + d + .05), (u + .7, y + 1.25, z + d + .05)], 'P_Slate'); z > 54 and g.quad([(u + q - .7, y, z - .05), (u + .7, y, z - .05), (u + .7, y + 1.25, z - .05), (u + q - .7, y + 1.25, z - .05)], 'P_Slate'); [g.quad([(X_, y, z_[0]), (X_, y, z_[1]), (X_, y + 1.25, z_[1]), (X_, y + 1.25, z_[0])], 'P_Slate') for X_, z_ in ((u + q + .05, (z + d - .8, z + .8)), (u - .05, (z + .8, z + d - .8))) if not (x + .1 < X_ < x + w - .1 and H_ == b[2])]
        g.box((a[0] + s * .34, h + .3, z + d * .3), (a[0] + s * .34 + 2.6, h + 2.2, z + d * .7), 'M_Concrete', 0, 'b')
    for x, z, w, d, h, k in TALL:   # 細長高樓：無窗基座、退縮塔身、頂端再退一次，窄窗密排
        i = w * .16; j = w * .3 if k else w * .16; g.box((x, -.3, z), (x + w, 8.6, z + d), 'M_Concrete', 0, 'b'); cap(g, x, z, w, d, 8.6); t = h - (7.2 if k else 3.6); g.box((x + i, 8.9, z + d * .12), (x + w - i, t, z + d * .88), 'M_FacadeC', 0, 'b'); cap(g, x + i, z + d * .12, w - 2 * i, d * .76, t, .3, .1); g.box((x + j, t + .3, z + d * .24), (x + w - i, h, z + d * .76), 'M_FacadeC', 0, 'b'); cap(g, x + j, z + d * .24, w - i - j, d * .52, h, .3, .1); k and tank(g, x + w * .56, z + d * .5, h + .3, .9, .7)
    for x, z, w, d, h in ((94, 38, 15, 14, 12), (-36, 48, 15, 14, 11)): block_house(g, x, z, w, d, h, 'M_Facade', 'M_Roofs', 1)   # 出口後方的斜頂屋維持原樣
    # 一道斷開的雨遮：搭在中右中樓的退縮屋頂上，高過人物頭肩；右半段脫開下垂，都在原佔地內
    y, z = 14.5, -28.6; [g.box((q - .07, 12.1, b - .07), (q + .07, y, b + .07), 'M_Frame', 0) for q in (81.7, 84.3, 87.4) for b in (z + .3, z + 3.3)]; g.box((81.4, y, z), (84.7, y + .16, z + 3.6), 'M_Frame', 0); T0 = g.T.copy(); g.T = tr(87.7, 12.95, z) @ rot('Z', -24); g.box((-2.5, 0, .1), (0, .16, 3.4), 'M_Frame', 0); g.T = T0
def far():
    g = G(); g.quad([(-90, -.4, 120), (160, -.4, 120), (160, -.4, -130), (-90, -.4, -130)], 'M_Ground')
    # 北端停放的平車與貨櫃、號誌、電桿
    for z, m in ((-8, 'M_BoxCream'), (-21.5, 'M_BoxTeal')): g.box((20.6, .55, z - 6.4), (23.4, .95, z + 6.4), I, .03); [g.lathe((22 + s * .62, .42, z + q), (s, 0, 0), [(0, .42), (.12, .42), (.13, .3), (.16, .3)], S, 24) for s in (-1, 1) for q in (-4.9, -3.3, 3.3, 4.9)]; [g.box((20.8, 1.0, z + a - 2.95), (23.2, 3.55, z + a + 2.95), m if a < 0 else 'M_BoxYellow', .02) for a in (-3.05, 3.05)]; [(setattr(g, 'T', tr(22, 0, z + 6.0)), corr(g, -1.1, 1.1, 1.1, 3.45, .045, 'M_BoxYellow', .24, .03), home(g))]
    for x, z in ((33.4, -7), (18.2, -16), (41, -24)): g.box((x - .08, -.3, z - .08), (x + .08, 5.2, z + .08), 'M_Frame', .01); g.rbox((x - .28, 3.9, z - .05), (x + .28, 5.3, z + .2), .24, X, 'z', .02); [g.lathe((x, 4.95 - i * .36, z + .2), (0, 0, 1), [(0, .11), (.02, .1)], m, 16, (False, True)) for i, m in enumerate(('M_Void', 'M_Signal' if x < 34 else 'M_Void', 'M_SignalG' if x > 34 else 'M_Void'))]
    for z in (-12, -30, -52, -78): [g.box((x - .14, -.3, z - .14), (x + .14, 8.6, z + .14), 'M_Frame', 0) for x in (16, 43)]; g.box((16, 7.9, z - .12), (43, 8.3, z + .12), 'M_Frame', 0)
    # 高架橋與城市剪影
    g.box((-80, 11, -66), (150, 13, -59), 'M_Concrete', 0); g.box((-80, 13, -59.6), (150, 14, -59.2), 'M_Concrete', 0); [g.box((x - 1, -.4, -64), (x + 1, 11.2, -61), 'M_Concrete', 0) for x in range(-70, 150, 22)]
    skyline(g); return g
FR = st.put(far(), 'City_Backdrop', 'Exterior'); [setattr(FR.material_slots[i], 'material', bpy.data.materials['M_Facade']) for i, m in enumerate(list(FR.data.materials)) if m.name in ('M_FacadeA', 'M_FacadeC')]
st.atlas('Rooms', [W1, W2, W3, W4, B1, B2], big=2); st.atlas('Train', [TRN]); st.atlas('Platform', [RM, FR])
def grade(p):   # 三組各偏一點冷暖，差距小，不搶角色
    c = np.ones((len(p), 3))
    for L, t in ((LOW, (1., .965, .92)), (MID, (.93, .97, .97)), (TALL, (.97, .97, 1.))):
        for x, z, w, d, *_ in L: c[(p[:, 0] > x - .3) & (p[:, 0] < x + w + .3) & (p[:, 2] > z - .3) & (p[:, 2] < z + d + .3)] = t
    return c
vcolor(FR, grade)
st.spec['blocks'] = [dict(node=n, rect=r, h=3.2) for n, r in zip(('Wall_Container_W', 'Wall_EquipmentRoom_E', 'Wall_Container_SE', 'Wall_EquipmentRoom_Mid'), w)] + [dict(node='Low_Buffer_W', rect=F['low'][0], h=.95), dict(node='Low_Buffer_S', rect=F['low'][1], h=.95)]
st.life(['notice', 'rest', 'store', 'ride', 'tea', 'pipe', 'plants', 'work', 'parts', 'wash'], 6, 15, keep=[(22, 0), (37, 0), (22, 54), (37, 54)]); st.export('platform.glb', [st.root]); st.finish()
