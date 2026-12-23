"""12 連結值守室與隔窗機庫。python build_linkroom.py → linkroom.glb、linkroom.blend、spec.json。
座標：場地西北角地坪為原點，x 東、y 上、z 南，公尺。z=5 為隔牆：北側機庫、南側值守室。連線椅與角色不包在內，只留接點。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; import meshkit, style, life
from parts import panel, louvre, door, screws, gauge, pipe, home
from life import A
meshkit.SCALE[0] = .7
W, D, H, TH, ZP = 10., 12., 3.7, .3, 5.          # 內淨寬、內淨深、牆高、外牆厚、隔牆中心
P0, P1 = ZP - .12, ZP + .12                       # 隔牆兩面
GX, GY = (2., 8.), (.45, 2.5)                     # 玻璃洞口
DX, DH = (3.2, 6.8), 2.7                          # 機庫門洞
SX, SH = (8.5, 9.7), 2.15                         # 隔牆側門
EZ, EH = (7.9, 9.1), 2.2                          # 值守室入口（東牆）
CH, GD, CO = (5., 0, 8.4), (3.25, 0, 8.95), (2.45, 0, 8.75)
LB, HB = (3.45, 0, 2.55), (6.55, 0, 2.55)
UX, UZ, UH = (3.7, 6.3), 9.9, 2.5                 # 椅後的中繼櫃：正面就是主角頭後的舊白背景

rects = dict(low=[[2, 4.88, 6, .4]], wall=[[0, 4.88, 2, .24], [8, 4.88, .5, .24], [9.7, 4.88, .3, .24], [3.7, 9.8, 2.6, 2.2]])
st = Stage(__file__, 'linkroom', dict(size=[W, D], p=[5, 6.4], out=[5, .8], obj=[[1.6, 3.6], [8.4, 3.6], [8.4, 8.5]], **rects), ('Floor', 'Walls', 'Partition', 'Hangar', 'Watch', 'Roof', 'Docks'))
st.fix, st.nfix = ('Hangar_Cabinets', 'Watch_Lockers'), 2
F, T, C, Y, GR, S, B, R, I, X, GP = 'P_TealDark', 'P_Teal', 'P_Cream', 'P_Yellow', 'P_Grey', 'P_Steel', 'P_Bright', 'P_Rubber', 'P_Iron', 'P_Black', 'P_Grip'
procs({'P_Deep': ('#294247', .5, {}), 'P_Slate': ('#7f898b', .75, {}), 'P_Pad': ('#4a5052', .85, {}), 'P_Scuff': ('#9b998c', .9, {}), 'P_DoorOld': ('#71898a', .5, {}), 'P_Cable': ('#33393b', .8, {}), 'P_Off': ('#454d4f', .7, {})})
style.REG['P_Band'] = (lin('#cc7a35').astype(float), 'E_Matte'); bpy.data.materials.new('P_Band')   # 選中臂帶：全室唯一較鮮的橘，不經彩度收斂
st.flats(M_WorkOrder=('#e2ddcb', .9, 0))
pbr('M_LampStandby', color='#e8e4d2', rough=.5, emit=('#efe6c4', 1.3)); pbr('M_LampLinked', color='#9fd8cf', rough=.5, emit=('#7fd6c8', 1.5)); pbr('M_LampFault', color='#e0a070', rough=.5, emit=('#e58a4a', 1.5))
pbr('M_DeskLampShade', color='#f1dfb8', rough=.6, emit=('#ffd9a0', 1.3)); pbr('M_TubeCool', color='#dfe9ec', rough=.5, emit=('#d4e6ee', 1.1))
pbr('M_GlassDivider', color='#b9cfcc', rough=.35, alpha=.09, double=True); pbr('M_GlassHaze', color='#d9ddd2', rough=.8, alpha=.27, double=True)

# ---------- 大面貼圖（512 px，可拼貼） ----------
def joint(px, py, w=.012, c='#4e5759', k=.6):
    def f(x, y, n, n2): u, v = x % px, y % py; m = np.maximum(1 - step(w, w * 2.2, np.minimum(u, px - u)), 1 - step(w, w * 2.2, np.minimum(v, py - v))); return [(m * k, c, -m * .002, 0)]
    return f
st.surf('M_FloorHangar', '#8a9295', .1, 4., 11, .85, stain='#6f787b', pattern=joint(2, 2, .008, '#5f686b', .5))
st.surf('M_FloorRoom', '#9b9a8c', .08, 3., 12, .85, stain='#85867b', pattern=joint(1, 1, .005, '#77786e', .45))
st.surf('M_FloorPlate', '#6d7a7c', .08, 2., 13, .6, pattern=joint(1, 1, .006, '#475254', .6))
st.surf('M_WallCool', '#98a3a7', .08, 4., 14, .85, stain='#828d91', streaks=.25, pattern=joint(2, 2, .006, '#7b868a', .4))
st.surf('M_WallWarm', '#cfc9b6', .07, 4., 15, .85, stain='#b7b19e', streaks=.15)
st.surf('M_BackWhite', '#d6d2c1', .05, 3., 16, .85)

# ---------- 地面 ----------
bay = lambda x, z: any(abs(x - q[0]) < w and -.72 < z - q[2] < .72 for q, w in ((LB, .56), (HB, .7)))
def fmat(a, c, b, d):
    x, z = (a + b) / 2, D - (c + d) / 2
    return 'M_FloorPlate' if bay(x, z) or (4.1 < x < 5.9 and 7.2 < z < UZ) else 'M_FloorHangar' if z < ZP else 'M_FloorRoom'
g = G(); xs = sorted({*map(float, range(11)), 4.1, 5.9, *(q[0] + s * w for q, w in ((LB, .56), (HB, .7)) for s in (-1, 1))}); zs = sorted({*map(float, range(13)), 7.2, UZ, LB[2] - .72, LB[2] + .72})
g.sheet((0, 0, D), (1, 0, 0), (0, 0, -1), xs, [D - z for z in reversed(zs)], lambda u, v: False, fmat); st.put(g, 'Floor_Main', 'Floor')
g = G(); g.box((DX[0], -.2, -TH), (DX[1], 0, 0), 'M_FloorPlate', 0, 'bs'); g.box((W, -.2, EZ[0]), (W + TH, 0, EZ[1]), 'M_FloorPlate', 0, 'bw')   # 兩處門檻
st.put(g, 'Floor_Threshold', 'Floor')
g = G()   # 守衛拖凳子磨出的兩道淺痕：頭尾收尖，只高出 1 mm
for z, a, b, k in ((9.45, 2.36, 3.36, .012), (9.65, 2.4, 3.42, -.01)):
    n = 14; t = np.linspace(0, 1, n); wd = .019 * np.sin(np.pi * np.clip(t * .94 + .05, 0, 1)) ** .5; x = a + (b - a) * t; zz = z + k * np.sin(t * 5) - .05 * t ** 2
    g.add([V((x[i], .0012, zz[i] + s * wd[i])) for i in range(n) for s in (1, -1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], 'P_Scuff', False)
st.put(g, 'Story_StoolTracks', 'Floor')

# ---------- 外牆 ----------
def wall(name, org, du, L, op, split=None, dado=.95):
    """split：沿牆到隔牆的距離與機庫在哪一側；機庫面用冷灰，值守室面用舊白加深色牆裙。"""
    us = sorted({0, L, *([split[0]] if split else []), *(q for o in op for q in o[:2])}); vs = sorted({0, dado, H, *(q for o in op for q in o[2:])}); g = G()
    def m(a, c, b, d): cool = (a + b) / 2 < split[0] if split and split[1] else (a + b) / 2 > split[0] if split else name == 'Wall_N'; return ('P_Slate' if (c + d) / 2 < dado else 'M_WallCool') if cool else (F if (c + d) / 2 < dado else 'M_WallWarm')
    g.sheet(org, du, (0, 1, 0), us, vs, lambda u, v: any(o[0] < u < o[1] and o[2] < v < o[3] for o in op), m, TH, 'M_WallCool', 'P_Concrete'); return st.put(g, name, 'Walls')
wall('Wall_N', (0, 0, 0), (1, 0, 0), W, [(*DX, 0, DH)]); wall('Wall_S', (W, 0, D), (-1, 0, 0), W, [])
wall('Wall_W', (0, 0, D), (0, 0, -1), D, [], (D - ZP, False)); wall('Wall_E', (W, 0, 0), (0, 0, 1), D, [(*EZ, 0, EH)], (ZP, True))
g = G()
for x in (-TH, W):
    for z in (-TH, D): g.box((x, 0, z), (x + TH, H, z + TH), 'P_Concrete', 0, 'b')
for x0, x1, z0, z1, m in ((0, DX[0] - .22, 0, .05, F), (DX[1] + .22, W, 0, .05, F), (0, W, D - .05, D, F), (0, .05, .05, P0, F), (0, .05, P1, D - .05, F), (W - .05, W, .05, P0, F), (W - .05, W, P1, EZ[0] - .1, F), (W - .05, W, EZ[1] + .1, D - .05, F)): g.box((x0, 0, z0), (x1, .12, z1), m, .01, 'b')
for x, z in ((0, .0), (W - .3, .0), (0, P0 - .3), (W - .3, P0 - .3)): g.box((x, .0, z), (x + .3, H, z + .3), 'P_Slate', .025, 'bt')   # 機庫四角壁柱
g.box((W - .03, EH, EZ[0] - .1), (W + .02, EH + .1, EZ[1] + .1), C, .01); [g.box((W - .03, 0, a), (W + .02, EH, a + .1), C, .01, 'b') for a in (EZ[0] - .1, EZ[1])]
st.put(g, 'Wall_Trim', 'Walls')
# 入口滑門：關在 z 7.9–9.1，往北滑開
def entry():
    g = G(); w, h = .68, 2.24; g.box((-.03, .02, -w), (.03, h, w), 'P_TealLight', .012); g.box((-.045, .12, -w + .1), (-.028, 1.0, w - .1), F, .008); g.box((-.045, 1.12, -w + .1), (-.028, h - .14, w - .1), GR, .01)
    g.sweep([(-.03, .95, .5), (-.085, .97, .5), (-.085, 1.27, .5), (-.03, 1.29, .5)], .013, S, 8); [g.box((-.02, h, z - .05), (.02, h + .11, z + .05), I, .006) for z in (-.45, .45)]; return g
st.put(entry(), 'Move_EntryDoor', 'Walls', (W - .1, 0, 8.5))
g = G(); g.box((W - .125, 2.35, 6.45), (W - .03, 2.42, 9.25), I, .008); [g.box((W - .05, 2.32, z - .04), (W, 2.45, z + .04), I, .006) for z in (6.55, 7.6, 8.6, 9.15)]; st.put(g, 'EntryDoor_Rail', 'Walls')

# ---------- 機庫升降門：三片疊收在門楣前 ----------
g = G(); [g.box((x, 0, 0), (x + .12, 3.68, .21), I, .01, 'b') for x in (DX[0] - .2, DX[1] + .08)]; [g.box((x - .02, y, .2), (x + .14, y + .06, .225), Y if y < .5 else I, .005) for x in (DX[0] - .2, DX[1] + .08) for y in (.3, 1.6, 2.9)]
g.box((DX[0] - .02, DH, -.02), (DX[1] + .02, DH + .06, .015), F, .006); st.put(g, 'HangarDoor_Rails', 'Walls')
hd = st.empty('Move_HangarDoor', 'Walls', (5, 0, 0))
for i, z in enumerate((.155, .1, .045)):
    g = G(); w = 1.875; hh = .96 if i < 2 else .92; g.box((-w, 0, -.02), (w, hh, .02), 'P_DoorOld', .008); [g.box((-w + .06, y, .018), (w - .06, y + .1, .026), 'P_DoorOld', .003) for y in (.14, .42, .7)]
    if i == 0: g.box((-w, -.0, -.024), (w, .05, .024), R, .006); g.box((-.34, .3, .024), (.34, .36, .027), Y, .002); [g.sweep([(s * .3, .27, .02), (s * .3, .27, .027), (s * .12, .27, .027), (s * .12, .27, .02)], .006, S, 6) for s in (-1, 1)]
    if i == 1: g.box((.7, .1, .025), (1.45, .82, .0275), GR, .002)
    st.put(g, f'HangarDoor_Leaf_{i + 1}', hd, (0, i * .9, z))

# ---------- 門外：雨檐與一小段排水槽 ----------
g = G(); g.box((2.5, -.2, -1.75), (7.5, -.004, -TH), 'P_Concrete', .015); g.box((2.7, 3.02, -1.6), (7.3, 3.1, -TH), F, .012); g.box((2.7, 2.9, -1.66), (7.3, 3.08, -1.58), T, .01)
[(g.box((x - .03, 2.94, -1.56), (x + .03, 3.02, -TH), I, .006), g.sweep([(x, 2.45, -TH - .02), (x, 2.95, -1.2)], .022, I, 8)) for x in (2.9, 7.1)]; g.lathe((7.2, 2.9, -1.62), (0, -1, 0), [(0, .035), (2.75, .035)], S, 12)
g.box((2.5, -.02, -1.3), (7.5, .003, -1.02), X, 0, 'b'); [g.box((2.5, -.02, z), (7.5, .012, z + .03), S, .003, 'b') for z in (-1.33, -1.02)]; [g.box((x, .002, -1.3), (x + .035, .012, -1.02), I, 0, 'b') for x in np.arange(2.56, 7.45, .16)]
st.put(g, 'Exterior_EaveDrain', 'Walls')

# ---------- 隔牆與整片隔音玻璃 ----------
def pm(side):
    def m(a, c, b, d): return ('P_Slate' if side == 'N' else F) if (c + d) / 2 < .45 or ((c + d) / 2 < .95) else ('M_WallCool' if side == 'N' else 'M_WallWarm')
    return m
hole = lambda u, v: (GX[0] < u < GX[1] and GY[0] < v < GY[1]) or (SX[0] < u < SX[1] and v < SH); us = [0, *GX, *SX, W]; vs = [0, GY[0], .95, SH, GY[1], H]
g = G(); g.sheet((0, 0, P1), (1, 0, 0), (0, 1, 0), us, vs, hole, pm('S'), .0); g.sheet((W, 0, P0), (-1, 0, 0), (0, 1, 0), [W - u for u in reversed(us)], vs, lambda u, v: hole(W - u, v), pm('N'), .0)
for (x0, x1), (y0, y1) in ((GX, GY), (SX, (0, SH))):   # 洞口四側
    g.box((x0 - .001, y0, P0), (x0, y1, P1), 'P_Pad', 0, 'wtbns'); g.box((x1, y0, P0), (x1 + .001, y1, P1), 'P_Pad', 0, 'etbns'); g.box((x0, y1, P0), (x1, y1 + .001, P1), 'P_Pad', 0, 'tewns')
    if y0: g.box((x0, y0 - .001, P0), (x1, y0, P1), 'P_Pad', 0, 'bewns')
g.box((0, H - .001, P0), (W, H, P1), 'P_Concrete', 0, 'bewns')
for z0, z1 in ((P0 - .03, P0 + .06), (P1 - .06, P1 + .03)):   # 內外框：只在四邊，中間沒有直框
    a, b, c, d, k = *GX, *GY, .09; g.box((a - k, c - k, z0), (b + k, c + .02, z1), T, .012); g.box((a - k, d - .02, z0), (b + k, d + k, z1), T, .012); g.box((a - k, c, z0 + .001), (a + .02, d, z1 - .001), T, .012); g.box((b - .02, c, z0 + .001), (b + k, d, z1 - .001), T, .012)
for z, s in ((P0 - .03, -1), (P1 + .03, 1)):
    for x in np.arange(2.0, 8.05, 1.0): screws(g, [(x, y, z) for y in (GY[0] - .045, GY[1] + .045)], .016, S, (0, 0, s))
for s, z in ((-1, P0), (1, P1)):   # 側門門框
    q = sorted((z - s * .02, z + s * .03)); g.box((SX[0] - .08, 0, q[0]), (SX[0], SH + .08, q[1]), T, .01, 'b'); g.box((SX[1], 0, q[0]), (SX[1] + .08, SH + .08, q[1]), T, .01, 'b'); g.box((SX[0], SH, q[0]), (SX[1], SH + .08, q[1]), T, .01)
g.rbox((2.2, .1, P1), (7.8, .34, P1 + .12), .03, T, 'x', .01); [g.box((x, .14, P1 + .115), (x + .36, .3, P1 + .13), 'P_TealLight', .006) for x in np.arange(2.36, 7.4, .62)]   # 窗下矮暖管箱
st.put(g, 'Partition_Wall', 'Partition')
g = G(); a, b, c, d = GX[0] + .015, GX[1] - .015, GY[0] + .015, GY[1] - .015; g.quad([(a, c, ZP), (b, c, ZP), (b, d, ZP), (a, d, ZP)], 'M_GlassDivider'); gl = st.put(g, 'Glass_Divider', 'Partition')
g = G(); z = ZP + .003   # 舊痕：只在四周，主角與兩台機體之間的視線範圍留空
def smear(pts): g.add([V((x, y, z)) for x, y in pts], [tuple(range(len(pts)))], 'M_GlassHaze', False)
smear([(2.03, .47), (3.3, .47), (3.05, .53), (2.6, .56), (2.35, .7), (2.12, .98), (2.03, 1.2)]); smear([(7.97, .47), (7.97, .95), (7.86, .8), (7.6, .6), (7.1, .54), (6.7, .47)]); smear([(2.03, 2.48), (2.03, 2.2), (2.2, 2.34), (2.7, 2.42), (3.5, 2.48)]); smear([(7.97, 2.48), (7.2, 2.48), (7.6, 2.4), (7.86, 2.26), (7.97, 2.02)])
def hair(x0, y0, x1, y1, w=.0022): q = Vector((x1 - x0, y1 - y0)).normalized(); smear([(x0, y0), (x0 - q.y * w + (x1 - x0) * .5, y0 + q.x * w + (y1 - y0) * .5), (x1, y1), (x0 + q.y * w + (x1 - x0) * .5, y0 - q.x * w + (y1 - y0) * .5)])
for q in ((2.3, .9, 2.62, 1.18), (2.38, .92, 2.66, 1.12), (7.35, .72, 7.8, .98), (7.42, .66, 7.7, .86), (2.2, 1.9, 2.36, 2.2), (7.62, 1.92, 7.84, 2.16)): hair(*q)
for x, y in ((2.12, 1.52), (7.82, 1.5)): smear([(x, y), (x + .06, y), (x + .06, y + .16), (x, y + .16)])   # 撕掉的膠帶印
st.put(g, 'Glass_Marks', gl)
# 側門：門軸在 x=9.7、隔牆北面，向機庫開
g = G(); w, h = SX[1] - SX[0] - .02, SH - .015; g.box((-w, .012, 0), (-.006, h, .07), T, .012); g.box((-w + .1, .14, .068), (-.12, .95, .08), F, .008); g.box((-w + .1, 1.08, .068), (-.12, h - .12, .08), GR, .01); [g.lathe((-.004, y, -.006), (0, 1, 0), [(0, .018), (.16, .018)], S, 10) for y in (.25, 1.0, 1.75)]
for s, z in ((1, .078), (-1, .0)): g.sweep([(-w + .07, .96, z), (-w + .07, .98, z + s * .06), (-w + .19, .98, z + s * .06)], .012, S, 8)
st.put(g, 'Pivot_SideDoor', 'Partition', (SX[1], 0, P0))

# ---------- 狀態燈：形狀各不相同，兩面都看得到 ----------
LY = 2.76; g = G()
for s, z in ((1, P1), (-1, P0)):
    q = sorted((z - s * .01, z + s * .07)); g.box((4.22, LY - .15, q[0]), (5.78, LY + .15, q[1]), F, .015); q = sorted((z + s * .06, z + s * .074)); [g.box((x - .22, LY - .12, q[0]), (x + .22, LY + .12, q[1]), X, .004) for x in (4.5, 5., 5.5)]
def signs(g, d0, d1, m, which):
    """0 空心圓：待命；1 兩點連成一線：已連線；2 斷開的三角：故障。"""
    for s, z in ((1, P1), (-1, P0)):
        a, b = sorted((z + s * d0, z + s * d1)); x = (4.5, 5., 5.5)[which]
        if which == 0: g.ring((x, LY, a), (0, 0, 1), .048, .082, b - a, m, 36, .002)
        elif which == 1: [g.lathe((x + k * .12, LY, a), (0, 0, 1), [(0, .055), (b - a, .055)], m, 28) for k in (-1, 1)]; g.box((x - .09, LY - .019, a + .001), (x + .09, LY + .019, b - .001), m, 0)
        else: g.extrude([(x - .115, LY - .085), (x - .018, LY - .085), (x + .012, LY - .02), (x - .022, LY + .02), (x - .005, LY + .098)], a, b, m, 'z'); g.extrude([(x + .115, LY - .085), (x + .022, LY - .085), (x + .052, LY - .015), (x + .018, LY + .025), (x + .03, LY + .055)], a, b, m, 'z')
for k in range(3): signs(g, .072, .0765, 'P_Off', k)
st.put(g, 'Lamp_Housing', 'Partition')
for k, (n, m) in enumerate((('Lamp_Standby', 'M_LampStandby'), ('Lamp_Linked', 'M_LampLinked'), ('Lamp_Fault', 'M_LampFault'))): g = G(); signs(g, .074, .086, m, k); st.put(g, n, 'Partition')

# ---------- 機體工位：正面朝玻璃，原點為站立點 ----------
def station(w, h, heavy):
    g = G(); t = .1 if heavy else .075; zb = -.92
    for s in (-1, 1):
        g.box((s * w - t, 0, zb), (s * w + t, h, zb + .18), F, .015, 'b'); g.box((s * w - t - .04, 0, zb - .02), (s * w + t + .04, .12, zb + .24), I, .012, 'b'); a, b = sorted((s * (w - .02), s * (w + .1))); g.box((a, 0, zb + .24), (b, .07, .3), Y if heavy else GR, .012, 'b')
        g.box((s * w - .045, 1.2, zb + .16), (s * w + .045, 1.29, -.12), T, .01); g.box((s * w - .062, 1.04, -.16), (s * w + .062, 1.5, -.05), 'P_Pad', .02)   # 扶臂末端的直立軟墊，臂帶綁在這裡
        if heavy: g.sweep([(s * w, .72, zb + .17), (s * w, 1.2, -.3)], .032, S, 10); g.lathe((s * w, .5, zb + .26), (0, 1, 0), [(0, .06), (.42, .06)], GR, 14); g.lathe((s * w, .92, zb + .26), (0, 1, 0), [(0, .03), (.24, .03)], S, 10)
    g.box((-w + t - .01, .45, zb + .05), (w - t + .01, h - .2, zb + .11), GR, .012); g.box((-w + t - .01, .1, zb + .04), (w - t + .01, .46, zb + .13), F, .012)
    g.box((-w - t - .04, h - .22, zb - .02), (w + t + .04, h, zb + .34), T, .02); g.box((-w * .6, h - .18, zb + .335), (w * .6, h - .05, zb + .35), C, .006); g.box((-.05 * (1 + heavy), h - .16, zb + .349), (.05 * (1 + heavy), h - .07, zb + .353), F, 0)
    if heavy: [g.box((x - .05, .5, zb + .1), (x + .05, h - .24, zb + .15), T, .01) for x in (-w + .24, w - .24)]; g.box((-w - .02, h, zb + .02), (w + .02, h + .07, zb + .24), F, .012)
    for x in ((-.2, .2) if heavy else (0,)): g.lathe((x, h + (.07 if heavy else 0) - .01, zb + .13), (0, 1, 0), [(0, .07), (.05, .07), (.06, .045), (.13, .045)], I, 16)
    return g
st.empty('Dock_Light', 'Docks', LB); st.empty('Dock_Heavy', 'Docks', HB)
st.put(station(.64, 2.4, 0), 'Station_Light', 'Hangar', LB); st.put(station(.82, 2.55, 1), 'Station_Heavy', 'Hangar', HB)
def band():
    """橘色短臂帶：原點在綁點中心，帶扣朝 +Z。"""
    g = G(); a, b, h, t = .07, .062, .075, .014
    for p, q in (((-a - t, -h, b), (a + t, h, b + t)), ((-a - t, -h, -b - t), (a + t, h, -b)), ((-a - t, -h, -b), (-a, h, b)), ((a, -h, -b), (a + t, h, b))): g.box(p, q, 'P_Band', 0)
    g.box((-.035, -.05, b + t), (.035, .05, b + t + .01), S, .003); g.add([V((.0, -h, b + t + .002)), V((.045, -h - .09, b + t + .012)), V((.075, -h - .075, b + t + .012)), V((.05, -h, b + t + .002)), V((.0, -h, b + t - .004)), V((.045, -h - .09, b + t + .006)), V((.075, -h - .075, b + t + .006)), V((.05, -h, b + t - .004))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'P_Band'); return g
b0 = None
for n, q, w in (('Light', LB, .64), ('Heavy', HB, .82)):
    e = st.empty('Bands_' + n, 'Docks', q)
    for s, k in ((-1, 'L'), (1, 'R')):
        if not b0: b0 = st.put(band(), f'Band_{n}_{k}', e, (s * w, 1.3, -.105))
        else: st.inst(f'Band_{n}_{k}', b0, e, (s * w, 1.3, -.105))
# 工單夾：立在兩個工位中間
g = G(); g.lathe((0, 0, 0), (0, 1, 0), [(0, .17), (.02, .17), (.035, .05)], I, 24); g.lathe((0, .03, 0), (0, 1, 0), [(0, .018), (1.28, .018)], S, 10); g.T = tr(0, 1.47, .03) @ rot('X', -9)
g.box((-.24, -.33, -.012), (.24, .33, .008), 'P_YellowDull', .005); g.box((-.12, .27, .006), (.12, .36, .03), S, .006); g.lathe((-.09, .35, .02), (1, 0, 0), [(0, .014), (.18, .014)], B, 10); g.box((-.05, -.05, -.05), (.05, .05, -.01), I, .006); st.put(g, 'WorkOrder_Stand', 'Hangar', (5, 0, 2.35))
g = G(); g.quad([(-.2, -.3, 0), (.2, -.3, 0), (.2, .27, 0), (-.2, .27, 0)], 'M_WorkOrder'); wo = st.put(g, 'WorkOrder_Sheet', 'Hangar', (5, 0, 2.35)); wo.location = conv(tuple(V((5, 0, 2.35)) + (tr(0, 1.47, .03) @ rot('X', -9)) @ V((0, 0, .0105)))); wo.rotation_euler = (math.radians(-9), 0, 0)
for l in wo.data.loops: v = wo.data.vertices[l.vertex_index].co; wo.data.uv_layers['UVMap'].data[l.index].uv = ((v.x + .2) / .4, (v.z + .3) / .57)

# ---------- 連線線纜：椅後 → 中繼櫃 → 高架線槽 → 斷線桿 → 西牆線槽 → 機庫 → 兩個工位 ----------
TY, TW = 2.66, .16; sock = (5, .125, 9.297); zc = CO[2]
g = G()
def tray(p, q):
    x0, x1 = sorted((p[0], q[0])); z0, z1 = sorted((p[1], q[1])); ax = x1 - x0 > z1 - z0; k = TW / 2
    if ax: g.box((x0, TY - .03, z0 - k), (x1, TY - .018, z0 + k), GR, 0); [g.box((x0, TY - .03, z0 + s * k - .006), (x1, TY + .05, z0 + s * k + .006), GR, 0) for s in (-1, 1)]
    else: g.box((x0 - k, TY - .03, z0), (x0 + k, TY - .018, z1), GR, 0); [g.box((x0 + s * k - .006, TY - .03, z0), (x0 + s * k + .006, TY + .05, z1), GR, 0) for s in (-1, 1)]
xm = CO[0] - .19; tray((3.98, 10.5), (xm - .08, 10.5)); tray((xm, 10.42), (xm, zc - .08)); tray((xm - .08, zc), (.0, zc)); [g.box((x - .02, UH - .02, 10.4), (x + .02, TY - .03, 10.6), I, 0) for x in (3.8, 3.95)]; g.lathe((xm, .9, zc), (0, 1, 0), [(0, .03), (TY - .92, .03)], GR, 14); g.box((.0, TY - .16, zc - .03), (.22, TY - .03, zc + .03), I, .006)
# 西牆線槽：開口槽，看得到裡面的線；沿牆貼地坪上方，不進走道
g.box((0, .36, .3), (.02, .62, P0 - .3), GR, 0); g.box((0, .36, P1), (.02, .62, 8.6), GR, 0)
for z0, z1 in ((.62, P0 - .3), (P1, 8.3)): g.box((.02, .36, z0), (.13, .375, z1), GR, 0); g.box((.118, .375, z0), (.13, .43, z1), GR, 0)
st.put(g, 'Cable_Trays', 'Walls')
g = G(); r = .021; loop = [(.138 + .056 * i / 48, 1.5 + .262 * math.sin(a), 7.75 + .262 * math.cos(a)) for i, a in enumerate(np.linspace(0, math.tau * 3, 49))]
def cab(p, rr=r): pipe(g, p, rr, 'P_Cable', n=10)
cab([sock, (5, .1, 9.5), (5, .1, 9.68), (5, .25, 9.72), (5, .25, UZ - .05)], .024); cab([(3.86, UH - .02, 10.5), (3.86, TY, 10.5), (xm, TY, 10.5), (xm, TY, zc + .02), (xm, TY - .06, zc)]); cab([(xm - .02, TY - .02, zc), (.09, TY, zc), (.09, 1.5, zc), (.09, 1.5, 8.2), (.14, 1.5, 8.02)])
g.sweep(loop, r, 'P_Cable', 8); cab([(.14, 1.5, 8.02), (.09, 1.25, 8.12), (.075, .41, 8.12), (.075, .41, P0 - .45), (.075, .41, .68), (.075, 2.83, .68), (.075, 2.83, 2.0), (3.45, 2.83, 2.0), (3.45, 2.5, 1.76)], .026); cab([(3.4, 2.83, 2.0), (6.35, 2.83, 2.0), (6.35, 2.7, 1.76)], .026); cab([(6.3, 2.83, 2.0), (6.75, 2.83, 2.0), (6.75, 2.7, 1.76)], .026)
for p, d in (*[((x, 2.83, 2.0), (1, 0, 0)) for x in (1.2, 2.6, 4.4, 5.6)], ((5, .1, 9.56), (0, 0, 1)), ((.075, .41, 7.2), (0, 0, 1)), ((.075, .41, 5.6), (0, 0, 1)), ((.075, .41, 3.2), (0, 0, 1))): g.ring(p, d, r * .9, r * 1.6, .1, Y, 14, .003)   # 同一條線的黃色標記
st.put(g, 'Cable_Link', 'Watch')
g = G()   # 捲線架與夾線扣
g.lathe((0, 1.5, 7.75), (1, 0, 0), [(0, .13), (.02, .24), (.1, .24)], I, 28); g.lathe((.1, 1.5, 7.75), (1, 0, 0), [(0, .235), (.11, .235)], F, 32); g.ring((.215, 1.5, 7.75), (1, 0, 0), .305, .345, .02, T, 40, .004); g.ring((.1, 1.5, 7.75), (1, 0, 0), .23, .345, .012, T, 40, .002); g.lathe((.2, 1.5, 7.75), (1, 0, 0), [(0, .06), (.06, .05)], I, 18); [g.extrude([(7.75 + .05 * math.cos(q) - .016 * math.sin(q), 1.5 + .05 * math.sin(q) + .016 * math.cos(q)), (7.75 + .31 * math.cos(q) - .016 * math.sin(q), 1.5 + .31 * math.sin(q) + .016 * math.cos(q)), (7.75 + .31 * math.cos(q) + .016 * math.sin(q), 1.5 + .31 * math.sin(q) - .016 * math.cos(q)), (7.75 + .05 * math.cos(q) + .016 * math.sin(q), 1.5 + .05 * math.sin(q) - .016 * math.cos(q))], .217, .233, T, 'x') for q in np.arange(5) * math.tau / 5 + .3]; [g.box((0, 1.5 + s * .3 - .03, 7.7), (.1, 1.5 + s * .3 + .03, 7.8), I, .005) for s in (-1, 1)]
for z in np.arange(5.5, 8.0, .62): g.box((.03, .395, z - .025), (.112, .44, z + .025), 'P_YellowDull', .004)
for z in np.arange(1.0, 4.5, .7): g.box((.03, .395, z - .025), (.112, .44, z + .025), 'P_YellowDull', .004)
[g.box((0, y - .025, .64), (.11, y + .025, .72), 'P_YellowDull', .004) for y in (1.0, 1.7, 2.4)]; [g.box((0, y - .025, zc - .04), (.12, y + .025, zc + .04), 'P_YellowDull', .004) for y in (1.85, 2.3)]
st.put(g, 'Cable_ReelClips', 'Walls')

# ---------- 機庫：橫樑、充能櫃、料架 ----------
g = G(); g.box((0, 2.72, 1.76), (W, 2.74, 1.94), F, 0); g.box((0, 2.92, 1.76), (W, 2.94, 1.94), F, 0); g.box((0, 2.73, 1.84), (W, 2.93, 1.86), F, 0); [g.box((x, 2.5, 1.74), (x + .1, 2.96, 1.96), I, .01) for x in (0, W - .1)]
g.box((8.0, 2.62, 1.74), (8.36, 2.72, 1.96), Y, .012); g.box((8.06, 2.36, 1.76), (8.3, 2.62, 1.94), GR, .02); g.sweep([(8.18, 2.36, 1.85), (8.18, 2.12, 1.85)], .008, S, 6); a = np.linspace(1.4, -3.2, 13); g.sweep([(8.18 + .05 * math.cos(q), 2.05 + .05 * math.sin(q), 1.85) for q in a], .012, I, 8)
[g.box((x - .02, 2.78, 1.86), (x + .02, 2.8, 2.03), I, 0) for x in (.8, 1.9, 3.0, 4.0, 5.0, 6.0)]; st.put(g, 'Hangar_Beam', 'Hangar')
g = G()
for i, z in enumerate((1.0, 1.75, 2.5)):
    g.box((.14, .08, z), (.55, 1.9, z + .72), F if i != 1 else T, .015); g.box((.545, .2, z + .06), (.565, 1.8, z + .66), GR if i == 1 else T, .01); g.T = tr(.565, 0, z + .36) @ rot('Y', 90); louvre(g, -.2, .3, .2, .7, 0, 5, d=.03); g.box((-.2, 1.3, 0), (.2, 1.6, .008), X, .002); g.sweep([(.24, .95, 0), (.24, .96, .04), (.24, 1.14, .04), (.24, 1.15, 0)], .009, S, 6); home(g)
g.box((.12, 0, .98), (.57, .08, 3.24), I, .01, 'b'); st.put(g, 'Hangar_Cabinets', 'Hangar')
def ry(x, z, a): return tr(x, 0, z) @ rot('Y', a)
g = G(); g.T = ry(W - .02, 2.0, -90); life.shelf(g, 2.1, (.12, .7, 1.28), .42)
for x, y, f in ((-.7, .14, lambda q: life.crate(q, .5, .3, .34, full=I)), (0, .14, lambda q: life.crate(q, .5, .34, .34, 'P_TealLight', S)), (.68, .14, life.toolbox), (-.66, .72, lambda q: life.gear(q, .14)), (-.05, .72, lambda q: life.coil(q, .17, GR)), (.62, .72, lambda q: life.crate(q, .46, .24, .32, GR, 'P_Rust')), (-.6, 1.3, lambda q: life.jerry(q, 'P_Denim')), (.1, 1.3, lambda q: life.crate(q, .5, .26, .32, 'P_TealLight')), (.7, 1.3, life.bucket)):
    with A(g, x, .22, 0, y + (.14 if f.__code__.co_names[-1:] == ('gear',) else 0)): f(g)
home(g); g.T = ry(8.5, .3, 0); life.crate(g, .62, .42, .42, 'P_TealLight', 'P_Cloth'); g.T = ry(7.75, .3, 0) ; life.crate(g, .5, .36, .4, GR); g.T = ry(8.45, .3, 6) @ tr(0, .43, 0); life.crate(g, .5, .3, .36); g.T = ry(1.0, .32, 0); life.jerry(g); g.T = ry(1.45, .32, 14); life.jerry(g, GR); g.T = ry(2.2, .3, 0); life.bucket(g); g.T = ry(2.6, .16, 0); life.broom(g); home(g)
st.put(g, 'Hangar_Stores', 'Hangar')
g = G()   # 高處管線：整塊化，壓在頭肩之上
pipe(g, [(W - .14, 3.3, .3), (W - .14, 3.3, P0 - .3)], .07, 'P_Slate', n=14); pipe(g, [(.3, 3.4, .16), (DX[0] - .5, 3.4, .16)], .06, 'P_Slate', n=14); pipe(g, [(DX[1] + .5, 3.4, .16), (W - .3, 3.4, .16)], .06, 'P_Slate', n=14); g.lathe((W - .16, .9, 3.4), (0, 1, 0), [(0, .075), (.42, .075), (.48, .03), (.54, .03)], 'P_RedDull', 16); g.box((W - .1, 1.1, 3.35), (W, 1.2, 3.45), I, .004); st.put(g, 'Hangar_Pipes', 'Hangar')

# ---------- 值守室：椅後中繼櫃 ----------
g = G(); x0, x1 = UX; g.box((x0, 0, UZ), (x1, UH, D), T, .03, 'bs'); g.box((x0 - .02, UH - .06, UZ - .03), (x1 + .02, UH + .02, D), F, .015, 's'); g.box((x0 - .02, 0, UZ - .03), (x1 + .02, .14, D), F, .015, 'bs')
g.box((x0 + .06, .5, UZ - .035), (x1 - .06, UH - .1, UZ), 'M_BackWhite', .018)   # 頭後的一整塊舊白：面上不放線條或零件
g.box((4.78, .16, UZ - .05), (5.22, .4, UZ), I, .012); g.ring((5, .25, UZ - .075), (0, 0, 1), .027, .055, .03, S, 18, .004)
g.T = tr(x0, 0, 11.35) @ rot('Y', -90); louvre(g, -.3, .25, .3, .62, 0, 6, d=.03)
g.T = tr(x1, 0, 10.95) @ rot('Y', 90); [door(g, a, .24, a + .84, 2.2, 0, GR, hinge=h, inset=False) for a, h in ((-.92, 0), (-.04, 1))]; home(g)
g.box((4.4, UH + .02, 10.9), (5.0, UH + .3, 11.5), 'P_YellowDull', .012); g.box((5.2, UH + .02, 11.0), (5.75, UH + .24, 11.45), GR, .012); g.box((3.76, UH + .015, 10.38), (4.02, UH + .07, 10.62), I, .008); st.put(g, 'Watch_RelayUnit', 'Watch')

# ---------- 手動斷線桿：面向 +X，也就是主角這一側 ----------
co = st.empty('Cutoff', 'Watch', CO, ry=90); g = G()
g.box((-.25, .06, -.2), (.25, .86, .2), T, .015); g.box((-.28, 0, -.23), (.28, .07, .23), F, .012, 'b'); g.extrude([(-.22, .85), (.23, .85), (.23, .93), (-.22, 1.0)], -.28, .28, C, 'x', .01); g.box((-.19, .16, .198), (.19, .74, .212), GR, .008); screws(g, [(a, b, .212) for a in (-.15, .15) for b in (.2, .7)], .012)
[g.extrude([(.16 * math.cos(q), .955 + .16 * math.sin(q)) for q in np.linspace(math.radians(-8), math.radians(188), 13)], k - .008, k + .008, F, 'x') for k in (-.055, .055)]; g.lathe((-.09, .985, 0), (1, 0, 0), [(0, .03), (.18, .03)], S, 16)
g.box((-.6, .7, -.17), (-.25, .725, .17), GR, .006); [g.box((-.59, .725, z), (-.27, .755, z + .012), GR, 0) for z in (-.17, .158)]; g.extrude([(-.25, .7), (-.25, .48), (-.5, .7)], -.012, .012, F, 'z')   # 側板：放保溫杯與話筒
st.put(g, 'Cutoff_Console', co)
g = G(); [g.extrude([(-.018, -.02), (.018, -.02), (.014, .3), (-.014, .3)], k - .007, k + .007, S, 'x', .002) for k in (-.036, .036)]; g.lathe((-.05, 0, 0), (1, 0, 0), [(0, .042), (.1, .042)], I, 18); g.lathe((-.15, .31, 0), (1, 0, 0), [(0, .017), (.01, .023), (.29, .023), (.3, .017)], Y, 14); st.put(g, 'Pivot_Cutoff', co, (0, .985, 0)).rotation_euler = (math.radians(-18), 0, 0)
g = G()
with A(g, -.49, -.06, 0, .725): life.thermos(g, 'P_Denim')
with A(g, -.36, .02, 8, .725):   # 舊話筒：平放，捲線垂到櫃側
    g.sweep([(0, .035, -.09), (0, .062, -.055), (0, .066, 0), (0, .062, .055), (0, .035, .09)], [.014, .016, .015, .016, .014], X, 8); [g.lathe((0, 0, z), (0, 1, 0), [(0, .026), (.012, .031), (.03, .028), (.04, .016)], X, 14) for z in (-.095, .095)]
a = np.linspace(0, math.tau * 9, 73); q0, q1 = V((-.36, .745, .12)), V((-.262, .56, .17)); g.sweep([tuple(q0.lerp(q1, q / a[-1]) + V((.011 * math.cos(q), -.1 * math.sin(math.pi * q / a[-1]) * .8, .011 * math.sin(q)))) for q in a], .0035, X, 5); st.put(g, 'Story_ThermosHandset', co)
g = G(); life.stool(g, 'P_YellowDull', .44); g.rbox((-.16, .44, -.125), (.16, .47, .125), .03, 'P_Denim', c=.008); s_ = st.put(g, 'Watch_Stool', 'Watch', (2.42, 0, 9.53))

# ---------- 值守桌與暖白桌燈 ----------
g = G(); x0, x1, z0, z1 = 2.95, 3.68, 10.25, 11.75; g.box((x0, .72, z0), (x1, .76, z1), 'P_YellowDull', .008); [g.box((x, 0, z), (x + .04, .72, z + .04), F, .005, 'b') for x in (x0 + .03, x1 - .07) for z in (z0 + .04, z1 - .08)]; g.box((x0 + .04, .5, z1 - .55), (x1 - .02, .72, z1 - .03), T, .01); g.box((x0 + .032, .55, z1 - .5), (x0 + .045, .68, z1 - .08), GR, .004); g.box((x0 + .02, .62, (z0 + z1) / 2 - .24), (x0 + .034, .635, (z0 + z1) / 2 - .06), S, 0)
g.T = tr(3.22, .76, 11.0) @ rot('Y', 84); [g.box((s * .003, 0, -.11), (s * .16, .012 + .002 * s, .11), 'P_Paper', 0) for s in (-1, 1)]; g.box((-.165, -.0005, -.115), (.165, .004, .115), 'P_Denim', 0); g.T = tr(3.5, .76, 11.45) @ rot('Y', 80); life.books(g, 4); home(g); st.put(g, 'Watch_Desk', 'Watch')
g = G(); g.lathe((0, 0, 0), (0, 1, 0), [(0, .085), (.018, .08), (.028, .03)], F, 24); g.sweep([(0, .02, 0), (0, .3, .03), (-.05, .44, .02), (-.16, .47, 0)], .009, S, 8); st.put(g, 'Lamp_Desk', 'Watch', (3.48, .76, 10.52))
g = G(); g.lathe((0, 0, 0), (0, -1, 0), [(-.02, .02), (0, .035), (.03, .06), (.1, .115), (.1, .108), (.035, .052), (.03, .001)], 'M_DeskLampShade', 28, (True, False)); st.put(g, 'Lamp_Desk_Shade', bpy.data.objects['Lamp_Desk'], (-.17, .48, 0))

# ---------- 值守室四周：沿牆，不進走道 ----------
g = G(); g.T = ry(.02, 10.45, 90); life.shelf(g, 1.7, (.12, .62, 1.12), .4)
for x, y, f in ((-.5, .14, lambda q: life.crate(q, .42, .26, .3, full='P_Cloth')), (.1, .14, life.toolbox), (.58, .14, life.jar), (-.52, .64, life.books), (.05, .64, lambda q: life.coil(q, .15, GR)), (.55, .64, life.lunchbox), (-.45, 1.14, life.radio), (.15, 1.14, lambda q: life.crate(q, .4, .22, .28, 'P_TealLight'))):
    with A(g, x, .21, 0, y): f(g)
home(g); st.put(g, 'Watch_Shelf', 'Watch')
g = G()
for i in range(3): z = 10.0 + i * .5; g.box((W - .48, .06, z), (W - .01, 1.95, z + .48), (T, T, 'P_TealLight')[i], .012); g.T = tr(W - .48, 0, z + .24) @ rot('Y', -90); door(g, -.2, .14, .2, 1.87, 0, (T, T, 'P_TealLight')[i], inset=False, t=.02); [g.box((-.1, y, .02), (.1, y + .018, .026), X, 0) for y in (1.6, 1.65, 1.7)]; home(g)
g.box((W - .47, 0, 10.02), (W - .02, .07, 11.46), F, .006, 'b'); st.put(g, 'Watch_Lockers', 'Watch')
g = G(); life.glow(); g.T = ry(7.75, D - .02, 180); 
with A(g, 0, .0): life.tea(g)
g.T = ry(6.85, D - .02, 180); 
with A(g, 0, 0, 0, 1.7): life.rail(g, .7, 4)
with A(g, .12, .04, 0, 1.7): life.cloth(g)
with A(g, -.18, .05, 0, .78): life.coat(g, 'P_Denim')
home(g); st.put(g, 'Watch_Rest', 'Watch')
g = G(); g.T = tr(W, 1.18, 5.95) @ rot('Y', -90); life.board(g, .9, .7, 6); home(g); st.put(g, 'Watch_Board', 'Watch')

# ---------- 可拆屋頂 ----------
g = G(); g.box((-TH, H, -TH), (W + TH, H + .2, D + TH), 'P_Concrete', .03); [g.box((0, H - .22, z - .09), (W, H, z + .09), 'P_Slate', .012, 'tew') for z in (3.3, 6.6, 8.2, 9.8, 11.3)]; st.put(g, 'Roof_Slab', 'Roof')
from parts import lamp
g0 = lamp(2.2, 'M_TubeCool', .55); l0 = st.put(g0, 'Roof_Tube_1', 'Roof', (2.9, 3.14, 4.0)); st.inst('Roof_Tube_2', l0, 'Roof', (7.1, 3.14, 4.0))

# ---------- 接點 ----------
st.empty('Dock_Chair', 'Docks', CH); st.empty('Socket_ChairCable', 'Docks', sock); st.empty('Anchor_Guard', 'Docks', GD, ry=100); st.empty('Anchor_Visitor', 'Docks', (5.95, 0, 8.75), ry=-105)
st.empty('Dock_Next', 'Docks', (W, 0, 8.5), ry=90); st.empty('Dock_Outside', 'Docks', (5, 0, -TH), ry=180); st.empty('Anchor_CableReel', 'Docks', (.2, 1.5, 7.75), ry=90)
st.fixmats = ('P_Grey', 'P_YellowDull', 'P_TealLight')
L = [[0, 0, .6, 4.88], [0, 5.12, .4, 3.3], [0, 8.5, .24, .5], [0, 9.5, .45, 2.5], [2.2, 8.4, .55, 1.0], [2.2, 8.9, .5, 1.0], [2.9, 10.2, .8, 1.8], [9.45, 0, .55, 4.4], [9.84, 6.4, .16, 3.0], [9.45, 9.9, .55, 2.1], [6.3, 11.4, 3.2, .6], [0, 0, 3.2, .6], [6.8, 0, 3.2, .6], [3.0, 0, 4., .25], [2.6, 1.55, 1.75, 1.4], [5.6, 1.55, 1.9, 1.4], [4.7, 2.1, .6, .5], [4.7, 9.25, .6, .6], [0, 1.7, 10, .3], [9.68, 0, .32, 12], [0, 11.9, 10, .1], [8.4, 4.8, 1.4, .4], [4.2, 5.1, 1.6, .15], [0, 4.5, .35, .4], [2, 4.8, 6, .4]]
st.field['low'] += L; st.spec['field'] = st.field
st.spec['pivots'] = [dict(node='Pivot_Cutoff', axis=[0, 0, 1], local_axis='+X', at=[CO[0], .985, CO[2]], rest_deg=-18, range_deg=[-18, 72], note='繞本地 +X；正值把握桿往 +X（主角側）拉下，72 為斷線'),
    dict(node='Pivot_SideDoor', axis=[0, 1, 0], local_axis='+Y', at=[SX[1], 0, P0], rest_deg=0, range_deg=[0, -90], note='負值向機庫側開'),
    *[dict(node=n, at=list(p), facing=f) for n, p, f in (('Dock_Chair', CH, '-Z'), ('Dock_Light', LB, '+Z'), ('Dock_Heavy', HB, '+Z'), ('Anchor_Guard', GD, '本地 +Z 朝主角'), ('Anchor_Visitor', (5.95, 0, 8.75), '本地 +Z 朝主角'), ('Socket_ChairCable', sock, '線纜往 +Z'), ('Dock_Next', (W, 0, 8.5), '+X 通往下一間'), ('Dock_Outside', (5, 0, -TH), '-Z 通往室外'), ('Anchor_CableReel', (.2, 1.5, 7.75), '+X'))]]
st.spec['moves'] = [dict(name='機庫門全開', node='Move_HangarDoor', set={'HangarDoor_Leaf_1': [0, 2.7, 0], 'HangarDoor_Leaf_2': [0, 1.8, 0], 'HangarDoor_Leaf_3': [0, .9, 0]}, rects=[], clear=2.69, note='三片疊收；依開啟比例 k 0–1 各自上移 2.7k、1.8k、0.9k。Move_HangarDoor 是共同父節點，本身不必移動'),
    dict(name='入口滑門全開', node='Move_EntryDoor', set={'Move_EntryDoor': [0, 0, -1.32]}, rects=[], clear=2.2, note='沿 −Z 滑開 1.32 m')]
st.spec['toggles'] = {'Roof': '整組屋頂', 'Glass_Divider': '玻璃與舊痕（Glass_Marks 為子節點）', 'Bands_Light': '選中輕型機的兩條臂帶', 'Bands_Heavy': '選中重型機的兩條臂帶', 'Lamp_Standby': '空心圓', 'Lamp_Linked': '兩點連成一線', 'Lamp_Fault': '斷開的三角', 'Cable_Link': '整條連線線纜', 'WorkOrder_Sheet': '工單紙，材質 M_WorkOrder，UV 0–1 滿版'}
st.spec['clear'] = dict(chair_side_min=1.2, door=dict(hangar=[DX[1] - DX[0], DH], entry=[EZ[1] - EZ[0], EH], side=[SX[1] - SX[0], SH]), glass=dict(x=list(GX), y=list(GY), z=ZP), wall_height=H)
st.spec['operator_fit'] = dict(note='原檔未改。Linked 動作自帶座椅與面罩，直接放在 Dock_Chair 會和連線椅重疊；以下是疊加在動畫之後的建議修正',
    hide_operator=['Seat • liner', 'Seat • shell', 'Seat • bracket', 'Seat • status'], hide_chair=['Headset'], root=dict(at=[5, .14, 8.2], ry=180, offset_from_dock=[0, .14, -.2]),
    bones=[['Spine', 'X', -28], ['Neck', 'X', 28], ['LeftLeg', 'X', -20], ['RightLeg', 'X', -20], ['LeftFoot', 'X', 20], ['RightFoot', 'X', 20], ['LeftArm', 'X', 43.2], ['LeftArm', 'Z', 23.8], ['LeftForeArm', 'X', 5.1], ['LeftForeArm', 'Y', 10.8], ['LeftHand', 'X', -19.4], ['RightArm', 'X', 43.7], ['RightArm', 'Z', -22.5], ['RightForeArm', 'X', 1.4], ['RightForeArm', 'Y', -13.5], ['RightHand', 'X', -16.5]], axes='角色根節點座標軸，角度為度，依列出順序疊加')
st.export('linkroom.glb', [st.root]); st.finish()
