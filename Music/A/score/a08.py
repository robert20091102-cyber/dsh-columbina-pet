"""A08 機庫選裝：100 BPM、E 多利亞、16 小節；1 拍 = 28800 samples。Em9｜A/E｜Gmaj7｜D6 各兩小節 ×2。沒有片頭：任何機體切換都只在同一播放位置換層。"""
from engine.core import *
BEAT = 28800; CS = ['Em9', 'A/E', 'Gmaj7', 'D6']
def ch(b): return CS[((b-1) % 8)//2]
BASS = {'Em9': ('E2', 'B2', 'E1'), 'A/E': ('E2', 'A2', 'A1'), 'Gmaj7': ('G2', 'D3', 'G1'), 'D6': ('D2', 'A2', 'D2')}
def core(night=False):
    w = Part('wood_bass', Smp('mar', bright=2600, ring=1.2, rel=.12), pan=-.1, gain=-2-4*night, vel=.62, room={'room': -13}, eqs=[('hp', 45), ('pk', 420, 2, .8)], human=(.004, .07))
    c = Part('pizz_bass', Smp('cbp', ring=.9, rel=.1, bright=2600), pan=.08, gain=-3-3*night, vel=.6, room={'room': -15}, eqs=[('hp', 36), ('pk', 180, 2, .8)], human=(.005, .06))
    t = Part('wood_tick', One('logd', r'.', bright=3000, rate=1.1, hp=250), pan=.5, gain=-14, vel=.4, room={'room': -10}, human=(.004, .15))
    e = Part('hangar_ep', EP(age=4.5), pan=-.35, gain=-7-2*night, vel=.4, roll=.012, room={'room': -11, 'shop': -16}, eqs=[('pk', 230, -2.5, .7), ('hp', 120)])
    E = {'Em9': 'G3+B3+D4+F#4', 'A/E': 'A3+C#4+E4', 'Gmaj7': 'G3+B3+D4+F#4', 'D6': 'F#3+A3+B3+D4'}
    for b in range(1, 17):
        x, y, z = BASS[ch(b)]; alt = b % 4 == 0
        if night: w.seq(b, f"{x}:.5 r:2 {y}:.5!.6 r:1"); 
        else:
            w.seq(b, f"{x}:.5 r:1 {x}:.5!.7 r:.5 {y}:.5!.8 r:1" if not alt else f"{x}:.5 r:1 {y}:.5!.7 r:1 {y}:.5!.6 {x}:.5!.7")
            for q, v in ((1, .36), (2.5, .28), (3.5, .32)) if b % 2 else ((1, .36), (3, .3)): t.add((b-1)*4+q, 'C3', .3, v)
        c.add((b-1)*4, z, 1.1); 
        if not night: c.add((b-1)*4+2.5, z if b % 2 else y, .6, .45)
        if b % 2: e.seq(b, f"r:.5 {E[ch(b)]}:2.5 r:1")
        elif b % 8 in (2, 6) and not night: e.seq(b, f"r:2.5 {E[ch(b)]}:1!.8 r:.5")
    return [w, c, e] if night else [w, c, t, e]
def light():
    """輕型：指尖切分。"""
    p = Part('light_fingertip', Pluck(soft=.9, bright=1.25, body=.7, damp=.55), pan=.42, gain=-5, vel=.5, room={'room': -12}, eqs=[('hp', 150)], human=(.005, .1))
    N = {'Em9': 'B3 E4 G4 F#4', 'A/E': 'A3 E4 A4 C#4', 'Gmaj7': 'B3 D4 G4 A4', 'D6': 'A3 D4 F#4 B4'}
    R = [((.75, 0), (1.5, 1), (1.75, 2), (3.25, 1)), ((.5, 1), (1.25, 0), (2.75, 3), (3.25, 2), (3.5, 1)), ((.75, 2), (1.5, 1), (2.25, 0), (3.75, 1)), ((.5, 3), (1.75, 2), (2.25, 1))]
    for b in range(1, 17):
        n = N[ch(b)].split()
        for t, i in R[(b*3+(b > 8)) % 4]: p.add((b-1)*4+t, n[i], .35)
    return [p]
def heavy():
    """重型：低弓。"""
    v = Part('heavy_low_bow', Smp('celli', 1, atk=.09, rel=.22, bright=2200, shape=.2), pan=-.45, gain=-5, vel=.55, room={'room': -12, 'shop': -15}); c = Part('heavy_cb_bow', Smp('cb', 1, atk=.09, rel=.25, bright=2000, shape=.2), pan=.2, gain=-7, vel=.55, room={'room': -13}, eqs=[('hp', 34)])
    for b in range(1, 17):
        x, y, z = BASS[ch(b)]; v.seq(b, f"{x}:2.5 {y}:1.5!.8" if b % 2 else f"{y}:1.5!.8 {x}:2.3 r:.2"); c.seq(b, f"{z}:3.7 r:.3" if b % 2 else f"r:.5 {z}:3.2!.8 r:.3")
    return [v, c]
def rescue():
    """救援型：每四小節只加兩顆暖音。"""
    a = Part('rescue_clar', Smp('clar', 1, atk=.09, rel=.4, bright=3200, shape=.35), pan=.4, gain=-5, vel=.48, room={'room': -11, 'shop': -11}); h = Part('rescue_horn', Smp('horn', 1, atk=.12, rel=.5, bright=2000, shape=.4), pan=-.5, gain=-8, vel=.4, room={'room': -11, 'shop': -9})
    for b, x, y in ((1, 'B3', 'D4'), (6, 'B3', 'A3'), (9, 'G3', 'B3'), (14, 'D4', 'B3')): a.add((b-1)*4+2, x, 1.9); a.add(b*4, y, 3.2); h.add((b-1)*4+2, P(x)-12, 1.9); h.add(b*4, P(y)-12, 3.2)
    return [a, h]
MASTER = {'A08': (-19, 'A08_hangar')}
def build():
    s = Song('A08', BEAT, 16); st = {'core': core(), 'layer_light': light(), 'layer_heavy': heavy(), 'layer_rescue': rescue(), 'night': core(True)}
    return s, st, {'A08_hangar': ['core'], 'A08_light': ['core', 'layer_light'], 'A08_heavy': ['core', 'layer_heavy'], 'A08_rescue': ['core', 'layer_rescue'], 'A08_night': ['night']}
