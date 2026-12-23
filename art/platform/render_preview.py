import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
v = View(__file__, ['platform.glb']); v.world('#d9b48c', .75, '#5f7fa6'); v.light('SUN', (-40, 17, 22), (0, 0, 0), '#ffcf94', 4.5, angle=.012); v.fog = ((.62, .55, .52), 40, 170, .6); a = dict(shape='RECTANGLE')
for z in (7, 20, 33, 47): v.light('AREA', (-.2, 4.9, z), (6, 0, z), '#ffd49a', 260, size=6, size_y=.4, **a); v.light('AREA', (68.4, 4.9, z), (62, 0, z), '#ffd49a', 260, size=6, size_y=.4, **a)
for x in (22, 37): v.light('AREA', (x, 5.2, 54.2), (x, 0, 49), '#ffd49a', 220, size=2.4, size_y=.3, **a)
v.light('AREA', (70, 2.9, 47), (69, 0, 47), '#ffcf86', 170, size=1.6, size_y=1.2, **a); v.light('AREA', (66, 4.5, 47), (69, 1.2, 47), '#ffd49a', 120, size=2.5, size_y=.4, **a)
k = dict(w=1600, h=900, n=80)
v.shoot({'entry': dict(at=(34, 1.65, 47), to=(34, 2.6, 0), f=21, **k), 'door': dict(at=(62.6, 1.65, 44.6), to=(69.6, 1.45, 47.2), f=30, **k), 'low055': dict(at=(48, .55, 36), to=(68.5, 1.7, 47), f=24, **k), 'plan': dict(at=(34, 90, 27), to=(34, 0, 27), o=78, w=1600, h=1290, n=48, nofog=1, key=.22), 'gap': dict(at=(38.5, 1.65, 33), to=(56, 1.9, 37.4), f=22, **k), 'room': dict(at=(52.8, 1.65, 23.5), to=(58, 1.6, 20), f=24, **k), 'container': dict(at=(13.6, 1.65, 24), to=(8, 1.7, 17), f=24, key=.15, **k), 'south': dict(at=(29.5, 1.65, 30), to=(29.5, 2.4, 54), f=22, **k), 'buffer': dict(at=(39.4, 1.5, 42.4), to=(35.4, .55, 39.6), f=32, **k), 'high': dict(at=(5, 12, 53), to=(38, 1, 22), f=22, **k)}, key=.2)
