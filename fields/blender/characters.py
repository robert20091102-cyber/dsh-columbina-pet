"""角色替身：同一副骨架、各自外形，動作只做一次共用。手腕、武器、靴子刻意用亮色，低視角也讀得到。"""
import math
import bpy
from mathutils import Matrix, Vector
from kit import Mesh, hexc, rot, tr, shade

TEAL, TEAL_D = '#27c7b8', '#137f7c'
SKIN, WHITE, INK = '#f0c9a8', '#eef0ec', '#20262f'

# 骨架（遊戲座標，面朝 -z）：名稱 → (頭, 尾, 父)
BONES = {
    'root': ((0, 0, 0), (0, .2, 0), None), 'hips': ((0, .92, 0), (0, 1.02, 0), 'root'), 'spine': ((0, 1.02, 0), (0, 1.42, 0), 'hips'),
    'head': ((0, 1.46, 0), (0, 1.74, 0), 'spine'),
}
for s, n in ((-1, 'L'), (1, 'R')):
    BONES |= {
        'armU' + n: ((s * .2, 1.38, 0), (s * .22, 1.12, 0), 'spine'), 'armL' + n: ((s * .22, 1.12, 0), (s * .23, .88, 0), 'armU' + n),
        'hand' + n: ((s * .23, .88, 0), (s * .23, .78, 0), 'armL' + n),
        'legU' + n: ((s * .1, .9, 0), (s * .1, .5, 0), 'hips'), 'legL' + n: ((s * .1, .5, 0), (s * .1, .1, 0), 'legU' + n),
        'foot' + n: ((s * .1, .1, 0), (s * .1, .04, -.14), 'legL' + n),
    }

def rig():
    arm = bpy.data.armatures.new('rig'); ob = bpy.data.objects.new('rig', arm); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    c = lambda p: (p[0], -p[2], p[1])
    for n, (h, t, p) in BONES.items():
        b = arm.edit_bones.new(n); b.head, b.tail = c(h), c(t); b.roll = 0
        if p: b.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in ob.pose.bones: b.rotation_mode = 'QUATERNION'
    return ob

def body(m, top, pants, boots, sleeve=None, wrist=WHITE, bulk=1.0, skin=SKIN, gloves=INK, belt=INK):
    sleeve = sleeve or top; k = bulk; m.line = .013
    m.bone = 'hips'; m.box(0, .86, 0, .27 * k, .17, .18 * k, pants); m.box(0, 1.0, 0, .28 * k, .05, .2 * k, belt)
    m.bone = 'spine'; m.box(0, 1.05, 0, .26 * k, .37, .17 * k, top, top=(1.32, 1.12)); m.cyl((0, 1.4, 0), (0, 1.5, 0), .05, skin, n=8)
    for s, n in ((-1, 'L'), (1, 'R')):
        m.bone = 'armU' + n; m.ball(s * .2 * k, 1.37, 0, .075 * k, .075 * k, .075 * k, sleeve, n=8, m=5); m.cyl((s * .2 * k, 1.37, 0), (s * .22, 1.12, 0), .058 * k, sleeve, r1=.05 * k, n=8)
        m.bone = 'armL' + n; m.cyl((s * .22, 1.13, 0), (s * .23, .97, 0), .05 * k, sleeve, r1=.05 * k, n=8); m.cyl((s * .23, .99, 0), (s * .23, .88, 0), .066 * k, wrist, r1=.058 * k, n=8)
        m.bone = 'hand' + n; m.box(s * .23, .77, -.005, .07 * k, .12, .09 * k, gloves)
        m.bone = 'legU' + n; m.cyl((s * .1, .92, 0), (s * .1, .5, 0), .092 * k, pants, r1=.07 * k, n=8)
        m.bone = 'legL' + n; m.cyl((s * .1, .52, 0), (s * .1, .34, 0), .068 * k, pants, r1=.066 * k, n=8); m.cyl((s * .1, .37, 0), (s * .1, .07, 0), .083 * k, boots, r1=.07 * k, n=8)
        m.bone = 'foot' + n; m.box(s * .1, 0, -.045, .12 * k, .1, .27 * k, boots, top=(.85, .75))

def head(m, hair, eye='#23404a', skin=SKIN, bangs=True):
    m.bone = 'head'; m.ball(0, 1.61, 0, .125, .15, .13, skin, n=12, m=8)
    if hair: m.ball(0, 1.635, .022, .142, .148, .142, hair, n=12, m=7, lo=.42); m.ball(0, 1.6, .06, .135, .15, .1, hair, n=10, m=6)
    for s in (-1, 1): m.box(s * .05, 1.585, -.122, .028, .052, .02, eye, line=False); m.box(s * .05, 1.642, -.124, .042, .01, .02, INK, line=False)
    if hair and bangs:
        for i in range(5): x = -.095 + i * .0475; m.box(x, 1.655 - .02 * (i % 2), -.112 + abs(x) * .45, .05, .085, .035, hair, top=(1, 1.2), R=rot('Z', -x * 90))

def rin(m):
    body(m, '#f3f5f1', '#24404a', TEAL_D, sleeve='#2a5560', bulk=.92); head(m, '#2c3140')
    m.bone = 'head'; m.box(.0, 1.42, .11, .22, .2, .06, '#2c3140', top=(1.1, 1)); m.box(.1, 1.7, -.02, .06, .05, .12, TEAL)
    m.bone = 'spine'; m.box(0, 1.33, 0, .37, .07, .24, TEAL); m.box(.12, .72, .13, .09, .62, .03, TEAL, top=(.8, 1))
    m.bone = 'handR'; m.cyl((.23, .8, .12), (.23, .84, -.16), .02, INK, n=6); m.box(.23, .8, -.16, .03, .09, .03, TEAL)
    m.box(.23, .835, -.18, .016, .06, .98, '#e9f6f7@m', top=(1, .96), R=tr(0, 0, -.49)); m.box(.23, .826, -.2, .008, .012, .94, TEAL + '@e3', mat='glow', R=tr(0, 0, -.47))
def bastion(m):
    body(m, '#4d5f66@p', '#333f47', '#52707a@p', bulk=1.32); head(m, '#5b4636', bangs=False)
    m.bone = 'head'; m.box(0, 1.5, -.09, .16, .06, .09, '#5b4636'); m.ball(0, 1.66, .01, .16, .13, .16, '#dfe6e2', n=10, m=5, lo=.5); m.box(0, 1.7, -.13, .1, .05, .06, TEAL)
    m.bone = 'spine'; m.box(0, 1.1, -.1, .38, .28, .1, '#dfe6e2', top=(1.15, 1)); m.box(0, 1.2, -.158, .1, .1, .02, TEAL)
    for s in (-1, 1): m.box(s * .31, 1.33, 0, .2, .13, .25, '#dfe6e2', top=(.8, .8))
    m.bone = 'armLL'; m.box(-.34, .5, -.04, .07, 1.16, .78, '#e6ebe7', top=(1, .82)); m.box(-.385, .64, -.04, .03, .86, .14, TEAL); m.box(-.385, 1.0, -.04, .03, .14, .56, TEAL)
def vesper(m):
    body(m, '#2c3a4d', '#222c3a', '#dce3e6', bulk=.98); head(m, '#c9d2da', eye='#1d6d73')
    m.bone = 'head'; m.box(0, 1.2, .13, .12, .5, .07, '#c9d2da', top=(1.6, 1.4))
    m.bone = 'spine'; m.box(0, 1.33, .01, .36, .09, .25, TEAL)
    m.bone = 'hips'
    for s in (-1, 1): m.box(s * .11, .4, .1, .2, .62, .04, '#2c3a4d', top=(.7, 1), R=rot('X', 8)); m.box(s * .11, .4, .124, .2, .05, .045, TEAL, R=rot('X', 8))
    m.bone = 'handR'; m.cyl((.23, .82, .8), (.23, .82, -.95), .019, '#3d4a58', n=6); m.cyl((.23, .82, -.95), (.23, .82, -1.42), .06, '#eef8f8', r1=.004, n=4, smooth=False); m.cyl((.23, .82, -.98), (.23, .82, -.9), .055, TEAL, n=6)
def iris(m):
    body(m, '#f4f4ef', '#4b6d74', '#f4f4ef', sleeve='#dff3ef', bulk=.9); head(m, '#b86a4a', eye='#2a6a52')
    m.bone = 'head'
    for s in (-1, 1): m.ball(s * .15, 1.62, .06, .06, .1, .06, '#b86a4a', n=8, m=5)
    m.box(0, 1.73, -.03, .22, .035, .16, TEAL)
    m.bone = 'spine'; m.box(0, 1.06, .17, .32, .36, .16, TEAL); m.box(0, 1.2, .253, .2, .06, .02, WHITE, line=False); m.box(0, 1.13, .253, .06, .2, .02, WHITE, line=False)
    m.cyl((.13, 1.42, .17), (.13, 1.66, .17), .012, INK, n=5); m.ball(.13, 1.68, .17, .03, .03, .03, '#9ff5e8', n=6, m=4, mat='glow')
    m.bone = 'hips'; m.box(0, .62, -.09, .24, .26, .03, '#dff3ef', top=(.85, 1)); m.box(.17, .84, 0, .07, .13, .14, TEAL_D)
def nyx(m):
    D, P, H = '#2b1f3a', '#4a2f5e', '#f2eff6'
    body(m, D, '#231a30', H, sleeve=P, wrist=H, bulk=.86, skin='#e8d6d8', gloves=H); head(m, '#e9e4f2', eye='#d32a5e', skin='#e8d6d8')
    m.bone = 'head'
    for s in (-1, 1): m.cyl((s * .1, 1.72, .02), (s * .17, 1.92, .1), .035, D, r1=.004, n=5)
    m.box(0, 1.5, -.105, .17, .07, .06, D)
    for i in range(3): m.box((i - 1) * .08, .86 + abs(i - 1) * .1, .13, .07, .7, .04, '#e9e4f2', top=(1.3, 1.2), R=rot('X', 7))
    m.bone = 'spine'; m.box(0, 1.34, .02, .33, .08, .23, '#c22355'); m.box(0, 1.1, -.092, .03, .24, .02, '#c22355', line=False)
    m.bone = 'hips'
    for s in (-1, 1): m.box(s * .13, .52, .08, .12, .46, .03, P, top=(1.3, 1), R=rot('X', 10))
    for s, n in ((-1, 'L'), (1, 'R')):
        m.bone = 'hand' + n; m.cyl((s * .23, .82, .06), (s * .23, .82, -.1), .02, D, n=6); m.box(s * .23, .795, -.12, .018, .06, .56, '#ffffff@m', top=(1, .8), R=tr(0, 0, -.27)); m.box(s * .23, .786, -.14, .008, .012, .54, '#ff3d6e@e3.5', mat='glow', R=tr(0, 0, -.26)); m.box(s * .23, .79, -.12, .06, .07, .03, '#c22355')
def guard(m):
    R, D = '#8b2f35@p', '#33282c@p'
    body(m, D, '#2a2327', '#e8e2d8', sleeve=R, wrist='#f2ece0', bulk=1.12, gloves='#f2ece0'); m.bone = 'head'
    m.ball(0, 1.62, 0, .15, .17, .16, R, n=10, m=7); m.box(0, 1.575, -.13, .2, .065, .07, '#171317'); m.box(0, 1.6, -.17, .15, .018, .01, '#ff6a5a@e3', mat='glow'); m.box(0, 1.76, .0, .04, .07, .22, D)
    m.bone = 'spine'; m.box(0, 1.1, -.09, .34, .27, .09, R, top=(1.15, 1)); m.box(0, 1.08, .14, .26, .3, .1, '#4b3a3e')
    for s in (-1, 1): m.box(s * .27, 1.34, 0, .15, .09, .2, R, top=(.7, .8))
    m.bone = 'handR'; m.cyl((.23, .82, .14), (.23, .82, -.62), .028, '#f2ece0', n=7); m.cyl((.23, .82, -.45), (.23, .82, -.7), .06, D, n=8)
def worker(m):
    body(m, '#c7b48a', '#6c6f5e', '#4a4238', wrist='#c7b48a', gloves='#8d7b5c'); head(m, '#4b3a30', bangs=False)
    m.bone = 'head'; m.ball(0, 1.66, 0, .165, .13, .17, WHITE, n=10, m=5, lo=.5); m.box(0, 1.655, -.13, .24, .02, .14, WHITE)
    m.bone = 'spine'
    for s in (-1, 1): m.box(s * .08, 1.05, -.093, .045, .36, .02, '#f7f7f2', line=False)
    m.box(0, 1.12, 0, .32, .05, .2, '#f7f7f2', line=False)

CHARS = dict(rin=(rin, .97), bastion=(bastion, 1.1), vesper=(vesper, 1.05), iris=(iris, .92), nyx=(nyx, 1.02), guard=(guard, 1.05), worker=(worker, 1.0))

# ---- 動作：度數，rx 正值＝肢體向前擺；脊椎負值＝前傾 ----
REST = {}
def pose(**k): return k
def gait(a, knee, arm, lean, bob, elbow):
    P = []
    for i in range(8):
        t = i / 8 * math.tau; s, c = math.sin(t), math.cos(t); d = {'spine': (lean, 0, -s * 5), 'head': (-lean * .6, 0, s * 4), 'hips@': (0, -bob * abs(s) + bob * .4, 0)}
        for n, g in (('L', s), ('R', -s)):
            sw = c if n == 'L' else -c
            d['legU' + n] = (a * g + a * .12, 0, 0); d['legL' + n] = (-knee * max(.12, sw), 0, 0); d['foot' + n] = (knee * .15 * max(0, -g), 0, 0)
            d['armU' + n] = (-arm * g, 6 if n == 'L' else -6, 0); d['armL' + n] = (elbow + 12 * -g, 0, 0)
        P.append(d)
    return P + [P[0]]
arms = lambda l, r: {'armUL': l[0], 'armLL': l[1], 'armUR': r[0], 'armLR': r[1]}
crouch = lambda k, sp=0: {'hips@': (0, -k * .42, 0), 'legUL': (52 * k + sp, 6, 0), 'legLL': (-88 * k, 0, 0), 'footL': (36 * k - sp, 0, 0), 'legUR': (52 * k - sp, -6, 0), 'legLR': (-88 * k, 0, 0), 'footR': (36 * k + sp, 0, 0)}
KNEEL = {'hips@': (0, -.44, 0), 'legUL': (88, 4, 0), 'legLL': (-88, 0, 0), 'legUR': (-4, 0, 0), 'legLR': (-92, 0, 0), 'footR': (-60, 0, 0)}
CLIPS = {
    'idle': (.75, [{'spine': (-2, 0, 0), **arms(((4, 6, 0), (14, 0, 0)), ((4, -6, 0), (22, 0, 0)))}, {'spine': (-4, 0, 0), 'head': (2, 0, 0), 'hips@': (0, -.012, 0), **arms(((6, 7, 0), (17, 0, 0)), ((6, -7, 0), (25, 0, 0)))}, None]),
    'walk': (.125, gait(26, 38, 20, -4, .03, 22)),
    'run': (.075, gait(46, 82, 42, -16, .06, 74)),
    'guard': (.7, [{**crouch(.35, 10), 'spine': (-8, 0, 18), **arms(((46, 0, -26), (48, 0, 0)), ((18, -8, 0), (50, 0, 0)))}, {**crouch(.38, 10), 'spine': (-10, 0, 18), **arms(((49, 0, -26), (48, 0, 0)), ((18, -8, 0), (52, 0, 0)))}, None]),
    'work': (.28, [{**KNEEL, 'spine': (-24, 0, 0), 'head': (-10, 0, 0), **arms(((58, 0, -8), (34, 0, 0)), ((62, 0, 8), (30, 0, 0)))}, {**KNEEL, 'spine': (-26, 0, 5), 'head': (-12, 0, 4), **arms(((50, 0, -8), (48, 0, 0)), ((70, 0, 8), (18, 0, 0)))}, None]),
    'locked': (.9, [{**KNEEL, 'spine': (-14, 0, 0), 'head': (-16, 0, 0), **arms(((74, 0, -12), (22, 0, 0)), ((74, 0, 12), (22, 0, 0)))}, {**KNEEL, 'spine': (-17, 0, 0), 'head': (-4, 0, 14), **arms(((77, 0, -12), (22, 0, 0)), ((77, 0, 12), (22, 0, 0)))}, None]),
    'strike': (.11, [{**crouch(.25, 14), 'spine': (6, 0, -34), **arms(((30, 20, 0), (40, 0, 0)), ((150, -30, 0), (50, 0, 0)))}, {**crouch(.32, 20), 'spine': (-20, 0, 30), **arms(((-20, 24, 0), (30, 0, 0)), ((78, 20, 0), (6, 0, 0)))}, {**crouch(.32, 20), 'spine': (-26, 0, 44), **arms(((-26, 26, 0), (30, 0, 0)), ((30, 34, 0), (8, 0, 0)))}, {**crouch(.2, 10), 'spine': (-10, 0, 14), **arms(((0, 10, 0), (24, 0, 0)), ((20, 0, 0), (30, 0, 0)))}]),
    'stagger': (.16, [{'spine': (22, 0, 10), 'head': (18, 0, 0), 'hips@': (0, -.08, 0), 'legUL': (-18, 0, 0), 'legLL': (-24, 0, 0), 'legUR': (26, 0, 0), 'legLR': (-30, 0, 0), **arms(((40, 50, 0), (20, 0, 0)), ((20, -60, 0), (30, 0, 0)))}, {**crouch(.5, 16), 'spine': (-30, 0, 0), 'head': (-14, 0, 0), **arms(((40, 14, 0), (40, 0, 0)), ((20, -26, 0), (40, 0, 0)))}, {**crouch(.44, 16), 'spine': (-26, 0, 0), 'head': (-6, 0, 0), **arms(((36, 12, 0), (40, 0, 0)), ((20, -24, 0), (40, 0, 0)))}]),
    # Nyx：雙刃先向外張開再後收，手腕與刀面朝外，起手讀得出來
    'stalk': (.5, [{**crouch(.42, 12), 'spine': (-20, 0, 8), 'head': (12, 0, 0), **arms(((24, 26, 0), (56, 0, 0)), ((24, -26, 0), (56, 0, 0)))}, {**crouch(.48, 12), 'spine': (-23, 0, -6), 'head': (14, 0, 0), **arms(((30, 30, 0), (50, 0, 0)), ((18, -30, 0), (60, 0, 0)))}, None]),
    'windup': (.2, [{**crouch(.45, 14), 'spine': (-14, 0, 0), 'head': (8, 0, 0), **arms(((60, 60, 0), (20, 0, 0)), ((60, -60, 0), (20, 0, 0)))}, {**crouch(.62, 26), 'spine': (-30, 0, 0), 'head': (22, 0, 0), **arms(((30, 96, 0), (12, 0, 0)), ((30, -96, 0), (12, 0, 0)))}, {**crouch(.86, 34), 'spine': (-44, 0, 0), 'head': (34, 0, 0), **arms(((-58, 34, 0), (18, 0, 0)), ((-58, -34, 0), (18, 0, 0)))}, {**crouch(.92, 36), 'spine': (-48, 0, 0), 'head': (38, 0, 0), **arms(((-66, 30, 0), (18, 0, 0)), ((-66, -30, 0), (18, 0, 0)))}]),
    'lunge': (.1, [{'hips@': (0, -.24, 0), 'spine': (-52, 0, 0), 'head': (42, 0, 0), 'legUL': (72, 0, 0), 'legLL': (-60, 0, 0), 'legUR': (-46, 0, 0), 'legLR': (-14, 0, 0), **arms(((128, 10, 0), (4, 0, 0)), ((-50, -24, 0), (10, 0, 0)))}, {'hips@': (0, -.27, 0), 'spine': (-56, 0, 6), 'head': (46, 0, 0), 'legUL': (78, 0, 0), 'legLL': (-56, 0, 0), 'legUR': (-52, 0, 0), 'legLR': (-10, 0, 0), **arms(((134, 6, 0), (2, 0, 0)), ((-56, -20, 0), (10, 0, 0)))}, None]),
    'recover': (.18, [{**crouch(.8, 30), 'spine': (-34, 0, 40), 'head': (20, 0, -20), **arms(((40, -20, 0), (10, 0, 0)), ((70, 30, 0), (10, 0, 0)))}, {**crouch(.6, 24), 'spine': (-26, 0, 20), 'head': (16, 0, -10), **arms(((20, 10, 0), (30, 0, 0)), ((30, -10, 0), (40, 0, 0)))}, {**crouch(.5, 14), 'spine': (-20, 0, 0), 'head': (12, 0, 0), **arms(((24, 26, 0), (50, 0, 0)), ((24, -26, 0), (50, 0, 0)))}]),
}
FPS = 60
def animate(ob):
    ob.animation_data_create()
    for name, (dt, poses) in CLIPS.items():
        act = bpy.data.actions.new(name); ob.animation_data.action = act
        poses = [poses[0] if p is None else p for p in poses]
        for i, p in enumerate(poses):
            fr = round(i * dt * FPS)
            for b in ob.pose.bones:
                if b.name == 'root': continue
                B = b.bone.matrix_local.to_3x3(); rx, ry, rz = p.get(b.name, (0, 0, 0))
                R = Matrix.Rotation(math.radians(rz), 3, 'Z') @ Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rx), 3, 'X')
                b.rotation_quaternion = (B.inverted() @ R @ B).to_quaternion(); b.keyframe_insert('rotation_quaternion', frame=fr)
                if b.name == 'hips':
                    x, y, z = p.get('hips@', (0, 0, 0)); b.location = B.inverted() @ Vector((x, -z, y)); b.keyframe_insert('location', frame=fr)
        act.use_fake_user = True
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    ob.animation_data.action = None

def character(name):
    fn, sc = CHARS[name]; r = rig(); m = Mesh(name); fn(m); m.build(rig=r, smooth_deg=50); r.name = 'rig_' + name; r.scale = (sc,) * 3
    return r
