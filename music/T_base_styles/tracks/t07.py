"""T07 最後一節工場／移動列車　126 BPM 3/4　A 多利亞。音型：A–E–F♯–C，拉成六拍長句。16 小節一循環，第 4 輪出隧道打開高頻"""
import numpy as np
from . import Kit
from engine import synths as S
from engine.core import SR, PRE, filt
def _tunnel(windows):
    def post(y, F):
        """隧道濾波：線性地在「悶住」與「全開」之間推移，兩軌同相位，不影響節拍。"""
        t = (np.arange(len(y)) / SR - PRE) / F.spb; pts = sorted(windows); a = np.interp(t % F.beats if F.loop else t, [q[0] for q in pts], [q[1] for q in pts])[:, None]
        return y * a + filt(y, 'lowpass', 1500, 2) * (1 - a) * 1.12
    return post
LOOPW = [q for c in range(3) for q in ((c * 48, .12 if c == 0 else .9), (c * 48 + 2, .12), (c * 48 + 34.5, .12), (c * 48 + 36.5, 1), (c * 48 + 47.5, 1))]; LOOPW[0] = (0, .9)
tun = _tunnel(LOOPW)
TRK = dict(id='T07', title='最後一節工場', style='移動列車', bpm=126, bpb=3, sig=(3, 4), bars=48, key='A Dorian',
           ir=dict(rt=(1.0, .9, .6), pre=.010, early=.7), aud_bars=24)
SPEC = dict(
    rail=dict(inst=S.rail_joint, lvl=-23, send=-20, layer='L1', width=.4, hum=3),
    guitar=dict(inst=('sf', 0, 25), lvl=-22, pan=-.35, send=-17, layer='L1', width=.7, hum=7),
    roll=dict(inst=S.rail_roll, lvl=-34, send=-60, layer='AMB', width=1.3, hum=0, post=tun),
    lift=dict(inst=('sf', 40, 45), lvl=-25, pan=-.5, send=-12, layer='L2'),
    truck=dict(inst=('sf', 17, 23), lvl=-24.5, pan=.5, send=-14, layer='L2', lp=3200),
    accordion=dict(inst=('sf', 18, 21), lvl=-25, pan=.4, send=-13, layer='L3', width=.7, post=tun),
    violin=dict(inst=('sf', 17, 40), lvl=-21.5, pan=-.25, send=-10, layer='L3', width=.5, post=tun, lp=9000),
    bass=dict(inst=('sf', 0, 32), lvl=-21.5, send=-25, layer='L3', width=.2, lp=2400),
    frame=dict(inst=S.tang_drum, lvl=-26, pan=.15, send=-17, layer='L4', width=.3, lp=1600),
    brush=dict(inst=S.brush_tap, lvl=-31, pan=.35, send=-18, layer='L4', hum=5),
    far=dict(inst=('sf', 17, 20), lvl=-30, pan=-.6, send=1, layer='L4', lp=1800, width=1.2),
    roadA=dict(inst=('sf', 16, 25), lvl=-24.5, pan=-.6, send=-13, layer='L5', post=tun),
    roadB=dict(inst=('sf', 17, 42), lvl=-23.5, pan=.55, send=-11, layer='L5'),
    roadC=dict(inst=('sf', 17, 71), lvl=-24.5, pan=.1, send=-9, layer='L5', width=.4, post=tun),
)
CH = ['Am', 'Am', 'D', 'D', 'Am', 'Am', 'G', 'G', 'C', 'C', 'D', 'D', 'Am', 'Am', 'Em', 'Em']
GT = dict(Am=('A2', 'E3', 'A3', 'C4', 'E4'), D=('D3', 'A3', 'D4', 'F#4', 'A4'), G=('G2', 'D3', 'G3', 'B3', 'D4'), C=('C3', 'G3', 'C4', 'E4', 'G4'), Em=('E2', 'B2', 'G3', 'B3', 'E4'))
AC = dict(Am=('A3', 'C4', 'E4'), D=('A3', 'D4', 'F#4'), G=('G3', 'B3', 'D4'), C=('G3', 'C4', 'E4'), Em=('G3', 'B3', 'E4'))
BS = dict(Am=('A1', 'E2'), D=('D2', 'A1'), G=('G1', 'D2'), C=('C2', 'G1'), Em=('E1', 'B1'))
VI = ['A4/2.5 E5/.5 F#5/1:62 C5/2', 'B4/1.5 A4/1.5 F#4/3', 'E4/1 A4/1 C5/2 B4/1 A4/1', 'B4/4 D5/2', 'C5/2.5 G5/.5 A5/1:62 E5/2', 'F#5/3 E5/1 D5/2', 'C5/3 B4/1 A4/2', 'B4/5 r/1']
def gtr(k, b, i, v=76):
    a = GT[CH[i % 16]]; o = ([0, 2, 3, 4, 2, 3], [1, 3, 2, 4, 3, 2])[i % 2]
    for j, q in enumerate(o): k.guitar.n(b + j * .5, 1.1 if j else 2.6, a[q], v + (12 if j == 0 else 2 if j == 3 else -8))
def rail(k, b, i, v=80): 
    k.rail.n(b + 1, .2, 38, v)                               # 車輪接縫落在弱拍
    if i % 2: k.rail.n(b + 2, .2, 36, v - 26)
def bass(k, b, i): r = BS[CH[i % 16]]; k.bass.n(b, 1.6 if i % 2 else 2.6, r[i % 2], 82); i % 2 and k.bass.n(b + 2, .8, r[0], 62)
def acc(k, b, i, bars=2, v=70): k.accordion.n(b, bars * 3 - .15, AC[CH[i % 16]], v)
def lift(k, b): k.lift.seq(b, 'A2/1 C3/1 E3/1 F#3/1 A3/1 C4/1 E4/2.5', 74, leg=.6)
def truck(k, b, i): k.truck.seq(b, ('A2/1.5 r/.5 E2/.5 A2/.5 C3/1 G2/1 A2/1', 'E3/1.5 r/.5 D3/.5 C3/.5 B2/1 G2/1 A2/1')[i], 80, leg=.8)
def near(k, b, i): k.frame.hits(b, [(0, 66), (2, 42)] if i % 2 == 0 else [(1, 50), (2.5, 36)], p=45); k.brush.hits(b, [(.5, 40), (1, 66), (1.5, 36), (2, 56), (2.5, 34)], p=60)
def far(k, b): k.far.n(b, 5.5, ('D4', 'A4'), 66); k.far.expr((b, 10), (b + 1.5, 78), (b + 3.5, 70), (b + 5.5, 8), (b + 6.5, 8))
A = 'E5/1 D5/.5 C5/.5 A4/1 B4/.5 C5/.5 E4/2'; B = 'A2/2 E3/1 F#3/1:62 C3/2'; C = 'E4/1.5 A4/.5 B4/1 C5/1.5 B4/.5 A4/1'
def body(k, b, i): gtr(k, b, i); rail(k, b, i); bass(k, b, i); near(k, b, i); i % 2 == 0 and acc(k, b, i)
def vio(k, b, js=range(8), v=80):
    for j in js: q = b + j * 6; k.violin.seq(q, VI[j], v, leg=1.0); k.violin.expr((q, 58), (q + 2.2, 96), (q + 5.9, 62))
def loop(F):
    k = Kit(F, SPEC); k.roll.n(0, 144, 60, 90)
    for c in range(3):
        b = c * 48
        for i in range(16): body(k, b + i * 3, i)
        if c == 0: vio(k, b, (0, 1, 3, 4, 5, 7))
        else: vio(k, b)
        lift(k, b + 12); truck(k, b + 24, 0); truck(k, b + 42, 1); far(k, b + 6); far(k, b + 30)
    k.roadA.seq(12, A, 78); k.roadA.seq(36, 'F#5/1 E5/.5 D5/.5 A4/1 C5/.5 B4/.5 A4/2', 78); k.roadB.seq(60, B, 80); k.roadB.seq(84, 'C3/2 D3/1 E3/1 A2/2', 80); k.roadC.seq(108, C, 78); k.roadC.seq(120, 'E4/2 G4/1 C5/2 B4/1', 76)
    k.roadA.seq(132, 'E5/1 D5/1 C5/1 A4/1 C5/1 E5/1 B4/1 G4/1 E4/1 B4/2.5', 80); k.roadB.seq(132, 'A2/3 E3/3 G2/3 B2/2.5', 78); k.roadC.seq(132, 'C5/2 B4/1 A4/3 G4/2 A4/1 B4/2.5', 76); k.roadA.seq(126, 'A4/.5 B4/.5 D5/.5 E5/.5 F#5/3.5', 78)
def night(F):
    k = Kit(F, SPEC); k.roll.n(0, 144, 60, 80)
    for c in range(3):
        b = c * 48
        for i in range(16):
            a = GT[CH[i]]
            if i % 2 == 0: k.guitar.n(b + i * 3, 4, a[0], 58).n(b + i * 3 + 1.5, 3, a[2], 44).n(b + i * 3 + 3.5, 2, a[3], 38); k.rail.n(b + i * 3 + 1, .2, 38, 52)
        acc(k, b + 24, 8, 4, 44); c % 2 == 0 and vio(k, b, (4, 7), 56)
def blackout(F):
    k = Kit(F, SPEC)      # 斷電停站：車輪偶爾鬆一下，吉他停在還沒走完的 D 和弦
    for c in range(3):
        b = c * 48; k.guitar.n(b, 5, 'A2', 64).n(b + 5, 1, 'E3', 48).n(b + 6, 2, 'F#3', 36).n(b + 8, 7, 'C4', 56); k.guitar.n(b + 24, 5, 'D3', 58).n(b + 25.5, 4, 'A3', 44).n(b + 27, 7, 'F#4', 46); k.rail.n(b + 19, .2, 36, 40).n(b + 40, .2, 36, 46)
def aud(F):
    w = [(0, .15), (34.5, .15), (36.5, 1), (60, 1), (63, .5), (75, .5)]; tw = _tunnel(w); SP = {n: ({**q, 'post': tw} if 'post' in q else q) for n, q in SPEC.items()}; k = Kit(F, SP)
    F.cue(0, '車輪壓過鐵軌接縫'); [k.rail.n(x, .2, 38 if j % 2 == 0 else 36, 96 - 24 * (j % 2)) for j, x in enumerate((0.02, 1.2, 3, 4.1, 5.9))]; k.rail.fade((0, 6), (7, 4), (10, 0), (58, 0), (62, 5))
    k.guitar.seq(6.5, 'E3/.5:58 A3/.5:62 C4/.5:66 E4/.5:68 F#4/.5:72', leg=1.6); k.roll.n(6.5, 60, 60, 90); F.cue(9, '能源中樞亮起')
    for i in range(3, 20):
        b = i * 3; j = i - 4 if i >= 4 else 0; gtr(k, b, j); rail(k, b, i); i >= 4 and bass(k, b, j); i >= 12 and near(k, b, i)
        if j % 2 == 0 and i >= 4: acc(k, b, j)
    F.cue(18, '升降梯升上來'); lift(k, 18); vio(k, 12, (0, 1, 2, 3, 4, 5, 6)); k.violin.seq(54, 'B4/5.6', 74); k.violin.expr((54, 70), (56, 90), (60, 20))
    F.cue(36, '出隧道，守備班列隊走過'); far(k, 36); F.cue(48, '運補車一出一進'); truck(k, 48, 0); truck(k, 54, 1); far(k, 60)
    F.cue(60, '停在最初那盞舊燈'); k.guitar.n(60, 3, 'A2', 76).n(62.5, .5, 'E3', 58).n(63, 1, 'F#3', 42).n(64, 7.4, 'C4', 68); k.rail.n(67, .2, 38, 70); k.rail.n(70, .2, 36, 50)
def exit_(F):
    k = Kit(F, SPEC); 
    for q in ('accordion', 'violin'): getattr(k, q).post = None
    k.accordion.n(0, 6, ('A3', 'D4', 'F#4'), 70); k.accordion.expr((0, 86), (6, 8)); k.violin.n(0, 5, 'A4', 70); k.violin.expr((0, 84), (5, 8)); k.guitar.n(0, 5, 'D3', 78).n(.1, 5, 'A3', 64).n(.2, 5, 'F#4', 60); k.rail.n(3, .2, 38, 60).n(6.5, .2, 36, 44)
def pickup(F):
    k = Kit(F, SPEC); k.rail.n(1, .2, 38, 60).n(4, .2, 38, 76); k.guitar.seq(3.5, 'E3/.5:58 G3/.5:62 A3/.5:66 B3/.5:70 E4/.5:74', leg=1.5)
def event(F):
    k = Kit(F, SPEC); k.violin.post = k.accordion.post = None; k.violin.seq(0, 'A4/1.5 E5/.5 F#5/1:66 C5/4', 88, leg=1.0); k.violin.expr((0, 80), (3, 104), (7, 10)); k.accordion.n(0, 3, ('A3', 'C4', 'E4'), 74).n(3, 4, ('G3', 'C4', 'E4'), 72); k.guitar.n(0, 2.8, ('A2', 'E3', 'A3'), 80).n(3, 4, ('C3', 'G3', 'E4'), 76); k.rail.n(1, .2, 38, 80).n(4, .2, 38, 64)
EVENT = '車廂掛接完成'
