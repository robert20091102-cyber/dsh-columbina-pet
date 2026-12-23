"""python verify_pump.py ：重新匯入 pump.glb，量測座標、淨空、遮擋、背面、重疊面與活動件，寫出 verify.json。"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
F = json.loads('{"size":[48,46],"p":[24,39],"out":[7,40],"obj":[[11,13],[37,16]],"wall":[[5,21,8,5],[34,25,8,5]],"low":[[15,31,5,2],[28,13,5,2]]}'); W, D = F['size']; R = {}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'pump.glb')); bpy.context.view_layer.update()
V, T, own, alpha, dbl = [], [], [], [], []; M = [o for o in bpy.data.objects if o.type == 'MESH']; inst = 0; box = {}
for o in M:
    me = o.data; me.calc_loop_triangles(); w = o.matrix_world; b = len(V); P = [w @ v.co for v in me.vertices]; V += [Vector((p.x, p.z, -p.y)) for p in P]; ms = [m.material for m in o.material_slots]
    q = np.array([V[b + i][:] for i in range(len(P))]); box[o.name] = (q.min(0), q.max(0))
    for t in me.loop_triangles: T.append(tuple(b + i for i in t.vertices)); own.append(o.name); m = ms[t.material_index] if ms else None; alpha.append(bool(m and 'Glass' in m.name)); dbl.append(bool(m and not m.use_backface_culling))
v = np.array([p[:] for p in V]); t = np.array(T); own = np.array(own); alpha = np.array(alpha); A, B, C = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; N = np.cross(B - A, C - A); area = np.linalg.norm(N, axis=1) / 2; n = N / np.maximum(area[:, None] * 2, 1e-12)
R['三角面（場景合計，含重複實例）'] = len(T); R['三角面（獨立網格）'] = sum(len(m.loop_triangles) for m in {o.data for o in M}); R['網格物件／獨立網格'] = [len(M), len({o.data.name for o in M})]; R['材質數'] = len([m for m in bpy.data.materials if m.users]); R['貼圖'] = sorted(f'{i.name} {i.size[0]}px' for i in bpy.data.images if i.size[0]); R['外部貼圖'] = [i.name for i in bpy.data.images if i.size[0] and not i.packed_file]; dg = area < 1e-9; R['退化三角面'] = {str(o): int((own[dg] == o).sum()) for o in sorted(set(own[dg]))}
R['根節點位置'] = [round(c, 4) for c in bpy.data.objects['pump_root'].matrix_world.translation]; bb = lambda pre: [[round(float(x), 3) for x in f([box[k][i] for k in box if k.startswith(pre)], 0)] for i, f in ((0, np.min), (1, np.max))]; ok = lambda pre, r, h: bool(np.allclose(np.array(bb(pre))[:, [0, 2]], [[r[0], r[1]], [r[0] + r[2], r[1] + r[3]]], atol=.002) and abs(bb(pre)[1][1] - h) < .002)
R['外框'] = {k: {'min_max': bb(k), '符合規格': ok(k, r, h)} for k, r, h in (('Pump_West', F['wall'][0], 3.2), ('Pump_East', F['wall'][1], 3.2), ('Low_Cover_South', F['low'][0], .95), ('Low_Cover_North', F['low'][1], .95))}; fb = np.array(bb('Floor')); R['地面細部 y 範圍'] = [round(float(min(box[k][0][1] for k in box if k.startswith(('Floor', 'Drain')))), 4), round(float(max(box[k][1][1] for k in box if k.startswith(('Floor', 'Drain')))), 4)]
# 走道：場內、離地 2 mm 到 3.2 m，任何面都只能在 wall/low 矩形內（以面內取樣判定）
rng = np.random.default_rng(0); k = np.maximum(3, np.minimum(400, (area * 12).astype(int))); idx = np.repeat(np.arange(len(t)), k); u = rng.random((len(idx), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; p = A[idx] + (B - A)[idx] * u[:, :1] + (C - A)[idx] * u[:, 1:]; p = np.vstack([p, v]); po = np.concatenate([own[idx], np.repeat('', len(v))]); ins = (p[:, 0] > .001) & (p[:, 0] < W - .001) & (p[:, 2] > .001) & (p[:, 2] < D - .001)
def occ(lo, hi): q = ins & (p[:, 1] > lo) & (p[:, 1] < hi); rr = np.zeros(len(p), bool); [rr.__ior__((p[:, 0] >= r[0] - .002) & (p[:, 0] <= r[0] + r[2] + .002) & (p[:, 2] >= r[1] - .002) & (p[:, 2] <= r[1] + r[3] + .002)) for r in F['wall'] + F['low']]; return q & ~rr
bad = occ(.002, 3.2); R['走道侵入點（y 0.002–3.2）'] = [int(bad.sum()), sorted(set(po[bad]) - {''})]; up = ins & (p[:, 1] > 3.2) & (p[:, 1] < 12) & ~np.isin(po, ['']); R['3.2 m 以上、12 m 以下的場內物件'] = {str(o): round(float(p[up & (po == o)][:, 1].min()), 2) for o in sorted(set(po[up]))}; roof = [box[k][0][1] for k in box if k.startswith(('Truss', 'Roof_Deck', 'Purlins'))]; R['屋架最低點'] = round(float(min(roof)), 3)
cl = {}
for name, c in (('p', F['p']), ('out', F['out']), ('A', F['obj'][0]), ('B', F['obj'][1])): q = ins & (p[:, 1] > .002) & (p[:, 1] < 3.2); cl[name] = round(float(np.hypot(p[q, 0] - c[0], p[q, 2] - c[1]).min()), 2) if q.any() else None
R['定位點到最近實物（公尺）'] = cl
S = np.where(~alpha)[0]; bvh = BVHTree.FromPolygons(V, [T[i] for i in S], epsilon=0)
def ray(o, d, L): h = bvh.ray_cast(Vector(o), Vector(d), L); return h
# 遮擋：正向射線穿過 wall 矩形的比例
bl = {}
for nm, r in (('西泵', F['wall'][0]), ('東泵', F['wall'][1])):
    for ax, tag in ((0, '東西向'), (2, '南北向')):
        hit = tot = 0
        for y in (.3, .9, 1.65, 2.15, 2.6, 3.1):
            for q in np.linspace(.06, .94, 45):
                o = [r[0] - .05, y, r[1] + r[3] * q] if ax == 0 else [r[0] + r[2] * q, y, r[1] - .05]; d = [1, 0, 0] if ax == 0 else [0, 0, 1]; tot += 1; hit += ray(o, d, (r[2] if ax == 0 else r[3]) + .1)[0] is not None
        bl[nm + tag] = f'{hit}/{tot}'
R['wall 遮擋（射線擋下）'] = bl
# 背面：從可站立位置向四面八方看，第一個打到的面必須朝向眼睛
eyes = [(x, y, z) for x in np.arange(1.2, W, 3.1) for z in np.arange(1.2, D, 3.1) for y in (1.65, 2.15) if not any(r[0] - .6 < x < r[0] + r[2] + .6 and r[1] - .6 < z < r[1] + r[3] + .6 for r in F['wall'] + F['low'])]; back = miss = tot = 0; who = {}
for e in eyes:
    d = rng.normal(size=(170, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    for q in d:
        h = ray(e, q, 200); tot += 1
        if h[0] is None: miss += 1
        elif h[1].dot(Vector(q)) > 1e-4 and not dbl[S[h[2]]]: back += 1; o = str(own[S[h[2]]]); who[o] = who.get(o, 0) + 1
R['視線檢查'] = {'射線': tot, '看到背面': back, '背面來源': who, '射出場外（窗）': miss}
# 小零件補測：每個物件各取 300 個表面點，從隨機站位瞄準；先被別的東西擋住就不計
tgt = {}; seen = 0; ey = np.array(eyes)
for o in sorted(set(own)):
    c = np.where((own == o) & ~alpha)[0]
    if not len(c): continue
    pick = rng.choice(c, 300, p=area[c] / area[c].sum() * .5 + .5 / len(c)); uv = rng.random((300, 2)); ff = uv.sum(1) > 1; uv[ff] = 1 - uv[ff]; pp = A[pick] + (B - A)[pick] * uv[:, :1] + (C - A)[pick] * uv[:, 1:]; e_ = ey[rng.integers(0, len(ey), 300)]
    for e, q in zip(e_, pp):
        d = Vector(q - e).normalized(); h = ray(e, d, 200)
        if h[0] is None or own[S[h[2]]] != o: continue
        seen += 1
        if h[1].dot(d) > 1e-4 and not dbl[S[h[2]]]: tgt.setdefault(str(o), []).append([round(float(x), 2) for x in h[0]])
R['逐物件背面補測'] = {'看得到的取樣點': seen, '看到背面': sum(map(len, tgt.values())), '來源': {k: [len(x), x[:2]] for k, x in tgt.items()}}
# 重疊面：同平面、同朝向、彼此覆蓋（會閃爍）
key = {}; big = np.where(area > .0004)[0]; pl = np.round(np.column_stack([n[big] * 200, (n[big] * A[big]).sum(1) * 1250])).astype(int)
for i, kk in zip(big, map(tuple, pl)): key.setdefault(kk, []).append(i)
zf = {}
for L in key.values():
    if len(L) < 2: continue
    L = np.array(L); ax = int(np.abs(n[L[0]]).argmax()); o2 = [a for a in range(3) if a != ax]; P2 = np.stack([A[L], B[L], C[L]], 1)[:, :, o2]; lo, hi = P2.min(1), P2.max(1); ce = P2.mean(1)
    for i in range(len(L)):
        c = ce[i]; cand = np.where((lo < c).all(1) & (hi > c).all(1))[0]
        for j in cand:
            if j == i or (n[L[i]][1] < -.9 and A[L[i]][1] < .01): continue  # 貼地底面看不到
            a, b, q = P2[j]; cr = lambda x, y, z: (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0]); s = [cr(a, b, c), cr(b, q, c), cr(q, a, c)]
            if (min(s) > 1e-7 or max(s) < -1e-7):  # 只算看得到的
                w3 = (A[L[i]] + B[L[i]] + C[L[i]]) / 3 + n[L[i]] * .01; g = ray(w3, n[L[i]], .25)
                if g[0] is None: z = tuple(sorted((str(own[L[i]]), str(own[L[j]])))); zf.setdefault(z, []).append([round(float(c_), 2) for c_ in w3])
R['同平面重疊面（可能閃爍）'] = {' × '.join(k): [len(v_), v_[:2]] for k, v_ in sorted(zf.items(), key=lambda x: -len(x[1]))}
nd = bpy.data.objects['Pivot_Needle']; w0 = nd.matrix_world; qv = np.array([(w0 @ x.co)[:] for x in nd.data.vertices]); org = np.array(w0.translation); R['Pivot_Needle'] = {'軸心（場地座標）': [round(float(c), 3) for c in (org[0], org[2], -org[1])], '軸心到針尖': round(float(np.hypot(qv[:, 0] - org[0], qv[:, 2] - org[2]).max()), 3), '獨立節點': nd.type == 'MESH', '軸套與軸心偏差': round(float(np.hypot(*(qv[np.hypot(qv[:, 0] - org[0], qv[:, 2] - org[2]) < .101][:, [0, 2]].mean(0) - org[[0, 2]]))), 3)}
R['共用網格'] = {m.name: m.users for m in sorted(bpy.data.meshes, key=lambda m: -m.users) if m.users > 1}; R['檔案 MB'] = round(os.path.getsize(HERE + '/pump.glb') / 1e6, 2); R['燈光／相機節點'] = sum(o.type in ('LIGHT', 'CAMERA') for o in bpy.data.objects)
json.dump(R, open(HERE + '/verify.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=1))
