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
        a = np.clip(a, 0, 1); a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a; ext = '.png' if a.shape[2] == 4 else '.jpg'; p = os.path.join(s.dir, name + ext)
        t = p + f'.{os.getpid()}{ext}'; im = Image.fromarray((a * 255 + .5).astype(np.uint8)); im.save(t, quality=q) if ext == '.jpg' else im.save(t, optimize=True); os.replace(t, p); im = bpy.data.images.load(p); im.colorspace_settings.name = 'sRGB' if space == 'sRGB' else 'Non-Color'; im.name = 'T_' + name; im.pack(); return im
def material(name, base=None, nrm=None, rough=.6, metal=0., alpha=None, double=False, emit=None, unlit=False, nstr=1., color=None, cut=False):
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
    if nrm: n = N('ShaderNodeTexImage'); n.image = nrm; q = N('ShaderNodeNormalMap'); q.inputs[0].default_value = nstr; L(n.outputs[0], q.inputs[1]); L(q.outputs[0], b.inputs['Normal'])
    if emit: L(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
# ---------- 各種底材（中性明暗，平均約 .9） ----------
def t_paint(N=512):
    a = .915 + strokes(N, 260, 1, (.15, .45), (.02, .07), (90, 9), .045) + (fbm(N, 3, 3, 2) - .5) * .05; d = smooth(.66, .8, fbm(N, 6, 4, 3, 8)[:, :]) ; drip = smooth(.6, .82, fbm(N, 2, 4, 4, 14)) * .07; return a - drip * smooth(.35, .7, fbm(N, 2, 2, 5))
def t_conc(N=512): return .92 + strokes(N, 420, 11, (.08, .25), (.03, .08), (20, 60), .035) + (fbm(N, 4, 4, 12) - .5) * .05 - smooth(.78, .84, fbm(N, 26, 2, 13)) * .04
def t_deck(N=1024):
    a = .9 + strokes(N, 900, 21, (.05, .16), (.02, .05), (20, 70), .032) + (fbm(N, 5, 4, 22) - .5) * .09; n = fbm(N, 4, 5, 23); cr = (1 - smooth(.0015, .0045, np.abs(n - .52))) * smooth(.56, .68, fbm(N, 3, 3, 24)); return a - cr * .22 - smooth(.76, .84, fbm(N, 60, 2, 25)) * .05
def t_metal(N=512): return .9 + strokes(N, 420, 31, (.2, .5), (.008, .03), (0, 3), .05) + (fbm(N, 3, 3, 32) - .5) * .05
def t_wood(N=512): g = fbm(N, 3, 5, 41, 1); y = np.arange(N)[:, None] / N; r = np.sin((y * 34 + fbm(N, 2, 4, 42, .5) * 5) * math.tau) * .5 + .5; return .88 + strokes(N, 380, 43, (.25, .5), (.006, .02), (0, 2), .06) - smooth(.7, 1, r) * .06 + (g - .5) * .05
def t_stone(N=512): return .89 + strokes(N, 520, 51, (.06, .18), (.04, .1), (35, 70), .065) + (fbm(N, 5, 4, 52) - .5) * .09 - (1 - smooth(.002, .006, np.abs(fbm(N, 4, 4, 53) - .5))) * smooth(.55, .7, fbm(N, 3, 2, 54)) * .16
def t_cloth(N=256): y, x = np.mgrid[0:N, 0:N]; return .9 + strokes(N, 120, 61, (.2, .5), (.04, .12), (80, 25), .06) + ((x % 4 < 2) ^ (y % 4 < 2)) * .025 - .012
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
SPEC = dict(  # 名稱：貼圖函式, 每格公尺, 粗糙度, 金屬, 其他
    Paint=(t_paint, 4., .52, 0.), Conc=(t_conc, 4., .86, 0.), Deck=(t_deck, 8., .8, 0.), Metal=(t_metal, 2., .46, .15), Wood=(t_wood, 2.4, .72, 0.), Stone=(t_stone, 4., .85, 0.), Cloth=(t_cloth, 1., .92, 0.), Leaf=(t_leaf, 2., .85, 0.), Snow=(t_snow, 6., .8, 0.), Flow=(t_flow, 14., .2, 0.), City=(t_city, 12., .8, 0.))
ALIAS = dict(DeckWet=('Deck', .24, 0.), Rubber=('Paint', .88, 0.), Ceramic=('Paint', .3, 0.), Gloss=('Paint', .26, 0.), StoneWet=('Stone', .3, 0.), LeafD=('Leaf', .85, 0.))   # 共用貼圖、只改粗糙度
def library(T, names, decals=None, skies=None, glass='Glass'):
    """只建立用得到的材質；ALIAS 共用貼圖不多佔記憶體。"""
    im = {}
    for n in names:
        b = ALIAS[n][0] if n in ALIAS else n
        if b in SPEC:
            f, tl, ro, me = SPEC[b]; im[b] = im.get(b) or T.save(b.lower(), f())
            if n in ALIAS: ro, me = ALIAS[n][1:]
            material(n, im[b], rough=ro, metal=me, double=n in ('LeafD', 'Cloth')); geo.TILE[n] = tl
    material('Glass', rough=.1, alpha=.42, double=True); material('Mirror', rough=.12, metal=0.); material('Lamp', color=1, emit=3., rough=.5); material('LampWarm', emit=3., rough=.5); material('Water', rough=.08, alpha=.86)
    if decals: material('Decal', decals, rough=.75, alpha='tex')
    if 'Net' in names: material('Net', T.save('net', t_net()), rough=.7, alpha='tex', double=True); geo.TILE['Net'] = 1.
    if skies is not None: material('Sky', T.save('sky', skies), unlit=True)
def t_net(N=256):
    """護網：一格 1 m，粗線數少，遠看不會閃成高反差格柵。"""
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; u = (x + y) * 6 % 1; v = (x - y) * 6 % 1; w = .055; m = np.maximum(1 - smooth(w, w + .06, np.minimum(u, 1 - u)), 1 - smooth(w, w + .06, np.minimum(v, 1 - v))); return np.dstack([np.full((N, N), .92, np.float32)] * 3 + [m * .8])
# ---------- 貼花圖集 ----------
def decal_atlas(T, items, N=1024):
    """items：[(名稱, 寬, 高, 畫法(draw, w, h, img))]。畫在透明底，自動排版；白色圖樣可由頂點色上色。"""
    A = Image.new('RGBA', (N, N), (255, 255, 255, 0)); x = y = 2; row = 0
    for n, w, h, fn in sorted(items, key=lambda q: -q[2]):
        if x + w + 4 > N: x = 2; y += row + 6; row = 0
        assert y + h <= N, f'貼花圖集放不下 {n}'
        im = Image.new('RGBA', (w * 2, h * 2), (255, 255, 255, 0)); r = fn(ImageDraw.Draw(im), w * 2, h * 2, im); im = (r or im).resize((w, h), Image.LANCZOS); A.paste(im, (x, y)); geo.DECALS[n] = ((x + 1) / N, 1 - (y + h - 1) / N, (x + w - 1) / N, 1 - (y + 1) / N); x += w + 6; row = max(row, h)
    a = np.asarray(A, np.float32) / 255; from scipy import ndimage; al = a[..., 3] > .02; q = ndimage.distance_transform_edt(~al, return_distances=False, return_indices=True); a = np.dstack([a[..., :3][q[0], q[1]], a[..., 3]]); return T.save('decal', a)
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
