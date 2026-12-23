import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
A, B_, C_ = 'rescue_LinkPlug.glb', 'rescue_TowReel.glb', 'rescue_RescueCase.glb'; v = View(__file__, [A, B_, C_]); v.move(A, (-.36, .021, .1), 32); v.move(B_, (-.14, .336, -.06), 22); v.move(C_, (.3, 0, 0), -14); v.studio(.55)
def rx(n, a, d=None):
    q = bpy.data.objects[n]; q.rotation_mode = 'XYZ'; q.rotation_euler = (math.radians(a), 0, 0)
    if d: q.location = C(d)
z0 = tuple(bpy.data.objects['Socket'].location); pull = lambda k: (lambda: setattr(bpy.data.objects['Socket'], 'location', Vector((z0[0], z0[1] + k, z0[2])))); k = dict(w=1400, h=1000, n=70)
def opened(): rx('Pivot_Lid', -100); rx('Pivot_Clasp_L', 115); rx('Pivot_Clasp_R', 115)
def closed(): rx('Pivot_Lid', 0); rx('Pivot_Clasp_L', 0); rx('Pivot_Clasp_R', 0)
v.shoot({'overview': dict(at=(-.12, .62, 1.35), to=(.05, .13, 0), f=46, pre=pull(.085), **k), 'plug': dict(at=(-.62, .2, .38), to=(-.385, .02, .075), f=46, pre=pull(.06), **k), 'reel': dict(at=(-.02, .4, .5), to=(-.14, .17, -.05), f=42, **k), 'case': dict(at=(.12, .36, .52), to=(.29, .1, .04), f=36, **k), 'case_open': dict(at=(.0, .55, .62), to=(.31, .13, -.02), f=34, pre=opened, post=closed, **k)}, key=.13)
