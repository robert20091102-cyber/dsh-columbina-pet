"""K05 單堡連戰：外橋哨站 → 側堡機庫 → 內堡升降坪。全程 120 BPM、C 小調。
共用一個兩小節的換班短句 (G–C–D–E♭–C)，依位置放在遠處（外橋）、頭頂（側堡）、腳下（內堡）：靠距離、頻帶與材質區分，不靠左右。
只有第二條接道的直通出口末兩小節才出現左右兩把低弦，接 B09 雙刀。"""
from engine.score import Ch
ID, DIR, TITLE = 'K05', 'K05_單堡連戰', '單堡連戰'
STOPS = ('外橋哨站', '側堡機庫', '內堡升降坪')
KEYS, BPMS, BASES = ('C 小調', 'C 小調', 'C 小調'), (120, 120, 120), ('B09', 'B09', 'B09')
EXTRA_ZH = '兩把低弦（只在第二條接道直通出口有聲，其餘出口為靜音）'
NOTE = 'extra 只有在確認下一場是軍官時才開；否則關閉，直通出口仍成立。'
SPACE = dict(rt=2.0, bright=.45, pre=20, early=((26, .18), (57, .14), (93, .08)), seed=3505)
CH = dict(
    fort=Ch('place', 'bow', -34, rev=.35, gm=None),
    span=Ch('place', 'tube', -34, rev=.4, parts=(1, 2, 3), tilt=.6, width=.8),
    far=Ch('tone', 'brass', -29, rev=1.6, fc=700, mute=.6, eq=(('lp', 2200, 1),)),
    over=Ch('tone', 'modal', -28, rev=.5, mode='lamella', t60=.7, click=.12, clickf=3000, eq=(('hp', 420, 2),), width=1.4),
    under=Ch('tone', 'modal', -24, rev=.15, mode='wood', t60=.5, click=.05, clickf=700, soft=.003, eq=(('lp', 900, 2),)),
    pad=Ch('tone', 'bow', -29, rev=.45, body='cello', fc=850, noise=.07, players=3, spread=.8),
    drum=Ch('pulse', 'felt', -24, rev=.15, t60=.35, drop=1.4),
    rack=Ch('pulse', 'modal', -31, pan=.15, rev=.15, mode='wood', t60=.07, click=.5, clickf=2400),
    low=Ch('pulse', 'bass', -25, rev=.05, fc=300, sub=.7, eq=(('lp', 1000, 1),)),
    left=Ch('extra', 'bow', -23, pan=-.5, rev=.2, body='cello', fc=1500, noise=.06),
    right=Ch('extra', 'bow', -23.5, pan=.5, rev=.25, body='bass', fc=1200, noise=.08),
)
P = dict(atk=1., rel=1.6, vib=(7, 4, 1), swell=.35)
SHIFT = 'G3/.5 C4/.5 D4/1 r/.5 Eb4/1 C4/.5 r/4'      # 換班短句


def far(s, k, v=.6, b=0):
    s.p('far', k, 'G3/.5 C4/.5 D4/1 r/.5 Eb4/1 C4/1', b, v, atk=.06, rel=.6, vib=None, port=.03)


def over(s, k, v=.65, b=0):
    s.seq('over', k, SHIFT, b, v, tr=12)


def under(s, k, v=.75, b=0):
    s.seq('under', k, SHIFT, b, v, tr=-12)


def bed(s):
    s.bed('fort', [(150, .45, 1., 4), (430, .5, .5, 6), (1300, .5, .15, 7)], depth=.6)


def walk(s, k, v, half=False):
    s.hits('drum', k, [0, (2, .75)] if half else [0, (1, .5), (2, .85), (3, .5), (3.5, .35)], 'C2', v)
    if not half:
        s.hits('rack', k, [.5, 1.5, 2.5, (3.5, .7)], 'G4', v * .8)


def h1(s):
    bed(s)
    far(s, 0, .7), far(s, 2, .55, .5), s.p('pad', 0, 'C3/8 Ab2/7', 0, .55, **{**P, 'atk': .4}), s.p('pad', 0, 'G3/8 Eb3/7', 0, .45, **P), s.p('low', 0, 'C2/3 r/5 Ab1/5', 0, .5, atk=.05, rel=.8, vib=None)


def w1(s):                                    # 短句由遠處走到頭頂；中間有整小節的空
    bed(s)
    L = {**P, 'atk': 2.2, 'rel': 2.4}
    s.p('span', 0, 'C2/31', .2, .6, atk=2., rel=2., vib=None), s.p('pad', 0, 'C3/15 F2/15', .3, .5, **L), s.p('pad', 0, 'G3/15 Ab3/15', 1, .4, **L)
    far(s, 0, .55, 1.5), far(s, 3, .4, .75), over(s, 5, .45, 1.25), s.n('over', 7, 1.5, 'G5', 1, .3)
    for t, v in ((6.2, .35), (17.5, .35), (27.1, .3)):
        s.n('drum', 0, t, 'C2', .5, v)


def g1(s):
    over(s, 0, .65), over(s, 2, .75), s.p('pad', 0, 'F2/4 G2/4 C3/7', 0, .55, **{**P, 'atk': .3}), s.p('pad', 0, 'Ab3/4 G3/4 Eb3/7', 0, .45, **{**P, 'atk': .3})
    walk(s, 0, .5, True), walk(s, 1, .6, True), walk(s, 2, .8), walk(s, 3, .85), s.p('low', 2, 'C2/1.5 r/.5 C2/1.5 r/.5 F1/1.5 r/.5 G1/1.6', 0, .7, atk=.015, vib=None)


def d1(s):                                    # 跳過側堡：短句直接沉到腳下
    under(s, 0, .7), under(s, 2, .8), s.p('pad', 0, 'F2/4 G2/4 C3/7', 0, .55, **P), s.p('pad', 0, 'C3/8 G2/7', 0, .4, **P)
    walk(s, 1, .55, True), walk(s, 2, .8), walk(s, 3, .85), s.p('low', 2, 'C2/1.5 r/.5 C2/1.5 r/.5 F1/1.5 r/.5 G1/1.6', 0, .7, atk=.015, vib=None)


def b1(s):
    far(s, 0, .5, 1), s.p('far', 2, 'G3/1 C4/5', 0, .45, atk=.1, rel=1.4, vib=None, cresc=(1, .5)), s.p('pad', 0, 'F2/4 C3/10', 0, .5, **P), s.p('pad', 0, 'Ab3/4 G3/10', 0, .4, **P), s.p('low', 2, 'C2/4', 0, .45, atk=.08, rel=1.4, vib=None)


def h2(s):
    bed(s)
    over(s, 0, .7), over(s, 2, .5, .5), s.p('pad', 0, 'C3/8 F2/7', 0, .55, **{**P, 'atk': .4}), s.p('pad', 0, 'Eb3/8 C3/7', 0, .45, **P), s.p('low', 0, 'C2/3 r/5 F1/5', 0, .5, atk=.05, rel=.8, vib=None)


def w2(s):                                    # 頭頂走到腳下
    bed(s)
    L = {**P, 'atk': 2.2, 'rel': 2.4}
    s.p('span', 0, 'G1/31', .2, .6, atk=2., rel=2., vib=None), s.p('pad', 0, 'G2/15 F2/15', .3, .5, **L), s.p('pad', 0, 'D3/15 C3/15', 1, .4, **L)
    over(s, 0, .45, 1.25), s.n('over', 2, 2.5, 'C5', 1, .3), under(s, 3, .5, 1.5), under(s, 6, .6, .5)
    for t, v in ((9.4, .35), (20.3, .4), (29.6, .3)):
        s.n('drum', 0, t, 'C2', .5, v)


def g2(s):
    under(s, 0, .75), under(s, 2, .85), s.p('pad', 0, 'F2/4 G2/4 C3/7', 0, .5, **{**P, 'atk': .3}), s.p('pad', 0, 'C3/4 D3/4 G2/7', 0, .4, **{**P, 'atk': .3})
    walk(s, 0, .5, True), walk(s, 1, .65, True), walk(s, 2, .85), walk(s, 3, .9), s.p('low', 2, 'C2/1.5 r/.5 C2/1.5 r/.5 F1/1.5 r/.5 G1/1.6', 0, .7, atk=.015, vib=None)
    K = dict(atk=.05, rel=.15, vib=(14, 5, .3))    # 左右兩把低弦：左先、右晚一小節，最後兩拍合在 G
    s.p('left', 2, 'C3/1.5 D3/.5 Eb3/2 | F3/1 D3/1 G2/1.8', 0, .8, **K), s.p('right', 3, 'C3/1 F2/1 G2/1.8', 0, .75, **K)


OPEN = {0, 2, 5, 7}


def d2(s):
    under(s, 0, .55, 1), s.p('pad', 0, 'F2/6 G2/8', 0, .5, **P), s.p('pad', 0, 'C3/6 D3/8', 0, .45, **P), s.n('under', 3, 0, 'G2', 1, .5)


def b2(s):
    over(s, 0, .45, 1), s.p('pad', 0, 'F2/4 C3/10', 0, .5, **P), s.p('pad', 0, 'C3/4 G3/10', 0, .4, **P), s.n('over', 3, 0, 'C5', 1, .35), s.p('low', 2, 'C2/4', 0, .45, atk=.08, rel=1.4, vib=None)
