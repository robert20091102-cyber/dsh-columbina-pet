"""B09 軍官／守橋軍械要塞  120 BPM  C 小調
主音色：左右兩把低弦輪唱 (left 大提琴、right 低音提琴高把位)，各有自己的重音與尾音。
第三聲：不完整的三音軍號 (horn)；二階是玻璃弓音 (glass) 與淡藍高頻 (blue)。
輪唱相隔兩小節；二階兩線鎖成八度，主拍不變、分割加倍。結尾軍號少一個音。"""
from engine.score import Ch, pitch
ID, DIR, TITLE, PLACE = 'B09', 'B09_軍官', '軍官', '守橋軍械要塞'
BPM, KEY, LUFS = 120, 'C 小調', -18
COLOURS = ['左右輪唱的兩把低弦', '不完整的三音軍號', '玻璃弓音與淡藍高頻']
SPACE = dict(rt=2.0, bright=.45, pre=20, early=((26, .18), (57, .14), (93, .08)), seed=909)
CH = dict(
    fort=Ch('field', 'bow', -26, rev=.3, gm=None),
    chain=Ch('field', 'modal', -28, pan=.35, rev=.7, gm=14, mode='plate', t60=1.2, soft=.004, click=.2),
    boot=Ch('pulse', 'drum', -22, rev=.15, drum=36, t60=.22, drop=1.4, thud=.8),
    grit=Ch('pulse', 'burst', -31, rev=.12, gm=None, bw=.9, t60=.09),
    base=Ch('pulse', 'bass', -21, rev=.04, gm=38, fc=300, sub=.7, eq=(('lp', 1100, 1),)),
    rack=Ch('pulse', 'modal', -30, pan=.15, rev=.15, drum=37, mode='wood', t60=.07, click=.6, clickf=2600),
    left=Ch('theme', 'bow', -20.5, pan=-.52, rev=.2, gm=42, body='cello', fc=1700, noise=.06),
    right=Ch('theme', 'bow', -21, pan=.52, rev=.26, gm=43, body='bass', fc=1300, noise=.08),
    horn=Ch('theme', 'brass', -24, pan=.06, rev=.7, gm=56, fc=1700, mute=.35),
    glass=Ch('threat', 'glass', -24.5, rev=.45, gm=92, hair=.12, width=.3),
    blue=Ch('threat', 'flag', -26.5, rev=.5, gm=49, players=3, spread=.55, air=.10),
    clash=Ch('threat', 'modal', -26, rev=.25, drum=56, mode='plate', t60=.5, click=.4, clickf=3200),
    press=Ch('threat', 'bow', -25, pan=0, rev=.2, gm=44, body='cello', fc=1200, noise=.09, players=2, spread=.5),
)
# 輪唱旋律：單數小節 X 和弦、雙數小節 Y 和弦，所以隔兩小節疊起來仍然合
A = ['C3/1.5 D3/.5*.8 Eb3/1 G2/1*.85', 'Ab2/1.5 Bb2/.5*.8 C3/2', 'G3/1.5 F3/.5*.8 Eb3/1 C3/1*.85', 'F3/1 Eb3/.5*.8 D3/.5*.8 C3/2',
     'Eb3/2 G3/1 Bb3/1*.9', 'Ab3/1.5 G3/.5*.8 F3/2', 'Eb3/1 D3/.5*.8 C3/.5*.8 G2/2', 'F2/2 Ab2/1 C3/1*.85']
B = ['C3/1.5 Eb3/.5*.8 Ab3/2', 'G3/1.5 F3/.5*.8 D3/2', 'Eb3/1 C3/1 Ab2/2', 'B2/1 D3/1 G2/2',
     'Ab2/1 C3/.5*.8 Eb3/.5*.8 F3/2', 'D3/1.5 B2/.5*.8 G2/2', 'C3/2 Ab2/1 Eb3/1*.85', 'D3/3 G2/1*.85']
RA, RB = ('C2', 'F1'), ('Ab1', 'G1')
LV = dict(atk=.05, rel=.12, port=.05, vib=(16, 5., .3), swell=.1, leg=.6)          # 左：重音在一、尾音短
RV = dict(atk=.10, rel=.42, port=.08, vib=(12, 4.4, .4), swell=.45, leg=.8)        # 右：慢半分起、尾音拖


def fort(s, **k):
    s.bed('fort', [(80, .45, 1., 4), (240, .4, .4, 6), (1300, .5, .15, 8), (4200, .7, .12, 5)], depth=.5, **k)


def march(s, k, r, v=.7, dbl=False):
    for t, a in ((0, 1), (1, .6), (2, .85), (3, .6)):
        s.n('boot', k, t, 'C2', .3, v * a), s.n('grit', k, t + .03, 900, .1, v * a)
    s.p('base', k, f'{r}/.8 r/.7 {r}/.4 {r}/.8', 0, v, atk=.01, rel=.05, vib=None)
    for t in (.5, 1.5, 2.5, 3.5):
        s.n('rack', k, t, 'G4', .1, .5 if t != 3.5 else .7)
    if dbl:
        for i in range(16):
            if i % 4 and (i + k) % 7 != 3:
                s.n('rack', k, i / 4, 'C5' if i % 2 else 'G4', .1, .45 if i % 2 else .6)
        for i in range(8):
            s.p('base', k, f'{r}/.2', i / 2 + .25, v * .5, atk=.006, rel=.03, vib=None)
        s.hits('boot', k, [(1.75, .4), (3.5, .5)] if k % 2 else [(2.75, .4)], 'C2', v)


def horn(s, k, b, n, v=.6, tr=0):
    """三音軍號 G–C–E♭，多半吹不完整。"""
    q = ['G4/.75', 'C5/.75', 'Eb5/2.2'][:n]
    s.p('horn', k, ' '.join(q), b, v, tr=tr, atk=.03, rel=.35, port=.015, leg=.4, vib=(10, 5, .6))


def intro(s):
    s.mark(0, '換班的腳步')
    fort(s, pts=((0, .5), (3, 1), (4, 1)))
    for k in range(4):
        for t in range(4):
            s.n('boot', k, t, 'C2', .3, (.3 + .11 * k) * (1 if t % 2 == 0 else .7)), s.n('grit', k, t + .03, 900, .1, .3 + .1 * k)
    s.p('left', 1, A[0], 0, .55, **LV), s.p('left', 2, A[1], 0, .6, **LV), s.p('right', 3, A[0], 0, .6, **RV), s.p('left', 3, A[2], 0, .65, **LV)
    horn(s, 0, 2, 2, .5), s.n('chain', 0, 0, 'C4', 1, .6), s.n('chain', 2, 2, 'G3', 1, .5), s.p('base', 2, 'F1/3 r/1 C2/3', 0, .6, atk=.05, vib=None)


def canon(s, e, M, vl, vr, off=2, n=8, tr=0):
    """左聲先行，右聲晚兩小節走同一條路；繞回同一樂段內，所以永遠是輪唱。"""
    for b in range(n):
        s.p('left', e + b, M[b], 0, vl * (1 if b % 2 == 0 else .92), tr=tr, **LV)
        s.p('right', e + b, M[(b - off) % 8], .02, vr * (.9 if b % 2 == 0 else 1.05), tr=tr, **RV)


def p1(s):
    s.arc((0, .93), (12, 1), (18, .93), (28, 1.05), (32, .94))
    fort(s)
    for e, R in ((0, RA), (8, RA), (16, RB), (24, RA)):
        for b in range(8):
            march(s, e + b, R[b % 2], .72)
    s.mark(0, '兩班守軍輪唱'), s.mark(16, '換路')
    for b in range(2):
        s.p('left', b, A[b], 0, .78, **LV)
    for b in range(2, 8):
        s.p('left', b, A[b], 0, .78, **LV), s.p('right', b, A[b - 2], .02, .74, **RV)
    s.p('right', 0, 'Eb2/4 F2/4', 0, .45, **RV)
    canon(s, 8, A, .8, .76), canon(s, 16, B, .8, .78), canon(s, 24, A, .82, .8)
    for k, b, n, v in ((3, 2, 2, .55), (7, 1, 3, .5), (12, 2, 2, .6), (22, 2.5, 2, .5), (27, 2, 2, .6), (31, 1, 1, .6)):
        horn(s, k, b, n, v, 0 if not 16 <= k < 24 else 0)
    for k, q in ((5, 'C3/6'), (13, 'Ab2/4 G2/4'), (19, 'D3/4 C3/4'), (29, 'F2/4 G2/3')):
        s.p('press', k, q, 1, .6, atk=.9, rel=.5, vib=None, trem=10)
    for k, t in ((2, 2.5), (6, 3.5), (10, 1.5), (15, 2.5), (20, 3.5), (25, .5), (30, 2.5)):
        s.n('clash', k, t, 'C5' if k % 2 else 'G4', 1, .65)
    for k, t, q in ((4, 1, 'C4'), (11, 3, 'G3'), (17, 2, 'Eb4'), (26, 1, 'C4')):
        s.n('chain', k, t, q, 1, .6)


def trans(s):
    s.mark(0, '雙刀合一')
    fort(s, pts=((0, 1.4), (2, 1)))
    s.n('boot', 0, 0, 'C2', .3, 1.), s.n('clash', 0, 0, 'C4', 1, 1.), s.n('clash', 0, .5, 'C5', 1, .8), s.p('base', 0, 'C2/1.5 r/.5 C2/1.5 r/.5 G1/1.5 r/.5 G1/1', 0, .85, atk=.01, vib=None)
    U = 'C3/.5 D3/.5 Eb3/.5 G3/.5 Ab3/.5 Bb3/.5 C4/3.5'
    s.p('left', 0, U, 1, .85, **LV), s.p('right', 0, U, 1, .85, tr=-12, **{**RV, 'atk': .05})
    s.p('glass', 0, U, 1, .6, tr=24, atk=.1, rel=.5, port=.03, vib=None), s.p('blue', 0, U, 1, .55, tr=24, atk=.1, rel=.5, port=.02, vib=None)
    for t in (2, 3, 4, 5, 6, 6.5, 7, 7.5):
        s.n('boot', 0, t, 'C2', .3, .7), s.n('grit', 0, t + .03, 900, .1, .6)
    for i in range(16):
        s.n('rack', 1, i / 4, 'G4', .1, .5), horn(s, 1, 2, 2, .5) if i == 0 else None


def climb(s, k, q, v):
    """玻璃弓音與淡藍高頻，同一個上行輪廓。"""
    for ch, w, d in (('glass', 1, dict(atk=.10, rel=.5, port=.03)), ('blue', .9, dict(atk=.14, rel=.6, port=.02))):
        s.p(ch, k, q, 0, v * w, vib=None, swell=.2, **d)


def lock(s, k, m, v, div=True):
    """兩線鎖成八度。雙倍分割：每個音拆成十六分弓，主拍重音不變。"""
    s.p('left', k, m, 0, v, **{**LV, 'leg': .7}), s.p('right', k, m, 0, v, tr=-12, **{**RV, 'atk': .05, 'rel': .15, 'swell': .15})
    if div:
        from engine.score import parse
        t = 0
        for q, d, a, _ in parse(m):
            for i in range(int(d * 4)):
                if i:
                    s.p('left', k, [(q + 12, .25, 1., False)], t + i / 4, v * (.55 if i % 2 else .7), atk=.006, rel=.03, gate=.6, vib=None, pan=.2)
            t += d


def p2(s):
    s.arc((0, 1), (14, 1.05), (17, .96), (28, 1.07), (32, 1))
    fort(s)
    for e, R, M in ((0, RA, A), (8, RB, B), (16, RA, A), (24, RA, A)):
        for b in range(8):
            march(s, e + b, R[b % 2], .85, True), lock(s, e + b, M[b], .84, e != 16 or b % 2)
    s.mark(0, '兩線鎖成八度、分割加倍'), s.mark(16, '半數分割讓開，光上行')
    C = ['C5/1 D5/1 Eb5/2 | F5/2 Ab5/2 | G5/4 | Ab5/2 C6/2', 'Ab4/1 C5/1 Eb5/2 | D5/2 G5/2 | Ab5/4 | G5/4', 'Eb5/2 G5/2 | F5/1 G5/1 Ab5/2 | Bb5/2 C6/2 | C6/4']
    for k, q, v in ((2, C[0], .7), (10, C[1], .7), (16, C[2], .8), (20, C[0], .78), (26, C[2], .82)):
        climb(s, k, q, v)
    for k, b, n, v in ((1, 2, 2, .6), (7, 2, 2, .55), (15, 1, 2, .6), (23, 1, 3, .7), (31, 2, 2, .6)):
        horn(s, k, b, n, v)
    for k, q in ((6, 'C3/4 F2/4'), (13, 'G2/4 Ab2/4'), (21, 'F2/4 Eb3/4'), (29, 'F2/4 G2/4')):
        s.p('press', k, q, 0, .75, atk=.5, rel=.4, vib=None, trem=11)
    for k, t in ((0, 0), (3, 2.5), (5, 1.5), (9, 3.5), (12, .5), (14, 2.5), (18, 1.5), (20, 0), (24, 2.5), (27, 3.5), (30, .5)):
        s.n('clash', k, t, 'C5' if k % 2 else 'G4', 1, .8), s.n('clash', k, t + .25, 'G5' if k % 2 else 'C5', 1, .5)
    for k, t, q in ((4, 3, 'C4'), (11, 1, 'G3'), (19, 2, 'Eb4'), (28, 1, 'C4')):
        s.n('chain', k, t, q, 1, .6)


def out(s):
    s.mark(2, '軍號少一個音')
    fort(s, pts=((0, 1), (2, .8), (5, .3)))
    for t, v in ((0, .8), (1, .5), (2, .65), (3, .45), (4, .55), (6, .4), (8, .32)):
        s.n('boot', 0, t, 'C2', .3, v), s.n('grit', 0, t + .03, 900, .1, v)
    s.p('left', 0, 'C3/2 G2/2 ~C3/3.5', 0, .7, **{**LV, 'rel': .8}, cresc=(1, .6)), s.p('right', 0, 'Eb2/2 F2/2 ~C2/5', .3, .65, **{**RV, 'rel': 1.2}, cresc=(1, .6)), s.p('base', 0, 'C2/3 r/1 C2/4', 0, .65, atk=.02, rel=.8, vib=None)
    s.p('horn', 2, 'G4/1 C5/2.6', 1, .62, atk=.05, rel=.9, port=.015, leg=.4, vib=(9, 5, .7))       # 第三個音 E♭ 永遠沒來
    s.n('chain', 1, 2, 'C4', 1, .5), s.n('chain', 3, 3, 'G3', 1, .35), s.n('clash', 0, 0, 'G4', 1, .5)
