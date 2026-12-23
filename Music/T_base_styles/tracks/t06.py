"""T06 沿線各自亮燈／聚落聯防　96 BPM 4/4 微搖擺（反拍 58%）　B♭ 大調。音型：B♭–F–G–D。每四小節最後一整拍留白，由遠方聚落回答"""
from . import Kit
from engine import synths as S
TRK = dict(id='T06', title='沿線各自亮燈', style='聚落聯防', bpm=96, bpb=4, sig=(4, 4), bars=24, key='B♭ major', swing=.58,
           ir=dict(rt=(.9, 1.0, .6), pre=.012, early=.7), aud_bars=14)
SPEC = dict(
    ride=dict(inst=S.brush_ride, lvl=-29.5, send=-22, layer='L1', width=1.2, hum=8),
    ep=dict(inst=S.wood_ep, lvl=-21.5, pan=-.32, send=-16, layer='L1', width=0, hum=8),
    air=dict(inst=S.town_air, lvl=-37, send=-60, layer='AMB', width=1.3, hum=0),
    lift=dict(inst=('sf', 0, 45), lvl=-24, pan=.15, send=-15, layer='L2'),
    truck=dict(inst=('sf', 17, 71, .5), lvl=-23, pan=.45, send=-14, layer='L2', width=.4),
    bass=dict(inst=('sf', 0, 32), lvl=-21, send=-26, layer='L3', width=.15, lp=2600, hum=8),
    finger=dict(inst=('sf', 0, 32), lvl=-21, pan=-.1, send=-13, layer='L1', width=.3, eq=[(110, -8, .7), (900, 9, .6)], hum=9),
    bcl=dict(inst=('sf', 17, 71, .5), lvl=-22.5, pan=.35, send=-13, layer='L3', width=.4),
    gtr=dict(inst=('sf', 0, 26), lvl=-27, pan=.62, send=-17, layer='L3', width=.4),
    kit=dict(inst=('sf', 128, 40), lvl=-23.5, pan=.05, send=-22, layer='L4', width=.7, hum=8),
    far=dict(inst=('sf', 0, 11), lvl=-26, pan=-.65, send=0, layer='L4'),
    roadA=dict(inst=('sf', 17, 71), lvl=-24, pan=-.55, send=-11, layer='L5', width=.4),
    roadB=dict(inst=('sf', 0, 26), lvl=-24, pan=.6, send=-13, layer='L5'),
    roadC=dict(inst=('sf', 17, 59), lvl=-25.5, pan=.1, send=-9, layer='L5', width=.5),
)
EP = [('D4', 'F4', 'G4'), ('Bb3', 'D4', 'F4'), ('Bb3', 'D4', 'G4'), ('Bb3', 'Eb4', 'G4'), ('C4', 'F4', 'A4'), ('Bb3', 'D4', 'F4', 'A4'), ('Bb3', 'Eb4', 'G4'), ('A3', 'Eb4', 'G4')]
BL = ['Bb1/1.9 F2/1 D2/.9', 'G1/1.9 D2/1 F2/.9', 'Eb2/1.9 Bb1/1 C2/.9', 'F1/1.4 C2/.5 F2/.9 r/1', 'D2/1.9 A1/1 F2/.9', 'G1/1.9 D2/.9 G2/1', 'C2/1.9 G1/.9 Bb1/1', 'F1/1.4 A1/.5 C2/.9 r/1']
TOP = 'Bb4/1.5 F5/.5 G5/1:60 D5/2.5 r/.5 F5/.5 D5/.5 Bb4/1 G4/2 C5/1.5 Bb4/1 r/2.5'   # 16 拍；第 4 小節第 4 拍留白
TOP2 = 'A4/1 D5/.5 F5/1.5 E5/.5:58 D5/1.5 Bb4/1 r/2 Bb4/1 D5/.5 Eb5/1.5 G4/1 A4/1.5 r/2.5'
def comp(k, b, i, v=62):
    c = EP[i % 8]
    if i % 4 == 3: k.ep.n(b, .9, c, v).n(b + 1.5, 1.2, c, v + 4)
    elif i % 2 == 0: k.ep.n(b, 1.3, c, v).n(b + 2.5, .9, c, v - 8)
    else: k.ep.n(b + .5, .4, c, v - 10).n(b + 1.5, 1.4, c, v)
def ride(k, b, i, v=80):
    if i % 4 == 3: k.ride.n(b, 1.3, 60, v).n(b + 1.5, 1.2, 60, v - 14)
    else: k.ride.n(b, 1.85, 60, v).n(b + 2, 1.85, 60, v - 16)
def bass(k, b, i): k.bass.seq(b, BL[i % 8], 84, leg=.93)
def gt(k, b, i):
    c = EP[i % 8]
    k.gtr.n(b + 1, .22, c[-3:], 66)
    if i % 4 != 3: k.gtr.n(b + 3, .2, c[-3:], 58)
    if i % 4 == 1: k.gtr.n(b + 3.5, .3, c[-3:], 46)
BC = 'r/3.5 D3/.5 F3/1 G3/.5 Bb3/1 r/1.5 r/3.5 Bb2/.5 Eb3/1 C3/1.5 r/1.5'; BC2 = 'r/3 A2/.5 C3/.5 D3/1.5 F3/.5 G3/1.5 r/.5 r/3 G2/.5 Bb2/.5 C3/1.5 Eb3/1.4 r/1.1'
def lift(k, b): k.lift.seq(b, 'Bb2/.5 D3/.5 F3/.5 G3/.5 Bb3/.5 D4/.5 F4/.9', 72, leg=.7)
def truck(k, b, i): k.truck.seq(b, ('Bb1/.5 r/.25 Bb1/.25 D2/.5 F2/1 r/.5', 'F2/.5 r/.25 D2/.25 C2/.5 Bb1/1 r/.5')[i], 84, leg=.8)
def kit(k, b, i):
    q = i % 4 == 3
    k.kit.hits(b, [(0, 62), (2.5, 44)] if not q else [(0, 62)], p=36).hits(b, [(1, 64), (3, 70)] if not q else [(1, 60), (2.5, 66)], p=38).hits(b, [(1, 40), (3, 44)] if not q else [(1, 40)], p=44)
def reply(k, b, i): k.far.seq(b + 3, ('F5/.5:66 D5/.5:78', 'C5/.5:66 F5/.5:78')[i % 2], 74, leg=1.6)
A = 'r/.5 F4/.5 Bb4/1 C5/.5 D5/1 Bb4/.5 G4/1 F4/1.5 r/1.5'; B = 'F4/.5 G4/.5 Bb4/.5 C5/1 Bb4/.5 G4/1 Eb4/.5 F4/.5 G4/2 r/1'; C = 'D5/1.5 C5/.5 Bb4/1:60 F4/2 r/.5 G4/.5 A4/1 r/1'
def body(k, b, bars, i0=0, top=True):
    for i in range(i0, i0 + bars): q = b + (i - i0) * 4; ride(k, q, i); comp(k, q, i); bass(k, q, i); gt(k, q, i); kit(k, q, i)
    for i in range(i0, i0 + bars):
        if i % 4 == 3: reply(k, b + (i - i0) * 4, i // 4)
def loop(F):
    k = Kit(F, SPEC); k.air.n(0, 96, 60, 90)
    for r in range(3):
        b = r * 32; body(k, b, 8); k.ep.seq(b, TOP, 84); k.ep.seq(b + 16, TOP2, 82); k.bcl.seq(b, BC, 80); k.bcl.seq(b + 16, BC2, 80); lift(k, b + 8); truck(k, b + 12, 0); truck(k, b + 28, 1); truck(k, b + 20, 0)
    k.roadA.seq(4, A, 78); k.roadB.seq(20, B, 80); k.roadC.seq(36, C, 78); k.roadA.seq(52, A, 74)
    k.roadA.seq(64, 'Bb4/1.5 F5/.5 G5/1:62 D5/3 r/2', 80); k.roadB.seq(68, 'r/2 F4/.5 G4/.5 Bb4/1 G4/2 r/2', 80); k.roadC.seq(72, 'G4/1 Bb4/1 C5/1 D5/1.5 C5/2 r/1.5', 78)
    k.roadA.seq(80, 'A4/1 D5/1 F5/2 D5/2.5 r/1.5 Eb5/1.5 D5/.5 C5/2 D5/2.5 r/1.5', 78); k.roadB.seq(80, 'F4/2 A4/1.5 r/.5 Bb4/2 A4/1.5 r/.5 G4/2 Bb4/1.5 r/.5 A4/2.5 r/1.5', 72); k.roadC.seq(80, 'D4/4 F4/3 r/1 G4/4 G4/2.5 r/1.5', 72)
def night(F):
    k = Kit(F, SPEC); k.air.n(0, 96, 60, 80)
    for r in range(3):
        b = r * 32
        for i in range(8):
            if i % 4 != 3: k.ride.n(b + i * 4, 2.4, 60, 60)
            if i % 2 == 0: k.ep.n(b + i * 4, 3, EP[i][:3], 44); k.bass.seq(b + i * 4, ['Bb1/3', 'Eb2/3', 'D2/3', 'C2/3'][i // 2], 58)
        k.ep.seq(b + 1, 'Bb4/1.5 F5/.5 G5/1:44 D5/3', 58); r % 2 or k.ep.seq(b + 17, 'A4/1 D5/.5 F5/2', 50); reply(k, b + 12, 0); k.bcl.seq(b + 22, 'D3/1 F3/.5 G3/2', 52)
def blackout(F):
    k = Kit(F, SPEC)      # 停電：電鋼琴不響，只剩指彈低音與刷鈸，還是把那一拍留給鄰居
    for r in range(3):
        b = r * 32; k.finger.seq(b, 'Bb2/3 F3/1 G3/1:46 D3/4 r/7', 66); k.finger.seq(b + 16, 'Bb2/2.5 D3/.5 Eb3/2 r/3 F2/3 r/5', 60)
        for i in (0, 2, 4, 6): k.ride.n(b + i * 4, 2.6, 60, 52)
def aud(F):
    k = Kit(F, SPEC); F.cue(0, '刷鈸一圈'); k.ride.n(0, 4.7, 60, 100, turns=1); k.ride.fade((0, 7.5), (4.8, 6), (7, 0), (46, 0), (48, 7), (56, 6)); k.ep.seq(5, 'D4/.5:56 F4/.5:62 A4/.5:66 C5/.5:70 F4/1:58', leg=.9); k.air.n(5, 44, 60, 80)
    F.cue(8, '能源中樞亮起'); body(k, 8, 4, 0); k.ep.seq(8, TOP, 84); F.cue(16, '升降梯升上來'); lift(k, 16)
    body(k, 24, 6, 0); k.kit.notes = [x for x in k.kit.notes if x.b >= 20]; k.ep.seq(24, TOP, 80); k.ep.seq(40, 'A4/1 D5/.5 F5/1.5 E5/.5:58 D5/1.5 Bb4/1', 78); k.bcl.seq(8, BC, 78); k.bcl.seq(24, BC, 82)
    F.cue(24, '守備班列隊走過'); F.cue(36, '運補車一出一進'); truck(k, 36, 0); truck(k, 41, 1); truck(k, 44, 0); F.cue(39, '整整一拍，另一個聚落回答')
    F.cue(48, '停在最初那盞舊燈'); k.ride.n(48, 4.2, 60, 76, turns=1); k.ep.seq(48, 'Bb4/1.5 F5/.5 G5/1:46 D5/4', 66); k.ep.n(48, 3, ('D4', 'F4'), 42).n(51, 4.4, ('Bb3', 'F4'), 42); k.bass.n(48, 3, 'Bb1', 66)
def exit_(F):
    k = Kit(F, SPEC); k.ep.n(0, 5, ('Bb3', 'D4', 'F4', 'A4'), 64); k.bass.n(0, 4, 'Bb1', 76); k.bcl.n(0, 3.5, 'D3', 60); k.ride.n(0, 5, 60, 70); k.far.seq(4, 'F5/.5:50 D5/1:56')
def pickup(F):
    k = Kit(F, SPEC); k.ride.n(0, 3.6, 60, 60); k.bass.seq(2, 'F1/.5:60 A1/.5:66 C2/.5:72 A1/.5:76', leg=.8); k.ep.n(3.5, .4, ('Eb4', 'G4'), 58)
def event(F):
    k = Kit(F, SPEC); k.ep.seq(0, 'Bb4/1.5 F5/.5 G5/1:62 D5/3', 84); k.ep.n(0, 2.8, ('D4', 'F4'), 60).n(3, 3, ('Bb3', 'F4'), 58); k.bass.n(0, 2.8, 'Bb1', 84).n(3, 3, 'G1', 76); k.ride.n(0, 2.8, 60, 80); k.roadA.seq(3.5, 'F4/.5 Bb4/2', 66); k.far.seq(6, 'F5/.5:56 Bb5/1:62')
EVENT = '下一個聚落亮燈'
