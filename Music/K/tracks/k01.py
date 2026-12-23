"""K01 甲／要塞：驗車場 132 → 月台 104 → 要塞 120。
過磅室金屬簧片交給兩條鐵軌，再交橋上巡防鼓。D 多利亞 →（D E G A B）→ B 小調 →（G B D，正好是 C 小調的屬和弦）→ C 小調。
不出現 Raven、巨鉗翼刃、軍官的任何動機，所以重訪時不遇首領也成立。"""
from engine.score import Ch
ID, DIR, TITLE = 'K01', 'K01_甲_要塞', '甲／要塞'
STOPS = ('風切驗車場', '雙軌拆解月台', '守橋軍械要塞')
KEYS, BPMS, BASES = ('D 多利亞', 'B 小調', 'C 小調'), (132, 104, 120), ('B08', 'B04', 'B09')
EXTRA_ZH = '磅秤簧片的不規則餘擺；關掉即為重訪版'
NOTE = '重訪：關閉 extra，直接用 h＋g（8 小節）。'
SPACE = dict(rt=1.9, bright=.5, pre=16, early=((17, .2), (37, .16), (71, .1)), seed=3101)
CH = dict(
    air=Ch('place', 'bow', -34, rev=.3, gm=None),
    hum=Ch('place', 'tube', -34, rev=.4, parts=(1, 2, 3), tilt=.6, width=.8),
    reed=Ch('tone', 'modal', -26, pan=-.25, rev=.35, mode='lamella', t60=1.3, click=.12, clickf=2600),
    rail=Ch('tone', 'metal', -27, rev=.5, warp=1., width=.7, eq=(('lp', 3200, 1),)),
    pad=Ch('tone', 'bow', -28, rev=.45, body='cello', fc=900, noise=.07, players=3, spread=.8),
    tie=Ch('pulse', 'modal', -28, pan=.2, rev=.2, mode='plate', t60=.18, click=.3, clickf=1800),
    drum=Ch('pulse', 'felt', -23.5, rev=.2, t60=.42, drop=1.4),
    stick=Ch('pulse', 'modal', -30, pan=-.15, rev=.2, mode='wood', t60=.08, click=.5, clickf=2400),
    low=Ch('pulse', 'bass', -25, rev=.05, fc=320, sub=.7, eq=(('lp', 1100, 1),)),
    sway=Ch('extra', 'modal', -31, pan=.4, rev=.5, mode='lamella', t60=.9, click=.1, clickf=3000),
)
P = dict(atk=.8, rel=1.4, vib=(8, 4, 1), swell=.35)


def bed(s, v=1.):
    s.bed('air', [(160, .5, 1. * v, 4), (520, .5, .5 * v, 6), (1500, .5, .15 * v, 5)], depth=.6)


def h1(s):                                    # 驗車場去鼓：低音只剩根音，簧片接走金屬弦的位置
    bed(s)
    s.p('low', 0, 'D2/3 r/1 D2/2 r/2 D2/3', 0, .6, atk=.02, rel=.5, vib=None), s.p('pad', 0, 'D3/8 A2/7', 0, .55, **P), s.p('pad', 0, 'A3/8 G3/7', 0, .45, **P)
    s.seq('reed', 0, 'D4/1.5 A4/1.5 E4/1 | D4/1.5 G4/2.5 | A4/2 E4/2 | D4/4', .5, .7)
    for t, v in ((2.75, .5), (5.6, .45), (8.9, .4), (12.6, .35)):
        s.n('sway', 0, t, 'A5', .5, v)


def w1(s):                                    # 磅秤慢慢擺平：沒有拍，簧片間距一直在變
    bed(s)
    s.p('hum', 0, 'D2/31', .2, .6, atk=2., rel=2., vib=None), s.p('pad', 0, 'D3/15 E3/14', 0, .5, **{**P, 'atk': 2., 'rel': 2.}), s.p('pad', 0, 'A3/15 B3/14', .5, .4, **{**P, 'atk': 2., 'rel': 2.})
    for t, q, v in ((.4, 'A4', .6), (3.1, 'E4', .5), (6.6, 'D4', .6), (9.2, 'G4', .45), (13.3, 'A4', .55), (17.1, 'B4', .55), (19.4, 'E4', .5), (23.8, 'D4', .55), (27., 'G4', .45), (30.1, 'E4', .4)):
        s.n('reed', 0, t, q, 1, v)
    for k, m in ((1, 'D4/6'), (3, 'E4/6'), (5, 'B3/7')):
        s.p('rail', k, m, 1, .5, atk=1.2, rel=2., vib=None, swell=.5)
    for t in (2.2, 5.3, 11.4, 15.8, 21.2, 25.7):
        s.n('sway', 0, t, 'E5' if t < 16 else 'B5', .5, .5)


def g1(s):                                    # 兩條鐵軌成形，枕木給出 104
    s.p('rail', 0, 'B3/7', 0, .7, atk=.3, rel=1.2, vib=None), s.p('rail', 0, 'F#4/6', 1, .6, atk=.3, rel=1.2, vib=None), s.p('rail', 2, 'D4/3.5 C#4/3.5', 0, .7, atk=.2, rel=1.2, vib=None)
    s.p('pad', 0, 'B2/8 G2/4 F#2/3.6', 0, .6, **P), s.p('pad', 0, 'F#3/8 D3/4 C#3/3.6', 0, .5, **P)
    s.hits('drum', 0, [(0, .6), (4, .7)], 'B1', .8), s.hits('drum', 2, [(0, .8), (2, .6), (4, .9), (6, .8), (7, .5)], 'B1', .85)
    s.hits('tie', 1, [2, (3, .6)], 'D4', .5), s.hits('tie', 2, [.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5], 'F#4', .55)
    s.p('low', 2, 'B1/1.5 r/.5 B1/2 D2/1.5 r/.5 C#2/1.8', 0, .7, atk=.015, vib=None), s.n('reed', 0, .5, 'E4', 1, .4)


def d1(s):                                    # 跳過月台：D–G 直接當 C 小調的屬音，巡防鼓先到
    s.p('pad', 0, 'G2/8 G2/4 G2/3.6', 0, .6, **P), s.p('pad', 0, 'D3/8 Eb3/4 D3/3.6', 0, .5, **P), s.p('rail', 0, 'G3/5', 1, .5, atk=.6, rel=1.4, vib=None)
    patrol(s, 1, .5, True), patrol(s, 2, .7), patrol(s, 3, .8), s.p('low', 2, 'C2/1.5 r/.5 C2/2 G1/1.5 r/.5 G1/1.8', 0, .65, atk=.015, vib=None)
    s.seq('reed', 0, 'A4/2 G4/2 D4/3', 0, .5)


def b1(s):                                    # 封閉返回：秤回到零
    s.p('pad', 0, 'D3/6 D3/7', 0, .5, **P), s.p('pad', 0, 'A3/6 A2/7', 0, .4, **P), s.seq('reed', 0, 'E4/3 A4/3 D4/4 D4/3', 0, .5), s.p('low', 2, 'D2/4', 0, .5, atk=.05, rel=1.5, vib=None)
    s.n('sway', 0, 4.4, 'A5', .5, .4), s.n('sway', 0, 7.1, 'D5', .5, .3)


def patrol(s, k, v, half=False):
    """巡防鼓：走路的鼓型，不寫成腳步聲。"""
    s.hits('drum', k, [0, (2, .8)] if half else [0, (1.5, .5), (2, .85), (3.5, .45)], 'C2', v)
    if not half:
        s.hits('stick', k, [(x / 2, .8 if x % 2 else .5) for x in range(8)] + [(2.75, .4)], 'G4', v * .8)


def h2(s):
    bed(s)
    s.p('rail', 0, 'B3/7', 0, .7, atk=.05, rel=1.6, vib=None), s.p('rail', 0, 'F#4/5 ~D4/2', .5, .6, atk=.05, rel=1.6, vib=None), s.p('rail', 2, 'G3/7', 0, .6, atk=.4, rel=1.6, vib=None)
    s.p('pad', 0, 'B2/4 D3/4 G2/7', 0, .6, **P), s.p('pad', 0, 'F#3/4 A3/4 B3/7', 0, .45, **P), s.p('low', 0, 'B1/3 r/1 D2/3 r/1 G1/6', 0, .55, atk=.03, rel=.8, vib=None)
    for t, v in ((1.5, .5), (6.2, .4), (10.7, .35)):
        s.n('sway', 0, t, 'F#5' if t < 8 else 'D5', .5, v)


def w2(s):                                    # 軌聲變成橋身：G–D–B
    bed(s)
    s.p('hum', 0, 'G2/31', .2, .6, atk=2., rel=2., vib=None)
    for k, m in ((0, 'D4/7'), (2, 'G3/8'), (4, 'B3/7'), (6, 'D4/6')):
        s.p('rail', k, m, .5, .55, atk=1.2, rel=2., vib=None, swell=.5)
    s.p('pad', 0, 'G2/15 G2/15', 0, .5, **{**P, 'atk': 2., 'rel': 2.}), s.p('pad', 1, 'D3/12 B2/12', 1, .45, **{**P, 'atk': 2., 'rel': 2.})
    for t, v in ((3.2, .5), (11.6, .55), (18.3, .45), (26.9, .5)):   # 遠處半拍鼓點，間距不等
        s.n('drum', 0, t, 'G1', .5, v)
    for t in (5.4, 9.1, 14.7, 22.6, 29.3):
        s.n('sway', 0, t, 'D5', .5, .45)


def g2(s):
    s.p('pad', 0, 'G2/8 C3/4 G2/3.6', 0, .6, **P), s.p('pad', 0, 'B2/8 Eb3/4 D3/3.6', 0, .5, **P)
    s.p('rail', 0, 'D4/5', 0, .5, atk=.05, rel=1.5, vib=None)
    patrol(s, 0, .5, True), patrol(s, 1, .65, True), patrol(s, 2, .8), patrol(s, 3, .9), s.p('low', 2, 'C2/1.5 r/.5 C2/2 G1/1.5 r/.5 G1/1.8', 0, .7, atk=.015, vib=None)


OPEN = {2, 7, 9}


def d2(s):                                    # 不指定去處：停在 G–D
    s.p('pad', 0, 'G2/8 G2/7', 0, .55, **P), s.p('pad', 0, 'D3/8 D3/7', 0, .5, **P), s.p('rail', 0, 'D4/4 ~G4/6', 1, .5, atk=.6, rel=2.2, vib=None), s.n('reed', 2, 0, 'D4', 2, .55), s.n('reed', 3, 1, 'G4', 2, .4)


def b2(s):
    s.p('rail', 0, 'D4/3 ~B3/7', 0, .55, atk=.05, rel=2., vib=None), s.p('pad', 0, 'G2/5 B2/8', 0, .5, **P), s.p('pad', 0, 'D3/5 F#3/8', 0, .4, **P), s.n('drum', 2, 0, 'B1', 1, .6), s.p('low', 2, 'B1/4', 0, .5, atk=.05, rel=1.5, vib=None)
