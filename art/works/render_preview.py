import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
v = View(__file__, ['works.glb']); v.world('#8fa9bd', 1.1); v.light('SUN', (-30, 26, 34), (0, 0, 16), '#ffe2b8', 7, angle=.01); a = dict(shape='RECTANGLE')
for x in (7, 21, 35, 49): v.light('AREA', (x, 6.6, -.2), (x, 2, 12), '#a9c0d0', 420, size=9, size_y=3, **a); v.light('AREA', (x, 6.6, 42.2), (x, 2, 30), '#a9c0d0', 300, size=9, size_y=3, **a)
for z in (7, 21, 35): v.light('AREA', (-.2, 6.6, z), (12, 2, z), '#b9c6cc', 420, size=9, size_y=3, **a)
for z in (6, 24.5, 31, 38):
    for x in (7, 21, 35, 49): w = (x, z) in ((7, 24.5), (21, 31)); v.light('AREA', (x, 6.5, z), (x, 0, z), '#ffc88a' if w else '#dfecff', 190 if w else 150, size=8, size_y=.4, **a)
v.light('AREA', (59.2, 4.1, 35), (59.2, 0, 35), '#ffd9a0', 160, size=2, size_y=1.6, **a); up = dict(set=None)
def lift(k): return lambda: (setattr(bpy.data.objects['Move_Shutter'], 'location', C((28, k, 12))), setattr(bpy.data.objects['Scale_Cables'], 'scale', (1, 1, .02 if k else 1)))
k = dict(w=1600, h=900, n=80)
v.shoot({'entry': dict(at=(7, 1.65, 35), to=(22.5, 2.3, 17), f=22, **k), 'entry_north': dict(at=(7, 1.65, 35), to=(7, 2.3, 0), f=22, **k), 'press': dict(at=(16.4, 1.75, 27.2), to=(23, 1.75, 23.4), f=27, **k), 'plan': dict(at=(28, 80, 21), to=(28, 0, 21), o=62, w=1600, h=1160, n=48, hide=('Roof', 'Overhead'), key=.2), 'shutter': dict(at=(17.5, 1.65, 12), to=(28, 2.4, 11), f=22, **k), 'shutter_up': dict(at=(17.5, 1.65, 12), to=(28, 2.4, 11), f=22, pre=lift(5.3), post=lift(0), **k), 'lathe': dict(at=(15.2, 1.7, 25.6), to=(13.9, 1.6, 21), f=26, **k), 'cradle': dict(at=(44.2, 1.7, 13.6), to=(45, 1.6, 17.5), f=30, **k), 'exit': dict(at=(42, 1.65, 31), to=(57, 2., 35.4), f=24, **k), 'south': dict(at=(29, 1.65, 34), to=(28, 1.9, 25), f=22, **k), 'high': dict(at=(3, 8.2, 40), to=(30, 1.5, 15), f=20, hide=('Roof',), **k)}, key=.16)
