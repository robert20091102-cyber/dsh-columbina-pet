"""C07 霜蟬／雪渡斷橋臺  112 BPM  A 羽調式（A C D E G）
低弦貼著雪面擦，只露出一半。兩條渡索＝兩條純五度：左索 A–E，右索 D–A，節奏五拍對四拍。
對岸村子：共用記憶點只給前兩個音（A4–E5），永遠不接下去。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C07', 'C07_Cicada', '霜蟬', '雪渡斷橋臺', '一高一低兩座歪斜的橋索塔'
BPM, KEY, LUFS = 112, 'A 羽調式（A C D E G）', -20
AREAS = dict(A='避風村道', B='雙索渡棧', B2='冬汛乾河床', C='斷橋頭', D='最後一塊踏板')
LEAK = 'B07 長音句的前三音 E–D–G（C 段第 8 小節），第 16 小節只剩 E–D'
THEME = '共用記憶點只用前兩音（移調為 A4–E5），A 段與 D 段各一次，不接後兩音'
NOTES = '擦弦半埋在低頻與噪聲裡；雙索左右各一條純五度，五拍對四拍；乾河床的冰石音沒有尾巴；整隊段節拍逐拍抽掉，最後只剩風。'
SPACE = dict(rt=1.5, bright=.28, pre=30, early=((44, .10), (97, .07)), seed=707)
SPACE_B2 = dict(rt=.45, bright=.35, pre=6, early=((8, .20), (15, .13)))
CH = dict(
    snow=Ch('field', 'bow', -35, rev=.2, gm=None),
    far=Ch('field', 'flag', -32, rev=.8, far=.4, gm=92, players=3, spread=.9, air=.14),
    rub=Ch('low', 'bow', -23.5, rev=.2, gm=43, body='bass', fc=620, noise=.22, grit=.12, eq=(('lp', 1500, 1),)),
    sub=Ch('low', 'bass', -25, rev=.03, gm=38, fc=360, sub=.65),
    peg=Ch('tick', 'modal', -30.5, pan=.2, rev=.2, drum=76, mode='wood', t60=.12, click=.2, clickf=1800),
    step=Ch('tick', 'felt', -29, rev=.12, drum=41, t60=.2, drop=1.2),
    drum=Ch('drive', 'felt', -24, rev=.2, drum=36, t60=.42, drop=1.5),
    ice=Ch('drive', 'ice', -28, rev=.12, gm=13, t60=.16),
    grain=Ch('drive', 'shaker', -35, rev=.15, drum=70, t60=.08, atk=.03),
    cabL=Ch('inner', 'pluck', -26, pan=-.6, rev=.25, gm=25, t60=1.6, bright=.55, inh=5e-4, damp=.5),
    cabR=Ch('inner', 'pluck', -26, pan=.6, rev=.25, gm=25, t60=1.6, bright=.55, inh=5e-4, damp=.5),
    vln=Ch('inner', 'bow', -28, rev=.4, gm=48, body='viola', fc=1200, noise=.12, players=4, spread=.75),
    solo=Ch('lead', 'bow', -26, pan=.32, rev=.5, gm=40, body='violin', fc=1700, noise=.12),
    home=Ch('lead', 'softkey', -27, pan=-.35, rev=.8, far=.3, gm=8, t60=2.2),
)


def snow(s, v=1., w=.9, **k):
    s.bed('snow', [(240, .5, 1. * v, 4), (800, .6, .6 * v, 5), (3200, .8, .22 * v, 6)], width=w, depth=.8, **k)


def A(s):
    snow(s)
    s.p('far', 0, 'E5/28 r/4 D5/12 r/4 E5/12 r/4', 0, .42, atk=2.5, rel=2, vib=(6, 4, 1))
    s.pat('peg', 16, 'x.....o.....o...|x.......o...o...', ['E4', 'A4', 'D4'], .5), s.pat('step', 16, 'X.......o.......', 'A2', .5)
    for b, r in zip(range(0, 16, 2), ('A1', 'A1', 'G1', 'A1', 'D2', 'A1', 'G1', 'E2')):
        s.p('rub', b, f'{r}/3.5 r/.5 {r}/2.5*.7 r/1.5', 0, .6, atk=.35, rel=.5, vib=None, swell=.4)
        s.p('sub', b, f'{r}/1.2 r/2.8 {r}/1*.7', 0, .6, atk=.02, rel=.15, vib=None)
    s.pat('drum', (8, 16), 'x...............|........o.......', 'A1', .5), s.pat('grain', (4, 16), '..,...o...,...,.', 'E7', .45, pans=(-.5, .5))
    s.seq('home', 6, 'A4/1 E5/3', 0, .6), s.seq('home', 14, 'A4/1 E5/3', 0, .5)
    s.p('solo', 3, 'E4/1.5 D4/.5 C4/2.5', 0, .5, atk=.2, rel=.5), s.p('solo', 11, 'G4/1.5 E4/.5 D4/2.5', 0, .52, atk=.2, rel=.5)
    s.pad('vln', 8, [(8, 'D3 A3'), (8, 'E3 A3'), (8, 'D3 G3'), (8, 'E3 G3')], .3, .5, atk=1.5, rel=1)


ROOT = ['A1', 'A1', 'D2', 'D2', 'G1', 'G1', 'E2', 'E2']


def low_B(s):
    for i, r in enumerate(ROOT):
        k = i * 2
        for t, d, v in ((0, 1.2, 1), (1.5, .4, .55), (2.5, 1, .7), (4, 1.2, .9), (5.5, .4, .55), (6, .4, .5), (7, .8, .7)):
            s.p('sub', k, f'{r}/{d}', t, .8 * v, atk=.012, rel=.07, vib=None)
        s.p('rub', k, f'{r}/3.6 r/.4 {r}/3.4*.85', 0, .6, atk=.2, rel=.3, vib=None, swell=.35)


def B(s):
    """雙索渡棧：左索每五個八分撥一次，右索每四個八分，四十個八分後才一起落下。"""
    snow(s, .8)
    s.pat('peg', 16, 'x..o..x...o..o..', ['E4', 'A4', 'D4'], .55), s.pat('step', 16, 'X.......x.......', 'A2', .55)
    for i in range(26):
        t = i * 2.5
        if t < 64:
            s.n('cabL', 0, t, 'A3' if i % 2 == 0 else 'E4', 1.5, .72 if i % 8 == 0 else .55)
    for i in range(32):
        s.n('cabR', 0, i * 2., 'D4' if i % 2 == 0 else 'A4', 1.5, .72 if i % 5 == 0 else .5)
    s.pat('drum', 16, 'X.....o...x.....|x.....o.......o.', {0: 'A1', 4: 'D2', 8: 'G1', 12: 'E2'}, .72), s.pat('grain', 16, '..o.,.o...o.,.,.', 'D7', .55, pans=(-.5, .5))
    s.pad('vln', 0, [(16, 'E3 A3 C4'), (16, 'D3 A3 E4'), (16, 'D3 G3 D4'), (15.5, 'E3 G3 D4')], .45, .7, atk=.9, rel=.9)
    s.p('solo', 2, 'A4/1 C5/.5 D5/1.5 ~E5/3 D5/1', 0, .6, atk=.1, rel=.4), s.p('solo', 6, 'D5/1 C5/.5 A4/1.5 ~G4/3 r/1', 0, .56, atk=.1, rel=.4)
    s.p('solo', 10, 'G4/1 A4/.5 C5/1.5 ~D5/3 E5/1', 0, .6, atk=.1, rel=.4), s.p('solo', 14, 'D5/1 C5/.5 G4/1.5 ~A4/3 r/1', 0, .56, atk=.1, rel=.4)


def B2(s):
    """冬汛乾河床：沒有殘響，石頭一顆一顆。"""
    s.bed('snow', [(200, .4, 1., 4), (640, .4, .4, 5)], width=.5)
    s.pat('peg', 16, 'x.......o.......', ['E3', 'D3'], .5), s.pat('step', 16, 'X.......x...,...', 'A2', .6)
    notes = ['A5', 'E5', 'G5', 'D5', 'C5', 'E5', 'A4']
    s.pat('ice', 16, 'x..o..x.,.o...o.|..x..o..x...o,..|x....o.x..o..x..|..o.x.....o.,.x.', notes, .62, .1, pans=(-.5, .35, .6, -.2))
    s.pat('drum', 16, 'x...............|......o.........', {0: 'A1', 4: 'D2', 8: 'G1', 12: 'E2'}, .55)
    for b, m in ((1, 'E4/1 D4/.5 C4/2'), (5, 'A3/1 C4/.5 D4/2'), (9, 'D4/1 C4/.5 G3/2'), (13, 'G3/1 A3/.5 E3/2')):
        s.p('solo', b, m, 1, .52, tr=0, atk=.12, rel=.18, swell=.3)
    s.pad('vln', 0, [(16, 'E3 A3'), (16, 'D3 A3'), (16, 'D3 G3'), (15.5, 'E3 G3')], .25, .3, atk=1.4, rel=.8)


def C(s):
    """斷橋頭：兩索改成十六分交錯，石頭與鼓落在同一塊板上。"""
    snow(s, .9)
    s.pat('peg', 16, 'x.o.x.o.x.o.x.o.', ['E4', 'A4', 'D4', 'G4'], .58), s.pat('step', 16, 'X...o...x...o...', 'A2', .6)
    R = {0: 'A1', 4: 'G1', 6: 'D2', 8: 'A1', 10: 'C2', 12: 'D2', 14: 'E2'}
    s.pat('drum', 16, 'X..x..x.X...x.o.|X..x..x..ox...x.', R, .86), s.pat('grain', 16, 'o.x.o.x.o.x.o.x,', 'E7', .6, pans=(-.55, .55))
    s.pat('ice', 16, '..x...x..o..x..o|..x..o..x...x.o.', ['A5', 'E5', 'G5', 'D5', 'C5'], .62, .1, pans=(-.55, .55, 0))
    for b in range(0, 16, 2):
        r = R[max(x for x in R if x <= b)]
        for t in (0, .75, 1.5, 2.5, 3, 4, 4.75, 5.5, 6, 7):
            s.p('sub', b, f'{r}/{.6 if t % 4 == 0 else .3}', t, .88 if t % 4 == 0 else .56, atk=.008, rel=.05, vib=None)
        s.p('rub', b, f'{r}/1.6 {r}/1.6*.8 {r}/.7*.7 {r}/1.6 {r}/2.2*.8', 0, .72, atk=.06, rel=.2, vib=None, swell=.3, leg=.4)
    L = [('A3', 'E4'), ('A3', 'E4'), ('G3', 'D4'), ('D4', 'A4'), ('A3', 'E4'), ('C4', 'G4'), ('D4', 'A4'), ('E4', 'A4')]
    for i, (a, b) in enumerate(L):
        for j in range(16):                    # 左右各撥一條五度，錯開一個十六分
            if j % 8 not in (3, 7):
                s.n('cabL', i * 2, j * .5, a if j % 2 == 0 else b, .4, .66 if j % 4 == 0 else .5)
            if j % 8 not in (1, 6):
                s.n('cabR', i * 2, j * .5 + .25, b if j % 2 == 0 else a, .4, .6 if j % 4 == 2 else .46)
    s.pad('vln', 0, [(16, 'E3 A3 C4 E4'), (8, 'D3 G3 D4 G4'), (8, 'D3 A3 D4 E4'), (8, 'E3 A3 E4 A4'), (8, 'E3 G3 C4 G4'), (8, 'D3 A3 D4 A4'), (7.5, 'E3 A3 D4 G4')], .62, .8, atk=.3, rel=.5)
    s.p('solo', 3, 'C5/.5 D5/.5 ~E5/2.5', 0, .62, atk=.06, rel=.4), s.p('solo', 11, 'G5/.5 E5/.5 ~D5/2.5', 0, .62, atk=.06, rel=.4)
    s.p('solo', 7, 'E5/1 ~D5/1 ~G5/1.8', 0, .7, atk=.05, rel=.5), s.p('solo', 15, 'E5/1 ~D5/2.4', 0, .7, atk=.05, rel=.5)


def D(s):
    """踏板一塊塊少下去：四拍、三拍、兩拍、一拍，之後只剩風。"""
    snow(s, 1., pts=((0, .7), (4, 1), (7, 1.5), (8, .8)))
    for b, hits in enumerate(((0, 1, 2, 3), (0, 1, 2), (0, 2), (0,), (0,))):
        for t in hits:
            s.n('peg', b, t, 'A4' if t == 0 else 'E4', .2, .6 - .06 * b), s.n('step', b, t, 'A2', .2, (.6 if t == 0 else .4) - .06 * b)
    s.p('rub', 0, 'A1/6 r/2 G1/6 r/2 A1/8', 0, .5, atk=.8, rel=1.2, vib=None)
    s.seq('home', 2, 'A4/1 E5/4', 0, .55)
    s.p('far', 3, 'E5/12', 0, .45, atk=2.5, rel=2.5, vib=None)
    s.pad('vln', 1, [(14, 'E3 A3')], .3, .6, atk=2, rel=2.5)
