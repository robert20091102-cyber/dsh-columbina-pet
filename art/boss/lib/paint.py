"""手繪筆觸貼圖與標準 PBR 材質。底色貼圖只有中性明暗，顏色來自頂點色；沒有投影、發光或角色倒影。"""
import math, os, glob
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo
from geo import lin, smooth
def font(size):
    global _F
    try: return ImageFont.truetype(_F, size)
    except NameError: pass
    p = os.environ.get('CJK_FONT')
    if not p:   # Blender 內附的 Noto Sans CJK
        from fontTools.ttLib import TTFont
        src = glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/fonts/Noto Sans CJK*'))[0]; p = os.path.join(bpy.app.tempdir, 'cjk.otf'); f = TTFont(src); f.flavor = None; f.save(p)
    _F = p; return ImageFont.truetype(_F, size)
# ---------- 雜訊與筆觸（皆可拼貼） ----------
def fbm(N, p, octv, seed, sx=1, amp=.55):
    r = np.random.default_rng(seed); o = np.zeros((N, N), np.float32); a = 1.; tot = 0.
    for k in range(octv):
        ph, pw = min(N, p * 2 ** k), min(N, max(1, int(p * 2 ** k * sx))); g = r.random((ph, pw), np.float32); y = np.arange(N) * ph / N; x = np.arange(N) * pw / N; j = y.astype(int); i = x.astype(int); fy = (y - j)[:, None]; fx = (x - i)[None]; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx); A = g[j][:, i]; B = g[j][:, (i + 1) % pw]; C = g[(j + 1) % ph][:, i]; D = g[(j + 1) % ph][:, (i + 1) % pw]; o += a * ((A * (1 - fx) + B * fx) * (1 - fy) + (C * (1 - fx) + D * fx) * fy); tot += a; a *= amp
    return np.clip((o / tot - .5) * 1.7 + .5, 0, 1)
def strokes(N, n, seed, ln=(.12, .35), wd=(.02, .05), ang=(90, 12), depth=.06):
    """平頭筆的筆觸：每筆有乾刷的細條與稍深的收邊，回傳以 0 為中心的明暗。"""
    r = np.random.default_rng(seed); A = np.zeros((N, N), np.float32); yy = np.arange(N)
    for _ in range(n):
        L = r.uniform(*ln) * N; W = r.uniform(*wd) * N; a = math.radians(r.normal(*ang)); cx, cy = r.random(2) * N; v = r.normal(0, depth); R = int(L / 2 + W) + 2; y, x = np.mgrid[-R:R, -R:R].astype(np.float32); u = x * math.cos(a) + y * math.sin(a); w = -x * math.sin(a) + y * math.cos(a)
        br = np.interp(w.ravel(), np.linspace(-W, W, 24), r.random(24)).reshape(w.shape); e = np.clip((L / 2 * (.72 + .28 * br) - np.abs(u)) / (W * .35), 0, 1) * np.clip((W / 2 - np.abs(w)) / (W * .12 + .6), 0, 1); m = e * (.55 + .45 * smooth(.2, .6, br)); iy = (np.arange(-R, R) + int(cy)) % N; ix = (np.arange(-R, R) + int(cx)) % N; q = np.ix_(iy, ix)
        if 2 * R <= N: A[q] = A[q] * (1 - m * .65) + v * m
    return A
def normal(h, px): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * px / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * px / 2; n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
class Tex:
    def __init__(s, folder): s.dir = folder; os.makedirs(folder, exist_ok=True)
    def save(s, name, a, space='sRGB', q=90):
        """寫檔後載入並內嵌。已有同名檔就直接沿用（多段同時建模時內容一致）。"""
        s.write(name, a, q); return s.load(name, space)
    def load(s, name, space='sRGB'): p = next(q for q in (os.path.join(s.dir, name + e) for e in ('.jpg', '.png')) if os.path.exists(q)); im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = 'sRGB' if space == 'sRGB' else 'Non-Color'; im.name = 'T_' + name; im.pack(); return im
    def write(s, name, a, q=90):
        a = np.clip(a, 0, 1); a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a; ext = '.png' if a.shape[2] == 4 else '.jpg'; p = os.path.join(s.dir, name + ext)
        t = p + f'.{os.getpid()}{ext}'; im = Image.fromarray((a * 255 + .5).astype(np.uint8)); im.save(t, quality=q) if ext == '.jpg' else im.save(t, optimize=True); os.replace(t, p)
def material(name, base=None, nrm=None, rough=.6, metal=0., alpha=None, double=False, emit=None, unlit=False, nstr=1., color=None, cut=False, orm=None, rk=1.):
    """節點接法可直接對應 glTF 2.0 標準材質：底色貼圖 × 頂點色。"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; out = N('ShaderNodeOutputMaterial'); vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'; c = vc.outputs[0]; t = None
    if base: t = N('ShaderNodeTexImage'); t.image = base; x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(t.outputs[0], x.inputs[6]); L(c, x.inputs[7]); c = x.outputs[2]
    m.use_backface_culling = not double
    if unlit: b = N('ShaderNodeBackground'); L(c, b.inputs[0]); L(b.outputs[0], out.inputs[0]); return m
    b = N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if alpha == 'tex':
        if cut: q = N('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = .5; L(t.outputs[1], q.inputs[0]); L(q.outputs[0], b.inputs['Alpha'])
        else: L(t.outputs[1], b.inputs['Alpha'])
    elif alpha: b.inputs['Alpha'].default_value = alpha
    if alpha: m.surface_render_method = 'DITHERED' if cut else 'BLENDED'
    if orm:   # 遮蔽 R、粗糙 G、金屬 B：glTF 標準排法，換成三渲二著色器時也讀同一張
        o = N('ShaderNodeTexImage'); o.image = orm; q = N('ShaderNodeSeparateColor'); L(o.outputs[0], q.inputs[0]); L(q.outputs[2], b.inputs['Metallic']); g = bpy.data.node_groups.get('glTF Material Output')
        if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', socket_type='NodeSocketFloat')
        gn = N('ShaderNodeGroup'); gn.node_tree = g; L(q.outputs[0], gn.inputs[0]); k = q.outputs[1]
        if rk != 1: z = N('ShaderNodeMath'); z.operation = 'MULTIPLY'; z.inputs[1].default_value = rk; L(k, z.inputs[0]); k = z.outputs[0]
        L(k, b.inputs['Roughness'])
    if nrm: n = N('ShaderNodeTexImage'); n.image = nrm; q = N('ShaderNodeNormalMap'); q.inputs[0].default_value = nstr; L(n.outputs[0], q.inputs[1]); L(q.outputs[0], b.inputs['Normal'])
    if emit: L(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
# ---------- 各種底材：每種回傳 底色、高度（像素）、粗糙、金屬。底色是中性明暗加一點冷暖，平均約 .92 ----------
from scipy import ndimage
gb = lambda a, s: ndimage.gaussian_filter(a.astype(np.float32), s, mode='wrap')
def unit(a): a = a - a.mean(); return a / max(1e-6, np.abs(a).max())
def cells(N, n, seed):
    """可拼貼的 Voronoi：最近距離、第二近距離（像素）與格編號。"""
    from scipy.spatial import cKDTree; r = np.random.default_rng(seed); P = r.random((n, 2)) * N; y, x = np.mgrid[0:N, 0:N]; d, i = cKDTree(P, boxsize=N).query(np.column_stack([x.ravel() + .25, y.ravel() + .25]), k=2); return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), i[:, 0].reshape(N, N)
def scratches(N, groups, seed, ln=(.04, .16), ang=(0, 180), w=1, per=(3, 9)):
    """成束的細刮痕：同一次碰撞留下的線方向相近，束與束之間留白。"""
    r = np.random.default_rng(seed); im = Image.new('L', (N * 3, N * 3), 0); d = ImageDraw.Draw(im)
    for _ in range(groups):
        cx, cy = r.random(2) * N; a = math.radians(r.uniform(*ang)); L = r.uniform(*ln) * N
        for _ in range(r.integers(*per)):
            o = r.normal(0, N * .012, 2); l = L * r.uniform(.3, 1); q = a + r.normal(0, .05); v = int(r.uniform(90, 255)); p = (cx + o[0], cy + o[1]); e = (p[0] + math.cos(q) * l, p[1] + math.sin(q) * l); m = ((p[0] + e[0]) / 2 + r.normal(0, l * .02), (p[1] + e[1]) / 2 + r.normal(0, l * .02))
            for i in range(3):
                for j in range(3): d.line([(p[0] + i * N, p[1] + j * N), (m[0] + i * N, m[1] + j * N), (e[0] + i * N, e[1] + j * N)], fill=v, width=w)
    a = np.asarray(im, np.float32) / 255; return np.maximum.reduce([a[i * N:(i + 1) * N, j * N:(j + 1) * N] for i in range(3) for j in range(3)])
def tone(a, w=0., k=.017):
    """灰階底色加冷暖：w 為正偏暖、為負偏冷。"""
    w = w * k; return np.stack([a * (1 + w), a, a * (1 - w)], -1)
def m_paint(N=1024):
    """烤漆：直刷筆觸、成束細刮痕、稀疏成群的掉漆小點。"""
    st = strokes(N, 240, 1, (.1, .3), (.05, .13), (62, 26), 1.); mac = fbm(N, 3, 3, 2); sc = scratches(N, 13, 3, (.03, .13), (-35, 35)); cl = smooth(.76, .92, fbm(N, 5, 3, 5)); cf = fbm(N, 70, 3, 6, 1.3, .7); ch = smooth(.66, .7, cf + (cl - .6) * .12) * smooth(.05, .3, cl); dr = smooth(.62, .85, fbm(N, 2, 4, 4, 14)) * smooth(.4, .75, fbm(N, 2, 2, 5))
    a = .945 + st * .02 + (mac - .5) * .075 - dr * .022 + sc * .05 - ch * .1; h = st * .16 + (fbm(N, 110, 2, 7) - .5) * .32 - gb(ch, .8) * 1.1 - sc * .5; return tone(a, (fbm(N, 2, 3, 8) - .5) * 2 + ch * 2), h, .5 + (mac - .5) * .2 + st * .07 + sc * .12 + ch * .3 + dr * .1, 0.
def m_metal(N=1024):
    """金屬：沿 U 的細拉絲、局部砂磨、分散的小片氧化。大塊鏽斑一格一個會排成格子，改由 Wear_ 痕跡各自擺放。"""
    r = np.random.default_rng(31); n = lambda s, q: unit(ndimage.gaussian_filter(r.random((N, N)).astype(np.float32), (s, q), mode='wrap')); br = n(.55, 46) * .6 + n(1.6, 120) * .5; mt = n(5, 90); ox = smooth(.6, .82, fbm(N, 16, 4, 33)) * smooth(.35, .75, fbm(N, 3, 2, 34)) * .55; sc = scratches(N, 16, 35, (.04, .2), (-14, 14)); st = strokes(N, 160, 36, (.2, .5), (.02, .07), (0, 4), 1.); f = n(.7, .7)
    a = .93 + br * .055 + st * .03 - (mt - .5) * .04 + sc * .06 - ox * .1; h = br * .75 + mt * f * .5 - sc * .5 - gb(ox, 1.2) * .6 * (.5 + f); return tone(a, ox * 1.6 - .2 + (fbm(N, 2, 2, 37) - .5)), h, .36 + br * .1 + (mt - .5) * .1 + ox * .36 + sc * .06, .82 - ox * .7
def m_conc(N=1024):
    """水泥：鏝刀大塊、修抹邊界、成群氣孔；留大片乾淨。"""
    st = strokes(N, 420, 11, (.08, .28), (.03, .09), (15, 55), 1.); f = fbm(N, 3, 5, 12, 1, .5); pa = smooth(.55, .562, f) * .5 + smooth(.4, .41, fbm(N, 2, 4, 14, 1, .5)) * .5; d, _, _ = cells(N, 900, 13); ph = np.clip(1 - d / 2.6, 0, 1) * smooth(.52, .7, fbm(N, 4, 3, 15)); g = fbm(N, 120, 2, 16) - .5
    a = .935 + st * .028 + (pa - .5) * .045 + (fbm(N, 4, 3, 17) - .5) * .05 + g * .025 - ph * .2; h = st * .55 + gb(pa, 1.2) * 1.3 + g * .7 - gb(ph, .6) * 2.6; return tone(a, (fbm(N, 2, 3, 18) - .5) * 1.8), h, .84 + g * .12 - (pa - .5) * .07 + st * .04, 0.
def m_deck(N=1024):
    """水泥／柏油地：低對比骨材、踩平的亮塊。戰鬥區看得出材質但不搶招式。"""
    d, _, i = cells(N, 26000, 21); j = np.random.default_rng(22).random(26000)[i]; wp = smooth(.42, .62, fbm(N, 3, 4, 23)); st = strokes(N, 520, 24, (.06, .2), (.02, .06), (20, 70), 1.); d2, _, _ = cells(N, 700, 25); pit = np.clip(1 - d2 / 3.2, 0, 1) * (1 - wp)
    a = .93 + (j - .5) * .05 * (1.15 - wp * .75) + (wp - .5) * .035 + st * .026 + (fbm(N, 4, 3, 26) - .5) * .05 - pit * .12; h = (1 - np.clip(d / 4, 0, 1)) * (.9 - wp * .6) + st * .3 - gb(pit, .7) * 2; return tone(a, (fbm(N, 2, 3, 27) - .5) * .9), h, .84 - wp * .05 + (j - .5) * .06, 0.
def m_plate(N=1024):
    """花紋鋼板：交錯的防滑凸條，凸處磨亮、凹處積灰。一格 2.4 m，凸條只靠法線與輕微明暗。"""
    k = 20; c = N / k; y, x = np.mgrid[0:N, 0:N].astype(np.float32); i, j = (x // c).astype(int), (y // c).astype(int); u, v = (x % c) / c - .5, (y % c) / c - .5; o = (i + j) % 2; p, q = np.where(o, u, v), np.where(o, v, u); e = 1 - np.hypot(np.maximum(np.abs(p) - .26, 0) / .13, q / .105); bar = smooth(0, .5, e); wr = smooth(.45, .65, fbm(N, 2, 4, 111)); f = fbm(N, 100, 2, 112) - .5; ox = smooth(.5, .9, fbm(N, 15, 4, 113)) * (1 - bar) * .4; sc = scratches(N, 12, 114, (.05, .2), (0, 180))
    a = .915 + bar * (.02 + .05 * wr) - (1 - bar) * .02 - ox * .09 + f * .03 + sc * .04 + strokes(N, 200, 115, (.1, .3), (.03, .08), (10, 60), .02); return tone(a, ox * 2.4 + (fbm(N, 2, 2, 116) - .5)), bar * 2. + f * .4 - sc * .4, .56 - bar * wr * .16 + ox * .28 + f * .1, .62 - ox * .5
def m_tile(N=1024):
    """瓷磚：25 cm 方磚、勾縫、逐塊色差，偶有換過的新磚與缺角。"""
    k = 8; c = N / k; r = np.random.default_rng(121); y, x = np.mgrid[0:N, 0:N].astype(np.float32); wob = (fbm(N, 6, 3, 122) - .5) * 2.4; i, j = (x // c).astype(int), (y // c).astype(int); u, v = x % c, y % c; e = np.minimum(np.minimum(u, c - u), np.minimum(v, c - v)) + wob * .6; J = r.random((k, k)); jt = J[j, i]; new = jt > .93; cr = np.hypot(np.minimum(u, c - u), np.minimum(v, c - v)); chip = (r.random((k, k)) > .86)[j, i] * smooth(13, 9, cr + wob * 4) if False else (r.random((k, k)) > .86)[j, i] * (1 - smooth(9, 13, cr + wob * 4)); g = 1 - smooth(1.6, 3.4, e); g = np.maximum(g, chip); tx, ty = (r.random((k, k)) - .5)[j, i], (r.random((k, k)) - .5)[j, i]
    a = .935 + (jt - .5) * .055 + new * .02 + strokes(N, 260, 123, (.08, .2), (.03, .07), (80, 20), .022) - (1 - smooth(4, 14, e)) * .015 - g * .1; h = smooth(1.2, 6, e) * 2.2 * (1 - chip) + (tx * u + ty * v) / c * 1.6; return tone(a, (r.random((k, k)) - .5)[j, i] * 1.6 + g * 1.2), h, .34 + (fbm(N, 4, 4, 124) - .5) * .22 + g * .5 - new * .06, 0.
def m_wood(N=1024):
    """木板：木紋沿 U，節疤繞行，磨白與受潮各據一方。"""
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; w = (fbm(N, 2, 3, 42, .5) - .5) * .07; kn = np.zeros((N, N), np.float32); r = np.random.default_rng(44); bend = np.zeros_like(kn)
    for _ in range(4): cx, cy = r.random(2); s = r.uniform(.012, .022); dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; q = np.hypot(dx * .45, dy) / s; kn += np.exp(-q * q); bend -= np.tanh(dy / s * 2) * s * .9 * np.exp(-(q / 2.2) ** 2)
    t = y + w + bend; ring = .5 + .5 * np.sin(math.tau * (t * 26 + 1.1 * np.sin(math.tau * t * 3) + .6 * np.sin(math.tau * t * 7))); ring = ring ** 2.2; fi = unit(ndimage.gaussian_filter(r.random((N, N)).astype(np.float32), (.7, 38), mode='wrap')); po = np.clip(fi * 1.8 - .75, 0, 1); fade = smooth(.5, .8, fbm(N, 7, 4, 45, 1)) * .7; wet = smooth(.55, .85, fbm(N, 7, 4, 46, 2)) * .7; st = strokes(N, 260, 43, (.2, .5), (.01, .04), (0, 2), 1.)
    a = .95 - ring * .1 + fi * .05 + st * .04 - po * .16 - kn * .28 + fade * .035 - wet * .07; h = -ring * .9 + fi * .5 - po * 1.6 - kn * .8; return tone(a, ring * 2.4 + kn * 4 - fade * .5 - wet * .5 + .3), h, .74 + ring * .05 + fade * .07 - wet * .1, 0.
def m_stone(N=1024):
    """石材：斧鑿大面、風化邊、淡色苔斑；不做滿版裂紋。"""
    d1, d2, i = cells(N, 60, 51); r = np.random.default_rng(52); gx, gy, jt = [(r.random(60) - .5)[i] for _ in range(3)]; y, x = np.mgrid[0:N, 0:N]; fac = unit(gb(gx * np.sin(x / N * math.tau * 2) + gy * np.sin(y / N * math.tau * 2) + jt, 3)); st = strokes(N, 520, 53, (.05, .16), (.03, .08), (35, 65), 1.); f = fbm(N, 5, 6, 54, 1, .62) - .5; ly = smooth(.7, .76, fbm(N, 6, 5, 55, 1, .6)) * smooth(.5, .65, fbm(N, 2, 2, 56)); q3, _, _ = cells(N, 420, 57); pit = np.clip(1 - q3 / (3 + 5 * fbm(N, 30, 2, 58)), 0, 1) * smooth(.5, .7, fbm(N, 3, 2, 59))
    a = .925 + fac * .04 + st * .035 + f * .07 + ly * .04 - pit * .12; h = fac * 6 + gb(st, .8) * 1.4 + gb(f, 1.) * 6 - pit * 2.2; return tone(a, f * 2.4 + ly * .6 + jt * .8), h, .86 + f * .1 - fac * .04, 0.
def m_cloth(N=512):
    """帆布：經緯編織、受力摺痕、磨白。"""
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); p = 8; wx, wy = np.abs(np.sin(x * math.pi / p)), np.abs(np.sin(y * math.pi / p)); o = ((x // p + y // p) % 2); yarn = np.where(o, wx * (.55 + .45 * wy), wy * (.55 + .45 * wx)); fo = np.abs(fbm(N, 2, 3, 62, 1.6) - .5); fold = 1 - smooth(0, .07, fo); big = fbm(N, 2, 2, 63); sl = np.random.default_rng(64).random((N // p, N // p))[(y // p).astype(int), (x // p).astype(int)]
    a = .9 + yarn * .05 + (sl - .5) * .03 + fold * .035 + (big - .5) * .07 + strokes(N, 120, 61, (.2, .5), (.04, .12), (80, 25), .03); return tone(a, (big - .5) * 1.6), yarn * 1.5 + big * 26 + gb(fold, 3) * 3.5, .95 - fold * .04, 0.
def t_leaf(N=512): return .86 + strokes(N, 900, 71, (.04, .1), (.03, .07), (50, 60), .12) + (fbm(N, 6, 3, 72) - .5) * .1
def t_snow(N=512): return .955 + strokes(N, 200, 81, (.2, .5), (.06, .14), (5, 12), .025) + (fbm(N, 3, 3, 82) - .5) * .03
def t_flow(N=512): return .9 + strokes(N, 260, 91, (.3, .5), (.012, .05), (0, 4), .05) + (fbm(N, 2, 3, 92, 3) - .5) * .06 + smooth(.72, .8, fbm(N, 5, 3, 93, 6)) * .05
def t_city(N=512):
    """遠景樓面，一格 3 m，共 4×4 格；窗色不受底色影響太多，用偏冷中性值。"""
    im = Image.new('RGB', (N, N), (232, 232, 228)); d = ImageDraw.Draw(im); r = np.random.default_rng(5); k = N // 4
    for i in range(4):
        for j in range(4):
            x, y = i * k, j * k; d.rectangle((x, y + k - 12, x + k, y + k - 1), fill=(206, 208, 206)); g = [(108, 124, 140), (92, 108, 126), (128, 142, 154), (150, 156, 156)][r.integers(0, 4)]; x0, x1 = x + 22, x + k - 22; d.rectangle((x0, y + 26, x1, y + 84), fill=g); d.polygon([(x0, y + 26), (x0 + 34, y + 26), (x0 + 6, y + 84), (x0, y + 84)], fill=tuple(min(255, c + 24) for c in g)); d.rectangle(((x0 + x1) // 2 - 2, y + 26, (x0 + x1) // 2 + 2, y + 84), fill=(214, 216, 214)); r.random() < .35 and d.rectangle((x0, y + 26, x1, y + 26 + int(r.integers(10, 40))), fill=(204, 198, 180)); r.random() < .3 and d.rectangle((x1 - 26, y + 90, x1 - 4, y + 106), fill=(190, 194, 192))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255; return a * (1 + strokes(N, 200, 6, (.1, .3), (.03, .08), (90, 10), .035))[..., None]
def sky(zen, hor, cloud, seed=3, W=1024, H=512, cover=.5, low=None, band=1.):
    """天空：上緣為天頂、下緣為地平線，左右可接。塊面雲、兩段明暗。"""
    n = lambda p, o, s, sx: np.concatenate([fbm(H, p, o, s, sx), fbm(H, p, o, s, sx)], 1)[:, :W]; v = np.linspace(0, 1, H)[:, None] * np.ones((1, W)); z, h, c = [np.array([int(q[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for q in (zen, hor, cloud)]; t = smooth(.1, .95, v)[..., None]; a = z * (1 - t) + h * t
    f = n(3, 6, seed, .55) + (n(9, 4, seed + 1, .6) - .5) * .22; g = f + .18 * np.sin(v * math.pi * 1.15) - (1 - cover) * .5 - .12; m = smooth(.47, .53, g) * smooth(.02, .2, v) * band; sh = smooth(.0, .12, np.roll(f, -14, 0) - f + .03); m2 = m * (.55 + .45 * smooth(.5, .62, g)); lo = np.array([int((low or hor)[i:i + 2], 16) / 255 for i in (1, 3, 5)]); cc = c * (1 - sh[..., None] * .5) + (lo * .5 + c * .5) * sh[..., None] * .5; cc = np.where(sh[..., None] > .5, c * .93 + lo * .05, c); a = a * (1 - m2[..., None] * .8) + cc * m2[..., None] * .8
    s2 = np.concatenate([strokes(H, 260, seed + 7, (.2, .5), (.03, .1), (0, 5), .02)] * 2, 1)[:, :W]; return np.clip(a + s2[..., None], 0, 1)
BASE512 = {'Metal', 'Wood', 'Stone', 'Plate', 'Tile'}   # 底色用 512；其餘 1024。法線一律 512
SPEC = dict(  # 名稱：貼圖函式, 每格公尺, 法線強度, ORM 尺寸
    Paint=(m_paint, 2.4, 1., 512), Conc=(m_conc, 3.2, 1., 512), Deck=(m_deck, 4., .8, 512), Plate=(m_plate, 2.4, 1., 512), Tile=(m_tile, 2., 1., 512), Metal=(m_metal, 1.4, .8, 512), Wood=(m_wood, 1.5, 1., 512), Stone=(m_stone, 2.6, 1., 512), Cloth=(m_cloth, .7, 1., 256))
FLAT = dict(Leaf=(t_leaf, 2., .85), Snow=(t_snow, 6., .8), Flow=(t_flow, 14., .2), City=(t_city, 12., .8))   # 遠景與植栽只用底色
ALIAS = dict(DeckWet=('Deck', .34), Rubber=('Paint', 1.75), Ceramic=('Tile', .8), Gloss=('Paint', .5), StoneWet=('Stone', .38), LeafD=('Leaf', 1.), Crag=('Stone', 1., 8.5), Bluff=('Stone', 1.1, 15.))   # 共用貼圖、只改粗糙倍率
def pbr(name, f, orm):
    """一種底材的三張貼圖。內容固定，放在共用資料夾並快取，九個場地用同一份。"""
    import hashlib, inspect; key = hashlib.md5((inspect.getsource(f) + inspect.getsource(strokes) + inspect.getsource(cells) + inspect.getsource(scratches) + str(orm) + str(name.capitalize() in BASE512) + inspect.getsource(pbr)).encode()).hexdigest()[:8]; T = Tex(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')); tag = os.path.join(T.dir, f'.{name}.{key}'); L = [(f'{name}_base', 'sRGB'), (f'{name}_normal', 'n'), (f'{name}_orm', 'n')]
    if not os.path.exists(tag):
        b, h, ro, me = f(); N = h.shape[0]; ao = np.clip(1 - np.clip(gb(h, 5) - h, 0, None) * .22, .45, 1); O = np.stack([ao, np.clip(ro, .08, 1) * np.ones_like(h), np.clip(me, 0, 1) * np.ones_like(h)], -1); b = b * (.75 + .25 * ao)[..., None]; k = N // orm; O = O.reshape(orm, k, orm, k, 3).mean((1, 3)); n = normal(h, 1.); q = 2 if name.capitalize() in BASE512 else 1; b = b.reshape(N // q, q, N // q, q, 3).mean((1, 3)); m = N // 512; n = n.reshape(512, m, 512, m, 3).mean((1, 3)) if m > 1 else n
        [T.write(q, a, 94) for (q, _), a in zip(L, (b, n, O))]; open(tag, 'w').close()
    return [T.load(q, sp) for q, sp in L]
def library(T, names, decals=None, skies=None, glass='Glass'):
    """只建立用得到的材質；ALIAS 共用貼圖不多佔記憶體。"""
    im = {}; names = list(dict.fromkeys(list(names) + ['Plate', 'Tile', 'Wood', 'Metal', 'Rubber', 'Cloth']))
    for n in names:
        b, k, *big = ALIAS.get(n, (n, 1.))
        if b in SPEC: f, tl, ns, orm = SPEC[b]; im[b] = im.get(b) or pbr(b.lower(), f, orm); material(n, im[b][0], im[b][1], orm=im[b][2], rk=k, nstr=ns, double=n == 'Cloth'); geo.TILE[n] = big[0] if big else tl
        elif b in FLAT: f, tl, ro = FLAT[b]; im[b] = im.get(b) or T.save(b.lower(), f()); material(n, im[b], rough=ro, double=n == 'LeafD'); geo.TILE[n] = tl
    material('Glass', rough=.08, alpha=.4, double=True); material('Mirror', rough=.14, metal=0.); material('Lamp', color=1, emit=2.2, rough=.5); material('LampWarm', emit=2.2, rough=.5); material('Water', rough=.08, alpha=.86); material('Grime', grime(), rough=.9, alpha='tex')
    if decals: material('Decal', decals, rough=.75, alpha='tex')
    if 'Net' in names: material('Net', T.save('net', t_net()), rough=.7, alpha='tex', double=True); geo.TILE['Net'] = 1.
    if skies is not None: material('Sky', T.save('sky', skies), unlit=True)
def t_net(N=256):
    """護網：一格 1 m，粗線數少，遠看不會閃成高反差格柵。"""
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; u = (x + y) * 6 % 1; v = (x - y) * 6 % 1; w = .055; m = np.maximum(1 - smooth(w, w + .06, np.minimum(u, 1 - u)), 1 - smooth(w, w + .06, np.minimum(v, 1 - v))); return np.dstack([np.full((N, N), .92, np.float32)] * 3 + [m * .8])
# ---------- 貼花圖集 ----------
def decal_atlas(T, items, N=1024, name='decal'):
    """items：[(名稱, 寬, 高, 畫法(draw, w, h, img))]。畫在透明底，自動排版；白色圖樣可由頂點色上色。"""
    A = Image.new('RGBA', (N, N), (255, 255, 255, 0)); x = y = 2; row = 0
    for n, w, h, fn in sorted(items, key=lambda q: -q[2]):
        if x + w + 4 > N: x = 2; y += row + 6; row = 0
        assert y + h <= N, f'貼花圖集放不下 {n}'
        im = Image.new('RGBA', (w * 2, h * 2), (255, 255, 255, 0)); r = fn(ImageDraw.Draw(im), w * 2, h * 2, im); im = (r or im).resize((w, h), Image.LANCZOS); A.paste(im, (x, y)); geo.DECALS[n] = ((x + 1) / N, 1 - (y + h - 1) / N, (x + w - 1) / N, 1 - (y + 1) / N); x += w + 6; row = max(row, h)
    a = np.asarray(A, np.float32) / 255; from scipy import ndimage; al = a[..., 3] > .02; q = ndimage.distance_transform_edt(~al, return_distances=False, return_indices=True); a = np.dstack([a[..., :3][q[0], q[1]], a[..., 3]]); return T.save(name, a)
def wear(im, seed=1, k=.5, p=17):
    """磨掉一部分，讓標線像用舊了。"""
    a = np.asarray(im, np.float32).copy(); n = max(a.shape[:2]); f = fbm(n, p, 4, seed)[:a.shape[0], :a.shape[1]]; a[..., 3] *= 1 - smooth(1 - k * .5, 1 - k * .5 + .06, f); return Image.fromarray(a.astype(np.uint8))
def d_text(t, color='#ffffff', bg=None, pad=.1, bold=1, wr=0, border=None):
    def f(d, w, h, im):
        if bg: d.rounded_rectangle((3, 3, w - 4, h - 4), 12, fill=bg, outline=border, width=8 if border else 0)
        L = t.split('\n'); s = int(h * (1 - 2 * pad) / len(L) / 1.18)
        while s > 6 and max(font(s).getlength(q) for q in L) > w * (1 - 2 * pad): s -= 2
        q = font(s); H = s * 1.18
        for i, l in enumerate(L): d.text((w / 2, h / 2 + (i - (len(L) - 1) / 2) * H), l, font=q, fill=color, anchor='mm', stroke_width=bold * max(1, s // 40), stroke_fill=color)
        return wear(im, len(t), wr) if wr else None
    return f
def d_hazard(a='#C1964B', b='#2c3437', n=6, wr=.35):
    def f(d, w, h, im):
        d.rectangle((0, 0, w, h), fill=a); k = w / n
        for i in range(-2, n + 2): d.polygon([(i * k, h), (i * k + k / 2, h), (i * k + k / 2 + h, 0), (i * k + h, 0)], fill=b)
        return wear(im, 7, wr)
    return f
def d_arrow(color='#ffffff', wr=.4):
    def f(d, w, h, im): d.rectangle((w * .4, h * .38, w * .6, h), fill=color); d.polygon([(w * .5, 0), (w, h * .42), (0, h * .42)], fill=color); return wear(im, 9, wr)
    return f
def d_tire(color='#20272a', n=2):
    def f(d, w, h, im):
        a = np.zeros((h, w, 4), np.float32); c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]; a[..., :3] = c; x = np.arange(w)[None] / w; y = np.arange(h)[:, None] / h; q = fbm(max(w, h), 5, 3, 15, .4)[:h, :w]; tr = .72 + .28 * (np.sin(y * h / 3.2 + np.abs((x * n % 1) - .5) * 9) > -.2)
        for k in range(n): u = (k + .5) / n; a[..., 3] += np.clip((.5 / n * .62 - np.abs(x - u)) * w / 6, 0, 1) * (.55 + .45 * smooth(.3, .7, q)) * tr * 78 * np.clip(np.minimum(y, 1 - y) * 2.4, 0, 1)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return f
def d_streak(color='#39443f', seed=4):
    """順重力往下的潮痕，上緣濃、往下淡。"""
    def f(d, w, h, im): a = np.zeros((h, w, 4), np.float32); a[..., :3] = [int(color[i:i + 2], 16) for i in (1, 3, 5)]; y = np.arange(h)[:, None] / h; x = np.arange(w)[None] / w; q = np.repeat(fbm(w, 11, 4, seed)[:1], h, 0); a[..., 3] = np.clip(smooth(.35, .8, q) * smooth(0, .1, y) * np.clip(1 - y / (.15 + .85 * q), 0, 1) ** 1.3 * np.clip(np.minimum(x, 1 - x) * 8, 0, 1), 0, 1) * 150; return Image.fromarray(a.astype(np.uint8))
    return f
def d_chip(color='#8d9690', seed=2, k=.5):
    """握把與碰撞處的掉漆。"""
    def f(d, w, h, im): n = max(w, h); a = np.zeros((h, w, 4), np.float32); a[..., :3] = [int(color[i:i + 2], 16) for i in (1, 3, 5)]; y, x = np.mgrid[0:h, 0:w]; r = np.hypot(x / w - .5, y / h - .5) * 2; q = fbm(n, 5, 4, seed, .6, .42)[:h, :w]; a[..., 3] = smooth(.6, .63, q * .55 + .52 - r * .45 + .1 * k) * 235; return Image.fromarray(a.astype(np.uint8))
    return f
# ---------- 使用痕跡圖集（全場地共用）：只有形狀與濃淡，顏色由頂點色依所在底材決定 ----------
def _px(a, v=1.):
    a = np.clip(a, 0, 1); q = np.empty(a.shape + (4,), np.uint8); q[..., :3] = (np.clip(v, 0, 1) * np.ones_like(a) * 255)[..., None]; q[..., 3] = a * 255; return Image.fromarray(q)
def _n(w, h, p, o, seed, sx=1., amp=.55): return fbm(max(w, h), p, o, seed, sx, amp)[:h, :w]
def _xy(w, h): y, x = np.mgrid[0:h, 0:w].astype(np.float32); return x / w, y / h
def g_base(seed):
    """牆腳積灰：貼地最深，上緣是手繪的起伏邊，兩端淡出。"""
    def f(d, w, h, im):
        x, y = _xy(w, h); t = 1 - y; e = lambda p, k, j: .1 + k * np.repeat(_n(w, h, p, 5, seed + j, 1., .6)[:1], h, 0); n = _n(w, h, 16, 4, seed, 1., .65) - .5; br = np.repeat(_n(w, h, 90, 3, seed + 5)[:1], h, 0) - .5; l1, l2 = e(5, .34, 2), e(8, .8, 3); A = (1 - smooth(l1 * .7, l1 + .05, t + n * .16)) * .3 + (1 - smooth(l2 * .55, l2, t + n * .3 + br * .14)) * .3; return _px(A * (.72 + .5 * (n + .5)) * smooth(0, .12, np.minimum(x, 1 - x)))
    return f
def g_dust(seed):
    """牆邊地面的積塵：靠牆濃、往走道散開成小團。"""
    def f(d, w, h, im): x, y = _xy(w, h); n = _n(w, h, 6, 5, seed, 1., .6); lim = .2 + .7 * np.repeat(_n(w, h, 5, 4, seed + 2)[:1], h, 0); return _px((1 - smooth(.1, 1., y / lim + (n - .5) * .9)) * .5 * smooth(0, .14, np.minimum(x, 1 - x)))
    return f
def g_drip(seed, k=.42):
    """水痕：由上往下，幾道主流夾細流，末端收成深一點的邊。"""
    def f(d, w, h, im): x, y = _xy(w, h); c = np.repeat(_n(w, h, 9, 4, seed, 1., .6)[:1], h, 0); lg = np.clip((c - .42) / .4, 0, 1); e = y / np.maximum(lg, .02); body = (1 - smooth(.55, 1., e)) * smooth(.42, .56, c); rim = np.exp(-((e - .82) / .1) ** 2) * smooth(.5, .6, c) * .35; return _px((body * (.6 + .4 * _n(w, h, 20, 2, seed + 3)) + rim) * k * smooth(0, .12, np.minimum(x, 1 - x)))
    return f
def g_rust(seed): return lambda d, w, h, im: (lambda x, y: _px(np.exp(-((x - .5 + (_n(w, h, 3, 3, seed, .5) - .5) * .25) / (.1 + .16 * (1 - y))) ** 2) * (1 - y) ** 1.2 * (.5 + .5 * _n(w, h, 14, 3, seed + 1)) * .8 + np.exp(-(((x - .5) / .22) ** 2 + ((y - .05) / .05) ** 2)) * .5))(*_xy(w, h))
def g_crack(seed):
    """收縮裂紋：一條主幹、一兩個分岔，線寬有變化，附一點剝落。"""
    def f(d, w, h, im):
        r = np.random.default_rng(seed); m = Image.new('L', (w, h), 0); D = ImageDraw.Draw(m)
        def go(x, y, a, L, t):
            while L > 0 and 4 < x < w - 4 and 4 < y < h - 4:
                s = r.uniform(.02, .055) * w; q = a + r.normal(0, .5); nx, ny = x + math.cos(q) * s, y + math.sin(q) * s; D.line((x, y, nx, ny), fill=int(150 + 90 * r.random()), width=max(1, round(t))); r.random() < .3 and D.polygon([(x, y), (nx, ny), (x + r.normal(0, 5), y + r.normal(0, 5))], fill=120)
                if r.random() < .16 and t > 1.5: go(nx, ny, a + r.choice([-1, 1]) * r.uniform(.6, 1.1), L * .45, t * .6)
                x, y, L, t = nx, ny, L - s, t * .965
        go(w * .06, h * .1, math.radians(42), w * 1.25, 4.2); return _px(np.asarray(m.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255 * .85)
    return f
def g_patch(seed):
    """補過的水泥：鏝刀抹出的不規則塊，邊緣一圈深線。"""
    def f(d, w, h, im): x, y = _xy(w, h); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * 2 + (_n(w, h, 4, 4, seed) - .5) * .32; b = smooth(.16, .19, e); rim = b * (1 - smooth(.19, .25, e)); s = strokes(max(w, h), 60, seed, (.2, .5), (.05, .12), (12, 14), .12)[:h, :w]; return _px(b * .82, np.clip(.88 + s - rim * .3 + (_n(w, h, 3, 3, seed + 1) - .5) * .12, 0, 1))
    return f
def g_chip(seed):
    """邊角掉漆：一側最密，往內收成零星小片。"""
    def f(d, w, h, im): x, y = _xy(w, h); n = _n(w, h, 16, 4, seed, 1., .6); m = np.repeat(_n(w, h, 5, 3, seed + 1)[:1], h, 0); return _px(smooth(.0, .045, n - .42 - y * .62 + (m - .5) * .75) * .92 * smooth(0, .04, np.minimum(x, 1 - x)), .86 + .14 * _n(w, h, 30, 2, seed + 2))
    return f
def g_scr(seed, ang, k=.5): return lambda d, w, h, im: (lambda x, y: _px(scratches(max(w, h), 7, seed, (.2, .6), ang, 2, (3, 8))[:h, :w] * k * smooth(0, .18, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)))))(*_xy(w, h))
def g_scuff(seed):
    """反覆踩踏：鞋底印疊在一起糊掉，只剩淡淡的方向。"""
    def f(d, w, h, im):
        r = np.random.default_rng(seed); A = np.zeros((h, w), np.float32)
        for k in range(16):
            m = Image.new('L', (w, h), 0); D = ImageDraw.Draw(m); cx, cy = w * (.5 + r.normal(0, .15)), h * r.uniform(.14, .86); D.rounded_rectangle((cx - w * .055, cy - h * .11, cx + w * .055, cy + h * .02), w * .05, fill=255); D.rounded_rectangle((cx - w * .042, cy + h * .04, cx + w * .042, cy + h * .1), w * .035, fill=255); [D.line((cx - w * .06, cy - h * .1 + q * h * .034, cx + w * .06, cy - h * .1 + q * h * .034), fill=60, width=2) for q in range(6)]; A = np.maximum(A, np.asarray(m.rotate(r.normal(0, 9), center=(cx, cy)).filter(ImageFilter.GaussianBlur(w * .006)), np.float32) / 255 * r.uniform(.2, 1))
        return _px(A * .34 * (.35 + .65 * _n(w, h, 9, 4, seed)))
    return f
def g_tire(seed):
    """推車與重機的胎印：花紋斷續，兩端淡出。"""
    def f(d, w, h, im): x, y = _xy(w, h); u = np.abs(x - .5) * 2; tr = (np.sin(y * 150 + u * 7) > -.1) * .7 + .3; q = _n(w, h, 5, 4, seed, .5); return _px((1 - smooth(.62, .8, u + (q - .5) * .15)) * (1 - np.exp(-((u - .02) / .05) ** 2)) * tr * smooth(.12, .55, q) * .36 * smooth(0, .18, np.minimum(y, 1 - y)))
    return f
def g_oil(seed): return lambda d, w, h, im: (lambda x, y: (lambda r: _px((1 - smooth(.62, .7, r)) * .4 + np.exp(-((r - .64) / .05) ** 2) * .22))(np.hypot(x - .5, y - .5) * 2 + (_n(w, h, 3, 4, seed) - .5) * .5))(*_xy(w, h))
def g_stain(seed):
    """大片舊水漬：兩層淡色塊，乾掉的邊緣深一點。"""
    def f(d, w, h, im): x, y = _xy(w, h); r = np.hypot(x - .5, y - .5) * 2; n = _n(w, h, 3, 5, seed, 1., .6) - .5; a, b = r + n * .75, r * 1.25 + (_n(w, h, 4, 5, seed + 1, 1., .6) - .5) * 1.1; ed = lambda q, c: np.exp(-((q - c) / .035) ** 2); return _px(((1 - smooth(.6, .66, a)) * .2 + (1 - smooth(.5, .54, b)) * .17 + ed(a, .6) * .1) * (.75 + .5 * _n(w, h, 18, 3, seed + 2)) * (1 - smooth(.86, 1., r)))
    return f
def g_note(d, w, h, im):
    """告示：三張不同時期的紙，膠帶固定，字只是手寫筆畫。"""
    r = np.random.default_rng(5)
    for x, y, a, b, c, t in ((.03, .1, .36, .8, 246, -3), (.4, .06, .3, .55, 226, 2), (.68, .2, .3, .7, 238, 5)):
        q = Image.new('RGBA', (int(w * a), int(h * b)), (c, c - 3, c - 10, 255)); D = ImageDraw.Draw(q); W, H = q.size; D.text((W / 2, H * .13), ('輪值', '注意', '缺料')[t % 3], font=font(int(H * .15)), fill=(70, 72, 76, 255), anchor='mm'); [D.line([(W * .1 + k * W * .05, H * (.3 + i * .1) + r.normal(0, 1.2)) for k in range(int(r.integers(8, 16)))], fill=(110, 112, 116, 255), width=max(1, W // 70)) for i in range(6)]; D.rectangle((W * .36, 0, W * .64, H * .05), fill=(200, 186, 140, 255)); q = q.rotate(t, Image.BICUBIC, expand=True); im.alpha_composite(q, (int(w * x), int(h * y)))
def g_wipe(seed): return lambda d, w, h, im: (lambda x, y: (lambda r: _px((.5 + .5 * np.sin(r * 58 + _n(w, h, 3, 3, seed) * 6)) * .13 * smooth(.35, .5, r) * (1 - smooth(.8, 1.1, r)) + (1 - smooth(0, .16, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) + (_n(w, h, 6, 4, seed + 1) - .5) * .12)) * .3))(np.hypot(x - .5, (y - 1.05))))(*_xy(w, h))
def g_stitch(d, w, h, im):
    m = Image.new('L', (w, h), 0); D = ImageDraw.Draw(m); [D.rounded_rectangle((k * 26 + 4, h * .34, k * 26 + 20, h * .66), 3, fill=235) for k in range(w // 26)]; return _px(np.asarray(m, np.float32) / 255)
def g_weld(d, w, h, im): x, y = _xy(w, h); n = _n(w, h, 4, 3, 71, .5) - .5; b = 1 - smooth(.2, .34, np.abs(y - .5 + n * .1)); return _px(np.maximum(b * .85, (1 - smooth(.1, .5, np.abs(y - .5))) * .3) * smooth(0, .03, np.minimum(x, 1 - x)), .62 + .38 * b * (.5 + .5 * np.sin(x * 260 + np.abs(y - .5) * 14)))
def g_bolts(d, w, h, im):
    s = min(w, h) * .085; o = s * 2.
    for x in (o, w - o):
        for y in (o, h - o): d.ellipse((x - s * 1.35, y - s * 1.2, x + s * 1.35, y + s * 1.7), fill=(70, 66, 62, 120)); d.regular_polygon((x, y, s), 6, fill=(226, 226, 222, 255)); d.regular_polygon((x + s * .12, y + s * .14, s * .74), 6, fill=(190, 190, 188, 255))
def g_hand(t, seed):
    """手寫記號：逐字歪斜、大小不一，粉筆斷墨。"""
    def f(d, w, h, im):
        r = np.random.default_rng(seed); L = t.split('\n'); s = int(min(h * .84 / len(L), w * .86 / max(len(q.replace(' ', '')) + .5 * q.count(' ') for q in L)))
        for i, l in enumerate(L):
            x = w * .05 + s * .5
            for c in l:
                q = Image.new('RGBA', (s * 2, s * 2), (255, 255, 255, 0)); ImageDraw.Draw(q).text((s, s), c, font=font(int(s * r.uniform(.72, .86))), fill='#ffffff', anchor='mm'); q = q.rotate(r.normal(0, 6), Image.BICUBIC).transform(q.size, Image.AFFINE, (1, r.normal(.1, .05), -s * .1, 0, 1, 0), Image.BICUBIC); im.alpha_composite(q, (max(0, int(x - s)), max(0, int(h * .5 + (i - (len(L) - 1) / 2) * s * 1.05 - s + r.normal(0, s * .04))))); x += s * (1.0 if ord(c) > 255 else .5)
        return wear(im, seed, .62, 30)
    return f
HAND = ('已檢\n三月', '漏 下週補', '換過了', '別踩這塊', '右轉才緊', '通電中', '老高修的', '備品在後')
def grime():
    """全部場地用同一張，存在共用資料夾；圖樣座標每次登記到 geo.DECALS。"""
    import inspect, hashlib, json, sys; src = open(os.path.abspath(__file__)).read(); src = src[src.index('def _px('):]; key = hashlib.md5(src.encode()).hexdigest()[:8]; T = Tex(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')); J = os.path.join(T.dir, f'.grime.{key}.json')
    if os.path.exists(J): geo.DECALS.update({k: tuple(v) for k, v in json.load(open(J)).items()}); return T.load('grime')
    I = [(f'g_base{k}', 500, 70, g_base(200 + k * 9)) for k in range(4)] + [(f'g_dust{k}', 500, 70, g_dust(240 + k * 9)) for k in range(2)] + [(f'g_drip{k}', 140, 230, g_drip(260 + k * 7)) for k in range(4)] + [(f'g_rust{k}', 56, 180, g_rust(290 + k * 5)) for k in range(2)] + [(f'g_crack{k}', 160, 160, g_crack(300 + k)) for k in range(3)] + [(f'g_patch{k}', 160, 120, g_patch(310 + k)) for k in range(2)] + [(f'g_chip{k}', 330, 36, g_chip(320 + k * 4)) for k in range(3)] + [('g_scr0', 160, 160, g_scr(330, (-15, 15))), ('g_scr1', 160, 160, g_scr(333, (60, 120))), ('g_scuff', 160, 160, g_scuff(340)), ('g_tire', 84, 230, g_tire(345)), ('g_oil', 120, 120, g_oil(350)), ('g_wipe', 120, 120, g_wipe(355)), ('g_stain0', 150, 150, g_stain(400)), ('g_stain1', 150, 150, g_stain(411)), ('g_note', 150, 100, g_note), ('g_stitch', 330, 14, g_stitch), ('g_weld', 330, 20, g_weld), ('g_bolts', 104, 76, g_bolts)] + [(f'g_hand{k}', 120, 50, g_hand(t, 360 + k)) for k, t in enumerate(HAND)]
    im = decal_atlas(T, I, name='grime'); t = f'{J}.{os.getpid()}'; json.dump({k: v for k, v in geo.DECALS.items() if k.startswith('g_')}, open(t, 'w')); os.replace(t, J); return im
