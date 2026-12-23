"""python build_pump.py ：產生 pump.glb、pump.blend 與 textures/。純 bpy + numpy，不需外掛或外部素材。
座標：根節點在西北角地面，x 東、y 上、z 南；Blender 內為 (x,-z,h)，匯出時由 glTF 匯出器轉一次成 Y 朝上。"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import bpy, numpy as np
from mathutils import Matrix, Vector
from meshkit import *
FIELD = json.loads('{"id":"pump","name":"北渠舊泵站","size":[48,46],"p":[24,39],"out":[7,40],"obj":[[11,13],[37,16]],"e":[[24,7]],"wall":[[5,21,8,5],[34,25,8,5]],"low":[[15,31,5,2],[28,13,5,2]]}')
W, D = FIELD['size']; TEX = os.path.join(HERE, 'textures'); os.makedirs(TEX, exist_ok=True)
TEAL, OLD, YEL = '#4a6463', '#D6D2C1', '#C1964B'; DRAIN = (20.5, 27.5); BX = [0, 9.6, 19.2, 28.8, 38.4, 48]; BZ = [0, 7.2, 14.4, 21.6, 28.8, 36, 44, 46]; FACE = .5  # 牆面退到界外 0.5 m
FAST = os.environ.get('FAST'); PX = 1024; AP, SPP = 1024, 1
MINE = bool(bpy.data.filepath)  # 已開著別人的檔案：不清場景，只加自己的集合
if not MINE and bpy.app.background: bpy.ops.wm.read_factory_settings(use_empty=True)  # 獨立執行時去掉預設方塊
COL = bpy.data.collections.new('PUMP_EXPORT'); bpy.context.scene.collection.children.link(COL)
ROOT = place('pump_root', None, COL); GRP = {n: place(n, None, COL, ROOT) for n in ('Floor', 'Walls', 'Roof', 'Pump_West', 'Pump_East', 'Low_Covers', 'Gauge', 'Exit', 'Crane', 'Details', 'Life')}
UVS = {'M_Tile': (6, 3), 'M_Plaster': (5, 5), 'M_Floor': (4, 4), 'M_Concrete': (3, 3), 'M_PaintTeal': (2, 2), 'M_Steel': (1.5, 1.5), 'M_SteelBright': (1, 1)}
put = lambda g, name, grp, loc=(0, 0, 0), angle=38: g.build(name, COL, GRP[grp], loc, angle, UVS)

# ================= 地面 =================
def wetness(x, z):
    """薄水分布 0–1：中央一條不中斷的反光帶，兩側沿排水槽積水，其餘零星；不沿機座或牆腳加深，免得像畫死的陰影。"""
    H, WW = x.shape; f = lambda s, k, o=5: fbm(H, WW, s, o, k)
    n = f(6, 3); n2 = f(24, 4); mid = np.exp(-((x - 24 + (n - .5) * 1.6) / 1.75) ** 4) * step(1, 4, z) * step(43, 38, z); side = sum(np.exp(-((x - d) / 1.9) ** 2) for d in DRAIN)
    return np.clip(np.maximum(mid * 1.15, step(.5, .62, n * .55 + n2 * .2 + side * .24 + .03)), 0, 1)
STEPS = [((24, 45), (22.0, 38), (21.7, 27), (22.1, 15), (22.6, 4)), ((25.2, 3.5), (26.3, 13), (26.0, 26), (25.6, 43)), ((21.5, 33), (15, 36.2), (7, 40), (1, 40)), ((21.6, 19), (16, 16), (11, 13.8)), ((26.3, 20), (32, 18.6), (37, 16.8)), ((11, 12), (14, 8), (22.5, 3.4))]
def footprints(sh, ox, oz, px):
    """鞋印遮罩（1＝鞋印），以線段重取樣後左右交錯。"""
    m = np.zeros(sh, np.float32); rng = np.random.default_rng(12)
    for path in STEPS:
        P = [np.array(p, float) for p in path]; pos = []
        for a, b in zip(P, P[1:]): L = np.linalg.norm(b - a); pos += [(a + (b - a) * t / L, (b - a) / L) for t in np.arange(0, L, .68)]
        for i, (c, d) in enumerate(pos):
            if rng.random() < .12: continue
            s = 1 if i % 2 else -1; c = c + np.array([-d[1], d[0]]) * s * .1 + rng.normal(0, .025, 2); k = int(.24 * px) + 2; cx, cz = (c[0] - ox) * px, (c[1] - oz) * px; x0, z0 = int(cx) - k, int(cz) - k
            if x0 < 0 or z0 < 0 or x0 + 2 * k >= sh[1] or z0 + 2 * k >= sh[0]: continue
            gz, gx = np.mgrid[z0:z0 + 2 * k, x0:x0 + 2 * k]; u = ((gx - cx) * d[0] + (gz - cz) * d[1]) / px; v = ((gx - cx) * -d[1] + (gz - cz) * d[0]) / px; w = .047 + .012 * np.sin(np.clip((u + .14) / .28, 0, 1) * 5 - 1.2); q = step(.02, 0, np.abs(v) - w) * step(.16, .14, np.abs(u)) * (1 - step(.018, .008, np.abs(u + .035)))
            m[z0:z0 + 2 * k, x0:x0 + 2 * k] = np.maximum(m[z0:z0 + 2 * k, x0:x0 + 2 * k], q * rng.uniform(.55, 1))
    return m
def floor_textures():
    N = PX; px = N / 4; n = fbm(N, N, 4, 7, 21); n2 = fbm(N, N, 32, 4, 22); fine = fbm(N, N, 128, 3, 23); y, x = np.mgrid[0:N, 0:N] / px
    j = np.minimum(np.minimum(x % 2, 2 - x % 2), np.minimum(y % 2, 2 - y % 2)); joint = step(.013, .007, j); slab = np.random.default_rng(5).random((2, 2))[(y // 2).astype(int) % 2, (x // 2).astype(int) % 2]
    agg = step(.7, .8, fine) * .5; crack = step(.012, .0, np.abs(fbm(N, N, 5, 6, 31) - .5)) * step(.56, .7, fbm(N, N, 3, 3, 32)); base = mix(rgb('#6d7472'), rgb('#8b8f87'), n * .28 + slab * .16 + .24); base = mix(base, rgb('#a9a89b'), agg * .1); base = base * (.95 + .07 * n2[..., None]); base = mix(base, rgb('#39403f'), joint * .85); base = mix(base, rgb('#3f4443'), crack * .7)
    h = -joint * .0022 - crack * .0016; B = save(base, TEX + '/floor_base.jpg', 'sRGB'); Nn = normal(h, px); Ni = save(Nn, TEX + '/floor_normal.png', 'x')
    M = PX; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); X = (xx + .5) / M * W; Z = (yy + .5) / M * D; wet = wetness(X, Z); r0 = .56 + (fbm(M, M, 40, 4, 8) - .5) * .28; fp = np.zeros((M, M), np.float32)
    f0 = footprints((int(D * 64), int(W * 64)), 0, 0, 64); iy = np.minimum((Z * 64).astype(int), f0.shape[0] - 1); ix = np.minimum((X * 64).astype(int), f0.shape[1] - 1); fp = f0[iy, ix]
    mid = np.exp(-((X - 24) / 1.35) ** 6); rough = mix(r0, .07 + .06 * fbm(M, M, 60, 3, 9), wet); rough = np.where(wet > .5, mix(rough, .46, fp * (1 - mid) * .9), mix(rough, .24, fp * .8))
    for (ax, az), (bx, bz) in (((23, 45), (17.5, 34)), ((25, 45), (30.5, 16)),):
        L = math.hypot(bx - ax, bz - az); ux, uz = (bx - ax) / L, (bz - az) / L; t = (X - ax) * ux + (Z - az) * uz; q = np.abs((X - ax) * -uz + (Z - az) * ux); tr_ = step(.05, .025, np.abs(q - .42)) * (t > 0) * (t < L) * step(.35, .6, fbm(M, M, 50, 3, 17)); rough = np.where(wet > .5, rough, mix(rough, .33, tr_ * .8))
    orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1); O = save(orm, TEX + '/floor_orm.jpg', 'x'); pbr('M_Floor', B, O, Ni, orm_uv='Unique', vcol=True)
    # A、B 的吊索拖痕：獨立小塊，解析度夠近看
    K = 512 if FAST else 1024; S = 3.0
    for tag, (cx, cz), seed, ang in (('A', FIELD['obj'][0], 41, 24), ('B', FIELD['obj'][1], 47, -38)):
        gy, gx = np.mgrid[0:K, 0:K].astype(np.float32); X = cx - S / 2 + (gx + .5) / K * S; Z = cz - S / 2 + (gy + .5) / K * S; ti = lambda a: a[((Z % 4) * px).astype(int) % N, ((X % 4) * px).astype(int) % N]; b = ti(base[::1]); nn = ti(Nn); gi = lambda a: a[np.minimum((Z / D * M).astype(int), M - 1), np.minimum((X / W * M).astype(int), M - 1)]; r = gi(rough); a = math.radians(ang); wob = (fbm(K, K, 3, 4, seed) - .5) * .07; m = np.zeros((K, K), np.float32)
        for off, L, da in ((-.34, 1.12, 0), (-.27, 1.02, .03), (.29, 1.2, -.02), (.37, .9, .04), (.02, .62, .9), (-.12, .8, -.12)):
            u = (X - cx) * math.cos(a + da) + (Z - cz) * math.sin(a + da); v = -(X - cx) * math.sin(a + da) + (Z - cz) * math.cos(a + da) - off + wob; strand = .55 + .45 * np.sin((u * 1.0 + v * 2.2) * 95); m = np.maximum(m, step(.045, .018, np.abs(v)) * step(L, L * .72, np.abs(u)) * strand * step(.25, .55, fbm(K, K, 9, 4, seed + 3) + .12))
        ed = np.minimum(np.minimum(gx, K - 1 - gx), np.minimum(gy, K - 1 - gy)) / K; m *= step(0, .08, ed); b = mix(b, rgb('#231f1b'), np.clip(m * 1.25, 0, .92)); r = mix(r, .38, m * .7); c = floor_tint(X, Z)[..., None]
        pbr('M_FloorMark_' + tag, save(b * c, f'{TEX}/floor_mark_{tag}_base.jpg', 'sRGB'), save(np.stack([np.ones_like(r), r, r * 0], -1), f'{TEX}/floor_mark_{tag}_orm.jpg', 'x'), save(nn, f'{TEX}/floor_mark_{tag}_normal.png', 'x'))
_wl = None
def floor_tint(x, z):
    """潮濕處底色壓暗（材質吸水，非陰影）。取自低解析濕度圖，頂點色與小塊貼圖一致。"""
    global _wl
    if _wl is None: yy, xx = np.mgrid[0:256, 0:256].astype(np.float32); w = wetness((xx + .5) / 256 * W, (yy + .5) / 256 * D); from scipy import ndimage as nd; _wl = nd.gaussian_filter(w, 2); _wl = (1 - .10 * _wl) * (.93 + .12 * nd.gaussian_filter(fbm(256, 256, 7, 4, 77), 3))
    return _wl[np.clip((np.asarray(z) / D * 256).astype(int), 0, 255), np.clip((np.asarray(x) / W * 256).astype(int), 0, 255)]
def floor_mesh():
    P = {t: (c[0] - 1.5, c[1] - 1.5, c[0] + 1.5, c[1] + 1.5) for t, c in zip('AB', FIELD['obj'])}; g = G(); xs = sorted(set(list(range(W + 1)) + [d + s for d in DRAIN for s in (-.25, .25)] + [p[i] for p in P.values() for i in (0, 2)])); zs = sorted(set(list(range(D + 1)) + [p[i] for p in P.values() for i in (1, 3)]))
    inp = lambda x, z: any(p[0] < x < p[2] and p[1] < z < p[3] for p in P.values()); g.sheet((0, 0, D), (1, 0, 0), (0, 0, -1), xs, [D - z for z in reversed(zs)], lambda u, v: inp(u, D - v) or any(abs(u - d) < .25 for d in DRAIN), 'M_Floor'); o = put(g, 'Floor_Main', 'Floor'); me = o.data; u2 = me.uv_layers.new(name='Unique').data; co = np.array([me.vertices[l.vertex_index].co[:] for l in me.loops]); u2.foreach_set('uv', np.stack([co[:, 0] / W, 1 + co[:, 1] / D], -1).astype(np.float32).ravel())
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); t = floor_tint(co[:, 0], -co[:, 1]) ** 2.2; ca.data.foreach_set('color', np.stack([t, t, t, np.ones_like(t)], -1).astype(np.float32).ravel()); me.color_attributes.active_color = ca
    for t, p in P.items():
        g = G(); q = [Vector((p[0], 0, p[3])), Vector((p[2], 0, p[3])), Vector((p[2], 0, p[1])), Vector((p[0], 0, p[1]))]; c = Vector(((p[0] + p[2]) / 2, 0, (p[1] + p[3]) / 2)); g.add([v - c for v in q], [(0, 1, 2, 3)], 'M_FloorMark_' + t, False); o = put(g, 'Floor_SlingMark_' + t, 'Floor', tuple(c)); d = o.data.uv_layers['UVMap'].data
        for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; d[l.index].uv = (v.x / 3 + .5, v.y / 3 + .5)
    # 齊平排水槽蓋：頂面 y=0，槽孔只凹 12 mm，不形成溝
    g = G(); L = 11.5; n = 46; pit = L / n; us = [-.25, -.215, -.185, .185, .215, .25]; vs = [0]
    for i in range(n): vs += [i * pit + .075, i * pit + .175]
    vs.append(L); g.sheet((0, 0, 0), (1, 0, 0), (0, 0, -1), us, vs, lambda u, v: abs(u) < .185 and .075 < (v % pit) < .175, 'M_Steel'); g2 = G(); k = -.012
    for i in range(n):
        z0, z1 = -(i * pit + .075), -(i * pit + .175); c = [(-.185, z0), (.185, z0), (.185, z1), (-.185, z1)]; g.add([V((x, k, z)) for x, z in c], [(0, 1, 2, 3)], 'M_Black', False)
        for a, b in zip(c, c[1:] + c[:1]): g.add([V((a[0], 0, a[1])), V((b[0], 0, b[1])), V((b[0], k, b[1])), V((a[0], k, a[1]))], [(0, 1, 2, 3)], 'M_Black', False)
    me = None
    for i, d in enumerate(DRAIN):
        for j in range(4):
            if me is None: me = put(g, 'Drain_0_0', 'Floor', (d, 0, L * (j + 1))).data
            else: place(f'Drain_{i}_{j}', me, COL, GRP['Floor'], (d, 0, L * (j + 1)))
    g = G()  # 牆腳踢腳：全在界外
    for a, b in (((-FACE, -.3, -FACE), (W + FACE, .14, -.02)), ((-FACE, -.3, D + .02), (20.9, .14, D + FACE)), ((27.1, -.3, D + .02), (W + FACE, .14, D + FACE)), ((-FACE, -.3, 0), (-.02, .14, 37.35)), ((-FACE, -.3, 42.65), (-.02, .14, D)), ((W + .02, -.3, 0), (W + FACE, .14, D))): g.box(a, b, 'M_Concrete', .02)
    put(g, 'Kerb', 'Floor')

# ================= 牆、窗、柱 =================
def tile_textures():
    """瓷磚：水線 1.25 m 以下發黑，上方留幾道退水痕。"""
    Hh, Ww = PX // 2, PX; px = Ww / 6; y, x = np.mgrid[0:Hh, 0:Ww].astype(np.float32); y = (Hh - 1 - y) / px; x = x / px; s = .12; cx, cy = (x / s).astype(int), (y / s).astype(int); fx = np.minimum(x % s, s - x % s); fy = np.minimum(y % s, s - y % s); gr = step(.0042, .0018, np.minimum(fx, fy)); rng = np.random.default_rng(3); R = rng.random((40, 60)); T = R[cy % 40, cx % 60]; miss = (rng.random((40, 60)) < .012)[cy % 40, cx % 60] & (y > .1); n = fbm(Hh, Ww, 4, 6, 51, 2); n2 = fbm(Hh, Ww, 24, 4, 52, 2)
    c = mix(rgb('#c2bfae'), rgb('#dedac9'), T); c = mix(c, rgb('#8fa19c'), (R > .93)[cy % 40, cx % 60] * .8); c = mix(c, rgb('#7c7a6c'), gr); c = mix(c, rgb('#8a857a'), miss * 1.)
    wl = 1.25 + (fbm(Hh, Ww, 5, 4, 53, 2) - .5) * .09; stain = step(wl + .05, wl - .1, y) * (.72 + .28 * n) * .42; c = mix(c, rgb('#4d5a56'), np.clip(stain * (.78 + .3 * gr + .2 * (n2 - .5)), 0, .95))
    for h, a in ((1.36, .5), (1.52, .34), (1.71, .22)): c = mix(c, rgb('#5d5a48'), np.exp(-((y - h - (n - .5) * .07) / .013) ** 2) * a + step(h + .03, h - .12, y) * step(h - .2, h - .05, y) * a * .22)
    drip = step(.62, .8, fbm(Hh, Ww, 2, 5, 55, 24)) * step(3, 1.4, y) * (1 - stain) * .3; c = mix(c, rgb('#6c5b43'), drip); r = mix(.2 + .12 * n2, .7, np.clip(gr + miss + stain * .55, 0, 1)); h = -gr * .0016 - miss * .006 ; pbr('M_Tile', save(c, TEX + '/tile_base.jpg', 'sRGB'), save(np.stack([1 - gr * .15, r, r * 0], -1), TEX + '/tile_orm.jpg', 'x'), save(normal(h, px), TEX + '/tile_normal.png', 'x'))
def surf(name, base, var, px_m, seed, rough, bump=.001, stain=None, metal=0., chip=None, streaks=0.):
    N = PX // 2; n = fbm(N, N, 3, 7, seed); c = np.broadcast_to(rgb(base), (N, N, 3)) * (1 + (n - .5)[..., None] * var * 1.6)
    if stain: k = step(.55, .8, fbm(N, N, 4, 6, seed + 2)) * .16; c = mix(c, rgb(stain), k)
    if streaks: k = step(.58, .85, fbm(N, N, 2, 5, seed + 5, 16)) * streaks * .5; c = mix(c, rgb('#4a4a40'), k)
    pbr(name, save(c, f'{TEX}/{name[2:].lower()}_base.jpg', 'sRGB'), rough=rough, metal=metal * .4)
def window_mesh(gone=()):
    g = G(); w, h = 2.6, 2.6; F = 'M_PaintTeal'
    for a, b in (((-w, 0, -.2), (w, .12, .03)), ((-w, h - .1, -.2), (w, h, 0)), ((-w, .12, -.2), (-w + .1, h - .1, 0)), ((w - .1, .12, -.2), (w, h - .1, 0)), ((-.05, .12, -.17), (.05, h - .1, -.02))): g.box(a, b, F, .01)
    for i in range(1, 8):
        if i != 4: x = -w + .1 + i * (2 * w - .2) / 8; g.box((x - .018, .12, -.13), (x + .018, h - .1, -.07), F, .005)
    for j in range(1, 4): y = .12 + j * (h - .22) / 4; g.box((-w + .1, y - .018, -.125), (w - .1, y + .018, -.075), F, .005)
    for i in range(8):
        for j in range(4):
            if (i, j) in gone: continue
            x0 = -w + .1 + i * (2 * w - .2) / 8; x1 = x0 + (2 * w - .2) / 8; y0 = .12 + j * (h - .22) / 4; y1 = y0 + (h - .22) / 4; g.add([V((x0, y0, -.1)), V((x1, y0, -.1)), V((x1, y1, -.1)), V((x0, y1, -.1))], [(0, 1, 2, 3)], 'M_WindowGlass', False)
    return g
def walls():
    H = 13.9; wy = (7.5, 10.1); t = .45; mt = lambda a, c, b, d: 'M_Tile' if d <= 3.001 else 'M_Plaster'; cx = lambda B: [(a + b) / 2 for a, b in zip(B, B[1:]) if b - a > 4]
    def wall(name, org, du, u_of, bays, extra=()):
        L = (W if du[0] else D) + 2 * FACE; op = [(u_of(c) - 2.6, u_of(c) + 2.6, *wy) for c in cx(bays) if c != 24] + list(extra); us = sorted({0, L, *(q for o in op for q in o[:2])}); vs = sorted({0, 3, H, *(q for o in op for q in o[2:])}); g = G(); g.sheet(org, du, (0, 1, 0), us, vs, lambda u, v: any(o[0] < u < o[1] and o[2] < v < o[3] for o in op), mt, t, 'M_Concrete', 'M_Concrete'); return put(g, name, 'Walls')
    ex = FIELD['out'][1]; wall('Wall_North', (-FACE, 0, -FACE), (1, 0, 0), lambda x: x + FACE, BX); wall('Wall_South', (W + FACE, 0, D + FACE), (-1, 0, 0), lambda x: W + FACE - x, BX, [(W + FACE - 27, W + FACE - 21, 0, 4.2)]); wall('Wall_West', (-FACE, 0, D + FACE), (0, 0, -1), lambda z: D + FACE - z, BZ, [(D + FACE - ex - 2.2, D + FACE - ex + 2.2, 0, 3.7)]); wall('Wall_East', (W + FACE, 0, -FACE), (0, 0, 1), lambda z: z + FACE, BZ)
    g = G()  # 瓷磚收邊與窗臺線
    for a, b in (((-FACE, 0, -FACE), (W + FACE, 0, -FACE + .07)), ((-FACE, 0, D + FACE - .07), (W + FACE, 0, D + FACE)), ((-FACE, 0, -FACE), (-FACE + .07, 0, D + FACE)), ((W + FACE - .07, 0, -FACE + .08), (W + FACE, 0, D + FACE - .08))):
        g.box((a[0], 3.0, a[2]), (b[0], 3.12, b[2]), 'M_PaintTeal', .015) if not (a[0] == -FACE and b[0] == -FACE + .07) and a[2] != D + FACE - .07 else None
    g.box((-FACE, 3.0, D + FACE - .07), (20.9, 3.12, D + FACE), 'M_PaintTeal', .015); g.box((27.1, 3.0, D + FACE - .07), (W + FACE, 3.12, D + FACE), 'M_PaintTeal', .015); g.box((-FACE, 3.0, -FACE + .08), (-FACE + .07, 3.12, 37.35), 'M_PaintTeal', .015); g.box((-FACE, 3.0, 42.65), (-FACE + .07, 3.12, D + FACE - .08), 'M_PaintTeal', .015); put(g, 'Wall_Cap', 'Walls')
    me = {}; I = 0
    for side, B, f in (('N', BX, lambda c: ((c, wy[0], -FACE - .1), 0)), ('S', BX, lambda c: ((c, wy[0], D + FACE + .1), 180)), ('W', BZ, lambda c: ((-FACE - .1, wy[0], c), 90)), ('E', BZ, lambda c: ((W + FACE + .1, wy[0], c), -90))):
        for i, c in enumerate(cx(B)):
            if c == 24: continue
            loc, ry = f(c); k = 'open' if (side, i) == ('W', 1) else 'a' if (i + ord(side)) % 3 else 'b'; gone = {'open': [(i, j) for i in range(8) for j in range(4) if 2 <= i <= 5], 'a': [(6, 2)], 'b': [(1, 1), (2, 1)]}[k]
            if k not in me: o = put(window_mesh(gone), f'Window_{side}{i}', 'Walls', loc); o.rotation_euler = (0, 0, math.radians(ry)); me[k] = o.data
            else: place(f'Window_{side}{i}', me[k], COL, GRP['Walls'], loc, ry)
    g = G(); F = 'M_PaintTeal'; g.box((-.2, .0, 0), (.2, 12, .035), F, .008); g.box((-.2, .0, .405), (.2, 12, .44), F, .008); g.box((-.02, .01, .03), (.02, 11.99, .41), F, .004); g.box((-.26, -.01, -.02), (.26, .3, .46), 'M_Concrete', .02); [g.box((-.19, y, .03), (.19, y + .025, .41), F, .004) for y in (3.4, 6.8, 10.2)]; g.bolts((0, 11.4, .44), (0, 0, 1), .13, 6, .018, .02, 'M_Steel'); pm = None
    for side, L in (('N', [((x, 0, -FACE), 0) for x in BX[1:-1]]), ('S', [((x, 0, D + FACE), 180) for x in BX[1:-1]]), ('W', [((-FACE, 0, z), 90) for z in BZ[1:-1]]), ('E', [((W + FACE, 0, z), -90) for z in BZ[1:-1]])):
        for i, (loc, ry) in enumerate(L):
            if pm is None: pm = put(g, f'Column_{side}{i}', 'Walls', loc).data
            else: place(f'Column_{side}{i}', pm, COL, GRP['Walls'], loc, ry)
    # 南側捲門（入場點背後，關著）
    g = G()
    for i in range(21): g.box((21, i * .2, D + FACE + .12), (27, i * .2 + .192, D + FACE + .2), F, .02)
    for x0, x1 in ((20.62, 21.08), (26.92, 27.38)): g.box((x0, 0, D + .03), (x1, 4.2, D + FACE + .24), F, .02)
    g.box((20.62, 4.2, D + .03), (27.38, 4.95, D + FACE + .3), F, .03); g.box((21.08, 0, D + FACE + .06), (26.92, .09, D + FACE + .22), 'M_Black', .01); g.box((21, -.06, D), (27, 0, D + FACE + .5), 'M_Concrete', 0); put(g, 'South_Shutter', 'Walls')
def roof():
    F = 'M_PaintTeal'; g = G(); H0, H1 = 12.05, 13.55; n = 16; s = (W + .4) / n; X = lambda i: -W / 2 - .2 + i * s
    for y in (H0, H1): g.box((X(0), y, -.1), (X(n), y + .16, .1), F, .012)
    for i in range(n + 1): g.box((X(i) - .04, H0 + .1, -.04), (X(i) + .04, H1 + .05, .04), F, 0)
    for i in range(n): a, b = (H0 + .08, H1 + .08) if i % 2 else (H1 + .08, H0 + .08); g.sweep([(X(i), a, 0), (X(i + 1), b, 0)], .042, F, 6)
    me = None; Z = [.35] + BZ[1:-1] + [D - .2]
    for i, z in enumerate(Z):
        if me is None: me = put(g, 'Truss_0', 'Roof', (W / 2, 0, z)).data
        else: place(f'Truss_{i}', me, COL, GRP['Roof'], (W / 2, 0, z))
    g = G(); [g.box((x, 13.7, -FACE), (x + .1, 13.86, D + FACE), F, 0) for x in np.linspace(.6, W - .7, 13)]; put(g, 'Purlins', 'Roof'); g = G(); p = .6; k = int((W + 1.2) / p); prof = []
    for i in range(k): x = -.6 + i * p; prof += [(x, 13.86), (x + .3, 13.86), (x + .36, 13.98), (x + .54, 13.98)]
    prof.append((-.6 + k * p, 13.86)); vs = [V((x, y + d, z)) for d in (0, .03) for x, y in prof for z in (-.9, D + .9)]; m = len(prof); g.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)] + [(2 * (m + i), 2 * (m + i) + 2, 2 * (m + i) + 3, 2 * (m + i) + 1) for i in range(m - 1)], 'M_PaintTeal', False)
    # 下層面朝下、上層面朝上
    for i in range(len(g.f)):
        f = g.f[i]; nn = (g.v[f[1]] - g.v[f[0]]).cross(g.v[f[2]] - g.v[f[0]])
        if (nn.y > 0) == (i < m - 1): g.f[i] = tuple(reversed(f))
    put(g, 'Roof_Deck', 'Roof', angle=20); g = G(); g.lathe((0, 0, 0), (0, -1, 0), [(0, .05), (.14, .08), (.2, .27), (.36, .3)], F, 20, (True, False)); g.lathe((0, 0, 0), (0, -1, 0), [(.36, .3), (.35, .29), (.21, .255), (.172, .008)], 'M_Cream', 20, (False, False)); g.lathe((0, -.16, 0), (0, -1, 0), [(0, .03), (.06, .045), (.13, .06), (.18, .03)], 'M_LampOff', 12); g.lathe((0, 0, 0), (0, 1, 0), [(0, .012), (1.25, .012)], 'M_Black', 6); lm = None  # 未亮的舊燈
    for i, (x, z) in enumerate((x, z) for z in (14.4, 28.8) for x in (12, 24, 36)):
        if lm is None: lm = put(g, 'Lamp_Off_0', 'Roof', (x, 10.9, z)).data
        else: place(f'Lamp_Off_{i}', lm, COL, GRP['Roof'], (x, 10.9, z))

# ================= 雙泵（8 × 5 × 3.2，原點在矩形西北角） =================
def proc_mats():
    proc('P_Volute', '#6b8886', .44, edge=.7, grime=.45, streak=.35, primer='#a59c84'); proc('P_Motor', '#8a968f', .5, edge=.7, grime=.5, streak=.3, primer='#6f6a5a'); proc('P_FanBack', '#5a6664', .8); proc('P_FanBar', '#77827d', .6); proc('P_Teal', '#6e8c88', .46, edge=.75, grime=.55, streak=.4); proc('P_TealDark', '#587371', .5, edge=.7, grime=.5, streak=.45, scuff=(.05, .55, .6)); proc('P_Cream', OLD, .42, edge=.55, grime=.3, streak=.3, primer='#8b9490'); proc('P_Yellow', YEL, .48, edge=.9, grime=.4, streak=.2, scuff=(0, .75, .8)); proc('P_Orange', '#b9764c', .6, edge=.8, grime=.5, streak=.55, primer='#c9a184', scuff=(.2, 1.3, .9), var=.24)
    proc('P_Iron', '#5b6062', .5, .75, edge=.5, wear='#a4a9a8', grime=.65, rust=.55); proc('P_Steel', '#9aa2a2', .34, 1., edge=.3, wear='#c9cecd', grime=.35, rust=.12, shine=.1); proc('P_Bright', '#c6cccb', .2, 1., edge=.2, wear='#e4e8e6', grime=.08, streak=.05, shine=.18); proc('P_Concrete', '#8d8f86', .82, edge=.55, wear='#b3b1a4', primer='#a09f93', grime=.7, streak=.6, scuff=(.02, .5, .5)); proc('P_Black', '#1b2022', .6, edge=.4, wear='#5d6466', grime=.3); proc('P_Grip', '#59656a', .4, .3, edge=1.3, wear='#cfd4d2', grime=.15, shine=.16)
AY = 1.86
def volute():
    """渦殼：軸心在原點，軸向 z；出口向上再彎進背板。"""
    g = G(); T, I = 'P_Volute', 'P_Iron'; pts, r = [], []; N = 44
    for i in range(N + 1): t = i / N; ph = math.radians(-332 + 332 * t); a = .125 + .195 * t; R = .49 + a; pts.append((R * math.cos(ph), R * math.sin(ph), 0)); r.append(a)
    pts += [(.81, .18, 0), (.81, .36, 0)]; r += [.31, .3]; g.sweep(pts, r, T, 18); g.lathe((0, 0, -.3), (0, 0, 1), [(0, .4), (.03, .56), (.57, .56), (.6, .4)], T, 40)
    g.ring((.81, .36, 0), (0, 1, 0), .1, .42, .055, I, 28); g.ring((.81, .418, 0), (0, 1, 0), .1, .42, .055, I, 28); g.bolts((.81, .473, 0), (0, 1, 0), .365, 10, .022, .03, 'P_Steel')
    el = [(.81, .47, 0)] + [(.81, .5 + .44 * math.sin(q), -.44 + .44 * math.cos(q)) for q in np.linspace(0, math.pi / 2, 9)] + [(.81, .94, -.66)]; g.sweep(el, .3, T, 20); g.ring((.81, .94, -.6), (0, 0, 1), .1, .385, .05, I, 28); g.bolts((.81, .94, -.55), (0, 0, 1), .35, 10, .02, .028, 'P_Steel'); g.box((.77, .7, -.27), (.85, .82, -.1), T, .01)
    # 前蓋、軸承座、筋條
    g.ring((0, 0, .3), (0, 0, 1), .2, .5, .05, I, 40); g.bolts((0, 0, .35), (0, 0, 1), .44, 14, .021, .028, 'P_Steel'); g.lathe((0, 0, .29), (0, 0, 1), [(0, .42), (.05, .4), (.13, .23), (.34, .19), (.36, .25), (.44, .25), (.46, .22)], T, 32); g.bolts((0, 0, .75), (0, 0, 1), .195, 6, .015, .02, 'P_Steel')
    for i in range(6): g.T = rot('Z', i * 60 + 30); g.box((-.014, .2, .32), (.014, .39, .6), T, .006)
    g.T = Matrix.Identity(4)
    for s in (-1, 1): g.box((s * .34, -1.18, -.2), (s * .62, -.62, .2), I, .02); g.box((s * .28, -1.18, -.28), (s * .74, -1.13, .28), I, .012); g.bolts((s * .66, -1.13, 0), (0, 1, 0), .19, 2, .025, .035, 'P_Steel', math.pi / 2)
    g.sweep([(-.3, -.86, .3), (-.3, -1.0, .34), (-.3, -1.13, .34)], .022, 'P_Bright', 8); g.lathe((-.55, .52, 0), (-.55, .75, 0), [(0, .05), (.09, .05), (.1, .07), (.13, .07), (.15, .03)], 'P_Yellow', 12)
    return g
def motor():
    """帶肋馬達與聯軸器：軸心在原點，自 z=0（聯軸器）往 +z。"""
    g = G(); B, I = 'P_Motor', 'P_Iron'; g.lathe((0, 0, 0), (0, 0, 1), [(0, .06), (.62, .06)], 'P_Bright', 20)
    for z0, z1, h in ((.165, .215, -.075), (.235, .285, .0)): g.ring((0, 0, z0), (0, 0, 1), .05, .2, .05, 'P_Steel', 32); g.lathe((0, 0, z0 + h if h else z1 - .005), (0, 0, 1), [(0, .098), (.012, .11), (.08, .11)], 'P_Steel', 24)
    g.lathe((0, 0, .21), (0, 0, 1), [(0, .17), (.03, .17)], 'P_Black', 24); g.bolts((0, 0, .285), (0, 0, 1), .16, 8, .016, .026, 'P_Bright'); g.lathe((0, 0, .5), (0, 0, 1), [(0, .2), (.02, .24), (.08, .44), (.12, .47), (1.12, .47), (1.16, .45)], B, 40)
    for i in range(36):
        a = i * 10
        if 60 <= a <= 120 or 236 <= a <= 304: continue
        g.T = rot('Z', a - 90); g.box((-.0095, .455, .66), (.0095, .56, 1.6), B, .004)
    g.T = Matrix.Identity(4); g.ring((0, 0, .6), (0, 0, 1), .3, .575, .06, B, 40); g.ring((0, 0, 1.58), (0, 0, 1), .3, .575, .045, B, 40); g.lathe((0, 0, 1.62), (0, 0, 1), [(0, .555), (.2, .555), (.25, .5), (.25, .43), (.22, .43)], B, 40, (True, False)); g.lathe((0, 0, 1.845), (0, 0, 1), [(0, .43), (.001, .02)], 'P_FanBack', 32, (False, True))
    for q in (.12, .2, .28, .36): g.ring((0, 0, 1.848), (0, 0, 1), q, q + .022, .018, 'P_FanBar', 32, .003)
    for a in range(0, 180, 45): g.T = rot('Z', a); g.box((-.43, -.012, 1.85), (.43, .012, 1.862 + a * 2e-5), B, .003)
    g.T = Matrix.Identity(4); g.box((-.19, .44, .82), (.19, .73, 1.24), B, .02); g.box((-.205, .73, .8), (.205, .765, 1.26), 'P_Yellow', .012); g.sweep([(.19, .58, 1.03), (.3, .58, 1.03), (.36, .5, 1.03), (.5, .1, 1.03), (.55, -.5, 1.03), (.55, -1.14, 1.03)], .032, 'P_Black', 10); g.lathe((.18, .58, 1.03), (1, 0, 0), [(0, .05), (.07, .05)], 'P_Steel', 8)
    g.ring((0, .56, 1.4), (1, 0, 0), .03, .062, .03, 'P_Steel', 16)
    for s in (-1, 1):
        for z in (.72, 1.36): g.box((s * .2, -.62, z), (s * .52, -.38, z + .16), B, .015)
    g.box((-.56, -.67, .6), (.56, -.61, 1.62), I, .01); [g.box((s * .5, -1.18, .62), (s * .38, -.67, 1.6), I, .012) for s in (-1, 1)]; g.box((-.38, -1.0, .7), (.38, -.94, 1.5), I, .008); g.bolts((0, -.38, .8), (0, 1, 0), .42, 2, .024, .035, 'P_Steel'); g.bolts((0, -.38, 1.44), (0, 1, 0), .42, 2, .024, .035, 'P_Steel')
    # 聯軸器護弧：只罩上緣，軸與法蘭看得到
    P = [(.3 * math.cos(a), .3 * math.sin(a)) for a in np.linspace(math.radians(-5), math.radians(185), 15)]; vs = [V((x * k, y * k, z)) for k in (1, .955) for z in (.05, .13) for x, y in P]; n = 15
    for zz in (0, .28): g.add([v + V((0, 0, zz)) for v in vs], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1) for i in range(n - 1)] + [(i, 2 * n + i, 2 * n + i + 1, i + 1) for i in range(n - 1)] + [(n + i, n + i + 1, 3 * n + i + 1, 3 * n + i) for i in range(n - 1)] + [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)], 'P_Yellow')
    for s in (-1, 1): g.box((s * .285, -1.18, .06), (s * .3, 0, .12), 'P_Yellow', .003); g.box((s * .285, -1.18, .34), (s * .3, 0, .4), 'P_Yellow', .003)
    return g
def skid():
    """連續基座、維修背板、中央檢修櫃與外框。外緣剛好是 8 × 5 × 3.2。"""
    g = G(); C, T, D_, I, Y = 'P_Concrete', 'P_Teal', 'P_TealDark', 'P_Iron', 'P_Yellow'; g.box((.02, -.02, .02), (7.98, .6, 4.98), C, .03)
    for a, b in (((0, .5, 4.9), (8, .62, 5)), ((0, .5, 0), (8, .62, .1)), ((0, .5, .1), (.1, .62, 4.9)), ((7.9, .5, .1), (8, .62, 4.9))): g.box(a, b, Y, .012)
    for x in (2.02, 5.98):
        for s in (-1, 1): g.box((x + s * .3, .58, 1.45), (x + s * .82, .72, 4.72), D_, .015)
        for z in (1.5, 3.1, 4.5): g.box((x - .8, .59, z), (x + .8, .7, z + .14), D_, .01)
    g.box((.06, .6, .12), (7.94, 3.12, 1.3), D_, .02); g.box((0, 3.08, 0), (8, 3.2, 1.36), T, .02)
    for i in range(4):  # 北面維修門：百葉、鉸鏈、磨亮的把手
        x0 = .14 + i * 1.94; x1 = x0 + 1.88; g.box((x0, .72, .06), (x1, 3.0, .14), T, .012)
        for j in range(7): g.T = tr(0, 1.05 + j * .085, .05) @ rot('X', -28); g.box((x0 + .3, -.004, -.02), (x1 - .3, .05, .012), T, .003)
        g.T = Matrix.Identity(4); g.box((x0 + .26, 2.25, .05), (x1 - .26, 2.75, .075), T, .006); h = x1 - .14 if i % 2 == 0 else x0 + .14; g.box((h - .03, 1.75, .03), (h + .03, 2.05, .062), 'P_Grip', .008); k = x0 + .03 if i % 2 == 0 else x1 - .03
        for y in (.95, 2.7): g.lathe((k, y, .05), (0, 1, 0), [(0, .02), (.16, .02)], I, 8)
    for x in (.0, 7.8):  # 側面：角柱與橫桿
        g.box((x, .62, 4.8), (x + .2, 3.2, 5), D_, .015); g.box((x + (.0 if x else 0), 2.98, 1.36), (x + .2, 3.2, 4.8), D_, .015); g.box((x + .05, 1.52, 1.3), (x + .15, 1.62, 4.8), Y, .012)
    g.box((.2, 2.98, 4.8), (3.36, 3.2, 5), D_, .015); g.box((4.64, 2.98, 4.8), (7.8, 3.2, 5), D_, .015); g.box((3.4, .6, 1.3), (4.6, 3.2, 4.93), D_, .02)
    for s, x in ((-1, 3.4), (1, 4.6)):  # 中央櫃兩側的管口與百葉
        for z in (1.75, 2.55, 3.35, 4.1): g.box((x, 1.1, z), (x + s * .03, 2.6, z + .6), T, .01)
        for z in (2.05, 3.65): [g.box((x + s * .02, 2.0 + j * .07, z - .2), (x + s * .05, 2.03 + j * .07, z + .2), T, .004) for j in range(6)]
    for x in (2.02, 5.98): g.lathe((x, AY, 1.28), (0, 0, 1), [(0, .52), (.06, .52), (.1, .4), (.4, .34)], T, 32, (False, True)); g.ring((x, AY, 1.3), (0, 0, 1), .3, .6, .05, I, 32); g.bolts((x, AY, 1.35), (0, 0, 1), .54, 12, .022, .028, 'P_Steel'); g.ring((x + .81, AY + .94, 1.29), (0, 0, 1), .1, .385, .05, I, 28)
    for x in (.62, 7.38):  # 冷卻水細管與新換的亮管箍
        g.sweep([(x, .62, 1.52), (x, 2.55, 1.52), (x, 2.68, 1.48), (x, 2.72, 1.28)], .055, I, 12)
        for y in (1.0, 1.75, 2.45): g.ring((x, y, 1.52), (0, 1, 0), .04, .078, .07, 'P_Bright', 18); g.box((x + .06, y + .012, 1.49), (x + .125, y + .058, 1.55), 'P_Bright', .006)
    return g
def cover(cream):
    """中央櫃前護罩：西側原裝、東側換過米色；外形結構相同。原點在櫃前中心地面。"""
    g = G(); c = 'P_Cream' if cream else 'P_Teal'; g.box((-.62, .7, -.07), (.62, 3.12, -.022), c, .016); g.box((-.5, 1.72, -.03), (.5, 2.98, -.008), c, .01)
    for j in range(6): g.box((-.42, .92 + j * .1, -.028), (.42, .965 + j * .1, -.006), c, .006)
    for x in (-.56, .56):
        for y in (.8, 1.55, 2.3, 3.03): g.lathe((x, y, -.024), (0, 0, 1), [(0, .02), (.012, .02), (.016, .015)], 'P_Bright' if cream else 'P_Steel', 6, (False, True))
    for s in (-1, 1): g.sweep([(s * .3 - .09, 1.6, -.03), (s * .3 - .09, 1.6, -.008), (s * .3 + .09, 1.6, -.008), (s * .3 + .09, 1.6, -.03)], .0075, 'P_Grip', 8)
    return g
def pumps():
    objs = {}
    for k, (grp, r) in enumerate(zip(('Pump_West', 'Pump_East'), FIELD['wall'])):
        x, z = r[0], r[1]; GRP[grp].location = conv((x, 0, z)); L = lambda n, fn, loc: objs.setdefault(n, None) or objs.__setitem__(n, put(fn(), f'{grp}_{n}', grp, loc)) if objs.get(n) is None else place(f'{grp}_{n}', objs[n].data, COL, GRP[grp], loc)
        L('Skid', skid, (0, 0, 0))
        for i, px in enumerate((2.02, 5.98)):
            for n, fn, loc in (('Volute', volute, (px, AY, 1.98)), ('Motor', motor, (px, AY, 2.78))):
                if objs.get(n) is None: objs[n] = put(fn(), f'{grp}_{n}_{i}', grp, loc)
                else: place(f'{grp}_{n}_{i}', objs[n].data, COL, GRP[grp], loc)
        objs['Cover%d' % k] = put(cover(k), f'{grp}_Cover', grp, (4, 0, 5)); g = G(); g.text(str(k + 1), (4, 2.34, 4.994), 1.0, 'M_Black' if k else 'M_Cream', d=.004, bold=.035); put(g, f'{grp}_Number', grp)
    atlas('Machine', [objs['Volute'], objs['Motor']], AP, TEX, SPP); repair(objs['Skid'], 5, 4, size=(.5, .9)); atlas('Skid', [objs['Skid'], objs['Cover0'], objs['Cover1']], AP, TEX, SPP)

# ================= 槽蓋箱、錶、出口、吊車、值班角 =================
def low_box():
    g = G(); C, T, S = 'P_Concrete', 'P_TealDark', 'P_Steel'; g.box((.03, -.02, .03), (4.97, .8, 1.97), C, .03)
    for i in range(5): g.box((.42 + i * .86, .22, 0.0), (1.06 + i * .86, .58, .06), T, .012); g.box((.42 + i * .86, .22, 1.94), (1.06 + i * .86, .58, 2), T, .012)
    for a, b in (((0, .74, 0), (5, .9, .1)), ((0, .74, 1.9), (5, .9, 2)), ((0, .74, .1), (.1, .9, 1.9)), ((4.9, .74, .1), (5, .9, 1.9))): g.box(a, b, 'P_Yellow', .014)
    g.box((.08, .78, .08), (4.92, .87, 1.92), 'P_Black', 0)
    for i in range(3):
        x0 = .13 + i * 1.59; x1 = x0 + 1.56; pk = [(x0 + .78, .42), (x0 + .78, 1.58)]; us = sorted({x0, x1, x0 + .6, x0 + .96}); vs = sorted({.13, 1.87, .3, .54, 1.46, 1.7}); inn = lambda u, v: abs(u - x0 - .78) < .18 and (.3 < 2 - v < .54 or 1.46 < 2 - v < 1.7)
        g.sheet((0, .944, 2), (1, 0, 0), (0, 0, -1), us, vs, inn, T, .07, None, 'P_Grip')
        for cx, cz in pk: g.add([V((cx - .18, .905, cz + .12)), V((cx + .18, .905, cz + .12)), V((cx + .18, .905, cz - .12)), V((cx - .18, .905, cz - .12))], [(0, 1, 2, 3)], 'P_Black', False); g.sweep([(cx + .13 * math.cos(a), .93, cz + .085 * math.sin(a)) for a in np.linspace(0, math.tau, 17)[:-1]], .012, 'P_Bright', 8, closed=True); g.box((cx - .025, .905, cz - .115), (cx + .025, .945, cz - .07), S, .005)
        for u in (x0 + .16, x1 - .16):
            for v in (.8, 1.0, 1.2): g.box((u - .09, .945, v - .012), (u + .09, .9499, v + .012), T, 0)
    return g
def gauge():
    """錶心為原點，面朝 +z；直徑 2.4 m。零點在左下，刻度 270 度。"""
    g = G(); g.lathe((0, 0, -.46), (0, 0, 1), [(0, 1.3), (.36, 1.3), (.385, 1.27), (.385, 1.18)], 'P_TealDark', 72, (True, False)); g.ring((0, 0, -.21), (0, 0, 1), 1.2, 1.285, .2, 'P_Black', 72); g.bolts((0, 0, -.08), (0, 0, 1), 1.345, 12, .02, .03, 'P_Steel'); g.ring((0, 0, -.12), (0, 0, 1), 1.25, 1.4, .045, 'P_TealDark', 72); [g.box((s * 1.0, -1.55, -.48), (s * 1.3, -1.0, -.3), 'P_TealDark', .02) for s in (-1, 1)]; g.sweep([(0, -1.25, -.3), (0, -1.75, -.3)], .09, 'P_TealDark', 16); g.ring((0, -1.6, -.3), (0, 1, 0), .06, .13, .08, 'P_Bright', 20); body = g
    f = G(); Z = -.2; f.lathe((0, 0, Z), (0, 0, 1), [(-.05, 1.215), (0, 1.215)], 'M_Cream', 72); pt = lambda a, r, z=Z + .003: V((math.cos(a) * r, math.sin(a) * r, z)); A = lambda v: math.radians(225 - 270 * v)
    def arc(v0, v1, r0, r1, n):
        for i in range(n): a, b = A(v0 + (v1 - v0) * i / n), A(v0 + (v1 - v0) * (i + 1) / n); f.add([pt(a, r0), pt(b, r0), pt(b, r1), pt(a, r1)], [(0, 3, 2, 1)] if False else [(0, 1, 2, 3)][::1], 'M_Black', False); q = f.f[-1]; nn = (f.v[q[1]] - f.v[q[0]]).cross(f.v[q[2]] - f.v[q[0]]); f.f[-1] = q if nn.z > 0 else tuple(reversed(q))
    arc(.034, 1, 1.085, 1.125, 64)  # 外圈在零點處斷開，留缺口
    for i in range(51):
        v = i / 50; M = i % 5 == 0; a = A(v); w = .027 if M else .009; r0 = .83 if M else .98; r1 = 1.125 if i else 1.0; t = V((-math.sin(a), math.cos(a), 0)) * w; f.add([pt(a, r0, Z + .005) - t, pt(a, r1, Z + .005) - t, pt(a, r1, Z + .005) + t, pt(a, r0, Z + .005) + t], [(0, 1, 2, 3)], 'M_Black', False)
    for i in range(0, 11, 2): f.text(str(i), tuple(pt(A(i / 10), .67, Z + .004)), .2, 'M_Black')
    f.text('流量', (0, -.42, Z + .004), .17, 'M_Black'); f.text('×100 m³/h', (0, -.62, Z + .004), .1, 'M_Black')
    n = G(); a0 = A(0); n.T = rot('Z', 225); k = [(-.3, .05), (-.24, .075), (-.05, .045), (.86, .02), (1.0, .004)]; P = [V((x, s * y, z)) for z in (-.137, -.125) for s in (1, -1) for x, y in (k if s == 1 else k[::-1])]; m = len(k) * 2; n.add(P, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [((i + 1) % m, i, m + i, m + (i + 1) % m) for i in range(m)], 'M_Needle'); n.lathe((0, 0, -.19), (0, 0, 1), [(0, .035), (.045, .035), (.05, .1), (.075, .1), (.085, .08)], 'M_Black', 24)
    gl = G(); gl.lathe((0, 0, -.045), (0, 0, 1), [(0, 1.205), (.0001, .02)], 'M_GaugeGlass', 72, (False, True)); at = (24, 5.5, -.02); GRP['Gauge'].location = conv(at)
    b = put(body, 'Gauge_Body', 'Gauge'); put(f, 'Gauge_Dial', 'Gauge'); nd = put(n, 'Pivot_Needle', 'Gauge'); nd.rotation_euler = (0, math.radians(270 * .16), 0); nd['note'] = '旋轉軸為本地 +Z（glTF）；單位旋轉＝零點，順時針 270 度為滿刻度'
    o = put(gl, 'Gauge_Glass', 'Gauge'); d = o.data.uv_layers['UVMap'].data
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; d[l.index].uv = (v.x / 2.42 + .5, v.z / 2.42 + .5)
    N = PX // 2; y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N - .5; r = np.hypot(x - .06, y + .045); rr = np.hypot(x, y); n_ = fbm(N, N, 6, 5, 71); ring = np.exp(-((r - .4) / .055) ** 2) * (.45 + .55 * n_); fine = (np.sin(r * 900 + n_ * 9) * .5 + .5) * ring; rim = step(.44, .5, rr); al = np.clip(.05 + ring * .26 + fine * .12 + rim * .16 + (n_ > .8) * .05, 0, .6); c = np.dstack([np.broadcast_to(rgb('#d5dedb'), (N, N, 3)), al]); rg = np.clip(.05 + ring * .6 + rim * .25, 0, 1)
    pbr('M_GaugeGlass', save(c, TEX + '/gaugeglass_base.png', 'sRGB'), save(np.dstack([np.ones_like(rg), rg, rg * 0]), TEX + '/gaugeglass_orm.jpg', 'x'), alpha='tex'); return b
def exit_door():
    """西南出口（西牆 z=40）：褪色橘框、頭頂一盞暖燈、門外短廊。原點在門中心地面。"""
    g = G(); O, T = 'P_Orange', 'P_TealDark'
    for s in (-1, 1): g.box((-.98, 0, s * 2.185), (-.03, 3.71, s * 2.62), O, .025); g.box((-.6, -.01, s * 2.1), (-.42, 3.7, s * 2.22), T, .012); g.box((-.05, .35, s * 2.29), (-.0, .75, s * 2.53), 'P_Yellow', .01); [g.bolts((-.03, y, s * 2.41), (1, 0, 0), .1, 4, .016, .02, 'P_Steel') for y in (.18, 1.9, 3.3)]
    g.box((-.985, 3.685, -2.63), (-.025, 4.24, 2.63), O, .025); g.box((-.06, 3.8, -2.3), (-.012, 4.14, 2.3), O, .012); [g.box((-.03, 3.86, z - .17), (.0, 4.08, z + .17), 'P_Cream', .006) for z in (-1.9, 1.9)]
    for s in (-1, 1): g.box((-3.52, 0, s * .02), (-3.45, 2.95, s * 1.5), T, .015); g.box((-3.46, .95, s * .12), (-3.41, 1.35, s * .17), 'P_Grip', .008); g.box((-3.455, 1.75, s * .4), (-3.44, 2.5, s * 1.1), 'P_Black', .006)
    at = (0, 0, FIELD['out'][1]); GRP['Exit'].location = conv(at); o = put(g, 'Exit_Frame', 'Exit'); h = G(); x0, x1 = -3.6, -.95
    h.box((x0 + .01, -.2, -2.205), (-.0, 0, 2.205), 'M_Concrete', 0); h.add([V((x0, 0, -2.2)), V((x0, 3.7, -2.2)), V((x1, 3.7, -2.2)), V((x1, 0, -2.2))], [(0, 3, 2, 1)], 'M_Tile', False); h.add([V((x0, 0, 2.2)), V((x0, 3.7, 2.2)), V((x1, 3.7, 2.2)), V((x1, 0, 2.2))], [(0, 1, 2, 3)], 'M_Tile', False)
    h.sheet((x0, 0, 2.2), (0, 0, -1), (0, 1, 0), [0, .7, 3.7, 4.4], [0, 2.95, 3.7], lambda u, v: .7 < u < 3.7 and v < 2.95, 'M_Tile', .2, 'M_Concrete', 'M_Concrete'); h.box((x0 - .19, 3.7, -2.39), (x1, 3.91, 2.39), 'M_Concrete', 0); [h.box((x0 - .2, -.21, s * 2.215), (x1, 3.9, s * 2.4), 'M_Concrete', 0) for s in (-1, 1)]; h.box((-3.63, -.19, -2.205), (-3.55, 2.9, 2.205), 'M_Concrete', 0); put(h, 'Exit_Corridor', 'Exit')
    l = G(); l.lathe((-.49, 4.98, 0), (1, 0, 0), [(0, .09), (.03, .09)], 'M_PaintTeal', 16); l.sweep([(-.47, 4.98, 0), (-.36, 5.06, 0), (-.27, 5.06, 0), (-.22, 5.0, 0), (-.22, 4.9, 0)], .018, 'M_PaintTeal', 8); l.lathe((-.22, 4.92, 0), (0, -1, 0), [(0, .04), (.08, .06), (.12, .19), (.24, .205)], 'M_PaintTeal', 24, (True, False)); l.lathe((-.22, 4.92, 0), (0, -1, 0), [(.24, .205), (.235, .198), (.13, .178), (.08, .008)], 'M_Cream', 24, (False, False)); l.lathe((-.22, 4.86, 0), (0, -1, 0), [(0, .03), (.05, .05), (.11, .065), (.16, .035)], 'M_LampWarm', 16); put(l, 'Exit_Lamp', 'Exit'); return o
def crane():
    F = 'M_PaintTeal'; g = G(); L = D + .6
    for a, b in (((-.13, 0, 0), (.13, .03, L)), ((-.13, .47, 0), (.13, .5, L)), ((-.012, .02, 0), (.012, .48, L)), ((-.03, .5, 0), (.03, .55, L))): g.box(a, b, F, 0)
    o = put(g, 'Crane_Runway_W', 'Crane', (-.24, 10.42, -.3)); place('Crane_Runway_E', o.data, COL, GRP['Crane'], (W + .24, 10.42, -.3)); z = 9.6; g = G()
    for s in (-1, 1): g.box((-.42, 10.98, z + s * .62 - .12), (W + .42, 11.72, z + s * .62 + .12), 'P_Yellow', .02); [g.box((x, 11.0, z + s * .74), (x + .06, 11.7, z + s * .765), 'P_Yellow', .006) for x in np.arange(2, W - 1, 4)]
    for x in (-.42, W + .06): g.box((x, 10.99, z - 1.0), (x + .36, 11.4, z + 1.0), 'P_TealDark', .02)
    b = put(g, 'Crane_Bridge', 'Crane'); tx = 8.4; g = G(); g.box((-.6, 0, -.86), (.6, .1, .86), 'P_TealDark', .012); g.lathe((-.42, .3, 0), (1, 0, 0), [(0, .2), (.84, .2)], 'P_Iron', 20); g.box((-.55, .1, -.6), (.55, .22, .6), 'P_Iron', .012); g.box((.48, .1, -.24), (.6, .24, .24), 'P_TealDark', .02); t = put(g, 'Crane_Trolley', 'Crane', (tx, 11.725, z)); g = G()
    for s in (-1, 1): g.sweep([(s * .1, .32, 0), (s * .1, 1.9, 0)], .011, 'P_Black', 6)
    g.box((-.17, -.02, -.1), (.17, .34, .1), 'P_Yellow', .03); g.lathe((-.13, .2, 0), (1, 0, 0), [(0, .13), (.26, .13)], 'P_Iron', 20); g.lathe((0, -.02, 0), (0, -1, 0), [(0, .05), (.12, .045)], 'P_Steel', 12); H = [(0, -.12, 0)] + [(.13 * math.sin(a) + .0, -.32 + .13 * math.cos(a), 0) for a in np.linspace(math.radians(20), math.radians(265), 13)]; g.sweep(H, [.034, .04] + [.043] * 6 + [.04, .036, .03, .026, .02, .012], 'P_Grip', 10); k = put(g, 'Crane_Hook', 'Crane', (tx, 10.0, z)); return [b, t, k]
def details():
    """北牆管線與值班角，全部縮在界外 0.5 m 的牆退縮內。"""
    g = G(); z = -.27; S, T = 'M_Steel', 'M_PaintTeal'; runs = ((3.65, .13, T, 0, 48), (3.98, .09, S, 0, 48), (.62, .15, T, 0, 17.8), (.62, .15, T, 30.2, 48))
    for y, r, m, a, b in runs: g.sweep([(a - .3 if a == 0 else a, y, z), (b + .3 if b == 48 else b, y, z)], r, m, 16)
    for x0, x1 in ((17.8, 17.8), (30.2, 30.2)): g.sweep([(x0, .62, z), (x0, 3.65, z)], .15, T, 16); g.ring((x0, 1.6, z), (0, 1, 0), .1, .24, .05, T, 24); g.ring((x0, 1.655, z), (0, 1, 0), .1, .24, .05, T, 24); g.bolts((x0, 1.705, z), (0, 1, 0), .2, 8, .016, .02, 'M_SteelBright')
    new = {7.2, 16.4, 22.6, 25.4, 33.6}
    for x in (2.4, 4.8, 7.2, 12, 14.2, 16.4, 21.0, 22.6, 25.4, 27, 31.4, 33.6, 36, 40.8, 43.2, 45.6):
        for y, r, m, a, b in runs:
            if a < x < b: c = 'M_SteelBright' if x in new and y > 3 else S; g.ring((x - .035, y, z), (1, 0, 0), r - .01, r + .02, .07, c, 20); g.box((x - .02, y + r + .01, z - .02), (x + .02, y + r + .07, z + .02), c, .005); g.box((x - .03, y - .03, -.5), (x + .03, y + .03, z - r + .01), S, .004)
    for x in (9.6 - 1.5, 38.4 + 1.5):  # 閥輪
        g.sweep([(x, .62, z), (x, .62, -.1)], .05, S, 10); R = .17; g.sweep([(x + R * math.cos(a), .62 + R * math.sin(a), -.07) for a in np.linspace(0, math.tau, 25)[:-1]], .016, 'M_Yellow', 8, closed=True); [g.sweep([(x - R * math.cos(a), .62 - R * math.sin(a), -.07), (x + R * math.cos(a), .62 + R * math.sin(a), -.07)], .011, 'M_Yellow', 6) for a in (0, math.pi / 3, 2 * math.pi / 3)]
    put(g, 'North_Pipes', 'Details'); g = G(); x = 21.0  # 值班角：擱板、日誌、搪瓷杯、班表、掛鉤
    g.box((x - .6, 1.02, -.5), (x + .6, 1.06, -.08), 'M_Wood', .008); [g.box((x + s * .45 - .02, .8, -.5), (x + s * .45 + .02, 1.02, -.16), T, .004) for s in (-1, 1)]; g.T = tr(x - .2, 1.06, -.28) @ rot('Y', 8); g.box((-.15, 0, -.1), (.15, .03, .1), 'M_Black', .004); g.box((-.143, .004, -.094), (.147, .026, .097), 'M_Cream', .002); g.T = Matrix.Identity(4); g.sweep([(x + .02, 1.068, -.2), (x + .17, 1.068, -.25)], .005, 'M_Yellow', 6)
    g.lathe((x + .36, 1.06, -.27), (0, 1, 0), [(0, .038), (.004, .042), (.09, .044)], 'M_Cream', 20, (True, False)); g.lathe((x + .36, 1.06, -.27), (0, 1, 0), [(.09, .041), (.075, .0405)], 'M_Black', 20, (False, True)); g.sweep([(x + .402, 1.13, -.27), (x + .432, 1.125, -.27), (x + .432, 1.09, -.27), (x + .402, 1.08, -.27)], .005, 'M_Cream', 6)
    g.box((x - .42, 1.5, -.5), (x + .1, 2.2, -.47), 'M_Wood', .006); g.box((x - .37, 1.56, -.472), (x + .05, 2.12, -.466), 'M_Cream', 0); g.text('值班表', (x - .16, 2.05, -.464), .07, 'M_Black', d=.002); [g.box((x - .33, 1.62 + i * .052, -.468), (x + .01, 1.624 + i * .052, -.463), 'M_Black', 0) for i in range(7)]; [g.box((x + .3 + i * .16, 1.92, -.5), (x + .33 + i * .16, 1.95, -.44), 'M_SteelBright', .004) for i in range(2)]; g.ring((x + .315, 1.78, -.45), (0, 0, 1), .05, .062, .008, 'M_SteelBright', 16, .002); [g.box((x + .3 + i * .02, 1.66, -.449 + i * .003), (x + .312 + i * .02, 1.73, -.446 + i * .003), 'M_Steel', 0) for i in range(3)]; put(g, 'Duty_Corner', 'Details')
    g = G()  # 東西牆：配電箱、直管、線管
    for s, X in ((1, -FACE), (-1, W + FACE)):
        for zc in (10.8, 25.2):
            g.box((X, 1.1, zc - .42), (X + s * .3, 2.5, zc + .42), T, .02); g.box((X + s * .3, 1.18, zc - .36), (X + s * .32, 2.42, zc + .36), T, .008); g.box((X + s * .32, 1.72, zc + .22), (X + s * .345, 1.92, zc + .26), 'M_SteelBright', .005); g.box((X + s * .32, 2.12, zc - .25), (X + s * .324, 2.3, zc + .02), 'M_Cream', 0)
            for k in (-.2, 0, .2): g.sweep([(X + s * .12, 2.5, zc + k), (X + s * .12, 7.0, zc + k)], .03, S, 8); [g.box((X, y, zc + k - .05), (X + s * .16, y + .03, zc + k + .05), S, .004) for y in (3.6, 5.2, 6.7)]
        for zc in (18.0, 32.4, 4.0): g.sweep([(X + s * .2, .1, zc), (X + s * .2, 11.8, zc)], .1, T, 14); [g.ring((X + s * .2, y, zc), (0, 1, 0), .08, .13, .06, 'M_SteelBright' if (y, zc) in ((1.7, 18.0), (4.1, 32.4)) else S, 18) for y in (1.7, 4.1, 6.5, 9)]
    put(g, 'Side_Services', 'Details')

def materials():
    floor_textures(); tile_textures(); surf('M_Plaster', '#9aa39c', .1, 100, 61, .85, .002, '#6f7a74', streaks=.2); surf('M_Concrete', '#83867f', .12, 170, 81, .82, .002, '#5d625d'); surf('M_PaintTeal', '#4a6463', .1, 512, 91, .5, .0005, '#4a4436', chip='#6f6a5a'); surf('M_Steel', '#868d8c', .1, 680, 101, .42, .0004, '#5b4c3e', metal=.9)
    pbr('M_SteelBright', color='#ccd2d0', rough=.22, metal=1.); pbr('M_Black', color='#161b1c', rough=.55); pbr('M_Cream', color='#dcd8c8', rough=.5); pbr('M_Yellow', color=YEL, rough=.45); pbr('M_Needle', color='#b23a2c', rough=.4); pbr('M_Wood', color='#7a5f43', rough=.7); pbr('M_LampOff', color='#8d908a', rough=.25); pbr('M_LampWarm', color='#ffe0b0', rough=.4, emit=('#ffc37a', 6.)); pbr('M_WindowGlass', color='#93a7b2', rough=.35, alpha=.42, double=True)
def main():
    materials(); proc_mats(); floor_mesh(); walls(); roof(); pumps()
    r = FIELD['low']; a = put(low_box(), 'Low_Cover_South', 'Low_Covers', (r[0][0], 0, r[0][1])); place('Low_Cover_North', a.data, COL, GRP['Low_Covers'], (r[1][0], 0, r[1][1])); details(); atlas('Props', [a, gauge(), exit_door(), *crane()], AP, TEX, SPP)
    # 生活小景與換裝補片
    from stage import Stage, DEFS, procs; from life import furnish; import types
    procs(only=('P_Seam', 'P_YellowDull', 'P_TealLight', 'P_Cloth', 'P_Rust', 'P_Clay', 'P_Leaf', 'P_LeafLight', 'P_Denim', 'P_Paper', 'P_RedDull', 'P_Bamboo', 'P_Grey', 'P_Rubber'))
    st = types.SimpleNamespace(col=COL, W=W, D=D, put=lambda g, n, gr, loc: put(g, n, gr, loc), inst=lambda n, o, gr, loc, ry: place(n, o.data, COL, GRP[gr], loc, ry)); st.side = types.MethodType(Stage.side, st)
    st.spec = {}; furnish(st, ['tea', 'pipe', 'work', 'rest', 'plants', 'parts', 'wash', 'notice', 'ride', 'store'], seed=3, limit=13, keep=(FIELD['out'], (24, 46))); json.dump(st.spec['life'], open(os.path.join(HERE, 'life.json'), 'w'))
    for m in list(bpy.data.materials):
        if not m.users and m.name.startswith(('M_', 'P_')): bpy.data.materials.remove(m)
    from coplanar import separate; [paint(o) for o in COL.objects if o.type == 'MESH']; [separate(m) for m in {o.data.name: o.data for o in COL.objects if o.type == 'MESH'}.values()]
    from coplanar import separate_scene; separate_scene(list(COL.objects))
    for o in bpy.data.objects: o.select_set(o.name in COL.objects)
    glb = os.path.join(HERE, 'pump.glb'); bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='AUTO', export_animations=False, export_cameras=False, export_lights=False, export_vertex_color='MATERIAL', export_tangents=False, export_extras=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'pump.blend'), compress=True, copy=MINE); print('GLB', os.path.getsize(glb) / 1e6, 'MB', flush=True)
if __name__ == '__main__': main()
