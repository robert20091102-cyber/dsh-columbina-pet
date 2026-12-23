"""近看鏡位：在一段裡挑不同底材、痕跡最集中的面，離面約 1.35 m、眼高附近，用來檢查第一人稱 0.5–2 m 的材質。"""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def near(root, tag, n=3, dist=1.35):
    import json; W_, D_ = json.loads(root['size']); x0, y0 = root.location.x, root.location.y
    bpy.context.view_layer.update(); L = [o for o in root.children_recursive if o.type == 'MESH' and not o.hide_render]; P, T, own = [], [], []
    for o in L:
        if any(q in o.name for q in ('Sky', 'Wear')): continue
        me = o.data; me.calc_loop_triangles(); b = len(P); P += [o.matrix_world @ q.co for q in me.vertices]; nm = [s.material.name.split('.')[0] for s in o.material_slots]
        for t in me.loop_triangles: T.append(tuple(b + k for k in t.vertices)); own.append(nm[t.material_index])
    bv = BVHTree.FromPolygons(P, T); F = []; z0 = root.location.z
    for o in L:
        if not o.name.startswith('Wear_'): continue
        for f in o.data.polygons:
            c = o.matrix_world @ f.center; m = (o.matrix_world.to_3x3() @ f.normal).normalized()
            if abs(m.z) < .3 and .2 < c.z - z0 < 2.2 and f.area < 2: F.append((c, m))
    if not F: return {}
    Q = np.array([tuple(c) for c, _ in F]); S = []
    for i, (c, m) in enumerate(F):
        e = c + m * dist + m.cross(Vector((0, 0, 1))) * .55; e.z = max(e.z, c.z + .25); h = bv.ray_cast(c + m * .05, -m, .1); d = e - c
        if h[0] is None or bv.ray_cast(c + m * .06, d.normalized(), d.length)[0] is not None or bv.find_nearest(e)[3] < .45: continue
        if not (.3 < e.x - x0 < W_ - .3 and .3 < y0 - e.y < D_ - .3) or any((lambda q: q[0] is not None and q[1].dot(Vector(r)) > 0)(bv.ray_cast(e, Vector(r), 8)) for r in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))): continue   # 只取場內、不在物體裡
        S.append(((np.linalg.norm(Q - np.array(c), axis=1) < 1.1).sum(), i, own[h[2]], e))
    S.sort(key=lambda q: -q[0]); used = []; mats = []; V_ = {}
    for rnd in range(3):
        for _, i, m, e in S:
            c = F[i][0]
            if len(V_) >= n or mats.count(m) > rnd or any((c - u).length < 6 for u in used): continue
            used.append(c); mats.append(m); V_[f'{tag}_near{len(V_) + 1}'] = dict(at=(e.x, e.z, -e.y), to=(c.x, c.z, -c.y), fov=58)
    return V_
