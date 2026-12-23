"""建模與材質工具。幾何一律用場地座標（x 東、y 上、z 南，公尺）描述，只在 build() 轉一次成 Blender (x,-z,y)。"""
import math, os
import bpy, bmesh
import numpy as np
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
            vol = 0
            for f in fs:
                a = vs[f[0]]
                for i in range(1, len(f) - 1): vol += a.dot(vs[f[i]].cross(vs[f[i + 1]]))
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
    def sweep(s, pts, r, mat, n=12, caps=True, closed=False):
        pts = [V(p) for p in pts]; r = r if isinstance(r, (list, tuple)) else [r] * len(pts); N = len(pts); tang = []
        for i in range(N): a = pts[(i - 1) % N] if closed or i else pts[i]; b = pts[(i + 1) % N] if closed or i < N - 1 else pts[i]; tang.append((b - a).normalized())
        t = tang[0]; u = t.cross(V((0, 1, 0)) if abs(t.y) < .9 else V((0, 0, 1))).normalized(); P = []
        for i in range(N): u = (u - tang[i] * u.dot(tang[i])).normalized(); w = tang[i].cross(u); P += [pts[i] + (u * math.cos(k / n * math.tau) + w * math.sin(k / n * math.tau)) * r[i] for k in range(n)]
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
def proc(name, base, rough=.5, metal=0., edge=.6, wear='#9ba3a3', primer='#8d8672', grime=.5, dirt='#2b2a24', streak=.35, scuff=None, rust=0., var=.16, shine=0.):
    """烤漆／金屬的磨耗：倒角邊露底、縫隙積垢、雨水流痕、指定高度的擦痕。只放進底色與粗糙度，沒有陰影。"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); d = Nd(nt); C = lambda h: (*lin(h), 1)
    co = d.n('ShaderNodeTexCoord').outputs['Object']; ge = d.n('ShaderNodeNewGeometry'); bv = d.n('ShaderNodeBevel', samples=6); bv.inputs[0].default_value = .022; dt = d.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); nt.links.new(bv.outputs[0], dt.inputs[0]); nt.links.new(ge.outputs['True Normal'], dt.inputs[1]); ed = d.m('SUBTRACT', 1., dt.outputs[1])
    ao = d.n('ShaderNodeAmbientOcclusion', samples=8, only_local=True); ao.inputs['Distance'].default_value = .16; cav = d.m('SUBTRACT', 1., ao.outputs[1])
    n1 = d.noise(co, 1.1); n2 = d.noise(co, 7.); n3 = d.noise(co, 42., 3); sp = d.n('ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs['Normal'], sp.inputs[0]); hp = d.n('ShaderNodeSeparateXYZ'); nt.links.new(co, hp.inputs[0])
    ew = d.m('MULTIPLY', d.ramp(ed, .02, .16), d.ramp(cav, .55, .2)); chip = d.ramp(d.m('ADD', d.m('MULTIPLY', ew, edge), d.m('MULTIPLY', d.m('SUBTRACT', n2, .5), 1.1)), .52, .6); spot = d.ramp(d.m('ADD', n2, d.m('MULTIPLY', n3, .35)), .93 - edge * .06, .97 - edge * .06); w = d.m('MAXIMUM', chip, spot)
    if scuff: z0, z1, a = scuff; h = hp.outputs[2]; band = d.m('MULTIPLY', d.ramp(h, z0 - .06, z0), d.ramp(h, z1 + .06, z1)); sn = d.noise(co, 5., 6, (.35, .35, 7)); w = d.m('MAXIMUM', w, d.m('MULTIPLY', d.ramp(sn, .62 - a * .12, .68 - a * .1), band))
    prim = d.ramp(d.m('ADD', d.m('MULTIPLY', ew, edge), d.m('MULTIPLY', d.m('SUBTRACT', n2, .5), 1.1)), .4, .47)
    st = d.m('MULTIPLY', d.m('MULTIPLY', d.ramp(d.noise(co, 4., 5, (3.2, 3.2, .22)), .52, .74), d.ramp(d.m('ABSOLUTE', sp.outputs[2]), .6, .25)), streak); top = d.m('MULTIPLY', d.ramp(sp.outputs[2], .6, .95), d.m('MULTIPLY', d.ramp(n1, .4, .7), .6))
    g = d.m('MINIMUM', 1., d.m('ADD', d.m('MULTIPLY', d.m('MAXIMUM', d.ramp(d.m('ADD', cav, d.m('MULTIPLY', d.m('SUBTRACT', n1, .5), .5)), .3, .75), top), grime), st)); v = d.m('ADD', 1. - var, d.m('MULTIPLY', n1, var * 2))
    vb = d.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); vb.inputs[0].default_value = 1; vb.inputs[6].default_value = C(base); cc = d.n('ShaderNodeCombineColor'); [nt.links.new(v, cc.inputs[i]) for i in range(3)]; nt.links.new(cc.outputs[0], vb.inputs[7])
    c = d.mix(prim, vb.outputs[2], C(primer)) if metal < .5 else vb.outputs[2]; wc = d.mix(d.m('MULTIPLY', d.ramp(n1, .5, .6), rust), C(wear), C('#6e3f24')); c = d.mix(w, c, wc); c = d.mix(d.m('MULTIPLY', g, .8), c, C(dirt))
    if rust: rm = d.m('MULTIPLY', d.ramp(d.m('ADD', n2, d.m('MULTIPLY', cav, .35)), .72 - rust * .15, .82 - rust * .1), rust); c = d.mix(rm, c, C('#7a4526'))
    r = d.fmix(w, d.m('ADD', rough, d.m('MULTIPLY', d.m('SUBTRACT', n2, .5), .28)), .36 - shine); r = d.fmix(g, r, .82); me = d.m('MULTIPLY', d.fmix(w, metal, .9), d.m('SUBTRACT', 1., g))
    bp = d.n('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .004; hh = d.m('ADD', d.m('MULTIPLY', w, -.6), d.m('MULTIPLY', n3, .25)); d.set(bp.inputs['Height'], hh)
    orm = d.n('ShaderNodeCombineColor'); a2 = d.n('ShaderNodeAmbientOcclusion', samples=12, only_local=True); a2.inputs['Distance'].default_value = .5; d.set(orm.inputs[0], a2.outputs[1]); d.set(orm.inputs[1], r); d.set(orm.inputs[2], me)
    em = d.n('ShaderNodeEmission', name='EM'); pb = d.n('ShaderNodeBsdfPrincipled', name='PB'); nt.links.new(bp.outputs[0], pb.inputs['Normal']); d.set(pb.inputs['Base Color'], c); d.set(pb.inputs['Roughness'], r); d.set(pb.inputs['Metallic'], me); out = d.n('ShaderNodeOutputMaterial', name='OUT'); nt.links.new(pb.outputs[0], out.inputs[0])
    m['src'] = '|'.join((c.node.name, c.identifier, orm.name)); m.use_fake_user = True; return m

def atlas(name, objs, size, out, spp=12):
    """objs 為各網格的一個代表物件：展 UV、合併裝箱、烘底色／ORM／法線，再換成單一 PBR 材質。"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = False
    sel = lambda L: ([o.select_set(False) for o in bpy.data.objects], [o.select_set(True) for o in L], setattr(bpy.context.view_layer.objects, 'active', L[0]))
    baked = [o for o in objs]; sel(baked); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='FRACTION', margin=3 / size, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    mats = {s.material for o in baked for s in o.material_slots}; res = {}
    for ps, sp_ in (('base', 'sRGB'), ('orm', 'Non-Color'), ('normal', 'Non-Color')):
        p = os.path.join(out, f'{name}_{ps}.' + ('png' if ps == 'normal' else 'jpg'))
        if os.environ.get('REUSE') and os.path.exists(p): q = bpy.data.images.load(p); q.colorspace_settings.name = sp_; q.pack(); q.name = f'T_{name}_{ps}'; res[ps] = q; continue
        im = bpy.data.images.new(f'{name}_{ps}', size, size); im.colorspace_settings.name = sp_
        if ps == 'normal': im.generated_color = (.5, .5, 1, 1)
        for m in mats:
            nt = m.node_tree; t = nt.nodes.get('TGT') or nt.nodes.new('ShaderNodeTexImage'); t.name = 'TGT'; t.image = im; nt.nodes.active = t; o = nt.nodes['OUT']; em = nt.nodes['EM']; a, b, q = m['src'].split('|')
            if ps == 'normal': nt.links.new(nt.nodes['PB'].outputs[0], o.inputs[0])
            else: nt.links.new(next(s for s in nt.nodes[a].outputs if s.identifier == b) if ps == 'base' else nt.nodes[q].outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0])
        for i, o in enumerate(baked): sel([o]); bpy.ops.object.bake(type='NORMAL' if ps == 'normal' else 'EMIT', use_clear=i == 0 and ps != 'normal', margin=6)
        im.filepath_raw = p; im.file_format = 'PNG' if ps == 'normal' else 'JPEG'; im.save(quality=90) if ps != 'normal' else im.save()
        q = bpy.data.images.load(p); q.colorspace_settings.name = sp_; q.pack(); q.name = f'T_{name}_{ps}'; res[ps] = q
        for m in mats: m.node_tree.nodes['TGT'].image = None
        bpy.data.images.remove(im)
    for m in mats: nt = m.node_tree; t = nt.nodes.get('TGT'); t and nt.nodes.remove(t); nt.links.new(nt.nodes['PB'].outputs[0], nt.nodes['OUT'].inputs[0])
    f = pbr('M_' + name, res['base'], res['orm'], res['normal'])
    for o in baked: o.data.materials.clear(); o.data.materials.append(f); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.data.update()
