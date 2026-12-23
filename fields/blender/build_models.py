"""python blender/build_models.py [名稱…] ：用 Blender（bpy）產生全部 GLB 與可編輯的 .blend。
場地外觀由 data/fields.json 的矩形長出來，看到的牆就是碰撞的牆。"""
import json, math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Matrix, Vector
from kit import Mesh, reset, export, rot, tr, shade
import characters as ch, bake, kit
ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, 'assets', 'models')
FIELDS = {f['id']: f for f in json.load(open(os.path.join(ROOT, 'data', 'fields.json'), encoding='utf8'))}
LOOKS = json.load(open(os.path.join(ROOT, 'data', 'looks.json'), encoding='utf8'))
LAMPS = []
AMBER, ORANGE, TEAL, INK, STEEL, WHITE = '#ffb52e', '#ff8a1f', '#27c7b8', '#20262f', '#8c98a0', '#eef0ec'

# ---------- 共用零件：管線、欄杆、箱體、門框 ----------
def lamp(kind, at, col, p, **k): LAMPS.append(dict(kind=kind, at=at, col=col.split('@')[0], pow=p, **k))
light_at = lamp
def strip(m, a, b, col, p=1.2, w=.09):
    """燈帶：a→b 的細長發光線，沿線放小光源。"""
    a, b = Vector(a), Vector(b); L = (b - a).length; m.cyl(a, b, w / 2, col + '@e6', n=5, mat='glow', smooth=False); n = max(1, round(L / .9)); q = b - a; out = Vector((q.z, 0, -q.x)).normalized() if abs(q.y) < L * .9 else Vector((0, 0, 1))
    for i in range(n):
        for s in (-1, 1): lamp('point', list(a.lerp(b, (i + .5) / n) + out * s * .16), col, p * .17, r=.1)
def beam(m, x0, x1, z0, z1, y, sun, col, a):
    """天窗光束：沿太陽方向投到地面。"""
    k = y / sun[1]; o = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; m.beam(o, [(x - sun[0] * k, 0, z - sun[2] * k) for x, _, z in o], col, a)
def wallkit(m, size, col, seed, led='#8fd0ff', gaps=(), top=4.6, step=3):
    """牆面設備：百葉、配電箱、直管、線槽。最多凸出 12 公分，不影響通行。"""
    W, D = size; rnd = random.Random(seed)
    for side, L in (('n', W), ('s', W), ('w', D), ('e', D)):
        def put(c, y, w, h, d, cc, off=0, **k):
            q = d / 2 + off
            if side in 'ns': m.box(c, y, q if side == 'n' else D - q, w, h, d, cc, line=False, **k)
            else: m.box(q if side == 'w' else W - q, y, c, d, h, w, cc, line=False, **k)
        free = lambda c: not any(g[0] == side and g[1] - 1.4 < c < g[2] + 1.4 for g in gaps)
        for i in range(int(L / step)):
            c = (i + .5) * step + rnd.uniform(-.3, .3); k = rnd.random()
            if not free(c): continue
            if k < .24:
                put(c, 2.0, 1.3, .9, .05, shade(col, .6) + '@m')
                for j in range(6): put(c, 2.08 + j * .13, 1.16, .07, .1, shade(col, .95) + '@m')
            elif k < .46:
                put(c, 1.1, .8, 1.15, .12, shade(col, 1.1) + '@p'); put(c, 1.22, .66, .9, .02, shade(col, .8) + '@p', off=.12); put(c + .25, 2.02, .05, .05, .03, led + '@e6', off=.12, mat='glow'); put(c + .16, 2.02, .05, .05, .03, '#ff8a4a@e4', off=.12, mat='glow'); put(c, 2.25, .1, top - 2.25, .07, '#8c98a0@m')
            elif k < .7:
                for j in (-.16, 0, .16): put(c + j, 0, .08, top, .08, ('#9aa6aa', '#8d6f52', '#7f8f94')[round(j / .16) + 1] + '@m')
                for y in (.6, 1.9, 3.2): put(c, y, .52, .07, .1, '#5d686d@m')
            elif k < .85: put(c, 1.55, .7, .5, .03, '#dfe3dc@p'); put(c, 1.62, .5, .08, .01, '#4b565c', off=.03); put(c, 1.78, .5, .14, .01, '#4b565c', off=.03)
        for a, b in zip([0] + [q for g in gaps if g[0] == side for q in (g[2],)], [g[1] for g in gaps if g[0] == side] + [L]):
            if b - a > 1: put((a + b) / 2, top, b - a, .12, .12, shade(col, .8) + '@m'); put((a + b) / 2, .0, b - a, .16, .05, shade(col, .55))
def crate(m, r, h, col, seed=0):
    """矮掩體：一排貨箱，填滿資料矩形。"""
    x, z, w, d = r; rnd = random.Random(seed + x * 7 + z); along = w >= d; L = w if along else d; n = max(1, round(L / 1.7)); s = L / n
    for i in range(n):
        c = shade(col, rnd.uniform(.86, 1.1)); hh = h - (.0 if i % 2 else .06)
        cx, cz = (x + s * (i + .5), z + d / 2) if along else (x + w / 2, z + s * (i + .5)); ww, dd = (s - .05, d - .04) if along else (w - .04, s - .05)
        m.box(cx, 0, cz, ww, hh, dd, c + '@p')
        for y in (.12, hh - .2): m.box(cx, y, cz, ww + .04, .08, dd + .04, shade(c, .72), line=False)
        for sx in (-1, 1): m.box(cx + sx * (ww / 2 - .1), 0, cz, .1, hh + .015, dd + .05, shade(c, .8), line=False)
def doorframe(m, x, z, w=4, h=3.4, axis='x', col=STEEL, lamp=ORANGE, dark='#141b22', side=1):
    """門框＋兩側燈柱。side 為門外方向（沿法線）。"""
    R = Matrix.Identity(4) if axis == 'x' else rot('Y', 90); T = m.T.copy(); m.T = T @ tr(x, 0, z) @ R
    m.box(0, 0, .25 * side, w, h, .12, dark, line=False)
    for s in (-1, 1): m.box(s * (w / 2 + .2), 0, .1 * side, .42, h + .2, .6, col)
    m.box(0, h, .1 * side, w + .9, .5, .66, col)
    if lamp:
        for s in (-1, 1): m.box(s * (w / 2 + .2), 1.0, -.24 * side, .07, 1.9, .06, lamp + '@e5', mat='glow')
        m.box(0, h + .2, -.27 * side, w * .8, .07, .06, lamp + '@e6', mat='glow')
        for q in ((-w / 2 - .2, 2, -.7 * side), (w / 2 + .2, 2, -.7 * side), (0, h, -.8 * side)): light_at('point', list(m.T @ Vector(q)), lamp, 11)
    m.T = T
def exit_mark(m, p, col=ORANGE + '@e2.4'):
    """撤離區：四個角標與進場方向的雙箭頭，不用圓圈。"""
    x, z = p
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(x + sx * 1.6, .015, z + sz * 2.05, 1.0, .012, .12, col, mat='glow'); m.box(x + sx * 2.05, .015, z + sz * 1.6, .12, .012, 1.0, col, mat='glow')
    for k in (0, .7):
        for s in (-1, 1): m.box(x + s * .33, .015, z - .3 + k, .9, .012, .16, col, mat='glow', R=rot('Y', s * 38))
def lampost(m, x, z, h, col, y0=0): m.cyl((x, y0, z), (x, y0 + h, z), .07, INK + '@p', n=8); lamp('point', [x, y0 + h - .1, z], col, 90, r=.25); m.box(x, y0 + h, z, .5, .5, .5, col + '@e7', mat='glow'); m.box(x, y0 + h + .5, z, .66, .1, .66, INK)
def hanging(m, x, y, z, col, top, p=26, cone=125):
    lamp('spot', [x, y + .02, z], col, p, cone=cone); m.beam([(x + .34 * math.cos(q * math.tau / 16), y + .1, z + .34 * math.sin(q * math.tau / 16)) for q in range(16)], [(x + 1.7 * math.cos(q * math.tau / 16), y - 3.4, z + 1.7 * math.sin(q * math.tau / 16)) for q in range(16)], col, .1); m.cyl((x, y + .4, z), (x, top, z), .025, INK, n=4, line=False); m.cyl((x, y + .12, z), (x, y + .5, z), .5, INK + '@p', r1=.16, n=16); m.ball(x, y + .12, z, .3, .14, .3, col + '@e8', n=10, m=5, mat='glow')
def shell(m, size, h, base, upper, pil, window, trim, win=(5.5, 8.5), step=6, gaps=(), wp=10):
    """廠房外殼，全部落在邊界外；gaps 為 (邊, 起, 迄) 的開口。"""
    W, D = size; t = .4
    for side, L in (('n', W), ('s', W), ('w', D), ('e', D)):
        n = max(1, round(L / step)); here = [g for g in gaps if g[0] == side]
        cuts = [q for q in (i * L / n for i in range(n + 1)) if not any(g[1] - 1 < q < g[2] + 1 for g in here)]
        cuts = sorted(cuts + [q for g in here for q in g[1:3]])
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            c = (a + b) / 2; s = b - a; gap = next((g for g in here if g[1] <= c <= g[2]), None); lo = gap[3] if gap else 0
            def put(y, ww, hh, dd, col, off=0, mat='toon', line=True, cc=c):
                if side in 'ns': m.box(cc, y, (-t / 2 - off) if side == 'n' else D + t / 2 + off, ww, hh, dd, col, mat=mat, line=line)
                else: m.box((-t / 2 - off) if side == 'w' else W + t / 2 + off, y, cc, dd, hh, ww, col, mat=mat, line=line)
            if lo == 0: put(0, s, 1.15, t, base, line=False); put(1.15, s, .12, t + .1, trim, line=False); put(1.27, s, win[0] - 1.27, t, shade(upper, .97 + .06 * (i % 2)), line=False)
            elif lo < win[0]: put(lo, s, win[0] - lo, t, upper, line=False)
            if lo >= win[1]: put(lo, s, h - lo, t, upper, line=False); continue
            put(win[0], s - .8, win[1] - win[0], .1, window, mat='glow', off=.12); ym = (win[0] + win[1]) / 2; q = .12
            at, to = {'n': ([c, ym, q], [c, ym - 3, 9]), 's': ([c, ym, D - q], [c, ym - 3, D - 9]), 'w': ([q, ym, c], [9, ym - 3, c]), 'e': ([W - q, ym, c], [W - 9, ym - 3, c])}[side]; lamp('area', at, window, wp, to=to, w=s - .8, h=win[1] - win[0])
            for k in (1, 2): put(win[0] + (win[1] - win[0]) * k / 3, s - .8, .07, .16, trim, off=.06, line=False)
            put(win[0] - .1, s, .2, t + .14, trim, line=False); put(win[1], s, h - win[1], t, upper, line=False)
            put(0, .5, h, .5, pil, off=-.08, cc=a if i else a + .25)
def trusses(m, size, y, col, step=8, deck=None, sky=None, look=None, ba=.1):
    W, D = size; n = round(D / step)
    for i in range(n + 1):
        z = min(D - .2, max(.2, i * D / n)); m.box(W / 2, y, z, W, .28, .22, col); m.box(W / 2, y + 1.3, z, W, .2, .2, col, line=False); k = round(W / 4)
        for j in range(k): a = j * W / k; b = (j + 1) * W / k; m.cyl((a, y + .2, z), ((a + b) / 2, y + 1.35, z), .06, col, n=4, line=False); m.cyl(((a + b) / 2, y + 1.35, z), (b, y + .2, z), .06, col, n=4, line=False)
    if deck:
        for i in range(n):
            a, b = i * D / n, (i + 1) * D / n
            m.box(W / 2, y + 1.5, (a + b) / 2 - 1.2, W, .1, (b - a) - 2.4, deck, line=False); k = round(W / 5)
            for j in range(k):
                x0, x1 = j * W / k, (j + 1) * W / k
                if (i * 2 + j) % 3 == 1: m.box((x0 + x1) / 2, y + 1.52, b - 1.2, x1 - x0, .08, 2.4, deck, line=False); continue
                m.box((x0 + x1) / 2, y + 1.62, b - 1.2, x1 - x0, .04, 2.4, sky, mat='glow', line=False)
                for q in (x0, x1, (x0 + x1) / 2): m.box(q, y + 1.5, b - 1.2, .09, .1, 2.4, col, line=False)
                if (i + j) % 2 == 0: beam(m, x0 + .2, x1 - .2, b - 2.3, b - .1, y + 1.45, look['sun'], look['sunCol'], ba)
def floor(m, size, cols, tile, seam, pad=0, y=0):
    W, D = size; nx, nz = round((W + pad * 2) / tile), round((D + pad * 2) / tile); sx, sz = (W + pad * 2) / nx, (D + pad * 2) / nz; rnd = random.Random(5)
    for i in range(nx):
        for j in range(nz):
            x, z = -pad + i * sx, -pad + j * sz; g = .025
            m.quad([(x + g, y, z + g), (x + g, y, z + sz - g), (x + sx - g, y, z + sz - g), (x + sx - g, y, z + g)], shade(rnd.choice(cols), rnd.uniform(.97, 1.03)))
    m.quad([(-pad, y - .01, -pad), (-pad, y - .01, D + pad), (W + pad, y - .01, D + pad), (W + pad, y - .01, -pad)], seam)
def stripes(m, r, col, y=.02, step=1.2):
    """黃黑警戒框：標出會動的地方。"""
    x, z, w, d = r
    for (a, b, L, ax) in ((x, z, w, 0), (x, z + d, w, 0), (x, z, d, 1), (x + w, z, d, 1)):
        n = round(L / step)
        for i in range(n):
            if i % 2: continue
            c = (i + .5) * L / n; m.box(a + (c if ax == 0 else 0), y, b + (c if ax else 0), (L / n if ax == 0 else .16), .012, (.16 if ax == 0 else L / n), col, line=False)

def finish(f, m, sh, occ=()):
    """併成一個受光網格 → 剔除看不到的面 → 烘焙；發光與光束另成 static_fx。"""
    a = Mesh('static'); a.line = 0; fx = Mesh('static_fx'); fx.line = 0
    for q in filter(None, (m, sh)):
        g = q.split()
        for t, u in ((a, q), (fx, g)):
            o = len(t.v); t.v += u.v; t.bv += u.bv; t.f += [tuple(i + o for i in p) for p in u.f]; t.col += u.col; t.mat += u.mat; t.smooth += u.smooth
    hide = [o for o in bpy.data.objects if o not in occ]
    ob = a.build(); fo = fx.build(); W, D = f['size']; L = LOOKS[f['id']]; before = len(ob.data.polygons)
    solid = lambda x, z: any(r[0] <= x <= r[0] + r[2] and r[1] <= z <= r[1] + r[3] for r in f['wall'])
    pts = [(x, z) for x in [.7] + list(range(3, W, 3)) + [W - .7] for z in [.7] + list(range(3, D, 3)) + [D - .7] if not solid(x, z)]
    c = L['cam'][0]; eyes = [(x, y, z) for x, z in pts for y in (.06, 1.65, 2.15)] + [(c[0] + i, c[1], c[2]) for i in (-1.6, 0, 1.6)] * 3
    other, dead = bake.cull(ob, eyes); print(f"{f['id']}: 剔除 {dead}/{before} 面，光源 {len(LAMPS)}", flush=True)
    extra = [other]
    for o in occ: q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); extra.append(q); hide.append(o)
    for o in hide + [fo]: o.hide_render = True
    bake.run(f['id'], ob, extra, L, LAMPS, f['size'], os.path.join(ROOT, 'assets', 'light'), int(os.environ.get('LM', 2048)), int(os.environ.get('SPP', 48)))
    for o in extra: bpy.data.objects.remove(o)
    for o in hide + [fo]: o.hide_render = False

# ---------- 01 泵站 ----------
def pump(f):
    m = Mesh('static'); sh = Mesh('shell'); S = f['size']; m.line = sh.line = .03
    floor(m, S, ['#4d5f66', '#55686f', '#475860'], 4, '#1d272c'); L = LOOKS['pump']; BL = '#9fd4ff'
    shell(sh, S, 12, '#3f5058', '#7f9297', '#4b5c64', '#a9c6ea@e1.5', '#33424b@m', win=(7.2, 10.4), wp=26, gaps=(('s', f['out'][0] - 2.7, f['out'][0] + 2.7, 3.9), ('s', f['p'][0] - 3, f['p'][0] + 3, 4.1)))
    trusses(sh, S, 12, '#3c4a53@p', 8, '#46555c', '#b4cdf0@e2', L, .11); wallkit(sh, S, '#54676f', 3, gaps=(('s', f['out'][0] - 2.7, f['out'][0] + 2.7), ('s', f['p'][0] - 3, f['p'][0] + 3), ('n', 0, S[0])), top=4.7)
    for k, r in enumerate(f['wall']):
        x, z, w, d = r; g = '#3f8a86@p' if k == 0 else '#4a7fa0@p'; cx, cz = x + w / 2, z + d / 2
        m.slab(r, 0, .4, '#39464d'); m.slab(r, .4, 1.5, g, inset=.12); m.slab(r, 1.9, .14, shade(g, .7), inset=.04)
        m.cyl((x + .5, 2.25, cz), (x + w - .5, 2.25, cz), 1.28, shade(g, 1.12), n=18)
        for i in range(4): xx = x + 1.2 + i * (w - 2.4) / 3; m.cyl((xx - .13, 2.25, cz), (xx + .13, 2.25, cz), 1.42, shade(g, .78), n=18)
        for s in (-1, 1): m.box(cx, 2.04, cz + s * 1.75, w - .3, 1.16, 1.2, shade(g, .92)); [m.box(x + 1 + i * 1.2, 2.2, cz + s * 2.36, .7, .7, .06, shade(g, .62), line=False) for i in range(6)]
        for s in (-1, 1): m.cyl((cx + s * 2.6, 3.0, cz), (cx + s * 2.6, 8.6, cz), .42, '#a9b4b6@m', n=12); m.cyl((cx + s * 2.6, 3.5, cz), (cx + s * 2.6, 3.7, cz), .6, '#6d7a80@m', n=12); m.cyl((cx + s * 2.6, 6, cz), (cx + s * 2.6, 6.2, cz), .6, '#6d7a80@m', n=12)
        for s in (-1, 1): strip(m, (x + .15, .46, cz + s * (d / 2 + .02)), (x + w - .15, .46, cz + s * (d / 2 + .02)), BL, 4)
        for s in (-1, 1):
            for i in range(10): m.cyl((x + .5 + i * (w - 1) / 9, 1.9, cz + s * (d / 2 - .12)), (x + .5 + i * (w - 1) / 9, 2.0, cz + s * (d / 2 - .12)), .05, '#c3ccce@m', n=6)
        m.cyl((x + .1, 2.25, cz), (x + .5, 2.25, cz), .7, '#9fabad@m', n=18); m.cyl((x + w - .5, 2.25, cz), (x + w - .1, 2.25, cz), .7, '#9fabad@m', n=18)
        zz = -.2; m.pipe([(cx - 2.6, 8.6, cz), (cx - 2.6, 8.6, 1.2)], .42, '#a9b4b6@m', n=12, flange='#6d7a80@m'); m.pipe([(cx + 2.6, 8.6, cz), (cx + 2.6, 8.6, 1.2)], .42, '#a9b4b6@m', n=12, flange='#6d7a80@m')
        for i in range(3): m.box(x + w * (.25 + .25 * i), .9, z + d - .1, .55, .55, .1, '#dfe6e2'); m.box(x + w * (.25 + .25 * i), .9, z + .1, .55, .55, .1, '#dfe6e2')
    for r in f['low']: crate(m, r, .95, '#8f8264')
    # 北牆：橫貫水管與正對入口的白色水量錶
    for y, c, r in ((8.6, '#a9b4b6@m', .5), (3.5, '#7f9a9c', .34), (2.7, '#94785a', .22)): m.pipe([(-.1, y, -.75), (S[0] + .1, y, -.75)], r, c, n=12, flange=shade(c, .65))
    gx = f['p'][0]
    m.box(gx, 0, -.6, 7.4, 1.4, 1.1, '#3f5058'); m.box(gx, 1.4, -.62, 6.6, 6.0, .7, '#33424b')
    m.cyl((gx, 4.4, -.5), (gx, 4.4, .12), 2.75, '#273139', n=36); m.cyl((gx, 4.4, 0), (gx, 4.4, .16), 2.45, '#e8f0ee', n=36, line=False); lamp('spot', [gx, 8.2, 2.2], '#dff0ff', 34, to=[gx, 4.2, 0], cone=80); m.box(gx, 8.1, 1.2, 2.6, .12, .3, '#e8f4ff@e7', mat='glow'); m.box(gx, 8.22, .5, 2.8, .1, 1.7, INK + '@p'); [strip(m, (gx + q * 3.45, 1.5, .02), (gx + q * 3.45, 7.2, .02), BL, .9) for q in (-1, 1)]
    for i in range(13):
        a = math.radians(225 - i * 22.5); R = 2.15; m.box(gx + math.cos(a) * R, 4.4 + math.sin(a) * R, .19, .1 if i % 3 else .17, .32 if i % 3 else .52, .05, INK, line=False, R=rot('Z', math.degrees(a) - 90) @ tr(0, -.2, 0))
    m.box(gx, 4.4, .24, .16, 1.75, .05, '#d43a3a', line=False, top=(.25, 1), R=rot('Z', 38)); m.cyl((gx, 4.4, .16), (gx, 4.4, .34), .26, INK, n=14, line=False); m.box(gx, 2.75, .2, 1.5, .42, .05, '#cfe3e6', line=False)
    # 高處檢修走道（在頭頂以上，不影響通行）
    for x, s in ((.9, 1), (S[0] - .9, -1)):
        m.box(x, 4.9, S[1] / 2, 1.7, .12, S[1], '#4b5c64'); m.rail((x + s * .8, 5.0, .4), (x + s * .8, 5.0, S[1] - .4), '#c9d2d0@m', step=2.6); strip(m, (x + s * .84, 4.87, 1), (x + s * .84, 4.87, S[1] - 1), BL, 6, .08)
        for i in range(8): m.box(x - s * .1, 4.4, 3 + i * 5.7, 1.5, .5, .12, '#3c4a53', top=(1, 1), line=False)
    ex = f['out']; doorframe(m, ex[0], S[1] + .05, 4.4); exit_mark(m, ex); hanging(sh, ex[0], 5.2, ex[1], ORANGE, 12)
    doorframe(m, f['p'][0], S[1] + .05, 5, 3.6, lamp='#cfe9ee')
    for x, z in ((12, 9), (24, 26), (37, 10), (24, 14), (40, 36), (16, 40)): hanging(sh, x, 7.0, z, '#ffd9a6', 12, 80)
    for x in (15.5, 32.5): m.box(x, -.005, S[1] / 2 - 4, .7, .02, S[1] - 12, '#2a363d', line=False); [m.box(x, .012, 5 + i * 1.6, .72, .02, .12, '#73868c', line=False) for i in range(20)]
    finish(f, m, sh)

# ---------- 02 修配廠 ----------
def rings(m, x, y, z, r, n, col, axis='x', gap=.34):
    for i in range(n):
        o = (i - (n - 1) / 2) * gap; a, b = ((x + o - .1, y, z), (x + o + .1, y, z)) if axis == 'x' else ((x, y, z + o - .1), (x, y, z + o + .1))
        m.cyl(a, b, r, col, n=14); k = .012; a2, b2 = [(p[0] + (k if (j and axis == 'x') else -k if axis == 'x' else 0), p[1], p[2] + (k if (j and axis == 'z') else -k if axis == 'z' else 0)) for j, p in enumerate((a, b))]; m.cyl(a2, b2, r * .55, INK, n=12, line=False)
def works(f):
    m = Mesh('static'); sh = Mesh('shell'); S = f['size']; m.line = sh.line = .03
    floor(m, S, ['#7d766d', '#857d73', '#756e66'], 4, '#3d3833'); L = LOOKS['works']; WM = '#ffd08a'
    shell(sh, S, 9.5, '#5a4a40', '#a98a6b', '#6b5647', '#ffdcb4@e1.7', '#4a3d36@m', win=(5.6, 8.2), wp=20, gaps=(('s', f['p'][0] - 3, f['p'][0] + 3, 4.1), ('s', f['out'][0] - 3.3, f['out'][0] + 3.3, 8.9)))
    trusses(sh, S, 9.5, '#4d4440@p', 7, '#5a4c42', '#dfe9f6@e2.2', L, .13); wallkit(sh, S, '#7a6452', 5, led='#ffd08a', gaps=(('s', f['p'][0] - 3, f['p'][0] + 3), ('s', f['out'][0] - 3.3, f['out'][0] + 3.3)), top=4.4)
    w = f['wall']
    x, z, a, d = w[0]; m.slab(w[0], 0, 3.2, '#77695c'); m.slab(w[0], 0, .5, '#4a3d36', inset=-.03); [m.box(x + a / 2, .9 + i * .75, z + d + .01, a - .5, .5, .06, '#5f8a94', line=False) for i in range(3)]; m.box(x + a / 2, 3.2, z + d / 2, a - .6, 1.1, d - .6, '#5a4a40')
    # 中央壓床
    x, z, a, d = w[1]; cx, cz = x + a / 2, z + d / 2; G = '#3f7480@p'
    m.slab(w[1], 0, .5, '#3a3633'); m.slab(w[1], .5, 2.0, G, inset=.2); m.slab(w[1], 2.5, .7, shade(G, .8), inset=.05)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(cx + sx * 4.6, 3.2, cz + sz * 3.1, 1.3, 3.2, 1.3, shade(G, 1.1)); m.cyl((cx + sx * 2.4, 3.2, cz + sz * 1.7), (cx + sx * 2.4, 6.4, cz + sz * 1.7), .22, '#d5dcda@m', n=10)
    m.box(cx, 6.4, cz, 11, 1.5, 7.8, G); m.box(cx, 4.5, cz, 7.6, .7, 5.2, '#c8cfcc@m'); m.cyl((cx, 5.2, cz), (cx, 6.4, cz), .9, '#d5dcda@m', n=16); m.box(cx, 6.8, cz + 3.92, 5, .7, .08, '#f5e9c9', line=False); m.box(cx, 6.8, cz - 3.92, 5, .7, .08, '#f5e9c9', line=False)
    for i in range(6): m.box(x + 1.2 + i * 1.92, .9, z + d - .17, 1.3, 1.1, .08, shade(G, .62), line=False); m.box(x + 1.2 + i * 1.92, .9, z + .17, 1.3, 1.1, .08, shade(G, .62), line=False)
    for q in (-1, 1): strip(m, (x + .3, .54, cz + q * (d / 2 + .02)), (x + a - .3, .54, cz + q * (d / 2 + .02)), WM, 4); strip(m, (cx - 5.2, 6.36, cz + q * 3.7), (cx + 5.2, 6.36, cz + q * 3.7), WM, 5, .08)
    # 兩翼：軸承架與庫房
    for k, r in enumerate(w[2:]):
        x, z, a, d = r; c = '#8a4f3c@p' if k == 0 else '#4f6a52@p'; m.slab(r, 0, 3.0, shade(c, .62), inset=.5); m.slab(r, 3.0, .2, c)
        for y in (0, 1.0, 2.0): m.slab(r, y, .13, c)
        for sx in range(5):
            for sz in (0, 1): m.box(x + .12 + sx * (a - .24) / 4, 0, z + (.12 if sz == 0 else d - .12), .2, 3.2, .2, shade(c, .8))
        for y in (.55, 1.55, 2.52):
            for i in range(4):
                xx = x + a * (i + .5) / 4
                for zz in (z + .3, z + d - .3):
                    if (i + int(y * 2)) % 3: rings(m, xx, y, zz, .36, 4, '#cdd3d4@m')
                    else: m.box(xx, y - .4, zz, 1.3, .66, .45, '#c79a62')
    for r in f['low']: crate(m, r, .95, '#a87f4e', 3)
    # 捲門：門楣、導軌；門片是可動節點
    gx, gz, gw, gd = f['remove'][0]
    m.box(gx + gw / 2, 3.2, gz + gd / 2, gw + .5, 1.3, gd, '#4a3d36'); stripes(m, (gx - .4, gz + .3, gw + .8, gd - .6), AMBER)
    for sx in (0, 1):
        xx = gx + sx * gw; m.box(xx + (-.3 if sx == 0 else .3), 3.3, gz + gd / 2, .12, .5, gd - 1, AMBER, line=False)
        for i in range(10): m.box(xx + (-.37 if sx == 0 else .37), 3.3, gz + 1 + i * 1.33, .04, .5, .5, INK, line=False)
        g = Mesh('gate%d' % sx); g.line = .02
        for i in range(8): g.box(xx, i * .4, gz + gd / 2, .22, .39, gd, '#c4c9c6@m' if i % 2 else '#b3b9b7@m', line=False)
        g.box(xx, 0, gz + gd / 2, .3, .2, gd, AMBER); g.box(xx, 0, gz + gd / 2, .24, 3.2, gd, '#b3b9b7@m')
        for i in range(3): g.box(xx, 1.1, gz + gd * (i + .5) / 3, .27, .9, 1.4, '#7d8785', line=False)
        g.build(pivot=(xx, 3.2, gz + gd / 2))
    # 電箱的線沿牆走到捲門
    a = f['obj'][0]; m.pipe([(a[0], 5.0, -.1), (gx + 2, 5.0, -.1)], .09, AMBER, n=6); m.pipe([(gx + 2, 5.0, -.1), (gx + 2, 5.0, gz + 1)], .09, AMBER, n=6); m.pipe([(a[0], 5.0, -.1), (a[0], 5, a[1]), (a[0], 1.7, a[1])], .07, AMBER, n=6)
    # 黃色貨梯
    ex = f['out']; Z = S[1]; Y = '#f4c21f@p'
    m.box(ex[0], 0, Z + 1.9, 6.4, .12, 3.6, '#4a3d36'); m.box(ex[0], 0, Z + 3.7, 6.4, 8, .2, shade(Y, .75))
    for sx in (-1, 1):
        for zz in (.15, 3.5): m.box(ex[0] + sx * 3.1, 0, Z + zz, .4, 9, .4, Y)
        for i in range(6): m.box(ex[0] + sx * 3.1, .8 + i * .9, Z + 1.8, .1, .1, 3.2, Y, line=False)
    for y in (4.2, 8.6): m.box(ex[0], y, Z + .15, 6.6, .6, .44, Y); m.box(ex[0], y, Z + 3.5, 6.6, .6, .44, Y)
    for i in range(9): m.box(ex[0] - 2.8 + i * .7, 4.28, Z - .1, .34, .44, .06, INK, line=False, R=rot('Z', 24))
    for sx in (-1, 1): m.box(ex[0] + sx * 2.4, 3.6, Z + .1, .9, .4, .3, ORANGE + '@e5', mat='glow'); m.cyl((ex[0] + sx * 1.2, 4, Z + 1.8), (ex[0] + sx * 1.2, 9.3, Z + 1.8), .05, INK, n=5)
    exit_mark(m, ex); hanging(sh, ex[0], 5.4, ex[1], ORANGE, 9.5)
    doorframe(m, f['p'][0], Z + .05, 5, 3.6, lamp='#fff0cc')
    m.box(S[0] / 2, 7.6, 30.5, S[0], .6, .7, Y); m.box(18, 6.9, 30.5, 1.8, .8, 1.6, '#5a4a40'); m.cyl((18, 4.6, 30.5), (18, 7, 30.5), .04, INK, n=5); m.box(18, 4.2, 30.5, .3, .45, .2, Y)
    for x, z in ((12, 13), (45, 13), (13, 28), (40, 27), (28, 36)): hanging(sh, x, 5.8, z, '#ffd9a0', 9.5, 60)
    finish(f, m, sh)

# ---------- 03 溫室 ----------
def leaf(m, x, y, z, yaw, L, droop, mat):
    M = tr(x, y, z) @ rot('Y', yaw); y = lambda t: .16 * math.sin(t * 2.6) * L - droop * .8 * t * t * L; T = (0, .3, .68, 1); w = (.02, .19, .16, 0)
    rib = [Vector((0, y(t), -L * t)) for t in T]; sd = [[Vector((s * L * q, y(t) + L * q * .45, -L * t)) for t, q in zip(T, w)] for s in (-1, 1)]
    for s in (0, 1):
        for i in range(3): m.quad([M @ p for p in ((rib[i], rib[i + 1], sd[s][i + 1], sd[s][i]) if i < 2 else (rib[2], rib[3], sd[s][2]))], '#ffffff', mat=mat)
def farm(f):
    m = Mesh('static'); S = f['size']; W, D = S; m.line = .028; rnd = random.Random(11); F = '#dfe7e1@p'; L = LOOKS['farm']; PK = '#e39cff'; out = Mesh('outer'); out.line = 0
    floor(m, S, ['#a59880', '#aba086', '#9c8f78'], 3, '#74694f', pad=0); gd = Mesh('glass')
    n = 9
    for x in (-.15, W + .15):
        m.box(x, 0, D / 2, .3, .8, D, '#8a9a8f')
        for i in range(n + 1): m.box(x, .8, i * D / n, .16, 4.4, .16, F)
        for y in (2.9, 5.1): m.box(x, y, D / 2, .14, .12, D, F, line=False)
        gd.quad([(x, .8, 0), (x, .8, D), (x, 5.1, D), (x, 5.1, 0)], '#cfeee6', mat='glass')
    for z in (-.15, D + .15):
        m.box(W / 2, 0, z, W, .8, .3, '#8a9a8f')
        for i in range(9): m.box(i * W / 8, .8, z, .16, 4.4, .16, F)
        for y in (2.9, 5.1): m.box(W / 2, y, z, W, .12, .14, F, line=False)
        gd.quad([(0, .8, z), (W, .8, z), (W, 5.1, z), (0, 5.1, z)], '#cfeee6', mat='glass')
    # 兩座連棟拱頂
    for i in range(n + 1):
        z = i * D / n
        for c in (W * .25, W * .75):
            R = W * .25; pts = [(c - R * math.cos(t * math.pi / 8), 5.2 + 3.1 * math.sin(t * math.pi / 8), z) for t in range(9)]
            for a, b in zip(pts, pts[1:]): m.cyl(a, b, .08, F, n=5, line=False)
            if i < n:
                for a, b in zip(pts, pts[1:]): gd.quad([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z + D / n), (a[0], a[1], z + D / n)], '#d9f3ea', mat='glass')
    for x in (W * .5, W * .25, W * .75): m.box(x, 5.1 if x == W * .5 else 8.2, D / 2, .16, .16, D, F, line=False)
    for x in (W * .5,):
        for z in (0, D): m.box(x, 0, z, .3, 5.2, .3, F)
    # 高苗架：背板擋視線，葉子只是裝飾
    lv = Mesh('leaves'); pot = '#b9694a'
    for k, r in enumerate(f['wall']):
        x, z, w, d = r; c = '#6f8a86'
        m.slab(r, 0, .16, '#51615e'); m.box(x + w / 2, .16, z + d / 2, w - 1.5, 2.94, d - .3, '#59706a')
        for y in (.75, 1.55, 2.35): m.slab(r, y, .1, c)
        m.slab(r, 3.08, .12, c)
        nn = round(d / 3)
        for i in range(nn + 1):
            for sx in (.1, w - .1): m.box(x + sx, 0, z + .1 + i * (d - .2) / nn, .16, 3.2, .16, shade(c, .75))
        for y in (1.5, 2.3, 3.03):
            for sx in (.06, w - .06): strip(m, (x + sx, y - .02, z + .4), (x + sx, y - .02, z + d - .4), PK, 2.4, .06)
        for y in (.16, .85, 1.65, 2.45):
            for sx in (.38, w - .38):
                m.box(x + sx, y, z + d / 2, .5, .24, d - .3, pot, line=False)
                for i in range(int(d / .46)):
                    zz = z + .35 + i * .46 + rnd.uniform(-.1, .1); mat = rnd.choice(('leafA', 'leafB')); b = 90 if sx < 1 else -90
                    for q in range(3): leaf(lv, x + sx, y + .3 + rnd.uniform(0, .12), zz, b + rnd.uniform(-70, 70), rnd.uniform(.32, .62), rnd.uniform(.1, .9), mat)
    for r in f['low']:
        x, z, w, d = r; m.slab(r, 0, .8, '#8a6a4c'); m.slab(r, .8, .15, '#a58462', inset=-.0); m.slab(r, .9, .052, '#4b3a2c', inset=.14, line=False)
        for i in range(int(w * 9)): leaf(lv, x + rnd.uniform(.3, w - .3), .95, z + rnd.uniform(.3, d - .3), rnd.uniform(0, 360), rnd.uniform(.3, .55), .05, rnd.choice(('leafA', 'leafB')))
    # 紅、藍水管：抬頭可循
    A, B, C = f['obj']; y = 4.1
    for name, col, q, off in (('pipeRed', '#d8483d@p', A, -.35), ('pipeBlue', '#3f79d6@p', B, .35)):
        p = Mesh(name); p.line = .025
        p.pipe([(q[0], .9, q[1] - .3), (q[0], y, q[1] - .3)], .13, col, n=9); zc = 24.2 + off * .6
        p.pipe([(q[0], y, q[1] - .3), (q[0], y, zc), (C[0] + off, y, zc), (C[0] + off, y, C[1] - .3), (C[0] + off, 1.1, C[1] - .3)], .16, col, n=9, flange=WHITE); p.build()
    for x in (6, 23, 40):
        m.pipe([(x, 4.9, 1), (x, 4.9, D - 1)], .06, '#b8c6c0@m', n=5)
        for i in range(12): m.cyl((x, 4.72, 3 + i * 4.3), (x, 4.9, 3 + i * 4.3), .12, '#8fa39a', r1=.05, n=6, line=False)
    lv_ob = lv.build(); gd.name = 'glass'
    ex = f['out']; doorframe(m, ex[0], D + .05, 4.4, 3.4); exit_mark(m, ex); hanging(m, ex[0], 4.6, ex[1], ORANGE, 7.5); doorframe(m, f['p'][0], D + .05, 5, 3.4, lamp='#eaffd9')
    out.quad([(-40, -.05, -40), (-40, -.05, D + 40), (W + 40, -.05, D + 40), (W + 40, -.05, -40)], '#8fae74')
    for i in range(26):
        a = i / 26 * math.tau; q = rnd.uniform(34, 40); out.ball(W / 2 + math.cos(a) * (q + 8), 1, D / 2 + math.sin(a) * (q + 12), 6, rnd.uniform(5, 9), 6, rnd.choice(('#6f9a62', '#7ba86c', '#628c58')), n=8, m=5)
    for i in range(n):
        for c in (W * .25, W * .75):
            if (i + (c > W / 2)) % 2 == 0: z = i * D / n; beam(gd, c - 6, c + 6, z + .4, z + D / n - .4, 7.6, L['sun'], L['sunCol'], .075)
    gd.build(); out.build(); finish(f, m, None, [lv_ob])
    t = Mesh('truck'); t.line = .03; x, z = ex[0], D + 6
    t.box(x + 1.2, .7, z, 5.2, 2.6, 2.6, '#f4f4ef'); t.box(x - 2.6, .6, z, 2.0, 2.0, 2.4, '#4c9a78'); t.box(x - 3.2, 1.6, z, .9, .8, 2.2, '#20363a'); t.box(x + 1.2, 1.6, z - 1.32, 3.2, .8, .04, '#4c9a78', line=False)
    for sx in (-2.6, 0, 2.8):
        for sz in (-1.1, 1.1): t.cyl((x + sx, .55, z + sz - .18), (x + sx, .55, z + sz + .18), .55, INK, n=14)
    t.build()

# ---------- 04 廢料場 ----------
def scrap(f):
    m = Mesh('static'); S = f['size']; W, D = S; m.line = .032; rnd = random.Random(4); P = ['#a4553c', '#6d7f86', '#b08a4e', '#5e7a62', '#8b8f8c', '#7b4a3d']; P = [c + rnd.choice(('@p', '@m', '')) for c in P * 2]; L = LOOKS['scrap']; out = Mesh('outer'); out.line = 0
    floor(m, S, ['#8f8270', '#978a76', '#877a69'], 5, '#6d6252', pad=0)
    out.quad([(-60, -.05, -60), (-60, -.05, D + 60), (W + 60, -.05, D + 60), (W + 60, -.05, -60)], '#7d705f')
    def heap(x, z, r, h, n):
        for i in range(n):
            a = rnd.uniform(0, math.tau); q = r * rnd.random() ** .7; yy = max(0, h * (1 - q / r) - .6); s = rnd.uniform(.8, 2)
            out.box(x + math.cos(a) * q, yy, z + math.sin(a) * q, s * 1.5, s * .6, s, rnd.choice(P), R=rot('Y', rnd.uniform(0, 180)) @ rot('X', rnd.uniform(-25, 25)))
    for (a, b, ax) in ((-.2, 0, 'w'), (W + .2, 0, 'e'), (0, -.2, 'n'), (0, D + .2, 's')):
        L = D if ax in 'we' else W; n = round(L / 3.1)
        for i in range(n):
            c = (i + .5) * L / n; col = shade(rnd.choice(['#8a8f8c', '#7f8a8c', '#94806a']), rnd.uniform(.9, 1.06))
            if ax == 's' and abs(c - f['out'][0]) < 2.6: continue
            m.box(*((a, 0, c) if ax in 'we' else (c, 0, b)), *((.18, 3, L / n - .05) if ax in 'we' else (L / n - .05, 3, .18)), col)
    for i in range(16): heap(-6 - rnd.random() * 6, 4 + i * 3.2, 5, rnd.uniform(3.5, 7), 9) if i % 2 else heap(W + 7 + rnd.random() * 5, 4 + i * 3.2, 5, rnd.uniform(3.5, 7), 9)
    for i in range(5): heap(6 + i * 12, D + 9, 6, 5, 9)
    # 三座牆：壓扁車體堆與鋼料籠，下半部填滿碰撞矩形
    for k, r in enumerate(f['wall']):
        x, z, w, d = r; nx, nz = round(w / 4), round(d / 2); m.slab(r, 0, .25, '#4c443b')
        for lv in range(3):
            for i in range(nx):
                for j in range(nz):
                    c = shade(rnd.choice(P), rnd.uniform(.85, 1.1)); cx, cz = x + (i + .5) * w / nx, z + (j + .5) * d / nz; ww, dd = w / nx - .06, d / nz - .06; y = .25 + lv * .98
                    m.box(cx, y, cz, ww, .56, dd, c); m.box(cx, y + .56, cz, ww * .97, .4, dd * .96, shade(c, .6), top=(.95, .95), line=False)
                    m.box(cx - ww * .3, y + .1, cz, .5, .2, dd + .03, '#e8e2d0', line=False)
        for i in range(nx - 1): m.box(x + w * (i + 1) / nx + rnd.uniform(-.6, .6), 3.2, z + d / 2, 3, rnd.uniform(.5, 1), d * .5, rnd.choice(P), R=rot('Y', rnd.uniform(-20, 20)))
    for r in f['low']: crate(m, r, .95, '#7f8b72', 9)
    # 門式吊車：柱腳都在場外或廢料牆內
    rx, rz, rw, rd = f['remove'][0]; ax, az, aw, ad = f['add'][0]; cx = rx + rw / 2; Y = '#e6b033@p'; H = 10.4
    for s in (-1, 1): m.box(cx + s * 5.9, H, D / 2 - 1, .5, 1.1, D + 11, Y); m.box(cx + s * 5.9, H + 1.1, D / 2 - 1, .16, .14, D + 11, INK, line=False)
    for z in (-5.9, 24, D + 3):
        for s in (-1, 1): m.box(cx + s * 5.9, 0 if z != 24 else 3, z, .8, H if z != 24 else H - 3, .8, Y, top=(.8, .8))
        m.box(cx, H + 1.2, z, 12.4, .5, .5, Y)
    stripes(m, (ax - .3, az - .3, aw + .6, ad + .6), AMBER)
    t = Mesh('trolley'); t.line = .03; tz = rz + rd / 2; t.box(cx, H + .1, tz, 11.2, .8, 3, '#5f6a70@m'); t.box(cx + 3.4, H - 1.8, tz, 1.6, 2, 1.7, '#dfe6e2'); t.box(cx + 3.4, H - 1.1, tz - .87, 1.3, .9, .06, '#22343c', line=False); t.build(pivot=(cx, H, tz))
    c = Mesh('cables');
    for sx in (-1, 1):
        for sz in (-1, 1): c.cyl((cx + sx * 1.6, 0, tz + sz * 1.2), (cx + sx * 1.6, 1, tz + sz * 1.2), .05, INK, n=5, line=False)
    c.build(pivot=(cx, 0, tz))
    s = Mesh('spreader'); s.line = .03; s.box(cx, 3.2, tz, 6, .35, 7, AMBER); s.build(pivot=(cx, 0, tz))
    for i, col in enumerate(('#c25a3f@p', '#3f7fa0@p', '#b5523a@p', '#6c8f5a@p')):
        q = Mesh('box%d' % i); q.line = .03; zz = 0; L, dd = 10 - .06, 2.9
        q.box(0, 0, zz, L, 3.2, dd, col)
        for k in range(14):
            for sd in (-1, 1): q.box(-L / 2 + .55 + k * L / 14.6, .3, sd * (dd / 2 + .02), .34, 2.6, .05, shade(col, .82), line=False)
        for sx in (-1, 1):
            q.box(sx * (L / 2 + .015), .2, 0, .05, 2.8, dd - .3, shade(col, .78), line=False)
            for zz2 in (-.5, .5): q.box(sx * (L / 2 + .05), .3, zz2, .06, 2.6, .08, '#d8d4c8', line=False)
            for sz in (-1, 1): q.box(sx * (L / 2 - .12), 0, sz * (dd / 2 - .1), .28, 3.21, .24, shade(col, .65), line=False)
        q.build(pivot=(0, 0, 0))
    # 北側外牆後的分揀線：重訪時轉動
    m.box(W / 2, 2.2, -3.4, W, .35, 2.4, '#4f585c@m'); m.rail((0, 2.6, -2.2), (W, 2.6, -2.2), AMBER, h=.7, step=4)
    for i in range(11): m.box(3 + i * 5.6, 0, -3.4, .4, 2.2, 1.8, '#5f6a70@m')
    b = Mesh('belt'); b.line = .025
    for i in range(16): b.box(2 + i * 4, 2.56, -3.4 + rnd.uniform(-.4, .4), rnd.uniform(.8, 1.7), rnd.uniform(.6, 1.2), rnd.uniform(.8, 1.3), rnd.choice(P), R=rot('Y', rnd.uniform(-30, 30)))
    b.build()
    # 遠處地標：煙囪與磁吊
    rs = random.Random(8)
    for i in range(46):
        a = i / 46 * math.tau; q = rs.uniform(88, 128); h = rs.uniform(9, 34) * (.7 + .6 * (math.sin(a) < 0)); bw = rs.uniform(7, 13); bx, bz = W / 2 + math.cos(a) * q, D / 2 + math.sin(a) * q; out.box(bx, 0, bz, bw, h, bw, '#3f4457')
        for k in range(rs.randrange(2, 7)):
            e = bw / 2 + .06; o = rs.uniform(-.38, .38) * bw; y = rs.uniform(.25, .9) * h; nz = 1 if bz < D / 2 else -1; nx = 1 if bx < W / 2 else -1
            out.box(bx + o, y, bz + nz * e, 1.3, .8, .1, '#ffc98a@e3', mat='glow'); out.box(bx + nx * e, y * .8, bz + o, .1, .8, 1.3, '#ffc98a@e2', mat='glow')
    m_, m = m, out
    for x, z, h in ((14, -26, 26), (20, -30, 20)): m.cyl((x, 0, z), (x, h, z), 2, '#a7796a', r1=1.3, n=14); m.ball(x, h + .3, z, .3, .3, .3, '#ff5a3c@e8', n=8, m=5, mat='glow'); m.cyl((x, h - 4, z), (x, h - 2.4, z), 1.62, WHITE, r1=1.5, n=14)
    m.box(58, 0, -14, 3, 15, 3, '#5f6a70@m', top=(.7, .7)); m.box(50, 14.6, -14, 22, 1.2, 1.4, Y); m.cyl((41, 10, -14), (41, 14.6, -14), .08, INK, n=5); m.cyl((41, 9.2, -14), (41, 10, -14), 1.8, '#4f585c@m', r1=1.4, n=14)
    m = m_; [(lampost(m, x, z, 6.5, '#ffd2a0'), strip(m, (x - .8, 6.45, z), (x + .8, 6.45, z), '#ffd2a0', 3, .08)) for x, z in ((-1.0, 10), (-1.0, 30), (W + 1, 12), (W + 1, 34))]
    for r in f['wall']: hanging(m, r[0] + r[2] / 2, 4.6, r[1] + r[3] / 2, '#ffd2a0', 7, 90, 160)
    ex = f['out']; doorframe(m, ex[0], D + .1, 4.4, 3.6); exit_mark(m, ex); lampost(m, ex[0] - 3.4, D + .9, 5, ORANGE); lampost(m, ex[0] + 3.4, D + .9, 5, ORANGE)
    b2 = f['obj'][1]; m.box(b2[0], .015, b2[1], 3, .012, 3, '#6d6252', line=False)
    out.build(); finish(f, m, None)

# ---------- 機關（六種，共用三盞閥燈） ----------
def lamps3(name, pts, r=.055):
    for i, p in enumerate(pts):
        q = Mesh(f'{name}_lamp{i}'); q.ball(*p, r, r, r, '#ffffff', n=8, m=6, mat='lamp'); q.build(pivot=p)
def props(_):
    B = '#3c464d'
    m = Mesh('worker_body'); m.line = .014                                     # 手鎖：琥珀色鎖匣在直管上（工人側在 +z）
    m.cyl((0, 0, 0), (0, 2.3, 0), .09, '#a9b4b6@m', n=10); m.cyl((0, 0, 0), (0, .12, 0), .24, B, n=10); m.box(0, .78, 0, .34, .36, .3, AMBER); m.box(0, .86, .16, .16, .2, .04, INK, line=False); m.cyl((0, 1.9, 0), (0, 2.0, 0), .17, B, n=10); m.box(0, 1.2, -.02, .46, .2, .2, B); m.build()
    lamps3('worker', [(-.14, 1.3, .1), (0, 1.3, .1), (.14, 1.3, .1)])
    m = Mesh('power_body'); m.line = .016
    m.box(0, 0, 0, .3, .9, .2, B); m.box(0, .8, 0, .62, 1.0, .34, AMBER); m.box(0, .88, .18, .5, .62, .03, shade(AMBER, .82), line=False); m.box(0, 1.8, 0, .7, .06, .42, B); m.box(.0, 1.0, .2, .1, .3, .02, INK, line=False, R=rot('Z', -28)); m.box(.03, 1.16, .2, .1, .26, .02, INK, line=False, R=rot('Z', -28)); m.build()
    q = Mesh('power_spin'); q.line = .012; q.box(.38, 1.12, .02, .07, .4, .07, '#d43a3a'); q.ball(.38, 1.55, .02, .06, .06, .06, '#d43a3a', n=8, m=6); q.build(pivot=(.38, 1.12, .02)); lamps3('power', [(-.16, 1.66, .2), (0, 1.66, .2), (.16, 1.66, .2)])
    m = Mesh('pickup_body'); m.line = .014
    m.box(0, 0, 0, .56, .84, .5, B, top=(.8, .8)); m.box(0, .84, 0, .62, .07, .54, AMBER); m.box(0, .6, .25, .3, .14, .03, WHITE, line=False); m.build()
    q = Mesh('pickup_spin'); q.line = .012; q.cyl((0, .95, 0), (0, 1.03, 0), .2, '#cdd3d4@m', n=16); q.cyl((0, 1.03, 0), (0, 1.12, 0), .1, '#5f8a94', n=12); q.cyl((0, 1.12, 0), (0, 1.3, 0), .035, WHITE, n=8); q.box(.0, 1.27, 0, .3, .05, .05, AMBER); q.build(pivot=(0, .95, 0)); lamps3('pickup', [(-.16, .72, .26), (0, .72, .26), (.16, .72, .26)])
    for name, r in (('valve', .26), ('master', .36)):
        m = Mesh(name + '_body'); m.line = .015
        m.cyl((0, 0, 0), (0, 1.0, 0), .13, '#b8c6c0@m', n=10); m.cyl((0, 0, 0), (0, .1, 0), .28, B, n=10); m.box(0, .92, 0, .34, .3, .3, B); m.cyl((0, 1.07, .1), (0, 1.07, .3), .045, INK, n=6); m.box(0, 1.22, 0, .56, .2, .14, B)
        if name == 'master': m.cyl((-.35, 1.07, -.3), (.35, 1.07, -.3), .14, '#b8c6c0@m', n=10); m.box(0, 1.42, 0, .7, .08, .2, AMBER)
        m.build(); q = Mesh(name + '_spin'); q.line = .012
        for i in range(12): a, b = (math.tau * (i + k) / 12 for k in (0, 1)); q.cyl((r * math.cos(a), 1.07 + r * math.sin(a), .32), (r * math.cos(b), 1.07 + r * math.sin(b), .32), .032, AMBER, n=6)
        for i in range(3): a = math.pi * i / 3; q.cyl((-r * math.cos(a), 1.07 - r * math.sin(a), .32), (r * math.cos(a), 1.07 + r * math.sin(a), .32), .022, AMBER, n=5)
        q.build(pivot=(0, 1.07, .32)); lamps3(name, [(-.17, 1.33, .09), (0, 1.33, .09), (.17, 1.33, .09)])
    m = Mesh('crane_body'); m.line = .016
    m.box(0, 0, 0, .5, .95, .4, B, top=(.9, .8)); m.box(0, .95, .02, .8, .1, .5, AMBER, R=rot('X', 16)); m.box(.24, 1.03, .1, .12, .06, .12, '#d43a3a', line=False); m.box(0, .95, -.2, .7, .6, .05, B); m.box(0, 1.05, -.165, .56, .3, .02, '#9fd4d8', line=False); m.build()
    q = Mesh('crane_spin'); q.line = .01; q.cyl((-.16, 1.02, .05), (-.16, 1.28, .05), .022, INK, n=6); q.ball(-.16, 1.3, .05, .045, .045, .045, '#d43a3a', n=8, m=6); q.build(pivot=(-.16, 1.02, .05)); lamps3('crane', [(-.18, 1.46, -.15), (0, 1.46, -.15), (.18, 1.46, -.15)])
    m = Mesh('mark_body'); m.line = .015; m.cyl((0, 0, 0), (0, 2.5, 0), .06, STEEL, n=8); m.box(0, 0, 0, .5, .14, .5, B); m.box(0, .9, .02, .4, .34, .16, AMBER); m.build()
    q = Mesh('mark_spin'); q.line = .012; q.box(.46, 1.85, 0, .84, .56, .03, AMBER); q.box(.46, 2.0, .02, .3, .08, .01, INK, line=False, R=rot('Z', 45)); q.box(.46, 1.98, .02, .3, .08, .01, INK, line=False, R=rot('Z', -45)); q.build(pivot=(0, 1.85, 0)); lamps3('mark', [(-.13, 1.12, .12), (0, 1.12, .12), (.13, 1.12, .12)])

# ---------- 第一人稱機體手臂（相機座標，面朝 -z） ----------
def arms(_):
    for s, n in ((-1, 'L'), (1, 'R')):
        m = Mesh('frame' + n); m.line = .004; W, D = '#e9eeea', '#39464d'; x = s * .3
        m.cyl((x * 1.12, -.36, .1), (x, -.27, -.2), .055, D, n=10); m.ball(x, -.27, -.2, .062, .062, .062, D, n=10, m=7)
        m.box(x, -.31, -.36, .105, .095, .28, W, top=(.8, .92), R=rot('X', 6)); m.box(x + s * .05, -.29, -.36, .018, .05, .2, TEAL, line=False); m.cyl((x, -.255, -.5), (x, -.25, -.55), .036, D, n=10); m.box(x, -.285, -.61, .085, .06, .1, D)
        for i in (-1, 0, 1): m.box(x + i * .028, -.268, -.685, .021, .03, .07, W, R=rot('X', -10)); m.box(x + i * .028, -.28, -.735, .018, .024, .05, D, R=rot('X', -32))
        m.box(x - s * .058, -.27, -.63, .024, .03, .08, W, R=rot('Y', s * 34)); m.build(pivot=(x * 1.12, -.36, .1))
        m = Mesh('heavy' + n); m.line = .005; Y, D = '#6f8078', '#2c3338'; x = s * .4
        m.box(x * 1.08, -.5, .0, .2, .17, .34, Y, R=rot('X', 10)); m.cyl((x - s * .02, -.3, .12), (x - s * .02, -.27, -.32), .026, '#d5dcda@m', n=8); m.cyl((x - s * .02, -.3, .12), (x - s * .02, -.285, -.08), .042, D, n=8)
        m.box(x, -.46, -.4, .19, .17, .34, Y, top=(.85, 1), R=rot('X', 5)); m.box(x, -.3, -.4, .12, .03, .22, WHITE); m.box(x, -.292, -.4, .07, .03, .12, TEAL, line=False); m.cyl((x, -.35, -.57), (x, -.35, -.64), .08, D, n=12)
        for i in (-1, 1): m.box(x + i * .062, -.4, -.73, .042, .1, .22, D, top=(1, .85)); m.box(x + i * .055, -.385, -.86, .03, .07, .1, '#d5dcda@m', R=rot('Y', i * 16))
        m.build(pivot=(x * 1.08, -.4, .15))
    m = Mesh('heavyCab'); m.line = .004
    for s in (-1, 1): m.box(s * .86, -.75, -.62, .07, 1.5, .07, '#39464d', R=rot('Z', s * 9))
    m.build()

def make(name, fn, anims=False):
    kit.GLOW = .2 if name.startswith('char_') else 1.0; reset(); LAMPS.clear(); r = fn(FIELDS.get(name))
    os.makedirs(os.path.join(HERE, 'blend'), exist_ok=True)
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
    export(os.path.join(OUT, name + '.glb'), anims); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'blend', name + '.blend'), compress=True)
    print(f'{name}: {tris} 三角面, {os.path.getsize(os.path.join(OUT, name + ".glb")) // 1024} KB', flush=True)
def anim_rig(_):
    r = ch.rig(); m = Mesh('dummy'); m.bone = 'root'; m.box(0, 0, 0, .01, .01, .01, INK, line=False); m.build(rig=r); ch.animate(r)
JOBS = dict(pump=pump, works=works, farm=farm, scrap=scrap, props=props, arms=arms, anims=anim_rig, **{'char_' + n: (lambda _, n=n: ch.character(n)) for n in ch.CHARS})
if __name__ == '__main__':
    for n in sys.argv[1:] or JOBS: make(n, JOBS[n], n == 'anims')
