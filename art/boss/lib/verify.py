"""python verify.py <場地資料夾> [段名…]：重新匯入每個 GLB，量測接點、坡度、淨高、重機與步行可達、掩體尺寸、貼圖用量、背面與重疊面。
結果寫到 src/verify_<段>.json。通行用 0.1 m 格網、半徑 0.65（步行）與 1.15（重機）的測試圓。"""
import json, math, os, sys
import bpy, numpy as np
from collections import deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage
H = os.path.abspath(sys.argv[1]); CS = .1
def load(f): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
def anc(o):
    n = []
    while o: n.append(o.name); o = o.parent
    return n
def soup(objs):
    P, T, O, F, b = [], [], [], [], 0
    for k, o in enumerate(objs):
        me = o.data; me.calc_loop_triangles(); n = len(me.vertices); c = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', c); A = np.array(o.matrix_world); c = c.reshape(-1, 3).astype(float) @ A[:3, :3].T + A[:3, 3]; P.append(np.stack([c[:, 0], c[:, 2], -c[:, 1]], -1)); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); T.append(t.reshape(-1, 3) + b); mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi); O.append(np.full(len(mi), k)); ms = [s.material for s in o.material_slots]; F.append(np.array([(1 if m.name.split('.')[0] in ('Glass', 'Net', 'Decal', 'Grime', 'Water', 'LeafD') else 0) | (2 if not m.use_backface_culling else 0) for m in ms])[mi]); b += n
    return np.vstack(P), np.vstack(T), np.concatenate(O), np.concatenate(F)
def pts(P, T, d=24., lim=4000):
    """依面積在三角面上取樣（每平方公尺 d² 點左右）。"""
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2; per = (np.linalg.norm(B - A, axis=1) + np.linalg.norm(C - B, axis=1) + np.linalg.norm(A - C, axis=1)); k = np.clip((ar * d * d + per * d).astype(int) + 3, 3, lim * 100); ix = np.repeat(np.arange(len(T)), k); r = np.random.default_rng(0); u = r.random((len(ix), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; edge = r.random(len(ix)) < per[ix] * d / k[ix] * .5; u[edge, 1] = 0; return A[ix] + (B - A)[ix] * u[:, :1] + (C - A)[ix] * u[:, 1:]
def raster(P, T, W, D):
    """每格最高的走道高度（多層時取最低層以上 0.6 m 內者由呼叫端分開處理）。"""
    nx, nz = int(round(W / CS)), int(round(D / CS)); Y = np.full((nz, nx), np.nan); A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; n = np.cross(B - A, C - A); up = n[:, 1] > .3 * np.linalg.norm(n, axis=1)
    for a, b, c in zip(A[up], B[up], C[up]):
        x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0]); z0, z1 = min(a[2], b[2], c[2]), max(a[2], b[2], c[2]); i0, i1 = max(0, int(x0 / CS)), min(nx, int(x1 / CS) + 1); j0, j1 = max(0, int(z0 / CS)), min(nz, int(z1 / CS) + 1)
        if i0 >= i1 or j0 >= j1: continue
        X, Z = np.meshgrid((np.arange(i0, i1) + .5) * CS, (np.arange(j0, j1) + .5) * CS); d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(d) < 1e-9: continue
        u = ((b[2] - c[2]) * (X - c[0]) + (c[0] - b[0]) * (Z - c[2])) / d; v = ((c[2] - a[2]) * (X - c[0]) + (a[0] - c[0]) * (Z - c[2])) / d; k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); y = a[1] * u + b[1] * v + c[1] * (1 - u - v); S = Y[j0:j1, i0:i1]; S[k] = np.fmax(S[k], y[k])
    return Y
def reach(ok, Y, st, climb=.32):
    """從 st 出發能走到的格；相鄰格高差不超過 climb。"""
    seen = np.zeros_like(ok); nz, nx = ok.shape; j, i = st
    if not ok[j, i]:
        d = np.argwhere(ok); k = np.hypot(d[:, 0] - j, d[:, 1] - i).argmin() if len(d) else None
        if k is None or np.hypot(*(d[k] - (j, i))) * CS > 1.5: return seen
        j, i = d[k]
    E = [np.abs(np.diff(Y, axis=0)) < climb, np.abs(np.diff(Y, axis=1)) < climb]; seen[j, i] = True
    while True:   # 逐輪外擴（向量化）
        n = seen.copy()
        for _ in range(24): n[1:] |= n[:-1] & E[0] & ok[1:]; n[:-1] |= n[1:] & E[0] & ok[:-1]; n[:, 1:] |= n[:, :-1] & E[1] & ok[:, 1:]; n[:, :-1] |= n[:, 1:] & E[1] & ok[:, :-1]
        if (n == seen).all(): return seen
        seen = n
def check(f, low=False):
    """low：立體交叉的下層。略過名稱以 Upper 開頭的地面，只量下層。"""
    load(f); R = {}; name = os.path.basename(f)[:-4]; M = [o for o in bpy.data.objects if o.type == 'MESH']; root = next(o for o in bpy.data.objects if not o.parent); meta = {k: root[k] for k in root.keys() if isinstance(root[k], (str, int, float))}; W, D = json.loads(meta['size']); seg = meta['segment']; gr = lambda n: [o for o in M if n in anc(o)]
    R['檔案 MB'] = round(os.path.getsize(f) / 1e6, 2); R['網格數'] = len(M); mats = {s.material.name for o in M for s in o.material_slots}; R['材質數'] = len(mats); L = []; tot = 0
    for i in bpy.data.images:
        if i.size[0]: b = i.size[0] * i.size[1] * 4 * 4 / 3; tot += b; L.append(f'{i.name} {i.size[0]}×{i.size[1]}')
    R['貼圖'] = sorted(L); R['貼圖估算 MiB（RGBA8＋mipmap）'] = round(tot / 2 ** 20, 2); R['外部貼圖'] = [i.name for i in bpy.data.images if i.size[0] and not i.packed_file]; R['燈光或相機'] = sum(o.type in ('LIGHT', 'CAMERA') for o in bpy.data.objects)
    P, T, O, F = soup(M); R['三角面'] = len(T); A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; N = np.cross(B - A, C - A); ar = np.linalg.norm(N, axis=1) / 2; R['退化三角面'] = int((ar < 1e-9).sum()); N = N / np.maximum(ar * 2, 1e-12)[:, None]; R['無效座標'] = int((~np.isfinite(P)).sum())
    pt = {o.name: (o.matrix_world.translation.x, o.matrix_world.translation.z, -o.matrix_world.translation.y) for o in bpy.data.objects if o.type == 'EMPTY' and 'Points' in anc(o)}; R['定位點'] = {k: [round(v, 2) for v in q] for k, q in pt.items() if k != 'Points' and not k.startswith('Limit_')}
    if seg in ('Seal', 'Curtain', 'RopesCut'): return name, R
    fl = [i for i, o in enumerate(M) if 'Floor' in anc(o) and 'Mark' not in o.name]; fl = [i for i in fl if not (low and M[i].name.startswith('Upper'))]; kf = np.isin(O, fl) & ((F & 1) == 0); Y = raster(P, T[kf], W, D); stp = ~np.isnan(raster(P, T[np.isin(O, [i for i in fl if 'Steps' in M[i].name])], W, D)); nz, nx = Y.shape; R['走道高度範圍'] = [round(float(np.nanmin(Y)), 3), round(float(np.nanmax(Y)), 3)]; R['宣告高度範圍'] = json.loads(meta['y_range'])
    solid = (~kf) & (~np.isin(O, [i for i, o in enumerate(M) if 'Sky' in o.name])); near = (np.maximum(np.maximum(A, B), C)[:, 0] > 0) & (np.minimum(np.minimum(A, B), C)[:, 0] < W) & (np.maximum(np.maximum(A, B), C)[:, 2] > 0) & (np.minimum(np.minimum(A, B), C)[:, 2] < D); dec = np.array([m for m in F & 1], bool); Q = pts(P, T[solid & near & ~(dec & (np.abs(N[:, 1]) > .9))]); i = (Q[:, 0] / CS).astype(int); j = (Q[:, 2] / CS).astype(int); k = (Q[:, 0] > 0) & (Q[:, 2] > 0) & (i < nx) & (j < nz); Q, i, j = Q[k], i[k], j[k]; y = Q[:, 1] - Y[j, i]; bl = np.zeros_like(Y, bool); q = (y > .25) & (y < 2.35); bl[j[q], i[q]] = True; bl |= np.isnan(Y); q = y > 2.35; top = np.full(Y.shape, 99.); wr = np.isin(O, [i_ for i_, o in enumerate(M) if o.name.startswith('Wear')]); Q2 = pts(P, T[solid & near & ~wr & ~(dec & (np.abs(N[:, 1]) > .9))]); i2 = (Q2[:, 0] / CS).astype(int); j2 = (Q2[:, 2] / CS).astype(int); k2 = (Q2[:, 0] > 0) & (Q2[:, 2] > 0) & (i2 < nx) & (j2 < nz); Q2, i2, j2 = Q2[k2], i2[k2], j2[k2]; y2 = Q2[:, 1] - Y[j2, i2]; q = y2 > 2.35; np.minimum.at(top, (j2[q], i2[q]), y2[q])   # 淨高不計貼牆 16 cm 內的線管
    if seg == 'Room':   # 切角外不算場內
        lim = np.array(json.loads(next(o for o in bpy.data.objects if o.name == 'Limit')['polygon_xz'])); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from geo import inpoly; X, Z = np.meshgrid((np.arange(nx) + .5) * CS, (np.arange(nz) + .5) * CS); inn = inpoly(np.column_stack([X.ravel(), Z.ravel()]), lim).reshape(Y.shape); bl |= ~inn
        sp = json.loads(meta['spec']); G = {}
        for o in M:
            if o.name.startswith(('Wall_', 'Low_')): v = soup([o])[0]; G[o.name] = [[round(float(t), 3) for t in v.min(0)], [round(float(t), 3) for t in v.max(0)]]
        want = sorted(sp['wall'] + sp['low']); got = sorted([a[0], a[2], round(b[0] - a[0], 3), round(b[2] - a[2], 3)] for a, b in G.values()); hs = sorted(b[1] for a, b in G.values()); R['掩體外框'] = G; R['掩體符合房間表'] = bool(np.allclose(want, got, atol=.02)) and bool(np.allclose(hs, sorted([.95] * len(sp['low']) + [3.2] * len(sp['wall'])), atol=.01)); m = np.zeros_like(bl)
        for r in sp['wall'] + sp['low']: m |= (X > r[0] - .09) & (X < r[0] + r[2] + .09) & (Z > r[1] - .09) & (Z < r[1] + r[3] + .09)
        edge = ndimage.distance_transform_edt(np.pad(inn, 1))[1:-1, 1:-1] * CS; bad = bl & inn & ~m & (edge > .45); R['場內多餘阻擋格'] = [int(bad.sum()), [[round(float(X[a, b]), 1), round(float(Z[a, b]), 1)] for a, b in np.argwhere(bad)[:4]]]; t = top.copy(); t[~inn | (edge < .6) | m] = 99; R['場內上空最低物件'] = round(float(t.min()), 2)
    ds = ndimage.distance_transform_edt(~bl) * CS; pad = np.pad(~bl, 1, constant_values=True); start = 'P_Player' if seg == 'Room' else 'In'; cell = lambda p: (min(nz - 1, max(0, int(p[2] / CS))), min(nx - 1, max(0, int(p[0] / CS)))); s = list(cell(pt[start]))
    west = start == 'In' and pt['In'][0] < .1   # 轉角接頭：西進北出
    if start == 'In': s = [s[0], 14] if west else [nz - 15, s[1]]
    hit = {}
    for r, tag in ((.65, '步行 0.65'), (1.15, '重機 1.15')):
        ok = (ds >= r) & ~(stp if r > 1 else False); se = reach(ok, np.nan_to_num(Y, nan=-50), s); d = {}
        for n, p in pt.items():
            if n.startswith(('Limit', 'Air', 'Thorn', 'Gate', 'Exit', 'Points', 'Landing', 'Gather', 'Rally', 'Sight', 'Ref', 'Boat')) or n == start: continue
            jj, ii = cell(p)
            if n not in ('In', 'Out') and abs(np.nan_to_num(Y[jj, ii], nan=-99 if low else p[1]) - p[1]) > 1: continue   # 不在這一層
            jj = min(nz - 15, max(14, jj)) if n in ('In', 'Out') and seg != 'Room' else jj
            w = 8; a = se[max(0, jj - w):jj + w + 1, max(0, ii - w):ii + w + 1]; d[n] = bool(a.any())
        R[f'可達 {tag}'] = d; hit[r] = se
        for n in ('Exit',):
            if n in pt: jj, ii = cell(pt[n]); a = se[max(0, jj - 22):jj + 23, max(0, ii - 22):ii + 23]; d[n] = bool(a.any())
    if seg != 'Room':
        e = {}
        for n, row in (('In', nz - 3), ('Out', 2)): c = int(W / 2 / CS); yy = Y[row, c - 28:c + 28]; free = ~bl[row]; a = c; b = c;
        for n, row in (() if west else (('In', nz - 6), ('Out', 5))):
            c = int(W / 2 / CS); a = b = c
            while a > 0 and not bl[row, a - 1]: a -= 1
            while b < nx - 1 and not bl[row, b + 1]: b += 1
            sl = slice(max(0, row - 40), row + 40); z = Y[max(0, nz - 48):nz] if n == 'In' else Y[:48]; e[n] = {'淨寬': round((b - a + 1) * CS, 1), '端面高度': round(float(np.nanmean(Y[row, c - 20:c + 20])), 3), '平接 4.8 m 內高差': round(float(np.nanmax(z[:, c - 28:c + 28]) - np.nanmin(z[:, c - 28:c + 28])), 3), '淨高': round(float(min(99, top[(slice(nz - 48, nz) if n == 'In' else slice(0, 48)), c - 28:c + 28].min())), 2)}
        if west:
            for n, bb, YY, tt, c in (('In', bl.T, Y.T, top.T, int(pt['In'][2] / CS)), ('Out', bl, Y, top, int(pt['Out'][0] / CS))):
                a = b = c
                while a > 0 and not bb[5, a - 1]: a -= 1
                while b < bb.shape[1] - 1 and not bb[5, b + 1]: b += 1
                e[n] = {'淨寬': round((b - a + 1) * CS, 1), '端面高度': round(float(YY[5, c]), 3), '淨高': round(float(min(99, tt[:20, c - 28:c + 28].min())), 2)}
        R['接口'] = e
    se = hit[1.15]; ys = ndimage.uniform_filter(np.nan_to_num(Y, nan=0), 5); gz, gx = np.gradient(ys, CS); s_ = np.hypot(gx, gz); core = ndimage.binary_erosion(se, iterations=5); v = s_[core]; R['重機路線最大坡度'] = f'1 : {1 / max(1e-3, float(np.percentile(v, 99.9))):.1f}' if len(v) else None; R['重機路線最低淨高'] = round(float(min(99, top[ndimage.binary_dilation(se, iterations=8) & ~bl].min())), 2) if se.any() else None; big = reach((ds >= 2.5) & ~stp, np.nan_to_num(Y, nan=-50), s) if seg != 'Room' else None
    if big is not None: c = int(pt['Out'][0] / CS) if 'Out' in pt else int(W / 2 / CS); R['主線淨寬 5 m 貫通'] = bool(big[14:22, c - 25:c + 25].any())
    # 背面與重疊面：從玩家能站的位置看
    st = np.argwhere(hit[.65]); r = np.random.default_rng(1); st = st[r.integers(0, len(st), 260)] if len(st) else []; ey = np.array([[(b + .5) * CS, Y[a, b] + h, (a + .5) * CS] for a, b in st for h in (.55, 1.65, 2.15)]); op = np.where((F & 1) == 0)[0]; bvh = BVHTree.FromPolygons([Vector(p) for p in P], T[op].tolist(), epsilon=0); k = tot = 0; who = {}
    if len(ey):
        for e in ey[r.integers(0, len(ey), 30000)]:
            q = r.normal(size=3); q[1] *= .5; q /= np.linalg.norm(q); h = bvh.ray_cast(Vector(e), Vector(q), 400); tot += 1
            if h[0] is not None and h[1].dot(Vector(q)) > 1e-3 and not F[op[h[2]]] & 2: k += 1; n = M[O[op[h[2]]]].name; who.setdefault(n, []).append([round(t, 1) for t in h[0]])
    R['看到背面'] = {'射線': tot, '次數': k, '來源': {a: [len(b), b[:2]] for a, b in sorted(who.items(), key=lambda t: -len(t[1]))[:6]}}
    vis = np.where((ar > .01) & ((A[:, 0] > -4) & (A[:, 0] < W + 4) & (A[:, 2] > -4) & (A[:, 2] < D + 4)))[0]; vis = vis[(F[vis] & 1) == 0]; key = np.round(np.column_stack([N[vis] * 100, (N[vis] * A[vis]).sum(1) * 500])).astype(np.int64); od = np.lexsort(key.T); ks = key[od]; br = np.flatnonzero((np.diff(ks, axis=0) != 0).any(1)) + 1; zf = {}
    for g in np.split(vis[od], br):
        if len(g) < 2: continue
        ax = int(np.abs(N[g[0]]).argmax()); o2 = [a for a in range(3) if a != ax]; TR = np.stack([A[g], B[g], C[g]], 1)[:, :, o2]; ce = TR.mean(1); lo, hi = TR.min(1), TR.max(1)
        for a in range(0, len(g), 400):
            c = ce[a:a + 400, None]; m = ((lo[None] < c) & (hi[None] > c)).all(2); I, J = np.nonzero(m); I2 = I + a; z = I2 != J; I, I2, J = I[z], I2[z], J[z]
            if not len(I): continue
            p = ce[I2]; t = TR[J]; cr = lambda u, v: (v[:, 0] - u[:, 0]) * (p[:, 1] - u[:, 1]) - (v[:, 1] - u[:, 1]) * (p[:, 0] - u[:, 0]); s3 = np.stack([cr(t[:, 0], t[:, 1]), cr(t[:, 1], t[:, 2]), cr(t[:, 2], t[:, 0])]); inn = (s3.min(0) > 1e-7) | (s3.max(0) < -1e-7)
            for x, w in set(zip(I2[inn].tolist(), J[inn].tolist())):
                q = (A[g[x]] + B[g[x]] + C[g[x]]) / 3 + N[g[x]] * .01
                if N[g[x]][1] > -.9 and bvh.ray_cast(Vector(q), Vector(N[g[x]]), .3)[0] is None: zf.setdefault(' × '.join(sorted({M[O[g[x]]].name, M[O[g[w]]].name})), []).append([round(float(t), 2) for t in q])
    R['同平面重疊面'] = {k: [len(v), v[0]] for k, v in sorted(zf.items(), key=lambda t: -len(t[1]))[:8]}
    return name, R
id_ = json.load(open(next(os.path.join(H, 'src', f) for f in sorted(os.listdir(H + '/src')) if f.endswith('.json') and not f.startswith('verify'))))['field']
for sg in sys.argv[2:]:
    n, R = check(os.path.join(H, f'{id_}_{sg}.glb'))
    if any(o.name.startswith('Upper') and o.type == 'MESH' for o in bpy.data.objects): Q = check(os.path.join(H, f'{id_}_{sg}.glb'), True)[1]; R['下層'] = {k: Q[k] for k in ('可達 步行 0.65', '可達 重機 1.15', '重機路線最大坡度', '重機路線最低淨高', '主線淨寬 5 m 貫通')}
    json.dump(R, open(os.path.join(H, 'src', f'verify_{sg}.json'), 'w'), ensure_ascii=False, indent=1, default=lambda x: x.item()); print('=====', n)
    for k, v in R.items():
        if k not in ('定位點', '貼圖', '掩體外框'): print(k, json.dumps(v, ensure_ascii=False, default=lambda x: x.item())[:420])
