"""T05 水從山上來／水利與茶山同盟　84 BPM 4/4　D 宮調式（D E F♯ A B）。音型：D–A–B–F♯ 原形，由琴的走手音說出來。
全曲為新寫旋律；未取用墨竹戰鬥曲任何樂句。"""
from . import Kit
from engine import synths as S
def pipa(f, d, v, r): return S._body(S._pluck(f, d, v, r, t60=1.0, damp=.22, pos=.1, bright=8500, rel=.07, tail=.4), ((420, 140, .7), (900, 260, .5)))
def daruan(f, d, v, r): return S._body(S._pluck(f, d, v, r, t60=1.9, damp=.45, pos=.24, bright=2600, rel=.08, tail=.5), ((150, 60, .9), (330, 110, .5)))
TRK = dict(id='T05', title='水從山上來', style='水利與茶山同盟', bpm=84, bpb=4, sig=(4, 4), bars=24, loop_pk=-11.5, key='D 宮（D E F♯ A B）',
           ir=dict(rt=(1.5, 1.7, 1.0), pre=.024, early=.5), aud_bars=12)
SPEC = dict(
    qin=dict(inst=S.guqin, lvl=-21.5, pan=-.28, send=-13, layer='L1', width=0, hum=10),
    ruan=dict(inst=S.ruan, lvl=-23.5, pan=.32, send=-15, layer='L1', width=0, hum=8),
    water=dict(inst=S.water_run, lvl=-35, send=-60, layer='AMB', width=1.3, hum=0),
    lift=dict(inst=S.wheel_wood, lvl=-29, pan=-.55, send=-13, layer='L2'),
    truck=dict(inst=daruan, lvl=-23, pan=.5, send=-15, layer='L2', width=0),
    sheng=dict(inst=S.sheng, lvl=-25.5, pan=.12, send=-10, layer='L3', width=.6, hum=10, lp=7000),
    wheel=dict(inst=S.wheel_wood, lvl=-27, pan=-.5, send=-14, layer='L3', hum=5),
    bassqin=dict(inst=('sf', 0, 32), lvl=-22.5, send=-22, layer='L3', width=.2, lp=1800),
    modern=dict(inst=S.sub, lvl=-23.5, send=-60, layer='L3', width=0, hum=0),
    tang=dict(inst=S.tang_drum, lvl=-24, pan=.08, send=-14, layer='L4', width=.2),
    block=dict(inst=('sf', 0, 115), lvl=-31, pan=.45, send=-13, layer='L4'),
    bell=dict(inst=S.far_bell, lvl=-30, pan=-.6, send=-1, layer='L4', lp=3200),
    farsheng=dict(inst=S.sheng, lvl=-31, pan=.6, send=2, layer='L4', lp=2200),
    roadA=dict(inst=pipa, lvl=-24, pan=-.6, send=-13, layer='L5', width=0, hum=7),
    roadB=dict(inst=('sf', 0, 15), lvl=-25, pan=.6, send=-12, layer='L5'),
    roadC=dict(inst=('sf', 17, 73), lvl=-24.5, pan=.15, send=-8, layer='L5', width=.4, lp=6500),
)
RU = [('D3', 'A3', 'D4', 'F#4'), ('B2', 'F#3', 'B3', 'D4'), ('E3', 'B3', 'E4', 'A4'), ('A2', 'E3', 'A3', 'B3'), ('D3', 'A3', 'B3', 'F#4'), ('F#3', 'A3', 'B3', 'E4'), ('E3', 'B3', 'D4', 'E4'), ('A2', 'E3', 'A3', 'E4')]
BS = ['D2', 'B1', 'E2', 'A1', 'D2', 'F#1', 'E2', 'A1']
SH = [('A4', 'D5'), ('F#4', 'B4'), ('E4', 'B4', 'E5'), ('E4', 'A4', 'E5'), ('A4', 'D5', 'F#5'), ('A4', 'B4', 'E5'), ('B4', 'E5'), ('E4', 'A4', 'B4')]
def qin(k, b, i, v=84):
    """兩小節一句；slide 的單位是半音，數字越密代表走手越快。"""
    q = k.qin; i %= 4
    if i == 0: q.n(b, 2.4, 'D3', v, slide=[(0, -2), (.20, 0)]).n(b + 2.5, .9, 'A3', v - 14).n(b + 3.5, .9, 'B3', v - 30).n(b + 4.5, 3, 'F#3', v - 4, slide=[(0, 0), (.45, 0), (.8, -2), (1.15, 0)], vib=.12)
    if i == 1: q.n(b, 1.9, 'E3', v - 4, slide=[(0, -2), (.15, 0), (.8, 0), (1.05, 2)]).n(b + 2, .9, 'D3', v - 16).n(b + 3, .8, 'B2', v - 14).n(b + 4, 3.4, 'A2', v, slide=[(0, 2), (.35, 0)], vib=.1)
    if i == 2: q.n(b, .9, 'F#3', v - 6).n(b + 1, 1.9, 'A3', v, slide=[(0, -3), (.24, 0)], vib=.14).n(b + 3, .9, 'E3', v - 20).n(b + 4, 1.4, 'F#3', v - 8, slide=[(0, 0), (.4, 0), (.6, -2)]).n(b + 5.5, 2, 'B2', v - 10, vib=.1)
    if i == 3: q.n(b, 1.4, 'E3', v - 6, slide=[(0, -2), (.18, 0)]).n(b + 1.5, .9, 'D3', v - 18).n(b + 2.5, 1.4, 'E3', v - 12).n(b + 4, 3.2, 'A2', v - 2, vib=.1).n(b + 6, 1.6, 'E3', v - 26)
def ruan(k, b, i, v=72):
    a = RU[i % 8]; o = ([(0, 0), (.5, 2), (1, 1), (1.5, 3), (2, 2), (2.75, 1), (3.25, 2)], [(0, 0), (.75, 1), (1.25, 2), (1.5, 3), (2.5, 2), (3, 1), (3.5, 2)])[i % 2]
    for x, q in o: k.ruan.n(b + x, .55, a[q], v + (12 if x == 0 else -4 if x % 1 else 0))
def wheel(k, b, v=70):
    """水輪：八拍內 5+5+6+5+5+6 個十六分音符，重心一直往後挪。"""
    x = 0
    for j, g in enumerate((5, 5, 6, 5, 5, 6)):
        k.wheel.n(b + x / 4, .1, ['D5', 'B4', 'A4', 'F#4', 'E4', 'D4'][j], v + (10 if j in (0, 3) else 0)).n(b + x / 4 + .5, .1, ['A4', 'F#4', 'E4', 'D4', 'B3', 'A3'][j], v - 22); x += g
def sheng(k, b, i): 
    c = SH[i % 8]; k.sheng.n(b + .5, 1.9 if i % 2 else 2.8, c, 70)
    if i % 2: k.sheng.n(b + 2.75, .9, c, 58)
def lift(k, b):
    for j, n in enumerate(['D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5']): k.lift.n(b + j * .75, .1, n, 58 + 3 * j).n(b + j * .75 + .25, .1, n, 34 + 2 * j)
def truck(k, b, i): k.truck.seq(b, ('D2/.75 A2/.75 B2/.5 F#2/1.5', 'E2/.75 D2/.75 B1/.5 A1/1.5')[i], 86, leg=.8)
def near(k, b, i): k.tang.hits(b, [(0, 74), (2.75, 46)] if i % 2 == 0 else [(1.5, 52), (2, 66)], p=40); k.block.hits(b, [(3.5, 48)] if i % 2 else [(1, 40), (3, 34)], p=72)
def far(k, b): k.bell.n(b + 3, 1, 'D4', 62).n(b + 19, 1, 'A3', 54); k.farsheng.n(b + 8, 6, ('A3', 'E4'), 60).n(b + 24, 6, ('E4', 'A4'), 56)
def modern(k, b, bars=8):
    from engine.core import P
    for i in range(bars): r = P(BS[i % 8]); r = r - 12 if r > 38 else r; k.modern.n(b + i * 4, 1.6, r, 66 + 2 * i).n(b + i * 4 + 2.75, .9, r, 52 + 2 * i)
A = 'F#5/.5 E5/.5 D5/.5 B4/.5 A4/1 B4/.5 D5/.5 E5/1 B4/2.5'; B = 'A4/.75 B4/.75 D5/.5 F#5/1 E5/1 D5/.5 B4/.5 A4/2'; C = 'B4/2.5 E5/.5 F#5/1:60 D5/3.5 r/.5'
def body(k, b, r, n=8):
    for i in range(n):
        ruan(k, b + i * 4, i); sheng(k, b + i * 4, i); near(k, b + i * 4, i); k.bassqin.n(b + i * 4, 2.2, BS[i % 8], 84).n(b + i * 4 + 2.75, 1, BS[i % 8], 58)
        if i % 2 == 0: qin(k, b + i * 4, i // 2); wheel(k, b + i * 4)
def loop(F):
    k = Kit(F, SPEC); k.water.n(0, 96, 60, 90)
    for r in range(3):
        b = r * 32; body(k, b, r); lift(k, b + 16); truck(k, b + 4, 0); truck(k, b + 28, 1); far(k, b)
    modern(k, 64)
    k.roadA.seq(8, A, 76); k.roadB.seq(24, B, 76); k.roadC.seq(40, C, 76); k.roadC.seq(56, 'E5/2.5 B4/.5 D5/1:58 A4/3.5', 74)
    k.roadA.seq(64, A, 78); k.roadB.seq(72, B, 78); k.roadC.seq(80, 'D5/2.5 A5/.5 B5/1:62 F#5/3.5 r/.5 E5/2.5 B4/.5 D5/1 A4/3', 80); k.roadB.seq(80, 'F#4/1 A4/1 B4/1 D5/1 E5/1 B4/1 A4/1 F#4/1 E4/1 B4/1 D5/1 E5/1 A4/2 E4/1.5', 68); k.roadA.seq(80, 'r/2 D5/.5 E5/.5 F#5/1 r/2 B4/.5 A4/.5 F#4/1 r/2 E5/.5 D5/.5 B4/1 A4/2.5', 74)
def night(F):
    k = Kit(F, SPEC); k.water.n(0, 96, 60, 80)
    for r in range(3):
        b = r * 32; qin(k, b, 0, 66); qin(k, b + 16, 3 if r == 1 else 1, 60)
        for i in range(0, 8, 2): a = RU[i]; k.ruan.n(b + i * 4 + 2, 1, a[1], 42).n(b + i * 4 + 2.75, 1, a[2], 38)
        k.wheel.hits(b + 8, [(0, 46, 74), (1.25, 34, 71), (2.5, 38, 69)]); k.wheel.hits(b + 24, [(0, 44, 66), (1.25, 32, 64), (2.5, 36, 62)])
        if r == 2: k.sheng.n(b + 12, 3.5, ('A4', 'D5'), 44)
def blackout(F):
    k = Kit(F, SPEC); k.water.n(0, 96, 60, 70)      # 水車不用電：水聲、木輪與一張琴
    for r in range(3):
        b = r * 32; k.qin.n(b, 3.8, 'D3', 64, slide=[(0, -2), (.25, 0)]).n(b + 4, 1.4, 'A3', 50).n(b + 5.5, 1.4, 'B3', 36).n(b + 7, 5, 'F#3', 58, vib=.12); k.qin.n(b + 18, 5, 'A2', 56, vib=.1).n(b + 24, 4, 'E3', 40, slide=[(0, -2), (.3, 0)])
        for j in range(4): k.wheel.n(b + j * 8 + 6, .1, 'D4', 40).n(b + j * 8 + 7.25, .1, 'A3', 30)
def aud(F):
    k = Kit(F, SPEC); F.cue(0, '琴弦按滑'); k.qin.n(0, 2.4, 'D3', 92, slide=[(0, -3), (.30, 0)]).n(2.5, .9, 'A3', 74).n(3.5, .9, 'B3', 54).n(4.5, 3, 'F#3', 86, slide=[(0, 0), (.45, 0), (.8, -2), (1.15, 0)], vib=.12)
    k.qin.fade((0, 3), (4.5, 2), (8, 0), (38, 0), (41, 3)); k.water.n(4.4, 42, 60, 80); k.water.fade((4, -8), (10, 0), (40, 2)); F.cue(4.5, '能源中樞亮起'); k.ruan.seq(5, 'A3/.5:50 B3/.5:54 D4/.5:60 E4/.5:62 F#4/.5:66 A4/.5:68', leg=1.1)
    for i in range(2, 10):
        b = i * 4; j = i - 2; ruan(k, b, j); i >= 3 and sheng(k, b, j); k.bassqin.n(b, 2.2, BS[j], 82).n(b + 2.75, 1, BS[j], 56); i >= 5 and near(k, b, i)
        if i % 2 == 0: qin(k, b, j // 2); wheel(k, b)
    F.cue(12, '升降梯升上來'); lift(k, 12); F.cue(20, '守備班列隊走過'); far(k, 17); k.farsheng.notes = [x for x in k.farsheng.notes if x.b < 38]; k.bell.notes = [x for x in k.bell.notes if x.b < 38]
    F.cue(32, '運補車一出一進（第三輪，現代低頻悄悄進來）'); modern(k, 32, 2); truck(k, 32, 0); truck(k, 36, 1); truck(k, 28, 1)
    F.cue(40, '停在最初那盞舊燈'); k.qin.n(40, 2.4, 'D3', 80, slide=[(0, -2), (.2, 0)]).n(42.5, .9, 'A3', 62).n(43.5, .9, 'B3', 44).n(44.5, 3.6, 'F#3', 72, slide=[(0, -2), (.5, 0)], vib=.12); k.wheel.n(47, .1, 'D4', 40)
def exit_(F):
    k = Kit(F, SPEC); k.qin.n(0, 5, 'D3', 80, slide=[(0, 0), (.6, 0), (1.0, 2), (1.6, 0)], vib=.12); k.sheng.n(0, 4, ('A4', 'D5'), 54); k.ruan.n(0, 2, 'D3', 70).n(.12, 2, 'A3', 60); k.wheel.n(5, .1, 'D4', 40)
def pickup(F):
    k = Kit(F, SPEC); k.ruan.seq(2, 'A3/.5:52 B3/.5:58 D4/.5:64 E4/.5:70', leg=1.1); k.wheel.hits(1.5, [(0, 40, 69), (1.25, 54, 71)])
def event(F):
    k = Kit(F, SPEC); k.qin.n(0, 1.5, 'D3', 88, slide=[(0, -2), (.18, 0)]).n(1.5, .5, 'A3', 74).n(2, .9, 'B3', 56).n(3, 4, 'F#3', 80, vib=.12); k.roadB.seq(1, 'D5/.5 E5/.5 F#5/.5 A5/.5 B5/1 A5/2', 60); k.sheng.n(3, 3, ('A4', 'D5', 'F#5'), 66); k.tang.n(0, .5, 40, 76).n(3, .5, 40, 60)
EVENT = '水路通了'
