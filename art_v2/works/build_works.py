"""02 軸承修配廠｜壓床與捲門。python build_works.py → works.glb、works.blend。場地座標：x 東、y 上、z 南，原點在西北角地面。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; from parts import *; import meshkit
F = {"id": "works", "name": "軸承修配廠", "size": [56, 42], "p": [7, 35], "out": [49, 35], "obj": [[12, 9], [45, 9]], "e": [[42, 28], [18, 28], [37, 5]], "wall": [[26, 0, 4, 5], [22, 19, 12, 9], [7, 17, 10, 5], [40, 17, 9, 5]], "low": [[16, 32, 4, 2], [36, 32, 4, 2]], "remove": [[26, 5, 4, 14]]}
st = Stage(__file__, 'works', F, ('Floor', 'Walls', 'Blocks', 'Shutter', 'Roof', 'Overhead', 'Exterior')); D = math.radians
LG, BLU, LEM, T, TD, C, Y, S, B, I, X, GR, R = 'P_Light', 'P_Blue', 'P_Lemon', 'P_Teal', 'P_TealDark', 'P_Cream', 'P_Yellow', 'P_Steel', 'P_Bright', 'P_Iron', 'P_Black', 'P_Grip', 'P_Rubber'
procs({LG: ('#bfc3bb', .44, dict(edge=.75, wear='#7d8583', primer='#8d9591', grime=.5, streak=.35)), BLU: ('#5f7383', .45, dict(edge=.9, wear='#8b989c', primer='#4c6070', grime=.5, streak=.3, scuff=(.3, 1.2, 1.))), LEM: ('#dcc63a', .42, dict(edge=.9, wear='#7b7d70', primer='#a89a4a', grime=.4, streak=.25)), 'P_Door': ('#b98f45', .5, dict(edge=1., wear='#8d8f86', primer='#7d6a44', grime=.55, streak=.5, scuff=(.2, 1.1, 1.1)))}); st.flats(M_Rope=('#c6bda2', .9, 0)); pbr('M_Glass', color='#b9ccd2', rough=.12, alpha=.28, double=True); pbr('M_TubeCool', color='#f2f8ff', rough=.4, emit=('#dcecff', 9.)); pbr('M_TubeWarm', color='#fff0d8', rough=.4, emit=('#ffc987', 9.)); pbr('M_Indicator', color='#8fd6a4', rough=.4, emit=('#74dd9c', 2.))
# ---------- 可拼貼表面 ----------
def plate(x, y, n, n2):
    u, v = (x * 12) % 1, (y * 12) % 1; k = ((x * 12).astype(int) + (y * 12).astype(int)) % 2; a = np.where(k, np.abs(u - .5) * 3.4 + np.abs(v - .5) * 1.1, np.abs(u - .5) * 1.1 + np.abs(v - .5) * 3.4); q = 1 - step(.42, .5, a); return [(q * .5, '#c3c8c6', q * .0022, -.12)]
def slab(x, y, n, n2):
    w = .004; jx = np.minimum(x % 4, 4 - x % 4); jy = np.minimum(y % 4, 4 - y % 4); j = 1 - step(w, w * 2.6, np.minimum(jx, jy)); cr = np.abs(n - .5); c = (1 - step(.0025, .006, cr)) * step(.56, .62, n2 * .3 + n * .7) ; return [(j * .85, '#2c3030', -j * .004, .2), (c * .6, '#34393a', -c * .002, .15)]
def trough(x, y, n, n2):
    e = np.minimum(y % .6, .6 - y % .6); g_ = 1 - step(.012, .018, e); p = np.minimum(x % 1.2, 1.2 - x % 1.2); g2 = 1 - step(.004, .007, p); h = np.hypot((x % 1.2) - .6, (y % .6) - .3); hole = (1 - step(.04, .046, h)) - (1 - step(.024, .03, h)); return plate(x, y, n, n2) + [(np.maximum(g_, g2) * .9, '#1c2021', -np.maximum(g_, g2) * .003, .2), (np.clip(hole, 0, 1) * .8, '#22282a', 0, .1)]
def paint(x, y, n, n2): q = 1 - step(.6, .66, n * .5 + n2 * .5); return [(q * .92, '#bd8a2e', q * .0006, -.05)]
st.surf('M_Frame', '#4a6463', .08, 2., 33, .5, .0004, '#4a4a40', chip='#7d8783'); st.surf('M_Floor', '#6d7472', .1, 8., 11, .5, .0012, '#626967', pattern=slab, size=PX); st.surf('M_LineYellow', '#6d7472', .1, 2., 13, .5, .001, pattern=paint); st.surf('M_Trough', '#6f7777', .1, 1.2, 14, .42, .0006, '#4a4038', metal=.75, pattern=trough); st.surf('M_Plate', '#7a8282', .1, 1., 15, .4, .0006, '#4d4a42', metal=.7, pattern=plate)
st.surf('M_Plaster', '#b9bbae', .09, 5., 21, .85, .002, '#858b84', streaks=.25); st.surf('M_Dado', '#5f7a77', .08, 5., 22, .55, .001, '#4c5f5d', chip='#a7aba0', streaks=.3); st.surf('M_Concrete', '#83867f', .12, 3., 23, .82, .002, '#5d625d'); st.surf('M_PaintGrey', '#b4b9b1', .06, 2.5, 24, .46, .0005, '#8a8f88', chip='#737b79', streaks=.18); st.surf('M_PaintTeal', '#7c9894', .08, 2.5, 25, .5, .0005, '#4a4a3c', chip='#77807a', streaks=.15); st.surf('M_Steel', '#59666a', .1, 1.5, 26, .5, .0004, '#5b4c3e', metal=.5)
def slat(x, y, n, n2): return [(step(.6, .8, fbm(len(x), len(x), 30, 3, 5, .12)) * .25, '#6d5c3c', 0, .1)]
st.surf('M_DoorYellow', '#b78c42', .1, 3., 27, .5, .0004, '#80683c', chip='#8c9189', streaks=.35, pattern=slat)
def deck(x, y, n, n2): u = (x / .25) % 1; q = step(.0, .12, u) * (1 - step(.5, .62, u)); return [(None if 0 else (1 - q) * .35, '#2b3638', q * .03, 0)]
st.surf('M_Deck', '#55656a', .08, 2., 28, .6, .0005, '#4b4438', metal=.2, pattern=deck)
# ---------- 地面 ----------
nz = fbm(256, 256, 7, 5, 31); N2 = lambda x, z: nz[np.clip(np.asarray(z) / 42 * 255, 0, 255).astype(int), np.clip(np.asarray(x) / 56 * 255, 0, 255).astype(int)]
near = lambda x, z, r: np.hypot(np.maximum(np.maximum(r[0] - x, x - r[0] - r[2]), 0), np.maximum(np.maximum(r[1] - z, z - r[1] - r[3]), 0))
def tint(x, z):
    k = .84 + .3 * (N2(x, z) - .5)
    for r in F['wall']: k = k - .15 * np.clip(1 - near(x, z, r) / 1.6, 0, 1)
    k = k - .1 * np.exp(-((z - 30.) / 1.3) ** 2) - .08 * np.exp(-((x - 20.) / 1.) ** 2) - .08 * np.exp(-((x - 36.) / 1.) ** 2); return k
big = fbm(PX, PX, 14, 6, 41)
def rough(X, Z, r0): w = step(.52, .66, big); return np.clip(r0 - .1 - w * .17 + .1 * np.clip(1 - np.abs(Z - 30) / 1.5, 0, 1), .16, .85)
off = [(r[0] - .5, r[1] - .5, r[0] + r[2] + .5, r[1] + r[3] + .5) for r in F['wall'][1:] + F['low']] + [(25.5, -1, 30.5, 19.6)]; LW = .12
ST = [(2.6, 29.4, 53.4, 29.52), (2.6, 38.0, 53.4, 38.12), (2.6, 2.6, 2.72, 38.12), (53.28, 2.6, 53.4, 29.52)]   # 主走道邊線
def band(x, z):
    if z > 8.7 and z < 9.3 and x < 10.8: return 'M_Trough'
    for a, b, c, d in ST:
        if a < x < c and b < z < d: return 'M_LineYellow'
    for a, b, c, d in off:
        if a < x < c and b < z < d and not (a + LW < x < c - LW and b + LW < z < d - LW): return 'M_LineYellow'
xs = {round(v, 3) for a, b, c, d in off for v in (a, a + LW, c - LW, c)} | {10.8} | {q for s_ in ST for q in (s_[0], s_[2])}; zs = {round(v, 3) for a, b, c, d in off for v in (b, b + LW, d - LW, d) if v > 0} | {8.7, 9.3} | {q for s_ in ST for q in (s_[1], s_[3])}
st.uvs['M_Trough'] = (1.2, .6); st.floor(tint, rough, xs, zs, band); st.kerb(gaps=[('E', 32, 38)])
# ---------- 外牆、窗、柱、管線 ----------
HH = 10.3; mt = lambda a, c, b, d: 'M_Dado' if d <= 1.41 else 'M_Plaster'; W0, W1 = 5., 8.2; NX = [3.5 + 7 * i for i in range(8)]; NZ = [3.75, 10.75, 17.75, 24.75, 31.75, 38.75]
st.wall('N', HH, mt, [(x - 2.3, x + 2.3, W0, W1) for x in NX], cuts=(1.4,)); st.wall('S', HH, mt, [(x - 2.3, x + 2.3, W0, W1) for x in NX], cuts=(1.4,)); st.wall('W', HH, mt, [(z - 2.2, z + 2.2, W0, W1) for z in NZ], cuts=(1.4,)); st.wall('E', HH, mt, [(z - 2.2, z + 2.2, W0, W1) for z in NZ[:4]] + [(32, 38, 0, 4.2)], cuts=(1.4,))
win = st.put(window(4.6, 3.2, 8, 5, 'M_Frame', 'M_Glass', {(2, 3), (6, 1)}, 4), 'Window', 'Walls', (*st.side('N', NX[0], W0)[0],)); atl = [win]
def inst(me, sd, q, y, n, d=0, par='Walls'): p, a = st.side(sd, q, y, d); return st.inst(n, me, par, p, a)
for sd, L in (('N', NX[1:]), ('S', NX)): [inst(win, sd, x, W0, f'Window_{sd}{i}') for i, x in enumerate(L)]
win2 = st.put(window(4.4, 3.2, 8, 5, 'M_Frame', 'M_Glass', {(1, 0), (5, 2)}, 4), 'Window_W0', 'Walls'); win2.location = conv(st.side('W', NZ[0], W0)[0]); win2.rotation_euler = (0, 0, D(90)); atl.append(win2); [inst(win2, 'W', z, W0, f'Window_W{i + 1}') for i, z in enumerate(NZ[1:])]; [inst(win2, 'E', z, W0, f'Window_E{i}') for i, z in enumerate(NZ[:4])]
col_ = st.put(column(HH, T, 'M_Concrete', (2.4, BLU)), 'Column', 'Walls', st.side('N', 0.3)[0]); atl.append(col_); CX = [7 * i for i in range(1, 8)] + [55.7]; CZ = [.25, 7.25, 14.25, 21.25, 28.25]
[inst(col_, 'N', x, 0, f'Column_N{i}') for i, x in enumerate(CX) if x != 28]; [inst(col_, 'S', x, 0, f'Column_S{i}') for i, x in enumerate([.3] + CX)]; [inst(col_, 'W', z, 0, f'Column_W{i}') for i, z in enumerate(CZ[1:] + [35.25])]; [inst(col_, 'E', z, 0, f'Column_E{i}') for i, z in enumerate(CZ[1:] + [38.6])]
def wallkit():
    """牆上的管線、配電箱、暖氣、鐘、廠名；全部在界線外的 0.5 m 內。"""
    g = G(); at = lambda sd, q=0, y=0: setattr(g, 'T', tr(*st.side(sd, q, y)[0]) @ rot('Y', st.side(sd, q, y)[1]))
    at('N'); pipe(g, [(.4, 3.5, .2), (55.6, 3.5, .2)], .075, C, 3.5, 0.); pipe(g, [(.4, 3.78, .16), (24.5, 3.78, .16), (24.5, 9.2, .16)], .05, Y, 3.5, 0.); pipe(g, [(55.6, 3.78, .16), (31.6, 3.78, .16), (31.6, 9.2, .16)], .05, S, 3.5, 0.); [pipe(g, [(x, 3.5, .2), (x, .9, .2)], .045, C, 1.2, 0.) for x in (10.5, 17.6, 38.6, 45.6)]
    g.text('軸承修配廠', (15.8, 4.15, .012), .62, 'M_Black', d=.01, align='CENTER')
    for x in (3.4, 45.4):   # 暖氣片
        for i in range(14): g.rbox((x + i * .1, .25, .09), (x + i * .1 + .08, 1.05, .27), .035, C, 'x', .008)
        [g.sweep([(x - .1, y, .18), (x + 1.5, y, .18)], .03, C, 10) for y in (.34, .95)]
    ebox(g, 38.9, 1.1, 39.7, 2.2, 0., C, .2, '照明'); ebox(g, 40., 1.3, 40.6, 2.0, 0., T, .16)
    g.lathe((50.6, 4.3, 0), (0, 0, 1), [(0, .36), (.09, .36), (.11, .33), (.09, .31)], TD, 36, (True, False)); g.lathe((50.6, 4.3, .085), (0, 0, 1), [(0, .315), (.001, .31)], 'M_Cream', 36, (False, True)); T0 = g.T.copy()
    for i in range(12): g.T = T0 @ tr(50.6, 4.3, .087) @ rot('Z', i * 30); g.box((-.009, .24, 0), (.009, .29, .002), 'M_Black', 0)
    for a, l, w in ((-52, .15, .013), (128, .23, .009)): g.T = T0 @ tr(50.6, 4.3, .09) @ rot('Z', a); g.box((-w, -.04, 0), (w, l, .004), 'M_Black', 0)
    # 西牆：齊地線槽接上的主電箱
    at('W'); q = 42 - 9.0 - 42; q = -9.; Z = lambda z: z; g.T = tr(-.5, 0, 0) @ rot('Y', 90); ex = -9.0
    g.box((ex - 1.25, .14, .0), (ex + 1.25, 2.35, .34), T, .02); [door(g, ex + a, .3, ex + b, 2.22, .34, TD, h) for a, b, h in ((-1.18, -.03, 0), (.03, 1.18, 1))]; g.box((ex - .28, -.0, .36), (ex + .28, .3, .5), I, .01); [g.sweep([(ex - .2 + i * .1, .0, .43), (ex - .2 + i * .1, .32, .43), (ex - .2 + i * .1, .42, .34)], .026, X, 8) for i in range(5)]; [gauge(g, ex + x, 1.95, .385, .1, a) for x, a in ((-.72, 40), (-.4, -20), (.4, 10))]; g.box((ex + .55, 1.85, .38), (ex + .95, 2.05, .4), 'M_Cream', .003); g.text('總配電', (ex + .75, 1.95, .4005), .1, 'M_Black', d=.002); [pipe(g, [(ex + x, 2.35, .16), (ex + x, 9.2, .16)], .055, m, 1.7, 0.) for x, m in ((-.7, C), (-.45, C), (.6, Y))]
    pipe(g, [(-41.6, 3.5, .2), (-.4, 3.5, .2)], .075, C, 3.5, 0.); ebox(g, -26.6, 1.0, -25.9, 1.9, 0., C, .18, '風扇'); 
    # 東牆
    g.T = tr(56.5, 0, 42) @ rot('Y', -90); g.T = tr(56.5, 0, 0) @ rot('Y', -90); pipe(g, [(.4, 3.5, .2), (31.1, 3.5, .2), (31.1, 9.2, .2)], .075, C, 3.5, 0.); ebox(g, 38.9 - 7.9 + .05, 1.0, 31.75, 1.75, 0., LEM, .18, '貨梯'); [g.box((a, 0, -.02), (a + .3, 4.35, .12), LEM, .015) for a in (31.72 + .0, 37.98)] ; g.box((31.72, 4.2, -.02), (38.28, 4.75, .14), LEM, .015); g.text('貨梯 2,000 kg', (35, 4.36, .142), .24, 'M_Black', d=.004); g.box((9.4, 1.2, 0), (11.8, 2.6, .04), 'M_Cream', .008); [g.box((9.5 + (i % 4) * .57, 1.3 + (i // 4) * .62, .038), (9.98 + (i % 4) * .57, 1.82 + (i // 4) * .62, .046), (C, Y, LG)[i % 3], .002) for i in range(8)]
    # 南牆：西南入口的封閉大門
    g.T = tr(0, 0, 42.5) @ rot('Y', 180); g.box((-10.2, 3.95, .003), (-3.4, 4.25, .22), TD, .015)
    for s in (0, 1): x = -10 + s * 3.32; g.box((x, .16, .03), (x + 3.24, 3.95, .13), T, .015); [g.box((x + .05, y, .12), (x + 3.19, y + .12, .17), TD, .01) for y in (.25, 1.35, 2.5, 3.6)]; [g.box((x + a, .25, .12), (x + a + .12, 3.7, .165), TD, .01) for a in (.055, 1.55, 3.065)]; g.sweep([(x + (2.85 if not s else .4), 1.0, .17), (x + (2.85 if not s else .4), 1.02, .24), (x + (2.85 if not s else .4), 1.4, .24), (x + (2.85 if not s else .4), 1.42, .17)], .018, GR, 8)
    pipe(g, [(-55.6, 3.5, .2), (-11.2, 3.5, .2), (-11.2, 9.2, .2)], .075, C, 3.5, 0.); return g
atl.append(st.put(wallkit(), 'Wall_Fittings', 'Walls'))
# ---------- 中央壓床 ----------
def press():
    g = G(); r = F['wall'][1]; blockbase(g, r, 3.2, TD, LG, fill=False, post=LG, pw=.5); M = 'M_PaintGrey'
    g.box((23.1, .22, 19.3), (33.7, 3.08, 26.08), M, 0, 'tb'); [g.box((22.3, .22, a), (23.12, 3.08, b), M, 0, 'tb') for a, b in ((19.3, 21.55), (25.45, 27.7))]; [g.box((a, .22, 26.08), (b, 3.08, 27.7), M, 0, 'tb') for a, b in ((23.1, 25.2), (30.8, 33.7))]
    # 西面：飛輪與箱形背架
    L = face(g, r, 'W'); cx, cy = 4.5, 1.64
    for x in (2.6, 3.5, 5.42, 6.32): g.box((x - .07, .25, -1.12), (x + .07, 3.06, -.93), TD, .015)
    for y in (.62, 1.56, 2.5): g.box((2.56, y, -1.115), (6.44, y + .16, -.95), TD, .012)
    g.ring((cx, cy, -.66), (0, 0, 1), 1.02, 1.3, .44, LG, 72, .025); g.ring((cx, cy, -.61), (0, 0, 1), .98, 1.05, .34, TD, 72, .01); g.lathe((cx, cy, -.95), (0, 0, 1), [(0, .2), (.22, .2), (.24, .3), (.72, .3), (.76, .26), (.77, .17), (.84, .16), (.85, .13)], LG, 36); g.lathe((cx, cy, -.11), (0, 0, 1), [(0, .1), (.05, .1), (.06, .08)], B, 20); T0 = g.T.copy()
    for i in range(6):
        g.T = T0 @ tr(cx, cy, 0) @ rot('Z', i * 60 + 12); g.loft([[(x * w + b, y, z) for x, z in ((-1, -.52), (-.6, -.56), (.6, -.56), (1, -.52), (1, -.36), (.6, -.32), (-.6, -.32), (-1, -.36))] for y, w, b in ((.26, .15, 0), (.45, .1, .02), (.7, .085, .035), (.9, .1, .02), (1.05, .16, 0))], LG); [g.lathe((x, .21, -.19), (0, 0, 1), [(0, .028), (.03, .028), (.036, .018)], S, 6) for x in (0,)]
    for i in range(4): a = np.linspace(D(i * 90 + 4), D(i * 90 + 16), 5); g.T = T0; g.extrude([(cx + 1.27 * math.cos(q), cy + 1.27 * math.sin(q)) for q in a] + [(cx + 1.06 * math.cos(q), cy + 1.06 * math.sin(q)) for q in a[::-1]], -.23, -.216, Y, 'z')
    [g.sweep([(2.72, y, -.1), (6.28, y, -.1)], .028, Y, 10) for y in (.5, .82)]; [g.sweep([(x, .24, -.1), (x, .82, -.1)], .028, Y, 10) for x in (2.74, 4.5, 6.26)]; [g.box((x - .05, .22, -.24), (x + .05, 3.06, -.02), LG, .012) for x in (2.52, 6.48)]
    louvre(g, .72, 1.85, 2.25, 2.75, -.29, 9, LG); door(g, .72, .42, 2.25, 1.62, -.29, LG, 0); ebox(g, 6.8, 1.5, 7.55, 2.7, -.29, C, .15, '離合'); g.rbox((7.7, 1.2, -.28), (8.3, 2.7, -.06), .06, 'P_TealDark', 'y', .02); gauge(g, 8.0, 2.35, -.06 - .0, .13, 25) if False else gauge(g, 8.0, 2.35, -.105, .14, 25); gauge(g, 8.0, 1.95, -.105, .09, -40); pipe(g, [(7.2, 1.5, -.2), (7.2, .75, -.2), (8.0, .75, -.2), (8.0, 1.2, -.2)], .035, B, .5); panel(g, 6.8, .4, 7.55, .62, -.29, X)
    # 南面：模座與滑塊
    L = face(g, r, 'S'); g.box((3.2, .22, -1.92), (8.8, .86, -.12), LG, .03); g.box((3.3, .86, -1.9), (8.7, .95, -.16), S, .012)
    for x in np.linspace(3.9, 8.1, 7): g.box((x - .035, .948, -1.88), (x + .035, .952, -.17), 'M_Black', 0)
    g.box((3.2, 2.6, -1.92), (8.8, 3.08, -.1), LG, .03); g.box((4.25, 1.95, -1.7), (7.75, 2.72, -.34), LG, .04); g.box((4.4, 1.86, -1.62), (7.6, 1.97, -.4), S, .012); [g.lathe((x, .93, z), (0, 1, 0), [(0, .19), (.06, .19), (.065, .125), (1.62, .125), (1.625, .2), (1.75, .2)], B, 28) for x in (3.72, 8.28) for z in (-.45, -1.55)]
    g.box((5.0, .95, -1.35), (7.0, 1.2, -.6), I, .02); g.box((5.2, 1.2, -1.25), (6.8, 1.32, -.7), S, .015); g.box((5.0, 1.62, -1.35), (7.0, 1.87, -.6), I, .02); [g.ring((x, 1.32, -.97), (0, 1, 0), .14, .22, .13, B, 28, .015) for x in (5.6, 6.35)]; [g.lathe((x, 1.2, z), (0, 1, 0), [(0, .035), (.45, .035)], B, 12) for x in (5.1, 6.9) for z in (-1.28, -.67)]
    g.box((4.3, 2.735 - .16, -.33), (7.7, 2.6, -.3), Y, .004); g.lathe((4.4, 2.56, -.24), (1, 0, 0), [(0, .024), (3.2, .024)], 'M_TubeCool', 10); g.text('壓床 No.2　160 T', (6, 2.79, -.098), .2, 'M_Black', d=.004); [g.box((3.25 + i * .5, .3, -.125), (3.5 + i * .5, .42, -.112), Y if i % 2 else X, .002) for i in range(11)]
    [g.sweep([(x, .55, -.1 + .04), (x + .6, .55, -.06)], .022, GR, 8) for x in (4., 5.7, 7.4)]
    ebox(g, .75, 1.05, 1.75, 2.65, -.29, C, .2); [gauge(g, .98 + i * .27, 2.42, -.075, .09, 60 - i * 50) for i in range(3)]; buttons(g, .95, 2.15, -.07, 6, .12); g.box((.92, 1.6, -.075), (1.55, 1.98, -.066), X, .003); g.box((.96, 1.64, -.067), (1.51, 1.94, -.0635), 'M_Indicator', 0); buttons(g, .98, 1.32, -.07, 2, .5, (Y, Y)); panel(g, 1.95, 1.05, 2.95, 2.65, -.29, LG); pipe(g, [(2.3, .3, -.17), (2.3, 2.9, -.17)], .045, C, .8, -.29); pipe(g, [(2.6, .3, -.17), (2.6, 1.8, -.17), (3.1, 1.8, -.17)], .035, B, .6, -.29); panel(g, .75, .4, 2.95, .85, -.29, LG)
    louvre(g, 9.2, .5, 11.25, 1.35, -.29, 8, LG); [g.lathe((9.5 + i * .5, 1.62, -.16), (0, 1, 0), [(0, .06), (.03, .13), (.08, .14), (.95, .14), (1.05, .1), (1.1, .05), (1.2, .045)], (Y, C, C, C)[i], 24) for i in range(4)]; [g.box((9.25, y, -.3), (11.25, y + .06, -.03), I, .008) for y in (1.8, 2.4)]; g.box((9.25, 1.55, -.3), (11.25, 1.62, -.02), I, .008); pipe(g, [(9.5, 2.84, -.16), (9.5, 2.95, -.16), (11.0, 2.95, -.16), (11.0, 2.84, -.16)], .025, B)
    # 東面、北面：檢修板、爬梯、軟管
    L = face(g, r, 'E'); [panel(g, .75 + i * 1.95, .42, 2.55 + i * 1.95, 2.85, -.29, LG, .035) for i in (0, 3)]; louvre(g, 2.8, .55, 6.4, 1.25, -.29, 6, LG); louvre(g, 2.8, 1.65, 4.4, 2.75, -.29, 9, LG); [g.sweep([(x, .35, -.12), (x, 3.0, -.12)], .024, Y, 8) for x in (4.95, 5.45)]; [g.sweep([(4.95, .5 + i * .3, -.12), (5.45, .5 + i * .3, -.12)], .016, GR, 8) for i in range(9)]; [g.box((x - .02, y, -.3), (x + .02, y + .05, -.11), I, .004) for x in (4.95, 5.45) for y in (.7, 2.6)]; door(g, 5.75, 1.6, 6.45, 2.75, -.29, LG, 1)
    L = face(g, r, 'N')
    for a in (.7, 8.35): door(g, a, .4, a + 1.4, 2.8, -.29, LG, 0); door(g, a + 1.5, .4, a + 2.9, 2.8, -.29, LG, 1); g.box((a + .25, 2.1, -.25), (a + 1.15, 2.5, -.238), X, .003); 
    return g
def lathe_mod(g, a, b):
    """面上 a–b 的車床護罩：凹腔深 1.3，後方封板。"""
    z = -1.32; w = b - a; g.box((a, .22, -1.4), (b, 3.08, z), 'M_PaintTeal', 0, 'tb'); g.box((a, .22, z - .02), (b, .8, -.26), T, .015); g.box((a, 2.5, z - .02), (b, 3.08, -.26), T, .015); [g.box((x, .78, z - .02), (x + .16, 2.52, -.24), T, .012) for x in (a, b - .16)]; g.box((a + .16, .8, -1.3), (b - .16, .84, -.3), S, .006); [g.box((a + .6, .84, q - .07), (b - .3, .99, q + .07), I, .012) for q in (-1.0, -.62)]; [g.box((a + .6, .985, q - .03), (b - .3, 1.01, q + .03), B, .006) for q in (-1.0, -.62)]
    g.box((a + .2, .84, -1.28), (a + 1.15, 1.95, -.4), C, .03); g.box((a + .3, 1.5, -.405), (a + 1.05, 1.88, -.39), X, .004); buttons(g, a + .42, 1.78, -.39, 5, .12); gauge(g, a + .47, 1.6, -.4, .06, 30); [g.lathe((a + .75 + i * .2, 1.15, -.4), (0, 0, 1), [(0, .03), (.05, .025), (.06, .05), (.09, .05)], GR, 14) for i in range(2)]
    g.lathe((a + 1.14, 1.42, -.81), (1, 0, 0), [(0, .12), (.06, .12), (.065, .3), (.09, .315), (.23, .315), (.25, .3), (.255, .1), (.3, .09)], S, 40); T0 = g.T.copy()
    for i in range(3): g.T = T0 @ tr(a + 1.38, 1.42, -.81) @ rot('X', i * 120); g.box((0, .08, -.045), (.1, .25, .045), B, .01)
    g.T = T0; g.lathe((a + 1.42, 1.42, -.81), (1, 0, 0), [(0, .085), (w * .25, .085), (w * .25 + .003, .06), (w * .42, .06), (w * .42 + .003, .04), (w * .5, .04)], B, 28); q = b - .95; g.box((q, .99, -1.05), (q + .5, 1.55, -.57), C, .03); g.lathe((q - .22, 1.42, -.81), (1, 0, 0), [(0, .008), (.1, .045), (.23, .05)], B, 20); g.lathe((q + .5, 1.42, -.81), (1, 0, 0), [(0, .04), (.08, .04), (.082, .13), (.11, .13)], GR, 20); m = a + 1.42 + w * .28; g.box((m, 1.0, -1.1), (m + .4, 1.12, -.36), S, .012); g.box((m + .08, 1.12, -.75), (m + .3, 1.36, -.5), I, .012); g.lathe((m + .2, 1.08, -.36), (0, 0, 1), [(0, .03), (.05, .03), (.052, .1), (.075, .1)], GR, 18)
    g.lathe((a + .4, 2.46, -.7), (1, 0, 0), [(0, .024), (w - .8, .024)], 'M_TubeCool', 10); g.box((a + .3, 2.47, -.8), (b - .3, 2.52, -.6), C, .006)
    # 護罩滑門停在右半，窗格露出內部
    x0, x1 = a + w * .55, b - .1; g.box((x0, .82, -.25), (x1, 1.35, -.2), Y, .012); g.box((x0, 2.3, -.25), (x1, 2.5, -.2), Y, .012); [g.box((x, 1.33, -.25), (x + .1, 2.32, -.2), Y, .01) for x in (x0, (x0 + x1) / 2 - .05, x1 - .1)]; g.quad([(x0, 1.33, -.225), (x1, 1.33, -.225), (x1, 2.32, -.225), (x0, 2.32, -.225)], 'M_Glass'); g.sweep([(x0 + .1, .95, -.2), (x0 + .1, .97, -.13), (x0 + .1, 1.22, -.13), (x0 + .1, 1.24, -.2)], .014, GR, 8); [g.box((a + .1, y, -.24), (b - .05, y + .05, -.16), I, .006) for y in (.76, 2.5)]
    n = max(2, int(w / 1.1)); [(g.box((a + .12 + i * (w - .24) / n, .3, -.265), (a + .04 + (i + 1) * (w - .24) / n, .7, -.22), T, .01), g.box((a + .12 + (i + .32) * (w - .24) / n, .55, -.225), (a + .04 + (i + .68) * (w - .24) / n, .59, -.18), GR, .006)) for i in range(n)]
def cab_mod(g, a, b, seed=0, m=C):
    """面上 a–b 的封板刀具櫃：雙開門、標籤、封條。"""
    g.box((a, .22, -1.4), (b, 3.08, -.28), 'M_PaintTeal', 0, 'tb'); n = max(1, round((b - a) / 1.12)); w = (b - a) / n
    for i in range(n):
        x = a + i * w; door(g, x + .05, .36, x + w - .05, 1.42, -.29, m, i % 2); door(g, x + .05, 1.5, x + w - .05, 2.92, -.29, m, i % 2); g.box((x + w * .3, 2.55, -.252), (x + w * .7, 2.72, -.243), 'M_Cream', .001); g.text(f'{"刀具" if (i + seed) % 2 else "軸承"}{i + 1 + seed:02d}', (x + w * .5, 2.6, -.2428), .1, 'M_Black', d=.001)
        if (i + seed) % 3 == 1: g.T, T0 = g.T @ tr(x + w * .5, 1.45, -.238) @ rot('Z', 24), g.T.copy(); g.box((-.52, -.05, 0), (.52, .05, .006), Y, .001); g.T = T0
        else: g.box((x + w - .16 if i % 2 == 0 else x + .08, 1.62, -.245), (x + w - .08 if i % 2 == 0 else x + .16, 1.82, -.2), S, .008)
def end_mod(g, L, kind):
    """端面（5 m）：電箱、百葉、切削液桶。"""
    if kind: louvre(g, .6, 1.7, 2.1, 2.75, -.29, 9, T); door(g, .6, .4, 2.1, 1.45, -.29, T, 0); ebox(g, 2.5, 1.2, 3.3, 2.6, -.29, C, .19, '380V'); pipe(g, [(2.9, 1.2, -.18), (2.9, .3, -.18)], .04, X, .5); panel(g, 3.55, .42, L - .55, 2.8, -.29, T)
    else: panel(g, .55, .42, 1.75, 2.8, -.29, T); g.box((1.95, .3, -.29), (2.95, 1.2, -.05), I, .02); [g.lathe((2.2 + i * .5, 1.2, -.17), (0, 1, 0), [(0, .09), (.05, .09), (.06, .05), (.12, .05)], (Y, C)[i], 20) for i in range(2)]; pipe(g, [(2.2, 1.3, -.17), (2.2, 2.4, -.17), (3.5, 2.4, -.17), (3.5, 2.9, -.17)], .03, B, .7, -.29); gauge(g, 2.7, 1.75, -.24, .13, 15); louvre(g, 3.3, .5, L - .6, 1.9, -.29, 10, T)
def machine(r, S_, N_, cradle=None):
    g = G(); blockbase(g, r, 3.2, TD, T, fill=False, post=T); x, z, w, d = r; g.box((x + .29, .22, z + 1.38), (x + w - .29, 3.08, z + d - 1.38), 'M_PaintTeal', 0, 'tb')
    for sd, L_ in (('S', S_), ('N', N_)): face(g, r, sd); [f(g, *a) for f, *a in L_]
    for sd, k in (('W', 0), ('E', 1)): end_mod(g, face(g, r, sd), k)
    return g
def cradle(g, a, b):
    """儀器托座：嵌在既有機台裡的軟墊座與量測架。"""
    z = -.95; g.box((a, .22, -1.4), (b, 3.08, z), 'M_PaintTeal', 0, 'tb'); g.box((a, .22, z - .02), (b, .95, -.24), T, .015); g.box((a, 2.35, z - .02), (b, 3.08, -.24), T, .015); [g.box((x, .93, z - .02), (x + .2, 2.37, -.22), T, .012) for x in (a, b - .2)]; g.box((a + .2, .95, -.93), (b - .2, 1.0, -.26), GR, .008); c = (a + b) / 2
    for s in (-1, 1): g.extrude([(s * .52 + c - .06, 1.0), (s * .52 + c + .06, 1.0), (s * .52 + c + .06, 1.2), (s * .52 + c - .06, 1.32 if s < 0 else 1.2)] if False else [(c + s * .46, 1.0), (c + s * .62, 1.0), (c + s * .62, 1.36), (c + s * .54, 1.36), (c + s * .46, 1.2)], -.85, -.38, C, 'z', .012); g.extrude([(c + s * .452, 1.17), (c + s * .53, 1.345), (c + s * .50, 1.36), (c + s * .425, 1.185)], -.83, -.4, R, 'z', .004)
    g.rbox((c - .45, 1.0, -.84), (c + .45, 1.06, -.4), .04, R, 'y', .015); g.sweep([(c - .85, 1.0, -.7), (c - .85, 1.9, -.7), (c - .5, 2.1, -.62)], .02, B, 10); g.lathe((c - .5, 2.1, -.62), (.35, -1, .1), [(0, .03), (.05, .06), (.12, .1), (.13, .095), (.1, .05)], C, 20, (True, False)); g.sweep([(c + .85, 1.0, -.7), (c + .85, 1.75, -.7)], .02, B, 10); g.box((c + .55, 1.5, -.72), (c + .92, 1.56, -.64), Y, .008); gauge(g, c + .62, 1.53, -.62, .09, 35)
    [g.lathe((c - .72 + i * .16, 1.5 + .0, z), (0, 0, 1), [(0, .04), (.03, .04), (.035, .03), (.02, .025)], X, 16) for i in range(3)]; g.box((c - .1, 1.75, z), (c + .5, 2.15, z + .05), X, .01); g.box((c - .06, 1.79, z + .045), (c + .46, 2.11, z + .053), 'M_Indicator', 0); g.text('量測座 B', (c, 2.58, -.236), .16, 'M_Cream', d=.003); door(g, a + .1, .34, c - .04, .84, -.25, T, 0, False); door(g, c + .04, .34, b - .1, .84, -.25, T, 1, False); g.lathe((a + .4, 2.3, -.5), (1, 0, 0), [(0, .02), (b - a - .8, .02)], 'M_TubeWarm', 10)
def gateroom():
    g = G(); r = F['wall'][0]; blockbase(g, r, 3.2, 'P_Concrete', TD, 'M_PaintTeal', post=TD, pw=.3); L = face(g, r, 'W'); door(g, 1.0, .3, 2.05, 2.5, -.29, 'P_Door', 0); g.text('門機房', (1.52, 2.62, -.298), .24, 'M_Cream', d=.012); louvre(g, 2.5, 1.7, 4.3, 2.7, -.29, 8, TD); ebox(g, 2.6, .6, 3.5, 1.45, -.29, C, .18, '捲門'); buttons(g, 3.75, 1.2, -.29, 3, .13); L = face(g, r, 'E'); louvre(g, .7, .5, 2.5, 1.5, -.29, 8, TD); panel(g, .7, 1.8, 2.5, 2.8, -.29, TD); pipe(g, [(3.2, .3, -.16), (3.2, 2.9, -.16)], .06, C, .7, -.29); pipe(g, [(3.6, .3, -.16), (3.6, 2.9, -.16)], .06, Y, .7, -.29)
    L = face(g, r, 'S'); panel(g, .5, .4, 3.5, 2.8, -.29, TD); return g
def toolbox():
    """鈍角工具箱 4 × 2 × 0.95，底部收腳凹位。原點在西北角。"""
    g = G(); w, d = 4., 2.; g.layers(rrect(w - .24, d - .24, .16, 5, w / 2, d / 2), [(0, 0), (.13, 0)], X, 'y'); P = rrect(w, d, .28, 6, w / 2, d / 2); g.layers(P, [(.12, .02), (.13, 0), (.165, 0), (.17, .03), (.785, .03), (.79, 0), (.8, 0), (.82, .012)], T, 'y'); g.layers(P, [(.815, .02), (.825, 0), (.9, 0), (.92, .015)], Y, 'y'); g.layers(rrect(w - .12, d - .12, .24, 6, w / 2, d / 2), [(.9, 0), (.94, 0), (.95, .012)], R, 'y')
    for sd in 'SN':
        face(g, (0, 0, w, d), sd)
        for i in range(3):
            for j, (y0, y1) in enumerate(((.18, .46), (.49, .63), (.66, .79))): x = .36 + i * 1.11; g.box((x, y0, -.028), (x + 1.06, y1, -.012), T, .005); g.box((x + .3, y1 - .065, -.014), (x + .76, y1 - .035, -.0), GR, .004)
    for sd in 'EW': face(g, (0, 0, w, d), sd); g.box((.45, .3, -.02), (1.55, .7, -.008), TD, .006); g.sweep([(.7, .5, -.012), (.72, .5, -.012 + .0), (.74, .56, -.0125), (1.26, .56, -.0125), (1.3, .5, -.012)], .011, GR, 8)
    home(g); return g
M1 = [st.put(press(), 'Wall_Press', 'Blocks')]; r2, r3_ = F['wall'][2:]
M2 = [st.put(machine(r2, [(cab_mod, .34, 4.9, 0), (lathe_mod, 4.9, 9.66)], [(cab_mod, .34, 9.66, 4)]), 'Wall_ToolWest', 'Blocks'), st.put(machine(r3_, [(lathe_mod, .34, 5.2), (cab_mod, 5.2, 8.66, 13)], [(cab_mod, .34, 2.6, 16), (cradle, 2.6, 5.6), (cab_mod, 5.6, 8.66, 18)]), 'Wall_ToolEast', 'Blocks'), st.put(gateroom(), 'Wall_DoorMachineRoom', 'Blocks')]
tb = st.put(toolbox(), 'Low_Toolbox_W', 'Blocks', (16, 0, 32)); st.inst('Low_Toolbox_E', tb, 'Blocks', (36, 0, 32)); M2.append(tb)
# ---------- 捲門：兩面門簾外緣相距 4 m，整組向上收 ----------
def shutter():
    """原點在 [26,5,4,14] 的中心地面。"""
    g = G(); hx, hz, H = 2., 7., 3.2; n = 26; p = (H - .3 - .16) / n; prof = [(0, .02), (.0, .3), (.035, .42), (.035, .88)]   # 門片斷面
    for s in (-1, 1):
        pts = [];
        for i in range(n): pts += [(s * (hx - .07 + a), .16 + (i + b) * p) for a, b in prof]
        pts.append((s * (hx - .07), .16 + n * p)); poly = pts + [(s * (hx - .12), .16 + n * p), (s * (hx - .12), .16)]
        P = [V((x, y, z)) for z in (-hz + .06, hz - .06) for x, y in poly]; k = len(poly); g.add(P, [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], 'M_DoorYellow')
        g.box((s * (hx - .13), .06, -hz + .02), (s * hx, .17, hz - .02), S, .012); g.box((s * (hx - .11), .0, -hz + .03), (s * (hx - .02), .065, hz - .03), R, .012)
        for z in np.linspace(-hz + .11, hz - .11, 5): g.box((s * (hx - .14), .1, z - .09), (s * hx, H - .12, z + .09), 'P_Door', .012); g.box((s * (hx - .012), .3, z - .1), (s * hx, 1.25, z - .085), X, 0) if False else None
        g.box((s * (hx - .16), H - .2, -hz + .02), (s * hx, H, hz - .02), 'P_Door', .015); [g.box((s * (hx - .02), .55, z - .3), (s * (hx - .001), .62, z + .3), GR, .004) for z in (-3.5, 3.5)]; g.text('當心捲門', (s * (hx - .0335), 1.75, 0), .5, 'M_Black', rot('Y', 90 * s), .003) if False else None
    for s in (-1, 1): g.box((-hx + .02, .04, s * hz), (hx - .02, H - .02, s * (hz - .07)), 'P_Door', .012)
    g.box((-hx + .05, H - .09, -hz + .03), (hx - .05, H - .03, hz - .03), 'P_Door', .01); [g.box((-hx + .1, H - .03, z - .06), (hx - .1, H - .002, z + .06), I, .006) for z in np.linspace(-6, 6, 7)]; [g.box((x - .09, H - .04, z - .12), (x + .09, H - .0, z + .12), S, .008) for x in (-1.6, 1.6) for z in (-5.5, 5.5)]; return g
sh = st.put(shutter(), 'Move_Shutter', 'Shutter', (28, 0, 12)); M2.append(sh)
def doorframe():
    """固定的門機與橋架：全部高於 5.2 m，從屋架吊下。"""
    g = G()
    for x in (25.72, 30.28): [g.box((x - .16, y, 3.9), (x + .16, y + .05, 20.1), 'M_Frame', .008) for y in (5.25, 5.75)]; g.box((x - .03, 5.28, 3.9), (x + .03, 5.77, 20.1), 'M_Frame', 0); [g.sweep([(x, 5.78, z), (x, 9.0, z)], .035, I, 8) for z in (4.4, 9.5, 14.5, 19.6)]; [g.box((x - .15, 5.3, z - .02), (x + .15, 5.75, z + .02), 'M_Frame', .004) for z in np.arange(5, 20, 1.5)]; g.box((x - .165 if x < 28 else x + .15, 5.25, 4.2), (x - .15 if x < 28 else x + .165, 5.42, 19.8), Y, .003)
    for z in (4.1, 19.9): g.box((25.6, 5.8, z - .12), (30.4, 6.05, z + .12), 'M_Frame', .012)
    for z in (6.5, 17.5): g.lathe((26.4, 8.72, z), (1, 0, 0), [(0, .05), (3.2, .05)], B, 14); [g.lathe((x - .08, 8.72, z), (1, 0, 0), [(0, .19), (.02, .19), (.025, .14), (.135, .14), (.14, .19), (.16, .19)], S, 24) for x in (26.4, 29.6)];
    g.box((27.4, 8.45, 9.6), (28.6, 8.95, 10.6), Y, .04); g.lathe((27.1, 8.7, 10.1), (-1, 0, 0), [(0, .18), (.04, .22), (.5, .22), (.55, .16)], C, 24); [g.sweep([(x, 8.95, 10.1), (x, 9.2, 10.1)], .03, I, 8) for x in (27.6, 28.4)]; g.sweep([(28, 8.72, 6.5), (28, 8.72, 17.5)], .035, B, 10); pipe(g, [(28.8, 9.0, 10.4), (28.8, 9.0, 2.4), (28.8, 3.22, 2.4)], .06, C, 1.6); return g
M2.append(st.put(doorframe(), 'Door_Machine_Bridge', 'Overhead'))
def cables():
    """吊索：原點在捲軸高度，收門時把節點的 Y 縮放調小即可。"""
    g = G(); [g.sweep([(x, 0, z), (x, -5.4, z)], .014, B, 6) for x in (-1.6, 1.6) for z in (-5.64, 5.36)]; return g
M2.append(st.put(cables(), 'Scale_Cables', 'Shutter', (28, 8.6, 12)))
# ---------- 屋頂、燈、天車、壓床上方管線 ----------
def roof():
    g = G(); g.box((-.9, 10.3, -.9), (56.9, 10.42, 42.9), 'M_Deck', 0); return g
st.put(roof(), 'Roof_Deck', 'Roof'); tr_ = st.put(truss(42.9, 1.0, 14, 'M_Frame', .08), 'Truss_0', 'Roof'); tr_.location = conv((.4, 9.2 - .2, 21)); tr_.rotation_euler = (0, 0, D(90)); M2.append(tr_); [st.inst(f'Truss_{i}', tr_, 'Roof', (7 * i if i < 8 else 55.6, 9.0, 21), 90) for i in range(1, 9)]
pu = st.put((lambda g: (g.box((0, 10.16, -.05), (57, 10.3, .05), 'M_Steel', 0, 'ew'), g)[1])(G()), 'Purlin_0', 'Roof', (-.5, 0, 0)); [st.inst(f'Purlin_{i}', pu, 'Roof', (-.5, 0, i * 2.33)) for i in range(1, 19)]
lc = st.put(lamp(2.8, 'M_TubeCool', 2.5), 'Lamp_0', 'Overhead', (3.5, 6.6, 6)); lw = st.put(lamp(2.8, 'M_TubeWarm', 2.5), 'Lamp_Warm_0', 'Overhead', (10.5, 6.6, 24.5)); st.inst('Lamp_Warm_1', lw, 'Overhead', (24.5, 6.6, 31)); M2 += [lc, lw]; n = 0
for z in (6, 14.5, 24.5, 31, 38):
    for x in (3.5, 10.5, 17.5, 24.5, 31.5, 38.5, 45.5, 52.5):
        if (x, z) in ((3.5, 6), (10.5, 24.5), (24.5, 31)) or (x in (24.5, 31.5) and z < 20): continue
        n += 1; st.inst(f'Lamp_{n}', lc, 'Overhead', (x, 6.6, z))
def overhead():
    g = G()
    for x, z in ((24.2, 21.2), (32.2, 25.6)): g.lathe((x, 3.2, z), (0, 1, 0), [(0, .42), (.25, .42), (.5, .26), (5.9, .26)], LG, 28); [g.ring((x, y, z), (0, 1, 0), .25, .31, .06, S, 28, .006) for y in (4.6, 6.2, 7.8)]
    g.box((25.6, 3.2, 21.0), (30.2, 3.75, 24.6), LG, .05); g.lathe((26.3, 4.15, 22.8), (1, 0, 0), [(0, .3), (.05, .38), (.1, .4), (1.4, .4), (1.45, .38), (1.52, .25)], C, 32); g.box((26.2, 3.74, 22.45), (27.9, 3.85, 23.15), I, .01); g.lathe((28.6, 3.75, 22.8), (0, 1, 0), [(0, .5), (.1, .55), (.5, .5), (.62, .3), (.7, .3)], LG, 32); g.text('No.2', (27.9, 3.36, 24.603), .3, 'M_Black', d=.004)
    for x0, z0 in ((12, 19.5), (44.5, 19.5)): g.box((x0 - 1.6, 5.6, z0 - .3), (x0 + 1.6, 6.1, z0 + .3), LG, .02); [g.lathe((x0 + s * 1.1, 3.2, z0), (0, 1, 0), [(0, .28), (.3, .16), (2.42, .16)], LG, 20) for s in (-1, 1)]; g.sweep([(x0, 6.1, z0), (x0, 9.1, z0)], .22, LG, 20)
    # 天車
    for z in (.55, 41.45): g.box((.0, 7.55, z - .12), (56, 7.9, z + .12), TD, .01)
    for x in (37.4, 38.6): g.box((x - .16, 7.95, .3), (x + .16, 8.65, 41.7), Y, .02)
    [g.box((37.0, 7.88, z - .3), (39.0, 8.2, z + .3), Y, .02) for z in (.6, 41.4)]; g.box((37.1, 8.65, 33.2), (38.9, 8.95, 35.0), I, .03); g.lathe((37.5, 9.0, 33.9), (1, 0, 0), [(0, .16), (.02, .22), (.9, .22), (.95, .16)], C, 20) if False else None; [g.sweep([(38 + s * .12, 8.7, 34.1), (38 + s * .12, 6.5, 34.1)], .012, B, 6) for s in (-1, 1)]; g.box((37.78, 6.1, 34.0), (38.22, 6.55, 34.2), Y, .03); a = np.linspace(D(100), D(-170), 14); g.sweep([(38, 6.12, 34.1), (38, 5.98, 34.1)] + [(38 + .13 * math.cos(q), 5.85 + .13 * math.sin(q), 34.1) for q in a], .03, I, 10); g.text('5 T', (37.232, 8.17, 21), .4, 'M_Black', rot('Y', -90), .004)
    return g
M2.append(st.put(overhead(), 'Machine_Tops_Crane', 'Overhead'))
# ---------- 東側檸黃貨梯（界外） ----------
def lift():
    g = G(); x0, x1, z0, z1, h = 56.5, 61.6, 32., 38., 4.2; g.box((56.5, -.2, z0), (x1, 0, z1), 'M_Plate', 0); g.box((x1 - .02, 0, z0 - .2), (x1 + .2, h + .3, z1 + .2), LEM, .01); g.box((x0 + .4, h, z0 - .2), (x1 - .02, h + .3, z1 + .2), LEM, .01)
    for z, s in ((z0, 1), (z1, -1)):
        g.box((x0 - .1, 0, z - .2), (x1 + .1, h, z - .0) if s > 0 else (x1 + .1, h, z + .2), 'M_PaintTeal', 0) if False else g.box((x0 + .4, -.1, min(z, z - s * .2)), (x1 - .02, h + .1, max(z, z - s * .2)), LEM, 0); [g.box((x0 + .3 + i * 1.02, .25, min(z, z + s * .05)), (x0 + 1.18 + i * 1.02, 3.8, max(z, z + s * .05)), LEM, .012) for i in range(5)]; g.sweep([(x0 + .4, 1.05, z + s * .12), (x1 - .2, 1.05, z + s * .12)], .03, GR, 10); [g.sweep([(x, 1.05, z + s * .12), (x, 1.05, z)], .02, GR, 8) for x in (57.2, 59, 60.9)]
        # 收攏在兩側的伸縮柵門
        for i in range(6): x = x0 + .0 + .05; zz = z + s * (.12 + i * .11); g.box((x - .02, .06, zz - .012), (x + .02, 3.7, zz + .012), GR, .004)
        [g.sweep([(x0 + .02 + .012 * (i % 2), y + .12 * (i % 2), z + s * (.12 + i * .11)), (x0 + .02 + .012 * (i % 2), y + .12 * (1 - i % 2), z + s * (.23 + i * .11))], .01, Y, 6) for i in range(5) for y in np.arange(.4, 3.5, .5)]
    [g.box((x1 - .07, .25, z0 + .2 + i * 1.44), (x1 - .02, 3.8, z0 + 1.5 + i * 1.44), LEM, .012) for i in range(4)]; g.box((58.2, h - .06, 34.2), (60.2, h - .0, 35.8), 'M_TubeWarm', .0); g.box((58.1, h - .05, 34.1), (60.3, h + .01, 35.9), C, .01); g.box((57.0, 1.1, z0 + .05), (57.35, 1.75, z0 + .14), C, .01); buttons(g, 57.1, 1.6, z0 + .14, 2, .15); g.text('檢 2 樓', (x1 - .072, 2.6, 35), .4, 'M_Black', rot('Y', -90), .004); return g
M2.append(st.put(lift(), 'Exit_FreightLift', 'Exterior'))
st.atlas('Press', M1, big=2); ov = [o for o in M2 if o.name in ('Move_Shutter', 'Scale_Cables', 'Door_Machine_Bridge', 'Lamp_0', 'Lamp_Warm_0', 'Machine_Tops_Crane', 'Exit_FreightLift')]; st.atlas('Machines', [o for o in M2 if o not in ov], big=2); st.atlas('Works', [o for o in atl if o not in (win, win2)] + ov)
NM = ['Wall_DoorMachineRoom', 'Wall_Press', 'Wall_ToolWest', 'Wall_ToolEast']; st.spec['blocks'] = [dict(node=n, rect=r, h=3.2) for n, r in zip(NM, F['wall'])] + [dict(node='Low_Toolbox_W', rect=F['low'][0], h=.95), dict(node='Low_Toolbox_E', rect=F['low'][1], h=.95), dict(node='Move_Shutter', rect=F['remove'][0], h=3.2)]
st.spec['pivots'] = [dict(node='Move_Shutter', at=[28, 0, 12])]; st.spec['moves'] = [dict(name='捲門收起 +5.3 m', node='Move_Shutter', set={'Move_Shutter': [0, 5.3, 0]}, scale={'Scale_Cables': [1, .02, 1]}, rects=[], clear=5.)]
st.life(['work', 'parts', 'tea', 'pipe', 'notice', 'rest', 'wash', 'store', 'ride', 'plants'], 5, 15, keep=[(28, 0)]); st.export('works.glb', [st.root]); st.finish()
