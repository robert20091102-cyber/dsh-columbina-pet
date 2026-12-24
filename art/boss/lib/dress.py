"""使用痕跡與接觸陰影：匯出前掃過整塊模型，依成因自動加上去。
牆腳積灰（貼地處）、壓頂下的水痕、鐵件鏽水、碰撞高度的掉漆、裂紋與補水泥、修補鋼板、手寫記號、布邊縫線、臨時線管、地面積塵與踩踏。
痕跡物件是原物件的子節點 `Wear_<原名>`，跟著門扇、樞紐與可換件一起移動和隱藏；全部共用一個 Grime 材質。"""
import math
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import geo
from geo import DECALS, tr as tr_
WALL = {'Conc', 'Stone', 'StoneWet', 'Tile', 'Ceramic', 'Paint', 'Gloss', 'Metal', 'Wood'}; MASON = {'Conc', 'Stone'}; FLOOR = {'Deck', 'DeckWet', 'Plate', 'Tile', 'Stone', 'Wood', 'Conc', 'Metal'}; CLEAR = {'Glass', 'Net', 'Decal', 'Grime', 'Water', 'LeafD', 'Leaf', 'Sky'}
def srgb(c): return np.where(np.asarray(c) <= .0031308, np.asarray(c) * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
def hx(c): return 'Grime#%02x%02x%02x' % tuple(int(round(max(0, min(1, q)) * 255)) for q in c)
def names(o):
    n = []
    while o: n.append(o.name); o = o.parent
    return n
def moves(o):
    """會動、會換或會隱藏的物件：門扇、升降台、任務物、可換的車。貼在上面的痕跡要跟著它走。"""
    return any(k in q for q in names(o) for k in ('Pivot', 'Truck', 'Train', 'Carriage', '_Intact')) or 'Story' in names(o)
class Scan:
    """整塊模型的三角面，附材質與頂點色，供射線查詢。座標用場地座標。"""
    def __init__(s, objs):
        P, T, C, M, O, b = [], [], [], [], [], 0; s.objs = list(objs); s.mv = [moves(o) for o in s.objs]
        for i, o in enumerate(s.objs):
            me = o.data; me.calc_loop_triangles(); n = len(me.vertices); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); mi = np.empty(len(t), np.int32); me.loop_triangles.foreach_get('material_index', mi); nm = np.array([m.name for m in me.materials]); keep = ~np.isin(nm[mi], list(CLEAR)) if len(t) else np.zeros(0, bool)
            if not keep.any(): continue
            c = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', c); A = np.array(o.matrix_world); c = c.reshape(-1, 3).astype(float) @ A[:3, :3].T + A[:3, 3]; l = np.empty(len(t) * 3, np.int32); me.loop_triangles.foreach_get('loops', l); q = np.empty(len(me.loops) * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', q); P.append(np.stack([c[:, 0], c[:, 2], -c[:, 1]], -1)); T.append(t[keep] + b); C.append(q.reshape(-1, 4)[l.reshape(-1, 3)[:, 0], :3][keep]); M.append(nm[mi][keep]); O.append(np.full(int(keep.sum()), i)); b += n
        s.P, s.T, s.C, s.M = np.vstack(P), np.vstack(T), np.vstack(C), np.concatenate(M); s.O = np.concatenate(O); s.t = BVHTree.FromPolygons(s.P.tolist(), s.T.tolist())
    def owner(s, H):
        """這幾個三角面都在同一個會動的物件上 → 該物件編號；都在固定物上 → -1；混在一起 → None（不貼）。"""
        q = {int(s.O[i]) if s.mv[s.O[i]] else -1 for i in H}; return q.pop() if len(q) == 1 else None
    def ray(s, p, d, L): return s.t.ray_cast(V(p), V(d), L)
    def free(s, p, d, L): return s.t.ray_cast(V(p), V(d), L)[0] is None
RND = np.random.default_rng(3).normal(size=(14, 3)); RND /= np.linalg.norm(RND, axis=1)[:, None]; RND = [V(q) for q in RND]
def occlude(o, sc, k=.42, R=.85):
    """頂點遮蔽：只看近處 0.85 m 的接觸關係，略帶冷色，乘進頂點色。"""
    me = o.data; n = len(me.vertices); A = o.matrix_world; N3 = A.to_3x3(); ao = np.ones(n, np.float32); ex = np.zeros(n, np.float32); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); c = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); ln = np.linalg.norm(c[e[:, 0]] - c[e[:, 1]], axis=1); np.maximum.at(ex, e[:, 0], ln); np.maximum.at(ex, e[:, 1], ln)
    for i, v in enumerate(me.vertices):
        w = A @ v.co; nn = N3 @ v.normal; nn = V((nn.x, nn.z, -nn.y)); 
        if nn.length < 1e-6: continue
        nn.normalize(); p = V((w.x, w.z, -w.y)) + nn * .025; s = 0.; bk = 0
        for r in RND:
            d = nn * 1.02 + r; d.normalize(); h = sc.t.ray_cast(p, d, R)
            if h[0] is not None:
                if h[1].dot(d) < 0: s += 1 - h[3] / R
                else: bk += 1
        ao[i] = .8 if bk > 5 else 1 - s / len(RND)
    f = k * np.clip(1.5 / np.maximum(ex, .3), .45, 1); m = 1 - (1 - ao) * f; lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); m = m[lv]; q = np.empty(len(me.loops) * 4, np.float32); ca = me.color_attributes['Col']; ca.data.foreach_get('color', q); q = q.reshape(-1, 4); d = 1 - m; q[:, :3] *= np.stack([1 - d * 1.05, 1 - d, 1 - d * .9], -1); ca.data.foreach_set('color', np.clip(q, 0, 1).ravel())
def quads(o):
    """牆面候選：近似矩形的四邊形（世界座標）。"""
    me = o.data; A = o.matrix_world; c = [None] * len(me.vertices); nm = [m.name for m in me.materials]; col = me.color_attributes['Col'].data
    for f in me.polygons:
        if len(f.vertices) != 4 or f.area < .1: continue
        q = []
        for i in f.vertices:
            if c[i] is None: w = A @ me.vertices[i].co; c[i] = V((w.x, w.z, -w.y))
            q.append(c[i])
        a, b = q[1] - q[0], q[3] - q[0]
        if a.length < .02 or b.length < .02 or abs(a.normalized().dot(b.normalized())) > .06 or (q[2] - (q[1] + b)).length > .06: continue
        k = f.loop_start; yield q, nm[f.material_index], np.array(col[k].color[:3])
class Wear:
    def __init__(s, p, sc): s.p = p; s.sc = sc; s.n = {}; s.hand = 0; s.cable = 0; s.plates = 0; s.fix = []; s.mover = False; s.G = {}; s.off = 0
    def route(s, g, H, fixed=False):
        """整面牆、整片地的大痕跡：落在門扇上就交給門扇，跨在門縫上就不貼。"""
        k = s.sc.owner(H)
        if k == -1: return g
        s.off += 1; return geo.G() if k is None or fixed else s.G.setdefault(k, geo.G())
    def put(s, g, name, o, u, v, n, w, h, col, off=.007, flip=False):
        """在面上貼一張：o 為左下角，u 向右、v 向上。先確認前方沒被擋、底下真的有面。"""
        P = [o + n * off, o + u * w + n * off, o + u * w + v * h + n * off, o + v * h + n * off]; u0, v0, u1, v1 = DECALS[name]; u0, u1 = (u1, u0) if flip else (u0, u1)
        g.f_ = 1; g.quad([tuple(q) for q in P], col, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))); s.n[name] = s.n.get(name, 0) + 1
    def ok(s, o, u, v, n, w, h, need=3):
        k = 0
        for a, b in ((.5, .5), (.12, .15), (.88, .15), (.12, .85), (.88, .85)):
            q = o + u * w * a + v * h * b
            if not s.sc.free(q + n * .012, n, .1): continue
            r = s.sc.ray(q + n * .04, -n, .09); k += r[0] is not None and r[1].dot(n) > .9 and abs(r[3] - .04) < .012
        return k >= need
    def wall(s, g, q, mat, c, rng, calm):
        n = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); base = srgb(c); lum = float(base.mean())
        if abs(n.y) > .35: return s.cloth(g, q, n, base) if mat == 'Cloth' else None
        E = [(q[i], q[(i + 1) % 4]) for i in range(4)]; i = min(range(4), key=lambda i: (E[i][0].y + E[i][1].y)); o, r = E[i]; u = r - o; w = u.length
        if w < .02: return
        u /= w; v = (q[(i + 2) % 4] - r); h = v.length; v /= h
        if v.y < .85: return
        if mat == 'Cloth': return s.cloth(g, q, n, base)
        if mat not in WALL: return
        mid = o + u * w / 2; dn = s.sc.ray(mid + n * .12 + v * min(.3, h * .5), (0, -1, 0), 4.); fy = dn[0].y if dn[0] is not None and dn[1].y > .6 else None; bot = o.y; dark = base * (.52 if lum > .35 else .62) * np.array([1.03, 1., .95]); dust = base * .55 + np.array([.62, .59, .53]) * .3
        if fy is not None and w > .5 and h > .3 and -.6 < bot - fy < .3:   # 牆腳
            y0 = max(0., fy - bot); hh = min(.62 if mat in MASON or mat == 'Tile' else .42, (h - y0) * .55); L = 0.
            while L < w - .25 and hh > .08:
                l = min(w - L, rng.uniform(1.6, 3.2)); a = o + u * L + v * y0
                if rng.random() < (.62 if calm else .8) and s.ok(a, u, v, n, l, hh): s.put(g, f'g_base{rng.integers(4)}', a, u, v, n, l, hh * rng.uniform(.75, 1.15), hx(dark if lum > .3 else dust), flip=rng.random() < .5)
                e = a + n * .015 + V((0, .06, 0)); D = rng.uniform(.4, .75)   # 牆邊地面積塵：靠牆濃
                if l > .7 and rng.random() < .75: s.floorstrip(g, e, u, n, l, D, rng)
                L += l * rng.uniform(.92, 1.3)
        top = o.y + h; fl = fy if fy is not None else bot
        if mat != 'Wood' and h > 1.5 and w > .6 and mat != 'Metal':   # 壓頂接縫下的水痕
            for _ in range(int(rng.random() < min(.6, .13 * w)) + int(w > 4 and rng.random() < .4)):
                b = rng.uniform(.5, 1.1); l = min(h * .75, rng.uniform(.7, 1.9))
                if b < w: a = o + u * rng.uniform(0, w - b) + v * (h - l); s.ok(a, u, v, n, b, l, 4) and s.put(g, f'g_drip{rng.integers(4)}', a, u, v, n, b, l, hx(dark * 1.12), .0075, rng.random() < .5)
        if mat in MASON and h > 1.1 and w > 1.2:
            if rng.random() < .13: b = rng.uniform(.6, min(1.5, w * .6)); a = o + u * (0.02 if rng.random() < .5 else rng.uniform(0, w - b)) + v * (h - b * 1.02 if rng.random() < .5 else rng.uniform(0, max(.01, h - b))); b < h and s.ok(a, u, v, n, b, b, 5) and s.put(g, f'g_crack{rng.integers(3)}', a, u, v, n, b, b, hx(base * .45), .006, rng.random() < .5)
            if rng.random() < .09: b = rng.uniform(.45, .95); a = o + u * rng.uniform(.05, max(.06, w - b - .05)) + v * rng.uniform(.1, max(.11, min(h - b * .75, 1.9))); s.ok(a, u, v, n, b, b * .75, 5) and s.put(g, f'g_patch{rng.integers(2)}', a, u, v, n, b, b * .75, hx(base * rng.uniform(.9, 1.12) * np.array([.985, 1., 1.01])), .005, rng.random() < .5)
        if mat in ('Paint', 'Metal', 'Gloss') and w > .12 and h > .12:
            if h > .9 and w > .3 and rng.random() < .09: b = rng.uniform(.16, .3); l = min(h * .6, rng.uniform(.4, .9)); a = o + u * rng.uniform(0, w - b) + v * (h - l); s.ok(a, u, v, n, b, l, 4) and s.put(g, f'g_rust{rng.integers(2)}', a, u, v, n, b, l, hx((.46, .3, .2)), .0068)
            bare = hx((.66, .66, .64) if lum < .55 else (.42, .42, .41)); z = rng.random   # 露出底材：深漆露亮鋼、淺漆露舊底
            if mat != 'Metal':
                if -.2 < top - fl < 1.5 and w > .35 and z() < .5: l = min(w, rng.uniform(.4, 1.3)); a = o + u * rng.uniform(0, w - l) + v * h; d = min(.07, h * .3); s.ok(a - v * d, u, v, n, l, d) and s.put(g, f'g_chip{rng.integers(3)}', a - v * d, u, v, n, l, d, bare, .0055)
                if h > .4 and bot - fl < 1.4 and z() < .42:
                    e = z() < .5; l = min(h, rng.uniform(.4, 1.1)); d = min(.06, w * .25); y = rng.uniform(0, min(h - l, max(0., 1.2 - bot + fl))) if h > l else 0
                    a, U, W_ = (o + v * (y + l), -v, u) if e else (o + u * w + v * y, v, -u); s.ok(a, U, W_, n, l, d) and s.edge(g, a, U, W_, n, l, d, bare, rng)
                if w > .5 and h > .5 and bot - fl < 1.6 and z() < .2: b = min(w, h, rng.uniform(.45, .8)); a = o + u * rng.uniform(0, w - b) + v * rng.uniform(0, max(0, min(h - b, 1.1))); s.ok(a, u, v, n, b, b, 5) and s.put(g, 'g_scr0', a, u, v, n, b, b, hx(base * 1.25 + .06), .005, z() < .5)
            if w > 1.1 and h > 1.1 and s.plates < 9 and z() < .06: s.plate(g, o, u, v, n, w, h, base, rng, fl)
        if s.hand < 5 and lum > .3 and w > .9 and bot - fl < .8 and top - fl > 1.7 and rng.random() < .035:
            a = o + u * rng.uniform(.05, w - .75) + v * (rng.uniform(1.25, 1.6) + fl - bot)
            if s.ok(a, u, v, n, .7, .29, 5): s.put(g, f'g_hand{(s.hand * 3 + int(rng.integers(3))) % 8}', a, u, v, n, .7, .29, hx((.2, .24, .27) if lum > .5 else (.86, .84, .78)), .009); s.hand += 1
        if s.cable < 3 and w > 2.2 and mat in MASON | {'Tile'} and h > 2.9 and rng.random() < .12: s.wire(g, o, u, v, n, w, h, rng, fl)
    def edge(s, g, a, U, W_, n, l, d, bare, rng):
        """直邊掉漆：最密的一側貼著邊。"""
        P = [a + n * .0055, a + U * l + n * .0055, a + U * l + W_ * d + n * .0055, a + W_ * d + n * .0055]; u0, v0, u1, v1 = DECALS[f'g_chip{rng.integers(3)}']; uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        if (P[1] - P[0]).cross(P[3] - P[0]).dot(n) < 0: P.reverse(); uv.reverse()
        g.quad([tuple(q) for q in P], bare, uv); s.n['g_edge'] = s.n.get('g_edge', 0) + 1
    def floorstrip(s, g, e, u, n, l, D, rng):
        """貼著實際地面四角落點；坡面也服貼。"""
        n = V((n.x, 0, n.z)).normalized(); P = []; H = []
        for a, b in ((0, 0), (l, 0), (l, D), (0, D), (l / 2, D / 2)):
            h = s.sc.ray(e + u * a + n * b + V((0, .3, 0)), (0, -1, 0), .75)
            if h[0] is None or h[1].y < .9 or s.sc.M[h[2]] not in FLOOR: return
            P.append(h[0]); H.append(h[2])
        if abs(P[4].y - (P[0].y + P[2].y) / 2) > .012 or abs((P[0].y + P[2].y) - (P[1].y + P[3].y)) > .02: return
        c = srgb(s.sc.C[h[2]]); g = geo.G() if s.mover else s.route(g, H, True); s.lay(g, f'g_dust{rng.integers(2)}', [P[0], P[1], P[2], P[3]], hx(c * .62 * np.array([1.04, 1., .93])), top=True)
    def lay(s, g, name, P, col, top=False, off=.008):
        """P：靠牆左、靠牆右、外右、外左（或任意順序的四角）。"""
        u0, v0, u1, v1 = DECALS[name]; uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]; P = [p + V((0, off, 0)) for p in P]
        if (P[1] - P[0]).cross(P[3] - P[0]).y < 0: P.reverse(); uv.reverse()
        g.quad([tuple(q) for q in P], col, uv); s.n[name] = s.n.get(name, 0) + 1
    def down(s, x, z):
        """由上往下穿過屋頂，找到走道面。"""
        y = 7.
        for _ in range(6):
            h = s.sc.ray((x, y, z), (0, -1, 0), 14)
            if h[0] is None: return None
            if h[1].y > .9 and h[0].y < 3.6 and s.sc.M[h[2]] in FLOOR and s.sc.free(h[0] + V((0, .1, 0)), (0, 1, 0), 2.2): return h
            y = h[0].y - .05
    def drape(s, g, nm, at, a, b, r, k, off, tol=.01):
        """平貼在地面的一張；四角落點不共面就放棄。"""
        u, v = V((math.cos(r), 0, math.sin(r))), V((-math.sin(r), 0, math.cos(r))); P = []; Y = []; H = []
        for i, j in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5), (0, -.5), (0, .5), (-.5, 0), (.5, 0)):
            e = at + u * a * i + v * b * j; w = s.sc.ray(e + V((0, .35, 0)), (0, -1, 0), .8)
            if w[0] is None or w[1].y < .9 or s.sc.M[w[2]] not in FLOOR or not s.sc.free(w[0] + V((0, .02, 0)), (0, 1, 0), .5): return False
            P.append(w[0]); Y.append(w[0].y); H.append(w[2])
        if max(abs((Y[0] + Y[2]) / 2 - at.y), abs((Y[1] + Y[3]) / 2 - at.y), abs((Y[4] + Y[5]) / 2 - at.y), abs((Y[6] + Y[7]) / 2 - at.y)) > tol: return False
        c = srgb(s.sc.C[s.sc.ray(at + V((0, .3, 0)), (0, -1, 0), .6)[2]]); s.lay(s.route(g, H), nm, P[:4], hx(c * k * np.array([1.02, 1., .96])), off=off); return True
    def floor(s, g, W, D, rng, calm):
        """走道：依離牆距離分布。大片舊水漬與連續胎印給中距離看；踩踏、刮痕給近距離看；房間中央減量。"""
        Cx, Cz = W / 2, D / 2
        for z in np.arange(2.5, D - 1.5, 5.2):
            for x in np.arange(2.5, W - 1.5, 5.2):
                h = s.down(x + rng.uniform(-1.6, 1.6), z + rng.uniform(-1.6, 1.6)); t = rng.random(); mid = calm and abs(x - Cx) < W * .22 and abs(z - Cz) < D * .22
                if h is None or t > (.3 if mid else .62): continue
                f = rng.uniform(2.6, 5.4); any(s.drape(g, f'g_stain{rng.integers(2)}', h[0], f * k, f * k * rng.uniform(.6, 1.), rng.uniform(0, 6.28), (.5 if s.sc.M[h[2]] != 'Tile' else .62) + (.12 if calm else 0), .005) for k in (1., .7, .45))
        for _ in range(int(D / 9) + int(W * D / 420)):   # 胎印：三到六節連成一道，順著行進方向微彎
            x, z, r = rng.uniform(1.5, W - 1.5), rng.uniform(1, D - 1), rng.normal(0, .3); bend = rng.normal(0, .07)
            for k in range(rng.integers(3, 7)):
                h = s.down(x, z)
                if h is None or not all(s.drape(g, 'g_tire', h[0] + V((math.cos(r), 0, math.sin(r))) * q, .42, 2.05, r, .6, .0062) for q in (-.75, .75)): break
                x -= math.sin(r) * 1.75; z += math.cos(r) * 1.75; r += bend
        for z in np.arange(.8, D - .8, 2.7):
            for x in np.arange(.8, W - .8, 2.7):
                h = s.down(x + rng.uniform(-1, 1), z + rng.uniform(-1, 1))
                if h is None: continue
                m = s.sc.M[h[2]]; q = h[0] + V((0, .35, 0)); wd = min((s.sc.ray(q, d, 2.4)[3] or 2.4) for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))); t = rng.random(); k = .72 if calm else 1.
                if t < .28 * k: nm, a, b, kk = 'g_scuff', 1.1, 1.1, .7
                elif t < .44 * k: nm, a, b, kk = 'g_scr1', 1.1, 1.1, .7 if m != 'Plate' else 1.35
                elif t < .48 * k and wd < 2: nm, a, b, kk = 'g_oil', .7, .7, .62
                elif t < .57 * k and wd < 2.2 and m in ('Deck', 'Tile', 'Stone'): nm, a, b, kk = f'g_crack{rng.integers(3)}', 1.6, 1.6, .55
                elif t < .62 * k and wd < 2.2 and m == 'Deck': nm, a, b, kk = f'g_patch{rng.integers(2)}', 1.4, 1.1, .9
                else: continue
                f = rng.uniform(.8, 1.3); s.drape(g, nm, h[0], a * f, b * f, rng.normal(0, .22) if nm in ('g_scuff', 'g_scr1') else rng.uniform(0, 6.28), kk, .0068)
    def sides(s, g, W, D, rng, calm):
        """整面牆的尺度：雨痕從牆頂垂下、牆腳返潮，跨過板縫；每隔十幾公尺一件維修設備。"""
        last = []; pts = [(x, z, d) for z in np.arange(1.5, D - 1, 2.4) for x, d in ((W * .5, 1), (W * .5, -1), (W * .25, -1), (W * .75, 1))] + [(x, z, d) for x in np.arange(1.5, W - 1, 2.4) for z, d in ((D * .5, 2), (D * .5, -2))] if calm else [(x, z, d) for z in np.arange(1.5, D - 1, 2.4) for x in (W * .2, W * .5, W * .8) for d in (1, -1)]
        for x, z, d in pts:
            h = s.down(x, z)
            if h is None: continue
            y = h[0].y; r = s.sc.ray((x, y + 1.7, z), ((1 if d > 0 else -1), 0, 0) if abs(d) == 1 else (0, 0, 1 if d > 0 else -1), max(W, D))
            if r[0] is None or abs(r[1].y) > .2 or s.sc.M[r[2]] not in WALL: continue
            n = V((r[1].x, 0, r[1].z)).normalized(); u = V((0, 1, 0)).cross(n); f = s.down(r[0].x + n.x * .5, r[0].z + n.z * .5); key = r[0]
            if f is None or any((key - q).length < 2.1 for q in last): continue
            last.append(key); fy = f[0].y; c = srgb(s.sc.C[r[2]]); top = 0
            for k in range(1, 26):
                q = s.sc.ray(V((r[0].x, fy + 1.7 + k * .2, r[0].z)) + n * .3, -n, .75)
                if q[0] is None or abs(q[3] - .3) > .3: break
                top = 1.7 + k * .2
            if top < 1.8: continue
            def plane(w, y0, hh, tol):   # 取最突出的面當貼面；凹凸太大就不貼
                E = [s.sc.ray(V((r[0].x, fy + y0 + hh * j, r[0].z)) + u * w * i + n * .3, -n, .6) for i in (-.48, -.2, .2, .48) for j in (.06, .5, .94)]
                H[:] = [e[2] for e in E if e[0] is not None]; return None if any(e[0] is None or e[1].dot(n) < .5 for e in E) or max(e[3] for e in E) - min(e[3] for e in E) > tol else .3 - min(e[3] for e in E)
            H = []; t = rng.random()
            if t < .55:
                w, hh = rng.uniform(1.3, 2.6), min(top - .25, rng.uniform(1.4, 2.9)); o = plane(w, top - hh - .04, hh, .1)
                if o is not None: s.put(s.route(g, H), f'g_drip{rng.integers(4)}', V((r[0].x, fy + top - hh - .04, r[0].z)) - u * w / 2 + n * o, u, V((0, 1, 0)), n, w, hh, hx(c * .5 * np.array([1., 1., .98])), .006, rng.random() < .5)
            if rng.random() < .5:
                w, hh = rng.uniform(2., 3.4), rng.uniform(.55, 1.); o = plane(w, .02, hh, .09)
                if o is not None: s.put(s.route(g, H), f'g_base{rng.integers(4)}', V((r[0].x, fy + .01, r[0].z)) - u * w / 2 + n * o, u, V((0, 1, 0)), n, w, hh, hx(c * .5 * np.array([1.03, 1., .95])), .0055, rng.random() < .5)
            if t > .62 and not calm and all(math.hypot(q[0] - key.x, q[2] - key.z) > 3 for q in s.p.pts.values()) and all((key - q).length > 11 for q in s.fix) and len(s.fix) < 8:
                o = plane(1.1, 1.15, .95, .1)
                if o is not None: s.fixture(s.route(g, H, True), V((r[0].x, fy, r[0].z)) + n * o, u, n, c, top, rng); s.fix.append(key)
    def fixture(s, g, at, u, n, c, top, rng):
        """牆上維修設備，凸出不到 16 cm、離地 1.1 m 以上：接線盒與線管、百葉、告示板、滅火器箱。"""
        k = (len(s.fix) + int(rng.integers(2))) % 4; M = geo.Matrix((u, V((0, 1, 0)), n)).transposed().to_4x4(); M.translation = at; lum = float(c.mean()); body = '#%02x%02x%02x' % tuple(int(255 * q) for q in np.clip(c * .72 + np.array([.03, .05, .06]), 0, 1)); g.push(M); P = 'Paint' + body; D = geo.shade(P, .72); L = geo.shade(P, 1.22)
        if k == 0:
            g.box((-.24, 1.25, -.03), (.24, 1.95, .13), P, .014, 'n'); g.box((-.2, 1.3, .125), (.2, 1.9, .148), L, .008, 'n'); g.box((.12, 1.54, .145), (.155, 1.68, .175), 'Metal#b4b9ba', .005, 'n'); [g.box((-.26, y, .02), (-.23, y + .08, .14), D, .003) for y in (1.36, 1.76)]; [g.cyl((x, 1.94, .05), (x, max(2.1, top - .1), .05), .022, m, 7, caps=(False, False)) for x, m in ((-.12, 'Metal#8f9698'), (.02, 'Metal#8f9698'), (.13, 'Rubber#3a3f41'))]; [g.box((-.17, y, -.01), (.17, y + .035, .08), D, .004, 'n') for y in np.arange(2.25, top - .2, .85)]; g.pipe([(-.05, 1.26, .05), (-.05, 1.12, .05), (.42, 1.1, .03), (.42, 1.1, -.04)], .014, 'Rubber#2f3436', 6, .06); g.decal('g_chip1', (.07, 1.6, .1485), .3, .1, 'Grime#c6c8c4')
        elif k == 1:
            g.box((-.42, 1.3, -.03), (.42, 1.95, .07), D, .012, 'n'); [(g.push(tr_(0, 1.4 + .095 * j, .075) @ geo.rot('X', 32)), g.box((-.37, -.045, -.006), (.37, .045, .006), L if j == 3 else P, .003), g.pop()) for j in range(6)]; [g.lathe((x, y, .069), (0, 0, 1), [(0, .02), (.012, .015)], 'Metal#aeb3b3', 6, (False, True)) for x in (-.395, .395) for y in (1.33, 1.92)]; g.decal('g_rust1', (-.28, 1.04, .004), .16, .5, 'Grime#6f4d39')
        elif k == 2:
            g.box((-.5, 1.2, -.03), (.5, 1.92, .03), 'Wood#8a7358', .01, 'n'); g.box((-.45, 1.25, .028), (.45, 1.87, .034), 'Cloth#8d927f', 0, 'n'); g.decal('g_note', (0, 1.56, .036), .84, .56, 'Grime#efe8d6')
        else:
            g.box((-.27, 1.12, -.03), (.27, 1.9, .14), 'Paint#8e4a3c', .014, 'n'); g.box((-.22, 1.17, .136), (.22, 1.85, .15), 'Paint#a35a49', .006, 'n'); g.box((-.15, 1.42, .148), (.15, 1.76, .154), 'Paint#3b4042', .003, 'n'); g.box((-.05, 1.25, .148), (.05, 1.28, .17), 'Metal#c0c4c4', .004, 'n'); g.decal('g_chip2', (-.05, 1.82, .1515), .34, .07, 'Grime#c9c5bb')
        g.pop()
    def cloth(s, g, q, n, base):
        """布邊縫線：沿四邊內縮 3 cm。"""
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; u = b - a; l = u.length; d = (q[(i + 3) % 4] - a)
            if l < .3 or d.length < .2: continue
            u /= l; d.normalize(); k = max(1, round(l / 1.1))
            for j in range(k): o = a + u * l * j / k + d * .025; s.ok(o, u, d, n, l / k, .03, 2) and s.put(g, 'g_stitch', o, u, d, n, l / k, .034, hx(base * .55), .004)
    def plate(s, g, o, u, v, n, w, h, base, rng, fl):
        """後補的鋼板：新一點的漆、四角螺栓、周圍一圈焊道，旁邊常有一行鏽水。"""
        a, b = rng.uniform(.36, .62), rng.uniform(.28, .46); y = min(h - b - .08, max(.08, rng.uniform(.5, 1.9) + fl - (o.y))); p = o + u * rng.uniform(.1, w - a - .1) + v * y
        if not s.ok(p, u, v, n, a, b, 5): return
        M = geo.Matrix((u, v, n)).transposed().to_4x4(); M.translation = p; c = np.clip(base * .9 + np.array([.07, .1, .1]), 0, 1); g.push(M); g.box((0, 0, -.004), (a, b, .014), 'Paint#%02x%02x%02x' % tuple(int(t * 255) for t in c), .004, 'n'); g.pop(); s.put(g, 'g_bolts', p, u, v, n, a, b, 'Grime#c9c7c0', .0165); [s.put(g, 'g_weld', p + v * t - v * .018 , u, v, n, a, .036, hx(base * .75), .006) for t in (0, b)]; s.plates += 1
        if y > .6: s.put(g, 'g_rust0', p + u * a * .12 - v * .5, u, v, n, .12, .5, hx((.46, .3, .2)), .0062)
    def wire(s, g, o, u, v, n, w, h, rng, fl):
        """臨時線管：三四個夾子，中間微垂，尾端塞回牆裡。"""
        l = min(w - .3, 5.5); y = min(h - .35, 2.75 + fl - o.y); a = o + u * (w - l) / 2 + v * y
        if any(not s.sc.free(a + u * l * k / 8 - v * z + n * .008, n, .14) or s.sc.ray(a + u * l * k / 8 - v * z + n * .05, -n, .08)[0] is None for k in range(9) for z in (0, .1)): return
        k = max(2, round(l / 1.3)); P = [a + n * -.02]
        for i in range(k):
            for t in (0, .25, .5, .75): P.append(a + u * l * (i + t) / k + n * .032 - v * (.075 * 4 * t * (1 - t)))
        P += [a + u * l + n * .032, a + u * l - n * .02]; g.sweep([tuple(q) for q in P], .013, 'Rubber#33383a', 5, False); M = geo.Matrix((u, v, n)).transposed().to_4x4()
        for i in range(k + 1): Q = M.copy(); Q.translation = a + u * min(l - .03, max(.03, l * i / k)); g.push(Q); g.box((-.022, -.03, -.004), (.022, .03, .052), ('Metal#9aa2a4', 'Paint#c1964b')[i == 1], .005, 'n'); g.pop()
        s.cable += 1
def dress(p):
    """掃描 → 頂點遮蔽 → 痕跡。每塊只做一次；共用外景不加。"""
    if getattr(p, 'dressed', False) or not DECALS.get('g_base0'): return
    p.dressed = True; bpy.context.view_layer.update(); tree = lambda o: [o] + [q for c in o.children for q in tree(c)]; L = [o for o in tree(p.root) if o.type == 'MESH' and len(o.data.polygons)]; far = lambda o: any(n.startswith(('SharedWorld', 'RoomProxy')) for n in names(o)); near = [o for o in L if not far(o) and 'Col' in o.data.color_attributes]
    if not near: return
    sc = Scan([o for o in L if not o.name.startswith('Sky') and 'Col' in o.data.color_attributes]); w = Wear(p, sc); room = p.seg in ('Room', 'D'); seen = set(); fl = []
    for o in near:
        if o.data.users == 1 and o.data.name not in seen: occlude(o, sc); seen.add(o.data.name)
    sc.C = Scan([o for o in L if not o.name.startswith('Sky') and 'Col' in o.data.color_attributes]).C
    for k, o in enumerate(near):
        if o.data.users > 1 or o.data.name.startswith(('Points',)): continue
        w.mover = moves(o); g = geo.G(); rng = np.random.default_rng(sum(map(ord, o.name)) * 31 + len(o.data.polygons))
        for q, m, c in quads(o):
            x, z = (q[0].x + q[2].x) / 2, (q[0].z + q[2].z) / 2
            nn = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); away = (x < .1 and nn.x < -.3) or (x > p.W - .1 and nn.x > .3) or (z < .1 and nn.z < -.3) or (z > p.D - .1 and nn.z > .3)   # 背向場內的面玩家看不到
            if not away and -5 < x < p.W + 5 and -6 < z < p.D + 5 and min(t.y for t in q) < 5: w.wall(g, q, m, c, rng, room)
        if 'Floor' in names(o) and not fl: fl.append(o)
        if g.f: attach(p, g, o)
    if fl: g = geo.G(); w.sides(g, p.W, p.D, np.random.default_rng(p.W + p.D * 3), room); g.f and attach(p, g, next((o for o in near if 'Shell' in names(o) and not any('Pivot' in q for q in names(o))), fl[0]), 'WearWall_')
    if fl: g = geo.G(); w.floor(g, p.W, p.D, np.random.default_rng(p.W * 7 + p.D), room); g.f and attach(p, g, fl[0], 'WearFloor_')
    for k, g in w.G.items(): g.f and attach(p, g, sc.objs[k], 'WearMove_')
    print('痕跡', p.seg, sum(w.n.values()), dict(sorted(w.n.items())), '補板', w.plates, '線管', w.cable, '設備', len(w.fix), '隨門', {sc.objs[k].name: len(g.f) for k, g in w.G.items()}, '改貼', w.off, flush=True)
def attach(p, g, o, pre='Wear_'):
    """做成 o 的子物件，世界位置不變。"""
    e = g.build(pre + o.name + ('_Mark' if pre != 'Wear_' else ''), p.col, None); e.parent = o; e.matrix_parent_inverse = o.matrix_world.inverted(); return e
