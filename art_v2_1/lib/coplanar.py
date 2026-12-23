"""同平面、同朝向又重疊的面：逐面找出來，並把被蓋住的那片往內縮，避免閃爍。"""
import numpy as np
from collections import defaultdict
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def _clip_area(a, b):
    """兩個同向（逆時針）二維三角形的重疊面積與重疊處中心。"""
    P = [tuple(p) for p in a]
    for i in range(3):
        (x0, y0), (x1, y1) = b[i], b[(i + 1) % 3]; dx, dy = x1 - x0, y1 - y0; Q = []
        for j in range(len(P)):
            p, q = P[j], P[(j + 1) % len(P)]; sp, sq = dx * (p[1] - y0) - dy * (p[0] - x0), dx * (q[1] - y0) - dy * (q[0] - x0)
            if sp >= 0: Q.append(p)
            if (sp > 0) != (sq > 0) and sp != sq: t = sp / (sp - sq); Q.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = Q
        if len(P) < 3: return 0., None
    return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2, np.mean(P, 0)


def pairs(co, tri, tol=3e-4, amin=2e-6):
    """傳回 [(三角形 i, 三角形 j, 重疊面積, 重疊處中心)] 與各三角形的法線。"""
    p = co[tri]; c = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); L = np.linalg.norm(c, axis=1); ok = np.nonzero(L > 4e-6)[0]; n = np.zeros_like(c); n[ok] = c[ok] / L[ok, None]; out = []
    g = defaultdict(list); kn = np.round(n * 500).astype(np.int64)
    for i in ok: g[tuple(kn[i])].append(i)
    for idx in g.values():
        if len(idx) < 2: continue
        idx = np.array(idx); m = n[idx].mean(0); m /= np.linalg.norm(m); d = (p[idx] @ m).mean(1); o = np.argsort(d); idx, d = idx[o], d[o]; cut = np.nonzero(np.diff(d) > tol)[0] + 1
        u = np.cross(m, (0, 0, 1.) if abs(m[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(m, u)
        for G in np.split(idx, cut):
            if len(G) < 2: continue
            q = np.stack((p[G] @ u, p[G] @ v), -1); lo, hi = q.min(1), q.max(1); o = np.argsort(lo[:, 0]); G, q, lo, hi = G[o], q[o], lo[o], hi[o]; e = np.searchsorted(lo[:, 0], hi[:, 0] - 1e-5)
            for a in range(len(G)):
                b = np.arange(a + 1, e[a])
                if not len(b): continue
                for k in b[(lo[b, 1] < hi[a, 1] - 1e-5) & (hi[b, 1] > lo[a, 1] + 1e-5)]:
                    A, c2 = _clip_area(q[a], q[k])
                    if A > amin: out.append((int(G[a]), int(G[k]), A, u * c2[0] + v * c2[1] + m * (p[G[a]] @ m).mean()))
    return out, n


def separate(me, step=.0012):
    """改一個 Blender 網格：同平面重疊的兩個零件，小的那片內縮；沒有厚度的貼片則往外抬。UV 不變。"""
    me.calc_loop_triangles(); nv = len(me.vertices); co = np.empty(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
    if not len(tri): return 0
    e = np.concatenate((tri[:, :2], tri[:, 1:])); isl = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (nv, nv)), False)[1]; ti = isl[tri[:, 0]]; total = 0
    for _ in range(6):
        P, n = pairs(co, tri); P = [(a, b) for a, b, *_ in P if ti[a] != ti[b]]
        if not P: break
        p = co[tri]; ar = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2; vi = defaultdict(list); [vi[k].append(j) for k, s in ((k, np.nonzero(isl == k)[0]) for k in {ti[t] for a, b in P for t in (a, b)}) for j in s]
        tr_ = defaultdict(list); need = {ti[t] for a, b in P for t in (a, b)}; [tr_[k].append(j) for j, k in enumerate(ti) if k in need]; done = []; c0 = co.copy()
        for a, b in P:
            m = n[a]; q = []
            for t in (a, b): T = np.array(tr_[ti[t]]); on = (n[T] @ m > .9999) & (abs((c0[tri[T, 0]] - c0[tri[t, 0]]) @ m) < 3e-4); q.append(ar[T[on]].sum())
            s = a if q[0] < q[1] or (q[0] == q[1] and ti[a] > ti[b]) else b; k = ti[s]; I = np.array(vi[k]); h = (c0[I] - c0[tri[s, 0]]) @ m
            if any(k == k2 and m @ m2 > .9999 and abs((c0[tri[s, 0]] - c2) @ m) < 4e-4 for k2, m2, c2 in done): continue
            done.append((k, m, c0[tri[s, 0]])); th = float(h.max() - h.min())
            if th < .0015: co[I] += m * step * .5
            else: co[I[abs(h) < 3e-4]] -= m * min(step, th * .35)
            total += 1
    me.vertices.foreach_set('co', co.ravel()); me.update(); return total


def separate_scene(objs, step=.0012):
    """不同物件之間的同平面：把只用一次的網格合起來檢查，內縮後寫回各自的網格。"""
    import bpy
    L = [o for o in objs if o.type == 'MESH' and o.data.users == 1 and len(o.data.polygons)]
    if len(L) < 2: return 0
    bpy.context.view_layer.update(); V, T, b = [], [], 0
    for o in L:
        me = o.data; me.calc_loop_triangles(); c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); M = np.array(o.matrix_world); V.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); T.append(t.reshape(-1, 3) + b); b += len(V[-1])
    v = np.vstack(V); m = bpy.data.meshes.new('tmp'); m.from_pydata(v.tolist(), [], np.vstack(T).tolist()); v0 = np.empty(b * 3); m.vertices.foreach_get('co', v0); k = separate(m, step); v1 = np.empty(b * 3); m.vertices.foreach_get('co', v1); bpy.data.meshes.remove(m); d = (v1 - v0).reshape(-1, 3); b = 0
    for o in L:
        n = len(o.data.vertices); q = d[b:b + n]; b += n
        if np.abs(q).max() > 1e-6: c = np.empty(n * 3); o.data.vertices.foreach_get('co', c); Mi = np.linalg.inv(np.array(o.matrix_world)[:3, :3]); o.data.vertices.foreach_set('co', (c.reshape(-1, 3) + q @ Mi.T).ravel()); o.data.update()
    return k
