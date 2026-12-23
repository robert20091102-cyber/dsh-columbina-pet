import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
v = View(__file__, ['bamboo.glb']); v.world('#d3dde0', .95, '#9db3c0'); v.light('SUN', (-26, 30, 34), (0, 0, 0), '#e9f0f2', 1.9, angle=.12); v.fog = ((.5, .6, .66), 34, 300, .86); a = dict(shape='RECTANGLE')
for x in (18, 22, 34, 38): v.light('POINT', (x, 3.0, -3.6), (x, 0, 0), '#ffbf6e', 60, shadow_soft_size=.2)
v.light('AREA', (28, 2.6, -5.6), (28, 1, 0), '#ffc173', 260, size=7, size_y=1.6, **a)
for z in (42.6, 47.4): v.light('POINT', (-.1, 2.4, z), (0, 0, 45), '#ffbf6e', 45, shadow_soft_size=.2)
k = dict(w=1600, h=900, n=80)
v.shoot({'entry': dict(at=(28, 1.65, 45), to=(28, 3.6, 0), f=22, **k), 'wheel': dict(at=(10.7, 1.7, 29.4), to=(9.05, 1.45, 25.6), f=30, **k), 'gatehouse': dict(at=(25.6, 1.65, 14.2), to=(21.8, 1.7, 9.4), f=26, **k), 'plan': dict(at=(28, 90, 26), to=(28, 0, 26), o=76, w=1600, h=1290, n=48, nofog=1, key=.24), 'trough': dict(at=(17.9, 1.75, 34.2), to=(20.6, .7, 31.2), f=28, **k), 'exit': dict(at=(8, 1.65, 45.6), to=(-1, 1.95, 44.8), f=22, **k), 'east': dict(at=(38, 1.65, 34), to=(57, 2.2, 27), f=22, **k), 'flow': dict(at=(16.5, 2.15, 21.4), to=(11, 0, 15), f=26, **k), 'ring': dict(at=(28, 2.15, 30), to=(28, .4, 16), f=22, **k), 'high': dict(at=(4, 13, 50), to=(30, 1.5, 12), f=22, **k)}, key=.26)
