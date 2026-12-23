"""A11 立繪對話：68 BPM、G 大調、32 小節；1 拍 = 42353 samples（取整，實際 67.9999 BPM）。低音木管與電鋼琴輪流在句間說話；三條內聲互斥：放心／猶豫／意見不合。"""
from engine.core import *
BEAT = 42353; CS = ['G', 'Em', 'C', 'D']
def ch(b): return CS[((b-1) % 8)//2]
def ep(night=False):
    p = Part('talk_ep', EP(age=4.5), pan=-.3, gain=0 if not night else -3, vel=.42 if not night else .34, roll=.018, room={'room': -11, 'shop': -18}, eqs=[('pk', 230, -2.5, .7), ('pk', 1900, 1, .7)], legato=1.12)
    T = """G2+D3+B3:3 r:1 | r:4 | E2+D3+G3:3 r:1 | r:1.5 B3:.5 D4:2 | C3+G3+E4:3 r:1 | r:4 | D3+A3+E4:3 r:1 | r:2 A3:.5 D4:1.5 | r:1 G2+D3+A3:3 | r:4 | E2+B2+G3:3 r:1 | r:2.5 G3:.5 B3:1 | r:4 | C3+G3+B3:3 r:1 | D3+A3+D4:4!.8 | r:4
| G2+D3+B3:4 | r:2 D4:.5 G4:1.5!.8 | E2+D3+G3:3 r:1 | r:4 | r:1 C3+E3+B3:3 | r:2 E4:1!.8 D4:1!.7 | D3+A3+E4:3 r:1 | r:4 | G2+D3+A3:3 r:1 | r:4 | r:2 E3+B3:2!.8 | r:1.5 D4:.5 E4:2!.7 | C3+G3+E4:3 r:1 | r:4 | D3+A3:4!.7 | r:2.5 D4:1.5!.6""".split('|')
    for b, t in enumerate(T, 1):
        if night and b % 2 == 0: continue
        p.seq(b, t)
    return [p]
def wood(night=False):
    b = Part('talk_bassoon', Smp('bsnv', 1, atk=.05, rel=.2, bright=3400, shape=.3), pan=.4, gain=-3, vel=.45, room={'room': -11, 'shop': -13}); c = Part('talk_lowclar', Smp('clar', 1, atk=.06, rel=.22, bright=3000, shape=.3), pan=.55, gain=-3, vel=.42, room={'room': -11, 'shop': -13})
    if night: b.seq(2, "r:1 D3:1 B2:2").seq(6, "r:1 G2:1 E3:2").seq(18, "r:1 B2:1 D3:2").seq(24, "r:1 A2:1 D3:2"); return [b]
    for k, t in ((2, "r:1 D3:.5!.8 G3:.5 B3:1.5 A3:.5!.8"), (6, "r:.5 G2:.5!.8 C3:1 E3:2"), (13, "r:1 E3:1 D3:.5!.8 C3:1.5"), (20, "r:.5 B2:.5!.8 E3:.5 G3:1.5 E3:1!.8"), (26, "r:1.5 G3:.5!.8 D3:2"), (30, "r:1 E3:.5!.8 G3:.5 E3:2")): b.seq(k, t)
    for k, t in ((10, "r:.5 B3:.5!.8 A3:.5 G3:1.5 D3:1!.8"), (16, "r:1 F#3:.5!.8 A3:.5 D4:2"), (24, "r:.5 A3:.5!.8 F#3:1 D3:2")): c.seq(k, t)
    return [b, c]
def inner(kind):
    ins = Smp('vla', 1, atk={'ease': .3, 'hesitate': .5, 'disagree': .16}[kind], rel=.5, bright=2400, shape=.4); p = Part('inner_'+kind, ins, pan=-.05, gain=-5, vel=.38, room={'room': -10, 'shop': -10}, eqs=[('hp', 130), ('pk', 1800, -3, .7)], human=(.015, .05))
    if kind == 'ease': L = {'G': ('B3', 'D4'), 'Em': ('B3', 'G3'), 'C': ('G3', 'E3'), 'D': ('F#3', 'A3')}      # 順行、和弦音、長氣
    elif kind == 'hesitate': L = {'G': ('A3', 'B3'), 'Em': ('A3', 'G3'), 'C': ('D4', 'E4'), 'D': ('G3', 'F#3')}     # 掛留後才解決，晚半拍進、早收
    else: L = {'G': ('A3', 'E3'), 'Em': ('A3', 'D3'), 'C': ('D4', 'A3'), 'D': ('B3', 'E3')}                      # 停在大二度旁，不解決，且落在反拍
    for i in range(16):
        x, y = L[ch(i*2+1)]; o = i*8
        if kind == 'ease': p.add(o, x, 4); p.add(o+4, y, 3.5)
        elif kind == 'hesitate':
            if i % 4 == 3 and i > 3: p.add(o+3.5, y, 2.5, .3); continue
            p.add(o+1.5, x, 1.5, .34); p.add(o+3, y, 2.2, .3)
        else: p.add(o+.5, x, 2, .42); p.add(o+3.5, y, 1.5, .42); p.add(o+5.5, x, 1.5, .36)
    return [p]
MASTER = {'A11': (-21, 'A11_dialogue')}
def build():
    b = ['ep', 'woodwind']; return Song('A11', BEAT, 32), {'ep': ep(), 'woodwind': wood(), 'inner_ease': inner('ease'), 'inner_hesitate': inner('hesitate'), 'inner_disagree': inner('disagree'), 'night_ep': ep(True), 'night_woodwind': wood(True)}, {'A11_dialogue': b, 'A11_ease': b+['inner_ease'], 'A11_hesitate': b+['inner_hesitate'], 'A11_disagree': b+['inner_disagree'], 'A11_night': ['night_ep', 'night_woodwind']}
