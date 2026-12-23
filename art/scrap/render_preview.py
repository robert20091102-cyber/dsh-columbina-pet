import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
v = View(__file__, ['scrap.glb']); v.world('#e6e4dc', .95, '#a9c0cf'); v.light('SUN', (-22, 34, 30), (0, 0, 0), '#fff3e0', 6.5, angle=.01); v.fog = ((.86, .85, .82), 45, 170, .62)
def south(on):
    def f():
        d = 26.5 if on else 0; q = bpy.data.objects; q['Move_Load'].location = C((31, 0, 11.5 + d)); q['Slide_Guard_N'].location = C((0, 0, -6. if on else -6.5)); q['Slide_Guard_S'].location = C((0, 0, 6. if on else 6.5))
    return f
k = dict(w=1600, h=900, n=72); pl = dict(at=(31, 90, 25), to=(31, 0, 25), o=72, w=1600, h=1290, n=48, hide=('Crane',), nofog=1, key=.24)
v.shoot({'entry': dict(at=(10, 1.65, 43), to=(26, 4.0, 14), f=21, **k), 'load': dict(at=(20.6, 1.7, 20.6), to=(29.5, 2.1, 12.5), f=23, **k), 'bale': dict(at=(11.6, 1.6, 31.4), to=(9.6, 1.5, 27), f=30, key=.13, **k), 'plan': pl, 'plan_south': dict(pl, pre=south(1), post=south(0)), 'middle': dict(at=(2.5, 1.65, 30), to=(40, 2.2, 28.6), f=22, **k), 'south_pos': dict(at=(14, 1.65, 46), to=(30, 2.6, 34), f=22, pre=south(1), post=south(0), **k), 'scale': dict(at=(58.5, 1.65, 19), to=(47, 1.8, 8), f=22, **k), 'tray': dict(at=(17.6, 1.7, 17.2), to=(21, .7, 13.4), f=30, **k), 'high': dict(at=(4, 13, 52), to=(32, 1.5, 18), f=22, **k)}, key=.24)
