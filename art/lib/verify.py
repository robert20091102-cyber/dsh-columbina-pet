"""python verify.py <資料夾> ：依 spec.json 重新匯入每個 GLB，量測尺寸、走道、遮擋、背面、重疊面、活動件，寫出 verify.json。"""
import json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
H = os.path.abspath(sys.argv[1]); SP = json.load(open(H + '/spec.json')); F = SP['field']; OUT = {}
def load(f): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(H, f)); bpy.context.view_layer.update()
def soup(objs=None):
    P, T, own, al, db = [], [], [], [], []; b = 0
    for o in objs or [o for o in bpy.data.objects if o.type == 'MESH']:
        me = o.data; me.calc_loop_triangles(); n = len(me.vertices); c = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', c); A = np.array(o.matrix_world); c = c.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]; P.append(np.stack([c[:, 0], c[:, 2], -c[:, 1]], -1)); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3) + b; t = t[:, ::-1] if np.linalg.det(A[:3, :3]) < 0 else t; T.append(t); mi = np.empty(len(t), np.int32); me.loop_triangles.foreach_get('material_index', mi); ms = [s.material for s in o.material_slots]; own += [o.name] * len(t)
        al.append(np.array([bool(m and any(k in m.name for k in ('Glass', 'Mesh', 'Net'))) for m in ms] or [False])[mi]); db.append(np.array([bool(m and not m.use_backface_culling) for m in ms] or [False])[mi]); b += n
    return np.vstack(P).astype(np.float64), np.vstack(T), np.array(own), np.concatenate(al), np.concatenate(db)
def under(name): o = bpy.data.objects.get(name); return [o] + [q for c in o.children for q in under(c.name)] if o else []
def bounds(name): L = [o for o in under(name) if o.type == 'MESH']; v = soup(L)[0]; return v.min(0), v.max(0)
g3 = lambda p: [round(float(x), 3) for x in (p[0], p[2], -p[1])]; r3 = lambda p: [round(float(x), 3) for x in p]
def common(R, f):
    M = [o for o in bpy.data.objects if o.type == 'MESH']; v, t, own, al, db = soup(); A, B, C = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; N = np.cross(B - A, C - A); a2 = np.linalg.norm(N, axis=1); n = N / np.maximum(a2, 1e-12)[:, None]; area = a2 / 2
    R['三角面（含重複實例）'] = len(t); R['三角面（獨立網格）'] = sum(len(m.loop_triangles) for m in {o.data for o in M}); R['網格物件／獨立網格'] = [len(M), len({o.data.name for o in M})]; R['材質數'] = len([m for m in bpy.data.materials if m.users]); ims = [i for i in bpy.data.images if i.size[0]]; R['貼圖數'] = len(ims); R['外部貼圖'] = [i.name for i in ims if not i.packed_file]; dg = area < 1e-10; R['退化三角面'] = {str(o): int((own[dg] == o).sum()) for o in sorted(set(own[dg]))}; R['燈光／相機節點'] = sum(o.type in ('LIGHT', 'CAMERA') for o in bpy.data.objects); R['檔案 MB'] = round(os.path.getsize(os.path.join(H, f)) / 1e6, 2); return v, t, own, al, db, A, B, C, n, area
def samp(A, B, C, idx, rng): u = rng.random((len(idx), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; return A[idx] + (B - A)[idx] * u[:, :1] + (C - A)[idx] * u[:, 1:]
def backs(R, d, eyes, rng, wide):
    v, t, own, al, db, A, B, C, n, area = d; S = np.where(~al)[0]; bvh = BVHTree.FromPolygons([Vector(p) for p in v], t[S].tolist(), epsilon=0); ray = lambda o, q, L=300: bvh.ray_cast(Vector(o), Vector(q), L); ey = np.array(eyes)
    if wide:
        k = tot = 0; who = {}
        for e in ey[rng.integers(0, len(ey), 40000)]:
            q = rng.normal(size=3); q /= np.linalg.norm(q); h = ray(e, q); tot += 1
            if h[0] is not None and h[1].dot(Vector(q)) > 1e-4 and not db[S[h[2]]]: k += 1; o = str(own[S[h[2]]]); who[o] = who.get(o, 0) + 1
        R['視線檢查'] = {'射線': tot, '看到背面': k, '來源': who}
    seen = 0; bad = {}
    for o in sorted(set(own)):
        c = np.where((own == o) & ~al)[0]
        if not len(c): continue
        k = 300 if wide else 900; pk = rng.choice(c, k, p=area[c] / area[c].sum() * .5 + .5 / len(c)); pp = samp(A, B, C, pk, rng)
        for e, q in zip(ey[rng.integers(0, len(ey), k)], pp):
            dr = Vector(q - e).normalized(); h = ray(e, dr)
            if h[0] is None or own[S[h[2]]] != o: continue
            seen += 1
            if h[1].dot(dr) > 1e-3 and not db[S[h[2]]]: bad.setdefault(str(o), []).append(r3(h[0]))
    R['逐物件背面檢查'] = {'看得到的取樣點': seen, '看到背面': sum(map(len, bad.values())), '來源': {k: [len(x), x[:3]] for k, x in bad.items()}}
    # 同平面同朝向重疊（會閃爍）
    key = {}; big = np.where(area > (.0004 if wide else .00002))[0]; pl = np.round(np.column_stack([n[big] * 200, (n[big] * A[big]).sum(1) * (1250 if wide else 5000)])).astype(int); zf = {}
    for i, kk in zip(big, map(tuple, pl)): key.setdefault(kk, []).append(i)
    for L in key.values():
        if len(L) < 2: continue
        L = np.array(L); ax = int(np.abs(n[L[0]]).argmax()); o2 = [a for a in range(3) if a != ax]; P2 = np.stack([A[L], B[L], C[L]], 1)[:, :, o2]; lo, hi = P2.min(1), P2.max(1); ce = P2.mean(1)
        for i in range(len(L)):
            for j in np.where((lo < ce[i]).all(1) & (hi > ce[i]).all(1))[0]:
                if j == i or (n[L[i]][1] < -.9 and A[L[i]][1] < (.01 if F else .003)): continue
                a, b, q = P2[j]; c = ce[i]; cr = lambda x, y, z: (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0]); s = [cr(a, b, c), cr(b, q, c), cr(q, a, c)]
                if min(s) > 1e-8 or max(s) < -1e-8:
                    w3 = (A[L[i]] + B[L[i]] + C[L[i]]) / 3 + n[L[i]] * (.01 if wide else .002)
                    if ray(w3, n[L[i]], .25 if wide else .03)[0] is None: zf.setdefault(' × '.join(sorted((str(own[L[i]]), str(own[L[j]])))), []).append(r3(w3))
    R['同平面重疊面'] = {k: [len(x), x[:2]] for k, x in sorted(zf.items(), key=lambda x: -len(x[1]))[:14]}; return ray
def inrect(p, r, e=.002): return (p[:, 0] >= r[0] - e) & (p[:, 0] <= r[0] + r[2] + e) & (p[:, 2] >= r[1] - e) & (p[:, 2] <= r[1] + r[3] + e)
def field(f):
    load(f); R = OUT[f] = {}; d = common(R, f); v, t, own, al, db, A, B, C, n, area = d; W, D = F['size']; rng = np.random.default_rng(0); R['根節點位置'] = g3(bpy.data.objects[SP['id'] + '_root'].matrix_world.translation)
    R['外框'] = {}
    for b in SP['blocks']: lo, hi = bounds(b['node']); r = b['rect']; R['外框'][b['node']] = {'min_max': [r3(lo), r3(hi)], '符合平面': bool(np.allclose([lo[0], lo[2], hi[0], hi[2]], [r[0], r[1], r[0] + r[2], r[1] + r[3]], atol=.003)), '高度': round(float(hi[1]), 3), '高度符合': abs(hi[1] - b['h']) < .003}
    fl = [o for o in under('Floor') if o.type == 'MESH' and o.name != 'Kerb']; q = soup(fl)[0]; R['地面 y 範圍'] = [round(float(q[:, 1].min()), 4), round(float(q[:, 1].max()), 4)]
    k = np.maximum(3, np.minimum(400, (area * 12).astype(int))); idx = np.repeat(np.arange(len(t)), k); p = np.vstack([samp(A, B, C, idx, rng), v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]]); po = np.concatenate([own[idx], own, own, own]); solid = F['wall'] + F['low'] + F.get('remove', []); ins = (p[:, 0] > .001) & (p[:, 0] < W - .001) & (p[:, 2] > .001) & (p[:, 2] < D - .001)
    def intr(p, po, rects, lo=.002, hi=3.2): I = (p[:, 0] > .001) & (p[:, 0] < W - .001) & (p[:, 2] > .001) & (p[:, 2] < D - .001) & (p[:, 1] > lo) & (p[:, 1] < hi); [I.__iand__(~inrect(p, r)) for r in rects]; return [int(I.sum()), sorted({str(x) for x in po[I]})]
    R['走道侵入點（y 0.002–3.2）'] = intr(p, po, solid); hi = {str(o): round(float(p[ins & (p[:, 1] > 3.21) & (po == o)][:, 1].min()), 2) for o in sorted(set(po[ins & (p[:, 1] > 3.21)]))}; R['場內 3.2 m 以上最低物件'] = dict(sorted(hi.items(), key=lambda x: x[1])[:8]); q = ins & (p[:, 1] > .002) & (p[:, 1] < 3.2); R['定位點到最近實物'] = {nm: round(float(np.hypot(p[q, 0] - c[0], p[q, 2] - c[1]).min()), 2) for nm, c in [('p', F['p']), ('out', F['out'])] + [('ABC'[i], c) for i, c in enumerate(F['obj'])]}
    eyes = [(x, y, z) for x in np.arange(1.2, W, 3.1) for z in np.arange(1.2, D, 3.1) for y in (.55, 1.65, 2.15) if not any(r[0] - .6 < x < r[0] + r[2] + .6 and r[1] - .6 < z < r[1] + r[3] + .6 for r in solid)]; ray = backs(R, d, eyes, rng, True)
    bl = {}
    for i, r in enumerate(F['wall'] + F.get('remove', [])):
        for ax, tag in ((0, '東西'), (2, '南北')):
            hit = tot = 0
            for y in (.3, .9, 1.65, 2.15, 2.6, 3.1):
                for q in np.linspace(.06, .94, 40): o = [r[0] - .05, y, r[1] + r[3] * q] if ax == 0 else [r[0] + r[2] * q, y, r[1] - .05]; tot += 1; hit += ray(o, [1, 0, 0] if ax == 0 else [0, 0, 1], (r[2] if ax == 0 else r[3]) + .1)[0] is not None
            bl[f'{r} {tag}'] = f'{hit}/{tot}'
    R['實體遮擋（射線擋下）'] = bl; piv(R)
    for m in SP['moves']:
        for nm, dl in m['set'].items(): o = bpy.data.objects[nm]; o.matrix_world = Matrix.Translation((dl[0], -dl[2], dl[1])) @ o.matrix_world; bpy.context.view_layer.update()
        for nm, sc in m.get('scale', {}).items(): bpy.data.objects[nm].scale = (sc[0], sc[2], sc[1]); bpy.context.view_layer.update()
        v, t, own, al, db = soup(); A, B, C = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2; k = np.maximum(3, np.minimum(400, (ar * 12).astype(int))); idx = np.repeat(np.arange(len(t)), k); p = np.vstack([samp(A, B, C, idx, rng), v[t[:, 0]]]); po = np.concatenate([own[idx], own]); lo, hi = bounds(m['node']); R.setdefault('機關移動後', {})[m['name']] = {'min_max': [r3(lo), r3(hi)], '走道侵入點': intr(p, po, F['wall'] + F['low'] + m.get('rects', []), .002, m.get('clear', 3.2))}
def piv(R):
    L = {}
    for q in SP['pivots']:
        o = bpy.data.objects.get(q['node'])
        if not o: continue
        e = {'位置': g3(o.matrix_world.translation)}; ms = [x for x in under(o.name) if x.type == 'MESH']; e['含網格'] = len(ms)
        if ms and q.get('axis'):  # 繞軸的部件：軸心附近圓柱件的形心應落在軸上
            v = soup(ms)[0] - np.array(g3(o.matrix_world.translation)); ax = np.array(q['axis'], float); ax /= np.linalg.norm(ax); r = np.linalg.norm(v - np.outer(v @ ax, ax), axis=1); e['軸向'] = q['axis']; e['離軸最遠'] = round(float(r.max()), 3); e['離軸最近'] = round(float(r.min()), 3)
        if 'at' in q: e['符合設計'] = bool(np.allclose(e['位置'], q['at'], atol=.002))
        L[q['node']] = e
    if L: R['活動件與定位點'] = L
def prop(f):
    load(f); R = OUT[f] = {}; d = common(R, f); v = d[0]; c = (v.min(0) + v.max(0)) / 2; s = float(np.linalg.norm(v.max(0) - v.min(0))); rng = np.random.default_rng(0); q = rng.normal(size=(400, 3)); q[:, 1] = np.abs(q[:, 1]) * .8 if any(x.get('ground') for x in SP['dims'] if x['file'] == f) else q[:, 1]; q /= np.linalg.norm(q, axis=1)[:, None]; backs(R, d, c + q * s * 1.1, rng, False)
    for x in SP['dims']:
        if x['file'] != f: continue
        lo, hi = bounds(x['node']); R.setdefault('尺寸（寬x 高y 深z）', {})[x['node']] = {'實測': r3(hi - lo), '目標': x.get('size'), 'min': r3(lo), 'max': r3(hi)}
    piv(R)
    for a, b, tol in SP.get('mates', []):
        A, B = bpy.data.objects.get(a), bpy.data.objects.get(b)
        if A and B: za, zb = [(m.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized() for m in (A, B)]; R.setdefault('接合', {})[f'{a} ↔ {b}'] = {'距離 mm': round((A.matrix_world.translation - B.matrix_world.translation).length * 1000, 3), '朝向內積': round(za.dot(zb), 4)}
for f in SP['files']: (field if F and f == SP['id'] + '.glb' else prop)(f)
json.dump(OUT, open(H + '/verify.json', 'w'), ensure_ascii=False, indent=1, default=lambda x: x.item())
for f, R in OUT.items():
    print('=====', f)
    for k, x in R.items(): print(k, json.dumps(x, ensure_ascii=False, default=lambda x: x.item())[:900])
