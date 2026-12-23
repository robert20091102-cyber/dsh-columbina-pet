"""每份委託共用的舞台：集合、根節點、材質定義、地面、外牆、匯出。"""
import json, math, os, sys, zlib
import bpy, numpy as np
from mathutils import Matrix, Vector
from meshkit import *
TEAL, OLD, YEL = '#4a6463', '#D6D2C1', '#C1964B'
FAST, REUSE = os.environ.get('FAST'), None   # FAST=1 低解析試做；REUSE=1 沿用已烘圖集
PX = 1024
UVS = {'M_Plaster': (5, 5), 'M_Concrete': (3, 3), 'M_PaintTeal': (2, 2), 'M_Steel': (1.5, 1.5), 'M_Floor': (4, 4), 'M_Tile': (6, 3)}
DEFS = dict(  # 會烘進圖集的漆面、金屬、橡膠
    P_Teal=('#6e8c88', .46, dict(edge=.75, grime=.5, streak=.4)), P_TealDark=('#587371', .5, dict(edge=.7, grime=.5, streak=.4)), P_Cream=(OLD, .42, dict(edge=.55, grime=.35, streak=.3, primer='#8b9490')), P_Yellow=(YEL, .48, dict(edge=.9, grime=.4, streak=.2)),
    P_Grey=('#a9ada6', .46, dict(edge=.7, grime=.45, streak=.35, primer='#6f7470')), P_Iron=('#5b6062', .5, dict(metal=.75, edge=.5, wear='#a4a9a8', grime=.6, rust=.5)), P_Steel=('#9aa2a2', .34, dict(metal=1., edge=.3, wear='#c9cecd', grime=.35, rust=.1, shine=.1)), P_Bright=('#c6cccb', .2, dict(metal=1., edge=.2, wear='#e4e8e6', grime=.08, streak=.05, shine=.18)),
    P_Concrete=('#8d8f86', .82, dict(edge=.55, wear='#b3b1a4', primer='#a09f93', grime=.65, streak=.55)), P_Black=('#1b2022', .6, dict(edge=.4, wear='#5d6466', grime=.3)), P_Grip=('#59656a', .4, dict(metal=.3, edge=1.3, wear='#cfd4d2', grime=.15, shine=.16)), P_Rubber=('#202425', .82, dict(edge=.35, wear='#4b5152', primer='#2b3031', grime=.35, streak=.1, var=.1)),
    P_Seam=('#2c383b', .8, {}), P_YellowDull=('#a98d58', .6, {}), P_TealLight=('#6d8887', .6, {}), P_Cloth=('#a9a38f', .9, {}), P_Rust=('#8a6a55', .85, {}), P_Clay=('#a5745a', .85, {}), P_Leaf=('#5f7c55', .9, {}), P_LeafLight=('#8a9f68', .9, {}), P_Denim=('#5a6f86', .9, {}), P_Paper=('#dcd6c4', .9, {}), P_RedDull=('#96584c', .7, {}), P_Bamboo=('#a8915f', .8, {}))   # 後半是補片、接縫與生活用品
def procs(extra=None, only=None):
    for k, (c, r, kw) in {**DEFS, **(extra or {})}.items():
        if not only or k in only: proc(k, c, r, **kw)

class Stage:
    def __init__(s, file, id, field=None, groups=()):
        s.id = id; s.here = os.path.dirname(os.path.abspath(file)); s.tex = os.path.join(s.here, 'textures'); os.makedirs(s.tex, exist_ok=True); s.mine = bool(bpy.data.filepath); s.field = field; s.spec = {'id': id, 'field': field, 'files': {}, 'blocks': [], 'pivots': [], 'moves': [], 'dims': []}
        if not s.mine and bpy.app.background: bpy.ops.wm.read_factory_settings(use_empty=True)   # 已開著別人的檔案就不清場景
        s.col = bpy.data.collections.new(id.upper() + '_EXPORT'); bpy.context.scene.collection.children.link(s.col); s.root = place(id + '_root', None, s.col) if field else None; s.g = {}; [s.group(n) for n in groups]; s.uvs = dict(UVS); s.fix = ('Blocks',) if field else (); s.nfix = 3; s.nofix = (); s.fixmats = ('P_Cream', 'P_Grey', 'P_YellowDull', 'P_TealLight')   # fix：要加換裝補片的物件名開頭
        if field: s.W, s.D = field['size']
    def group(s, n, parent=None, loc=(0, 0, 0)): s.g[n] = place(n, None, s.col, s.g[parent] if parent else s.root, loc); return s.g[n]
    def par(s, p): return s.g[p] if isinstance(p, str) else p
    def put(s, g, name, parent=None, loc=(0, 0, 0), angle=38): return g.build(name, s.col, s.par(parent), loc, angle, s.uvs)
    def inst(s, name, me, parent=None, loc=(0, 0, 0), ry=0, scale=None):
        o = place(name, me.data if hasattr(me, 'data') else me, s.col, s.par(parent), loc, ry)
        if scale: o.scale = (scale[0], scale[2], scale[1])
        return o
    def join(s, name, items, parent=None, loc=(0, 0, 0), angle=38): return join(name, items, s.col, s.par(parent), loc, angle)
    def empty(s, name, parent=None, loc=(0, 0, 0), rx=0, ry=0, rz=0):
        o = place(name, None, s.col, s.par(parent), loc); o.empty_display_size = .12; C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); o.rotation_euler = (C @ (rot('Y', ry) @ rot('X', rx) @ rot('Z', rz)).to_3x3() @ C.inverted()).to_euler(); return o
    def atlas(s, name, objs, size=None, spp=None, big=1, **k): [s.mend(o) for o in objs]; atlas(name, objs)
    def mend(s, o):
        """主要量體加幾塊換裝補片；重複使用的網格不加，免得到處一樣。"""
        if s.fix and not o.data.get('painted') and not o.data.get('mended') and o.data.users <= 2 and any(q and q.name.startswith(k) for k in s.fix for q in (o, o.parent)): o.data['mended'] = 1; k = repair(o, s.nfix, zlib.crc32(o.name.encode()) % 9999, skip=s.nofix, mats=s.fixmats); k and print('補片', o.name, k)
    def life(s, sets, seed=1, limit=14, keep=(), **k):
        from life import furnish
        if 'Life' not in s.g: s.group('Life')
        s.field and furnish(s, sets, seed, limit=limit, keep=(s.field['out'], *keep), **k)
    def img(s, name): return os.path.join(s.tex, name)
    def drop(s, *objs): [bpy.data.objects.remove(o) for o in objs]
    def tree(s, o): return [o] + [q for c in o.children for q in s.tree(c)]
    def export(s, file, roots):
        """把指定根節點與其子孫匯成一個 GLB。"""
        L = [o for r in roots for o in s.tree(r)]
        for o in L:
            if o.type == 'MESH' and not o.data.get('painted'): s.mend(o); paint(o)
        from coplanar import separate
        fix = {o.data.name: separate(o.data) for o in L if o.type == 'MESH' and not o.data.get('sep')}; [bpy.data.meshes[k].__setitem__('sep', 1) for k in fix]; print('同平面分層', {k: v for k, v in fix.items() if v}, flush=True)
        if s.field: from coplanar import separate_scene; print('跨物件分層', separate_scene(L), flush=True)
        for o in bpy.data.objects: o.select_set(o in L)
        p = os.path.join(s.here, file); bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='AUTO', export_animations=False, export_cameras=False, export_lights=False, export_vertex_color='MATERIAL', export_tangents=False, export_extras=True); s.spec['files'][file] = [r.name for r in roots]; print('GLB', file, round(os.path.getsize(p) / 1e6, 2), 'MB', flush=True)
    def finish(s):
        for m in list(bpy.data.materials):
            if not m.users and m.name.startswith(('M_', 'P_')): bpy.data.materials.remove(m)
        json.dump(s.spec, open(os.path.join(s.here, 'spec.json'), 'w'), ensure_ascii=False, indent=1); b = os.path.join(s.here, s.id + '.blend'); bpy.ops.wm.save_as_mainfile(filepath=b, compress=True, copy=s.mine); b1 = b + '1'; os.path.exists(b1) and os.remove(b1); print('DONE', s.id, flush=True)

    # ---------- 可拼貼表面 ----------
    def surf(s, name, base, var=.1, tile=2., seed=1, rough=.6, bump=.001, stain=None, metal=0., chip=None, streaks=0., pattern=None, size=None, **k):
        """牆面、鋼板等大面。pattern(x,y,noise) 可回傳 (混色遮罩, 顏色, 高度, 粗糙度增量) 清單。"""
        N = size or PX // 2; px = N / tile; var *= .7; streaks *= .55; n = fbm(N, N, 3, 7, seed); n2 = fbm(N, N, 20, 5, seed + 1); c = np.broadcast_to(rgb(base), (N, N, 3)) * (1 + (n - .5)[..., None] * var * 2 + (n2 - .5)[..., None] * var); r = rough + (n2 - .5) * .22; me = np.full((N, N), metal, np.float32); h = n2 * 0   # 顆粒起伏不進貼圖，只留圖樣的接縫
        if stain: q = step(.55, .8, fbm(N, N, 4, 6, seed + 2, )) * .16; c = mix(c, rgb(stain), q); r = mix(r, .8, q); me = me * (1 - q)
        if streaks: q = step(.58, .85, fbm(N, N, 2, 5, seed + 5, 16)) * streaks; c = mix(c, rgb('#4a4a40'), q)
        if pattern:
            y, x = np.mgrid[0:N, 0:N].astype(np.float32) / px; y = tile - y
            for q, cc, hh, dr in pattern(x, y, n, n2): c = mix(c, rgb(cc), q) if cc else c; h = h + hh; r = r + dr
        if chip: q = step(.86, .88, fbm(N, N, 7, 4, seed + 3)) * .4; c = mix(c, rgb(chip), q); r = mix(r, .55, q); h = h - q * .0004
        f = name[2:].lower(); s.uvs[name] = (tile, tile); s.arr = getattr(s, 'arr', {}); s.arr[name] = (np.clip(c, 0, 1), np.clip(r, .04, 1), h, px, tile)
        return pbr(name, save(c, s.img(f + '_base.jpg'), 'sRGB', h, px), ('mean', 1, float(r.mean()), float(me.mean())), **k)
    def flats(s, **k):
        base = dict(M_Black=('#161b1c', .55, 0), M_Cream=('#dcd8c8', .5, 0), M_Yellow=(YEL, .45, 0), M_SteelBright=('#ccd2d0', .22, 1), M_Wood=('#7a5f43', .7, 0))
        for n, v in {**base, **k}.items(): pbr(n, color=v[0], rough=v[1], metal=v[2], **(v[3] if len(v) > 3 else {}))
    # ---------- 地面 ----------
    def floor(s, tint, rough, xs=(), zs=(), mat=None, patches=(), pad=None, mname='M_Floor', skip=None):
        """tint(x,z)→底色倍率、rough(X,Z,r0)→粗糙度，都用場地座標陣列。mat(x,z) 可替每格換材質；patches：(標籤, cx, cz, 邊長, painter)。整片頂面 y=0。"""
        W, D = s.W, s.D; b, r_, h, px, tile = s.arr[mname]; ti = lambda a, X, Z: a[((Z % tile) * px).astype(int) % len(a), ((X % tile) * px).astype(int) % len(a)]; tint0 = tint; tint = lambda x, z: 1 - (1 - np.asarray(tint0(x, z))) * .45   # 地面明暗起伏減半，角色腳下保持乾淨
        box = [(cx - a / 2, cz - a / 2, cx + a / 2, cz + a / 2) for _, cx, cz, a, _ in patches]; xs = sorted({*map(float, range(W + 1)), *xs, *(q[i] for q in box for i in (0, 2))}); zs = sorted({*map(float, range(D + 1)), *zs, *(q[i] for q in box for i in (1, 3))}); hole = lambda u, v: any(q[0] < u < q[2] and q[1] < D - v < q[3] for q in box) or bool(skip and skip(u, D - v))
        g = G(); mf = (lambda a, c, b_, d: mat((a + b_) / 2, D - (c + d) / 2) or mname) if mat else mname; g.sheet((0, 0, D), (1, 0, 0), (0, 0, -1), xs, [D - z for z in reversed(zs)], hole, mf); o = s.put(g, 'Floor_Main', 'Floor'); me = o.data
        lin_ = lambda x, z: np.clip(np.asarray(tint(np.asarray(x, np.float32), np.asarray(z, np.float32))), 0, 1); slab = lambda p: 1 - .035 * ((np.floor(p[:, 0] / 3 + .01) * 7 + np.floor(p[:, 2] / 3 + .01) * 13) % 5 == 0); vcolor(o, lambda p: np.repeat((lin_(p[:, 0], p[:, 2]) * slab(p))[:, None] ** 2.2, 3, 1)); me['painted'] = 1
        K = 512
        for tag, cx, cz, a, paint in patches:
            gy, gx = np.mgrid[0:K, 0:K].astype(np.float32); X = cx - a / 2 + (gx + .5) / K * a; Z = cz - a / 2 + (gy + .5) / K * a; c = ti(b, X, Z) * lin_(X, Z)[..., None]; r = np.clip(rough(X, Z, ti(r_, X, Z)), .04, 1); hh = ti(h, X, Z); ed = step(0, .06, np.minimum(np.minimum(gx, K - 1 - gx), np.minimum(gy, K - 1 - gy)) / K); m = np.zeros_like(r); c, r, m, dh = paint(X - cx, Z - cz, c, r, m, ed, K / a)
            pbr('M_FloorMark_' + tag, save(c, s.img(f'mark_{tag}_base.jpg'), 'sRGB', hh + dh, K / a), ('mean', 1, float(r.mean()), 0)); g = G(); g.quad([(-a / 2, 0, a / 2), (a / 2, 0, a / 2), (a / 2, 0, -a / 2), (-a / 2, 0, -a / 2)], 'M_FloorMark_' + tag); o = s.put(g, 'Floor_Mark_' + tag, 'Floor', (cx, 0, cz)); d = o.data.uv_layers['UVMap'].data
            for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; d[l.index].uv = (v.x / a + .5, v.y / a + .5)
    # ---------- 外牆（牆面退到界外 f 公尺） ----------
    def wall(s, side, H, mat, op=(), f=.5, th=.4, cuts=(), name=None, back='M_Concrete', parent='Walls', reveal='M_Concrete'):
        """op：[(沿牆座標0, 沿牆座標1, y0, y1)]，座標用場地 x（南北牆）或 z（東西牆）。"""
        W, D = s.W, s.D; org, du, t = {'N': ((-f, 0, -f), (1, 0, 0), lambda q: q + f), 'S': ((W + f, 0, D + f), (-1, 0, 0), lambda q: W + f - q), 'W': ((-f, 0, D + f), (0, 0, -1), lambda q: D + f - q), 'E': ((W + f, 0, -f), (0, 0, 1), lambda q: q + f)}[side]; L = (W if side in 'NS' else D) + 2 * f; O = [(*sorted((t(a), t(b))), c, d) for a, b, c, d in op]; us = sorted({0, L, *(q for o in O for q in o[:2])}); vs = sorted({0, H, *cuts, *(q for o in O for q in o[2:])}); g = G(); g.sheet(org, du, (0, 1, 0), us, vs, lambda u, v: any(o[0] < u < o[1] and o[2] < v < o[3] for o in O), mat, th, back, reveal); return s.put(g, name or 'Wall_' + side, parent)
    def side(s, side, q, y=0, d=0, f=.5):
        """牆面上的定位：回傳 (位置, ry)，局部 +z 朝場內。d 為離牆面往內的距離。"""
        W, D = s.W, s.D; return {'N': ((q, y, -f + d), 0), 'S': ((q, y, D + f - d), 180), 'W': ((-f + d, y, q), 90), 'E': ((W + f - d, y, q), -90)}[side]
    def kerb(s, f=.5, h=.14, mat='M_Concrete', gaps=()):
        """牆腳：填滿界線到牆面的 0.5 m，全在界外。gaps：[(side, a, b)]。"""
        W, D = s.W, s.D; g = G()
        for sd in 'NSWE':
            L = W if sd in 'NS' else D; e = f if sd in 'NS' else 0; cut = sorted((a, b) for q, a, b in gaps if q == sd); a = -e
            for c0, c1 in cut + [(L + e, None)]:
                lo = {'N': ((a, -.3, -f), (c0, h, -.02)), 'S': ((a, -.3, D + .02), (c0, h, D + f)), 'W': ((-f, -.3, a), (-.02, h, c0)), 'E': ((W + .02, -.3, a), (W + f, h, c0))}[sd]; c0 - a > .01 and g.box(*lo, mat, .02)
                if c1 is not None:
                    q = {'N': ((c0, -.3, -f), (c1, 0, 0)), 'S': ((c0, -.3, D), (c1, 0, D + f)), 'W': ((-f, -.3, c0), (0, 0, c1)), 'E': ((W, -.3, c0), (W + f, 0, c1))}[sd]; g.box(*q, mat, 0, 'ew' if sd in 'NS' else 'ns'); a = c1
        return s.put(g, 'Kerb', 'Floor')
def window(w, h, nx, ny, frame, glass, gone=(), mull=None):
    """窗：寬 w、高 h，原點在下緣中央，朝 +z。"""
    g = G(); w /= 2
    for a, b in (((-w, 0, -.2), (w, .12, .03)), ((-w, h - .1, -.2), (w, h, 0)), ((-w, .12, -.2), (-w + .1, h - .1, 0)), ((w - .1, .12, -.2), (w, h - .1, 0))): g.box(a, b, frame, .01)
    X = [-w + .1 + i * (2 * w - .2) / nx for i in range(nx + 1)]; Y = [.12 + j * (h - .22) / ny for j in range(ny + 1)]
    for i in range(1, nx): k = .05 if mull and i % mull == 0 else .018; g.box((X[i] - k, .12, -.13), (X[i] + k, h - .1, -.05 if k > .02 else -.07), frame, .005)
    for j in range(1, ny): g.box((-w + .1, Y[j] - .018, -.125), (w - .1, Y[j] + .018, -.075), frame, .005)
    for i in range(nx):
        for j in range(ny):
            if (i, j) not in gone: g.quad([(X[i], Y[j], -.1), (X[i + 1], Y[j], -.1), (X[i + 1], Y[j + 1], -.1), (X[i], Y[j + 1], -.1)], glass)
    return g
def column(H, frame, foot='M_Concrete', band=None):
    """靠牆 H 型柱：深 0.44，z 由牆面 0 往場內。band=(高度, 材質) 為下段另一種漆。"""
    g = G()
    for y0, y1, m in ([(0, band[0], band[1]), (band[0], H, frame)] if band else [(0, H, frame)]): g.box((-.2, y0, 0), (.2, y1, .035), m, 0, 'tb' if band else ''); g.box((-.2, y0, .405), (.2, y1, .44), m, .008 if not band else 0, 'tb' if band else ''); g.box((-.02, y0, .03), (.02, y1, .41), m, 0, 'tb')
    g.box((-.26, -.01, -.02), (.26, .3, .46), foot, .02); [g.box((-.19, y, .03), (.19, y + .025, .41), frame, .004) for y in np.arange(3.4, H - .5, 3.4)]; return g
def truss(L, h, n, mat, t=.1):
    """平行弦桁架，沿 x，原點在下弦中央底面。"""
    g = G(); X = lambda i: -L / 2 + i * L / n
    for y in (0, h): g.box((X(0), y, -t), (X(n), y + .16, t), mat, .012)
    for i in range(n + 1): g.box((X(i) - .04, .1, -.04), (X(i) + .04, h + .05, .04), mat, 0)
    for i in range(n): a, b = (.08, h + .08) if i % 2 else (h + .08, .08); g.sweep([(X(i), a, 0), (X(i + 1), b, 0)], .042, mat, 6)
    return g
def corrugated(L, H, p, d, mat, back=None):
    """浪板：寬 L、高 H，波紋沿 x，波距 p、深 d，朝 +z；back 另給背面材質。"""
    n = max(1, round(L / p)); p = L / n; prof = []
    for i in range(n): x = -L / 2 + i * p; prof += [(x, 0), (x + p * .3, 0), (x + p * .45, d), (x + p * .85, d)]
    prof.append((L / 2, 0)); g = G(); m = len(prof); vs = [V((x, y, z)) for x, z in prof for y in (0, H)]; g.add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)], mat, False)
    if back: g.add([v - V((0, 0, .004)) for v in vs], [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(m - 1)], back, False)
    return g
