"""一段路或一間房＝一個 Piece：集合、節點群、接點、定位點、匯出。"""
import json, os, sys, math
import bpy, numpy as np
import geo, paint
from geo import *
from paint import *
class Piece:
    def __init__(s, file, id, seg, size, name, y_range=(0, 0), groups=('Floor', 'Shell', 'Props', 'Exterior', 'Points'), **meta):
        s.here = os.path.dirname(os.path.abspath(file)); s.id = id; s.seg = seg; s.W, s.D = size; s.file = f'{id}_{seg}.glb'; os.makedirs(os.path.join(s.here, 'src'), exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True) if bpy.app.background and not bpy.data.filepath else None
        s.col = bpy.data.collections.new(f'{id}_{seg}'); bpy.context.scene.collection.children.link(s.col); s.root = place(f'{id}_{seg}', None, s.col); s.g = {}; [s.group(n) for n in groups]; s.meta = dict(field=id, segment=seg, name=name, size=[s.W, s.D], y_range=list(y_range), **meta); s.pts = {}; s.T = Tex(os.path.join(s.here, 'textures', seg))
        for k, v in s.meta.items(): s.root[k] = v if isinstance(v, (int, float, str)) else json.dumps(v, ensure_ascii=False)
    def group(s, n, parent=None, loc=(0, 0, 0)): s.g[n] = place(n, None, s.col, s.par(parent) if parent else s.root, loc); return s.g[n]
    def par(s, p): return s.g[p] if isinstance(p, str) else p or s.root
    def put(s, g, name, parent=None, loc=(0, 0, 0), **k): o = g.build(name, s.col, s.par(parent), loc, **k); return tinted(o, g) if getattr(g, 'tint', None) else o
    def inst(s, name, src, parent=None, loc=(0, 0, 0), ry=0, scale=None): return place(name, src.data, s.col, s.par(parent), loc, ry, scale)
    def pivot(s, name, loc, parent=None, ry=0, **ex): o = place(name, None, s.col, s.par(parent), loc, ry); s.g[name] = o; s.ex(o, ex); s.meta.setdefault('pivots', {})[name] = dict(at=[round(v, 3) for v in loc], **ex); return o
    @staticmethod
    def ex(o, d): [o.__setitem__(k, v if isinstance(v, (int, float, str)) else json.dumps(v, ensure_ascii=False)) for k, v in d.items()]
    def pt(s, name, x, z, y=0., ry=0, **ex): o = place(name, None, s.col, s.g['Points'], (x, y, z), ry); s.ex(o, dict(kind='marker', **ex)); s.pts[name] = [round(float(v), 3) for v in (x, y, z)]; return o
    def ports(s, h=None):
        """南端 In、北端 Out：接點地高 0、淨寬 6、淨高 5。"""
        s.pt('In', s.W / 2, s.D, 0, width=6, height=5, facing='S'); s.pt('Out', s.W / 2, 0, 0, width=6, height=5, facing='N')
    def limit(s, poly, name='Limit'):
        o = place(name, None, s.col, s.g['Points']); s.ex(o, dict(kind='boundary', closed=1, polygon_xz=[[round(a, 3), round(b, 3)] for a, b in poly])); s.meta['limit'] = [[round(a, 3), round(b, 3)] for a, b in poly]
        for i, (x, z) in enumerate(poly): place(f'{name}_{i:02d}', None, s.col, o, (x, 0, z))
    def export(s, file=None, roots=None, spec=True):
        import dress; dress.dress(s); file = file or s.file; tree = lambda o: [o] + [q for c in o.children for q in tree(c)]; L = [o for r in (roots or [s.root]) for o in tree(r)]; [o.select_set(o in L) for o in bpy.data.objects]; p = os.path.join(s.here, file)
        bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='AUTO', export_animations=False, export_cameras=False, export_lights=False, export_vertex_color='MATERIAL', export_tangents=False, export_extras=True)
        if spec: s.meta['points'] = s.pts; json.dump(s.meta, open(os.path.join(s.here, 'src', f'{s.id}_{s.seg}.json'), 'w'), ensure_ascii=False, indent=1)
        print('GLB', file, round(os.path.getsize(p) / 1e6, 2), 'MB', sum(len(o.data.loop_triangles) if o.data.calc_loop_triangles() is None else 0 for o in L if o.type == 'MESH'), 'tris', flush=True)
    def save(s):
        p = os.path.join(s.here, 'src', f'{s.id}_{s.seg}.blend'); [bpy.data.images.remove(i) for i in list(bpy.data.images) if not i.users]
        for i in bpy.data.images:   # 共用底材連到 art/boss/textures/；場地專屬的標牌、天空等內嵌（各場的 textures/ 不進版控）
            if i.filepath and os.path.exists(bpy.path.abspath(i.filepath)): 
                f = bpy.path.abspath(i.filepath)
                if os.path.dirname(os.path.abspath(f)) != os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures'): i.packed_file or i.pack(); continue
                i.packed_file and i.unpack(method='REMOVE'); i.filepath = i.filepath_raw = '//' + os.path.relpath(f, os.path.dirname(p))
        bpy.ops.wm.save_as_mainfile(filepath=p, compress=True, copy=True)
def dome(R=420, h=-60, n=40, k=10):
    """天空罩：不受光材質，可單獨隱藏改用遊戲自己的天空。"""
    g = G(); q = lambda i, j: V((R * math.cos(i / n * math.tau) * math.cos(j / k * math.pi / 2), h + (R * 1.0) * math.sin(j / k * math.pi / 2) if j else h, R * math.sin(i / n * math.tau) * math.cos(j / k * math.pi / 2)))
    for i in range(n):
        for j in range(k):
            a, b, c, d = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1); v = lambda t: min(.998, max(.002, t / k * 1.0)); g.add([a, b, c, d], [(0, 1, 2, 3)], 'Sky#ffffff', False, [((i / n * 2, v(j)), ((i + 1) / n * 2, v(j)), ((i + 1) / n * 2, v(j + 1)), (i / n * 2, v(j + 1)))])
    return g
