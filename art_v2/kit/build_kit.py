"""11 工業場景共用零件。python build_kit.py → kit.glb、kit.blend。
接合約定：Socket_A／Socket_B 位於接合面中心，局部 +Z（glTF）朝外；兩件對接時兩個 Socket 重合、+Z 相反。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; import meshkit
meshkit.SCALE[0] = .5; st = Stage(__file__, 'kit'); P, Y = 'P_Paint', 'P_PaintYellow'
procs({P: ('#7d888a', .46, dict(edge=.7, grime=.45, streak=.3, primer='#a9ada6')), Y: ('#b8975a', .55, dict(edge=.95, grime=.45, streak=.45, primer='#cfc4a4', var=.2, fade=.8)), 'P_Enamel': ('#dedbcf', .24, dict(edge=.5, wear='#3b4244', primer='#8d8f8a', grime=.3, streak=.2, var=.06))})
st.flats(); pbr('M_LampDiffuser', color='#efe9d8', rough=.55, emit=('#ffe9c4', .6)); R, r = .12, .104
def pipe(L):
    g = G(); g.sweep([(0, 0, 0), (.0015, 0, 0), (L - .0015, 0, 0), (L, 0, 0)], [R - .0015, R, R, R - .0015], P, 40, inner=r)
    for x in (.055, L - .055): g.ring((x - .006, 0, 0), (1, 0, 0), R - .004, R + .0035, .012, 'P_Iron', 40, .003)  # 環焊道
    g.ring((L / 2 - .05, 0, 0), (1, 0, 0), R - .004, R + .0012, .1, 'P_Cream', 40, .0008)
    if L > 1.5: g.rbox((.42, .062, R * .82), (.58, -.0, R + .006), .008, 'P_Steel', 'z', .002)
    return g
def elbow():
    g = G(); q = [i * math.pi / 2 / 14 for i in range(15)]; g.sweep([(.5 * math.sin(a), 0, .5 - .5 * math.cos(a)) for a in q], R, P, 40, ends=((1, 0, 0), (0, 0, 1)), inner=r)
    for a in (.11, math.pi / 2 - .11): c, s = math.cos(a), math.sin(a); g.ring((.5 * s - .006 * c, 0, .5 - .5 * c - .006 * s), (c, 0, s), R - .004, R + .0035, .012, 'P_Iron', 40, .003)
    return g
def flange():
    g = G(); g.ring((-.03, 0, 0), (1, 0, 0), R + .0004, .19, .03, P, 48, .004); g.ring((-.062, 0, 0), (1, 0, 0), R + .0004, .137, .033, P, 40, .006); g.bolts((-.03, 0, 0), (-1, 0, 0), .163, 8, .0125, .012, 'P_Steel'); g.bolts((-.042, 0, 0), (-1, 0, 0), .163, 8, .006, .012, 'P_Steel', n=8); return g
def clamp():
    """固定管箍：管心為原點，底座朝 -Y 0.2 m 貼牆或貼地。"""
    g = G(); g.ring((-.03, 0, 0), (1, 0, 0), R + .0006, R + .0095, .06, P, 40, .003)
    for s in (-1, 1): g.box((-.03, .003, s * (R + .006)), (.03, .013, s * (R + .062)), P, .003); g.box((-.03, -.013, s * (R + .006)), (.03, -.003, s * (R + .062)), P, .003); g.lathe((0, .013, s * (R + .036)), (0, 1, 0), [(0, .0125), (.009, .0125), (.012, .01)], 'P_Bright', 6, (False, True)); g.lathe((0, .02, s * (R + .036)), (0, 1, 0), [(0, .006), (.018, .006)], 'P_Bright', 8, (False, True)); g.lathe((0, -.013, s * (R + .036)), (0, -1, 0), [(0, .0125), (.01, .0125)], 'P_Bright', 6, (False, True))
    for s in (-1, 1): g.box((-.024, -.19, s * .05), (.024, -.105, s * .062), P, .003)
    g.box((-.05, -.2, -.13), (.05, -.188, .13), P, .004); [g.lathe((x, -.188, s * .1), (0, 1, 0), [(0, .012), (.009, .012), (.011, .009)], 'P_Bright', 6, (False, True)) for x in (0,) for s in (-1, 1)]; return g
def valve():
    g = G(); g.sweep([(0, 0, 0), (.0015, 0, 0), (.09, 0, 0), (.14, 0, 0), (.2, 0, 0), (.26, 0, 0), (.31, 0, 0), (.3985, 0, 0), (.4, 0, 0)], [R - .0015, R, R, .15, .165, .15, R, R, R - .0015], P, 40, inner=r)
    g.lathe((.2, .1, 0), (0, 1, 0), [(0, .085), (.075, .085), (.08, .115), (.105, .115), (.11, .08), (.16, .06), (.2, .034), (.235, .034)], P, 32); g.bolts((.2, .205, 0), (0, 1, 0), .1, 6, .009, .01, 'P_Steel'); [g.box((.2 + s * .034, .255, -.012), (.2 + s * .046, .36, .012), P, .003) for s in (-1, 1)]; g.box((.15, .352, -.02), (.25, .372, .02), P, .004); return g
def wheel():
    """閥輪：原點在輪心，轉軸為局部 +Y。"""
    g = G(); a = [i / 32 * math.tau for i in range(32)]; g.sweep([(.13 * math.cos(q), .012, .13 * math.sin(q)) for q in a], .0125, 'P_Yellow', 10, closed=True); g.lathe((0, -.012, 0), (0, 1, 0), [(0, .03), (.026, .03), (.032, .024)], 'P_Yellow', 20); g.lathe((0, .018, 0), (0, 1, 0), [(0, .014), (.012, .014), (.014, .011)], 'P_Bright', 6); g.lathe((0, -.11, 0), (0, 1, 0), [(0, .012), (.1, .012)], 'P_Bright', 12, (True, False))
    for i in range(5): q = i / 5 * math.tau; g.sweep([(.024 * math.cos(q), .002, .024 * math.sin(q)), (.07 * math.cos(q), .004, .07 * math.sin(q)), (.124 * math.cos(q), .012, .124 * math.sin(q))], [.011, .008, .009], 'P_Yellow', 8)
    return g
def grate():
    """1 × 0.5 m，頂面 y=0，原點在 A 端接合邊中央。"""
    g = G(); I = 'P_Iron'
    for s in (-1, 1): g.box((.0, -.04, s * .25), (1, 0, s * .225), P, .003); g.box((.026, -.04, s * .25), (.974, -.034, s * .19), P, .002)
    for x in (0, 1): g.box((x, -.04, -.224), (abs(x - .025), 0, .224), P, .003)
    for i in range(23):
        x = .028 + (i + .5) * .944 / 23; z = [(-.222, .222)]
        if i in (3, 19): z = [(-.222, -.05), (.05, .222)]
        for a, b in z: g.box((x - .0055, -.034, a), (x + .0055, -.002, b), I, .002)
    for z in (-.12, .12): g.box((.026, -.03, z - .005), (.974, -.006, z + .005), I, 0)
    for i in (3, 19):  # 提孔：孔框加一根提桿
        x = .028 + (i + .5) * .944 / 23
        for s in (-1, 1): g.box((x + s * .036, -.034, -.052), (x + s * .029, -.003, .052), 'P_Grip', .002); g.box((x - .0295, -.0335, s * .0515), (x + .0295, -.0035, s * .045), 'P_Grip', .002)
        g.lathe((x - .03, -.014, 0), (1, 0, 0), [(0, .006), (.06, .006)], 'P_Bright', 10)
    return g
def lamp():
    """直徑 0.6 m 琺瑯燈：原點在頂部吊裝接合面。"""
    g = G(); E = 'P_Enamel'; g.lathe((0, 0, 0), (0, -1, 0), [(0, .05), (.012, .055), (.02, .05), (.03, .03), (.05, .03), (.06, .062), (.13, .068), (.145, .06)], P, 32); g.bolts((0, -.0125, 0), (0, -1, 0), .042, 4, .005, .006, 'P_Bright')
    prof = [(.135, .064), (.15, .09), (.18, .17), (.225, .245), (.285, .29), (.31, .3)]; g.lathe((0, 0, 0), (0, -1, 0), prof + [(.318, .3), (.318, .294)] + [(d + .006, q - .006) for d, q in prof[::-1]], E, 48, (False, False)); g.lathe((0, 0, 0), (0, -1, 0), [(.15, .001), (.1501, .05), (.1502, .07)][::-1], E, 48, (False, False))
    for i in range(8): a = i / 8 * math.tau; c, s = math.cos(a), math.sin(a); g.sweep([(.288 * c, -.314, .288 * s), (.26 * c, -.352, .26 * s), (.17 * c, -.385, .17 * s), (.03 * c, -.398, .03 * s)], .0035, 'P_Steel', 6)
    for q, y in ((.26, -.352), (.17, -.385), (.03, -.398)): g.sweep([(q * math.cos(a / 40 * math.tau), y, q * math.sin(a / 40 * math.tau)) for a in range(40)], .0035, 'P_Steel', 6, closed=True)
    return g
def diffuser(): g = G(); g.lathe((0, 0, 0), (0, -1, 0), [(.155, .06), (.19, .1), (.25, .15), (.31, .165), (.35, .13), (.366, .07), (.37, .01)], 'M_LampDiffuser', 36); return g
def box():
    """0.4 × 0.5 × 0.18 m，原點在背面中心（貼牆面），正面朝 +Z。"""
    g = G(); t = .008; g.box((-.2, -.25, 0), (.2, .25, .008), P, .002)
    for a, b in (((-.2, -.25, .004), (-.2 + t, .25, .16)), ((.2 - t, -.25, .004), (.2, .25, .16)), ((-.196, -.25, .004), (.196, -.25 + t, .16)), ((-.196, .25 - t, .004), (.196, .25, .16))): g.box(a, b, P, .0025)
    g.box((-.215, .25, 0), (.215, .262, .185), P, .003); g.box((-.16, -.2, .008), (.16, .2, .014), 'P_Cream', .002)
    for y in (.09, -.05): g.box((-.14, y - .012, .014), (.14, y + .012, .03), 'P_Steel', .002); [g.box((-.13 + i * .045, y - .042, .028), (-.092 + i * .045, y + .042, .085), 'P_Black', .003) for i in range(6)]; [g.box((-.118 + i * .045, y - .008, .083), (-.104 + i * .045, y + (.018 if i != 3 else .002), .1), 'P_Cream', .002) for i in range(6)]
    g.box((-.13, -.18, .014), (.13, -.15, .04), 'P_Bright', .003); [g.sweep([(-.11 + i * .05, -.15, .03), (-.11 + i * .05, -.12, .055), (-.11 + i * .045, -.095, .05)], .004, 'P_Black', 6) for i in range(5)]; [g.lathe((x, -.25, .08), (0, -1, 0), [(0, .024), (.012, .024), (.016, .018), (.03, .018)], 'P_Black', 16, (False, True)) for x in (-.09, .0, .09)]
    for y in (.16, -.16): g.lathe((-.206, y - .035, .168), (0, 1, 0), [(0, .007), (.022, .007)], 'P_Steel', 10); g.lathe((-.206, y + .013, .168), (0, 1, 0), [(0, .007), (.022, .007)], 'P_Steel', 10)
    return g
def door():
    """門片：原點在左側鉸鏈軸，繞局部 +Y 旋轉，單位旋轉＝關閉。"""
    g = G(); g.box((.008, -.247, -.006), (.404, .247, .006), P, .003); g.box((.05, -.2, .004), (.36, .1, .0095), P, .003)
    for y in (.16, -.16): g.lathe((0, y - .0125, 0), (0, 1, 0), [(0, .0072), (.025, .0072)], 'P_Steel', 10); g.box((0, y - .0125, -.004), (.05, y + .0125, .0095), 'P_Steel', .002)
    for i in range(5): g.T = tr(.205, -.15 + i * .022, .009) @ rot('X', 30); g.box((-.09, 0, 0), (.09, .013, .003), P, .001)
    g.T = Matrix.Identity(4); g.rbox((.1, .13, .004), (.3, .21, .0085), .006, 'P_Cream', 'z', .001); g.lathe((.365, .0, .005), (0, 0, 1), [(0, .017), (.008, .017), (.01, .014)], 'P_Bright', 20, (False, True)); g.box((.36, -.045, .012), (.37, .02, .024), 'P_Grip', .003); return g
S = {}; X = {'Pipe_1m': (-3.6, R + .02), 'Pipe_2m': (-2.4, R + .02), 'Elbow_90': (-.15, R + .02), 'Flange': (.8, .19), 'Clamp': (1.15, .2), 'Valve': (1.55, .17), 'Grate_1m': (2.2, .04), 'Lamp': (3.65, .4), 'ElectricalBox': (4.4, .28)}
make = {'Pipe_1m': pipe(1), 'Pipe_2m': pipe(2), 'Elbow_90': elbow(), 'Flange': flange(), 'Clamp': clamp(), 'Valve': valve(), 'Grate_1m': grate(), 'Lamp': lamp(), 'ElectricalBox': box()}; kids = {'Valve': ('Pivot_Handwheel', wheel(), (.2, .345, 0)), 'ElectricalBox': ('Pivot_Door', door(), (-.206, 0, .168)), 'Lamp': ('Lamp_Diffuser', diffuser(), (0, 0, 0))}
SOCK = {'Pipe_1m': [(0, 0, 0, -90), (1, 0, 0, 90)], 'Pipe_2m': [(0, 0, 0, -90), (2, 0, 0, 90)], 'Elbow_90': [(0, 0, 0, -90), (.5, 0, .5, 0)], 'Flange': [(0, 0, 0, 90), (-.062, 0, 0, -90)], 'Clamp': [(0, 0, 0, 90), (0, -.2, 0, 'down')], 'Valve': [(0, 0, 0, -90), (.4, 0, 0, 90)], 'Grate_1m': [(0, 0, 0, -90), (1, 0, 0, 90)], 'Lamp': [(0, 0, 0, 'up')], 'ElectricalBox': [(0, 0, 0, 180)]}
A = {n: st.put(g, n) for n, g in make.items()}; K = {n: st.put(g, c) for n, (c, g, _) in kids.items()}; bake = [*A.values(), K['Valve'], K['ElectricalBox']]
def yellow(L):  # 同一份幾何，頂點色換成褪黃漆；材質與灰色版共用
    out = []
    for o in L:
        m = o.data.copy(); q = place(o.name + '_t', m, st.col)
        for i, x in enumerate(m.materials):
            if x.name == P: m.materials[i] = bpy.data.materials[Y]
        out.append(q)
    st.atlas('KitYellow', out); d = {}
    for o, q in zip(L, out): d[o.name] = q.data; q.data.name = o.name + '_Yellow'; bpy.data.objects.remove(q)
    return d
MY = yellow(bake)
from life import stick   # 用過的痕跡只加在灰色版：管身補片與編號標籤
stick(st, A['Pipe_2m'], (.35, 2, 0), (.35, 0, 0), .16, .09, 'plate', 'P_YellowDull', 0, 'Story_PipePlate'); stick(st, A['Pipe_1m'], (.25, 2, 0), (.25, 0, 0), .04, .07, 'tape', 'P_Cloth', 18, 'Story_PipeTape')
st.atlas('KitGrey', bake); roots = []
for row, (sfx, z) in enumerate((('', .7), ('_Yellow', -.7))):
    for n, o in A.items():
        x, y = X[n]
        if row: q = st.inst(n + sfx, MY[o.name], None, (x, y, z))
        else: q = o; q.location = conv((x, y, z))
        if n in K:
            c, _, at = kids[n]
            if row:
                w = st.inst(c + sfx, MY.get(K[n].name, K[n].data), q, at)
            else: K[n].parent = q; K[n].location = conv(at)
        for i, (a, b, c_, d) in enumerate(SOCK[n]): st.empty(f"{n}{sfx}_Socket_{'AB'[i]}", q, (a, b, c_), rx={'up': -90, 'down': 90}.get(d, 0), ry=d if not isinstance(d, str) else 0)
        roots.append(q); st.spec['dims'].append(dict(file='kit.glb', node=n + sfx, size={'Pipe_1m': [1, .24, .24], 'Pipe_2m': [2, .24, .24], 'Grate_1m': [1, .04, .5], 'Lamp': [.6, .4, .6], 'ElectricalBox': [.43, .54, .19]}.get(n), ground=1))
st.spec['pivots'] = [dict(node='Pivot_Handwheel', axis=[0, 1, 0]), dict(node='Pivot_Door', axis=[0, 1, 0])]; st.export('kit.glb', roots)
# 試裝：照 Socket 把一段管線接起來，只供驗收與預覽
for n, q in list(A.items()): pass
def attach(new, name, sock_new, sock_old):
    """讓 new 的 sock_new 與既有 sock_old 對接：位置重合、+Z 相反。"""
    bpy.context.view_layer.update(); o = st.inst(name, A[new], None); e = {x: st.empty(f"{name}_{x}", o, SOCK[new]['AB'.index(x)][:3], ry=SOCK[new]['AB'.index(x)][3]) for x in 'AB'}; bpy.context.view_layer.update(); T = sock_old.matrix_world @ Matrix.Rotation(math.pi, 4, 'Z'); o.matrix_world = T @ e[sock_new].matrix_world.inverted(); return o, e
o0 = st.inst('T_Pipe', A['Pipe_1m'], None, (0, .3, 0)); e0 = st.empty('T_Pipe_B', o0, (1, 0, 0), ry=90); tr_ = [o0]; L = [e0]; mates = []
for i, (n, a, b) in enumerate((('Elbow_90', 'A', 'B'), ('Pipe_1m', 'A', 'B'), ('Valve', 'A', 'B'), ('Elbow_90', 'B', 'A'), ('Pipe_2m', 'A', 'B'))): o, e = attach(n, f'T{i}_{n}', a, L[-1]); mates.append([L[-1].name, e[a].name, 1]); tr_.append(o); L.append(e[b])
st.inst('T_Wheel', K['Valve'], tr_[3], kids['Valve'][2])
for i, s in enumerate((L[0], L[1], L[2], L[3], L[4])):  # 每個接口兩側各一片法蘭
    bpy.context.view_layer.update()
    for k, flip in enumerate((0, 1)): f = st.inst(f'T_Flange_{i}{k}', A['Flange']); f.matrix_world = s.matrix_world @ Matrix.Rotation(math.radians(-90 if not flip else 90), 4, 'Z'); tr_.append(f)
bpy.context.view_layer.update(); st.spec['mates'] = mates; st.export('kit_assembly_check.glb', tr_); st.spec['dims'].append(dict(file='kit_assembly_check.glb', node='T_Pipe', size=[1, .24, .24]))
for o in tr_: [bpy.data.objects.remove(q) for q in st.tree(o)[::-1]]
st.finish()
