"""建模與材質工具。幾何一律用場地座標（x 東、y 上、z 南，公尺）描述，只在 build() 轉一次成 Blender (x,-z,y)。"""
import math, os
import bpy, bmesh
import numpy as np
from scipy import ndimage
from mathutils import Matrix, Vector
V = Vector
def conv(p): return (p[0], -p[2], p[1])
def rot(axis, deg): return Matrix.Rotation(math.radians(deg), 4, axis)
def tr(x, y, z): return Matrix.Translation((x, y, z))

class G:
    """幾何收集器。"""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.T = Matrix.Identity(4)
    def add(s, vs, fs, mat, closed=True):
        if closed:
            vol = 0; o0 = vs[0]; q = [p - o0 for p in vs]   # 先移到原點附近，避免遠處細件的單精度誤差
            for f in fs:
                a = q[f[0]]
                for i in range(1, len(f) - 1): vol += a.dot(q[f[i]].cross(q[f[i + 1]]))
            if vol < 0: fs = [tuple(reversed(f)) for f in fs]
        o = len(s.v); s.v += [s.T @ p for p in vs]; s.f += [tuple(i + o for i in f) for f in fs]; s.m += (mat if isinstance(mat, list) else [mat] * len(fs))
    def box(s, a, b, mat, c=.012, skip=''):
        """a、b 為兩個對角；c 為倒角。skip 可省略貼死的面（如 'b' 底、'n' 北背）。"""
        lo = [min(p, q) for p, q in zip(a, b)]; hi = [max(p, q) for p, q in zip(a, b)]; c = min(c, min(h - l for l, h in zip(lo, hi)) * .3); D = ('w', 'e'), ('b', 't'), ('n', 's')
        if c <= 0:
            P = [V((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; F = dict(w=(0, 1, 3, 2), e=(4, 6, 7, 5), b=(0, 4, 5, 1), t=(2, 3, 7, 6), n=(0, 2, 6, 4), s=(1, 5, 7, 3))
            return s.add(P, [f for k, f in F.items() if k not in skip], mat, closed=False)
        P, ix = [], {}
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1):
                    q = [(lo, hi)[e][n] for n, e in enumerate((i, j, k))]; d = [c if e == 0 else -c for e in (i, j, k)]
                    for n in range(3): ix[i, j, k, n] = len(P); P.append(V([q[m] + (0 if m == n else d[m]) for m in range(3)]))
        F, mid = [], V([(l + h) / 2 for l, h in zip(lo, hi)])
        def put(f, tag=''):
            if tag and tag in skip: return
            n = sum(((P[f[i]] - P[f[0]]).cross(P[f[i + 1]] - P[f[0]]) for i in range(1, len(f) - 1)), V()); ce = sum((P[i] for i in f), V()) / len(f); F.append(tuple(f) if n.dot(ce - mid) > 0 else tuple(reversed(f)))
        def key(n, e, u, w): q = [0, 0, 0]; q[n] = e; o = [m for m in range(3) if m != n]; q[o[0]] = u; q[o[1]] = w; return tuple(q)
        for n in range(3):
            for e in (0, 1): put([ix[key(n, e, *t) + (n,)] for t in ((0, 0), (1, 0), (1, 1), (0, 1))], D[n][e])
            o = [m for m in range(3) if m != n]
            for u in (0, 1):
                for w in (0, 1):
                    A, B = [[0, 0, 0], [0, 0, 0]]; A[n] = 0; B[n] = 1; A[o[0]] = B[o[0]] = u; A[o[1]] = B[o[1]] = w; put([ix[tuple(A) + (o[0],)], ix[tuple(B) + (o[0],)], ix[tuple(B) + (o[1],)], ix[tuple(A) + (o[1],)]])
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1): put([ix[i, j, k, n] for n in range(3)])
        s.add(P, F, mat, closed=False)
    def lathe(s, at, axis, prof, mat, n=24, caps=(True, True)):
        """prof：[(沿軸距離, 半徑)…]。"""
        at, ax = V(at), V(axis).normalized(); u = ax.cross(V((0, 1, 0)) if abs(ax.y) < .9 else V((1, 0, 0))).normalized(); w = ax.cross(u); P = []
        for d, r in prof: P += [at + ax * d + (u * math.cos(i / n * math.tau) + w * math.sin(i / n * math.tau)) * r for i in range(n)]
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
        if caps[0]: F.append(tuple(reversed(range(n))))
        if caps[1]: F.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
        s.add(P, F, mat, closed=all(caps))
    def ring(s, at, axis, r0, r1, h, mat, n=32, c=.008):
        """帶孔圓環（法蘭、錶圈），四面封閉。"""
        at, ax = V(at), V(axis).normalized(); u = ax.cross(V((0, 1, 0)) if abs(ax.y) < .9 else V((1, 0, 0))).normalized(); w = ax.cross(u); L = [(0, r0), (0, r1 - c), (c, r1), (h - c, r1), (h, r1 - c), (h, r0)]
        P = [at + ax * d + (u * math.cos(i / n * math.tau) + w * math.sin(i / n * math.tau)) * r for d, r in L for i in range(n)]; k = len(L); s.add(P, [(j * n + i, j * n + (i + 1) % n, (j + 1) % k * n + (i + 1) % n, (j + 1) % k * n + i) for j in range(k) for i in range(n)], mat)
    def sweep(s, pts, r, mat, n=12, caps=True, closed=False, ends=None, inner=0):
        """ends：首尾切線（要精準對接時給）；inner：內半徑，做成空心管。"""
        pts = [V(p) for p in pts]; r = r if isinstance(r, (list, tuple)) else [r] * len(pts); N = len(pts); tang = []
        for i in range(N): a = pts[(i - 1) % N] if closed or i else pts[i]; b = pts[(i + 1) % N] if closed or i < N - 1 else pts[i]; tang.append((b - a).normalized())
        if ends: tang[0], tang[-1] = V(ends[0]).normalized(), V(ends[1]).normalized()
        t = tang[0]; u = t.cross(V((0, 1, 0)) if abs(t.y) < .9 else V((0, 0, 1))).normalized(); P = []
        for i in range(N): u = (u - tang[i] * u.dot(tang[i])).normalized(); w = tang[i].cross(u); P += [pts[i] + (u * math.cos(k / n * math.tau) + w * math.sin(k / n * math.tau)) * r[i] for k in range(n)]
        if inner:
            u = t.cross(V((0, 1, 0)) if abs(t.y) < .9 else V((0, 0, 1))).normalized()
            for i in range(N): u = (u - tang[i] * u.dot(tang[i])).normalized(); w = tang[i].cross(u); P += [pts[i] + (u * math.cos(k / n * math.tau) + w * math.sin(k / n * math.tau)) * inner for k in range(n)]
            o = N * n; q = lambda j, i: j * n + i % n; return s.add(P, [(q(j, i), q(j, i + 1), q(j + 1, i + 1), q(j + 1, i)) for j in range(N - 1) for i in range(n)] + [(o + q(j, i), o + q(j + 1, i), o + q(j + 1, i + 1), o + q(j, i + 1)) for j in range(N - 1) for i in range(n)] + [(q(0, i), o + q(0, i), o + q(0, i + 1), q(0, i + 1)) for i in range(n)] + [(q(N - 1, i), q(N - 1, i + 1), o + q(N - 1, i + 1), o + q(N - 1, i)) for i in range(n)], mat)
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) % N * n + (i + 1) % n, (j + 1) % N * n + i) for j in range(N if closed else N - 1) for i in range(n)]
        if caps and not closed: F += [tuple(reversed(range(n))), tuple(range((N - 1) * n, N * n))]
        s.add(P, F, mat)
    def bolts(s, at, axis, R, k, r, h, mat, a0=0, n=6):
        at, ax = V(at), V(axis).normalized(); u = ax.cross(V((0, 1, 0)) if abs(ax.y) < .9 else V((1, 0, 0))).normalized(); w = ax.cross(u)
        for i in range(k): g = a0 + i / k * math.tau; s.lathe(at + (u * math.cos(g) + w * math.sin(g)) * R, ax, [(-.004, r), (h * .75, r), (h, r * .8)], mat, n=n, caps=(False, True))
    def sheet(s, org, du, dv, us, vs, hole, mat, th=0, back=None, reveal=None):
        """帶開口的板：us、vs 為切線，hole(u,v) 為真時留洞；th 為厚度，背面與洞口側面一併封好。法線朝 du×dv。"""
        org, du, dv = V(org), V(du), V(dv); nn = du.cross(dv).normalized(); q = lambda u, v, d: org + du * u + dv * v - nn * d
        C = {(i, j): not hole((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) for i in range(len(us) - 1) for j in range(len(vs) - 1)}
        for (i, j), ok in C.items():
            if not ok: continue
            a, b, c, d = us[i], us[i + 1], vs[j], vs[j + 1]; mt = mat(a, c, b, d) if callable(mat) else mat; s.add([q(a, c, 0), q(b, c, 0), q(b, d, 0), q(a, d, 0)], [(0, 1, 2, 3)], mt, False)
            if not th: continue
            s.add([q(a, c, th), q(b, c, th), q(b, d, th), q(a, d, th)], [(3, 2, 1, 0)], back or mt, False)
            for (ni, nj), (p0, p1) in {(i - 1, j): ((a, d), (a, c)), (i + 1, j): ((b, c), (b, d)), (i, j - 1): ((a, c), (b, c)), (i, j + 1): ((b, d), (a, d))}.items():
                if not C.get((ni, nj), False): s.add([q(*p0, 0), q(*p0, th), q(*p1, th), q(*p1, 0)], [(0, 1, 2, 3)], reveal or mt, False)
    def extrude(s, poly, d0, d1, mat, axis='z', c=0., cs=1):
        """把 2D 輪廓沿軸拉成實體，c 為兩端倒角。axis：z→(x,y)、x→(z,y)、y→(x,z)。"""
        P2 = [V((p[0], p[1])) for p in poly]; n = len(P2); ar = sum(P2[i].x * P2[(i + 1) % n].y - P2[(i + 1) % n].x * P2[i].y for i in range(n))
        if ar < 0: P2.reverse()
        def inset(k):
            if not k: return P2
            o = []
            for i in range(n):
                a, b, q = P2[i - 1], P2[i], P2[(i + 1) % n]; e0 = (b - a).normalized(); e1 = (q - b).normalized(); n0 = V((-e0.y, e0.x)); n1 = V((-e1.y, e1.x)); m = n0 + n1; l = m.length; o.append(b + (m / l * min(k / max(l / 2, .35), 2.2 * k) if l > 1e-4 else n0 * k))
            return o
        f = dict(z=lambda p, d: V((p.x, p.y, d)), x=lambda p, d: V((d, p.y, p.x)), y=lambda p, d: V((p.x, d, p.y)))[axis]; q = [(c * (1 - math.cos(i / cs * math.pi / 2)), c * (1 - math.sin(i / cs * math.pi / 2))) for i in range(cs + 1)]; L = [(d0 + a, b) for a, b in q] + [(d1 - a, b) for a, b in q[::-1]] if c else [(d0, 0), (d1, 0)]
        vs = [f(p, d) for d, k in L for p in inset(k)]; m = len(L); s.add(vs, [tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))] + [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)], mat)
    def layers(s, poly, L, mat, axis='y', caps=(True, True)):
        """同一輪廓依 L=[(沿軸位置, 內縮量)…] 疊成殼：可做有內腔的盒、蓋。mat 可給每層材質清單。"""
        P2 = [V((p[0], p[1])) for p in poly]; n = len(P2); ar = sum(P2[i].x * P2[(i + 1) % n].y - P2[(i + 1) % n].x * P2[i].y for i in range(n))
        if ar < 0: P2.reverse()
        def inset(k):
            o = []
            for i in range(n): a, b, q = P2[i - 1], P2[i], P2[(i + 1) % n]; e0 = (b - a).normalized(); e1 = (q - b).normalized(); m = V((-e0.y - e1.y, e0.x + e1.x)); l = max(m.length, 1e-6); o.append(b + m / l * min(k / max(l / 2, .35), 2.2 * k) if k >= 0 else b + m / l * k / max(l / 2, .35))
            return o
        f = dict(z=lambda p, d: V((p.x, p.y, d)), x=lambda p, d: V((d, p.y, p.x)), y=lambda p, d: V((p.x, d, p.y)))[axis]; vs = [f(p, d) for d, k in L for p in inset(k)]; m = len(L); fs = ([tuple(reversed(range(n)))] if caps[0] else []) + [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + ([tuple(range((m - 1) * n, m * n))] if caps[1] else [])
        ml = ([mat[0]] if caps[0] else []) + [mat[j] for j in range(m - 1) for _ in range(n)] + ([mat[-1]] if caps[1] else []) if isinstance(mat, (list, tuple)) else mat; s.add(vs, fs, ml)
    def loft(s, secs, mat, caps=(True, True)):
        """逐截面放樣，每個截面點數相同。"""
        n = len(secs[0]); m = len(secs); s.add([V(p) for q in secs for p in q], ([tuple(reversed(range(n)))] if caps[0] else []) + [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + ([tuple(range((m - 1) * n, m * n))] if caps[1] else []), mat)
    def frame(s, out, inn, d0, d1, mat, axis='z', c=0.):
        """四邊框：外框與內框四點，各邊拉成實體。"""
        for i in range(len(out)): j = (i + 1) % len(out); s.extrude([out[i], out[j], inn[j], inn[i]], d0, d1, mat, axis, c)
    def rbox(s, a, b, r, mat, axis='y', c=.01, k=5, cs=1):
        """圓角箱：沿 axis 看過去四角為半徑 r。"""
        lo = [min(p, q) for p, q in zip(a, b)]; hi = [max(p, q) for p, q in zip(a, b)]; u, v, w = dict(y=(0, 2, 1), z=(0, 1, 2), x=(2, 1, 0))[axis]; P = []
        for cx, cy, a0 in ((hi[u] - r, hi[v] - r, 0), (lo[u] + r, hi[v] - r, 90), (lo[u] + r, lo[v] + r, 180), (hi[u] - r, lo[v] + r, 270)): P += [(cx + r * math.cos(math.radians(a0 + 90 * i / k)), cy + r * math.sin(math.radians(a0 + 90 * i / k))) for i in range(k + 1)]
        s.extrude(P, lo[w], hi[w], mat, axis, min(c, (hi[w] - lo[w]) * (.3 if cs == 1 else .49)), cs)
    def quad(s, p, mat, double=False):
        p = [V(q) for q in p]; s.add(p, [tuple(range(len(p)))], mat, False)
        if double: n = (p[1] - p[0]).cross(p[2] - p[0]).normalized() * .0008; s.add([q - n for q in p], [tuple(reversed(range(len(p))))], mat, False)   # 背面錯開 0.8 mm，免得合併頂點時被刪
    def text(s, body, at, size, mat, R=None, d=.004, align='CENTER', font=None, bold=.0):
        c = bpy.data.curves.new('t', 'FONT'); c.body = body; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.resolution_u = 2; c.extrude = d / 2; c.offset = size * bold
        if font: c.font = font
        o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); M = tr(*at) @ (R or Matrix.Identity(4)); keep = [p for p in me.polygons if p.normal.z > -.5]
        s.add([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in keep], mat, False); bpy.data.objects.remove(o); bpy.data.curves.remove(c)

    def build(s, name, col, parent=None, loc=(0, 0, 0), angle=38, uv=None):
        me = bpy.data.meshes.new(name); me.from_pydata([conv(p) for p in s.v], [], s.f); mats = sorted(set(s.m))
        for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set('material_index', [mats.index(m) for m in s.m]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle))
        ul = me.uv_layers.new(name='UVMap').data; S = uv or {}
        for p in me.polygons:
            n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); su, sv = S.get(me.materials[p.material_index].name, (2, 2))
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co; w = (c.x + loc[0], c.z + loc[1], -c.y + loc[2]) if su > 0 else (c.x, c.z, -c.y); a = abs(su); ul[li].uv = ((w[0] / a, -w[2] / sv) if ax == 2 else (w[2] / a, w[1] / sv) if ax == 0 else (w[0] / a, w[1] / sv))
        return place(name, me, col, parent, loc)
def place(name, me, col, parent=None, loc=(0, 0, 0), ry=0):
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = conv(loc); o.rotation_euler = (0, 0, math.radians(ry)); o.parent = parent; return o

# ---------- 可拼貼貼圖（numpy 產生，內嵌進檔案） ----------
def lin(h): return np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)], np.float32)
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def fbm(H, W, p, octv, seed, sx=1):
    """週期性雜訊，輸出約 0–1。"""
    rng = np.random.default_rng(seed); o = np.zeros((H, W), np.float32); amp, tot = 1., 0.
    for k in range(octv):
        ph, pw = p * 2 ** k, max(1, int(p * 2 ** k * sx)); g = rng.random((ph, pw), np.float32); y = np.arange(H) * ph / H; x = np.arange(W) * pw / W; j = y.astype(int); i = x.astype(int); fy = (y - j)[:, None]; fx = (x - i)[None]; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[j][:, i]; b = g[j][:, (i + 1) % pw]; c = g[(j + 1) % ph][:, i]; d = g[(j + 1) % ph][:, (i + 1) % pw]; o += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= .55
    return np.clip((o / tot - .5) * 1.7 + .5, 0, 1)
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(a) == 3 or np.ndim(b) == 3 or np.shape(b) == (3,) else t)
def normal(h, px):
    """高度（公尺）→ 切線空間法線，px 為每公尺像素。"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * px / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * px / 2; n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def save(a, path, space):
    """上列為圖片頂端；存成檔案再內嵌。"""
    H, W = a.shape[:2]; k = a.shape[2]; im = bpy.data.images.new('tmp', W, H, alpha=k == 4); im.colorspace_settings.name = 'sRGB' if space == 'sRGB' else 'Non-Color'
    b = np.ones((H, W, 4), np.float32); b[..., :k] = np.clip(a, 0, 1); im.pixels.foreach_set(b[::-1].ravel()); im.filepath_raw = path; im.file_format = 'JPEG' if path.endswith('.jpg') else 'PNG'; im.save(quality=90) if path.endswith('.jpg') else im.save(); bpy.data.images.remove(im)
    im = bpy.data.images.load(path); im.colorspace_settings.name = 'sRGB' if space == 'sRGB' else 'Non-Color'; im.pack(); return im

def pbr(name, base=None, orm=None, nrm=None, color=None, rough=.6, metal=0, alpha=None, emit=None, orm_uv=None, double=False, vcol=False, nstr=1):
    """標準 PBR 材質，節點接法能直接對應 glTF。"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; m.use_backface_culling = not double
    def tex(im, uv=None):
        t = N('ShaderNodeTexImage'); t.image = im
        if uv: u = N('ShaderNodeUVMap'); u.uv_map = uv; L(u.outputs[0], t.inputs[0])
        return t
    if color: b.inputs['Base Color'].default_value = (*lin(color), 1)
    if base:
        t = tex(base); c = t.outputs[0]
        if vcol: x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'; L(c, x.inputs[6]); L(vc.outputs[0], x.inputs[7]); c = x.outputs[2]
        L(c, b.inputs['Base Color'])
        if alpha == 'tex': L(t.outputs[1], b.inputs['Alpha'])
    elif vcol: vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'; L(vc.outputs[0], b.inputs['Base Color'])
    if isinstance(alpha, float): b.inputs['Alpha'].default_value = alpha
    if alpha: m.surface_render_method = 'BLENDED'
    if orm:
        t = tex(orm, orm_uv); s = N('ShaderNodeSeparateColor'); L(t.outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic']); g = bpy.data.node_groups.get('glTF Material Output')
        if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        q = N('ShaderNodeGroup'); q.node_tree = g; L(s.outputs[0], q.inputs[0])
    if nrm: t = tex(nrm); q = N('ShaderNodeNormalMap'); q.inputs[0].default_value = nstr; q.uv_map = 'UVMap'; L(t.outputs[0], q.inputs[1]); L(q.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*lin(emit[0]), 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m

# ---------- 程序材質 → 烘成圖集 ----------
class Nd:
    """節點運算小工具。"""
    def __init__(s, nt): s.nt = nt
    def n(s, t, **k):
        x = s.nt.nodes.new(t)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def set(s, sock, v):
        if hasattr(v, 'is_output'): s.nt.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0.):
        x = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)): s.set(x.inputs[i], v)
        return x.outputs[0]
    def ramp(s, x, a, b): q = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [s.set(q.inputs[i], v) for i, v in enumerate((x, a, b, 0., 1.))]; return q.outputs[0]
    def mix(s, t, a, b): q = s.n('ShaderNodeMix', data_type='RGBA'); s.set(q.inputs[0], t); s.set(q.inputs[6], a); s.set(q.inputs[7], b); return q.outputs[2]
    def fmix(s, t, a, b): q = s.n('ShaderNodeMix', data_type='FLOAT'); s.set(q.inputs[0], t); s.set(q.inputs[2], a); s.set(q.inputs[3], b); return q.outputs[0]
    def noise(s, co, sc, det=5, st=(1, 1, 1)): mp = s.n('ShaderNodeMapping'); s.set(mp.inputs[0], co); mp.inputs[3].default_value = st; q = s.n('ShaderNodeTexNoise'); s.set(q.inputs['Vector'], mp.outputs[0]); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = det; return q.outputs[0]
SCALE = [1.]   # 磨耗尺度：小道具用小於 1 的值，讓刮痕與積垢跟著縮
def proc(name, base, rough=.5, metal=0., edge=.6, wear='#9ba3a3', primer='#8d8672', grime=.5, dirt='#2b2a24', streak=.35, scuff=None, rust=0., var=.16, shine=0., fade=0.):
    """烤漆／金屬的磨耗：倒角邊露底、縫隙積垢、雨水流痕、指定高度的擦痕。只放進底色與粗糙度，沒有陰影。"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); d = Nd(nt); C = lambda h: (*lin(h), 1)
    co = d.n('ShaderNodeTexCoord').outputs['Object']; ge = d.n('ShaderNodeNewGeometry'); bv = d.n('ShaderNodeBevel', samples=6); S = SCALE[0]; bv.inputs[0].default_value = .022 * S; dt = d.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); nt.links.new(bv.outputs[0], dt.inputs[0]); nt.links.new(ge.outputs['True Normal'], dt.inputs[1]); ed = d.m('SUBTRACT', 1., dt.outputs[1])
    ao = d.n('ShaderNodeAmbientOcclusion', samples=8, only_local=True); ao.inputs['Distance'].default_value = .16 * S; cav = d.m('SUBTRACT', 1., ao.outputs[1])
    n1 = d.noise(co, 1.1 / S); n2 = d.noise(co, 7. / S); n3 = d.noise(co, 42. / S, 3); sp = d.n('ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs['Normal'], sp.inputs[0]); hp = d.n('ShaderNodeSeparateXYZ'); nt.links.new(co, hp.inputs[0])
    ew = d.m('MULTIPLY', d.ramp(ed, .02, .16), d.ramp(cav, .55, .2)); chip = d.ramp(d.m('ADD', d.m('MULTIPLY', ew, edge), d.m('MULTIPLY', d.m('SUBTRACT', n2, .5), 1.1)), .52, .6); spot = d.ramp(d.m('ADD', n2, d.m('MULTIPLY', n3, .35)), .93 - edge * .06, .97 - edge * .06); w = d.m('MAXIMUM', chip, spot)
    if scuff: z0, z1, a = scuff; h = hp.outputs[2]; band = d.m('MULTIPLY', d.ramp(h, z0 - .06, z0), d.ramp(h, z1 + .06, z1)); sn = d.noise(co, 5. / S, 6, (.35, .35, 7)); w = d.m('MAXIMUM', w, d.m('MULTIPLY', d.ramp(sn, .62 - a * .12, .68 - a * .1), band))
    prim = d.ramp(d.m('ADD', d.m('MULTIPLY', ew, edge), d.m('MULTIPLY', d.m('SUBTRACT', n2, .5), 1.1)), .4, .47)
    st = d.m('MULTIPLY', d.m('MULTIPLY', d.ramp(d.noise(co, 4. / S, 5, (3.2, 3.2, .22)), .52, .74), d.ramp(d.m('ABSOLUTE', sp.outputs[2]), .6, .25)), streak); top = d.m('MULTIPLY', d.ramp(sp.outputs[2], .6, .95), d.m('MULTIPLY', d.ramp(n1, .4, .7), .6))
    g = d.m('MINIMUM', 1., d.m('ADD', d.m('MULTIPLY', d.m('MAXIMUM', d.ramp(d.m('ADD', cav, d.m('MULTIPLY', d.m('SUBTRACT', n1, .5), .5)), .3, .75), top), grime), st)); v = d.m('ADD', 1. - var, d.m('MULTIPLY', n1, var * 2))
    vb = d.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); vb.inputs[0].default_value = 1; vb.inputs[6].default_value = C(base); cc = d.n('ShaderNodeCombineColor'); [nt.links.new(v, cc.inputs[i]) for i in range(3)]; nt.links.new(cc.outputs[0], vb.inputs[7])
    if fade: vb = d.mix(d.m('MULTIPLY', d.ramp(d.m('ADD', n1, d.m('MULTIPLY', d.m('SUBTRACT', n2, .5), .5)), .44, .62), fade), vb.outputs[2], C(primer)).node
    c = d.mix(prim, vb.outputs[2], C(primer)) if metal < .5 else vb.outputs[2]; wc = d.mix(d.m('MULTIPLY', d.ramp(n1, .5, .6), rust), C(wear), C('#6e3f24')); c = d.mix(w, c, wc); c = d.mix(d.m('MULTIPLY', g, .8), c, C(dirt))
    if rust: rm = d.m('MULTIPLY', d.ramp(d.m('ADD', n2, d.m('MULTIPLY', cav, .35)), .72 - rust * .15, .82 - rust * .1), rust); c = d.mix(rm, c, C('#7a4526'))
    r = d.fmix(w, d.m('ADD', rough, d.m('MULTIPLY', d.m('SUBTRACT', n2, .5), .28)), .36 - shine); r = d.fmix(g, r, .82); me = d.m('MULTIPLY', d.fmix(w, metal, .9), d.m('SUBTRACT', 1., g))
    bp = d.n('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .004 * S; hh = d.m('ADD', d.m('MULTIPLY', w, -.6), d.m('MULTIPLY', n3, .25)); d.set(bp.inputs['Height'], hh)
    orm = d.n('ShaderNodeCombineColor'); a2 = d.n('ShaderNodeAmbientOcclusion', samples=12, only_local=True); a2.inputs['Distance'].default_value = .5 * S; d.set(orm.inputs[0], a2.outputs[1]); d.set(orm.inputs[1], r); d.set(orm.inputs[2], me)
    em = d.n('ShaderNodeEmission', name='EM'); pb = d.n('ShaderNodeBsdfPrincipled', name='PB'); nt.links.new(bp.outputs[0], pb.inputs['Normal']); d.set(pb.inputs['Base Color'], c); d.set(pb.inputs['Roughness'], r); d.set(pb.inputs['Metallic'], me); out = d.n('ShaderNodeOutputMaterial', name='OUT'); nt.links.new(pb.outputs[0], out.inputs[0])
    m['src'] = '|'.join((c.node.name, c.identifier, orm.name)); m.use_fake_user = True; return m

def _unwrap(objs, size, sel):
    """展 UV。比 3 像素還窄的 UV 島烘不到東西，改貼到同材質的小色塊；M_ 開頭的面保留原本的 UV。"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True); info = []
    def select(o, m): me = o.data; me.vertices.foreach_set('select', np.zeros(len(me.vertices), bool)); me.edges.foreach_set('select', np.zeros(len(me.edges), bool)); me.polygons.foreach_set('select', m); me.update()
    for o in objs: me = o.data; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); own = np.array(['src' in m for m in me.materials])[mi]; (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).active = True; select(o, own); info.append(dict(o=o, mi=mi, own=own))
    sel(objs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0); bpy.ops.object.mode_set(mode='OBJECT'); W = []; base = 0
    for q in info:
        me = q['o'].data; n = len(me.loops); lv = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', lv); u = np.empty(n * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2).astype(float); nf = len(me.polygons); tot = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', tot); lf = np.repeat(np.arange(nf), tot); st_ = np.concatenate([[0], np.cumsum(tot)[:-1]]); ar = np.empty(nf); me.polygons.foreach_get('area', ar)
        key = np.unique(np.column_stack([lv, np.round(u * 1e5).astype(np.int64), q['mi'][lf]]), axis=0, return_inverse=True)[1].ravel(); lab = connected_components(coo_matrix((np.ones(n), (lf, nf + key)), shape=(nf + key.max() + 1,) * 2), directed=False)[1][:nf]; ids = np.unique(lab, return_inverse=True)[1].ravel()
        nx = np.arange(n) + 1; nx[st_ + tot - 1] = st_; cr = u[:, 0] * u[nx, 1] - u[nx, 0] * u[:, 1]; au = np.abs(np.bincount(lf, cr, nf)) / 2; k = ids.max() + 1; A3 = np.bincount(ids, ar, k); AU = np.bincount(ids, au, k); sc = np.sqrt(np.maximum(A3, 1e-12) / np.maximum(AU, 1e-14)); li = ids[lf]; lo = np.full((k, 2), 1e9); hi = -lo; np.minimum.at(lo, li, u); np.maximum.at(hi, li, u); c = (lo + hi) / 2; un = (u - c[li]) * sc[li][:, None]; ext = np.minimum((hi - lo) * sc[:, None], 1e4); mat = np.zeros(k, np.int32); mat[ids] = q['mi']; own = np.zeros(k, bool); own[ids] = q['own']
        q.update(u0=u, un=un, li=li, ids=ids, ext=ext, wid=np.minimum(A3 / np.maximum(ext.max(1), 1e-9), ext.min(1)), mat=mat, isl=own)
    E = np.vstack([q['ext'][q['isl']] for q in info]); wd = np.concatenate([q['wid'][q['isl']] for q in info]); keep = np.ones(len(E), bool)
    for _ in range(6):   # 估像素密度與窄島互相收斂
        a, b = 1e-3, 1e5
        for _ in range(50): k = (a * b) ** .5; a, b = (k, b) if ((E[keep] * k + 4).prod(1)).sum() < .74 * size * size else (a, k)
        keep = wd * a > 3.
    k = a; sw = []; need = {}
    for q in info: q['small'] = q['isl'] & ~(q['wid'] * k > 3.); [need.setdefault(q['o'].data.materials[i], None) for i in np.unique(q['mat'][q['small']])]
    d = 18 / k; nm = list(need)   # 每種材質三塊直立色塊，烘出來的花紋才有變化；全部放同一個物件，少烘幾趟
    if nm:
        q4 = ((0, 0), (1, 0), (1, 1), (0, 1)); vs = [(700 + i * 40 + j * 9 + a_ * d, 700 + j * 3, 700 + b_ * d) for i in range(len(nm)) for j in range(3) for a_, b_ in q4]; n4 = len(nm) * 3; me = bpy.data.meshes.new('_sw'); me.from_pydata(vs, [], [tuple(range(4 * j, 4 * j + 4)) for j in range(n4)]); [me.materials.append(m) for m in nm]; me.polygons.foreach_set('material_index', np.repeat(np.arange(len(nm)), 3).astype(np.int32)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([(a_ * d + i * 2 * d, b_ * d + j * 2 * d) for i in range(len(nm)) for j in range(3) for a_, b_ in q4], np.float32).ravel()); o = bpy.data.objects.new('_sw', me); bpy.context.scene.collection.objects.link(o); select(o, np.ones(n4, bool)); sw.append(o)
    put = lambda o, u: o.data.uv_layers['UVMap'].data.foreach_set('uv', u.astype(np.float32).ravel())
    for q in info: put(q['o'], np.where(q['isl'][q['li']][:, None], q['un'], q['u0'])); select(q['o'], (q['isl'] & ~q['small'])[q['ids']])
    sel(objs + sw); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='FRACTION', margin=3 / size, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); fin = []
    box = {}
    if nm: u = np.empty(24 * len(nm), np.float32); sw[0].data.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(len(nm), 3, 4, 2); box = {m: (u[i].mean(1), (u[i].max(1) - u[i].min(1)).min()) for i, m in enumerate(nm)}
    for q in info:
        o = q['o']; me = o.data; u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2).astype(float); sm = q['small'][q['li']]; f = u.copy(); rows = np.nonzero(sm)[0]
        if len(rows): C_ = np.array([box[me.materials[i]][0] if me.materials[i] in box else np.zeros((3, 2)) for i in range(len(me.materials))]); R_ = np.array([box[me.materials[i]][1] if me.materials[i] in box else 0. for i in range(len(me.materials))]); g = q['li'][rows]; mt = q['mat'][g]; s_ = np.minimum(k / size, .6 * R_[mt] / np.maximum(q['ext'][g].max(1), 1e-9)); f[rows] = C_[mt, g % 3] + q['un'][rows] * s_[:, None]
        f = np.where(q['isl'][q['li']][:, None], f, q['u0']); fin.append((o, f)); h = u.copy(); h[sm | ~q['isl'][q['li']]] = -9; put(o, h)
    print(f'UV 圖集 {size}px：{sum(int(q["isl"].sum()) for q in info)} 島，{sum(int(q["small"].sum()) for q in info)} 個窄島改色塊，{k:.0f} px/m', flush=True)
    def hide(): [put(o, f) for o, f in fin]; [bpy.data.objects.remove(o) for o in sw]
    return dict(sw=sw, hide=hide)
def atlas(name, objs, size, out, spp=12, vcol=False, double=False):
    """objs 為各網格的一個代表物件：展 UV、合併裝箱、烘底色／ORM／法線，再換成單一 PBR 材質。"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = False
    sel = lambda L: ([o.select_set(False) for o in bpy.data.objects], [o.select_set(True) for o in L], setattr(bpy.context.view_layer.objects, 'active', L[0]))
    ob = [o for o in objs]; ev = _unwrap(ob, size, sel); baked = ob + ev['sw']; hide = ev['hide']   # hide：不進圖集的面，烘完才放回 UV
    keep = {}; dummy = proc('P__Keep', '#808080')   # M_ 開頭的玻璃、燈、字不進圖集，烘焙時先用替身
    for o in baked:
        L = [m for m in o.data.materials]; keep[o.name] = L
        for i, m in enumerate(L):
            if 'src' not in m: o.data.materials[i] = dummy
    mats = {s.material for o in baked for s in o.material_slots}; res = {}; raw = {}; im_ = {}
    for ps, sp_ in (('base', 'sRGB'), ('orm', 'Non-Color'), ('normal', 'Non-Color')):
        p = os.path.join(out, f'{name}_{ps}.jpg')
        if os.environ.get('REUSE') and os.path.exists(p): q = bpy.data.images.load(p); q.colorspace_settings.name = sp_; q.pack(); q.name = f'T_{name}_{ps}'; res[ps] = q; continue
        sz = size // 2 if ps == 'normal' and size > 2048 else size; im = bpy.data.images.new(f'{name}_{ps}', sz, sz);   # 大圖集的法線減半：凹凸節點要多算三倍
        im.colorspace_settings.name = sp_
        if ps == 'normal': im.generated_color = (.5, .5, 1, 1)
        for m in mats:
            nt = m.node_tree; t = nt.nodes.get('TGT') or nt.nodes.new('ShaderNodeTexImage'); t.name = 'TGT'; t.image = im; nt.nodes.active = t; o = nt.nodes['OUT']; em = nt.nodes['EM']; a, b, q = m['src'].split('|')
            if ps == 'normal': nt.links.new(nt.nodes['PB'].outputs[0], o.inputs[0])
            else: nt.links.new(next(s for s in nt.nodes[a].outputs if s.identifier == b) if ps == 'base' else nt.nodes[q].outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0])
        sc.cycles.samples = max(2, spp // 2) if ps == 'normal' else spp
        for i, o in enumerate(baked): sel([o]); bpy.ops.object.bake(type='NORMAL' if ps == 'normal' else 'EMIT', use_clear=i == 0 and ps != 'normal', margin=0)
        px = np.empty(sz * sz * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(sz, sz, 4); raw[ps] = px; im_[ps] = im
    if raw:   # 全部物件烘完再一起外擴，不會互相蓋掉；遮罩用粗糙度（一定大於 0）
        mask = raw['orm'][..., 1] > .004; near = {}
        for h in {len(q) for q in raw.values()}: k = size // h; near[h] = ndimage.distance_transform_edt(~mask.reshape(h, k, h, k).all((1, 3)), return_distances=False, return_indices=True)
    for ps, im in im_.items():
        sp_ = 'sRGB' if ps == 'base' else 'Non-Color'; p = os.path.join(out, f'{name}_{ps}.jpg'); near_ = near[len(raw[ps])]; px = raw[ps][near_[0], near_[1]]; px[..., 3] = 1; im.pixels.foreach_set(px.astype(np.float32).ravel()); im.update()
        im.filepath_raw = p; im.file_format = 'JPEG'; im.save(quality=94 if ps == 'normal' else 90)
        q = bpy.data.images.load(p); q.colorspace_settings.name = sp_; q.pack(); q.name = f'T_{name}_{ps}'; res[ps] = q
        for m in mats: m.node_tree.nodes['TGT'].image = None
        bpy.data.images.remove(im)
    for m in mats: nt = m.node_tree; t = nt.nodes.get('TGT'); t and nt.nodes.remove(t); nt.links.new(nt.nodes['PB'].outputs[0], nt.nodes['OUT'].inputs[0])
    f = pbr('M_' + name, res['base'], res['orm'], res['normal'], vcol=vcol, double=double)
    hide()
    for o in ob:
        me = o.data; L = keep[o.name]; new = [f] + [m for m in L if 'src' not in m]; mp = np.array([0 if 'src' in m else new.index(m) for m in L]); ix = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', ix); me.materials.clear(); [me.materials.append(m) for m in new]; me.polygons.foreach_set('material_index', mp[ix].astype(np.int32)); me.update()
    dummy.use_fake_user = False; bpy.data.materials.remove(dummy)

def rrect(w, h, r, k=5, cx=0, cy=0):
    """圓角矩形輪廓點。"""
    w /= 2; h /= 2; return [(cx + a * (w - r) + r * math.cos(math.radians(a0 + 90 * i / k)), cy + b * (h - r) + r * math.sin(math.radians(a0 + 90 * i / k))) for a, b, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(k + 1)]
def join(name, items, col, parent=None, loc=(0, 0, 0), angle=38):
    """把已烘好的網格依場地座標矩陣合併成一個；items：[(mesh, Matrix[, 頂點色])]，保留 UV 與材質。"""
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); Ci = C.inverted(); vs, fs, uv, mi, cs, mats, base = [], [], [], [], [], [], 0; hc = any(len(i) > 2 for i in items)
    for it in items:
        me, M = it[0], C @ it[1] @ Ci; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); A = np.array(M); vs.append(co.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]); flip = np.linalg.det(A[:3, :3]) < 0
        ix = [mats.index(m) if m in mats else (mats.append(m), len(mats) - 1)[1] for m in me.materials]; u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2)
        for p in me.polygons: v = [i + base for i in p.vertices]; q = u[p.loop_start:p.loop_start + p.loop_total]; fs.append(v[::-1] if flip else v); uv.append(q[::-1] if flip else q); mi.append(ix[p.material_index])
        cs.append(np.tile(np.array([*(it[2] if len(it) > 2 else (1, 1, 1)), 1], np.float32), (len(me.loops), 1))); base += n
    me = bpy.data.meshes.new(name); me.from_pydata(np.vstack(vs).tolist(), [], fs); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', mi); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.vstack(uv).ravel())
    if hc: ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color', np.vstack(cs).ravel()); me.color_attributes.active_color = ca
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle)); return place(name, me, col, parent, loc)
def vcolor(o, fn):
    """依頂點位置（物件內，場地座標）寫頂點色；fn(xyz)->rgb 線性。"""
    me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = np.clip(np.asarray(fn(np.stack([co[:, 0], co[:, 2], -co[:, 1]], -1)), np.float32), 0, 1); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    ca = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color', np.column_stack([c[li], np.ones(len(li), np.float32)]).astype(np.float32).ravel()); me.color_attributes.active_color = ca; return o
