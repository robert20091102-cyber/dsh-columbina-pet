"""T01 爐火不熄／重工自動化　100 BPM 4/4　E 多利亞。音型移調小調化：E–B–C♯–G"""
from . import Kit
from engine import synths as S
TRK = dict(id='T01', title='爐火不熄', style='重工自動化', bpm=100, bpb=4, sig=(4, 4), bars=32, key='E Dorian', loop_pk=-15.5,
           ir=dict(rt=(.9, .7, .35), pre=.008, early=.8), aud_bars=16)
SPEC = dict(
    bearing=dict(inst=S.bearing, lvl=-30, send=-26, layer='L1', width=1.0, hum=0),
    bass=dict(inst=S.mute_bass, lvl=-19.5, send=-30, layer='L1', width=0, hp=42, eq=[(60, -4, .8), (130, 2, .8), (900, 4, .7)], lp=3200),
    lift=dict(inst=S.ratchet, lvl=-31, pan=-.55, send=-14, layer='L2', hum=3),
    liftnote=dict(inst=S.pipe, lvl=-26, pan=-.5, send=-12, layer='L2'),
    truck=dict(inst=('sf', 0, 28), lvl=-24, pan=.5, send=-18, layer='L2', hp=90),
    drums=dict(inst=('sf', 128, 1), lvl=-21, send=-30, layer='L3', width=.55, hum=5),
    metal=dict(inst=S.steel_hit, lvl=-25.5, pan=.38, send=-20, layer='L3', hp=250, hum=4),
    plate=dict(inst=S.bowed_plate, lvl=-25, pan=-.42, send=-12, layer='L3', width=1),
    press=dict(inst=S.press, hp=45, lvl=-24, send=-24, layer='L4', width=.4),
    guard=dict(inst=('sf', 128, 56), lvl=-30, pan=.3, send=-20, layer='L4', hp=180),
    far=dict(inst=('sf', 17, 57), lvl=-27, pan=-.3, send=-3, layer='L4', lp=1300, width=1),
    roadA=dict(inst=S.pipe, lvl=-24, pan=-.6, send=-14, layer='L5'),
    roadB=dict(inst=('sf', 0, 27), lvl=-24, pan=.6, send=-16, layer='L5', hp=110, lp=5200),
    roadC=dict(inst=('sf', 0, 15), lvl=-25.5, pan=.15, send=-10, layer='L5', width=1.2),
    tutti=dict(inst=('sf', 17, 57), lvl=-24, pan=-.1, send=-10, layer='L5', lp=3500, width=1.1),
    shop=dict(inst=S.shop_air, lvl=-37, send=-60, layer='AMB', width=1.3, hum=0),
    crank=dict(inst=S.pipe, lvl=-23, pan=-.2, send=-12, layer='L1'),
)
ROOT = ['E1', 'E1', 'A1', 'E1', 'G1', 'D2', 'A1', 'B1']
CH = [('E3', 'B3', 'D4'), ('E3', 'G3', 'D4'), ('E3', 'A3', 'C#4'), ('E3', 'B3', 'C#4'), ('D3', 'G3', 'B3'), ('F#3', 'A3', 'D4'), ('E3', 'A3', 'C#4'), ('F#3', 'B3', 'D4')]
CUT = [0, 3, 7, 10, 14, 17, 20, 25, 27, 30]           # 兩小節一輪的不整齊切分（16 分音符）
MET = [64, 71, 67, 73, 74, 64, 71, 67, 74, 73]

def bassbar(k, b, i, dense=0):
    from engine.core import P
    r = P(ROOT[i % 8]); p = k.bass
    if i % 8 in (0, 1) or (i % 8 == 3):
        if i % 2 == 0: p.n(b, 1.2, r, 100).n(b + 1.5, .22, r + 7, 84).n(b + 2, .4, r + 9, 62).n(b + 2.75, .7, r + 3, 98)
        else:
            p.n(b, .22, r, 96).n(b + .75, .22, r, 74).n(b + 1.5, .22, r + 10, 80).n(b + 2.25, .4, r, 92).n(b + 3, .22, r + 2, 76).n(b + 3.5, .4, r + 3, 88)
    else:
        p.n(b, .7, r, 98).n(b + 1, .2, r, 66).n(b + 1.5, .4, r + 7, 86).n(b + 2.5, .4, r, 90).n(b + 3.25, .22, r + 7, 70).n(b + 3.5, .4, r + (2 if i % 8 != 7 else -2), 84)
    if dense:
        for x in (.5, 1.25, 1.75, 3.75): p.n(b + x, .14, r, 52)
def drumbar(k, b, lv, i):
    d = k.drums
    d.hits(b, [0, 2.5] if lv == 0 else [0, 1.75, 2.5], p=36, v=98)
    if lv == 0: d.hits(b, [1, 3], p=37, v=72)
    else: d.hits(b, [1, 3], p=38, v=94).hits(b, [2.25, 3.75] if i % 2 else [3.75], p=38, v=30)
    st = .5 if lv < 2 else .25
    for j in range(int(4 / st)): x = j * st; d.n(b + x, .1, 42, (70 if x % 1 == .5 else 48) if st == .5 else (66 if j % 4 == 2 else 34 + 10 * (j % 2 == 0)))
    if lv and i % 4 == 3: d.n(b + 3.5, .4, 46, 66)
def metalbars(k, b, lv):
    pick = {0: (0, 2, 5, 7), 1: (0, 1, 3, 5, 6, 8), 2: range(10)}[lv]
    for j in pick: k.metal.n(b + CUT[j] / 4, .2, MET[j], 92 if j in (0, 5) else 58 + 7 * (j % 4))
def lift(k, b):
    for j in range(16): k.lift.n(b + j * .5 + (.08 if j % 3 == 1 else 0), .05, 86 + j * .5, 50 + 2 * j)
    k.liftnote.seq(b, 'E4/2 G4/2 A4/2 B4/2', 70)
def truck(k, b, i): k.truck.seq(b, ['E2/.5 E2/.25 E2/.25 G2/.5 A2/1 B2/.5 E2/1', 'A2/.5 A2/.25 G2/.25 E2/.5 D2/1 B2/.5 E2/1'][i], 88, leg=.6)
def near(k, b, i): k.press.n(b, .5, 45, 90); k.press.n(b + 2.5, .4, 40, 60); k.guard.hits(b, [(.5, 40), (1.5, 58, 60), (1.75, 34), (3.25, 44), (3.5, 60, 60)], p=57)
def far(k, b): k.far.seq(b, 'E2+B2/7.5 r/.5 A2+E3/3.5 r/.5 G2+D3/3.5 r/.5', 70); k.far.expr((b, 20), (b + 4, 78), (b + 7.6, 20), (b + 10, 80), (b + 11.6, 25), (b + 14, 70), (b + 16, 20))
PLATE = 'E4/5 B4/2 C#5/1:60 G4/7 r/1 A4/5 E5/2 F#5/1:60 C#5/4 D5/4'

def loop(F):
    k = Kit(F, SPEC); k.bearing.n(0, 128, 60, 80); k.shop.n(0, 128, 60, 80)
    for r in range(4):
        b = r * 32; lv = [0, 1, 2, 1][r]
        for i in range(8):
            q = b + i * 4; bassbar(k, q, i, r == 2); drumbar(k, q, lv, i); near(k, q, i)
            if i % 2 == 0: metalbars(k, q, lv)
        if r in (1, 2, 3): k.plate.seq(b, PLATE, 78)
        else: k.plate.seq(b + 16, 'E4/7 r/1 C#4/4 D4/4', 64)
        lift(k, b + 8); truck(k, b + 16 + 4, 0); truck(k, b + 28, 1); far(k, b); far(k, b + 16)
    # 三條車路：A 一句、B 一句、C 一句，第四輪才合奏
    A = 'E5/1.5 B5/.5 C#6/.5:55 G5/1.5 r/.5 A5/.5 B5/.5 E5/2.5'; B = 'E3/.75 B3/.75 A3/.5 C#4/.75 B3/.75 E3/.5 G3/.5 F#3/.5 E3/3'; C = 'E4/1 G4/.5 B4/.5 C#5/.5:60 A4/1.5 E4/1 D4/.5 F#4/.5 B3/2'
    k.roadA.seq(4, A, 80); k.roadA.seq(20, A, 74); k.roadB.seq(32 + 4, B, 86); k.roadB.seq(32 + 20, B, 82); k.roadC.seq(64 + 4, C, 80); k.roadC.seq(64 + 20, C, 76)
    k.roadA.seq(96, A, 82); k.roadB.seq(100, B, 86); k.roadC.seq(104, C, 80); k.roadA.seq(112, A, 80); k.roadB.seq(112, B, 80); k.roadC.seq(112, C, 78)
    k.tutti.seq(108, 'E3+B3/3.8 r/.2 G3+D4/3.8 r/.2 A3+F#4/3.8 r/.2 A3+C#4/3.8 r/.2 B3+F#4/3.6 r/.4', 84); k.tutti.expr((108, 30), (120, 95), (127, 60))
def night(F):
    k = Kit(F, SPEC); k.bearing.n(0, 128, 60, 70); k.shop.n(0, 128, 60, 80)
    for r in range(4):
        b = r * 32
        for x, n, d, v in ((0, 'E1', 2, 82), (3.5, 'B1', .4, 60), (4, 'C#2', .5, 48), (6, 'G1', 1.5, 78), (16, 'A1', 2, 78), (19.5, 'E2', .4, 56), (22, 'D2', 1.5, 66)): k.bass.n(b + x, d, n, v)
        for j in ((0, 2, 5) if r != 2 else (0, 2, 3, 5, 7)): k.metal.n(b + 8 + CUT[j] / 4, .2, MET[j], 46); k.metal.n(b + 24 + CUT[j] / 4, .2, MET[j], 40)
        k.drums.hits(b, [3 + 4 * i for i in range(8)], p=37, v=40)
        if r % 2: k.plate.seq(b + 8, 'B4/6 r/2 G4/7', 55)
def blackout(F):
    k = Kit(F, SPEC)      # 手搖曲柄＋手敲管件：不依賴任何電力聲源
    for b in range(0, 128, 16):
        k.crank.seq(b, 'E4/3 B4/1 C#5/1:46 G4/4', 74)
        if b % 32: k.crank.seq(b + 11, 'E4/1:50 E4/3', 60)
        for j in (0, .7, 1.5, 2.4, 3.4, 4.6, 6): k.lift.n(b + 9 + j, .05, 84 - j, 46 - 3 * j)
def aud(F):
    k = Kit(F, SPEC); k.bearing.n(0, 65.8, 60, 90, spin=[(0, .35), (3, 1.6667), (33.6, 1.6667), (38, .5)]); k.bearing.fade((0, 9), (4.8, 8), (8, 2), (54, 0), (57, 6), (62, 4), (65, -4))
    F.cue(0, '軸承啟動'); k.bass.seq(5.5, 'E1/.5:60 E1/.5:72 D2/.5:78 B1/.5:86 D2/.5:92', leg=.6)
    F.cue(8, '能源中樞亮起'); k.press.n(8, .5, 45, 100)
    for i in range(2, 14):
        b = i * 4; lv = 0 if i < 5 else 1 if i < 8 else 2; bassbar(k, b, (i - 2) % 8, lv == 2); drumbar(k, b, lv, i)
        if i % 2 == 0: metalbars(k, b, lv)
        if i >= 8: near(k, b, i)
    F.cue(16, '升降梯升上來'); lift(k, 16); F.cue(32, '守備班列隊走過（第三輪，生產線自己走起來）')
    k.plate.seq(24, 'E4/5 B4/2 C#5/1:60 G4/7 r/1 A4/5 E5/2 F#5/1:60 C#5/4 B4/3', 78); far(k, 32); k.far.seq(48, 'E2+B2/6', 70)
    F.cue(40, '運補車一出一進'); truck(k, 40, 0); truck(k, 44, 1); truck(k, 48, 0); truck(k, 52, 1); k.truck.pan = .55
    F.cue(56, '停在最初那盞舊燈'); k.press.n(56, .5, 45, 90); k.bass.n(57, 1.6, 'E2', 84).n(59, .4, 'B2', 70).n(59.75, .4, 'C#3', 46).n(61, 1.6, 'G2', 80); k.bass.n(61, 1.6, 'E1', 72)
def exit_(F):
    k = Kit(F, SPEC); k.bass.n(0, .5, 'E1', 96); k.plate.seq(0, 'E4+B4/5', 76); k.far.n(0, 5, ['E2', 'B2'], 70); k.far.expr((0, 80), (5, 10)); k.metal.n(0, .3, 64, 80); k.bearing.n(0, 5, 60, 70, spin=[(0, 1.6667), (4, .3)])
def pickup(F):
    k = Kit(F, SPEC); k.bearing.n(0, 4.8, 60, 80, spin=[(0, .4), (2.4, 1.6667)]); k.bass.seq(5.5, 'E1/.5:60 E1/.5:72 D2/.5:78 B1/.5:86 D2/.5:92', leg=.6); k.lift.hits(4, [0, .75, 1.5, 2, 2.5, 3, 3.25, 3.5, 3.75], p=90, v=60)
def event(F):
    k = Kit(F, SPEC); k.press.n(0, .5, 45, 100); k.roadA.seq(0, 'E5/1.5 B5/.5 C#6/.5:60 G5/3', 90); k.plate.n(0, 5, ['E4', 'B4'], 70); k.far.n(0, 5, ['E2', 'B2', 'G3'], 78); k.far.expr((0, 40), (2, 95), (5, 20)); k.metal.hits(0, [(0, 90, 64), (.75, 60, 67), (1.75, 70, 71), (2.5, 80, 64)])
EVENT = '產線並網完成'
