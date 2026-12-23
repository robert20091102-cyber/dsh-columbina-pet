import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
v = View(__file__, ['bench_Reclaimer.glb', 'bench_ServiceRack.glb']); v.move('bench_Reclaimer.glb', (-1.6, 0, 0)); v.move('bench_ServiceRack.glb', (1.6, 0, 0)); r = 2.; v.studio(3.); v.light('AREA', (-3, 4.5, 6), (0, 1, 0), '#fff1dc', 1500, shape='RECTANGLE', size=4, size_y=3)
k = dict(w=1600, h=900, n=64); up = ('Upgrade_SideHopper', 'Upgrade_ToolRail')
v.shoot({'overview': dict(at=(-1.6, 2.3, 7.6), to=(-.1, 1.2, 0), f=38, **k), 'top35': dict(at=(0, 6.3, 8.0), to=(0, .9, 0), f=52, **k), 'top35_basic': dict(at=(0, 6.3, 8.0), to=(0, .9, 0), f=52, hide=up, **k), 'inlet': dict(at=(-4.4, 2.35, 2.2), to=(-2.4, 1.25, 0), f=42, **k), 'clamps': dict(at=(2.6, 1.95, 1.5), to=(1.9, 1.6, -.6), f=36, **k), 'outlet': dict(at=(1.2, 1.5, 2.6), to=(-.6, .75, .1), f=46, **k)}, key=.14)
