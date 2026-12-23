import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
v = View(__file__, ['kit.glb', 'kit_assembly_check.glb']); v.move('kit_assembly_check.glb', (-1.2, 0, 30)); v.studio(2.4); v.light('AREA', (-2, 5, 27), (0, .3, 31), '#fff1dc', 900, shape='RECTANGLE', size=3, size_y=3); v.light('AREA', (4, 3, 33), (0, .3, 31), '#b9d0de', 400, shape='RECTANGLE', size=3, size_y=3)
def door(a): return lambda: [setattr(bpy.data.objects[n], 'rotation_mode', 'XYZ') or setattr(bpy.data.objects[n], 'rotation_euler', (0, 0, math.radians(a))) for n in ('Pivot_Door', 'Pivot_Door_Yellow')]
v.shoot({'overview': dict(at=(.72, 3.2, 6.4), to=(.72, .12, .1), f=27, w=1800, h=760, n=60, pre=door(-105)), 'joint': dict(at=(1.6, 1.0, 32.1), to=(.35, .3, 30.6), f=48, n=60), 'detail': dict(at=(3.4, .85, 2.35), to=(3.55, .2, .6), f=38, n=60, pre=door(-105))}, key=.15)
