"""13 連戰銜接（甲線：08 驗車場 → 04 貨運月台 → 09 守橋要塞）。直接借用三場的牆面、門框與材質，讓接道兩端各像隔壁場地。"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); B_ = os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(B_, 'lib')]
from parts import *
def mod(n, f): s = importlib.util.spec_from_file_location(n, os.path.join(B_, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
W8, T4, K9 = mod('wkit', '08-weigh/wkit.py'), mod('tkit', '04-platform/tkit.py'), mod('kkit', '09-keep/kkit.py')
SKY = {1: dict(a=('#93a9b3', '#d9d3c6', '#e6dfd0'), seed=83, cover=.8, low='#b3aca0'), 2: dict(a=('#5a6c9e', '#e9bd9a', '#efcfb4'), seed=104, cover=.44, low='#b39a92')}
def setup(T, k=1):
    n = lambda t, w=230, c='#e4ddcc': (w, 60, d_text(t, c, bold=2, pad=.08)); L = lambda t: (200, 80, d_text(t, '#3a3631', '#e2d9c4', .08, 2, .08))
    I = BASE + [('weigh', *n('過磅室')), ('up', *n('北上 貨運月台', 280)), ('dock', *n('貨運通廊')), ('head', 280, 74, d_text('守橋橋頭', '#e4ddcc', pad=.06)), ('back', *n('驗車場')), ('esc', 300, 100, d_text('押運 07', '#d8cdb8', bold=2, pad=.06, wr=.1)), ('direct', *L('直行 重車')), ('detour', *L('改道 右轉')), ('stop2', *L('暫停通行')), ('zero', *L('空載歸零')), ('list', 200, 170, d_text('過磅 三輛\n空車 一輛\n第五輛 未到\n燈先別關', '#e6ddca', '#4a463f', .08, 0, .05)), ('shift', 200, 150, d_text('通廊 清潔\n單日 老高\n雙日 小許', '#e6d8b8', '#3c3530', .1, 1, .05)), ('pier', 110, 110, d_text('三', '#4a3a26', '#b3925f', .12, 2, .1)), ('note', 130, 150, d_text('借推車\n要還\n鐘班 留', '#454039', '#d6ccb4', .1, 0, .06))]
    s = SKY[k]; library(T, ['Paint', 'Deck', 'DeckWet', 'Metal', 'Cloth', 'Rubber', 'LeafD', 'Conc', 'City', 'Stone', 'Wood', 'Flow', 'Glass'], decal_atlas(T, I), sky(*s['a'], seed=s['seed'], cover=s['cover'], low=s['low']))
def slabs(*a, **k): return W8.slabs(*a, **k)
def liftdoor(p, name, x, z, w, y=0., H=5.2, sty=W8, note=''):
    """上升門：門扇向上收進門頭箱，升起 5.35 m。三種路況都用同一套門扇與門框。"""
    pv = p.pivot(name, (x, y, z), 'Shell', slide=[0, 5.35, 0], note=note); a = w / 2; g = G(); m, ml, md = (W8.TEA, W8.TEAL_, W8.TEAD) if sty is W8 else (T4.ST, T4.STL, T4.STD); n = 5; h = H / n
    for k in range(n): g.box((-a + .04, .03 + h * k, -.09), (a - .04, h * (k + 1) - .02, .09), shade(ml if k == 3 else m, .97 + .03 * (k % 2)), .03); [g.box((-a + .3, .03 + h * k + h * .4, s * .09 - .03), (a - .3, .03 + h * k + h * .6, s * .09 + .03), md, .01) for s in (-1, 1)]
    g.box((-a + .07, .05, -.045), (a - .07, H - .05, .045), shade(md, .8), 0)   # 門芯：板條之間不透光
    g.box((-a + .03, -.02, -.12), (a - .03, .14, .12), 'Rubber#33363a', .02); [g.decal('hazard', (0, .42, s * .092), min(3.6, w - 1), .26, 'Decal#c2ab7c', 's' if s > 0 else 'n') for s in (-1, 1)]; [g.box((-.5, 1.0, s * .13 - .03), (.5, 1.08, s * .13 + .03), W8.YEL, .01) for s in (-1, 1)]; p.put(g, name.replace('Pivot_', ''), pv)
def frame(g, x, z, w, H=5.3, sty=W8, d=.5):
    """門框與門頭箱：門頭箱立在屋頂上，容得下整片升起的門扇。"""
    m, mt = (W8.CO, W8.WHD) if sty is W8 else (T4.TIL, T4.ST); [g.box((x + s * (w / 2 + .22) - .24, -.3, z - d), (x + s * (w / 2 + .22) + .24, H, z + d), m, .05) for s in (-1, 1)]; [g.box((x + s * (w / 2 + .22) - .27, .5, z - d - .03), (x + s * (w / 2 + .22) + .27, .8, z + d + .03), W8.YEL, .02) for s in (-1, 1)]
    for s in (-1, 1): g.box((x - w / 2 - .46, H, z + s * d - (.1 if s > 0 else 0)), (x + w / 2 + .46, H + 5.7, z + s * d + (.0 if s > 0 else .1)), mt, .03)
    [g.box((x + s * (w / 2 + .3) - .16, H + .4, z - d + .05), (x + s * (w / 2 + .3) + .16, H + 5.7, z + d - .05), mt, .02) for s in (-1, 1)]; g.box((x - w / 2 - .6, H + 5.6, z - d - .15), (x + w / 2 + .6, H + 5.85, z + d + .15), W8.TEAD if sty is W8 else T4.STD, .03)
def board(g, x, y, z, name, on, w=2.2, f='s'):
    """路況燈牌：亮的一邊才是可走的路。"""
    s = 1 if f == 's' else -1; g.box((x - w / 2 - .1, y - .5, min(z, z + s * .12)), (x + w / 2 + .1, y + .5, max(z, z + s * .12)), W8.TEAD, .03)
    if on: g.box((x - w / 2, y - .4, min(z + s * .1, z + s * .16)), (x + w / 2, y + .4, max(z + s * .1, z + s * .16)), 'LampWarm#a58a5a', .01); g.decal(name, (x, y, z + s * .165), w * .9, .72, 'Decal#ffffff', f)
    else: g.box((x - w / 2, y - .4, min(z + s * .1, z + s * .15)), (x + w / 2, y + .4, max(z + s * .1, z + s * .15)), 'Paint#6a645a', .01)
def barrier(g, x, z, w, y=0):
    """拒馬：兩腳架、一根木桿。"""
    [g.beam((x + s * (w / 2 - .3), y, z + q * .4), (x + s * (w / 2 - .3), y + 1.05, z), .1, .1, W8.STD, .01) for s in (-1, 1) for q in (-1, 1)]; g.box((x - w / 2, y + .86, z - .06), (x + w / 2, y + 1.1, z + .06), W8.WHD, .02); [g.box((x - w / 2 + .1 + k * .7, y + .85, z - .066), (x - w / 2 + .4 + k * .7, y + 1.11, z + .066), W8.YEL, 0) for k in range(int((w - .2) / .7))]
def roof(g, x0, x1, z0, z1, H, m, md, step=4., th=.22):
    """平屋頂：橫梁、小梁與分塊屋面板。"""
    n = max(1, round((z1 - z0) / step)); Z = np.linspace(z0, z1, n + 1); [g.box((x0, H - .42, z - .13), (x1, H, z + .13), md, .02) for z in Z]
    for k, (a, b) in enumerate(zip(Z, Z[1:])): g.box((x0, H, a + .02), (x1, H + th, b - .02), shade(m, .96 + .06 * (k % 2)), .02)
    [g.box((x - .07, H - .2, z0), (x + .07, H, z1), md, 0) for x in np.linspace(x0 + 1.4, x1 - 1.4, max(2, round((x1 - x0) / 2.8)))]
def roundwall(g, L, i=0, H=4.6, wins=(), drop=.4):
    """圓窗牆：每段一扇直徑 2 m 的圓窗，看得到牆外的塔與橋腹。內側面 z=0。"""
    a = L / 2; cy, r = 2.35, 1.02; n = 40; A = [k / n * math.tau for k in range(n)]
    for zf, rev, m in ((-.0, 0, T4.TI), (-.5, 1, T4.COD)):
        for k in range(n):
            t, u = A[k], A[(k + 1) % n]; sq = lambda q: (lambda c, s: (lambda f: (c * f, cy + s * f))(1.55 / max(abs(c), abs(s))))(math.cos(q), math.sin(q)); p1, p2 = (r * math.cos(t), cy + r * math.sin(t)), (r * math.cos(u), cy + r * math.sin(u)); s1, s2 = sq(t), sq(u); q = [(*p1, zf), (*s1, zf), (*s2, zf), (*p2, zf)]; g.quad(q if not rev else q[::-1], shade(m, .97 + .04 * ((k // 5) % 2)))
    for k in range(n): t, u = A[k], A[(k + 1) % n]; g.quad([(r * math.cos(t), cy + r * math.sin(t), 0), (r * math.cos(u), cy + r * math.sin(u), 0), (r * math.cos(u), cy + r * math.sin(u), -.5), (r * math.cos(t), cy + r * math.sin(t), -.5)], T4.STD)
    g.ring((0, cy, .0), (0, 0, 1), r - .02, r + .2, .12, T4.ST, 48); g.box((-.04, cy - r, -.3), (.04, cy + r, -.22), T4.STD, 0); g.box((-r, cy - .04, -.3), (r, cy + .04, -.22), T4.STD, 0)
    for x0, x1 in ((-a, -1.55), (1.55, a)): g.box((x0, -drop, -.5), (x1, H - .3, .0), T4.TIL, .02)
    g.box((-1.55, -drop, -.5), (1.55, cy - 1.55, .0), T4.TID, .02); g.box((-1.55, cy + 1.55, -.5), (1.55, H - .3, .0), T4.STL, .02); g.box((-a, H - .32, -.6), (a, H, .06), T4.ST, .03); g.box((-a, -drop, -.02), (a, .3, .03), T4.COD, .02); g.box((-a - .13, -drop, -.5), (-a + .13, H - .02, .08), T4.STD, .02)
def picturewin(g, L, H=5.2, sill=1.0, top=3.7, n=4):
    """過磅室大窗：整排直框，下方窗台。內側面 z=0。"""
    a = L / 2; g.box((-a, -.4, -.4), (a, sill, .0), W8.COL_, .03); g.box((-a, top, -.4), (a, H, .0), W8.TEA, .03); g.box((-a, sill - .02, -.46), (a, sill + .1, .14), W8.WHD, .02); g.box((-a, top - .1, -.4), (a, top + .06, .05), W8.TEAD, .02); [g.box((-a + L * k / n - .06, sill, -.28), (-a + L * k / n + .06, top, -.12), W8.TEAD, .01) for k in range(n + 1)]
def towers(g, x, z, ry, y=0, deck=True):
    """09 的兩座載重塔與中間橋面；與要塞本體同一組造型。"""
    g.push(tr(x, y, z) @ rot('Y', ry)); K9.loadtower(g, -31.4, 0, 1); K9.loadtower(g, 31.4, 0, -1)
    if deck: g.box((-90, -4.4, -10), (90, -1.2, 10), K9.ST, .1); g.box((-90, -1.4, -10.6), (90, -.6, 10.6), K9.RUD, .06); [g.box((q - 1.8, -46, -4), (q + 1.8, -4.2, 4), K9.FBD, .1) for q in range(-84, 90, 24)]; [g.box((q - .4, -.6, s * 10 - .3), (q + .4, 1.4, s * 10 + .3), K9.STL, 0) for q in range(-84, 90, 12) for s in (-1, 1)]; g.box((-22, 0, -8), (22, 8, 6), K9.ST, .1); g.box((-23, 7.8, -9), (23, 9, 7), K9.STD, .1); [g.box((q - 1.2, 3, 5.9), (q + 1.2, 5.4, 6.1), 'Paint#c9a877', 0) for q in range(-16, 17, 8)]
    g.pop()
def flatcar(g, x, z):
    """平車：車隊中間的低矮車廂，讓圓窗的視線越過去看見塔基。"""
    g.box((x - 1.35, .55, z - 7.4), (x + 1.35, .85, z + 7.4), T4.ST, .04); g.box((x - 1.4, .8, z - 7.5), (x + 1.4, .92, z + 7.5), 'Wood#8a7a66', .02); [g.box((x + s * 1.4 - .05, .5, z + q - .08), (x + s * 1.4 + .05, 1.25, z + q + .08), T4.STD, 0) for s in (-1, 1) for q in range(-6, 7, 3)]; [g.box((x - .9, -.1, z + q - 1.3), (x + .9, .5, z + q + 1.3), T4.STD, .06) for q in (-5, 5)]; [g.lathe((x + s * .78, .12, z + q + w), (s, 0, 0), [(0, .42), (.12, .42), (.13, .2), (.16, .02)], T4.IRD, 18) for s in (-1, 1) for q in (-5, 5) for w in (-.75, .75)]; g.box((x - .9, .92, z - 5.4), (x + .9, 1.22, z - 1.6), K9.FB, .04); g.box((x - .9, .92, z + 2.4), (x + .9, 1.16, z + 5.8), K9.ST, .04)
def world1(p, o=(0, 0)):
    """接道一的外景：車場街區與遠方要塞雙塔。"""
    SW = shared(p); g = G(); g.push(tr(-o[0], 0, -o[1])); towers(g, -128, -112, 38, 6); g.pop(); p.put(g, 'Landmark_KeepTowers', SW, grad=(0, 44, .9, 1.06)); g = G(); g.push(tr(-o[0], 0, -o[1])); ground(g, rect(-170, -150, 170, 170), W8.COD, [(rect(-26, -150, -14, 170), W8.RDD), (rect(30, -150, 40, 170), W8.RDD), (blob(-60, -10, 24, 30, 3), W8.GRS)], y=-.34, holes=[rect(.2, .2, 15.8, 39.8)], step=34); g.tint = []; g.quad([(0, -2.5, 40), (16, -2.5, 40), (16, -2.5, 0), (0, -2.5, 0)], W8.COX)
    [g.box((x, -.4, z), (x + 8, h, z + 11), ('City#c2b9a9', 'City#b1aa9e', 'City#cbc3b3')[k % 3], 0, 'b') or g.box((x - .3, h - .3, z - .3), (x + 8.3, h + .3, z + 11.3), W8.COD, 0, 'b') for k, (x, z, h) in enumerate(((44, -40, 15), (46, -14, 22), (43, 10, 12), (48, 34, 18), (60, -30, 27), (62, 20, 24), (-44, 26, 13), (-50, 48, 17), (-42, 66, 20)))]; g.pop(); p.put(g, 'YardGround', SW); g = G(); hills(g, 8 - o[0], 20 - o[1], 200, 34, ['Conc#b3a999', 'Conc#beb5a6', 'Conc#c9c0b2'], -40, 48, 8, rough=.7); p.put(g, 'FarHills', SW); skydome(p, (8 - o[0], 0, 20 - o[1]), SW, R=330)
def world2(p, o=(0, 0)):
    """接道二的外景：同一對塔的下半部、橋腹、共用 12 m 墩距的貨運線。"""
    SW = shared(p); g = G(); g.push(tr(-o[0], 0, -o[1])); towers(g, -66, 19.4, 39, 4, deck=False); g.pop(); p.put(g, 'Landmark_KeepTowers', SW, grad=(-4, 40, .9, 1.06)); g = G(); g.push(tr(-o[0], 0, -o[1])); X = -17.   # 橋腹：與牆外列車共用墩距
    g.box((X - 5, 9.2, -110), (X + 5, 10.6, 130), K9.ST, .06); [g.box((X + s * 4.7 - .4, 7.6, -110), (X + s * 4.7 + .4, 9.3, 130), K9.RUD, .04) for s in (-1, 1)]; [g.box((X - 5, 8.4, z - .25), (X + 5, 9.3, z + .25), K9.STL, .02) for z in range(-108, 130, 6)]
    for z in range(-102, 130, 12): g.loft([[(X - a, y, z - b), (X + a, y, z - b), (X + a, y, z + b), (X - a, y, z + b)][::-1] for y, a, b in ((-.6, 1.7, 1.3), (6.4, 1.3, 1.0), (7.7, 4.6, 1.1))], K9.FB); g.box((X - 1.8, .6, z - 1.4), (X + 1.8, .9, z + 1.4), K9.RU, .03)
    g.pop(); p.put(g, 'BridgeBelly', SW, grad=(0, 10, .86, 1.03)); g = G(); g.push(tr(-o[0], 0, -o[1])); [(g.push(tr(-7.2, -.3, z)), T4.car(g, 16, (2, 5) if k == 1 else (), seed=k), g.pop()) for k, z in enumerate((-12, 6, 42))]; flatcar(g, -7.2, 24); g.pop(); p.put(g, 'FreightTrain', SW, grad=(0, 4, .86, 1.04)); g = G(); g.push(tr(-o[0], 0, -o[1])); ground(g, rect(-170, -170, 170, 190), 'Conc#99938b', T4.rails(-7.2, -170, 190) + [(rect(30, -170, 42, 190), 'Conc#86827d'), (blob(-44, 40, 16, 40, 3), 'LeafD#8d8c74')], y=-.34, holes=[rect(.2, .2, 17.8, 35.8)], step=34); g.tint = []; g.quad([(0, -3, 36), (18, -3, 36), (18, -3, 0), (0, -3, 0)], T4.COX)
    [g.box((x, -.4, z), (x + 9, h, z + 12), ('City#cbb9a5', 'City#bfae9f', 'City#b3a6a2')[k % 3], 0, 'b') or g.box((x - .3, h - .3, z - .3), (x + 9.3, h + .3, z + 12.3), 'Conc#8d8582', 0, 'b') for k, (x, z, h) in enumerate(((46, -40, 18), (48, -10, 26), (45, 16, 14), (50, 40, 21), (64, 4, 30)))]; g.pop(); p.put(g, 'YardGround', SW); g = G(); hills(g, 9 - o[0], 18 - o[1], 205, 40, ['Conc#b09a92', 'Conc#bda79a', 'Conc#c9b4a2'], -40, 48, 12, rough=.7); p.put(g, 'FarHills', SW); skydome(p, (9 - o[0], 0, 18 - o[1]), SW, R=330)
