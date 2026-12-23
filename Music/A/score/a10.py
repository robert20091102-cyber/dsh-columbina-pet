"""A10 夜班／缺糧與斷電：72 BPM、E 小調、32 小節，與 A02–A06 同一時鐘。和弦是同位置的關係替代：Em(add9)｜Bm7/D｜Cmaj7｜Am7，任一點都能與基地版本交叉淡化。"""
from engine.core import *
BEAT = 40000; CS = ['Em', 'Bm', 'C', 'Am']
def ch(b): return CS[((b-1) % 8)//2]
def bed():
    kw = dict(room={'room': -12, 'hall': -7}, human=(.03, .04))
    c = Part('night_cb', Smp('cb', 1, atk=.8, rel=1.5, bright=1500, shape=.55), pan=.05, gain=-3, vel=.42, eqs=[('hp', 32), ('pk', 180, 2, .8)], **kw); v = Part('night_vla', Smp('vla', 1, atk=1., rel=1.6, bright=2100, shape=.6), pan=-.4, gain=-5, vel=.36, eqs=[('hp', 120)], **kw); w = Part('night_vc', Smp('celli', 1, atk=1., rel=1.6, bright=1900, shape=.6), pan=.42, gain=-6, vel=.36, **kw)
    for i in range(16):
        k = ch(i*2+1); sw = 1+.28*np.sin(2*np.pi*i/16-1.2)      # 極慢起伏：一個循環一次
        c.add(i*8, {'Em': 'E1', 'Bm': 'D2', 'C': 'C2', 'Am': 'A1'}[k], 7.6, .42*sw); v.add(i*8+.7, {'Em': 'G3', 'Bm': 'F#3', 'C': 'G3', 'Am': 'E3'}[k] if i < 8 else {'Em': 'B3', 'Bm': 'A3', 'C': 'G3', 'Am': 'G3'}[k], 6.8, .36*sw); w.add(i*8+1.6, {'Em': 'B2', 'Bm': 'B2', 'C': 'E3', 'Am': 'C3'}[k], 5.8, .36*sw)
    return [c, v, w]
def lamp():
    p = Part('lamp_ep', EP(age=4.5), pan=-.16, gain=0, vel=.4, roll=.02, room={'room': -10, 'shop': -13}, eqs=[('pk', 230, -2.5, .7), ('pk', 1900, 2, .7)], legato=1.15)
    p.seq(1, """E3+B3:3 r:1 | r:2 F#4:1!.8 G4:1!.7 | D3+A3:3 r:1 | r:4 | r:1 G3:1 E4:2!.8 | r:4 | r:2 C4:1!.8 B3:1!.7 | A3:3!.7 r:1 | r:4 | r:1 B3:1!.8 G4:2 | r:4 | r:2 D4:1!.7 B3:1!.7 | E3+B3:3 r:1 | r:4 | r:1.5 E4:.5!.7 G4:2!.8 | r:4
| r:1 B3+F#4:3 | r:4 | r:2 A3:1!.8 D4:1 | r:4 | G3+B3:3!.8 r:1 | r:2.5 E4:1.5!.7 | r:4 | r:1 C4:1!.8 E4:2!.7 | r:4 | r:2 G4:1!.7 F#4:1!.7 | r:1 D3+A3:3!.8 | r:4 | r:2 B3:1!.8 E4:1!.8 | r:4 | G3+C4:3!.7 r:1 | r:4"""); return [p]
def r1():
    p = Part('pulse_pizz', Smp('cellip', ring=.8, rel=.1, bright=2600), pan=.3, gain=-3, vel=.45, room={'room': -11})
    for b in range(1, 33):
        x = {'Em': 'E3', 'Bm': 'D3', 'C': 'C3', 'Am': 'A2'}[ch(b)]; p.seq(b, f"{x}:.5 r:1.5 {x}:.5!.7 r:1.5" if b % 4 else f"{x}:.5 r:3.5")
    return [p]
def r2():
    p = Part('pulse_felt', Felt(), gain=-6, vel=.42, room={'room': -13, 'shop': -14})
    for b in range(1, 33):
        if b % 4: p.add((b-1)*4+(0 if b % 2 else 1), 'A1', 1, .42); p.add((b-1)*4+3, 'A1', 1, .28)
    return [p]
def r3():
    p = Part('pulse_mallet', Smp('mar', bright=2200, ring=1.5), pan=-.5, gain=-5.5, vel=.42, room={'room': -10, 'shop': -14})
    for b in range(1, 33):
        x, y = {'Em': ('G3', 'B3'), 'Bm': ('F#3', 'B3'), 'C': ('G3', 'E4'), 'Am': ('G3', 'E4')}[ch(b)]; p.seq(b, f"r:1.5 {x}:.5 r:.5 {y}:.5!.8 r:1" if b % 2 else f"r:.5 {y}:.5!.8 r:1.5 {x}:.5 r:1")
    return [p]
MASTER = {'A10': (-20, 'A10_L3_night-shift')}
def build():
    return Song('A10', BEAT, 32), {'bed': bed(), 'lamp_ep': lamp(), 'rhythm1_pizz': r1(), 'rhythm2_felt': r2(), 'rhythm3_mallet': r3()}, {'A10_L3_night-shift': ['bed', 'lamp_ep', 'rhythm1_pizz', 'rhythm2_felt', 'rhythm3_mallet'], 'A10_L2': ['bed', 'lamp_ep', 'rhythm1_pizz', 'rhythm2_felt'], 'A10_L1': ['bed', 'lamp_ep', 'rhythm1_pizz'], 'A10_L0_power-out': ['bed', 'lamp_ep']}
