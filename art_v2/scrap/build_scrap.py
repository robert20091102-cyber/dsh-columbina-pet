"""04 外環廢料場。python build_scrap.py → scrap.glb、scrap.blend。場地座標：x 東、y 上、z 南，原點在西北角地面。
Move_Load 交付時停在北位、兩片護板伸出；移到 Dock_South 前先把 Slide_Guard_N 沿 +z、Slide_Guard_S 沿 -z 各收 0.5 m。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; from parts import *; import meshkit
F = {"id": "scrap", "name": "外環廢料場", "size": [62, 50], "p": [10, 43], "out": [52, 43], "obj": [[10, 9], [51, 12]], "e": [[21, 36], [43, 8], [51, 20]], "wall": [[5, 22, 12, 6], [44, 24, 12, 6], [24, 22, 14, 4]], "low": [[19, 12, 4, 3], [41, 37, 5, 2]], "remove": [[26, 5, 10, 13]], "add": [[26, 32, 10, 12]]}
st = Stage(__file__, 'scrap', F, ('Floor', 'Walls', 'Blocks', 'Load', 'Crane', 'Exterior')); D = math.radians
OR, T, TD, C, Y, S, B, I, X, GR, R, PC, RU = 'P_Orange', 'P_Teal', 'P_TealDark', 'P_Cream', 'P_Yellow', 'P_Steel', 'P_Bright', 'P_Iron', 'P_Black', 'P_Grip', 'P_Rubber', 'P_Concrete', 'P_Rusty'
procs({OR: ('#cf6326', .36, dict(edge=.55, wear='#e2a37c', primer='#a6562c', grime=.22, streak=.12)), RU: ('#75665a', .7, dict(metal=.3, edge=.9, wear='#a7a39b', primer='#7c5a44', grime=.5, streak=.4, rust=.35)), 'P_Car': ('#b0aea6', .6, dict(edge=1.2, wear='#8b8780', primer='#7d5b45', grime=.6, streak=.35, rust=.5)), 'P_Fresh': ('#e0dccb', .36, dict(edge=.4, wear='#f0ede2', grime=.15, streak=.08))}); st.flats(M_Tarp=('#6b7a78', .8, 0), M_Void=('#0f1314', .95, 0)); pbr('M_Lens', color='#c9ccc6', rough=.25); pbr('M_Tank', color='#9aa7a5', rough=.4, metal=.6); pbr('M_Roofs', color='#6c5a50', rough=.9)
# ---------- 可拼貼表面 ----------
def ground(x, y, n, n2):
    a = np.abs(n - .5); cr = (1 - step(.002, .0055, a)) * step(.5, .6, n2 * .4 + n * .6); g_ = step(.6, .68, n2) * step(.5, .62, n); return [(cr * .8, '#3b3833', -cr * .003, .1), (g_ * .4, '#857f73', g_ * .003, .1)]
def slabs(x, y, n, n2):
    j = lambda p: 1 - step(.008, .02, np.minimum(p % 4, 4 - p % 4)); q = np.maximum(j(x), j(y)); return ground(x, y, n, n2) + [(q * .8, '#35322d', -q * .005, .1)]
def scale(x, y, n, n2):
    u, v = (x * 10) % 1, (y * 10) % 1; k = ((x * 10).astype(int) + (y * 10).astype(int)) % 2; a = np.where(k, np.abs(u - .5) * 3.2 + np.abs(v - .5) * 1.1, np.abs(u - .5) * 1.1 + np.abs(v - .5) * 3.2); q = 1 - step(.42, .5, a); j = lambda p, s: 1 - step(.006, .012, np.minimum(p % s, s - p % s)); e = np.maximum(j(x, 2.), j(y, 2.)); return [(q * .45, '#b9bbb5', q * .002, -.1), (e * .9, '#1d1f1f', -e * .004, .2)]
def track(x, y, n, n2):
    p = (y % .3) / .3; u = np.abs(x - .4); lug = (np.abs(p - .5 - (u - .15) * .5) < .2) & (u < .3); q = lug * step(.25, .5, n + .25); return ground(x, y, n, n2) + [(q * .5, '#4c463d', -q * .004, .1)]
def hazard(x, y, n, n2): q = (((x + y) / .5) % 1 < .5) * (1 - step(.6, .68, n * .5 + n2 * .5)); return [(q * .9, '#26292a', q * .0004, 0)]
gk = dict(var=.09, rough=.85, bump=.003, stain='#847a6b'); st.surf('M_Floor', '#8d887d', tile=8., seed=11, pattern=slabs, size=PX, **gk); st.surf('M_Track', '#8d887d', tile=2.4, seed=12, pattern=track, **gk); st.surf('M_Scale', '#6f7574', .1, 2., 13, .42, .0006, '#6b5544', metal=.7, pattern=scale); st.surf('M_Hazard', '#c0913d', .1, 2., 14, .6, .0006, '#8a7a5a', pattern=hazard); st.uvs['M_Track'] = (.8, 2.4)
st.surf('M_Concrete', '#92918a', .12, 3., 23, .85, .002, '#6b675c', streaks=.35); st.surf('M_Frame', '#4c5a5d', .08, 2., 24, .5, .0004, '#6a5140', chip='#8a8a83', streaks=.3); st.surf('M_Steel', '#7d7a72', .1, 2., 26, .55, .0005, '#6e5140', metal=.4)
def sheet_(x, y, n, n2): u = (x / .2) % 1; q = np.clip(1.6 - np.abs(u - .5) * 5, 0, 1); return [((1 - q) * .25, '#4b4c47', q * .02, 0)]
st.surf('M_Fence', '#8b9390', .12, 4., 27, .65, .0006, '#7a553e', streaks=.6, pattern=sheet_); st.surf('M_Facade', '#a9a598', .08, 6., 28, .85, .001, '#77736a', streaks=.35, pattern=facade); st.surf('M_Room', '#a7b0a6', .1, 4., 29, .8, .001, '#7f7a6c', streaks=.3); st.surf('M_Room2', '#c2a57c', .1, 4., 30, .8, .001, '#8a7a62', streaks=.3); st.surf('M_Room3', '#8fa3a8', .1, 4., 32, .8, .001, '#6f746c', streaks=.3); st.surf('M_Orange', '#cc6227', .05, 2.5, 33, .4, .0003, '#a85629'); st.surf('M_Ground', '#827c70', .16, 8., 34, .95, .004, '#6a6252')
# ---------- 地面 ----------
nz = fbm(256, 256, 7, 5, 31); N2 = lambda x, z: nz[np.clip(np.asarray(z) / 50 * 255, 0, 255).astype(int), np.clip(np.asarray(x) / 62 * 255, 0, 255).astype(int)]; near = lambda x, z, r: np.hypot(np.maximum(np.maximum(r[0] - x, x - r[0] - r[2]), 0), np.maximum(np.maximum(r[1] - z, z - r[1] - r[3]), 0))
def tint(x, z):
    k = .93 + .3 * (N2(x, z) - .5)
    for r in F['wall'] + F['low']: k = k - .16 * np.clip(1 - near(x, z, r) / 1.8, 0, 1)
    return k - .07 * np.exp(-((z - 30.) / 1.6) ** 2)
big = fbm(PX, PX, 13, 6, 41)
def rough(X, Z, r0): return np.clip(r0 - .38 * step(.6, .7, big), .22, .98)
TR = [(6.6, 7.4, 2., 17.6), (8.9, 9.7, 2., 17.6), (12.4, 13.2, 7., 19.6), (14.7, 15.5, 7., 19.6)]; SC = (46.5, 8, 55.5, 16); DK = [(25.4, 4.4, 36.6, 18.6), (25.4, 31.4, 36.6, 44.6)]
def cell(x, z):
    for a, b, c, d in TR:
        if a < x < b and c < z < d: return 'M_Track'
    a, b, c, d = SC
    if a < x < c and b < z < d: return 'M_Scale' if a + .25 < x < c - .25 and b + .25 < z < d - .25 else 'M_Hazard'
    for a, b, c, d in DK:
        if a < x < c and b < z < d and not (a + .3 < x < c - .3 and b + .3 < z < d - .3): return 'M_Hazard'
xs = {v for t in TR for v in t[:2]} | {46.5, 46.75, 55.25, 55.5} | {v for q in DK for v in (q[0], round(q[0] + .3, 3), round(q[2] - .3, 3), q[2])}; zs = {v for t in TR for v in t[2:]} | {8, 8.25, 15.75, 16} | {v for q in DK for v in (q[1], round(q[1] + .3, 3), round(q[3] - .3, 3), q[3])}
st.floor(tint, rough, xs, zs, cell); st.kerb(gaps=[('E', 39, 47)])
# ---------- 壓扁車殼 ----------
def wheelrim(g, at, ax, r=.27):
    g.lathe(at, ax, [(-.06, r * 1.04), (.0, r * 1.06), (.012, r), (-.02, r * .9), (-.045, r * .55), (-.02, r * .3), (-.018, .02)], S, 12, (False, True)); u = V(ax).normalized(); e = u.cross(V((0, 1, 0))).normalized()
    for i in range(5): a = i * 1.2566; d = V((0, 1, 0)) * math.cos(a) + e * math.sin(a); g.lathe(tuple(V(at) + d * r * .68 - u * .034), tuple(u), [(0, r * .15), (.002, r * .14)], X, 6, (False, True))
def car(seed):
    """一台壓扁的車殼：長 4.3（x）、寬 1.75（z）、厚約 0.62，原點在底面中心。"""
    g = G(); r = np.random.default_rng(seed); n = 19; X_ = np.linspace(-2.13, 2.13, n); van = seed == 3
    def top(x): c = np.interp(x, [-2.13, -1.95, -1.1, -.62, .7, 1.35, 2.0, 2.13], [.3, .4, .43, .6, .61, .47, .42, .3]); return (c if not van else np.interp(x, [-2.13, -1.8, -1.5, 2., 2.13], [.3, .42, .6, .6, .42])) + .018 * math.sin(x * 7 + seed)
    P = []; m = 12; cr = r.normal(size=(n, m)) * .022
    for i, x in enumerate(X_):
        h = top(x); w = .86 - .05 * (abs(x) / 2.13) ** 4; dent = .07 * math.exp(-((x - (.4 if seed % 2 else -.9)) / .3) ** 2); wh = max(0, 1 - ((abs(x) - 1.32) / .36) ** 2) ** .5 if abs(abs(x) - 1.32) < .36 else 0
        q = [(-w * .93, .04 + wh * .3), (-w - .0, .14 + wh * .24), (-w + dent, .27 + wh * .14), (-w * .97, .33 + wh * .1), (-w * .8, h * .97), (-w * .3, h - dent * .6), (w * .3, h), (w * .8, h * .97), (w * .97, .33 + wh * .1), (w, .27 + wh * .14), (w, .14 + wh * .24), (w * .93, .04 + wh * .3)]; P.append([(x + cr[i][k] * .5, max(.02, y + cr[i][k] * (.6 if wh == 0 else .2)), z + cr[i][(k + 3) % m] * .5) for k, (z, y) in enumerate(q)])
    g.loft(P, 'P_Car')
    for s in (-1, 1):
        for x in (-1.32, 1.32): g.lathe((x, .22, s * .6), (0, 0, s), [(0, .3), (.12, .3), (.121, .001)], X, 12, (True, False)); (seed + int(x > 0) + (s > 0)) % 3 != 1 and wheelrim(g, (x, .23, s * .8), (0, .12 * s, s), .23) or g.lathe((x, .22, s * .715), (0, 0, s), [(0, .15), (.05, .15), (.06, .13), (.062, .06), (.12, .055), (.125, .001)], I, 16, (False, False))
        # 車門：弧形上緣、門縫、把手；壓扁的窗縫
        for a, b in (((-.58, .3), (.34, 1.02)) if not van else ((-1.0, -.1), (0., 1.0))):
            ar = [(a, .11), (b, .11), (b + .02, .28)] + [(b + (a - b) * t, .3 + .1 * math.sin(math.pi * (t * .8 + .1))) for t in np.linspace(.02, .98, 4)] + [(a - .02, .28)]; z = s * .853; g.extrude([(x, y) for x, y in ar], *sorted((z, z + s * .022)), 'P_Car', 'z', .006); g.box((b - .2, .285, z + s * .015), (b - .07, .31, z + s * .038), X, .005)
        g.extrude([(-.75, .43), (.78, .43), (.6, .5), (-.55, .51)] if not van else [(-1.5, .43), (1.6, .43), (1.6, .5), (-1.4, .5)], *sorted((s * .7, s * .79)), X, 'z')
    for x, s in ((-2.12, -1), (2.12, 1)): g.sweep([(x + s * .02, .2, -.74), (x + s * .05, .22 + .03 * r.normal(), -.2), (x + s * .04, .19, .3), (x + s * .01, .22, .74)], .055, (X, RU)[s > 0], 8); [g.box((min(x, x + s * .035), .29, z - .15), (max(x, x + s * .035), .37, z + .15), 'P_Fresh', .012) for z in (-.58, .58)]
    return g
def slab_(seed):
    """壓縮邊料：填縫用的皺鐵皮塊 1.5 × 0.6 × 1.6。"""
    g = G(); r = np.random.default_rng(seed + 20)
    for i in range(7):
        y = .03 + i * .085; a = .75 - r.random() * .08; b = .8 - r.random() * .08; n = 9; top = [(-a + 2 * a * j / (n - 1), y + r.random() * .05) for j in range(n)]; g.extrude(top + [(x, yy + .05) for x, yy in reversed(top)], -b, b, ('P_Car', RU, 'P_Car', I)[(i + seed) % 4], 'z')
    [g.sweep([(-.7 + r.random() * .3, .1 + r.random() * .4, -.8), (r.random() * .5, .1 + r.random() * .4, -.79), (.5 + r.random() * .2, .1 + r.random() * .4, -.8)], .025, RU, 6) for _ in range(3)]; return g
CARS = [st.put(car(i), f'_car{i}', None, angle=30) for i in range(4)]; SLB = [st.put(slab_(i), f'_slab{i}', None, angle=30) for i in range(2)]
# ---------- 打包機備料盤、吊運框、吊車、棚架等會進圖集的件 ----------
def bale_base(r):
    """壓塊的托架與綑帶：四角立柱、底座與鋼帶撐滿指定外形。"""
    g = G(); x, z, w, d = r; g.box((x, 0, z), (x + w, .16, z + d), 'M_Concrete', .03); [g.box((a, .14, b), (a + .16, 3.2, b + .16), RU, .01) for a in (x, x + w - .16) for b in (z, z + d - .16)]; g.box((x + .3, .16, z + .3), (x + w - .3, 2.88, z + d - .3), 'M_Void', 0, 'b'); g.box((x + .2, 2.86, z + .98), (x + w - .2, 3.13, z + d - .98), 'M_Fence', .02)   # 壓頂鐵板
    for y in (1.18, 2.2, 3.12): [g.box(a, b_, RU, .008) for a, b_ in (((x + .16, y, z), (x + w - .16, y + .08, z + .05)), ((x + .16, y, z + d - .05), (x + w - .16, y + .08, z + d)), ((x, y, z + .16), (x + .05, y + .08, z + d - .16)), ((x + w - .05, y, z + .16), (x + w, y + .08, z + d - .16)))]
    n = max(2, round(w / 3.6)); [g.box((q - .06, 3.12, z + .02), (q + .06, 3.2, z + d - .02), RU, .008) or [g.box((q - .06, .14, b), (q + .06, 3.16, b + .035), RU, .006) for b in (z + .004, z + d - .039)] for q in np.linspace(x, x + w, n + 1)[1:-1]]
    g.box((x + .3, .55, z + d - .03), (x + 1.2, .95, z + d - .006), 'P_Fresh', .003); g.text(f'廢車 {int(x):02d}', (x + .75, .69, z + d - .0062), .2, 'M_Black', d=.004); return g
def tray(w, d, seed):
    """打包機備料盤：斜襯鋼盆，盆內是壓實邊料，最高 0.95。"""
    g = G(); r = np.random.default_rng(seed); g.box((.1, 0, .1), (w - .1, .16, d - .1), I, .01); t = .12
    for a, b in (((0, .12, 0), (w, .95, t)), ((0, .12, d - t), (w, .95, d)), ((0, .12, t), (t, .95, d - t)), ((w - t, .12, t), (w, .95, d - t))): g.box(a, b, Y if a[2] else Y, .015)
    n = round(w / 1.); [g.box((q - .05, .16, z0), (q + .05, .9, z1), I, .006) for q in np.linspace(.5, w - .5, n) for z0, z1 in ((-.0, .02), (d - .02, d))] if False else None; g.box((t, .3, t), (w - t, .52, d - t), RU, .02)
    for i in range(int(w * d * 5)):
        p = V((t + .25 + r.random() * (w - 2 * t - .5), .55 + r.random() * .16, t + .2 + r.random() * (d - 2 * t - .4))); a = r.random() * 3.14; k = i % 4; g.T = tr(*p) @ rot('Y', math.degrees(a)) @ rot('Z', r.normal() * 9)
        if k == 0: g.box((-.22, -.09, -.16), (.22, .09, .16), ('P_Car', RU)[i % 8 > 3], .03)
        elif k == 1: g.sweep([(-.2, 0, 0), (.2, .02, 0)], .05, S, 10)
        elif k == 2: g.extrude([(-.24, -.02), (.0, .06), (.22, -.01), (.22, .015), (0, .09), (-.24, .01)], -.13, .13, 'P_Car', 'z')
        else: g.ring((0, -.04, 0), (0, 1, 0), .1, .17, .09, X, 18, .02)
    home(g); [g.box((q, .5, z0), (q + .5, .8, z1), 'P_Fresh', .002) for q in (.4,) for z0, z1 in ((-.0, .004), (d - .004, d))] if False else None; return g
def loadframe():
    """10 × 12 × 3.2 封閉吊運框，原點在中心地面；護板收入時南北各到 ±6.0。"""
    g = G(); hx, hz, H = 5., 5.94, 3.2; O = 'M_Orange'
    [g.box(a, b, OR, .03) for a, b in (((-hx, 0, -hz), (-hx + .5, .24, hz)), ((hx - .5, 0, -hz), (hx, .24, hz)), ((-hx + .5, 0, -hz), (hx - .5, .24, -hz + .6)), ((-hx + .5, 0, hz - .6), (hx - .5, .24, hz)))]; g.box((-4.45, .02, -5.3), (4.45, 2.3, 5.3), 'M_Void', 0, 'b'); [g.box(a, b, OR, .025) for a, b in (((-hx, 2.96, -hz), (-hx + .4, H, hz)), ((hx - .4, 2.96, -hz), (hx, H, hz)), ((-hx + .4, 2.96, -hz), (hx - .4, H, -hz + .55)), ((-hx + .4, 2.96, hz - .55), (hx - .4, H, hz)), ((-.14, 2.97, -hz + .55), (.14, H - .01, hz - .55)), ((-hx + .4, 2.97, -.14), (-.14, H - .01, .14)), ((.14, 2.97, -.14), (hx - .4, H - .01, .14)))]; g.box((-.08, .22, -5.4), (.08, 2.98, 5.4), O, 0, 'tb'); g.box((-4.7, .22, -.08), (4.7, 2.98, .08), O, 0, 'tb'); [g.box((s * (hx - .36), .22, t * (hz - .36)), (s * hx, 2.98, t * hz), OR, .025) for s in (-1, 1) for t in (-1, 1)]
    for s in (-1, 1):   # 東西長邊：斜撐框與波紋封板，板後看得到貨箱上緣
        g.box((s * (hx - .3), .22, -hz + .3), (s * (hx - .24), 2.02, hz - .3), O, 0, 'b')
        for i in range(48): z = -hz + .45 + i * (2 * hz - .9) / 48; g.box((s * (hx - .25), .3, z), (s * (hx - .18), 1.98, z + .13), OR, .01)
        g.box((s * (hx - .3), 1.98, -hz + .3), (s * (hx - .1), 2.1, hz - .3), OR, .012)
        for z in (-2.97, 0, 2.97): g.box((s * (hx - .3), .22, z - .13), (s * (hx - .01), 2.98, z + .13), OR, .02)
        for z in (-1, 1): a, b = z * .14, z * 2.84; g.extrude([(a, .24), (a + z * .22, .24), (b, 2.78), (b, 2.96), (b - z * .22, 2.96), (a, .42)], *sorted((s * (hx - .17), s * (hx - .06))), OR, 'x', .01); a, b = z * 5.58, z * 3.1; g.extrude([(a, .24), (a - z * .22, .24), (b, 2.78), (b, 2.96), (b + z * .22, 2.96), (a, .42)], *sorted((s * (hx - .17), s * (hx - .06))), OR, 'x', .01)
        g.box((min(s * (hx - .02), s * hx), 1.25, -.95), (max(s * (hx - .02), s * hx), 1.95, .95), 'P_Fresh', .004) if False else None; g.box((min(s * (hx - .1), s * (hx - .005)), 1.2, -1.1), (max(s * (hx - .1), s * (hx - .005)), 2.0, 1.1), 'P_Fresh', .008); g.text('外環 04　限重 24 T', (s * (hx - .0045), 1.5, 0), .26, 'M_Black', rot('Y', 90 * s), .002)
    for t in (-1, 1):   # 南北端：護板滑槽
        g.box((-hx + .3, .22, t * (hz - .5)), (hx - .3, 2.98, t * (hz - .44)), O, 0, 'tb'); [g.box((-hx + .34, y, t * (hz - .46)), (hx - .34, y + .1, t * hz), OR, .012) for y in (.24, 2.86)]
        [g.box((x - .12, .3, t * (hz - .45)), (x + .12, 2.9, t * (hz - .3)), OR, .012) for x in (-2.4, 0, 2.4)]
    for x in (-2.38, 2.38):   # 四只扁貨箱：側面上緣與頂面露在框外
        for z in (-2.75, 2.75):
            m = T if x * z > 0 else C; g.box((x - 2.2, 1.85, z - 2.6), (x + 2.2, 2.86, z + 2.6), m, .03); [g.box((x - 2.24, 2.12, z + q - .09), (x + 2.24, 2.92, z + q + .09), m, .015) for q in (-2.45, -1.2, 0, 1.2, 2.45)]; [g.box((x + q - .07, 2.85, z - 2.56), (x + q + .07, 2.92, z + 2.56), m, .015) for q in (-1.4, 1.4)]
            for q in (-1.75, 1.75): g.box((x - 2.262, 2.1, z + q - .06), (x + 2.262, 2.94, z + q + .06), 'P_Fresh', .004); g.box((x - .16, 2.935, z + q - .09), (x + .16, 2.985, z + q + .09), S, .008)
            g.box((x - .7, 2.915, z - .5), (x + .7, 2.925, z + .5), 'P_Fresh', .002); g.text('補給', (x, 2.9262, z + .14), .5, 'M_Black', rot('X', -90), .002); [g.ring((x + a * 1.95, 2.92, z + b * 2.3), (0, 1, 0), .05, .09, .03, S, 14, .006) for a in (-1, 1) for b in (-1, 1)]
    [g.box((x - .09, .0, t * hz - (.1 if t > 0 else .006)), (x + .09, .23, t * hz + (.006 if t > 0 else .1)), X, .004) for x in (-3, 3) for t in (-1, 1)]; return g
def guard(t):
    """伸縮護板：原點在收納時的外緣中央地面。t=-1 北、+1 南。伸出方向＝離開中心。"""
    g = G(); g.box((-4.64, .36, -t * .36), (4.64, 2.84, -t * .02), 'M_Orange', 0); [g.box((-4.68, y, -t * .5), (4.68, y + .16, 0), OR, .015) for y in (.36, 2.68)]; [g.box((x - .1, .5, -t * .06), (x + .1, 2.7, -t * .007), OR, .01) for x in (-4.56, -1.55, 1.55, 4.56)]; q = -t * .021
    for i in range(3): x = -3.05 + i * 3.05; g.extrude([(x - 1.2, .95), (x + 1.2, .95), (x + 1.2, 1.35), (x - 1.2, 1.35)], *sorted((q, q + t * .012)), Y, 'z'); [g.extrude([(x - 1.1 + k * .5, .95), (x - .85 + k * .5, .95), (x - .6 + k * .5, 1.35), (x - .85 + k * .5, 1.35)], *sorted((q + t * .011, q + t * .015)), X, 'z') for k in range(4)]
    g.text('護板 伸出 0.5 m', (0, 1.9, q + t * .008), .28, 'M_Cream', rot('Y', 0 if t > 0 else 180), .003); [g.box((x - .05, .42, -t * 1.0), (x + .05, .5, -t * .45), S, .005) for x in (-3.6, 3.6)]; return g
def gantry():
    """門式吊車：支腿全在場外 x=-2.6、64.6，主梁底 10.4 m。原點在北位中心線地面。"""
    g = G()
    for x in (-2.6, 64.6):
        s = 1 if x > 0 else -1
        for z in (-3.6, 3.6): g.loft([[(x + a * w, y, z * k + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, k in ((.75, .34, 1.), (10.4, .28, .45))], OR); g.box((x - .42, .28, z - 1.0), (x + .42, .82, z + 1.0), OR, .03); [g.lathe((x - .16, .24, z + q), (1, 0, 0), [(0, .24), (.06, .29), (.26, .29), (.32, .24)], S, 24) for q in (-.6, .6)]; g.box((x - .44, .3, z + (.98 if z > 0 else -1.06)), (x + .44, .75, z + (1.06 if z > 0 else -.98)), Y, .01)
        g.box((x - .3, .9, -3.5), (x + .3, 1.35, 3.5), OR, .02); [g.sweep([(x, 4.4, a * 2.7), (x, 9.9, -a * 1.75)], .08, OR, 10) for a in (-1, 1)]; g.box((x - .24, 5.9, -2.4), (x + .24, 6.2, 2.4), OR, .02)
    for z in (-1.7, 1.7):
        g.box((-7, 10.4, z - .36), (69, 10.52, z + .36), 'M_Orange', .015); g.box((-7, 11.85, z - .36), (69, 11.97, z + .36), 'M_Orange', .015); g.box((-7, 10.5, z - .26), (69, 11.88, z + .26), 'M_Orange', 0); [g.box((x - .03, 10.5, z - .34), (x + .03, 11.87, z + .34), OR, 0) for x in np.arange(-6, 69, 3.1)]; g.box((-7, 11.96, z - .06), (69, 12.05, z + .06), S, 0); g.sweep([(-7, 13.0, z * 1.3), (69, 13.0, z * 1.3)], .025, Y, 6)
        [g.sweep([(x, 11.9, z * 1.3), (x, 13., z * 1.3)], .02, Y, 5, False) for x in np.arange(-6.8, 69, 3.1)]; g.box((-7, 11.88, min(z, z * 1.32)), (69, 11.93, max(z, z * 1.32)), 'M_Frame', 0)
    [g.box((x - .3, 10.35, -2.1), (x + .3, 11.99, 2.1), OR, .02) for x in (-6.8, -2.6, 64.6, 68.8)]; g.text('外環 24 T', (32.75, 10.95, 1.963), .62, 'M_Cream', d=.01); g.text('外環 24 T', (32.75, 10.95, -1.963), .62, 'M_Cream', rot('Y', 180), .01)
    g.box((60.2, 7.6, 2.1), (62.6, 10.2, 4.2), OR, .06); g.box((60.4, 8.6, 4.17), (62.4, 9.9, 4.22), 'M_Void', .01); g.box((60.17, 8.6, 2.3), (60.22, 9.9, 4.0), 'M_Void', .01); [g.box((x, 10.15, 2.4), (x + .12, 10.6, 3.9), I, .01) for x in (60.5, 62.2)]; return g
def trolley():
    """吊車小車與吊鉤，原點在主梁軌頂；鉤底停在 8.3 m。"""
    g = G(); g.box((-1.6, .05, -2.1), (1.6, .4, 2.1), 'P_Fresh', .03); [g.lathe((x - .0, .2, z), (0, 0, 1), [(0, .2), (.12, .2)], S, 20) for x in (-1.2, 1.2) for z in (-1.76, 1.64)]; g.lathe((-.9, .95, 0), (1, 0, 0), [(0, .5), (.05, .56), (.12, .42), (1.68, .42), (1.75, .56), (1.8, .5)], OR, 32); g.box((-1.4, .4, -.5), (-.95, 1.4, .5), 'P_Fresh', .03); g.box((.95, .4, -.7), (1.5, 1.2, .7), 'P_Fresh', .03); g.lathe((1.2, .85, .7), (0, 0, 1), [(0, .3), (.05, .34), (.8, .34), (.86, .25)], T, 24)
    [g.sweep([(x, .9, z), (x, -2.7, z)], .02, S, 6) for x in (-.35, .35) for z in (-.4, .4)]; g.box((-.55, -3.15, -.5), (.55, -2.65, .5), Y, .05); [g.box((-.5 + i * .28, -3.12, s * .5 - .004), (-.36 + i * .28, -2.68, s * .5 + .004), X, 0) for i in range(4) for s in (-1, 1)]; a = np.linspace(D(100), D(-175), 15); g.sweep([(0, -3.14, 0), (0, -3.3, 0)] + [(.24 * math.cos(q), -3.48 + .24 * math.sin(q), 0) for q in a], [.07] * 12 + [.065, .06, .05, .04, .02], S, 12); return g
def yard():
    """界外圍牆、出口與機具：波紋圍籬、出口閘框、打包機本體、壓塊堆。"""
    g = G()
    for z, s in ((-.5, -1), (50.5, 1)): g.box((-1, -.3, min(z, z + s * .3)), (63, .7, max(z, z + s * .3)), 'M_Concrete', .02); [g.box((x - .07, .6, z + s * .05 - .07), (x + .07, 3.5, z + s * .05 + .07), 'M_Frame', .008) for x in np.arange(-.4, 63, 3.12)]; [g.box((-.6, y, z + s * .02 - .04), (62.6, y + .08, z + s * .02 + .04), 'M_Frame', 0) for y in (1.2, 3.1)]
    for x, s in ((-.5, -1), (62.5, 1)):
        for a, b in (((-.5, 50.5),) if s < 0 else ((-.5, 39), (47, 50.5))): g.box((min(x, x + s * .3), -.3, a), (max(x, x + s * .3), .7, b), 'M_Concrete', .02); [g.box((x + s * .05 - .07, .6, z - .07), (x + s * .05 + .07, 3.5, z + .07), 'M_Frame', .008) for z in np.linspace(a + .1, b - .55, max(2, round((b - a) / 3.1)))]; [g.box((x + s * .02 - .04, y, a), (x + s * .02 + .04, y + .08, b), 'M_Frame', 0) for y in (1.2, 3.1)]
    for z in (38.75, 47.25): g.box((62.4, 0, z - .22), (62.95, 5.0, z + .22), T, .02); g.box((62.38, .3, z - .23), (62.97, 1.3, z + .23), Y, .01)
    g.box((62.4, 4.9, 38.5), (62.95, 5.5, 47.5), T, .02); g.T = tr(62.39, 0, 0) @ rot('Y', -90); g.text('出口　過磅後放行', (43, 5.06, .003), .34, 'M_Cream', d=.006); home(g)
    g.lathe((8, -.0, -5.2), (0, 1, 0), [(0, .1), (.01, .1)], I, 8) if False else None
    # 打包機（北側圍籬外）
    g.box((14, -.2, -7.2), (25.5, 3.9, -2.4), T, .05); g.box((13.2, 3.9, -7.0), (18.5, 6.8, -2.6), T, .06); g.box((18.5, 3.9, -6.6), (25.0, 4.6, -3.0), I, .03); [g.lathe((18.4, 5.4 + a, -4.8 + b), (1, 0, 0), [(0, .3), (3.2, .3), (3.21, .2), (5.6, .2)], (Y, B)[0], 24) for a, b in ((0, -1.), (0, 1.))]; [g.box((14.3 + i * 2.2, .5, -2.42), (16.1 + i * 2.2, 3.4, -2.34), TD, .02) for i in range(5)]; g.text('打包機', (21.5, 4.75 - .55, -2.98), .01, 'M_Black') if False else None
    return g
B_ = [st.put(bale_base(r), n, 'Blocks') for n, r in zip(('Bale_W', 'Bale_E', 'Bale_C'), F['wall'])]; L1, L2 = st.put(tray(4, 3, 1), 'Low_FeedTray_N', 'Blocks', (19, 0, 12)), st.put(tray(5, 2, 2), 'Low_FeedTray_S', 'Blocks', (41, 0, 37)); CZ = 11.5
ml = st.put(loadframe(), 'Move_Load', 'Load', (31, 0, CZ)); gn, gs = st.put(guard(-1), 'Slide_Guard_N', ml, (0, 0, -6.5)), st.put(guard(1), 'Slide_Guard_S', ml, (0, 0, 6.5)); [st.empty(n, 'Load', (31, 0, z)) for n, z in (('Dock_North', CZ), ('Dock_South', 38))]
GA = st.put(gantry(), 'Move_Gantry', 'Crane', (0, 0, 25)); TRL = st.put(trolley(), 'Slide_Trolley', GA, (12, 12.05, 0)); YD = st.put(yard(), 'Yard_Steel', 'Walls')
def fence():
    g = G()
    for z, s, ry in ((-.52, 1, 0), (50.52, -1, 180)): c = corrugated(63.2, 2.9, .2, .045, 'M_Fence', 'M_Fence'); M = tr(31, .66, z) @ rot('Y', ry); g.f += [tuple(i + len(g.v) for i in f) for f in c.f]; g.v += [M @ p for p in c.v]; g.m += c.m
    for x, a, b, ry in ((-.52, -.5, 50.5, 90), (62.52, -.5, 38.7, -90), (62.52, 47.3, 50.5, -90)): c = corrugated(b - a, 2.9, .2, .045, 'M_Fence', 'M_Fence'); M = tr(x, .66, (a + b) / 2) @ rot('Y', ry); g.f += [tuple(i + len(g.v) for i in f) for f in c.f]; g.v += [M @ p for p in c.v]; g.m += c.m
    return g
st.put(fence(), 'Yard_Fence', 'Walls', angle=20)
# ---------- 遠景：被剖開的舊城樓層 ----------
def city():
    g = G(); g.quad([(-70, -.1, 120), (135, -.1, 120), (135, -.1, -80), (-70, -.1, -80)], 'M_Ground'); r = np.random.default_rng(5); g.box((62.5, -.3, 39), (74, .0, 47), 'M_Concrete', 0, 'b')
    def cut(x, z, w, d, fl, bays, face_, seed):
        """剖面朝場內的樓：樓板、隔牆、房間色塊與殘件。face_：S 或 E/W。"""
        q = np.random.default_rng(seed); T0 = tr(x, 0, z) @ rot('Y', dict(S=0, E=90, W=-90)[face_]); g.T = T0; h = 3.1; bw = w / bays; prof = [fl - int(q.integers(0, 3)) for _ in range(bays)]; prof[bays // 2] = fl
        for f in range(fl + 1):
            i = 0
            while i < bays:
                if prof[i] < f: i += 1; continue
                j = i
                while j < bays and prof[j] >= f: j += 1
                e = q.random() * .7; g.box((-w / 2 + i * bw - .1, f * h - .28, -d), (-w / 2 + j * bw + .1, f * h, .15 + e), 'M_Concrete', .02); [g.sweep([(-w / 2 + (i + u) * bw, f * h - .14, .1 + e), (-w / 2 + (i + u) * bw + q.normal() * .15, f * h - .2 - q.random() * .3, .5 + e + q.random() * .5)], .025, 'M_Steel', 5) for u in np.arange(.15, j - i, .4)]; i = j
        for b in range(bays):
            for f in range(prof[b]):
                m = ('M_Room', 'M_Room2', 'M_Room3')[int(q.integers(0, 3))]; x0 = -w / 2 + b * bw; g.box((x0, f * h, -d + .1), (x0 + bw, f * h + h - .28, -d + .3), m, 0, 'tb'); g.box((x0 - .08, f * h, -d + .2), (x0 + .08, f * h + h - .28, -q.random() * d * .35), m, 0, 'tb')
                if q.random() < .7: u = x0 + bw * (.25 + q.random() * .3); g.box((u, f * h, -d + .29), (u + .9, f * h + 2.0, -d + .36), ('M_Wood', T, 'M_Void')[int(q.integers(0, 3))], .01)
                if q.random() < .5: u = x0 + bw * (.55 + q.random() * .15); g.box((u, f * h, -d * .7), (u + 1.3, f * h + .75, -d * .7 + .6), ('M_Wood', C)[int(q.integers(0, 2))], .02)
                if q.random() < .4: g.box((x0 + bw * .6, f * h + 1.0, -d + .29), (x0 + bw * .6 + 1.2, f * h + 2.1, -d + .34), 'M_Lens', .01)
        g.box((w / 2 - .1, 0, -d), (w / 2 + .125, prof[-1] * h, -.3), 'M_Facade', 0, 'b'); g.box((-w / 2 - .12, 0, -d - .1), (w / 2 + .12, min(prof) * h, -d + .1), 'M_Facade', 0, 'b'); [g.sweep([(-w / 2 + b * bw + .4, prof[b] * h, -d * .5), (-w / 2 + b * bw + .4 + q.normal() * .2, prof[b] * h + 1.2, -d * .5)], .03, 'M_Steel', 5) for b in range(bays)]; home(g)
    cut(8, -15, 26, 9, 5, 6, 'S', 1); cut(40, -19, 30, 10, 7, 7, 'S', 2); cut(66, -14, 18, 9, 4, 4, 'S', 3); cut(-17, 14, 26, 9, 5, 6, 'E', 4); cut(80, 18, 28, 9, 6, 6, 'W', 5)
    [block_house(g, x, z, w_, d_, h_, 'M_Facade', 'M_Roofs', k) for x, z, w_, d_, h_, k in ((-28, -42, 16, 12, 24, 2), (18, -48, 18, 12, 31, 2), (56, -46, 14, 12, 27, 0), (84, -36, 16, 14, 21, 2), (-46, 4, 14, 16, 22, 2), (-40, 34, 14, 14, 15, 0), (98, 4, 14, 14, 26, 2), (92, 40, 14, 14, 16, 0), (10, 74, 18, 12, 14, 2), (44, 76, 18, 12, 19, 0))]
    return g
CT = st.put(city(), 'Cut_City', 'Exterior')
st.atlas('Load', [ml, gn, gs]); st.atlas('Blocks', B_ + [L1, L2]); st.atlas('Yard', [YD, CT]); st.atlas('Crane', [GA, TRL]); st.atlas('Cars', CARS + SLB, vcol=True)
# ---------- 三大捆：車殼排滿外形，每台一種褪色車漆 ----------
PAL = [tuple(lin(h) / lin('#b4b3ac')) for h in ('#8d908b', '#a29e91', '#69777d', '#988b72', '#777c78', '#5c6b72', '#a09c93', '#86715b')]
def tinted(o, c, name): q = st.inst(name, o.data.copy(), None); q.data.name = name; vcolor(q, lambda p: np.tile(np.array(c, np.float32), (len(p), 1))); return q
CV = [[tinted(o, PAL[(i * 3 + j * 2 + j // 2) % 8], f'Car_{"ABCD"[i]}{j + 1}') for j in range(3)] for i, o in enumerate(CARS)]; SV = [tinted(o, PAL[(3, 6)[i]], f'Slab_{"AB"[i]}') for i, o in enumerate(SLB)]
def bale(name, r, bands):
    """車殼共用 12 種網格，逐台擺放；父節點是綑帶與托架。"""
    x, z, w, d = r; rg = np.random.default_rng(int(x)); LV = [.16, .77, 1.38, 1.99, 2.56]; HH = [.98, .98, .98, .92, .9]; no = iter(range(99)); last = [0]
    def add(q, px, y, pz, a, sc): st.inst(f'{name}_{next(no):02d}', q, bands, (px, y, pz), a, sc)
    for l, y in enumerate(LV):
        n = round((w - .2) / (4.1 if l % 2 else 3.6)); L = (w - .16) / n
        for sd in (0, 1):
            for i in range(n): k = int(rg.integers(0, 11)); last[0] = (last[0] + 1 + k) % 12; add(CV[last[0] % 4][last[0] // 4], x + .08 + (i + .5) * L, y, z + (.93 if not sd else d - .93), 180 * int(rg.integers(0, 2)), (L * .995 / 4.4, HH[l], 1.76 / 1.79))
        rest = d - 2 * 1.86
        if rest > .3:
            for sd in (0, 1): m = max(1, round(rest / 1.7)); [add(SV[int(rg.integers(0, 2))], x + (.82 if not sd else w - .82), y, z + 1.86 + (i + .5) * rest / m, 90 * (1 if sd else -1), (rest / m / 1.5, .98, .92)) for i in range(m)]
[bale(n, r, b) for n, r, b in zip(('Bale_W', 'Bale_E', 'Bale_C'), F['wall'], B_)]; st.drop(*CARS, *SLB, *[o for q in CV for o in q], *SV)
st.spec['blocks'] = [dict(node=n, rect=r, h=3.2) for n, r in zip(('Bale_W', 'Bale_E', 'Bale_C'), F['wall'])] + [dict(node='Low_FeedTray_N', rect=F['low'][0], h=.95), dict(node='Low_FeedTray_S', rect=F['low'][1], h=.95), dict(node='Move_Load', rect=F['remove'][0], h=3.2)]
st.spec['pivots'] = [dict(node='Move_Load', at=[31, 0, 11.5]), dict(node='Dock_North', at=[31, 0, 11.5]), dict(node='Dock_South', at=[31, 0, 38]), dict(node='Slide_Guard_N'), dict(node='Slide_Guard_S'), dict(node='Move_Gantry'), dict(node='Slide_Trolley')]
st.spec['moves'] = [dict(name='南位（護板收入）', node='Move_Load', set={'Move_Load': [0, 0, 26.5], 'Slide_Guard_N': [0, 0, .5], 'Slide_Guard_S': [0, 0, -.5]}, rects=F['add'], clear=3.2, expect=F['add'][0])]
st.life(['parts', 'work', 'pipe', 'rest', 'tea', 'ride', 'store', 'notice', 'plants', 'wash'], 8, 15, keep=[(10, 50)]); st.export('scrap.glb', [st.root]); st.finish()
