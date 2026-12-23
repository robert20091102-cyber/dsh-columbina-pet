"""T02 屋頂有菜園／民生復甦　附點四分 62 BPM 6/8　G 大調。音型：G–D–E–B，跨小節的長短句"""
from . import Kit, swells
from engine import synths as S
TRK = dict(id='T02', title='屋頂有菜園', style='民生復甦', bpm=93, bpm_note='附點四分音符 62（四分音符 93）', bpb=3, sig=(6, 8), bars=32, key='G major',
           ir=dict(rt=(1.1, 1.2, .8), pre=.014, early=.6), aud_bars=18)
SPEC = dict(
    bowl=dict(inst=S.bowl_drop, lvl=-25, pan=.35, send=-10, layer='L1', width=1, hum=22, vh=14),
    guitar=dict(inst=('sf', 0, 24), lvl=-23, pan=-.36, send=-15, layer='L1', width=.8, hum=9),
    wind=dict(inst=S.cloth_wind, lvl=-34, send=-60, layer='AMB', width=1.3, hum=0),
    lift=dict(inst=S.rope, lvl=-32, pan=-.6, send=-14, layer='L2'),
    liftnote=dict(inst=('sf', 0, 12), lvl=-26, pan=-.55, send=-12, layer='L2'),
    truck=dict(inst=('sf', 40, 45), lvl=-24, pan=.5, send=-12, layer='L2'),
    clarinet=dict(inst=('sf', 17, 71), lvl=-21, pan=.32, send=-11, layer='L3', width=.4, lp=6500),
    bass=dict(inst=('sf', 0, 32), lvl=-21.5, send=-24, layer='L3', width=.2, lp=2600),
    kalimba=dict(inst=('sf', 0, 108), lvl=-27, pan=-.5, send=-12, layer='L3'),
    steps=dict(inst=S.damp_drum, lvl=-26, pan=.1, send=-18, layer='L4', lp=700),
    canteen=dict(inst=('sf', 0, 115), lvl=-32, pan=.4, send=-16, layer='L4', lp=3000),
    far=dict(inst=('sf', 31, 49), lvl=-28, pan=-.2, send=-3, layer='L4', lp=2200, width=1.3),
    roadA=dict(inst=('sf', 17, 40), lvl=-24, pan=-.55, send=-10, layer='L5', lp=6000),
    roadB=dict(inst=('sf', 16, 25), lvl=-25, pan=.6, send=-13, layer='L5'),
    roadC=dict(inst=('sf', 17, 42), lvl=-24, pan=.1, send=-10, layer='L5'),
)
V = [('G3', 'D4', 'G4', 'B4', 'D5'), ('E3', 'B3', 'G4', 'B4', 'E5'), ('C4', 'E4', 'G4', 'D5', 'E5'), ('A3', 'D4', 'F#4', 'A4', 'D5'),
     ('B3', 'D4', 'G4', 'B4', 'D5'), ('C4', 'E4', 'G4', 'C5', 'E5'), ('A3', 'E4', 'G4', 'C5', 'E5'), ('A3', 'D4', 'G4', 'A4', 'D5')]
R = ['G1', 'E1', 'C2', 'D2', 'B1', 'C2', 'A1', 'D2']; F5 = ['D2', 'B1', 'G1', 'A1', 'G1', 'G1', 'E1', 'A1']
M1 = 'r/1.5 G4/2.5 D5/.5 E5/1.5:60 B4/3.5 r/1 C5/2 B4/.5 A4/3 r/1 G4/2 A4/.5 B4/1 E4/3.5'
M2 = 'r/1.5 B4/2 D5/1 G5/1.5:60 E5/3 r/1.5 D5/1.5 B4/1 A4/2.5 r/1 B4/2.5 G4/.5 A4/1.5 D4/2.5'
def gtr(k, b, i, alt=0, v=78):
    o = ([0, 2, 3, 1, 3, 4], [0, 2, 4, 1, 3, 2])[alt]
    for j, q in enumerate(o): k.guitar.n(b + j * .5, 1.4 if j in (0, 3) else .9, V[i % 8][q], v + (12 if j == 0 else 5 if j == 3 else -10 + 4 * (j % 2)))
def bs(k, b, i):
    from engine.core import P
    i %= 8
    if i in (3, 7): k.bass.seq(b, f'{R[i]}/1:88 {F5[i]}/1:74 {"F#2" if i == 3 else "F#1"}/1:80')      # 偶爾用 2+2+2 推回來
    else: k.bass.n(b, 1.4, R[i], 88).n(b + 1.5, 1.2, F5[i], 66)
def rain(k, b, n, v=70, sd=0):
    from engine.core import seed
    r = seed('rain', sd); pos = [0, .5, 1.75, 2.5, 4, 4.5, 5.25, 7, 7.75, 9, 10.5, 11.25]
    for j, x in enumerate(pos):
        if x < n: k.bowl.n(b + x, .3, ['D5', 'G5', 'D5', 'B5', 'E5', 'D5', 'A5', 'G4', 'D5', 'B5', 'E5', 'D5'][(j + sd) % 12], v + int(r.uniform(-18, 14)))
def kal(k, b, i):
    from engine.core import P
    a = V[i % 8]; k.kalimba.n(b + 1, .5, P(a[3]) + 12, 64).n(b + 2, .5, P(a[2]) + 12, 54)
    if i % 2: k.kalimba.n(b + 2.5, .5, P(a[4]) + 12, 48)
def lift(k, b):
    for j in range(11): k.lift.n(b + j * .5, .05, 58 + j, 52)
    k.liftnote.seq(b, 'G3/1.5 B3/1.5 D4/1 E4/1 G4/1', 66)
def truck(k, b, i): k.truck.seq(b, ('D3/1 B2/.5 A2/1 G2/.5', 'E3/1 D3/.5 C3/1 A2/.5')[i], 82, leg=.6)
def steps(k, b, i): k.steps.hits(b, [(0, 78), (1.5, 58)], p=43); k.canteen.hits(b, [(1, 40), (2.5, 32)] if i % 2 else [(2, 36)], p=70)
def far(k, b): k.far.seq(b, 'D3+G3/5.8 r/.2 C3+G3/2.8 r/.2 D3+A3/2.8 r/.2 D3+G3/5.8 r/.2 C3+G3/2.8 r/.2 D3+A3/2.6 r/.4', 70); swells(k.far, b, 6, 4, 25, 78)
A = 'r/1 D5/1.5 B4/.5 A4/1 G4/2'; B = 'G4/.5 B4/.5 D5/.5 E5/1 D5/.5 B4/.5 A4/.5 G4/2'; C = 'G2/1.5 D3/1 E3/.5:60 B2/3'
def loop(F):
    k = Kit(F, SPEC); k.wind.n(0, 96, 60, 90)
    for r in range(4):
        b = r * 24
        for i in range(8): gtr(k, b + i * 3, i, r % 2); bs(k, b + i * 3, i); kal(k, b + i * 3, i); steps(k, b + i * 3, i)
        rain(k, b, 12, 66, r); rain(k, b + 12, 9, 60, r + 5); k.clarinet.seq(b, M2 if r % 2 else M1, 80); swells(k.clarinet, b + 1, 5.75, 4, 48, 96)
        lift(k, b + 6); truck(k, b + 12, 0); truck(k, b + 21, 1); far(k, b)
    k.roadA.seq(9, A, 76); k.roadA.seq(18, A, 72); k.roadB.seq(33, B, 78); k.roadB.seq(42, B, 74); k.roadC.seq(57, C, 80); k.roadC.seq(69, C, 76)
    k.roadA.seq(72, A, 78); k.roadB.seq(75, B, 78); k.roadC.seq(81, 'G2/1.5 D3/1 E3/.5:60', 80); k.roadA.seq(84, 'G4/2.5 D5/.5 E5/1 B4/2 C5/1.5 B4/1.5 A4/2.5', 80); k.roadB.seq(84, 'B3+D4/1.5 D4+G4/1.5 E4+G4/1.5 E4+G4/1.5 E4+A4/1.5 E4+A4/1.5 D4+G4/1 D4+F#4/1.5', 72); k.roadC.seq(84, 'B2/3 C3/3 A2/3 D3/2.7', 80)
    k.roadA.expr((0, 78), (84, 60), (90, 92), (96, 50)); k.roadC.expr((0, 82), (84, 60), (91, 92), (96, 50))
def night(F):
    k = Kit(F, SPEC); k.wind.n(0, 96, 60, 80)
    for r in range(4):
        b = r * 24
        for i in range(0, 8, 2):
            k.guitar.n(b + i * 3, 2.8, V[i][0], 60).n(b + i * 3 + 1.5, 2.4, V[i][3], 48).n(b + i * 3 + 2.5, 2.4, V[i][2], 40)
        rain(k, b + 3, 6, 50, r); 
        if r in (1, 3): k.clarinet.seq(b + 1.5, 'G4/2.5 D5/.5 E5/1.5:50 B4/4', 58); k.clarinet.expr((b, 30), (b + 3, 66), (b + 11, 20))
        k.bass.n(b, 2.6, 'G1', 58).n(b + 12, 2.6, 'B1', 50)
def blackout(F):
    k = Kit(F, SPEC)
    for b in range(0, 96, 12):
        k.guitar.n(b, 2.4, 'G3', 66).n(b + 2.5, .5, 'D4', 50).n(b + 3, 1, 'E4', 38).n(b + 4, 4, 'B3', 62)
        if b % 24: k.guitar.n(b + 8, 3, ['C4', 'G4'], 44)
        rain(k, b + 6, 4, 46, b)
def aud(F):
    k = Kit(F, SPEC); F.cue(0, '雨滴落進陶缽'); rain(k, 0, 5, 82, 0); k.bowl.fade((0, 4), (6, 3), (9, 0), (42, 0), (46, 4), (54, 4))
    k.guitar.seq(5, 'D4/.5:62 G4/.5:70', leg=1.5); k.wind.n(6.8, 44, 60, 90); k.wind.fade((6, -10), (12, -4), (22, 2), (32, 4), (54, 2))
    F.cue(6, '能源中樞亮起')
    for i in range(2, 15):
        b = i * 3; gtr(k, b, i - 2, (i // 4) % 2)
        if i >= 4: bs(k, b, i - 2); kal(k, b, i - 2)
        if 8 <= i < 14: steps(k, b, i)
    for x in (9, 21, 33): rain(k, x, 8, 60, x)
    F.cue(15, '升降梯升上來'); lift(k, 15); k.clarinet.seq(15, 'r/1.5 G4/2.5 D5/.5 E5/1.5:60 B4/3.5 r/1 C5/2 B4/.5 A4/3 r/1 B4/2 D5/1 G5/1.5:62 E5/3 r/1 D5/1.5', 80); k.clarinet.expr((15, 50), (18, 92), (24, 50), (26, 88), (30, 50), (35, 98), (40, 52), (44, 40))
    F.cue(24, '守備班走過，風還在晾衣架上'); k.far.seq(24, 'D3+G3/5.8 r/.2 C3+G3/2.8 r/.2 D3+A3/2.8 r/.2 D3+G3/2.8 r/.2 C3+G3/2.8 r/.2 C3+G3/2.5', 70); swells(k.far, 24, 6, 4, 25, 78); F.cue(33, '運補車一出一進'); truck(k, 33, 0); truck(k, 36, 1); truck(k, 39, 0); k.truck.n(42, .8, 'G2', 76)
    F.cue(45, '停在最初那盞舊燈'); k.guitar.n(45, 2.4, 'G3', 74).n(47.5, .5, 'D4', 58).n(48, 1, 'E4', 42).n(49.5, 3.5, 'B3', 70); k.bowl.n(48.8, .3, 'D5', 60).n(51, .3, 'G5', 50).n(52.6, .3, 'D5', 44)
def exit_(F):
    k = Kit(F, SPEC); k.guitar.n(0, 5, 'G3', 78).n(.12, 5, 'D4', 66).n(.24, 5, 'B4', 62); k.clarinet.n(0, 4.5, 'B4', 66); k.clarinet.expr((0, 80), (4.5, 8)); k.far.n(0, 5, ['D3', 'G3'], 60); k.far.expr((0, 60), (5, 8)); k.bowl.n(3, .3, 'D5', 50)
def pickup(F):
    k = Kit(F, SPEC); rain(k, 0, 3, 62, 3); k.guitar.seq(4, 'B3/.5:56 D4/.5:62 E4/.5:66 F#4/.5:74', leg=1.6)
def event(F):
    k = Kit(F, SPEC); k.guitar.seq(0, 'G4/1 D5/.5 E5/.5:56 B4/3', 86, leg=2); k.kalimba.seq(0, 'G5/1 D6/.5 E6/.5:52 B5/2', 72); k.clarinet.n(2, 3.5, 'D4', 66); k.clarinet.expr((2, 40), (3.5, 84), (5.5, 10)); k.bass.n(0, 2.5, 'G1', 84); k.bowl.n(3, .3, 'G5', 62)
EVENT = '第一批菜收成'
