import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from preview import *
v = View(__file__, ['link.glb']); v.studio(1.1)
v.shoot({'overview': dict(at=(-2.3, 1.55, -2.5), to=(0, .8, 0), f=47, w=1400, h=1200, n=60), 'rear': dict(at=(2.1, 1.7, 2.5), to=(0, .8, .05), f=54, w=1400, h=1200, n=60), 'headset': dict(at=(-.75, 1.62, -.75), to=(0, 1.36, .45), f=46, w=1400, h=1000, n=70), 'lever': dict(at=(1.35, .98, -1.0), to=(.42, .62, -.2), f=46, w=1400, h=1000, n=60)}, key=.13)
