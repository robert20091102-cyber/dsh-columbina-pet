import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
c = ['hauler_Cargo_Parts.glb', 'hauler_Cargo_Food.glb', 'hauler_Cargo_Scrap.glb']; v = View(__file__, ['hauler.glb'] + c); v.studio(3.4)
def lay(*p):
    def f(): [v.move(a, *(q or ((0, -60, 0), 0))) for a, q in zip(c, p)]
    return f
B = ((0, .94, .78), 0); side = lay(((3.4, 0, 1.6), 24), ((5.6, 0, -.2), 24), ((3.0, 0, -2.4), 24)); k = dict(w=1600, h=900, n=64)
v.shoot({'overview': dict(at=(-3.6, 4.4, -9.4), to=(3.5, .75, 0), f=33, pre=lay(((3.5, 0, .4), 0), ((6.1, 0, .4), 0), ((8.7, 0, .4), 0)), **k), 'truck': dict(at=(-4.2, 1.9, -5.2), to=(-.2, 1.1, -.4), f=34, pre=lay(None, None, None), **k), 'rear': dict(at=(4.4, 2.3, 5.8), to=(.1, 1.0, .3), f=38, pre=lay(None, None, None), **k), 'door': dict(at=(-2.9, 1.7, -3.1), to=(-.9, 1.25, -1.75), f=42, **k), 'parts': dict(at=(4.6, 2.6, 5.0), to=(0, 1.15, .3), f=38, pre=lay(B, None, None), **k), 'food': dict(at=(4.6, 2.6, 5.0), to=(0, 1.15, .3), f=38, pre=lay(None, B, None), **k), 'scrap': dict(at=(4.6, 2.6, 5.0), to=(0, 1.15, .3), f=38, pre=lay(None, None, B), **k)}, key=.14)
