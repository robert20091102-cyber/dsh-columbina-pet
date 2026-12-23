"""半寫實手繪三渲二：色調、手繪貼圖、頂點色上漆、換裝補片。所有上色都經過這裡，場景與道具共用同一組材質。
頂點色只放材質本身的明暗層次（倒角亮邊、上下漸層、零件色差），不畫投影和光暈；受光的三段明暗交給引擎的 toon ramp。"""
import math, os
import bpy, bmesh, numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SCALE = [1.]     # 道具用較小的筆觸
REG = {}         # 材質名 → (線性底色, 類別)
SHARED = dict(E_Matte=(.86, 0.), E_Paint=(.62, 0.), E_Metal=(.42, .35))   # 全部場景共用的三種材質：粗糙度、金屬度
CAP = .082       # 環境彩度上限（OKLab）；更鮮的顏色留給角色與特效

# ---------- 色彩 ----------
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]); M1i, M2i = np.linalg.inv(M1), np.linalg.inv(M2)
s2l = lambda c: np.where(c > .04045, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4, c / 12.92)
l2s = lambda c: np.where(c > .0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055, c * 12.92)
def lab(c): return np.cbrt(np.maximum(np.asarray(c, float) @ M1.T, 0)) @ M2.T
def unlab(q): return np.clip((np.asarray(q, float) @ M2i.T) ** 3 @ M1i.T, 0, 1)
def tone(c, lift=1.):
    """線性色 → 環境色：暗部提亮，讓深色角色站在前面看得出輪廓；彩度柔性收斂。"""
    q = lab(c); L = q[..., 0]; C = np.hypot(q[..., 1], q[..., 2]); k = np.where(C > 1e-5, CAP * np.tanh(C / CAP) / np.maximum(C, 1e-5), 1); return unlab(np.stack([L + lift * (.25 * (1 - L) ** 1.35), q[..., 1] * k, q[..., 2] * k], -1))

# ---------- 貼圖 ----------
def kuwahara(c, r=3):
    """保邊的塊狀平滑，做出筆刷色塊。"""
    H, W = c.shape[:2]; g = c.mean(2); best = np.full((H, W), 9e9); out = np.zeros_like(c); n = r + 1
    f = lambda a, dy, dx: ndimage.uniform_filter(a, n, mode='wrap', origin=(dy, dx))
    for dy in (-(n // 2), (n - 1) // 2):
        for dx in (-(n // 2), (n - 1) // 2):
            m = f(g, dy, dx); v = f(g * g, dy, dx) - m * m; w = v < best; best = np.where(w, v, best)
            for i in range(3): out[..., i] = np.where(w, f(c[..., i], dy, dx), out[..., i])
    return out
def handpaint(c, h=None, px=128., soft=.55):
    """寫實貼圖 → 手繪：壓低雜訊、分成三段色階、把高低差改成一筆亮邊一筆暗邊。c 為 sRGB 0–1。"""
    c = c.astype(float); med = np.median(c.reshape(-1, 3), 0); g = c.mean(2, keepdims=True); low = ndimage.gaussian_filter(g, (6, 6, 0), mode='wrap'); fine = g - low; c = c - fine * .55 * (np.abs(fine) < .09); c = med + (c - med) * .72
    c = kuwahara(c, 3); g = c.mean(2, keepdims=True); d = g - ndimage.gaussian_filter(g, (24, 24, 0), mode='wrap'); st = .035; q = np.round(d / st) * st; t = np.clip((d - q) / st, -.5, .5); q = q + st * np.sign(t) * np.clip(np.abs(t) * 2 - .8, 0, .2) * 2.5 * .5; c = c + (q - d) * soft
    if h is not None: s = np.clip((np.roll(h, 1, 0) - np.roll(h, -1, 0)) * px * 1.1 + (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * px * .6, -1, 1); s = np.round(s * 2) / 2; c = c * (1 + .13 * s[..., None])
    return np.clip(l2s(tone(s2l(np.clip(c, 0, 1)))), 0, 1)
def brush(N=1024, seed=7):
    """共用筆觸：接近白色的中性灰，三段色階、斜向刷痕、少量細刮痕。與頂點色相乘。"""
    from meshkit import fbm, step
    a = fbm(N, N, 3, 4, seed); y, x = np.mgrid[0:N, 0:N] / N; w = fbm(N, N, 4, 3, seed + 1) - .5; st = fbm(N, N, 5, 4, seed + 2, 9); b = np.zeros((N, N)); rng = np.random.default_rng(seed)
    q = np.digitize(a * .75 + st * .25 + w * .1, (.41, .58)); base = np.array([.905, .945, .98])[q]; base = ndimage.gaussian_filter(base, 1.1, mode='wrap')
    for _ in range(260):   # 寬筆刷：長條、頭尾收尖
        cx, cy, L, wd, an = *rng.random(2), rng.uniform(.05, .2), rng.uniform(.004, .013), rng.normal(.12, .22); dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; u = (dx * math.cos(an) + dy * math.sin(an)) / L; v = (-dx * math.sin(an) + dy * math.cos(an) + .004 * np.sin(u * 3)) / wd; b += np.clip((1 - np.abs(v) - np.abs(u) ** 3) * 4, 0, 1) * rng.choice((-1, 1)) * rng.uniform(.008, .02)
    c = np.clip(base + np.clip(b, -.035, .03), .84, 1); f = step(.9, .93, fbm(N, N, 34, 3, seed + 5)); c = c + (1 - c) * f * .5; return np.clip(np.stack([c * 1.0, c * .998, c * .992], -1), 0, 1)

# ---------- 上漆 ----------
def _faces(me):
    n = len(me.polygons); no = np.empty(n * 3); me.polygons.foreach_get('normal', no); ar = np.empty(n); me.polygons.foreach_get('area', ar); ls = np.empty(n, np.int32); me.polygons.foreach_get('loop_start', ls); lt = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', lt); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); le = np.empty(len(me.loops), np.int32); me.loops.foreach_get('edge_index', le); mi = np.empty(n, np.int32); me.polygons.foreach_get('material_index', mi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); return no.reshape(-1, 3), ar, ls, lt, lv, le, mi, co.reshape(-1, 3)
def shared(name):
    m = bpy.data.materials.get(name)
    if m: return m
    from meshkit import pbr, save_raw
    im = bpy.data.images.get('T_Brush')
    if not im: p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brush_1024.jpg'); im = save_raw(brush(), p) if not os.path.exists(p) else bpy.data.images.load(p); im.pack(); im.name = 'T_Brush'
    r, me = SHARED[name]; return pbr(name, im, rough=r, metal=me)
def paint(o, y0=None):
    """把 P_ 漆面與單色 M_ 換成共用材質＋頂點色；有貼圖的材質保留，只乘上亮邊與漸層。"""
    me = o.data
    if me.get('painted') or not len(me.polygons): return
    no, ar, ls, lt, lv, le, mi, co = _faces(me); n = len(ar); S = SCALE[0]; lf = np.repeat(np.arange(n), lt); names = [m.name if m else '' for m in me.materials]
    # 倒角：窄，且長邊兩側都接比它大的面
    ev = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ev); ev = ev.reshape(-1, 2); el = np.linalg.norm(co[ev[:, 0]] - co[ev[:, 1]], axis=1); o_ = np.argsort(le, kind='stable'); a, b = o_[:-1], o_[1:]; k = le[a] == le[b]; a, b = a[k], b[k]; fa, fb, L = lf[a], lf[b], el[le[a]]; dt = (no[fa] * no[fb]).sum(1); ok = (dt > .38) & (dt < .94)
    per = np.bincount(lf, el[le], n); big = np.zeros(n); np.add.at(big, fa, L * (ok & (ar[fb] > ar[fa] * 1.4))); np.add.at(big, fb, L * (ok & (ar[fa] > ar[fb] * 1.4))); wid = 2 * ar / np.maximum(per, 1e-9); bev = (big > per * .55) & (wid < .03 * S)
    isl = connected_components(coo_matrix((np.ones(len(ev)), (ev[:, 0], ev[:, 1])), (len(co),) * 2), False)[1]; fi = isl[lv[ls]]; rng = np.random.default_rng(len(co) + n); jit = rng.normal(0, .014, isl.max() + 1)[fi]; off = rng.random((isl.max() + 1, 2))[fi]
    up = no[:, 2]; dL = jit + np.where(up > 0, .025, .045) * up + bev * np.where(up > .3, .105, np.where(up > -.3, .075, .02))
    col = np.ones((n, 3)); cls = np.full(n, -1)
    for i, m in enumerate(names):
        if m in REG: s = mi == i; col[s] = REG[m][0]; cls[s] = list(SHARED).index(REG[m][1])
    if me.get('tint_only'): on = np.array([m == me['tint_only'] for m in names])[mi][lf]; keep = on
    else: keep = None
    lc = lab(col[lf]); hz = co[lv, 2] + (o.matrix_world.translation.z if y0 is None else y0); H = 3.2 * S; dl = dL[lf] + .03 * (np.clip(hz / H, 0, 1.3) - .55); own = cls[lf] >= 0
    old = me.color_attributes.get('Col'); pre = np.ones((len(lv), 4), np.float32); old and old.data.foreach_get('color', pre.ravel() if False else (buf := np.empty(len(lv) * 4, np.float32))); pre = buf.reshape(-1, 4) if old else pre
    if keep is not None: pre = np.where(keep[:, None], pre, 1.)
    lc[:, 0] = np.where(own, np.clip(lc[:, 0] + dl, .2, .97), np.clip(.93 + dl * .9, .7, 1.)); lc[:, 1] = np.where(own, lc[:, 1] + dl * .02, 0); lc[:, 2] = np.where(own, lc[:, 2] + dl * .10, dl * .06); c = unlab(lc) * pre[:, :3]
    for i, m in enumerate(me.materials):
        if m and m.get('novc'): c[mi[lf] == i] = 1
    if old: me.color_attributes.remove(old)
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color', np.column_stack([c, np.ones(len(c))]).astype(np.float32).ravel()); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = me.color_attributes.find('Col')
    # 筆觸 UV：依最大軸投影，每個零件錯開
    ul = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); uv = np.empty(len(lv) * 2, np.float32); ul.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); ax = np.abs(no).argmax(1)[lf]; P = co[lv] / (3.2 * S); q = np.where((ax == 0)[:, None], P[:, (1, 2)], np.where((ax == 1)[:, None], P[:, (0, 2)], P[:, (0, 1)])) + off[lf]; uv[own] = q[own]; ul.data.foreach_set('uv', uv.ravel())
    new, mp = [], []
    for i, m in enumerate(me.materials):
        t = shared(REG[names[i]][1]) if names[i] in REG else m
        if t not in new: new.append(t)
        mp.append(new.index(t))
    me.materials.clear(); [me.materials.append(m) for m in new]; me.polygons.foreach_set('material_index', np.array(mp, np.int32)[mi]); me['painted'] = 1; me.update()

# ---------- 維修痕跡 ----------
def repair(o, count=4, seed=1, mats=('P_Cream', 'P_Grey', 'P_YellowDull', 'P_TealLight'), size=(.5, 1.1), lo=.0, hi=9., skip=()):
    """在直立平面上換掉幾塊板：原面挖空，填回換色的板、深色接縫與鉚釘。全在原平面內（鉚釘高 0.8 mm），不改外框。"""
    me = o.data; S = SCALE[0]; rng = np.random.default_rng(seed); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); uvl = bm.loops.layers.uv.active; names = [m.name for m in me.materials]
    def slot(n):
        if n not in names: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)); names.append(n)
        return names.index(n)
    C = []
    for f in bm.faces:
        if len(f.verts) != 4 or abs(f.normal.z) > .02 or names[f.material_index] in skip or not names[f.material_index].startswith(('P_', 'M_')) or 'Glass' in names[f.material_index]: continue
        v = [l.vert.co.copy() for l in f.loops]; a, b = v[1] - v[0], v[3] - v[0]
        if abs(a.normalized().dot(b.normalized())) > .01 or (v[2] - v[0] - a - b).length > 1e-3: continue
        if abs(a.z) > abs(b.z): w, h = b.length, a.length
        else: w, h = a.length, b.length
        z = min(q.z for q in v)
        if w > .55 * S and h > .4 * S and lo <= z + h / 2 <= hi: C.append((f, w * h))
    if not C: bm.free(); return 0
    p = np.array([min(x[1], 6) for x in C]) ** .6; pick = rng.choice(len(C), min(count, len(C)), False, p / p.sum()); done = 0
    for i in pick:
        f = C[i][0]; L = list(f.loops); v = [l.vert for l in L]; uv = [l[uvl].uv.copy() for l in L] if uvl else [None] * 4; P0 = v[0].co.copy(); a, b = v[1].co - P0, v[3].co - P0; n = f.normal.copy(); la, lb = a.length, b.length; wa, wb = min(rng.uniform(*size) * S, la * .8), min(rng.uniform(*size) * S * .8, lb * .8); ma, mb = .06 * S, .06 * S
        if wa < .2 * S or wb < .15 * S: continue
        ua = rng.uniform(ma, max(ma, la - wa - ma)); ub = rng.uniform(mb, max(mb, lb - wb - mb)); e = .012 * S; mid = f.material_index
        def pt(x, y, d=0): return P0 + a * (x / la) + b * (y / lb) + n * d
        def uvat(x, y): s, t = x / la, y / lb; return (uv[0] * (1 - s) + uv[1] * s) * (1 - t) + (uv[3] * (1 - s) + uv[2] * s) * t
        R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; O, I = R(ua, ub, ua + wa, ub + wb), R(ua + e, ub + e, ua + wa - e, ub + wb - e); VO, VI = [bm.verts.new(pt(*q)) for q in O], [bm.verts.new(pt(*q)) for q in I]; K = R(0, 0, la, lb)
        def face(vs, m, ps=None):
            g = bm.faces.new(vs); g.material_index = m; g.smooth = True
            if uvl and ps and uv[0] is not None:
                for l, q in zip(g.loops, ps): l[uvl].uv = uvat(*q)
            return g
        [face([v[j], v[(j + 1) % 4], VO[(j + 1) % 4], VO[j]], mid, [K[j], K[(j + 1) % 4], O[(j + 1) % 4], O[j]]) for j in range(4)]; sm = slot('P_Seam'); [face([VO[j], VO[(j + 1) % 4], VI[(j + 1) % 4], VI[j]], sm) for j in range(4)]; face(VI, slot(mats[rng.integers(len(mats))])); rv = slot('P_Steel'); r = .011 * S; d = .045 * S
        for x, y in [(ua + d, ub + d), (ua + wa - d, ub + d), (ua + d, ub + wb - d), (ua + wa - d, ub + wb - d)] + ([(ua + wa / 2, ub + d), (ua + wa / 2, ub + wb - d)] if wa > .6 * S else []): bm.faces.new([bm.verts.new(pt(x + r * math.cos(t), y + r * math.sin(t), .0008)) for t in np.arange(6) * math.tau / 6]).material_index = rv
        bm.faces.remove(f); done += 1
    bm.to_mesh(me); bm.free(); me.update(); return done
