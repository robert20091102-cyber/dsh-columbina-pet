"""C09 軍官／守橋軍械要塞  120 BPM  C 小調
兩聲換班鐘不敲鐘，改由低弦奏 G–C，遠遠地，每四小節一次。砲堡是緊的十六分，吊運線是慢的三連音，低音同一條。
鑄刀班左右輪唱：左邊唱時右邊閉嘴，整段不合奏。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C09', 'C09_Officer', '軍官', '守橋軍械要塞', '把山脊夾在中間的一對載重塔'
BPM, KEY, LUFS = 120, 'C 小調', -19
AREAS = dict(A='橋頭拒馬線', B='機砲堡內街', B2='橋腹吊運線', C='鑄刀班工場', D='貨梯前')
LEAK = 'B09 輪唱首句 C–D–E♭–G 拆成左右兩半（C 段第 7–8、15–16 小節，左 C–D、右 E♭–G），不合奏'
THEME = '未使用共用記憶點'
NOTES = '換班鐘轉成低弦的 G–C 兩音；砲堡十六分、吊運線三連音共用同一條低音；鑄刀班左右輪唱，兩邊從不同時發聲。'
SPACE = dict(rt=2.2, bright=.45, pre=20, early=((21, .2), (43, .15), (71, .1)), seed=909)
SPACE_B2 = dict(rt=3.0, bright=.35, pre=45, early=((62, .16), (133, .11)))
CH = dict(
    air=Ch('field', 'bow', -37, rev=.3, gm=None),
    shift=Ch('field', 'bow', -32, pan=.1, rev=.7, far=.3, gm=42, body='cello', fc=1000, noise=.06, players=3, spread=.5),
    bas=Ch('low', 'bass', -22, rev=.03, gm=38, fc=480, sub=.6, eq=(('lp', 1500, 1),)),
    cb=Ch('low', 'bow', -25, rev=.15, gm=43, body='bass', fc=850, noise=.06),
    clk=Ch('tick', 'modal', -31, pan=-.25, rev=.2, drum=76, mode='wood', t60=.10, click=.15, clickf=2400),
    mar=Ch('tick', 'felt', -28, rev=.15, drum=41, t60=.22, drop=1.2),
    kick=Ch('drive', 'felt', -23.5, rev=.15, drum=36, t60=.36, drop=1.5),
    tomL=Ch('drive', 'felt', -27, pan=-.4, rev=.2, drum=43, t60=.2, drop=1.25),
    tomR=Ch('drive', 'felt', -27, pan=.4, rev=.2, drum=47, t60=.2, drop=1.25),
    hoist=Ch('drive', 'modal', -28, rev=.5, gm=14, mode='copper', t60=.6, click=.08, soft=.006),
    st=Ch('inner', 'bow', -26.5, rev=.35, gm=48, body='viola', fc=1500, noise=.06, players=4, spread=.6),
    low5=Ch('inner', 'brass', -26.5, pan=.1, rev=.4, gm=57, fc=800, players=3, spread=.5),
    forL=Ch('lead', 'pluck', -23.5, pan=-.68, rev=.25, gm=28, body='ruan', t60=1.1, bright=.55, damp=.6),
    forR=Ch('lead', 'modal', -24, pan=.68, rev=.25, gm=11, mode='copper', t60=.7, click=.1, soft=.004),
    hn=Ch('lead', 'brass', -26.5, pan=-.4, rev=.6, far=.2, gm=60, fc=800),
)


def bells(s, bars, v=.6, every=4):
    for b in range(0, bars, every):
        s.p('shift', b + every - 2, 'G2/1.5 C3/4', 0, v, atk=.06, rel=1., swell=.1, vib=(8, 4, 1)), s.p('shift', b + every - 2, 'r/1.5 Eb3/4', 0, v * .5, atk=.06, rel=1., swell=.1, vib=(8, 4, 1))


def base(s, bars, v=.5):
    s.bed('air', [(80, .5, 1., 4), (300, .4, .5, 6), (1700, .6, .12, 5)])
    s.pat('mar', bars, 'X...o...x...o...', 'C2', v)


def A(s):
    base(s, 16)
    bells(s, 16)
    s.pat('clk', 16, 'x.....o.....o...|x.......o.......', ['G4', 'C5'], .5)
    for b, r in zip(range(0, 16, 2), ('C2', 'C2', 'C2', 'C2', 'Ab1', 'Ab1', 'F1', 'G1')):
        s.p('bas', b, f'{r}/1.4 r/1.1 {r}/.4*.6 r/1.1 {r}/1*.7 r/2 {r}/.9*.6', 0, .68, atk=.012, rel=.07, vib=None)
    s.pat('kick', (4, 16), 'x.........o.....', 'C2', .55), s.pat('tomL', (8, 16), '............o...', 'G2', .5), s.pat('tomR', (8, 16), '..............o.', 'C3', .45)
    s.pad('st', 4, [(16, 'Eb3 G3'), (8, 'Eb3 Ab3'), (8, 'Eb3 C4'), (8, 'F3 Ab3'), (7.5, 'Eb3 G3')], .35, .5, atk=1.3, rel=1)
    s.p('hn', 1, 'C4/2 D4/.5 Eb4/2', 0, .5, atk=.12, rel=.5), s.p('hn', 5, 'G4/2 F4/.5 Eb4/2', 0, .5, atk=.12, rel=.5), s.p('hn', 9, 'Ab4/2 G4/.5 Eb4/2', 0, .5, atk=.12, rel=.5), s.p('hn', 13, 'F4/2 Eb4/.5 D4/2', 0, .5, atk=.12, rel=.5)


R4 = ['C2', 'C2', 'Ab1', 'Bb1', 'F1', 'F1', 'G1', 'G1']


def low_B(s):
    for i, r in enumerate(R4):
        f = {'C2': 'G2', 'Ab1': 'Eb2', 'Bb1': 'F2', 'F1': 'C2', 'G1': 'D2'}[r]
        for t, q, d, v in ((0, r, .9, 1), (2, r, .4, .7), (3, f, .7, .7), (4, r, .9, .9), (6, r, .4, .65), (6.667, r, .3, .5), (7.333, f, .4, .6)):
            s.p('bas', i * 2, f'{q}/{d}', t, .82 * v, atk=.01, rel=.06, vib=None)
        s.p('cb', i * 2, f'{r}/7.5', 0, .5, atk=.4, rel=.5, vib=None)


CHB = [(8, 'Eb3 G3 C4'), (8, 'Eb3 G3 D4'), (8, 'Eb3 Ab3 C4'), (8, 'F3 Bb3 D4'), (8, 'F3 Ab3 C4'), (8, 'Eb3 Ab3 C4'), (8, 'D3 G3 C4'), (7.5, 'Eb3 G3 C4')]


def B(s):
    """機砲堡內街：緊、直、十六分。"""
    base(s, 16, .55)
    bells(s, 16, .45, 8)
    s.pat('clk', 16, 'x.o,x.o,x.o,x.oo', ['G4', 'C5', 'Eb5', 'C5'], .58)
    R = {i * 2: r for i, r in enumerate(R4)}
    s.pat('kick', 16, 'X.......x.....o.|X.....o.x.......', R, .75)
    s.pat('tomL', 16, '..o.o.....o,o...', 'G2', .6), s.pat('tomR', 16, '......o,......oo', 'C3', .6)
    s.pad('st', 0, CHB, .5, .65, atk=.25, rel=.4)
    for i, (_, c) in enumerate(CHB):
        n = c.split()
        s.p('low5', i * 2, f'{n[0]}/1.5 r/2.5 {n[1]}/2.5 r/1.5', 0, .5, atk=.06, rel=.25, vib=None)
    s.p('hn', 2, 'G4/1.5 F4/.5 Eb4/2 D4/3', 0, .56, atk=.07, rel=.35), s.p('hn', 6, 'F4/1.5 G4/.5 Ab4/2 F4/3', 0, .56, atk=.07, rel=.35)
    s.p('hn', 10, 'C5/1.5 Ab4/.5 F4/2 Eb4/3', 0, .58, atk=.07, rel=.35), s.p('hn', 14, 'D4/1.5 Eb4/.5 F4/2 G4/3', 0, .56, atk=.07, rel=.35)


def B2(s):
    """橋腹吊運線：同一條低音，敲擊換成三連音，人像懸著走。"""
    s.bed('air', [(130, .5, 1., 4), (420, .5, .6, 5), (1300, .6, .2, 4)], width=1)
    bells(s, 16, .5, 8)
    s.pat('mar', 16, 'X...............', 'C2', .55)
    s.pat('clk', 16, 'x.....o.....|x...o.......', ['G4', 'C5'], .5, step=1 / 3)
    s.pat('hoist', 16, 'x...o...x...|..o...x...o.', ['C4', 'G4', 'Eb4', 'D4', 'G3'], .6, .5, step=1 / 3, pans=(-.55, .55, 0))
    s.pat('kick', 16, 'x...........|......o.....', {i * 2: r for i, r in enumerate(R4)}, .55, step=1 / 3)
    s.pad('st', 0, [(16, 'G3 C4'), (16, 'Ab3 C4'), (16, 'Ab3 C4'), (15.5, 'G3 D4')], .3, .75, atk=1.4, rel=1.2)
    s.p('hn', 3, 'Eb4/2 D4/.667 C4/3', 0, .5, atk=.2, rel=.7), s.p('hn', 7, 'D4/2 C4/.667 Bb3/3', 0, .5, atk=.2, rel=.7), s.p('hn', 11, 'C4/2 Bb3/.667 Ab3/3', 0, .5, atk=.2, rel=.7), s.p('hn', 15, 'B3/2 C4/.667 D4/1.3', 0, .48, atk=.2, rel=.4)


def C(s):
    """鑄刀班：左 → 右輪唱，一小節換一次手。"""
    base(s, 16, .6)
    s.pat('clk', 16, 'x.oox.oox.oox.oo', ['G4', 'C5', 'Eb5', 'C5'], .6)
    Rr = ['C2', 'C2', 'Ab1', 'G1', 'F1', 'Ab1', 'Bb1', 'G1']
    R = {i * 2: r for i, r in enumerate(Rr)}
    s.pat('kick', 16, 'X.....x.X.....o.|X..x....X...x...', R, .88), s.pat('tomL', 16, '..o.x...o,o.x...|....x..o..o.x.o.', 'G2', .68), s.pat('tomR', 16, '......x.....o.x.|..o...x.......xo', 'C3', .68)
    ph = ['C4/.5 G4/.5 Eb4/.5 G4/.5 C5/1 G4/.75', 'C4/.5 G4/.5 D4/.5 G4/.5 C5/1 Bb4/.75', 'C4/.5 Ab4/.5 Eb4/.5 Ab4/.5 C5/1 Ab4/.75', 'D4/.5 G4/.5 F4/.5 G4/.5 B4/1 G4/.75',
          'C4/.5 F4/.5 Ab4/.5 F4/.5 C5/1 Ab4/.75', 'C4/.5 Eb4/.5 Ab4/.5 Eb4/.5 C5/1 Eb5/.75', 'D4/.5 F4/.5 Bb4/.5 F4/.5 D5/1 Bb4/.75', 'D4/.5 G4/.5 B4/.5 G4/.5 D5/1 B4/.75']
    for i, m in enumerate(ph):
        if i in (3, 7):
            s.seq('forL', i * 2, 'C4/1.5 D4/2', vel=.78), s.seq('forR', i * 2 + 1, 'Eb4/1 G3/2', vel=.74)      # 首領首句拆兩半
        else:
            s.seq('forL', i * 2, m, vel=.72), s.seq('forR', i * 2 + 1, m, vel=.68)
    for i, r in enumerate(Rr):
        f = {'C2': 'G2', 'Ab1': 'Eb2', 'Bb1': 'F2', 'F1': 'C2', 'G1': 'D2'}[r]
        for t, q in ((0, r), (.75, r), (1.5, r), (2, r), (3, f), (3.5, r), (4, r), (4.75, r), (5.5, r), (6, r), (7, f)):
            s.p('bas', i * 2, f'{q}/{.4 if t % 2 == 0 else .22}', t, .88 if t % 2 == 0 else .58, atk=.007, rel=.04, vib=None)
        s.p('cb', i * 2, f'{r}/3.8 {r}/3.5', 0, .62, atk=.12, rel=.3, vib=None, leg=.4)
    ch = ['Eb3 G3 C4', 'Eb3 G3 D4', 'Eb3 Ab3 C4', 'F3 G3 C4', 'F3 Ab3 C4', 'Eb3 Ab3 C4', 'F3 Bb3 D4', 'F3 G3 B3']
    s.pad('st', 0, [(8 if i < 7 else 7.5, c) for i, c in enumerate(ch)], .55, .75, atk=.2, rel=.35)
    for i, c in enumerate(ch):
        n = c.split()
        s.p('low5', i * 2, f'{n[0]}/1.4 r/.6 {n[0]}/.4 r/1.6 {n[1]}/2.4', 0, .62, atk=.04, rel=.2, vib=None)


def D(s):
    """貨梯前：鐘再響最後一次，只剩一聲。"""
    s.bed('air', [(80, .5, 1., 2), (300, .4, .5, 3)])
    s.pat('mar', 8, 'X...............', 'C2', .5), s.pat('clk', 8, 'x...............|........o.......', 'G4', .42)
    s.p('shift', 1, 'G2/1.5 C3/6', 0, .6, atk=.08, rel=1.4, vib=None, swell=.1), s.p('shift', 5, 'G2/7', 0, .5, atk=.08, rel=2, vib=None, swell=.1)
    s.p('bas', 0, 'C2/2.5', 0, .5, atk=.03, rel=.5, vib=None), s.p('bas', 4, 'Ab1/2.5', 0, .5, atk=.03, rel=.5, vib=None)
    s.seq('forL', 3, 'C4/1.5 D4/2', vel=.45)
    s.pad('st', 4, [(12, 'Eb3 G3')], .3, .5, atk=2, rel=1.6)
