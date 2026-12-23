"""C11 卡俄斯／山口總調度場  144 BPM  B 小調
家常句＝共用記憶點移到 B：B4 F♯5 G♯5 (D♯5)。第四個音從不出現——每次都是第一條行進節奏踩進來。
六條行進節奏對應六座出線塔，C 段兩小節加一條，彼此長度不同，只在第 1、9 小節對齊。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C11', 'C11_Chaos', '卡俄斯', '山口總調度場', '山脊下扇形展開的六座出線塔'
BPM, KEY, LUFS = 144, 'B 小調', -18.5
AREAS = dict(A='避難列車廊', B='山口聯絡橋', B2='雪崩防護廊', C='六線匯流坪', D='最後一節車尾')
LEAK = 'B11 沒有旋律，先露它的做法：C 段第 9 小節留半拍空缺，只有一條銅管線穿過去'
THEME = '共用記憶點移調為 B4–F♯5–G♯5–(D♯5)，第四音永遠被行進節奏截斷（A 段四次、D 段一次），完整句留給團聚'
NOTES = '列車廊的四音家常句被行進節奏截斷；六條行進節奏依序加入；雪廊收成單聲道，最後兩小節才撐開；精英段第 5–8、13–14 小節前景全空，留給對講。'
SPACE = dict(rt=2.3, bright=.5, pre=24, early=((27, .15), (58, .12), (101, .09)), seed=1111)
SPACE_B2 = dict(rt=1.2, bright=.3, pre=8, early=((9, .25), (16, .2), (26, .14)))
WIDTH = {'B2': [(0, 1), (.4, 0), (13.5, 0), (15.6, 1), (16, 1)]}
CH = dict(
    air=Ch('field', 'bow', -37, rev=.3, gm=None),
    hum=Ch('field', 'rail', -30, rev=.3, gm=89, eq=(('lp', 900, 1),)),
    lamp=Ch('field', 'flag', -32, rev=.6, far=.2, gm=92, players=3, spread=.8, air=.08),
    bas=Ch('low', 'bass', -21.5, rev=.03, gm=38, fc=560, sub=.56, grit=.08, eq=(('lp', 1700, 1),)),
    cb=Ch('low', 'bow', -25.5, rev=.15, gm=43, body='bass', fc=850, noise=.06),
    clk=Ch('tick', 'modal', -31, pan=.2, rev=.15, drum=76, mode='wood', t60=.09, click=.2, clickf=2600),
    heel=Ch('tick', 'felt', -27.5, rev=.1, drum=41, t60=.18, drop=1.2),
    kick=Ch('drive', 'felt', -23, rev=.12, drum=36, t60=.3, drop=1.6),
    m1=Ch('drive', 'felt', -27.5, pan=-.7, rev=.15, drum=43, t60=.17, drop=1.2),
    m2=Ch('drive', 'felt', -28, pan=.7, rev=.15, drum=47, t60=.15, drop=1.2),
    m3=Ch('drive', 'modal', -29.5, pan=-.42, rev=.2, drum=77, mode='wood', t60=.14, click=.12),
    m4=Ch('drive', 'modal', -30, pan=.42, rev=.2, gm=13, mode='pipe', t60=.2, click=.1),
    m5=Ch('drive', 'pluck', -28, pan=-.2, rev=.2, gm=25, t60=.5, bright=.5, damp=.6),
    m6=Ch('drive', 'pluck', -28, pan=.2, rev=.2, gm=28, body='ruan', t60=.5, bright=.55, damp=.6),
    st=Ch('inner', 'bow', -26, rev=.35, gm=48, body='viola', fc=1500, noise=.06, players=4, spread=.7),
    br=Ch('inner', 'brass', -26, pan=.1, rev=.35, gm=57, fc=900, players=3, spread=.5),
    home=Ch('lead', 'piano', -24, pan=-.22, rev=.45, gm=0, t60=5, hard=.3, rel=.12),
    hn=Ch('lead', 'brass', -25.5, pan=-.4, rev=.5, far=.15, gm=60, fc=900),
)
MARCH = dict(m1='X..o..x.', m2='X.o.x.o.x.o.', m3='x..x..x.x.', m4='X...o.', m5='X.ox.ox.o.x.o.', m6='x...x.o.x...o.x.x.')
MP = dict(m1='F#2', m2='B2', m3='F#4', m4='B4', m5=['B3', 'F#3', 'D4'], m6=['F#3', 'B3', 'C#4'])


def march(s, ch, b0, b1, v=.6):
    s.pat(ch, (b0, b1), MARCH[ch], MP[ch], v, .2)


def base(s, bars, v=.5):
    s.bed('air', [(90, .5, 1., 5), (320, .5, .5, 7), (2100, .6, .12, 6)])
    s.pat('clk', bars, 'x...o...x...o...', ['F#4', 'B4'], v), s.pat('heel', bars, 'X...o...x...o...', 'B2', v)


def family(s, bar, v=.55, cut='m1', extra=1.):
    """家常句：四分、八分、八分，然後該落下的二分音符被行進節奏蓋掉。"""
    s.seq('home', bar, 'B4/1 F#5/.5 G#5/.5', 0, v), s.n('home', bar, 0, 'B3', 2, v * .6), s.n('home', bar, 0, 'D#4', 2, v * .45)
    s.pat(cut, (bar, bar + 1), '........X.oxX.x.', MP[cut] if isinstance(MP[cut], str) else MP[cut][0], .62 * extra, .2)


def A(s):
    """避難列車廊：有人在哼歌。"""
    base(s, 16)
    s.p('hum', 0, 'B1/62', 0, .5, atk=2, rel=1.2, vib=None, swell=0)
    s.p('lamp', 0, 'F#5/28 r/4 F#5/28 r/4', 0, .4, atk=2.5, rel=2, vib=None)
    for b, r in zip(range(0, 16, 2), ('B1', 'B1', 'E2', 'A1', 'B1', 'B1', 'E2', 'F#1')):
        s.p('bas', b, f'{r}/1.4 r/1.6 {r}/.5*.6 r/.5 {r}/1.2*.75 r/1.3 {r}/.5*.55', 0, .66, atk=.012, rel=.07, vib=None)
    family(s, 1, .55, 'm1'), family(s, 5, .56, 'm2'), family(s, 9, .58, 'm3'), family(s, 13, .58, 'm4')
    march(s, 'm1', 10, 13, .4), march(s, 'm1', 14, 16, .45)
    s.pat('kick', (8, 16), 'x...............|........o.......', 'B1', .5)
    s.pad('st', 2, [(8, 'D3 F#3'), (8, 'E3 B3'), (8, 'E3 A3'), (8, 'F#3 B3'), (8, 'D3 B3'), (8, 'E3 B3'), (7.5, 'C#3 F#3')], .32, .5, atk=1.2, rel=.9)


R8 = ['B1', 'B1', 'G1', 'A1', 'B1', 'D2', 'E2', 'F#1']


def low_B(s):
    for i, r in enumerate(R8):
        f = {'B1': 'F#2', 'G1': 'D2', 'A1': 'E2', 'D2': 'A2', 'E2': 'B2', 'F#1': 'C#2'}[r]
        for t, q, d, v in ((0, r, .7, 1), (1, r, .3, .55), (1.5, r, .3, .5), (2, f, .6, .7), (3, r, .3, .6), (3.5, r, .3, .5), (4, r, .7, .9), (5, r, .3, .55), (5.5, f, .3, .55), (6, r, .6, .7), (7, f, .6, .65)):
            s.p('bas', i * 2, f'{q}/{d}', t, .82 * v, atk=.008, rel=.045, vib=None)
        s.p('cb', i * 2, f'{r}/7.6', 0, .5, atk=.4, rel=.4, vib=None)


CHB = [(8, 'D3 F#3 B3'), (8, 'D3 F#3 C#4'), (8, 'D3 G3 B3'), (8, 'E3 A3 C#4'), (8, 'D3 F#3 B3'), (8, 'F#3 A3 D4'), (8, 'E3 G3 B3'), (7.5, 'C#3 F#3 A#3')]


def B(s):
    """山口聯絡橋：三條行進節奏。"""
    base(s, 16, .55)
    R = {i * 2: r for i, r in enumerate(R8)}
    s.pat('kick', 16, 'X.......x.......|X.......x.....o.', R, .74)
    march(s, 'm1', 0, 16, .55), march(s, 'm2', 4, 16, .5), march(s, 'm3', 8, 16, .5)
    s.pad('st', 0, CHB, .52, .7, atk=.25, rel=.4)
    s.p('hn', 1, 'F#4/2 E4/.5 D4/.5 C#4/2 B3/2.5', 0, .56, atk=.08, rel=.4), s.p('hn', 5, 'D4/2 E4/.5 F#4/.5 E4/2 C#4/2.5', 0, .56, atk=.08, rel=.4)
    s.p('hn', 9, 'B4/2 A4/.5 F#4/.5 D4/2 A4/2.5', 0, .58, atk=.08, rel=.4), s.p('hn', 13, 'G4/2 F#4/.5 E4/.5 C#4/2 F#4/2', 0, .56, atk=.08, rel=.4)
    for i, (_, c) in enumerate(CHB):
        s.p('br', i * 2, f'{c.split()[0]}/1.4 r/2.6 {c.split()[1]}/1.4 r/2.5', 0, .45, atk=.05, rel=.2, vib=None)


def B2(s):
    """雪崩防護廊：單聲道。出廊前兩小節慢慢撐開。"""
    s.bed('air', [(150, .5, 1., 4), (480, .5, .6, 6)], pts=((0, 1), (13, 1), (15.5, 1.8), (16, 1)))
    s.pat('clk', 16, 'x...,...x...,...', 'F#4', .52), s.pat('heel', 16, 'X...o...x...o...', 'B2', .55)
    s.pat('kick', 16, 'x...............|........o.......', {i * 2: r for i, r in enumerate(R8)}, .55)
    march(s, 'm3', 2, 16, .38)
    s.p('hn', 2, 'B3/3 C#4/1 D4/3', 0, .5, atk=.2, rel=.5), s.p('hn', 6, 'E4/3 D4/1 C#4/3', 0, .5, atk=.2, rel=.5), s.p('hn', 10, 'D4/3 E4/1 F#4/3', 0, .52, atk=.2, rel=.5)
    s.pad('st', 0, [(16, 'D3 F#3'), (16, 'D3 G3'), (16, 'D3 A3'), (8, 'E3 B3')], .3, .7, atk=1, rel=.8)
    s.p('st', 14, 'F#3/7.5', 0, .5, pan=-.8, atk=1.5, rel=.4), s.p('st', 14, 'A#3/7.5', 0, .5, pan=.8, atk=1.5, rel=.4), s.p('st', 14, 'C#4/7.5', 0, .5, pan=0, atk=1.5, rel=.4), s.p('lamp', 14, 'F#5/7', 0, .55, atk=1.5, rel=.6, vib=None)


def C(s):
    """六線匯流坪：每兩小節併進一條線，第 9 小節全部到齊。"""
    base(s, 16, .62)
    Rr = ['B1', 'B1', 'G1', 'A1', 'B1', 'D2', 'G1', 'F#1']
    R = {i * 2: r for i, r in enumerate(Rr)}
    s.pat('kick', 16, 'X...x...X...x...|X...x...X..ox.o.', R, .86)
    for ch, b in (('m1', 0), ('m2', 0), ('m3', 2), ('m4', 4), ('m5', 6), ('m6', 8)):
        march(s, ch, b, 8 if b < 8 else 16, .62)
        if b < 8:
            march(s, ch, 8, 16, .66)
    for i, r in enumerate(Rr):
        f = {'B1': 'F#2', 'G1': 'D2', 'A1': 'E2', 'D2': 'A2', 'F#1': 'C#2'}[r]
        for t in range(16):
            if t % 8 != 7:
                s.p('bas', i * 2, f'{f if t % 8 == 6 else r}/{.38 if t % 2 == 0 else .26}', t * .5, .88 if t % 4 == 0 else .6, atk=.006, rel=.035, vib=None)
        s.p('cb', i * 2, f'{r}/3.8 {r}/3.6', 0, .62, atk=.1, rel=.25, vib=None, leg=.4)
    ch = [(8, 'D3 F#3 B3 F#4'), (8, 'D3 F#3 C#4 F#4'), (8, 'D3 G3 B3 F#4'), (8, 'E3 A3 C#4 E4'), (8, 'D3 F#3 B3 D4'), (8, 'F#3 A3 D4 F#4'), (8, 'D3 G3 B3 E4'), (7.5, 'C#3 F#3 A#3 E4')]
    s.pad('st', 0, ch, .6, .8, atk=.18, rel=.3)
    for i, (_, c) in enumerate(ch):
        n = c.split()
        for t, d in ((0, .8), (1.5, .4), (4, .8), (5.5, .4), (6.5, .8)):
            s.p('br', i * 2, f'{n[1]}/{d}', t, .56, atk=.03, rel=.1, vib=None), s.p('br', i * 2, f'{n[2]}/{d}', t, .5, atk=.03, rel=.1, vib=None, pan=.4)
    s.p('hn', 1, 'F#4/1.5 G4/.5 F#4/1 D4/1 C#4/3', 0, .64, atk=.05, rel=.3), s.p('hn', 8, 'r/2 F#4/2.5', 0, .78, atk=.05, rel=.4), s.hole(8, 2.5, .5, ('low', 'tick', 'drive', 'inner'))
    s.p('hn', 10, 'A4/1.5 F#4/.5 E4/1 D4/1 E4/3', 0, .64, atk=.05, rel=.3), s.p('hn', 14, 'E4/1.5 D4/.5 C#4/1 A#3/1 C#4/3', 0, .62, atk=.05, rel=.3)


def D(s):
    """最後一節車尾：家常句再說一次，這回連行進節奏也沒來接。"""
    s.bed('air', [(90, .5, 1., 2), (320, .5, .6, 3), (2100, .6, .16, 3)], width=1)
    s.pat('heel', 8, 'X...............', 'B2', .5), s.pat('clk', 8, 'x...............|........o.......', 'F#4', .42)
    s.p('bas', 0, 'B1/3', 0, .5, atk=.03, rel=.6, vib=None), s.p('bas', 4, 'G1/3', 0, .5, atk=.03, rel=.6, vib=None)
    s.seq('home', 2, 'B4/1 F#5/.5 G#5/.5', 0, .5), s.n('home', 2, 0, 'B3', 3, .3)
    s.p('lamp', 1, 'F#5/10', 0, .5, atk=2, rel=2, vib=None), s.pad('st', 4, [(12, 'D3 F#3')], .32, .7, atk=2, rel=1.8)
    s.pat('m1', (7, 8), '........o.......', 'F#2', .4)
