"""共用建模工具：全部以遊戲座標（x 東、y 上、z 南）描述，輸出時轉成 Blender 的 Z 向上。
每個基本形同時產生一層外擴反面殼，匯出後就是三渲二的描邊。"""
import math, os
import bpy
from mathutils import Matrix, Vector

LINE = 0.022

# 顏色可帶材質尾碼，寫進頂點色 alpha：@p 烤漆、@m 裸金屬、@w 濕亮；發光面用 @e<強度>
GLOW = 1.0
SURF = {'p': .8, 'm': .55, 'w': .3}
def hexc(h):
    a = GLOW
    if '@' in h: h, k = h.split('@'); a = min(1, float(k[1:]) / 8) if k[0] == 'e' else SURF[k]
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (a,)

def shade(h, k):
    h, _, t = h.partition('@')
    return '#' + ''.join('%02x' % max(0, min(255, round(int(h[i:i + 2], 16) * k))) for i in (1, 3, 5)) + ('@' + t if t else '')

def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 4, axis)

def tr(x, y, z):
    return Matrix.Translation((x, y, z))

class Mesh:
    def __init__(self, name):
        self.name = name; self.v = []; self.f = []; self.col = []; self.mat = []; self.smooth = []
        self.hv = []; self.hf = []; self.bv = []; self.bh = []; self.T = Matrix.Identity(4); self.bone = None; self.line = LINE; self.bevel = .035

    def add(self, verts, faces, col, mat='toon', smooth=False, hull=None, closed=True):
        def outward(vs, fs):
            vol = 0
            for f in fs:
                a = Vector(vs[f[0]])
                for i in range(1, len(f) - 1): vol += a.dot(Vector(vs[f[i]]).cross(Vector(vs[f[i + 1]])))
            return [tuple(reversed(f)) for f in fs] if vol < 0 else fs
        if closed: faces = outward(verts, faces)
        if isinstance(hull, tuple): hull = (hull[0], outward(*hull))
        if isinstance(hull, tuple) and self.T.determinant() < 0: hull = (hull[0], [tuple(reversed(f)) for f in hull[1]])
        if self.T.determinant() < 0: faces = [tuple(reversed(f)) for f in faces]
        o = len(self.v)
        self.v += [self.T @ Vector(p) for p in verts]; self.bv += [self.bone] * len(verts)
        cols = col if isinstance(col, list) else [col] * len(faces)
        for f, c in zip(faces, cols):
            self.f.append(tuple(i + o for i in f)); self.col.append(hexc(c)); self.mat.append(mat); self.smooth.append(smooth)
        if hull and self.line:
            hull, hf = hull if isinstance(hull, tuple) else (hull, faces); o = len(self.hv)
            self.hv += [self.T @ Vector(p) for p in hull]; self.bh += [self.bone] * len(hull)
            self.hf += [tuple(i + o for i in reversed(f)) for f in hf]

    # --- 基本形 ---
    def box(self, x, y, z, w, h, d, col, mat='toon', top=(1, 1), line=True, R=None):
        """中心底部在 (x,y,z)。top 為頂面縮放。"""
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        def mk(t):
            out = []
            for yy, sx, sz in ((-t, 1, 1), (h + t, top[0], top[1])):
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    out.append(Vector((a * (w / 2 * sx + t), yy, b * (d / 2 * sz + t))))
            M = tr(x, y, z) @ (R or Matrix.Identity(4))
            return [M @ p for p in out]
        hull = (mk(self.line), F) if line and mat == 'toon' else None; lo = min(w * min(1, top[0]), h, d * min(1, top[1])); b = min(self.bevel, lo * .22)
        if mat != 'toon' or lo < .09 or not self.bevel: return self.add(mk(0), F, col, mat, False, hull)
        # 倒角：每個角三個點，邊緣才接得到高光
        V, ix = [], {}
        for j in (0, 1):
            for a in (-1, 1):
                for c in (-1, 1):
                    sx, sz = (1, 1) if j == 0 else top; X, Y, Z = a * w / 2 * sx, j * h, c * d / 2 * sz; dy = b if j == 0 else -b
                    for k, q in enumerate(((X, Y + dy, Z - c * b), (X - a * b, Y, Z - c * b), (X - a * b, Y + dy, Z))): ix[(a, j, c, k)] = len(V); V.append(Vector(q))
        S = (-1, 1); G = [[ix[(a, 0, -1, 0)], ix[(a, 0, 1, 0)], ix[(a, 1, 1, 0)], ix[(a, 1, -1, 0)]] for a in S]
        G += [[ix[(-1, j, -1, 1)], ix[(1, j, -1, 1)], ix[(1, j, 1, 1)], ix[(-1, j, 1, 1)]] for j in (0, 1)] + [[ix[(-1, 0, c, 2)], ix[(1, 0, c, 2)], ix[(1, 1, c, 2)], ix[(-1, 1, c, 2)]] for c in S]
        G += [[ix[(a, j, -1, 0)], ix[(a, j, 1, 0)], ix[(a, j, 1, 1)], ix[(a, j, -1, 1)]] for a in S for j in (0, 1)] + [[ix[(-1, j, c, 1)], ix[(1, j, c, 1)], ix[(1, j, c, 2)], ix[(-1, j, c, 2)]] for j in (0, 1) for c in S]
        G += [[ix[(a, 0, c, 0)], ix[(a, 1, c, 0)], ix[(a, 1, c, 2)], ix[(a, 0, c, 2)]] for a in S for c in S] + [[ix[(a, j, c, k)] for k in range(3)] for a in S for j in (0, 1) for c in S]
        mid = Vector((0, h / 2, 0)); O = []
        for f in G:
            n = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]]); ce = sum((V[i] for i in f), Vector()) / len(f); O.append(tuple(f) if n.dot(ce - mid) > 0 else tuple(reversed(f)))
        M = tr(x, y, z) @ (R or Matrix.Identity(4)); self.add([M @ q for q in V], O, col, mat, False, hull)

    def slab(self, r, y, h, col, inset=0, **k):
        """以場地矩形 [x,z,w,d] 放置。"""
        x, z, w, d = r
        self.box(x + w / 2, y, z + d / 2, w - inset * 2, h, d - inset * 2, col, **k)

    def cyl(self, a, b, r0, col, r1=None, n=10, mat='toon', line=True, smooth=True, caps=True):
        r1 = r0 if r1 is None else r1
        a, b = Vector(a), Vector(b); ax = (b - a).normalized()
        u = ax.cross(Vector((0, 1, 0)) if abs(ax.y) < .9 else Vector((1, 0, 0))).normalized(); w = ax.cross(u)
        def mk(t):
            out = []
            for p, r, e in ((a, r0, -t), (b, r1, t)):
                for i in range(n):
                    g = i / n * math.tau
                    out.append(p + ax * e + (u * math.cos(g) + w * math.sin(g)) * (r + t))
            return out
        side = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        F = side + ([tuple(reversed(range(n))), tuple(range(n, 2 * n))] if caps else [])
        self.add(mk(0), F, col, mat, smooth, mk(self.line) if line and mat == 'toon' else None)

    def ball(self, x, y, z, rx, ry, rz, col, n=10, m=7, mat='toon', line=True, lo=0.0, hi=1.0, R=None):
        """lo/hi 為由底到頂的比例，可做半球（頭髮、頭盔）。"""
        def mk(t):
            out = []
            for j in range(m + 1):
                ph = -math.pi / 2 + math.pi * (lo + (hi - lo) * j / m)
                for i in range(n):
                    g = i / n * math.tau
                    out.append(Vector(((rx + t) * math.cos(ph) * math.cos(g), (ry + t) * math.sin(ph), (rz + t) * math.cos(ph) * math.sin(g))))
            M = tr(x, y, z) @ (R or Matrix.Identity(4))
            return [M @ p for p in out]
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
        F += [tuple(reversed(range(n))), tuple(range(m * n, (m + 1) * n))]
        self.add(mk(0), F, col, mat, True, mk(self.line) if line and mat == 'toon' else None)

    def quad(self, pts, col, mat='toon'):
        self.add(pts, [tuple(range(len(pts)))], col, mat, False, None, closed=False)

    def beam(self, ring0, ring1, col, a=1.0):
        """體積光：由 ring0（亮）漸淡到 ring1；頂點色逐點給，alpha 即強度。"""
        n = len(ring0); o = len(self.v); self.v += [self.T @ Vector(p) for p in ring0 + ring1]; self.bv += [None] * 2 * n
        for i in range(n):
            f = (i, (i + 1) % n, n + (i + 1) % n, n + i); self.f.append(tuple(k + o for k in f)); self.mat.append('beam'); self.smooth.append(True)
            c = hexc(col)[:3]; self.col.append([c + (a if k < n else 0.0,) for k in f])

    def pipe(self, pts, r, col, n=8, flange=None, mat='toon'):
        for a, b in zip(pts, pts[1:]):
            self.cyl(a, b, r, col, n=n, mat=mat)
        for p in pts[1:-1]:
            self.ball(*p, r * 1.12, r * 1.12, r * 1.12, col, n=n, m=5, mat=mat)
        if flange:
            for a, b in zip(pts, pts[1:]):
                a, b = Vector(a), Vector(b); L = (b - a).length; ax = (b - a) / L; k = max(1, int(L / 4))
                for i in range(k):
                    c = a + ax * L * (i + .5) / k
                    self.cyl(c - ax * .07, c + ax * .07, r * 1.35, flange, n=n)

    def rail(self, a, b, col, h=1.05, step=1.8):
        """欄杆：共用於四張工業場。"""
        a, b = Vector(a), Vector(b); L = (b - a).length; k = max(1, round(L / step))
        for y in (h, h * .55): self.cyl(a + Vector((0, y, 0)), b + Vector((0, y, 0)), .035, col, n=5, line=False)
        for i in range(k + 1):
            p = a.lerp(b, i / k); self.cyl(p, p + Vector((0, h, 0)), .04, col, n=5, line=False)

    # --- 輸出 ---
    def split(self):
        """把受光的實體與發光／透明面拆成兩個網格，前者才烘光照。"""
        g = Mesh(self.name + '_fx'); keep = [i for i, q in enumerate(self.mat) if q == 'toon']; rest = [i for i, q in enumerate(self.mat) if q != 'toon']
        g.v, g.bv, g.line = self.v, self.bv, 0
        for a in ('f', 'col', 'mat', 'smooth'): v = getattr(self, a); setattr(g, a, [v[i] for i in rest]); setattr(self, a, [v[i] for i in keep])
        return g

    def build(self, parent=None, rig=None, pivot=(0, 0, 0), smooth_deg=42):
        """建立本體與描邊兩個物件；pivot 為遊戲座標的原點。"""
        pv = Vector(pivot); objs = []
        conv = lambda p: ((p - pv).x, -(p - pv).z, (p - pv).y)
        used = sorted(set(self.mat))
        for part in ('body', 'line'):
            vs, fs = (self.v, self.f) if part == 'body' else (self.hv, self.hf)
            if not fs: continue
            me = bpy.data.meshes.new(self.name + ('' if part == 'body' else '_line'))
            me.from_pydata([conv(p) for p in vs], [], fs)
            for m in (used if part == 'body' else ['outline']): me.materials.append(material(m))
            if part == 'body':
                me.polygons.foreach_set('material_index', [used.index(m) for m in self.mat])
                me.polygons.foreach_set('use_smooth', self.smooth)
                me.set_sharp_from_angle(angle=math.radians(smooth_deg))
                ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
                buf = []
                for p in me.polygons:
                    c = self.col[p.index]; buf += [q for v in c for q in v] if isinstance(c, list) else list(c) * p.loop_total
                ca.data.foreach_set('color_srgb', buf)
                me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
            else: me.polygons.foreach_set('use_smooth', [True] * len(fs))
            if part == 'body':
                me.update(); used_v = {i for f in fs for i in f}
                if len(used_v) < len(vs):
                    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
            me.update()
            ob = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(ob)
            ob.location = conv(pv + pv) if part == 'body' or not objs else (0, 0, 0)
            if part == 'line' and objs: ob.parent = objs[0]
            elif parent: ob.parent = parent
            if rig:
                bones = self.bv if part == 'body' else self.bh
                for bn in set(bones):
                    g = ob.vertex_groups.new(name=bn); g.add([i for i, q in enumerate(bones) if q == bn], 1.0, 'REPLACE')
                ob.parent = rig; ob.modifiers.new('rig', 'ARMATURE').object = rig
            objs.append(ob)
        return objs[0]

def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.use_backface_culling = name not in ('leafA', 'leafB', 'glass', 'beam')
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if name in ('toon', 'glow', 'glass', 'beam'):
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs[0], bs.inputs['Base Color']); nt.links.new(vc.outputs[1], bs.inputs['Alpha'])
    base = {'outline': '#141a22', 'leafA': '#7fa04a', 'leafB': '#5c8a3c'}.get(name)
    if base: bs.inputs['Base Color'].default_value = hexc(base)
    return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def export(path, anims=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_animations=anims,
        export_animation_mode='ACTIONS', export_force_sampling=False, export_vertex_color='MATERIAL', export_texcoords=True,
        export_skins=True, export_extras=False, export_optimize_animation_size=False)
