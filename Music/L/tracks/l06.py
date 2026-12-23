"""L06 結果與復盤  80 BPM  D。只有鋼琴與低音單簧管。勝負兩版前 14 小節逐音相同，只差最後兩個和弦 (第 15、16 小節)。
看戰報時接 review 循環 (8 小節)：同樣兩種樂器、沒有掌聲、沒有片頭。"""
from engine.score import Ch
ID, TITLE, PLACE = 'L06', '結果與復盤', '演武場・結果與戰報'
BPM, KEY, LUFS = 80, 'D 多利亞；勝版收 G→D 大調，負版收 C→A 懸置', -22
STEMS = dict(piano='鋼琴', clarinet='低音單簧管')
SECTIONS = [('win', 16, False, 4.), ('lose', 16, False, 4.), ('review', 8, True, 0)]
SEED_AS = dict(lose='win')          # 兩版共用亂數，前 14 小節逐 sample 相同
REF, DIP = ('win', tuple(STEMS)), ()
SPACE = dict(rt=1.7, bright=.5, pre=20, early=((19, .13), (37, .10), (59, .06)), seed=1206)
CH = dict(
    pf=Ch('piano', 'piano', -22.5, pan=-.18, rev=.3, gm=0, hard=.32, t60=6., rel=.12),
    bc=Ch('clarinet', 'bcl', -23, pan=.3, rev=.34, gm=71, fc=1200, breath=.06),
)
CL = dict(atk=.09, rel=.3, port=.05, vib=(8, 4.6, .6), swell=.3, leg=.75)
#        低音、右手分散和弦 (每小節八個八分的骨架，留空處不彈)
P = [('D2', 'A3 . D4 E4 . A4 . E4'), ('C2', 'G3 . D4 E4 . G4 . .'), ('G2', 'B3 . D4 G4 . A4 . D4'), ('D2', 'A3 . D4 F4 . E4 . .'),
     ('F2', 'A3 . C4 G4 . A4 . C4'), ('C2', 'G3 . E4 D4 . G4 . .'), ('G2', 'B3 . D4 A4 . G4 . D4'), ('A2', 'E3 . B3 D4 . E4 . .'),
     ('D2', 'A3 D4 E4 A4 . E4 D4 .'), ('F2', 'A3 C4 G4 A4 . G4 . .'), ('G2', 'B3 D4 G4 B4 . A4 D4 .'), ('C2', 'G3 D4 E4 G4 . E4 . .'),
     ('F2', 'A3 . C4 E4 . G4 . .'), ('A2', 'E3 . A3 D4 . . . .')]
MEL = [(1, 'A3/1.5 B3/.5*.8 G3/1.6', .5), (3, 'E3/1 F3/1 ~D3/1.8', 0), (5, 'E3/1 G3/1*.8 ~D3/1.6', .5), (7, 'D3/1 E3/2.6', 0),
       (8, 'D3/1 A3/.5*.8 B3/.5*.85 ~A3/1.8', 0), (9, 'C4/1.5 A3/.5*.8 G3/1.7', 0), (10, 'B3/1 A3/.5*.8 G3/.5*.8 ~D3/1.8', 0), (11, 'E3/1.5 D3/.5*.8 ~G3/1.8', 0), (12, 'A3/2 G3/1 E3/1*.8', 0), (13, '~D3/3.2', 0)]


def bar(s, k, lo, rh, v=.6):
    s.n('pf', k, 0, lo, 3.6, v), s.n('pf', k, 2, lo[0] + '3', 1.8, v * .55)
    for e, q in enumerate(rh.split()):
        if q != '.':
            s.n('pf', k, e / 2, q, .9, v * (.85 if e % 4 == 0 else .7))


def common(s):
    s.arc((0, .85), (8, 1), (11, 1.06), (14, .9), (16, .9))
    s.mark(0, '復盤'), s.mark(14, '最後兩個和弦')
    for k, (lo, rh) in enumerate(P):
        bar(s, k, lo, rh)
    for k, q, b in MEL:
        s.p('bc', k, q, b, .7, tr=12, **CL)


def chord(s, k, notes, cl, v):
    for i, q in enumerate(notes.split()):
        s.n('pf', k, .02 * i, q, 3.7 if k == 14 else 5., v * (1 if i in (0, 4) else .85))
    s.p('bc', k, f'{cl}/{3.4 if k == 14 else 5}', 0, .6, tr=12, **CL)


def win(s):
    common(s)
    chord(s, 14, 'G2 D3 B3 E4 A4', 'B3', .6), chord(s, 15, 'D2 A2 F#3 A3 E4', 'A3', .55)


def lose(s):
    common(s)
    chord(s, 14, 'C2 G2 E3 D4 G4', 'E3', .6), chord(s, 15, 'A1 E2 A3 D4 E4', 'D3', .55)


def review(s):
    s.arc((0, .8), (4, .88), (8, .8))
    for k, i in enumerate((0, 1, 2, 3, 4, 5, 6, 7)):
        lo, rh = P[i]
        t = rh.split()
        bar(s, k, lo, ' '.join(q if e in (0, 3, 5) or k % 4 == 2 and e == 2 else '.' for e, q in enumerate(t)), .48)
    s.p('bc', 3, 'E3/1 ~D3/2.4', 0, .5, tr=12, **CL), s.p('bc', 6, 'B3/1 A3/1*.8 ~G3/2.4', 1, .5, tr=12, **CL)
