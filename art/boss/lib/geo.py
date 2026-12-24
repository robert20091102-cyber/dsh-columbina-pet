"""幾何收集器。座標一律是場地座標（x 東、y 上、z 南，公尺），只在 build() 轉成 Blender 的 (x,-z,y)。
材質寫成「材質名#色碼」，例如 'Paint#294247'；色碼進頂點色，貼圖只有中性筆觸，所以一張貼圖能給所有漆色共用。"""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt
V = Vector
def rot(axis, deg): return Matrix.Rotation(math.radians(deg), 4, axis)
def tr(x, y=0, z=0): return Matrix.Translation((x, y, z))
def scl(x, y, z): return Matrix.Diagonal((x, y, z, 1))
def conv(p): return (p[0], -p[2], p[1])
def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def shade(m, k):
    """把材質字串的顏色乘上 k（sRGB 空間），用來做亮面、背光面。"""
    n, h = m.split('#'); c = [max(0, min(255, round(int(h[i:i + 2], 16) * k))) for i in (0, 2, 4)]; return '%s#%02x%02x%02x' % (n, *c)
def hexmix(a, b, t): return '#%02x%02x%02x' % tuple(round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ramp(a, b, x): return np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
EDGE = 1.3   # 倒角接光的提亮倍率

class G:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = {}; s.T = Matrix.Identity(4); s.st = []; s.p = []; s.pT = []   # p：每面屬於哪個零件；pT：零件擺放矩陣，讓木紋、拉絲順著零件走
    def push(s, M): s.st.append(s.T); s.T = s.T @ M; return s
    def pop(s): s.T = s.st.pop(); return s
    def at(s, x, y, z, ry=0): return s.push(tr(x, y, z) @ rot('Y', ry) if ry else tr(x, y, z))
    def add(s, vs, fs, mat, closed=True, uvs=None):
        if closed and fs:
            o = vs[0] if closed is True else sum(vs, V((0, 0, 0))) / len(vs); q = [p - o for p in vs]; vol = 0
            for f in fs:
                a = q[f[0]]
                for i in range(1, len(f) - 1): vol += a.dot(q[f[i]].cross(q[f[i + 1]]))
            if vol < 0: fs = [tuple(reversed(f)) for f in fs]
        flip = s.T.determinant() < 0; o = len(s.v); s.v += [s.T @ p for p in vs]; s.pT.append(s.T); s.p += [len(s.pT) - 1] * len(fs)
        for i, f in enumerate(fs):
            if uvs: s.uv[len(s.f)] = tuple(reversed(uvs[i])) if flip else uvs[i]
            s.f.append(tuple(k + o for k in (reversed(f) if flip else f))); s.m.append(mat[i] if isinstance(mat, list) else mat)
    # ---------- 盒 ----------
    def box(s, a, b, m, c=.015, skip='', edge=None):
        """兩對角 a、b；c 倒角。skip 省略貼死的面：w e b t n s。mat 可給 dict(面→材質)。"""
        lo = [min(p, q) for p, q in zip(a, b)]; hi = [max(p, q) for p, q in zip(a, b)]; c = min(c, min(h - l for l, h in zip(lo, hi)) * .3); D = (('w', 'e'), ('b', 't'), ('n', 's')); mm = (lambda k: m.get(k, m['*'])) if isinstance(m, dict) else (lambda k: m)
        if c <= 0:
            P = [V((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; F = dict(w=(0, 1, 3, 2), e=(4, 6, 7, 5), b=(0, 4, 5, 1), t=(2, 3, 7, 6), n=(0, 2, 6, 4), s=(1, 5, 7, 3)); K = [k for k in F if k not in skip]
            return s.add(P, [F[k] for k in K], [mm(k) for k in K], False)
        ed = shade(mm('*'), edge or EDGE) if edge != 0 else mm('*'); P, ix = [], {}
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1):
                    q = ((lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]); d = [c if e == 0 else -c for e in (i, j, k)]
                    for n in range(3): ix[i, j, k, n] = len(P); P.append(V([q[t] + (0 if t == n else d[t]) for t in range(3)]))
        F, M = [], []; mid = V([(l + h) / 2 for l, h in zip(lo, hi)])
        def put(f, mt):
            n = V()
            for i in range(1, len(f) - 1): n += (P[f[i]] - P[f[0]]).cross(P[f[i + 1]] - P[f[0]])
            ce = V()
            for i in f: ce += P[i]
            F.append(tuple(f) if n.dot(ce / len(f) - mid) > 0 else tuple(reversed(f))); M.append(mt)
        def key(n, e, u, w): q = [0, 0, 0]; q[n] = e; o = [t for t in range(3) if t != n]; q[o[0]] = u; q[o[1]] = w; return tuple(q)
        for n in range(3):
            o = [t for t in range(3) if t != n]
            for e in (0, 1):
                if D[n][e] not in skip: put([ix[key(n, e, *t) + (n,)] for t in ((0, 0), (1, 0), (1, 1), (0, 1))], mm(D[n][e]))
            for u in (0, 1):
                for w in (0, 1):
                    if D[o[0]][u] in skip and D[o[1]][w] in skip: continue
                    A = [0, 0, 0]; B = [0, 0, 0]; B[n] = 1; A[o[0]] = B[o[0]] = u; A[o[1]] = B[o[1]] = w; put([ix[tuple(A) + (o[0],)], ix[tuple(B) + (o[0],)], ix[tuple(B) + (o[1],)], ix[tuple(A) + (o[1],)]], ed)
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1): put([ix[i, j, k, n] for n in range(3)], ed)
        s.add(P, F, M, False)
    def slab(s, cx, y0, cz, w, h, d, m, c=.015, skip=''): s.box((cx - w / 2, y0, cz - d / 2), (cx + w / 2, y0 + h, cz + d / 2), m, c, skip)
    def beam(s, p, q, w, h, m, c=0, up=(0, 1, 0), skip=''):
        """p→q 的方梁，w 橫、h 沿 up。"""
        p, q = V(p), V(q); d = q - p; L = d.length; z = d / L; u = V(up); x = u.cross(z); x = x.normalized() if x.length > 1e-4 else V((1, 0, 0)); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; s.push(M); s.box((-w / 2, -h / 2, 0), (w / 2, h / 2, L), m, c, skip); s.pop()
    def ibeam(s, p, q, w, h, m, t=.05, up=(0, 1, 0)):
        p, q, u = V(p), V(q), V(up).normalized(); [s.beam(p + u * k * (h / 2 - t / 2), q + u * k * (h / 2 - t / 2), w, t, m, 0, up) for k in (-1, 1)]; s.beam(p, q, t, h - 2 * t, m, 0, up, 'bt')
    # ---------- 旋轉、掃掠、放樣 ----------
    @staticmethod
    def _ax(ax): ax = V(ax).normalized(); u = ax.cross(V((0, 1, 0)) if abs(ax.y) < .9 else V((1, 0, 0))).normalized(); return ax, u, ax.cross(u)
    def lathe(s, at, axis, prof, m, n=16, caps=(True, True), a0=0):
        at = V(at); ax, u, w = s._ax(axis); P = [at + ax * d + (u * math.cos(i / n * math.tau + a0) + w * math.sin(i / n * math.tau + a0)) * r for d, r in prof for i in range(n)]
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
        M = [(m[j] if isinstance(m, (list, tuple)) else m) for j in range(len(prof) - 1) for i in range(n)]
        if caps[0]: F.append(tuple(reversed(range(n)))); M.append(M[0])
        if caps[1]: F.append(tuple(range((len(prof) - 1) * n, len(prof) * n))); M.append(M[-1])
        if not all(caps):   # 開口件：用側面外向判斷
            f = F[0]; nn = (P[f[1]] - P[f[0]]).cross(P[f[2]] - P[f[0]]); ce = (P[f[0]] + P[f[2]]) / 2 - at; ce -= ax * ce.dot(ax)
            if nn.length > 1e-9 and nn.dot(ce) < 0: F = [tuple(reversed(f)) for f in F]
        s.add(P, F, M, all(caps))
    def cyl(s, p, q, r, m, n=12, c=0, caps=(True, True), r1=None):
        d = V(q) - V(p); L = d.length; r1 = r if r1 is None else r1; s.lathe(p, d, [(0, r - c), (c, r), (L - c, r1), (L, r1 - c)] if c else [(0, r), (L, r1)], m, n, caps)
    def ring(s, at, axis, r0, r1, h, m, n=24):
        at = V(at); ax, u, w = s._ax(axis); L = [(0, r0), (0, r1), (h, r1), (h, r0)]; P = [at + ax * d + (u * math.cos(i / n * math.tau) + w * math.sin(i / n * math.tau)) * r for d, r in L for i in range(n)]; s.add(P, [(j * n + i, j * n + (i + 1) % n, (j + 1) % 4 * n + (i + 1) % n, (j + 1) % 4 * n + i) for j in range(4) for i in range(n)], m)
    def sweep(s, pts, r, m, n=8, caps=True, closed=False):
        pts = [V(p) for p in pts]; N = len(pts); r = r if isinstance(r, (list, tuple)) else [r] * N; tg = []
        for i in range(N): a = pts[(i - 1) % N] if closed or i else pts[i]; b = pts[(i + 1) % N] if closed or i < N - 1 else pts[i]; tg.append((b - a).normalized())
        u = tg[0].cross(V((0, 1, 0)) if abs(tg[0].y) < .9 else V((0, 0, 1))).normalized(); P = []
        for i in range(N): u = (u - tg[i] * u.dot(tg[i])).normalized(); w = tg[i].cross(u); P += [pts[i] + (u * math.cos(k / n * math.tau) + w * math.sin(k / n * math.tau)) * r[i] for k in range(n)]
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) % N * n + (i + 1) % n, (j + 1) % N * n + i) for j in range(N if closed else N - 1) for i in range(n)]
        if caps and not closed: F += [tuple(reversed(range(n))), tuple(range((N - 1) * n, N * n))]
        s.add(P, F, m)
    def pipe(s, pts, r, m, n=10, bend=None):
        """有彎頭的管線。"""
        P = [V(p) for p in pts]; Q = [P[0]]; bend = bend or r * 3
        for a, b, c in zip(P, P[1:], P[2:]):
            u = (a - b).normalized(); w = (c - b).normalized(); k = min(bend, (a - b).length * .45, (c - b).length * .45); Q += [b + u * k * (1 - t) ** 2 + w * k * t ** 2 for t in (0, .3, .7, 1)]
        s.sweep([tuple(q) for q in Q + [P[-1]]], r, m, n)
    def loft(s, secs, m, caps=(True, True), close=True):
        n = len(secs[0]); k = len(secs); r = range(n if close else n - 1); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in r]; M = [(m[i] if isinstance(m, (list, tuple)) else m) for j in range(k - 1) for i in r]
        if caps[0]: F.append(tuple(reversed(range(n)))); M.append(M[0])
        if caps[1]: F.append(tuple(range((k - 1) * n, k * n))); M.append(M[0])
        s.add([V(p) for q in secs for p in q], F, M, (True if all(caps) else 'c') if close else False)
    def extrude(s, poly, d0, d1, m, axis='z', c=0., caps=(True, True)):
        """2D 輪廓沿軸成形。axis：z→(x,y)、x→(z,y)、y→(x,z)。c 為兩端倒角。"""
        P2 = [V((p[0], p[1])) for p in poly]; n = len(P2); ar = sum(P2[i].x * P2[(i + 1) % n].y - P2[(i + 1) % n].x * P2[i].y for i in range(n))
        if ar < 0: P2.reverse()
        def inset(k):
            if not k: return P2
            o = []
            for i in range(n):
                a, b, q = P2[i - 1], P2[i], P2[(i + 1) % n]; e0 = (b - a).normalized(); e1 = (q - b).normalized(); mm = V((-e0.y - e1.y, e0.x + e1.x)); l = mm.length; o.append(b + mm / l * min(k / max(l / 2, .35), 2.2 * k) if l > 1e-4 else b)
            return o
        f = dict(z=lambda p, d: V((p.x, p.y, d)), x=lambda p, d: V((d, p.y, p.x)), y=lambda p, d: V((p.x, d, p.y)))[axis]; L = [(d0, c), (d0 + c, 0), (d1 - c, 0), (d1, c)] if c else [(d0, 0), (d1, 0)]; vs = [f(p, d) for d, k in L for p in inset(k)]; k = len(L); F = []; M = []
        ed = shade(m, EDGE) if c else m
        if caps[0]: F.append(tuple(reversed(range(n)))); M.append(m)
        if caps[1]: F.append(tuple(range((k - 1) * n, k * n))); M.append(m)
        for j in range(k - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]; M += [m if not c or j == 1 else ed] * n
        s.add(vs, F, M, True)
    def rbox(s, a, b, r, m, axis='y', c=.015, k=4):
        lo = [min(p, q) for p, q in zip(a, b)]; hi = [max(p, q) for p, q in zip(a, b)]; u, v, w = dict(y=(0, 2, 1), z=(0, 1, 2), x=(2, 1, 0))[axis]; P = []
        for cx, cy, a0 in ((hi[u] - r, hi[v] - r, 0), (lo[u] + r, hi[v] - r, 90), (lo[u] + r, lo[v] + r, 180), (hi[u] - r, lo[v] + r, 270)): P += [(cx + r * math.cos(math.radians(a0 + 90 * i / k)), cy + r * math.sin(math.radians(a0 + 90 * i / k))) for i in range(k + 1)]
        s.extrude(P, lo[w], hi[w], m, axis, min(c, (hi[w] - lo[w]) * .3))
    # ---------- 面、貼花、薄板 ----------
    def quad(s, p, m, uv=None, double=False):
        p = [V(q) for q in p]; s.add(p, [tuple(range(len(p)))], m, False, [uv] if uv else None)
        if double: s.add([q.copy() for q in p], [tuple(reversed(range(len(p))))], m, False, [tuple(reversed(uv))] if uv else None)
    def decal(s, name, c, w, h, m='Decal#ffffff', n='s', off=.006, turn=0, flip=False):
        """貼花。n：朝向 s n w e t；c 為中心，turn 為面內旋轉。"""
        u0, v0, u1, v1 = DECALS[name]; R = dict(s=rot('Y', 0), n=rot('Y', 180), e=rot('Y', 90), w=rot('Y', -90), t=rot('X', -90), b=rot('X', 90))[n] @ rot('Z', turn); s.push(tr(*c) @ R)
        if flip: u0, u1 = u1, u0
        s.quad([(-w / 2, -h / 2, off), (w / 2, -h / 2, off), (w / 2, h / 2, off), (-w / 2, h / 2, off)], m, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))); s.pop()
    def sheet(s, org, du, dv, us, vs, hole, m, th=0, back=None, reveal=None):
        """帶開口的板。法線朝 du×dv；th 為厚度。"""
        org, du, dv = V(org), V(du), V(dv); nn = du.cross(dv).normalized(); q = lambda u, v, d: org + du * u + dv * v - nn * d; C = {(i, j): not hole((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) for i in range(len(us) - 1) for j in range(len(vs) - 1)}
        for (i, j), ok in C.items():
            if not ok: continue
            a, b, c, d = us[i], us[i + 1], vs[j], vs[j + 1]; mt = m(a, c, b, d) if callable(m) else m; s.add([q(a, c, 0), q(b, c, 0), q(b, d, 0), q(a, d, 0)], [(0, 1, 2, 3)], mt, False)
            if not th: continue
            s.add([q(a, c, th), q(b, c, th), q(b, d, th), q(a, d, th)], [(3, 2, 1, 0)], back or mt, False)
            for (ni, nj), (p0, p1) in {(i - 1, j): ((a, d), (a, c)), (i + 1, j): ((b, c), (b, d)), (i, j - 1): ((a, c), (b, c)), (i, j + 1): ((b, d), (a, d))}.items():
                if not C.get((ni, nj), False): s.add([q(*p0, 0), q(*p0, th), q(*p1, th), q(*p1, 0)], [(0, 1, 2, 3)], reveal or mt, False)
    def corr(s, L, H, p, d, m, back=True):
        """浪板：寬 L 沿 x、高 H，朝 +z，原點在底邊中央。"""
        n = max(1, round(L / p)); p = L / n; pr = []
        for i in range(n): x = -L / 2 + i * p; pr += [(x, 0), (x + p * .3, 0), (x + p * .42, d), (x + p * .88, d)]
        pr.append((L / 2, 0)); k = len(pr); vs = [V((x, y, z)) for x, z in pr for y in (0, H)]; hi = shade(m, 1.1); lo = shade(m, .82); mt = [(lo, hi, m, lo)[i % 4] for i in range(k - 1)]; s.add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k - 1)], mt, False)
        if back: s.add([v - V((0, 0, .006)) for v in vs], [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(k - 1)], [shade(q, .8) for q in mt], False)
    def merge(s, o, M=None):
        """把另一個收集器併進來。"""
        M = s.T @ (M or Matrix.Identity(4)); flip = M.determinant() < 0; b = len(s.v); k = len(s.f); s.v += [M @ p for p in o.v]; s.f += [tuple(i + b for i in (reversed(f) if flip else f)) for f in o.f]; s.m += o.m; s.p += [q + len(s.pT) for q in o.p]; s.pT += [M @ q for q in o.pT]
        for i, u in o.uv.items(): s.uv[i + k] = tuple(reversed(u)) if flip else u
        return s
    # ---------- 成形 ----------
    def build(s, name, col, parent=None, loc=(0, 0, 0), angle=35, grad=None, vary=0., tiles=None):
        """grad=(y0, y1, k0, k1)：依高度的亮度漸層（底部積塵、上部受光）。vary：大尺度的筆觸明暗。"""
        me = bpy.data.meshes.new(name); co = np.array([p[:] for p in s.v], np.float64).reshape(-1, 3); rnd = np.round(co, 5); uq, ix = np.unique(rnd, axis=0, return_inverse=True); ix = ix.ravel(); fs, ms, src = [], [], []
        for i, f in enumerate(s.f):
            g = [int(ix[k]) for k in f]; h = [k for j, k in enumerate(g) if k != g[j - 1]]
            if len(set(h)) < 3 or len(set(h)) != len(h): continue
            fs.append(h); ms.append(s.m[i]); src.append((i, [j for j, k in enumerate(g) if k != g[j - 1]]))
        me.from_pydata([conv(p) for p in uq], [], fs); names = sorted({m.split('#')[0] for m in ms}); [me.materials.append(bpy.data.materials[n]) for n in names]; me.polygons.foreach_set('material_index', [names.index(m.split('#')[0]) for m in ms]); nl = len(me.loops); lt = np.array([len(f) for f in fs]); lf = np.repeat(np.arange(len(fs)), lt); lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv); P = uq[lv]
        cm = {m: lin('#' + m.split('#')[1]) for m in set(ms)}; C = np.array([cm[m] for m in ms])[lf]; k = np.ones(nl)
        if grad: k *= grad[2] + (grad[3] - grad[2]) * smooth(grad[0], grad[1], P[:, 1] + loc[1])
        if vary: W = P + np.array(loc); k *= 1 + vary * (np.sin(W[:, 0] * .61 + W[:, 2] * .37 + 1.3) * .5 + np.sin(W[:, 2] * .83 - W[:, 0] * .29 + W[:, 1] * .7) * .5)
        un = np.array([m.split('#')[0] in UNLIT for m in ms])[lf]; k[un] = 1; C = np.clip(C * k[:, None], 0, 1)
        if s.pT:   # 每個零件一點點冷暖與明度差：批次不同、日曬不同；約 4% 是後來換上的新件，亮一點、冷一點
            rj = np.random.default_rng(len(s.pT)); jt = rj.normal(0, 1, (len(s.pT), 2)).clip(-1.8, 1.8); sw = rj.random(len(s.pT)) < .045; jt[sw] = (2.6, -2.2); jt = jt[np.array([s.p[i] for i, _ in src])][lf]; am = np.array([JIT.get(m.split('#')[0], 0) for m in ms])[lf]; C = np.clip(C * (1 + jt[:, :1] * .045 * am[:, None]) * (1 + jt[:, 1:] * am[:, None] * np.array([[.028, 0, -.03]])), 0, 1)
        ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color', np.column_stack([C, np.ones(nl)]).astype(np.float32).ravel()); me.color_attributes.active_color = ca
        no = np.empty(len(fs) * 3, np.float32); me.polygons.foreach_get('normal', no); no = no.reshape(-1, 3)[lf]; no = np.stack([no[:, 0], no[:, 2], -no[:, 1]], -1); ax = np.abs(no).argmax(1); W = P + np.array(loc); T = np.array([(tiles or {}).get(n) or TILE.get(n, 4.) for n in names])[np.array([names.index(m.split('#')[0]) for m in ms])][lf]
        uv = np.where((ax == 1)[:, None], np.stack([W[:, 0], -W[:, 2]], -1), np.where((ax == 0)[:, None], np.stack([W[:, 2], W[:, 1]], -1), W[:, :2])); st = np.concatenate([[0], np.cumsum(lt)[:-1]]); mi = np.array([names.index(m.split('#')[0]) for m in ms])[lf]; loc_ = np.array([ALONG.get(n, 0) for n in names])[mi]
        if (loc_ > 0).any():   # 零件座標：長邊當 U，每件各取一段花紋
            pi = np.array([s.p[i] for i, _ in src])[lf]; q = np.flatnonzero(loc_ > 0); R = np.array([np.array(t.to_3x3().normalized()) for t in s.pT]); L = np.einsum('ni,nij->nj', P[q], R[pi[q]]); NL = np.abs(np.einsum('ni,nij->nj', no[q], R[pi[q]])); k_ = len(s.pT); lo = np.full((k_, 3), 1e9); hi = -lo; np.minimum.at(lo, pi[q], L); np.maximum.at(hi, pi[q], L); D = hi - lo; L = L - lo[pi[q]]; an = NL.argmax(1); u = np.where(an == 0, 2, 0); v = np.where(an == 1, 2, 1); d = D[pi[q]]; r = np.arange(len(q)); sw = (loc_[q] == 1) & (d[r, v] > d[r, u] * 1.05); u, v = np.where(sw, v, u), np.where(sw, u, v); of = np.random.default_rng(7).random((max(k_, 1), 2))[pi[q]] * 3
            if getattr(s, 'grain', None):   # 木地板：木紋順著每塊板的長向，逐塊取不同一段
                ga = np.array([s.grain.get(i, (-1, 0)) for i, _ in src])[lf][q]; k2 = (ga[:, 0] >= 0) & (an == 1); u = np.where(k2, ga[:, 0], u); v = np.where(k2, 2 - ga[:, 0], v); bo = np.random.default_rng(11).random((int(ga[:, 1].max()) + 1, 2)) * 5; of = of + bo[ga[:, 1]] * k2[:, None]
            uv[q] = np.stack([L[r, u], L[r, v]], -1) + of * T[q][:, None]
        uv = uv / T[:, None]
        for j, (i, keep) in enumerate(src):
            if i in s.uv: uv[st[j]:st[j] + lt[j]] = [s.uv[i][q] for q in keep]
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.set_sharp_from_angle(angle=math.radians(angle)); me.validate(clean_customdata=False); return place(name, me, col, parent, loc)
DECALS = {}; TILE = {}; UNLIT = {'Sky', 'Lamp', 'LampWarm'}
ALONG = dict(Wood=1, Metal=1, Paint=2, Cloth=2, Rubber=2, Gloss=2); JIT = dict(Wood=1.5, Paint=1., Metal=1., Cloth=1.2, Conc=.7, Stone=1., Rubber=.6, Gloss=1., Leaf=1.2, LeafD=1.4, Tile=.4)   # ALONG 1：花紋順長邊；2：保持上下方向
def place(name, me, col, parent=None, loc=(0, 0, 0), ry=0, scale=None):
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = conv(loc); o.rotation_euler = (0, 0, math.radians(ry)); o.parent = parent
    if scale: o.scale = (scale[0], scale[2], scale[1])
    if not me: o.empty_display_size = .3
    return o

# ---------- 地面：任意輪廓＋標線、補丁、乾濕分塊，全部同一層，不重疊 ----------
def inpoly(P, poly):
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool); q = np.asarray(poly, float); a = q; b = np.roll(q, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def blob(cx, cz, rx, rz, seed=0, n=18, j=.25):
    """手繪感的不規則塊（積水、補丁）。"""
    r = np.random.default_rng(seed); a = np.linspace(0, math.tau, n + 1)[:-1]; k = 1 + (r.random(n) - .5) * 2 * j; k = (k + np.roll(k, 1)) / 2; return [(cx + math.cos(t) * rx * q, cz + math.sin(t) * rz * q) for t, q in zip(a, k)]
def ground(g, outline, m, marks=(), h=None, step=2., tint=None, holes=(), breaks=(), skirt=0, sm=None, y=0.):
    """outline [(x,z)…]；marks [(輪廓, 材質)…] 後者蓋前者；h(x,z) 高度；breaks 額外折線；tint(x,z) 亮度倍率；skirt 側邊往下的厚度。"""
    vs, ed = [], []
    def loop(p, closed=True): o = len(vs); vs.extend(V((float(a), float(b))) for a, b in p); n = len(p); ed.extend((o + i, o + (i + 1) % n) for i in range(n if closed else n - 1))
    def dense(p): q = []; [q.extend((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)) for a, b in zip(p, p[1:] + p[:1]) for k in [max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))]]; return q
    outline = [tuple(p) for p in outline]; loop(dense(outline)); [loop(p) for p in holes]; [loop([tuple(q) for q in p]) for p, _ in marks]; [loop(p, False) for p in breaks]; O = np.array(outline, float); lo, hi = O.min(0), O.max(0)
    gx, gz = np.meshgrid(np.arange(math.ceil(lo[0] / step) * step, hi[0], step), np.arange(math.ceil(lo[1] / step) * step, hi[1], step)); Q = np.column_stack([gx.ravel(), gz.ravel()]); vs += [V(q) for q in Q[inpoly(Q, O)].tolist()]
    r = delaunay_2d_cdt(vs, ed, [], 0, 1e-4); P = np.array([p[:] for p in r[0]]); T = np.array([f for f in r[2] if len(f) == 3]); ce = P[T].mean(1); ok = inpoly(ce, O); ar = np.abs(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])) if False else np.abs((P[T[:, 1], 0] - P[T[:, 0], 0]) * (P[T[:, 2], 1] - P[T[:, 0], 1]) - (P[T[:, 1], 1] - P[T[:, 0], 1]) * (P[T[:, 2], 0] - P[T[:, 0], 0])); ok &= ar > 1e-6
    for p in holes: ok &= ~inpoly(ce, p)
    mt = np.array([m] * len(T), object); mi = np.zeros(len(T), int); ax = [0]
    for i_, (p, k) in enumerate(marks): w_ = inpoly(ce, p); mt[w_] = k; mi[w_] = i_ + 1; q_ = np.ptp(np.array(p, float), axis=0); ax.append(0 if q_[0] >= q_[1] else 2)
    wd = [(a, np.ptp(np.array(p, float), axis=0).max()) for a, (p, k) in zip(ax[1:], marks) if k[:4] == 'Wood']; ax[0] = 2 if sum(l if a else -l for a, l in wd) > 0 else 0
    Y = np.full(len(P), y) if h is None else np.broadcast_to(np.asarray(h(P[:, 0], P[:, 1]), float), len(P)) + y; W = [V((a, b, c)) for a, b, c in zip(P[:, 0], Y, P[:, 1])]; F = []
    for t, k in zip(T, ok):
        if k: a, b, c = t; F.append((a, b, c) if (P[b, 0] - P[a, 0]) * (P[c, 1] - P[a, 1]) - (P[b, 1] - P[a, 1]) * (P[c, 0] - P[a, 0]) < 0 else (a, c, b))
    g.tint = getattr(g, 'tint', []); b0 = len(g.f); g.add(W, F, list(mt[ok]), False); g.grain = getattr(g, 'grain', {}); wd and g.grain.update({b0 + n_: (ax[b], int(b)) for n_, (b, c) in enumerate(zip(mi[ok], mt[ok])) if c[:4] == 'Wood'}); g.tint.append((b0, len(g.f), tint)) if tint else None
    if skirt:
        E = {}
        for f in F:
            for a, b in zip(f, f[1:] + f[:1]): E[(a, b)] = 1
        dn = V((0, -skirt, 0))
        for a, b in E:
            if (b, a) not in E: g.add([W[b], W[a], W[a] + dn, W[b] + dn], [(0, 1, 2, 3)], sm or m, False)
    return g
def tinted(o, g):
    """套用 ground() 給的 tint：直接改頂點色。"""
    me = o.data; n = len(me.loops); c = np.empty(n * 4, np.float32); ca = me.color_attributes['Col']; ca.data.foreach_get('color', c); c = c.reshape(-1, 4); lv = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', lv); q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3)[lv]
    for a, b, fn in getattr(g, 'tint', []): c[:, :3] *= np.asarray(fn(q[:, 0], -q[:, 1]), np.float32)[:, None]
    ca.data.foreach_set('color', np.clip(c, 0, 1).ravel()); return o
def along(path, L, closed=False):
    """沿折線等分成約 L 長的模組：回傳 [(中點 x, z, 朝向角, 模組長, 序號)]，局部 +x 沿路徑、+z 為路徑右側。"""
    out = []; P = list(path) + ([path[0]] if closed else [])
    for a, b in zip(P, P[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(d / L)); ry = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); out += [(a[0] + (b[0] - a[0]) * (i + .5) / n, a[1] + (b[1] - a[1]) * (i + .5) / n, ry, d / n, len(out) + 0) for i in range(n)]
    return [(x, z, r, l, i) for i, (x, z, r, l, _) in enumerate(out)]
