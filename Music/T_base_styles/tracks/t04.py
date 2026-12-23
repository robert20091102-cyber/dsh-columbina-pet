"""T04 守橋夜班／戰備要塞　88 BPM 4/4　C 小調。音型：C–G–A♭–E♭，藏在圓號內聲。每 8 小節的最後 2 小節完全無鼓"""
from . import Kit, swells
from engine import synths as S
TRK = dict(id='T04', title='守橋夜班', style='戰備要塞', bpm=88, bpb=4, sig=(4, 4), bars=24, key='C minor', loop_pk=-9, loop_q=7,
           ir=dict(rt=(2.0, 1.6, .7), pre=.022, early=.45), aud_bars=14)
SPEC = dict(
    drum=dict(inst=S.damp_drum, lvl=-20, send=-24, layer='L1', width=.2, hum=7),
    cello=dict(inst=('sf', 17, 42), lvl=-22, pan=-.3, send=-13, layer='L1', width=.5),
    wind=dict(inst=S.bridge_wind, lvl=-36, send=-60, layer='AMB', width=1.3, hum=0),
    lift=dict(inst=('sf', 41, 44), lvl=-27, pan=-.5, send=-11, layer='L2'),
    truck=dict(inst=('sf', 50, 45), lvl=-23.5, pan=.45, send=-14, layer='L2', detune=lambda p: -10),
    fifths=dict(inst=('sf', 41, 49), lvl=-22, pan=-.12, send=-13, layer='L3', width=1.1, lp=3800),
    brush=dict(inst=S.rim_brush, lvl=-23, pan=.35, send=-17, layer='L3', hum=6),
    horn=dict(inst=('sf', 17, 60), lvl=-22.5, pan=.25, send=-9, layer='L3', lp=4200),
    drum2=dict(inst=('sf', 8, 116), lvl=-24, pan=-.2, send=-14, layer='L4', lp=900),
    violas=dict(inst=('sf', 30, 45), lvl=-28, pan=.5, send=-13, layer='L4'),
    far=dict(inst=('sf', 17, 60), lvl=-29, pan=-.55, send=0, layer='L4', lp=1500, width=1.3),
    fardrum=dict(inst=S.damp_drum, lvl=-32, pan=.6, send=2, layer='L4', lp=400),
    roadA=dict(inst=('sf', 17, 41), lvl=-23.5, pan=-.55, send=-10, layer='L5'),
    roadB=dict(inst=('sf', 17, 70), lvl=-24, pan=.55, send=-11, layer='L5'),
    roadC=dict(inst=('sf', 17, 69), lvl=-24, pan=.12, send=-8, layer='L5'),
    tutti=dict(inst=('sf', 21, 49), lvl=-25, send=-8, layer='L5', width=1.3, lp=6000),
)
FIF = [('C2', 'G2'), ('Ab1', 'Eb2'), ('F2', 'C3'), ('G2', 'D3'), ('Eb2', 'Bb2'), ('Ab2', 'Eb3'), ('F2', 'C3'), ('G2', 'D3')]
HORN = 'r/1 C4/3 G4/1 Ab4/2:58 Eb4/5 r/1 D4/3 F4/1 G4/3 r/1 Eb4/3 C4/4 D4/3 r/1'
def dr(k, b, i):
    if i % 8 >= 6: return                                 # 勝利的成本：兩小節沒有鼓
    k.drum.hits(b, [(0, 96), (2.5, 58)] if i % 2 == 0 else [(.5, 46), (2, 86)], p=33)
    if i % 2: k.brush.n(b + 3.5, .32, 60, 74)
    elif i % 4 == 2: k.brush.n(b + 1.5, .32, 60, 52)
def fif(k, b, i, v=74): k.fifths.n(b, 3.85, FIF[i % 8], v); k.fifths.expr((b, 48), (b + 1.8, 92 if i % 8 < 6 else 74), (b + 3.8, 50))
def near(k, b, i):
    if i % 8 >= 6: return
    k.drum2.hits(b, [(0, 70)] if i % 2 == 0 else [(2, 54), (3.75, 34)], d=.8, p=36)
    c = [('C4', 'Eb4'), ('C4', 'Eb4'), ('Ab3', 'C4'), ('B3', 'D4'), ('Bb3', 'Eb4'), ('C4', 'Eb4')][i % 8]
    k.violas.n(b + 1, .3, c[0], 66).n(b + 1.75, .3, c[1], 54).n(b + 3, .3, c[0], 60)
def far(k, b): k.far.seq(b + 2, 'C3+Eb3/5 r/11 Eb3+Bb3/5', 70); k.far.expr((b + 2, 20), (b + 4, 80), (b + 7, 15), (b + 18, 20), (b + 20, 74), (b + 23, 15)); k.fardrum.hits(b, [(9, 60), (9.75, 40), (17.5, 56)], p=36)
def lift(k, b): k.lift.seq(b, 'Ab2/2 C3/2 D3/2 G3/2', 70); k.lift.expr((b, 30), (b + 7, 92), (b + 8, 40))
def truck(k, b, i): k.truck.seq(b, ('C2/.5 r/.5 G1/.5 Bb1/.5 C2/1.5 r/.5', 'Eb2/.5 r/.5 D2/.5 C2/.5 Ab1/1.5 r/.5')[i], 88, leg=.7)
CEL = 'C3/2.5 G3/1 Ab3/1:58 Eb3/3.5 r/4 F3/2 D3/1 B2/1 Eb3/3 F3/1 C3/4 Ab2/3 C3/1 B2/3 r/1'
A = 'G4/1.5 F4/.5 Eb4/1 D4/1 C4/3.5 r/.5'; B = 'C3/1 Eb3/.5 G3/1.5 F3/1 D3/1 Eb3/2.5 r/.5'; C = 'r/1 Eb4/2 G4/1 F4/1 D4/2.5 r/.5'
def loop(F):
    k = Kit(F, SPEC); k.wind.n(0, 96, 60, 90)
    for r in range(3):
        b = r * 32
        for i in range(8): dr(k, b + i * 4, i); fif(k, b + i * 4, i); near(k, b + i * 4, i)
        k.horn.seq(b, HORN, 78); k.horn.expr((b, 50), (b + 4, 90), (b + 11, 48), (b + 15, 86), (b + 20, 50), (b + 23, 84), (b + 27, 66), (b + 31, 40))
        k.cello.seq(b, CEL, 78); swells(k.cello, b, 8, 4, 52, 94); lift(k, b + 8); truck(k, b + 16, 0); truck(k, b + 20, 1); far(k, b)
    k.roadA.seq(8, A, 78); k.roadB.seq(20, B, 80); k.roadC.seq(40, C, 78); k.roadA.seq(52, A, 72); k.roadB.seq(64, B, 80); k.roadC.seq(72, C, 78)
    k.roadA.seq(80, 'G4/3 Bb4/1 Ab4/4 Ab4/3 F4/1 G4/3.5', 80); k.roadB.seq(80, 'Eb3/4 Eb3/4 F3/4 D3/3.5', 78); k.roadC.seq(80, 'Bb4/2 G4/2 C5/3 Bb4/1 C5/4 B4/3.5', 78)
    k.tutti.seq(80, 'Eb4+G4/3.9 r/.1 Eb4+C5/3.9 r/.1 F4+C5/3.9 r/.1 D4+B4/3.4', 74); k.tutti.expr((80, 30), (88, 88), (95, 30))
def night(F):
    k = Kit(F, SPEC); k.wind.n(0, 96, 60, 90)
    for r in range(3):
        b = r * 32
        for i in (0, 2, 4): k.drum.n(b + i * 4, .3, 33, 62).n(b + i * 4 + 2.5, .3, 33, 34)
        k.fifths.n(b, 7.5, FIF[0], 60).n(b + 16, 7.5, FIF[4], 58); k.fifths.expr((b, 30), (b + 4, 62), (b + 8, 25), (b + 16, 30), (b + 20, 60), (b + 24, 25))
        if r != 1: k.horn.seq(b + 21, 'C4/3 G4/1 Ab4/1:46 Eb4/5', 60)
        k.horn.expr((b + 20, 40), (b + 24, 66), (b + 31, 25))
def blackout(F):
    k = Kit(F, SPEC)      # 停電：一把大提琴、一面悶鼓
    for r in range(3):
        b = r * 32; k.drum.n(b, .3, 33, 70).n(b + 16, .3, 33, 56); k.cello.seq(b + 1, 'C3/4 G3/1 Ab3/2:50 Eb3/5 r/5 C3/4 D3/2 Eb3/2 C3/5', 66); k.cello.expr((b, 40), (b + 4, 70), (b + 13, 30), (b + 18, 40), (b + 24, 68), (b + 31, 24))
def aud(F):
    k = Kit(F, SPEC); F.cue(0, '短阻尼低鼓'); k.drum.hits(0, [(0, 100), (2.5, 62)], p=33); k.drum.fade((0, 2), (4, 0)); k.wind.n(4.5, 46, 60, 90)
    for i in range(1, 12):
        b = i * 4; dr(k, b, i); i > 1 and fif(k, b, [0, 0, 0, 1, 4, 5, 6, 7, 0, 1, 2, 3][i]); i in (5, 8, 9, 10, 11) and near(k, b, i)
    k.brush.n(4.9, .1, 60, 20); k.fifths.n(4.6, 3.2, FIF[0], 70); k.fifths.expr((4.6, 30), (6, 84)); F.cue(4.6, '能源中樞亮起'); k.horn.seq(8, 'r/1 C4/3 G4/1 Ab4/2:58 Eb4/5', 78)
    F.cue(12, '升降梯升上來'); lift(k, 12); F.cue(20, '守備班列隊走過'); F.cue(24, '兩小節完全無鼓'); k.horn.seq(21, 'Eb4/3 C4/4 D4/3 r/2 Eb4/2 G4/1 Ab4/1:60 G4/4 F4/3 D4/3.6', 78); k.horn.expr((8, 50), (12, 88), (20, 48), (23, 78), (31, 56), (36, 96), (47, 40), (56, 40)); far(k, 18)
    k.cello.seq(22, 'Eb3/2 Ab3/4 F3/2 D3/1.5', 70); F.cue(32, '運補車一出一進'); truck(k, 32, 0); truck(k, 36, 1); truck(k, 40, 0); truck(k, 44, 1)
    F.cue(48, '停在最初那盞舊燈'); k.cello.seq(48, 'C3/2.5 G3/1 Ab3/.5:54 Eb3/3.6', 74); k.cello.expr((20, 40), (26, 70), (32, 36), (48, 78), (52, 74), (56, 14)); k.drum.n(52.02, .3, 33, 64)
def exit_(F):
    k = Kit(F, SPEC); k.fifths.n(0, 5, ('C2', 'G2'), 76); k.fifths.expr((0, 88), (5, 8)); k.horn.n(0, 4.5, 'Eb4', 66); k.horn.expr((0, 70), (4.5, 8)); k.drum.n(0, .3, 33, 90)
def pickup(F):
    k = Kit(F, SPEC); k.cello.seq(1.5, 'G2/1.5 B2/1', 66); k.cello.expr((1, 30), (3.9, 84)); k.brush.n(2.5, .3, 60, 56).n(3.5, .32, 60, 80)
def event(F):
    k = Kit(F, SPEC); k.drum.n(0, .3, 33, 96); k.horn.seq(0, 'C4/1.5 G4/.5 Ab4/1:62 Eb4/4', 86); k.horn.expr((0, 70), (3, 100), (7, 12)); k.fifths.n(0, 6.5, ('C2', 'G2'), 72); k.fifths.expr((0, 50), (3, 84), (6.5, 10)); k.tutti.n(3, 3.6, ['Eb4', 'G4'], 60); k.tutti.expr((3, 30), (5, 76), (7, 10))
EVENT = '橋守住了'
