"""T08 千窗復明／主城重建　76 BPM 4/4　D 大調。音型：D–A–B–F♯ 原形；大合奏只說到 B，F♯ 留給最後那一枚琴鍵"""
from . import Kit, swells
from engine import synths as S
TRK = dict(id='T08', title='千窗復明', style='主城重建', bpm=76, bpb=4, sig=(4, 4), bars=24, key='D major',
           ir=dict(rt=(2.4, 2.1, 1.1), pre=.028, early=.4), aud_bars=12)
CENTS = [3, -5, -7, 6, 4, -9, 5, -4, 8, 6, -3, -6]       # 舊鋼琴：每個音級固定的輕微走音（分）
det = lambda p: CENTS[p % 12] + ((p // 12) % 2) * 2
SPEC = dict(
    piano=dict(inst=('sf', 8, 0), lvl=-20.5, pan=-.18, send=-15, layer='L1', width=.7, detune=det, lp=5200, hum=9),
    key=dict(inst=S.key_noise, lvl=-40, pan=-.18, send=-40, layer='L1', width=0, hum=9),
    viola=dict(inst=('sf', 17, 41), lvl=-24, pan=.32, send=-12, layer='L1', width=.5),
    air=dict(inst=S.city_air, lvl=-38, send=-60, layer='AMB', width=1.3, hum=0),
    lift=dict(inst=('sf', 0, 46), lvl=-26, pan=-.5, send=-12, layer='L2'),
    truck=dict(inst=('sf', 17, 70), lvl=-24, pan=.45, send=-13, layer='L2', detune=lambda p: 14),
    div1=dict(inst=('sf', 31, 49), lvl=-24.5, pan=-.4, send=-9, layer='L3', width=1.1),
    div2=dict(inst=('sf', 31, 49), lvl=-25, pan=.42, send=-9, layer='L3', width=1.1),
    low=dict(inst=('sf', 41, 49), lvl=-23.5, send=-11, layer='L3', width=1.2, lp=4200),
    horn=dict(inst=('sf', 17, 60), lvl=-23, pan=.28, send=-9, layer='L4', lp=4600),
    boom=dict(inst=('sf', 8, 116), lvl=-26, send=-10, layer='L4', lp=500),
    glock=dict(inst=('sf', 0, 9), lvl=-29, pan=-.55, send=-6, layer='L4', width=1.3, lp=9000),
    far=dict(inst=('sf', 21, 49), lvl=-29, pan=.3, send=-2, layer='L4', width=1.4, lp=5000),
    roadA=dict(inst=('sf', 17, 68), lvl=-24.5, pan=-.55, send=-9, layer='L5', width=.4, lp=6000),
    roadB=dict(inst=('sf', 0, 8), lvl=-25, pan=.58, send=-8, layer='L5'),
    roadC=dict(inst=('sf', 17, 42), lvl=-23, pan=.08, send=-9, layer='L5', width=.5),
    tutti=dict(inst=('sf', 21, 48), lvl=-24, send=-7, layer='L5', width=1.4, lp=6500),
)
PN = 'D4/2.5 A4/.5 B4/1:50 F#4/4 B3/2 F#4/1 A4/1:54 E4/3.5 r/.5 G4/2 D5/1 E5/1:54 B4/2 A4/1.5 r/.5 G4/1.5 E4/.5 B4/2 A4/3.5 r/.5'
LH = ['D3', 'A2', 'B2', 'F#2', 'G2', 'F#2', 'E2', 'A2']; LO = ['D2', 'C#2', 'B1', 'F#2', 'G2', 'F#2', 'E2', 'A1']; LT = ['A2', 'A2', 'F#2', 'C#3', 'D3', 'A2', 'B2', 'E2']
D1 = 'F#4/3 G4/1 E4/4 D4/3 E4/1 C#4/4 D4/3 B3/1 A3/4 G3/3 B3/1 D4/2 C#4/1.8'; D2 = 'A3/4 A3/3 G3/1 F#3/4 A3/4 B3/2 G3/2 F#3/4 E3/2 G3/2 A3/3.8'
HN = 'r/4 A3/3 C#4/1 D4/3 B3/1 A3/4 B3/3 D4/1 D4/4 B3/3 E4/1 D4/2 C#4/1.8'
def pno(k, b, txt=PN, v=78, lh=1, shift=0):
    n0 = len(k.piano.notes); k.piano.seq(b, txt, v, leg=1.15); [k.key.n(x.b, .05, 60, x.v) for x in k.piano.notes[n0:]]
    if lh: [k.piano.n(b + i * 4 + (.02), 3.6, LH[i], v - 24) for i in range(8)]
def glk(k, b, i, v=60):
    g = [('D5', 'A5', 'F#6'), ('E5', 'A5', 'C#6'), ('F#5', 'B5', 'D6'), ('C#6', 'E6', 'A5'), ('D6', 'G6', 'B5'), ('A5', 'D6', 'F#6'), ('B5', 'E6', 'G6'), ('A5', 'E6', 'C#6')][i % 8]
    k.glock.n(b + 1, 1, g[0], v - 8).n(b + 1.75, 1, g[1], v - 14).n(b + 2.5, 1.4, g[2], v)
def lowb(k, b, i, v=72): k.low.n(b, 3.85, (LO[i % 8], LT[i % 8]) if LO[i % 8] != LT[i % 8] else LO[i % 8], v)
def lift(k, b): k.lift.seq(b, 'G2/.5 B2/.5 D3/.5 G3/.5 A3/.5 D4/.5 F#4/.5 A4/.5 D5/3', 68, leg=2)
def truck(k, b, i): k.truck.seq(b, ('B2/1 F#2/.5 A2/.5 B2/1.5 r/.5', 'E2/1 G2/.5 B2/.5 A2/1.5 r/.5')[i], 78, leg=.85)
def far(k, b): k.far.n(b + 4, 7.8, ('A4', 'E5'), 60).n(b + 20, 7.8, ('A4', 'D5'), 62); k.far.expr((b + 4, 12), (b + 8, 78), (b + 12, 12), (b + 20, 12), (b + 24, 82), (b + 28, 12))
def boom(k, b, i): k.boom.n(b, 1, 36, 66 if i % 4 == 0 else 46) if i % 2 == 0 else None
VA = 'r/1 A3/3 E4/3 C#4/1 D4/4 r/4 B3/2 D4/2 D4/3 E4/1 E4/2 G4/2 E4/3 r/1'
A = 'r/.5 F#5/1.5 E5/.5 C#5/1.5 A4/.5 B4/.5 E5/2.5 r/.5'; B = 'D5/.5 F#5/.5 A5/1 G5/.5 F#5/.5 D5/1 C#5/.5 E5/.5 A5/2.5 r/.5'; C = 'B2/2.5 F#3/.5 G3/1:60 D3/3.5 r/.5'
def loop(F):
    k = Kit(F, SPEC); k.air.n(0, 96, 60, 90)
    for r in range(3):
        b = r * 32; pno(k, b, v=78 + r); k.viola.seq(b, VA, 74); swells(k.viola, b, 8, 4, 45, 88); k.div1.seq(b, D1, 72); k.div2.seq(b, D2, 72); k.horn.seq(b, HN, 74)
        for q in ('div1', 'div2'): getattr(k, q).expr((b, 50), (b + 6, 80), (b + 15, 52), (b + 20, 92), (b + 31, 48))
        k.horn.expr((b + 4, 46), (b + 10, 84), (b + 16, 54), (b + 22, 94), (b + 31, 44))
        for i in range(8): lowb(k, b + i * 4, i); glk(k, b + i * 4, i) if i % 2 or r == 2 else None; boom(k, b + i * 4, i)
        lift(k, b + 16); truck(k, b + 8, 0); truck(k, b + 24, 1); far(k, b)
    k.low.expr((0, 72), (96, 72)); k.roadA.seq(4, A, 76); k.roadB.seq(24, 'E5/.5 G5/.5 B5/1 A5/.5 G5/.5 E5/1 D5/.5 E5/.5 A5/2.5 r/.5', 74); k.roadC.seq(48, C, 80); k.roadA.seq(36, A, 74); k.roadB.seq(64, B, 76)
    k.roadC.seq(72, 'B2/2.5 F#3/.5 A3/1:60 C#3/3.5', 80); k.roadA.seq(80, 'G4/2 B4/2 A4/2 D5/2 E5/2 B4/2 D5/2 C#5/1.8', 78); k.roadB.seq(80, 'B5/1 D6/1 G5/1 B5/1 A5/1 D6/1 F#5/1 A5/1 G5/1 B5/1 E5/1 G5/1 A5/1 D6/1 E6/1.8', 68); k.roadC.seq(80, 'G2/2 D3/2 F#2/2 D3/2 E2/2 B2/2 A2/3.8', 78)
    k.tutti.seq(80, 'B4+D5/3.9 r/.1 A4+D5/3.9 r/.1 G4+B4/3.9 r/.1 D5+A4/1.9 r/.1 C#5+A4/1.7', 76); k.tutti.expr((80, 26), (88, 84), (92, 90), (95.8, 34)); k.roadC.expr((0, 84), (96, 84)); k.roadA.expr((0, 84), (96, 84))
def night(F):
    k = Kit(F, SPEC); k.air.n(0, 96, 60, 80)
    for r in range(3):
        b = r * 32; pno(k, b, 'D4/2.5 A4/.5 B4/1:38 F#4/8 r/4 G4/2 D5/1 E5/1:40 B4/6 r/6', 56, 0); k.piano.n(b, 5, 'D3', 40).n(b + 16, 5, 'G2', 40); r % 2 == 0 and k.viola.seq(b + 8, 'D4/4 C#4/4', 50); k.glock.n(b + 14, 1, 'A5', 34).n(b + 29, 1, 'D6', 30)
    k.viola.expr((0, 40), (96, 40))
def blackout(F):
    k = Kit(F, SPEC)      # 停電：整座城只剩這台舊鋼琴
    for r in range(3):
        b = r * 32; pno(k, b, 'D4/5 A4/1 B4/2:36 F#4/10 r/6 D4/2 E4/2 r/4', 58, 0)
def aud(F):
    k = Kit(F, SPEC); F.cue(0, '舊鋼琴單音'); pno(k, 0, 'D4/2.5:82 A4/1.5:70 r/.2 B4/1.3:56 F#4/2:70', lh=0); k.piano.n(4.05, 3.6, 'D3', 56); k.piano.fade((0, 5), (4, 3), (8, 0), (39, 0), (41, 7)); k.air.n(4, 40, 60, 80); k.viola.seq(4.1, 'F#4/3.8', 70); k.viola.expr((4, 20), (6, 84), (8, 50), (20, 84)); F.cue(4, '能源中樞亮起')
    pno(k, 8, PN, 76); k.piano.notes = [x for x in k.piano.notes if x.b < 39.4]; k.key.notes = [x for x in k.key.notes if x.b < 39.4]
    k.div1.seq(8, D1, 70); k.div2.seq(8, D2, 70); [lowb(k, 8 + i * 4, i) for i in range(1, 8)]; F.cue(12, '升降梯升上來'); k.lift.seq(12, 'A2/.5 C#3/.5 E3/.5 A3/.5 B3/.5 C#4/.5 E4/.5 A4/.5 B4/3', 68, leg=2)
    k.horn.seq(8, HN, 76); F.cue(20, '守備班列隊走過'); [boom(k, 20 + i * 4, i) for i in range(5)]; far(k, 8); [glk(k, 8 + i * 4, i, 50 + 3 * i) for i in range(3, 8)]
    F.cue(28, '運補車一出一進'); k.truck.seq(28, 'D3/1 A2/.5 D3/.5 F#2/1.5 r/.5 E2/1 G2/.5 B2/.5 E3/1.5', 80, leg=.85)
    for q in ('div1', 'div2', 'horn'): getattr(k, q).expr((8, 44), (20, 72), (30, 80), (36, 92), (39.6, 84), (40, 10))
    k.low.expr((8, 56), (30, 74), (36, 84), (39.6, 76), (40, 10)); F.cue(36, '一萬盞窗燈（合奏說到 B 為止）'); k.far.seq(36, 'D5+D6/1.9 r/.1 A5+C#5/.95 r/.05 B5/.7', 84); k.far.expr((28.1, 56), (36, 92), (39.6, 80), (40, 8)); k.glock.seq(36, 'D6/1.5 A6/.5 B6/1', 72)
    F.cue(40, '全城熄回一枚琴鍵，停在最初那盞舊燈'); k.piano.n(42, 5, 'F#4', 66); k.key.n(42, .05, 60, 70)
def exit_(F):
    k = Kit(F, SPEC); k.low.n(0, 5, ('D2', 'A2'), 70); k.low.expr((0, 84), (5, 8)); k.div1.n(0, 5, 'A3', 64); k.div1.expr((0, 70), (5, 8)); k.piano.n(0, 5, 'D4', 70).n(3, 5, 'F#4', 50); k.key.n(0, .05, 60, 70).n(3, .05, 60, 50)
def pickup(F):
    k = Kit(F, SPEC); k.piano.seq(1, 'A3/1:50 B3/1:56 C#4/1:64', leg=1.1); k.key.hits(1, [0, 1, 2], v=50); k.viola.n(1, 2.9, 'E4', 56); k.viola.expr((1, 20), (4, 80))
def event(F):
    k = Kit(F, SPEC); pno(k, 0, 'D4/1.5 A4/.5 B4/1:60 F#4/4', 86, 0); k.horn.n(0, 3, 'F#3', 70).n(3, 4, 'A3', 74); k.horn.expr((0, 50), (4, 96), (7, 10)); k.low.n(0, 2.9, ('D2', 'A2'), 74).n(3, 4, ('D2', 'A2'), 74); k.low.expr((0, 50), (4, 90), (7, 10)); k.glock.seq(0, 'D5/1.5 A5/.5 B5/1 F#6/3', 66); k.div1.n(3, 4, ('D4', 'F#4'), 64); k.div1.expr((3, 40), (5, 80), (7, 10))
EVENT = '主城區復電'
