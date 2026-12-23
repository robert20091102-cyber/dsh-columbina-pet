"""03 七巷舊溫室。python build_farm.py → farm.glb（含 Variant_Green）、farm_Variant_Dry.glb、farm.blend。
場地座標：x 東、y 上、z 南，原點在西北角地面。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; from parts import *; import meshkit
F = {"id": "farm", "name": "七巷舊溫室", "size": [46, 54], "p": [23, 47], "out": [39, 48], "obj": [[8, 9], [38, 9], [23, 27]], "e": [[7, 29], [39, 30], [23, 6]], "wall": [[12, 6, 4, 15], [30, 6, 4, 15], [12, 32, 4, 14], [30, 32, 4, 14]], "low": [[4, 19, 5, 2], [37, 19, 5, 2], [18, 13, 10, 2], [20, 37, 6, 2]]}
st = Stage(__file__, 'farm', F, ('Floor', 'Walls', 'Blocks', 'Pipes', 'Roof', 'Overhead', 'Exterior', 'Variant_Green')); D = math.radians; rnd = np.random.default_rng(7)
RED, BLUE, T, TD, C, Y, S, B, I, X, GR, R, PC = 'P_Red', 'P_Sky', 'P_Teal', 'P_TealDark', 'P_Cream', 'P_Yellow', 'P_Steel', 'P_Bright', 'P_Iron', 'P_Black', 'P_Grip', 'P_Rubber', 'P_Concrete'
procs({RED: ('#a2402f', .42, dict(edge=.8, wear='#c3a79a', primer='#7c4a3c', grime=.4, streak=.3)), BLUE: ('#7fb0c4', .42, dict(edge=.8, wear='#c9d4d6', primer='#8d9b9c', grime=.4, streak=.3)), 'P_Tray': ('#dfe0d4', .5, dict(edge=.3, wear='#f0efe6', primer='#c9c8b8', grime=.6, streak=.2))}); st.flats(M_Soil=('#3d3227', .95, 0)); pbr('M_Glass', color='#dfe8df', rough=.22, alpha=.2, double=True); pbr('M_Net', color='#2f4a3a', rough=.9, alpha=.62, double=True); pbr('M_Grow', color='#fff4da', rough=.4, emit=('#ffe9b8', 3.)); pbr('M_Water', color='#24423a', rough=.05); pbr('M_Algae', color='#4f6b2f', rough=.75); pbr('M_Leaf', color='#ffffff', rough=.55, double=True, vcol=True); pbr('M_LeafDry', color='#ffffff', rough=.85, double=True, vcol=True); pbr('M_Tank', color='#9aa7a5', rough=.4, metal=.6)
for n, c in (('M_TreeA', '#54703f'), ('M_TreeB', '#6e8347'), ('M_Roofs', '#7d4c3b')): pbr(n, color=c, rough=.9)
# ---------- 可拼貼表面 ----------
def slab(x, y, n, n2):
    j = lambda p, w: 1 - step(w, w * 2.4, np.minimum(p % 1.5, 1.5 - p % 1.5)); q = np.maximum(j(x, .006), j(y + .75 * ((x // 1.5).astype(int) % 2), .006)); ms = step(.54, .7, n) * (.35 + .65 * step(.0, .5, 1 - np.minimum(np.minimum(x % 1.5, 1.5 - x % 1.5), .3) / .3)); return [(q * .8, '#3a3d33', -q * .004, .2), (ms * .32, '#5d6a40', ms * .0006, .15)]
def groove(k):
    def f(x, y, n, n2):
        u = np.minimum(x % 1.2, 1.2) ; q = np.zeros_like(x)
        for c in ((.6,) if k == 1 else (.42, .78)): q = np.maximum(q, 1 - step(.035, .05, np.abs(u - c)))
        v = y % 2.4; a = (np.abs(u - .6) < .3) & (np.abs(v - 1.2 + np.abs(u - .6) * 1.1) < .055); q = np.maximum(q * ~((np.abs(v - 1.05) < .42) & (np.abs(u - .6) < .36)), a); return slab(x, y, n, n2)[:1] + [(q * .55, '#454a42', -q * .008, .12)]
    return f
fl = dict(var=.09, rough=.72, bump=.0018, stain='#7c7a67'); st.surf('M_Floor', '#8f8d7d', tile=6., seed=11, pattern=slab, size=PX, **fl); st.surf('M_Groove1', '#97958a', tile=2.4, seed=12, pattern=groove(1), **fl); st.surf('M_Groove2', '#97958a', tile=2.4, seed=13, pattern=groove(2), **fl); st.uvs['M_Groove1'] = st.uvs['M_Groove2'] = (1.2, 2.4)
st.surf('M_Concrete', '#8b8c80', .12, 3., 23, .85, .002, '#5f6450', streaks=.3); st.surf('M_Frame', '#dfddd0', .06, 2., 24, .5, .0004, '#9a947c', chip='#7d8783', streaks=.25); st.surf('M_Core', '#5d6f6c', .08, 2.5, 25, .6, .0004, '#48524c'); st.surf('M_Facade', '#a8a594', .08, 6., 26, .85, .001, '#77786c', streaks=.3, pattern=facade); st.surf('M_Facade2', '#8a9696', .08, 6., 27, .85, .001, '#667070', streaks=.3, pattern=facade); st.surf('M_Ground', '#6c6f5a', .16, 8., 28, .95, .004, '#4e5a3a')
def poly(x, y, n, n2): r = np.abs(((x / .06) % 1) - .5) * 2; j = 1 - step(.004, .008, np.minimum(x % 1.2, 1.2 - x % 1.2)); g_ = (1 - step(0, .9, y % 3.2)) * step(.35, .75, n) * .5; return [((r > .86) * .35, '#a9b7a8', r * .0006, 0), (j * .6, '#7f897c', 0, 0), (g_, '#71805a', 0, .2)]
st.surf('M_Frost', '#dbe3d6', .04, 2.4, 29, .38, .0002, pattern=poly); st.uvs['M_Frost'] = (2.4, 2.4)
# ---------- 地面 ----------
nz = fbm(256, 256, 7, 5, 31); N2 = lambda x, z: nz[np.clip(np.asarray(z) / 54 * 255, 0, 255).astype(int), np.clip(np.asarray(x) / 46 * 255, 0, 255).astype(int)]; near = lambda x, z, r: np.hypot(np.maximum(np.maximum(r[0] - x, x - r[0] - r[2]), 0), np.maximum(np.maximum(r[1] - z, z - r[1] - r[3]), 0))
def tint(x, z):
    k = .92 + .34 * (N2(x, z) - .5)
    for r in F['low']: k = k - .26 * np.clip(1 - near(x, z, r) / 2.2, 0, 1)
    return k + .05 * np.exp(-((x - 23.) / 2.5) ** 2)
big = fbm(PX, PX, 12, 6, 41)
def rough(X, Z, r0):
    w = step(.55, .68, big)
    for r in F['low']: w = np.maximum(w, np.clip(1.25 - near(X, Z, r) / 1.5, 0, 1) * step(.35, .6, big))
    return np.clip(r0 - .42 * w, .16, .95)
gx = {9.6: 'M_Groove1', 35.2: 'M_Groove2'}
def lane(x, z): return next((m for a, m in gx.items() if a < x < a + 1.2 and 2.4 < z < 50.4), None)
st.floor(tint, rough, [v for a in gx for v in (a, a + 1.2)], [2.4, 50.4], lane); st.kerb(gaps=[('E', 45, 51)])
# ---------- 苗架：背面霧面板、正面四層培養盤 ----------
BL = 2.88; TY = [.36, 1.02, 1.68, 2.34]
def bay():
    """一格苗架：x 0–2.88，正面 z=0，背面 z=-4。"""
    g = G(); g.box((0, .18, -3.9), (BL, 3.1, -1.22), 'M_Core', 0, 'tb'); g.box((0, .2, -3.985), (BL, 3.08, -3.9), 'M_Frost', 0, 'ew'); [g.box((x - .035, .18, -4.), (x + .035, 3.1, -3.96), 'M_Frame', .006) for x in (.035, BL / 2, BL - .035)]; [g.box((0, y, -4.), (BL, y + .07, -3.965), 'M_Frame', 0, 'ew') for y in (.2, 1.6, 3.0)]
    for x in (0, BL - .07): g.box((x, .18, -.16), (x + .07, 3.1, -.07), 'M_Frame', .008); g.box((x, .18, -1.22), (x + .07, 3.1, -1.1), 'M_Frame', 0, 'tb'); [g.box((x + .015, y - .07, -1.12), (x + .055, y - .02, -.1), 'M_Frame', 0) for y in TY]
    g.box((0, 2.86, -1.22), (BL, 3.1, -.12), T, .01); g.box((.08, 2.845, -.75), (BL - .08, 2.862, -.6), 'M_Grow', .0)
    for k, y in enumerate(TY):
        [g.box((0, y - .045, z), (BL, y - .005, z + .05), 'M_Frame', .006) for z in (-1.15, -.2)]
        if k: g.box((.12, y - .075, -.72), (BL - .12, y - .05, -.6), C, .004); g.box((.14, y - .082, -.7), (BL - .14, y - .074, -.62), 'M_Grow', 0)
        for i in range(4):
            x0 = .085 + i * .68; x1 = x0 + .665; o = rrect(.665, 1.0, .04, 1, (x0 + x1) / 2, -.62); g.layers(o, [(y, .025), (y + .085, .004), (y + .095, -.004), (y + .105, 0), (y + .1, .016), (y + .066, .024)], ['P_Tray'] * 5 + ['M_Soil'], 'y')
            [g.box((x0 + a, y + .012, -.128), (x0 + a + .07, y + .115, -.112), (Y if (i + k) % 3 == 0 else T), .004) or g.box((x0 + a + .01, y + .1, -.135), (x0 + a + .06, y + .118, -.105), (Y if (i + k) % 3 == 0 else T), .003) for a in (.1, .5)]   # 托盤卡扣
        g.sweep([(.0, y + .33, -1.02), (BL, y + .33, -1.02)], .012, X, 6, False); [g.sweep([(x, y + .33, -1.02), (x + .01, y + .3, -.92), (x + .01, y + .11, -.86)], .005, X, 5) for x in np.arange(.25, BL, .34)]
    g.sweep([(BL - .16, .3, -1.05), (BL - .16, 2.85, -1.05)], .018, X, 8, False); return g
def end(kind=0, tag='A1'):
    """端板 4 × 3.2，厚 0.3；kind 1 紅單閥、2 藍雙閥。"""
    g = G(); g.box((.012, .18, -.295), (3.988, 3.1, -.26), 'M_Core', 0, 'tb'); [g.box((x, .18, -.3), (x + .16, 3.1, -.0), T, .015) for x in (0, 3.84)]; g.box((.16, 2.62, -.3), (3.84, 3.1, -.02), T, .012); g.text('七巷 ' + tag, (2, 2.76, -.018), .26, 'M_Cream', d=.004)
    if not kind: g.box((.16, .2, -.27), (3.84, 2.63, -.1), 'M_Frost', 0, 'tb'); [g.box((x - .03, .2, -.12), (x + .03, 2.63, -.06), 'M_Frame', .006) for x in (1.38, 2.62)]; g.box((.16, 1.35, -.12), (3.84, 1.42, -.065), 'M_Frame', .006); ebox(g, 2.8, 1.55, 3.4, 2.3, -.145, C, .08); return g
    m = (None, RED, BLUE)[kind]; [g.box((a, .2, -.27), (b, 2.63, -.1), 'M_Frost', 0, 'tb') for a, b in ((.16, 1.1), (2.9, 3.84))]; [g.box((x, .2, -.27), (x + .07, 2.63, -.04), 'M_Frame', .008) for x in (1.06, 2.87)]; g.box((1.1, .2, -.27), (2.9, .5, -.04), T, .012)
    for x in ((2.,) if kind == 1 else (1.62, 2.38)):
        g.sweep([(x, .45, -.17), (x, 3.09, -.17)], .055, m, 14, False); [g.ring((x, y, -.17), (0, 1, 0), .05, .092, .035, m, 18, .005) for y in (1.02, 1.06, 1.6, 1.64)]; g.lathe((x, 1.09, -.17), (0, 1, 0), [(0, .06), (.12, .088), (.38, .088), (.5, .06)], m, 18); g.lathe((x, 1.34, -.12), (0, 0, 1), [(0, .045), (.05, .04), (.052, .014), (.088, .014)], S, 14); g.ring((x, 1.34, -.045), (0, 0, 1), .13, .158, .026, m, 28, .008); [g.box((x - (.14 if a else .012), 1.34 - (.012 if a else .14), -.04), (x + (.14 if a else .012), 1.34 + (.012 if a else .14), -.026), m, .003) for a in (0, 1)]; [g.ring((x, y, -.17), (0, 1, 0), .054, .07, .05, I, 14, .004) for y in (.75, 2.2)]
    gauge(g, 1.26 if kind == 1 else 2., 2.1, -.2, .1, 20); return g
bay_ = st.put(bay(), 'Bay', None); ends = {k: st.put(end(*a), 'End_' + k, None) for k, a in dict(A1=(0, 'A1'), A2=(1, 'A2'), B1=(0, 'B1'), B2=(2, 'B2')).items()}; RACK = []
def rack(n, r, sd, near_end, vk, tag):
    x, z, w, d = r; p = st.empty(n, 'Blocks'); g = G(); g.box((x, 0, z), (x + w, .2, z + d), PC, .02); g.box((x, 3.08, z), (x + w, 3.2, z + d), T, .02); g.box((x + .02, .198, z + .02), (x + w - .02, .215, z + .28), Y, 0) if False else None; b = st.put(g, n + '_Frame', p); s = (d - .6) / 5 / BL
    for i in range(5):
        L = ((x + w, 0, z + d - .3 - i * BL * s), 90) if sd == 'E' else ((x, 0, z + .3 + i * BL * s), -90); st.inst(f'{n}_Bay{i}', bay_, p, *L, (s, 1, 1)); PL.append((L, s))
    st.inst(n + '_EndN', ends[vk if near_end == 'N' else tag], p, (x + w, 0, z), 180); st.inst(n + '_EndS', ends[vk if near_end == 'S' else tag], p, (x, 0, z + d), 0); RACK.append(b)
PL = []; w = F['wall']; rack('Rack_NW', w[0], 'E', 'S', 'A2', 'A1'); rack('Rack_NE', w[1], 'W', 'S', 'B2', 'B1'); rack('Rack_SW', w[2], 'E', 'N', 'A2', 'A1'); rack('Rack_SE', w[3], 'W', 'N', 'B2', 'B1')
# ---------- 枝葉：同一格的兩組替換件 ----------
def foliage(dry):
    g = G(); r = np.random.default_rng(3 + dry); m = 'M_LeafDry' if dry else 'M_Leaf'
    for k, y in enumerate(TY):
        for i in range(4):
            x0 = .085 + i * .68; c = (i * 2 + k * 3) % 5
            if dry:   # 枯葉：矮、塌、稀，尖端垂回土面；露出苗盤
                for a, b in (((.18, -.42), (.47, -.78)), ((.33, -.5),), ((.45, -.4), (.2, -.85)), ((.2, -.55),), ((.5, -.62), (.24, -.36)))[c]:
                    p = V((x0 + a, y + .066, b)); g.sweep([p, p + V((.01, .05, 0))], .006, m, 4, False); [leaf(g, p + V((.01, .05, 0)), q * 1.57 + r.random() * .8, .115 + r.random() * .035, .06, D(24 + r.normal() * 8), .85, m, .45) for q in range(4)]
                if c in (0, 2, 3):   # 垂過盤緣的軟葉
                    x = x0 + .33 + r.normal() * .03; [leaf(g, (x + e, y + .112, -.13), 1.57 + e * 6, L, .062, D(14), 1.35, m, .4) for e, L in ((-.045, .105), (.035, .13))]
            else:   # 綠苗：每盤二到三簇，高、中、低錯開，簇間留空
                for a, b, h in (((.17, -.62, 2), (.42, -.45, 0), (.53, -.84, 1)), ((.22, -.5, 1), (.5, -.66, 2)), ((.16, -.46, 0), (.35, -.72, 2), (.55, -.42, 0)), ((.3, -.55, 1), (.54, -.72, 0)), ((.18, -.7, 1), (.46, -.52, 2)))[c]:
                    p = (x0 + a, y + .066, b); n, L, w_, up, dr = ((7, .22, .125, 32, .3), (8, .33, .13, 56, .28), (9, .46, .13, 72, .2))[h]; [leaf(g, p, q / n * math.tau + r.random() * .5, L * (.86 + r.random() * .28), w_, D(up + r.normal() * 7), dr, m, .24) for q in range(n)]
                if c == 1:   # 少數垂到盤外的枝條
                    x = x0 + .33; q = [(x, y + .1, -.22), (x + .02, y + .13, -.14), (x + .03, y + .02, -.09), (x + .01, y - .14, -.088)]; g.sweep(q, .005, m, 5); [leaf(g, u, az, .075, .05, D(10), .7, m) for j, u in enumerate(q[1:]) for az in (.3 + j, 2.6 + j * .7)]
    o = st.put(g, 'Foliage_Dry' if dry else 'Foliage_Green', None, angle=60); hh = lambda p: (np.sin(p[:, 0] * 37) * np.sin(p[:, 2] * 41) + 1) / 2
    def c(p): t = np.clip(((p[:, 1] - .43) % .66) / (.09 if dry else .24), 0, 1)[:, None]; h = hh(p)[:, None]; a, b, e = [lin(q) for q in (('#6d5a34', '#a98f55', '#8a7340') if dry else ('#44683a', '#8ba562', '#6c9060'))]; return (a + (b - a) * t) * (1 - h * .4) + e * h * .4
    return vcolor(o, c)
fg, fd = foliage(0), foliage(1); DR = place('Variant_Dry', None, st.col)
for i, (L, s) in enumerate(PL): st.inst(f'Green_{i:02d}', fg, 'Variant_Green', *L, (s, 1, 1)); st.inst(f'Dry_{i:02d}', fd, DR, *L, (s, 1, 1))
st.drop(bay_, fg, fd, *ends.values())
# ---------- 齊腰水培槽 ----------
def trough(L, seed):
    g = G(); W = 2.; r = np.random.default_rng(seed); g.box((0.12, 0, .12), (L - .12, .12, W - .12), X, 0); t = .14
    for a, b in (((.03, .1, .03), (L - .03, .885, t)), ((.03, .1, W - t), (L - .03, .885, W - .03)), ((.03, .1, t), (t, .885, W - t)), ((L - t, .1, t), (L - .03, .885, W - t))): g.box(a, b, PC, .014)
    n = max(2, round(L / 1.6)); [g.box((x - .06, .1, z0), (x + .06, .88, z1), T, .008) for x in np.linspace(.06, L - .06, n + 1) for z0, z1 in ((0., .06), (W - .06, W))]; [g.box((0, .88, z0), (L, .95, z1), 'P_Tray', .012) for z0, z1 in ((0, t), (W - t, W))]; [g.box((x0, .88, t), (x1, .95, W - t), 'P_Tray', .012) for x0, x1 in ((0, t), (L - t, L))]
    g.box((t - .002, .1, t - .002), (L - t + .002, .79, W - t + .002), 'M_Water', 0, 'ewnsb')   # 水面
    for a, b in (((t - .004, .79, t), (t + .004, .85, W - t)), ((L - t - .004, .79, t), (L - t + .004, .85, W - t)), ((t, .79, t - .004), (L - t, .85, t + .004)), ((t, .79, W - t - .004), (L - t, .85, W - t + .004))): g.box(a, b, 'M_Algae', 0)
    N = int((L - .6) / 1.2); sp = (L - .6) / N
    for i in range(N):   # 浮板與菜苗，隔一格留水面
        if i % 3 == 1: continue
        x = .3 + i * sp + (sp - 1.05) / 2; g.box((x, .76, .32), (x + 1.05, .815, W - .32), 'P_Tray', .012)
        for a in range(4):
            for b in range(5):
                p = (x + .15 + a * .25, .815, .46 + b * .27); g.lathe(p, (0, 1, 0), [(0, .038), (.006, .034)], X, 6, (False, True))
                for q in range(6): leaf(g, p, q * 1.05 + r.random(), .14 + r.random() * .03, .09, D(46), .32, 'M_Leaf', .2)
    g.box((L - t - .06, .66, W / 2 - .16), (L - t + .02, .95 - .004, W / 2 + .16), S, .006); g.lathe((L - .02, .3, W / 2 - .5), (-1, 0, 0), [(0, .05), (.02, .05), (.03, .03)], S, 14)   # 溢流口
    [g.box((x, .3, z0), (x + .5, .55, z1), 'M_Cream' if z0 > 1 else 'M_Cream', .003) for x in (.45,) for z0, z1 in ((.015, .034), (W - .034, W - .015))]; return g
def leafcol(o): o.data['tint_only'] = 'M_Leaf'; return vcolor(o, lambda p: np.where((p[:, 1] > .812)[:, None], lin('#58804a') + (lin('#94ab6c') - lin('#58804a')) * np.clip((p[:, 1:2] - .82) / .11, 0, 1), 1.))
T5 = leafcol(st.put(trough(5, 1), 'Low_Trough_W', 'Blocks', (4, 0, 19))); st.inst('Low_Trough_E', T5, 'Blocks', (37, 0, 19)); T10 = leafcol(st.put(trough(10, 2), 'Low_Trough_C', 'Blocks', (18, 0, 13))); T6 = leafcol(st.put(trough(6, 3), 'Low_Trough_S', 'Blocks', (20, 0, 37)))
# ---------- 紅單管、藍雙管與 C 上方分流總成 ----------
def pipes(side):
    """side -1 西紅單管、+1 東藍雙管；貼在苗架正面上緣與背面，從架頂升到 5.4 m 接分流總成。"""
    g = G(); m = RED if side < 0 else BLUE; X_ = lambda v: v if side < 0 else 46 - v; r = .06; ofs = ((0,) if side < 0 else (-.085, .085))
    for o in ofs:
        y = 2.95 + o * (.75 if len(ofs) > 1 else 0) ; xf = X_(15.93)
        for a, b in ((45.6, 32.25), (6.4, 20.75)):   # 正面沿架頂
            pipe(g, [(xf, y, a), (xf, y, b + (.4 if a > b else -.4)) if False else (xf, y, b)], .045, m, 2.6)
        for z, dz in ((32.17, -1), (20.83, 1)): x = X_(14. + 0) + o * 4.47; q = 5.45 + 0 * o; pipe(g, [(x, 3.15, z), (x, q, z), (x, q, 27 + (-dz) * -.0 + (.45 + (o if len(ofs) > 1 else 0)) * (1 if z > 27 else -1)), (X_(21.35), q, 27 + (.45 + (o if len(ofs) > 1 else 0)) * (1 if z > 27 else -1))], r, m, 2.4)
        xb = X_(12.045); [g.sweep([(xb, 2.5 + o, a), (xb, 2.5 + o, b)], .035, m, 10) for a, b in ((6.4, 20.6), (32.4, 45.6))]; [g.box((min(xb, xb + (.05 if side < 0 else -.05)) , 2.46 + o, z - .03), (max(xb, xb + (.05 if side < 0 else -.05)), 2.54 + o, z + .03), I, .004) for z in (8, 12, 16, 19.5, 34, 38, 42, 45)]
    return g
def manifold():
    """分流總成：吊在 C 上方，最低 5.05 m。原點在 (23, 5.45, 27)。"""
    g = G(); g.lathe((-1.7, 0, 0), (1, 0, 0), [(0, .1), (.06, .24), (.14, .3), (3.26, .3), (3.34, .24), (3.4, .1)], C, 40); [g.ring((x, 0, 0), (1, 0, 0), .295, .34, .06, TD, 40, .008) for x in (-1.45, -.03, 1.39)]
    for s, m, of in ((-1, RED, (0,)), (1, BLUE, (-.085, .085))):
        for z in (-1, 1):
            for o in of: zz = z * (.45 + o); g.sweep([(s * 1.66, 0, zz), (s * 1.2 + o, 0, zz), (s * 1.2 + o, 0, z * .25)], .06, m, 14); 
            g.ring((s * 1.62, 0, z * .45), (s, 0, 0), .05, .19 if len(of) > 1 else .11, .05, m, 24, .006); g.lathe((s * 1.42, .02, z * .45), (0, 1, 0), [(0, .11), (.12, .11), (.13, .05), (.22, .04), (.222, .014), (.3, .014)], m, 20); g.ring((s * 1.42, .3, z * .45), (0, 1, 0), .1, .125, .022, m, 24, .006); [g.box((s * 1.42 - (.11 if a else .01), .303, z * .45 - (.01 if a else .11)), (s * 1.42 + (.11 if a else .01), .318, z * .45 + (.01 if a else .11)), m, .002) for a in (0, 1)]
    g.T = rot('X', 62); [gauge(g, x, 0, .29, .13, a) for x, a in ((-.45, 40), (.45, -15))]; home(g); [g.lathe((x, -.29, 0), (0, -1, 0), [(0, .05), (.06, .05), (.07, .03), (.1, .03)], B, 14) for x in (-.8, 0, .8)]; g.box((-.32, -.13, .27), (.32, .13, .305), 'M_Cream', .004); g.text('分流', (0, -.075, .3055), .17, 'M_Black', d=.002)
    for x in (-1.0, 1.0): [g.sweep([(x, .1, z * .28), (x, 3.9, z * .28)], .016, S, 6) for z in (-1, 1)]; g.box((x - .05, .3, -.36), (x + .05, .36, .36), TD, .006); g.box((x - .05, -.36, -.36), (x + .05, -.31, .36), TD, .006); [g.sweep([(x, -.34, z * .33), (x, .34, z * .33)], .014, S, 6) for z in (-1, 1)]
    return g
PR, PB, MF = st.put(pipes(-1), 'Pipe_Red_Single', 'Pipes'), st.put(pipes(1), 'Pipe_Blue_Double', 'Pipes'), st.put(manifold(), 'Manifold_C', 'Pipes', (23, 5.45, 27))
# ---------- 溫室外殼 ----------
EV, RG = 6., 10.6; W, Dp = 46, 54; ax = lambda t: (23 - 23.5 * math.cos(t), EV + (RG - EV) * math.sin(t)); NA = 16; AR = [ax(math.pi * i / NA) for i in range(NA + 1)]; ZB = [-.5 + 55 * i / 11 for i in range(12)]
def rib(gate=False):
    """拱架；gate=True 的那一榀正好在東側出口中間，東柱改成立在門楣上。"""
    g = G(); o = [(x, y, 0) for x, y in AR]; n = [(23 + (x - 23) * .965, EV - .45 + (y - EV) * .965, 0) for x, y in AR]; g.sweep(o, .06, 'M_Frame', 8, False); g.sweep(n, .04, 'M_Frame', 6, False); [g.sweep([o[i], n[min(i + (1 if i % 2 else 0), NA)]] if False else [o[i], n[i + 1 if i % 2 == 0 and i < NA else i - 1]], .022, 'M_Frame', 5, False) for i in range(1, NA)]
    for x in (-.5, 46.5): s = 1 if x < 0 else -1; g.box((x + s * .002, 4.5 if gate and s < 0 else -.1, -.07), (x + s * .16, EV + .05, .07), 'M_Frame', .01)
    return g
rb = st.put(rib(), 'Rib_0', 'Roof', (0, 0, ZB[0])); [st.inst(f'Rib_{i}', rb, 'Roof', (0, 0, z)) for i, z in enumerate(ZB) if i and i != 10]; st.put(rib(True), 'Rib_10', 'Roof', (0, 0, ZB[10]))
def shell():
    g = G(); P = {(3, 4): 'M_PatchA', (9, 8): 'M_PatchB', (5, 11): 'M_PatchA', (8, 2): 'M_PatchB', (2, 6): 'M_PatchB'}
    for i in range(NA):
        (x0, y0), (x1, y1) = AR[i], AR[i + 1]
        for j in range(11): z0, z1 = ZB[j], ZB[j + 1]; m = P.get((j, i), 'M_Glass'); g.quad([(x0, y0 + .07, z1), (x1, y1 + .07, z1), (x1, y1 + .07, z0), (x0, y0 + .07, z0)], m, m != 'M_Glass')
    for i in range(1, NA): x, y = AR[i]; g.box((x - .03, y - .0, -.5), (x + .03, y + .06, 54.5), 'M_Frame', 0)
    for x, s in ((-.5, 1), (46.5, -1)):
        [g.box((x - .04 * s, .9, a), (x + .1 * s, .98, b), 'M_Frame', 0) for a, b in (((-.5, 54.5),) if s > 0 else ((-.5, 44.8), (51.2, 54.5)))]; [g.box((x - (.026 if s > 0 else .02), y, -.5), (x + .06 * s, y + .06, 54.5), 'M_Frame', 0) for y in ((3.4, 5.925) if s > 0 else (5.925,))]
        for j in range(11):
            z0, z1 = ZB[j], ZB[j + 1]
            if s < 0 and z1 > 44.6 and z0 < 51: continue
            xg = x - .02 * s; g.quad([(xg, .98, z0), (xg, .98, z1), (xg, EV, z1), (xg, EV, z0)], 'M_Glass'); [g.box((x - .02, .98, z - .02), (x + .05 * s, EV, z + .02), 'M_Frame', 0) for z in np.linspace(z0, z1, 5)[1:-1]]
    for z, s in ((-.5, 1), (54.5, -1)):
        g.box((-.5, .9, z - .04), (46.5, .98, z + .1 * s), 'M_Frame', 0) if s > 0 else [g.box((a, .9, z - .1), (b, .98, z + .04), 'M_Frame', 0) for a, b in ((-.5, 19), (27, 46.5))]
        xs = np.linspace(-.5, 46.5, 21); top = lambda x: EV + (RG - EV) * math.sin(math.acos(np.clip((23 - x) / 23.5, -1, 1)))
        for a, b in zip(xs, xs[1:]):
            lo = 4.3 if s < 0 and 18.5 < (a + b) / 2 < 27.5 else .98; g.quad([(a, lo, z), (b, lo, z), (b, top(b), z), (a, top(a), z)], 'M_Glass'); g.box((a - .03, .94, z - .03), (a + .03, top(a), z + .05 * s), 'M_Frame', 0)
        [g.box((-.5, y, z - .03), (46.5, y + .08, z + .08 * s), 'M_Frame', 0) for y in (4.3, EV)]
    return g
st.surf('M_PatchA', '#c79a4c', .08, 2., 35, .7, .0004, '#8a7246'); st.surf('M_PatchB', '#cfd2c2', .08, 2., 36, .7, .0004, '#8c917c'); st.put(shell(), 'Greenhouse_Shell', 'Roof')
def base():
    g = G(); f = .5; op = (45, 51)
    for a, b in (((-.9, -.3, -.9), (46.9, .9, -.5)), ((-.9, -.3, 54.5), (19, .9, 54.9)), ((27, -.3, 54.5), (46.9, .9, 54.9)), ((-.9, -.3, -.5), (-.5, .9, 54.5)), ((46.5, -.3, -.5), (46.9, .9, op[0])), ((46.5, -.3, op[1]), (46.9, .9, 54.5))): g.box(a, b, 'M_Concrete', .02)
    return g
st.put(base(), 'Base_Wall', 'Walls')
def fittings():
    """界外貼牆：南側封閉大門、北側風扇與水簾、噴霧管、門框。"""
    g = G(); g.T = tr(0, 0, 54.5) @ rot('Y', 180); g.box((-27.2, 4.0, 0), (-18.8, 4.35, .24), T, .015)
    for s in (0, 1): x = -27 + s * 4.02; g.box((x, .02, .04), (x + 3.96, 4.0, .12), C, .012); [g.box((x + .02, y, .11), (x + 3.94, y + .14, .16), T, .01) for y in (.1, 1.3, 2.55, 3.8)]; [g.box((x + a, .1, .11), (x + a + .14, 3.9, .155), T, .01) for a in (.025, 1.9, 3.79)]; g.sweep([(x + (3.6 if not s else .36), 1.0, .15), (x + (3.6 if not s else .36), 1.02, .24), (x + (3.6 if not s else .36), 1.42, .24), (x + (3.6 if not s else .36), 1.44, .15)], .02, GR, 8)
    home(g)
    for x in (6, 14, 32, 40):   # 北牆風扇
        g.box((x - .95, 1.2, -.62), (x + .95, 3.1, -.38), C, .02); g.ring((x, 2.15, -.4), (0, 0, 1), .78, .86, .16, TD, 40, .012); g.lathe((x, 2.15, -.385), (0, 0, 1), [(0, .78), (.001, .001)], X, 40, (False, False)); g.lathe((x, 2.15, -.38), (0, 0, 1), [(0, .14), (.08, .14), (.1, .1)], S, 20)
        for i in range(5): g.T = tr(x, 2.15, -.33) @ rot('Z', i * 72); g.loft([[(-.09 * w, y, .04), (.09 * w, y, -.03), (.09 * w, y, -.02), (-.09 * w, y, .05)] for y, w in ((.1, .8), (.45, 1.6), (.72, 1.9))], S)
        home(g); [g.sweep([(x - .8, 2.15 + d, -.24), (x + .8, 2.15 + d, -.24)], .008, S, 5) for d in (-.5, -.25, 0, .25, .5)]
    for x in (19.5, 26.5): pass
    g.box((19, 1.1, -.5), (27, 3.3, -.3), T, .02); [g.box((19.15 + i * .98, 1.25, -.31), (20.05 + i * .98, 3.15, -.27), 'M_Frost', .01) for i in range(8)]; g.sweep([(18.8, 3.42, -.36), (27.2, 3.42, -.36)], .05, BLUE, 12)
    [g.box((46.435, 0, z - .125), (46.935, 4.2, z + .125), T, .015) for z in (44.86, 51.14)]; g.box((46.42, 4.1, 44.72), (46.95, 4.55, 51.28), T, .015); g.T = tr(46.5, 0, 0) @ rot('Y', -90); g.text('東側出口', (48, 4.2, .085), .26, 'M_Cream', d=.004); home(g)
    return g
FT = st.put(fittings(), 'Shell_Fittings', 'Walls')
def overhead():
    g = G()
    for x in (6., 23., 40.): g.sweep([(x, 6.3, 1.5), (x, 6.3, 52.5)], .03, C, 8); [g.sweep([(x, 6.3, z), (x, 9.0 if x != 23 else 10.3, z)], .008, S, 4, False) for z in (4.5, 14.5, 24.5 if x != 23 else 19.5, 34.5, 44.5, 49.5)]; [g.lathe((x, 6.28, z), (0, -1, 0), [(0, .012), (.05, .03), (.08, .03), (.085, .012)], BLUE if x > 23 else X, 8) for z in np.arange(3, 52, 3.5)]
    for x in (10., 23., 36.): g.sweep([(x, 6.9, -.3), (x, 6.72, 13), (x, 6.9, 26.5)], .012, S, 5)
    return g
OV = st.put(overhead(), 'Mist_Lines', 'Overhead')
def net():
    """北半場、靠東半幅的舊遮陽網，補過三塊。"""
    g = G(); nx, nz_ = 14, 16; f = lambda i, j: V((23 + 23 * i / nx, 6.95 - .42 * math.sin(math.pi * ((i / nx * 2) % 1)) - .16 * math.sin(math.pi * ((j / nz_ * 5) % 1)) + (.18 if j == nz_ else 0) * math.sin(i * 2.1), .3 + 25.5 * j / nz_ + (.25 * math.sin(i * 1.9) if j == nz_ else 0))); P = [f(i, j) for j in range(nz_ + 1) for i in range(nx + 1)]; k = nx + 1; g.add(P, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(nz_) for i in range(nx) if (i, j) not in ((3, 9), (10, 5))], 'M_Net', False)
    for (i0, j0, w, h), m in (((3, 9, 1, 1), 'M_PatchA'), ((8, 12, 2, 2), 'M_PatchB'), ((10, 5, 1, 1), 'M_PatchA')):
        q = [f(i0 + a * w, j0 + b * h) - V((0, .035, 0)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = sum(q, V()) / 4; g.quad([c + (v - c) * 1.12 for v in q], m, True)
    for j in (0, nz_): g.sweep([tuple(f(i, j)) for i in range(nx + 1)], .015, X, 5, False)
    return g
st.put(net(), 'Shade_Net', 'Overhead')
# ---------- 界外：東側出口廊、鄰房與樹 ----------
def outside():
    g = G(); g.quad([(-60, -.12, 110), (110, -.12, 110), (110, -.12, -60), (-60, -.12, -60)], 'M_Ground'); g.box((46.0, -.3, 45), (54, 0, 51), 'M_Concrete', 0, 'b') if False else g.box((46.5, -.3, 45), (56, 0, 51), 'M_Concrete', 0, 'b')
    for z in (45, 51): [g.box((x - .06, 0, z - .06), (x + .06, 3.6, z + .06), 'M_Frame', .008) for x in (49.3, 52.1, 55)]; g.box((46.9, 3.5, z - .06), (55.06, 3.62, z + .06), 'M_Frame', 0); g.box((46.9, 0, z - .05), (55, 1.0, z + .05), T, .01)
    c = corrugated(6.6, 8.6, .22, .05, T, T); g.T = tr(46.8, 3.66, 48) @ rot('Z', -90) @ rot('Y', 90) if False else tr(46.7, 3.7, 48) @ Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))); g.v, g.f, g.m = g.v + [g.T @ p for p in c.v], g.f + [tuple(i + len(g.v) for i in f) for f in c.f], g.m + c.m; home(g)
    H = [(-16, 2, 9, 12, 7, 0, 2), (-19, 18, 11, 9, 10, 1, 0), (-15, 31, 8, 10, 6, 0, 1), (-20, 44, 12, 11, 12, 1, 2), (2, -20, 12, 9, 9, 1, 2), (17, -24, 9, 11, 13, 0, 2), (30, -19, 13, 9, 7, 0, 1), (46, -22, 10, 12, 11, 1, 2), (57, 2, 10, 11, 8, 1, 1), (60, 16, 9, 12, 12, 0, 2), (58, 31, 11, 9, 7, 1, 1), (62, 43, 9, 13, 9, 0, 2), (4, 63, 12, 9, 8, 0, 2), (22, 66, 12, 9, 11, 1, 2), (38, 64, 11, 9, 7, 0, 1)]; [block_house(g, x, z, w_, d_, h, ('M_Facade', 'M_Facade2')[m], 'M_Roofs', k) for x, z, w_, d_, h, m, k in H]
    [tree(g, x, z, h, ('M_TreeA', 'M_TreeB')[i % 2], i) for i, (x, z, h) in enumerate(((-6, 6, 7), (-5, 25, 6), (-7, 39, 8), (11, -7, 7), (27, -7, 6), (43, -8, 8), (52, 8, 7), (53, 24, 6.5), (54, 38, 7), (8, 59, 7), (41, 59, 7)))]
    for i, (x, z) in enumerate(((47.6, 45.7), (48.5, 45.65), (47.7, 50.35))): g.box((x - .35, 0, z - .25), (x + .35, .36, z + .25), Y if i == 1 else 'P_Tray', .015)
    return g
EX = st.put(outside(), 'Neighbourhood', 'Exterior')
st.atlas('Rack', [bpy.data.objects['Rack_NW_Bay0'], bpy.data.objects['Rack_NW_EndN'], bpy.data.objects['Rack_NW_EndS'], bpy.data.objects['Rack_NE_EndN'], bpy.data.objects['Rack_NE_EndS']]); st.atlas('RackFrame', RACK); st.atlas('Trough', [T5, T10, T6, OV]); st.atlas('Pipes', [PR, PB, MF]); st.atlas('Outer', [FT, EX])
st.spec['blocks'] = [dict(node=n, rect=r, h=3.2) for n, r in zip(('Rack_NW', 'Rack_NE', 'Rack_SW', 'Rack_SE'), w)] + [dict(node='Low_Trough_' + n, rect=r, h=.95) for n, r in zip('WECS', F['low'])]; st.spec['pivots'] = [dict(node='Manifold_C', at=[23, 5.45, 27])]
st.life(['plants', 'wash', 'store', 'tea', 'work', 'notice', 'ride', 'pipe', 'rest'], 4, 15, keep=[(23, 54)], off=.1); st.export('farm.glb', [st.root]); st.export('farm_Variant_Dry.glb', [DR]); DR.hide_viewport = True; [setattr(o, 'hide_render', True) or o.hide_set(True) for o in st.tree(DR)]; st.finish()
