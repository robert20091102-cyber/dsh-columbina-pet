"""A09 區域大地圖：80 BPM、D 大調、32 小節（96 秒）；1 拍 = 36000 samples。撥弦逐小節手寫，不用重複音型；乾撥弦＝道路，遠弦＝霧區，低鼓只在選中遠征後的下一小節開啟。"""
from engine.core import *
BEAT = 36000
CH = {'D': 'D2 A2 D3 F#3 A3 D4 E4 F#4', 'G': 'G2 D3 G3 A3 B3 D4 F#4 A4', 'Bm': 'B2 F#3 B3 D4 E4 F#4 A4 B4', 'A': 'A2 E3 A3 B3 D4 E4 A4 B4', 'F#': 'F#2 D3 A3 D4 E4 F#4 A4 D5', 'Em': 'E2 B2 G3 B3 D4 E4 F#4 G4', 'C#': 'A2 E3 A3 C#4 E4 A4 B4 C#5'}
PR = ['D', 'G', 'Bm', 'A', 'G', 'F#', 'Em', 'C#', 'Bm', 'G', 'D', 'A', 'Em', 'Bm', 'G', 'C#']     # 各兩小節
W = """0:1 r:.5 4:.5 5:1 r:1 | r:1 7:.5 6:.5 r:2 | 0:.5 2:.5 r:1 4:1 r:1 | r:1.5 5:.5 3:2 | 0:1 r:1 3:.5 4:.5 6:1 | r:2 5:1 r:1 | 0:.5 r:1 2:.5 r:.5 4:.5 5:1 | 6:1.5 r:2.5
| r:.5 0:.5 3:1 r:.5 5:.5 r:1 | 6:.5 5:.5 r:1 4:1 r:1 | 0:1.5 2:.5 r:1 5:1 | r:3 4:.5 3:.5 | 0:.5 1:.5 r:.5 5:1.5 r:1 | r:1 7:1 r:.5 4:.5 3:1 | 0:1 r:1.5 4:.5 r:1 | r:.5 3:.5 6:.5 r:2.5
| 0:2 r:.5 3:.5 4:1 | r:1.5 5:.5 7:1 r:1 | r:1 0:1 r:1 5:.5 6:.5 | 4:1 r:3 | 0:.5 r:.5 2:.5 r:1 3:.5 7:1 | r:2.5 6:.5 4:1 | 0:1 2:1 r:2 | r:.5 5:.5 r:.5 4:.5 r:1 2:1
| r:1 0:.5 2:.5 3:1 r:1 | 7:1 r:1 5:.5 4:.5 r:1 | 0:1.5 r:1 1:.5 4:1 | r:4 | 0:.5 3:.5 4:.5 r:.5 6:1 r:1 | r:1 5:1.5 r:1.5 | 0:1 r:.5 1:.5 r:1 3:1 | 4:.5 r:1 2:1 r:1.5"""
def road(night=False):
    p = Part('road_pluck', Pluck(soft=1.05, bright=1.1), pan=-.2, gain=0 if not night else -4, vel=.55 if not night else .42, room={'room': -15}, eqs=[('hp', 65), ('pk', 210, -2, 1)], human=(.008, .1), legato=1.7)
    for b, t in enumerate(W.split('|'), 1):
        if night and b % 4 in (0, 3): continue
        c = CH[PR[(b-1)//2]].split(); p.seq(b, re.sub(r'(?<![:.\d!])(\d)(?=:)', lambda m: c[int(m[1])], t))
    return [p]
def fog(night=False):
    kw = dict(room={'dry': -13, 'far': 0}, human=(.03, .06))
    a = Part('fog_violins', Smp('vlns', 1, atk=.9, rel=1.6, bright=3600, shape=.5), pan=-.6, gain=-10, vel=.36, eqs=[('hp', 250)], **kw); b = Part('fog_violas', Smp('vla', 1, atk=.9, rel=1.6, bright=2600, shape=.5), pan=.6, gain=-9, vel=.36, eqs=[('hp', 140)], **kw); c = Part('fog_celli', Smp('celli', 1, atk=.9, rel=1.4, bright=1800, shape=.45), pan=.15, gain=-10, vel=.36, eqs=[('hp', 60)], **kw)
    T = ['A4', 'B4', 'D5', 'E5', 'D5', 'A4', 'G4', 'E4', 'F#4', 'B4', 'A4', 'B4', 'B4', 'D5', 'B4', 'A4']; M = ['F#3', 'G3', 'F#3', 'A3', 'B3', 'A3', 'B3', 'A3', 'D4', 'D4', 'F#3', 'E3', 'G3', 'F#3', 'D3', 'E3']; L = ['D2', 'G2', 'B2', 'A2', 'G2', 'F#2', 'E2', 'A2', 'B2', 'G2', 'D3', 'A2', 'E2', 'B2', 'G2', 'A2']
    for i in range(16):
        if not (night and i % 2): a.add(i*8+1.5*(i % 2), T[i], 6)
        if not night: b.add(i*8+.5, M[i], 7)
        c.add(i*8, L[i], 7.4)
    return [a, c] if night else [a, b, c]
def drum():
    d = Part('expedition_drum', Felt(), gain=-6, vel=.6, room={'room': -13, 'hall': -14}, human=(.005, .07))
    for b in range(1, 33):
        d.add((b-1)*4, 'A1', 1, .6)
        for q, v in {1: ((2.5, .35),), 2: ((3, .4),), 3: ((1.5, .3), (2.5, .36)), 0: ()}[b % 4]: d.add((b-1)*4+q, 'A1', 1, v)
    return [d]
MASTER = {'A09': (-19, 'A09_map')}
def build():
    return Song('A09', BEAT, 32), {'road': road(), 'fog': fog(), 'expedition_drum': drum(), 'night_road': road(True), 'night_fog': fog(True)}, {'A09_map': ['road', 'fog'], 'A09_map_expedition': ['road', 'fog', 'expedition_drum'], 'A09_night': ['night_road', 'night_fog']}
