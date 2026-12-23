"""T03 無線電以北／技研機庫　112 BPM 4/4　F♯ 小調。音型：F♯–C♯–D–A。三種琶音長度互不相等（12／10／14 個 16 分音符）"""
from . import Kit
from engine import synths as S
from functools import partial
def lead(f, d, v, r): return S.lp_synth(f, d, v, r, fc=700, env=2200, dec=5, rel=.18, res=1.1)
def lowcar(f, d, v, r): return S.lp_synth(f, d, v, r, fc=180, env=900, dec=6, rel=.08, res=1.9)
def farpad(f, d, v, r): return S.lp_pad(f, d, v, r, fc=1500)
def shimmer(f, d, v, r): return S.beat_merge(f, d, v, r, 1.2, 1.0)
TRK = dict(id='T03', title='無線電以北', style='技研機庫', bpm=112, bpb=4, sig=(4, 4), bars=32, key='F♯ minor',
           ir=dict(rt=(1.4, 2.4, 1.9), pre=.03, early=.25), aud_bars=16)
SPEC = dict(
    relay=dict(inst=S.relay, pk=-13, lvl=-28, pan=.3, send=-15, layer='L1', hum=0, vh=8, hp=300),
    glass=dict(inst=S.fm_glass, lvl=-22, pan=-.35, send=-9, layer='L1', hum=1),
    hum=dict(inst=S.rack_hum, lvl=-38, send=-60, layer='AMB', hum=0, width=1),
    lift=dict(inst=S.lp_synth, lvl=-26, pan=-.5, send=-10, layer='L2', hum=0),
    truck=dict(inst=lowcar, lvl=-23, pan=.45, send=-16, layer='L2', hum=0),
    arp=dict(inst=S.lp_synth, lvl=-26, pan=.5, send=-13, layer='L3', hum=0),
    sub=dict(inst=S.sub, lvl=-23.5, send=-60, layer='L3', width=0, hum=0),
    pad=dict(inst=S.lp_pad, lvl=-27, send=-10, layer='L3', width=1.3, hp=160),
    kick=dict(inst=S.ekick, lvl=-22, send=-30, layer='L4', width=0, hum=0),
    hat=dict(inst=S.tick, pk=-16, lvl=-33, pan=.25, send=-20, layer='L4', hum=1),
    far=dict(inst=S.ping, lvl=-28, pan=-.6, send=-2, layer='L4', hum=2),
    farpad=dict(inst=farpad, lvl=-30, send=-3, layer='L4', width=1.4, hp=350),
    roadA=dict(inst=S.fm_glass, lvl=-23, pan=-.55, send=-8, layer='L5', hum=2),
    roadB=dict(inst=lead, lvl=-24, pan=.55, send=-9, layer='L5', hum=2),
    roadC=dict(inst=shimmer, lvl=-26, send=-7, layer='L5', width=1.3),
    beat=dict(inst=S.beat_merge, lvl=-22, send=-9, layer='EVT', width=1.2),
    wand=dict(inst=S.bowl_drop, lvl=-24, pan=-.25, send=-9, layer='L1', hum=8),
)
C = [('F#4', 'C#5', 'G#5', 'A5', 'E5'), ('D4', 'A4', 'E5', 'F#5', 'C#5'), ('A4', 'E5', 'G#5', 'B5', 'C#5'), ('E4', 'B4', 'G#5', 'C#6', 'F#5')]
CL = [('F#2', 'C#3', 'A3', 'E3'), ('D2', 'A2', 'F#3', 'C#3'), ('A2', 'E3', 'C#4', 'B3'), ('E2', 'B2', 'G#3', 'F#3')]
SUBR = ['F#1', 'D1', 'A1', 'E1']
REL = [0, 3, 10, 16, 19, 22, 26]
def relaybars(k, b, v=78, full=1):
    for j, x in enumerate(REL):
        if full or j in (0, 1, 3, 4): k.relay.n(b + x / 4, .05, 84 if j not in (2, 6) else 79, v if j in (0, 3) else v - 24)
def arps(k, b, bars, v=74, g=True, a=True):
    """b 起 bars 小節；每輪 8 小節重新對齊一次，中間自由錯位。"""
    for s in range(bars * 16):
        c = C[(s // 32) % 4]; x = s % 12; i = {0: 0, 2: 1, 3: 2, 5: 3, 7: 4, 8: 1, 10: 2}.get(x)
        if g and i is not None: k.glass.n(b + s / 4, .3, c[i], v + (10 if x == 0 else -8 if x in (3, 8) else 0))
        x = s % 10; c = CL[(s // 32) % 4]; i = {0: 0, 3: 1, 4: 2, 6: 3, 8: 2}.get(x)
        if a and i is not None: k.arp.n(b + s / 4, .18, c[i], 62 + (14 if x == 0 else 0) + int(12 * (s % 128) / 128))
def pads(k, b, n=4, v=70):
    for i in range(n): k.pad.n(b + i * 8, 7.8, [('A3', 'C#4', 'E4'), ('F#3', 'C#4', 'E4'), ('A3', 'B3', 'E4'), ('F#3', 'B3', 'E4')][i % 4], v)
def subs(k, b, n=4):
    for i in range(n): r = SUBR[i % 4]; k.sub.n(b + i * 8, 2.4, r, 88).n(b + i * 8 + 3.5, 2.2, r, 72).n(b + i * 8 + 6.5, 1, r, 78)
def near(k, b, i): k.kick.hits(b, [(0, 92), (2.5, 70)] if i % 2 == 0 else [(.75, 60), (2, 88)], p=30); k.hat.hits(b, [(.5, 50), (1.5, 62), (1.75, 34), (3, 50), (3.5, 60)], p=60)
def far(k, b): k.far.n(b + 2, 1, 'C#6', 60).n(b + 10.5, 1, 'A5', 52).n(b + 19, 1, 'E6', 50); [k.farpad.n(b + j * 16, 15, q, 66) for j, q in enumerate((('C#5', 'E5'), ('E5', 'B5')))]
def lift(k, b):
    for j, n in enumerate(['F#3', 'A3', 'C#4', 'F#3', 'B3', 'D4', 'F#3', 'C#4', 'E4', 'A3', 'E4', 'F#4', 'A3', 'F#4', 'G#4', 'C#5']): k.lift.n(b + j * .5, .2, n, 48 + 3 * j)
def truck(k, b, i): k.truck.seq(b, ('F#2/.5 F#2/.5 r/.5 A2/.5 B2/.5 C#3/1.5', 'C#3/.5 B2/.5 r/.5 A2/.5 E2/.5 F#2/1.5')[i], 84, leg=.7)
A = 'F#5/2.5 C#6/.5 D6/1:54 A5/3.5 r/.5'; B = 'C#4/.5 E4/.5 F#4/1.5 A4/.5 G#4/1 E4/1 F#4/3'
def loop(F):
    k = Kit(F, SPEC); k.hum.n(0, 128, 60, 80)
    for r in range(4):
        b = r * 32; arps(k, b, 8); pads(k, b); subs(k, b); far(k, b); lift(k, b + 16); truck(k, b + 8, 0); truck(k, b + 12, 1); truck(k, b + 28, r % 2)
        for i in range(8): near(k, b + i * 4, i); i % 2 or relaybars(k, b + i * 4, 78, r != 0)
    k.roadA.seq(8, A, 78); k.roadA.seq(24, A, 74); k.roadB.seq(40, B, 78); k.roadB.seq(56, B, 76)
    k.roadC.n(72, 7.5, ['F#4', 'C#5'], 76).n(88, 7.5, ['E4', 'B4'], 74)
    k.roadA.seq(96, A, 80); k.roadB.seq(104, B, 80); k.roadC.n(112, 7.6, ['C#5', 'E5'], 76).n(120, 7.4, ['G#4', 'B4'], 74); k.roadA.seq(112, 'A5/2.5 E6/.5 F#6/1:54 C#6/4 B5/2.5 G#5/.5 E5/1 C#5/3.5', 78); k.roadB.seq(114, 'C#4/2 E4/3.5 r/.5 G#4/1.5 F#4/.5 E4/2 C#4/3', 74)
def night(F):
    k = Kit(F, SPEC); k.hum.n(0, 128, 60, 80)
    for r in range(4):
        b = r * 32
        for j in (0, 16): k.relay.n(b + j, .05, 84, 58).n(b + j + .75, .05, 84, 38)
        for s in range(0, 128, 12): c = C[(s // 32) % 4]; k.glass.n(b + s / 4, .4, c[0], 54).n(b + s / 4 + 1.25, .4, c[2 if s % 24 else 3], 40)
        k.pad.n(b, 14, ['A3', 'C#4'], 52).n(b + 16, 14, ['G#3', 'C#4'], 50); k.sub.n(b, 3, 'F#1', 56)
def blackout(F):
    k = Kit(F, SPEC)      # 停電：只剩手敲玻璃器皿與最後一個機械繼電器
    for b in range(0, 128, 16):
        k.wand.seq(b, 'F#4/2.5 C#5/.5 D5/1:42 A4/4', 70); k.relay.n(b + 10, .05, 82, 50)
        if b % 32: k.wand.seq(b + 11, 'C#5/1:40 A4/1:36 F#4/2:48')
def aud(F):
    k = Kit(F, SPEC); F.cue(0, '繼電器吸合'); k.relay.hits(0, [(0, 92), (.75, 66), (2.5, 78), (4, 92), (4.75, 66), (5.5, 74)], d=.05, p=84); k.relay.fade((0, 7), (6, 6), (8, 0), (54, 0), (57, 6))
    k.glass.seq(6.5, 'C#5/.5:56 E5/.5:62 G#5/.5:68', leg=.8); k.hum.n(6.4, 51, 60, 80); F.cue(8, '能源中樞亮起')
    arps(k, 8, 2, g=True, a=False); 
    for i in range(2, 14, 2): relaybars(k, i * 4, 74)
    arps(k, 16, 8, 72); [k.glass.n(48 + s / 4, .3, C[0][{0: 0, 2: 1, 3: 2, 5: 3, 7: 4, 8: 1, 10: 2}[s % 12]], 66 - s // 2) for s in range(28) if s % 12 in (0, 2, 3, 5, 7, 8, 10)]
    F.cue(16, '升降梯升上來'); lift(k, 16); pads(k, 16, 4); k.pad.n(48, 7, ('A3', 'C#4', 'E4'), 66); subs(k, 16, 4); k.sub.n(48, 2.4, 'F#1', 84)
    F.cue(28, '守備班列隊走過'); [near(k, i * 4, i) for i in range(7, 13)]; k.far.n(30, 1, 'C#6', 64).n(38.5, 1, 'A5', 56).n(47, 1, 'E6', 52); k.farpad.n(28, 11, ['C#5', 'E5'], 66)
    F.cue(38, '運補車一出一進'); truck(k, 38, 0); truck(k, 42, 1); truck(k, 46, 0)
    F.cue(48, '拍頻開始靠攏'); k.beat.n(46, 14.5, 'F#4', 84, start=9., at=.68); F.cue(56, '停在最初那盞舊燈：兩音合成一音'); k.glass.n(56, 3, 'F#5', 66); k.relay.n(61, .05, 84, 78)
def exit_(F):
    k = Kit(F, SPEC); k.pad.n(0, 4, ['F#3', 'C#4', 'G#4'], 70); k.glass.n(0, 1, 'F#5', 70).n(.5, 1, 'C#5', 50); k.sub.n(0, 2.5, 'F#1', 76); k.relay.n(4, .05, 84, 60)
def pickup(F):
    k = Kit(F, SPEC); k.relay.hits(0, [(0, 80), (.75, 56), (4, 84), (4.75, 60)], p=84); k.glass.seq(5.5, 'A4/.5:50 C#5/.5:56 E5/.5:62 G#5/.5:68 B5/.5:74', leg=.8)
def event(F):
    k = Kit(F, SPEC); k.beat.n(0, 7.5, 'F#4', 84, start=11., at=.5); k.relay.n(3.75, .05, 84, 92); k.glass.seq(3.75, 'F#5/1 C#6/.5 A5/2', 76); k.sub.n(3.75, 3, 'F#1', 80)
EVENT = '研發完成（拍頻合一）'
