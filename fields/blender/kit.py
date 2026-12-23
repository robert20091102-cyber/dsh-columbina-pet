"""共用建模工具：全部以遊戲座標（x 東、y 上、z 南）描述，輸出時轉成 Blender 的 Z 向上。
每個基本形同時產生一層外擴反面殼，匯出後就是三渲二的描邊。"""
import math, os
import bpy
from mathutils import Matrix, Vector

LINE = 0.022

def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1.0,)

def shade(h, k):
    return '#' + ''.join('%02x' % max(0, min(255, round(int(h[i:i + 2], 16) * k))) for i in (1, 3, 5))

def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 4, axis)

def tr(x, y, z):
    return Matrix.Translation((x, y, z))

class Mesh:
    def __init__(self, name):
        self.name = name; self.v = []; self.f = []; self.col = []; self.mat = []; self.smooth = []
        self.hv = []; self.hf = []; self.bv = []; self.bh = []; self.T = Matrix.Identity(4); self.bone = None; self.line = LINE

    def add(self, verts, faces, col, mat='toon', smooth=False, hull=None, closed=True):
        if closed:
            vol = 0
            for f in faces:
                a = Vector(verts[f[0]])
                for i in range(1, len(f) - 1):
                    vol += a.dot(Vector(verts[f[i]]).cross(Vector(verts[f[i + 1]])))
            if vol < 0: faces = [tuple(reversed(f)) for f in faces]
        if self.T.determinant() < 0: faces = [tuple(reversed(f)) for f in faces]
        o = len(self.v)
        self.v += [self.T @ Vector(p) for p in verts]; self.bv += [self.bone] * len(verts)
        cols = col if isinstance(col, list) else [col] * len(faces)
        for f, c in zip(faces, cols):
            self.f.append(tuple(i + o for i in f)); self.col.append(hexc(c)); self.mat.append(mat); self.smooth.append(smooth)
        if hull:
            o = len(self.hv)
            self.hv += [self.T @ Vector(p) for p in hull]; self.bh += [self.bone] * len(hull)
            self.hf += [tuple(i + o for i in reversed(f)) for f in faces]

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
        self.add(mk(0), F, col, mat, False, mk(self.line) if line and mat == 'toon' else None)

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
                for p in me.polygons: buf += list(self.col[p.index]) * p.loop_total
                ca.data.foreach_set('color_srgb', buf)
                me.color_attributes.active_color = ca
            else: me.polygons.foreach_set('use_smooth', [True] * len(fs))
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
    m.use_backface_culling = name not in ('leafA', 'leafB', 'glass')
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if name in ('toon', 'glow', 'glass'):
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs[0], bs.inputs['Base Color'])
    base = {'outline': '#141a22', 'leafA': '#7fa04a', 'leafB': '#5c8a3c'}.get(name)
    if base: bs.inputs['Base Color'].default_value = hexc(base)
    return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def export(path, anims=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_animations=anims,
        export_animation_mode='ACTIONS', export_force_sampling=False, export_vertex_color='MATERIAL', export_texcoords=False,
        export_skins=True, export_extras=False, export_optimize_animation_size=False)
