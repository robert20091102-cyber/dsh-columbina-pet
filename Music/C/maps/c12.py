"""C12 晷司・瑟菈／主爐日晷宮  90 BPM  D 小調，向 D 大調借 F♯ 與 B♮
每戶窗是一枚軟鍵。配電街 A 段由一扇窗加到十二扇；D 段倒著熄，最後數得出來還亮著五盞（主角與四位老友）。
掌心黑球：極低的 D1–E♭1 二度，只有 C 段聽得見。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C12', 'C12_Sera', '晷司・瑟菈', '主爐日晷宮', '斜跨主爐上空的一根巨大晷針'
BPM, KEY, LUFS = 90, 'D 小調向 D 大調借色', -20
AREAS = dict(A='萬戶配電街', B='停爐議廊', B2='冷卻片地下廊', C='值班中庭', D='回頭看燈')
LEAK = 'B12 掌心黑球的低音半音 D–E♭–D，放慢成三小節一口氣（C 段第 1、5、9、13 小節起）'
THEME = '共用記憶點原調只用前三音 D4–A4–B4，散在不同窗戶裡（A 段第 13 小節、D 段第 3 小節），F♯4 不接在後面；完整句留給團聚'
NOTES = '軟鍵由一扇窗加到十二扇；議廊只有弦樂內聲；地下線改由氣柱接管；中庭第一次聽清黑球低音；整隊段回頭數燈，最後剩五盞。'
SPACE = dict(rt=3.0, bright=.5, pre=24, early=((29, .14), (66, .12), (121, .09)), seed=1212)
SPACE_B2 = dict(rt=2.0, bright=.25, pre=10, early=((11, .24), (19, .2), (33, .15)), modes=((146.8, 1.2, .3), (220, .9, .2)))
CH = dict(
    air=Ch('field', 'bow', -38, rev=.3, gm=None),
    furn=Ch('field', 'pipeharm', -30.5, rev=.5, gm=89, parts=(2, 3, 4, 5, 6, 8), width=.5),
    bas=Ch('low', 'bass', -23, rev=.04, gm=38, fc=340, sub=.66, eq=(('lp', 1200, 1),)),
    vc=Ch('low', 'bow', -25.5, rev=.3, gm=42, body='cello', fc=850, noise=.06, players=2, spread=.2),
    orb=Ch('low', 'bass', -21.5, rev=.15, gm=39, fc=300, sub=.45, wob=.4),
    dial=Ch('tick', 'modal', -31.5, pan=-.2, rev=.35, drum=76, mode='bamboo', t60=.14, click=.12, clickf=2000),
    foot=Ch('tick', 'felt', -28, rev=.2, drum=41, t60=.26, drop=1.2),
    kick=Ch('drive', 'felt', -24.5, rev=.2, drum=36, t60=.5, drop=1.4),
    vane=Ch('drive', 'modal', -29, rev=.35, gm=13, mode='pipe', t60=.4, click=.08, soft=.004),
    ash=Ch('drive', 'shaker', -35, rev=.3, drum=70, t60=.14, atk=.05),
    st=Ch('inner', 'bow', -25, rev=.45, gm=48, body='viola', fc=1200, noise=.06, players=4, spread=.6),
    vla=Ch('inner', 'bow', -25.5, pan=-.25, rev=.4, gm=41, body='viola', fc=1300, noise=.07),
    org=Ch('inner', 'organ', -26, rev=.4, gm=19),
    key=Ch('lead', 'softkey', -26.5, rev=.45, gm=8, t60=1.8),
    keyfar=Ch('lead', 'softkey', -30, rev=.7, far=.4, gm=8, t60=1.8),
    tr=Ch('lead', 'brass', -27, pan=.35, rev=.7, far=.25, gm=60, fc=650),
)
# 十二戶：各有自己的音、拍點與位置，窗一亮就一直走到段尾
WIN = [('D5', 0, 8, -.2), ('A4', 1.5, 8, .35), ('F5', 3, 8, -.55), ('E5', 5.5, 8, .6), ('C5', 2.5, 4, -.7), ('G4', 6.5, 8, .15),
       ('A5', .5, 4, .75), ('D4', 4, 8, -.4), ('F4', 7, 8, .45), ('E4', 3.5, 4, -.8), ('B4', 1, 8, .85), ('F#5', 7.5, 8, 0)]


def windows(s, b0, b1, idx, v=.5, ch='key', sub=None):
    for i in idx:
        q, t, per, pn = WIN[i]
        q = (sub or {}).get(q, q)
        k = t
        while k < (b1 - b0) * 4:
            s.n(ch, b0, k, q, 1, v * s.rng.uniform(.8, 1.05), pan=pn)
            k += per


def base(s, bars, v=.5, fur=.5):
    s.bed('air', [(100, .5, 1., 4), (420, .5, .5, 5), (2400, .7, .14, 5)])
    s.pat('dial', bars, 'x.......o...,...', ['A4', 'D5'], v), s.pat('foot', bars, 'X...,...x...,...', 'D3', v)
    if fur:
        s.p('furn', 0, f'D2/{bars * 4 - 2}', 0, fur, atk=2, rel=1.6, vib=None, swell=0)


def A(s):
    """萬戶配電街：1 → 3 → 6 → 9 → 12 扇窗。"""
    base(s, 16)
    for b0, b1, n in ((0, 2, 1), (2, 5, 3), (5, 8, 6), (8, 12, 9), (12, 16, 12)):
        windows(s, b0 if b0 % 2 == 0 else b0, b1, range(n), .5 if n < 9 else .44, sub={'F5': 'F#5', 'F#5': 'D5', 'F4': 'F#4', 'C5': 'B4'} if n == 12 else {'B4': 'C5', 'F#5': 'F5'})
    for b, r in zip(range(0, 16, 2), ('D2', 'D2', 'Bb1', 'C2', 'D2', 'D2', 'G1', 'A1')):
        s.p('bas', b, f'{r}/2.2 r/1.8 {r}/1.6*.7', 0, .6, atk=.03, rel=.15, vib=None), s.p('vc', b, f'{r}/7.4', 0, .45, atk=.8, rel=.8, vib=(8, 4, 1), tr=12)
    s.seq('key', 12, 'D4/1 A4/.5 B4/2', 0, .62)
    s.pat('kick', (8, 16), 'x...............|........o.......', 'D2', .45), s.pat('ash', (6, 16), '....,.......o...', 'D7', .45, pans=(-.5, .5))
    s.pad('st', 8, [(8, 'F3 A3'), (8, 'F3 A3'), (8, 'G3 B3'), (7, 'E3 A3')], .35, .6, atk=1.6, rel=1.2)


R8 = ['D2', 'D2', 'Bb1', 'G1', 'D2', 'B1', 'G1', 'A1']


def low_B(s):
    for i, r in enumerate(R8):
        f = {'D2': 'A2', 'Bb1': 'F2', 'G1': 'D2', 'B1': 'F#2', 'A1': 'E2'}[r]
        s.p('vc', i * 2, f'{r}/3.8 {f}/3.6*.8', 0, .6, atk=.25, rel=.5, vib=(8, 4, 1), port=.12)
        for t, q, d, v in ((0, r, 1.6, 1), (3, r, .6, .55), (4, r, 1.4, .8), (6.5, f, .8, .5)):
            s.p('bas', i * 2, f'{q}/{d}', t, .72 * v, atk=.02, rel=.1, vib=None)


def B(s):
    """停爐議廊：只有弦樂內聲，四條線輪流移動一個音。"""
    base(s, 16, .52, .25)
    V = (('A3/6 Bb3/2 A3/8 | F3/6 G3/2 G3/8', -.55), ('F3/4 E3/4 F3/8 | D3/8 D3/4 Bb2/4', -.15), ('D4/8 C4/4 D4/4 | Bb3/4 C4/4 Bb3/8', .2), ('A4/2 G4/2 E4/4 F4/4 A4/4 | D4/4 F4/4 G4/4 F4/4', .55),
         )
    W = (('A3/8 F#3/8 | G3/8 A3/7.5', -.55), ('F3/4 E3/4 D3/8 | D3/4 Eb3/4 E3/7.5', -.15), ('D4/8 D4/4 B3/4 | Bb3/8 C#4/4 C#4/3.5', .2), ('A4/4 E4/4 F#4/8 | G4/4 F4/4 E4/7.5', .55))
    for (a, p1), (b, p2) in zip(V, W):
        s.p('st', 0, a, 0, .6, pan=p1, atk=.5, rel=.6, port=.1, vib=(12, 4.8, .6)), s.p('st', 8, b, 0, .62, pan=p2, atk=.5, rel=.6, port=.1, vib=(12, 4.8, .6))
    s.p('vla', 3, 'D4/1.5 E4/.5 F4/1.5 E4/1', 0, .56, atk=.12, rel=.4), s.p('vla', 7, 'Bb3/1.5 A3/.5 G3/2', 0, .56, atk=.12, rel=.4), s.p('vla', 11, 'F#4/1.5 E4/.5 D4/2', 0, .58, atk=.12, rel=.4), s.p('vla', 14, 'C#4/2 D4/1 E4/2.5', 0, .56, atk=.12, rel=.4)
    s.pat('kick', 16, 'x...............|........o.......', {i * 2: r for i, r in enumerate(R8)}, .5), s.pat('ash', 16, '....,.......o...', 'D7', .42, pans=(-.5, .5))
    s.pat('vane', 16, '................|..........o.....', ['A4', 'F4', 'D4', 'E4'], .42, .5, pans=(-.5, .5))


def B2(s):
    """冷卻片地下廊：氣柱接管，一片一片。"""
    s.bed('air', [(170, .5, 1., 5), (560, .5, .6, 6)], width=.8)
    s.pat('dial', 16, 'x.......o.......', ['A3', 'D4'], .5), s.pat('foot', 16, 'X.......x.......', 'D3', .55)
    ch = [(8, 'D4 F4 A4'), (8, 'C4 E4 A4'), (8, 'D4 F4 Bb4'), (8, 'D4 G4 Bb4'), (8, 'D4 F4 A4'), (8, 'D4 F#4 B4'), (8, 'D4 G4 Bb4'), (7, 'C#4 E4 A4')]
    s.pad('org', 0, ch, .5, .6, atk=.25, rel=.4, vib=None)
    for i, (_, c) in enumerate(ch):
        n = c.split()
        for t, k in ((0, 0), (1.5, 1), (2.5, 2), (4, 1), (5.5, 0), (6.5, 2)):
            s.n('vane', i * 2, t, n[k], .5, .6 if t % 4 == 0 else .44, pan=(-.6, 0, .6)[k])
    s.pat('kick', 16, 'x...............|................', {i * 2: r for i, r in enumerate(R8)}, .5)
    s.p('tr', 5, 'A3/2 G3/1 F3/4', 0, .5, atk=.25, rel=.8), s.p('tr', 13, 'D4/2 C4/1 Bb3/4', 0, .5, atk=.25, rel=.8)


def C(s):
    """值班中庭：那顆黑球第一次開口。"""
    base(s, 16, .6, .4)
    for b in (0, 4, 8, 12):                 # D–E♭–D，帶出二三次泛音，小喇叭也認得出
        s.p('orb', b, 'D2/6 ~Eb2/4 ~D2/5', 0, .85, atk=.35, rel=.8, vib=None, swell=.2), s.p('orb', b, 'D1/6 ~Eb1/4 ~D1/5', 0, .6, atk=.35, rel=.8, vib=None, swell=.2)
    R = {0: 'D2', 4: 'Bb1', 6: 'G1', 8: 'D2', 10: 'B1', 12: 'G1', 14: 'A1'}
    s.pat('kick', 16, 'X.....x...x.....|X.....o.x.....o.', R, .84), s.pat('ash', 16, 'o.,.x.,.o.,.x.,.', 'C7', .58, pans=(-.55, .55))
    s.pat('vane', 16, '..x...o...x..o..|..o..x....x...o.', ['A4', 'D4', 'F4', 'E4', 'A3'], .6, .4, pans=(-.6, .6, -.25, .25, 0))
    for b in range(0, 16, 2):
        r = R[max(x for x in R if x <= b)]
        for t, d, v in ((1.5, .4, .6), (2.5, .4, .55), (3, .8, .75), (5.5, .4, .6), (6.5, .4, .55), (7, .8, .7)):
            s.p('bas', b, f'{r}/{d}', t, .8 * v, atk=.01, rel=.07, vib=None)
    ch = [(8, 'F3 A3 D4 E4'), (8, 'F3 A3 C4 E4'), (8, 'F3 Bb3 D4 F4'), (8, 'G3 Bb3 D4 F4'), (8, 'F3 A3 D4 A4'), (8, 'F#3 B3 D4 A4'), (8, 'G3 Bb3 D4 G4'), (7.5, 'G3 A3 C#4 E4')]
    s.pad('st', 0, ch, .62, .75, atk=.4, rel=.5)
    s.pad('org', 8, [(8, 'D4 F4 A4'), (8, 'D4 F#4 B4'), (8, 'D4 G4 Bb4'), (7.5, 'C#4 E4 A4')], .42, .5, atk=.3, rel=.4, vib=None)
    windows(s, 0, 8, (0, 1, 2, 3), .5, 'keyfar'), windows(s, 8, 16, (0, 1, 2, 3, 6), .5, 'keyfar', {'F5': 'F#5'})
    s.p('tr', 3, 'A3/1.5 Bb3/.5 A3/1 F3/2.5', 0, .62, atk=.1, rel=.5), s.p('tr', 7, 'D4/1.5 C4/.5 Bb3/1 G3/1', 0, .62, atk=.1, rel=.5)
    s.p('tr', 11, 'F#4/1.5 E4/.5 D4/1 B3/1', 0, .64, atk=.1, rel=.5), s.p('tr', 15, 'E4/1.5 D4/.5 C#4/2', 0, .64, atk=.1, rel=.5)


def D(s):
    """回頭看：燈一盞盞熄，留下五盞，各亮一次。"""
    s.bed('air', [(100, .5, 1., 2), (420, .5, .5, 3)])
    s.p('furn', 0, 'D2/28', 0, .35, atk=1.5, rel=1.8, vib=None, swell=0)
    s.pat('foot', 8, 'x...............', 'D3', .45), s.pat('dial', 8, 'x...............|........o.......', 'A4', .42)
    windows(s, 0, 2, (0, 1, 2, 4, 5, 6, 8), .42, 'keyfar')
    s.seq('key', 2, 'D4/1 A4/.5 B4/2.5', 0, .55)
    for b, t, q, pn in ((4, 0, 'D5', -.2), (4, 2.5, 'A4', .35), (5, 1, 'F#5', -.5), (6, 0, 'E5', .55), (7, 0, 'D4', 0)):
        s.n('key', b, t, q, 3, .5, pan=pn)
    s.p('vc', 0, 'D2/7 r/1 Bb1/6 r/2 G1/6 r/2 A1/4', 0, .42, atk=1, rel=1.4, vib=None), s.p('bas', 0, 'D2/3', 0, .45, atk=.05, rel=.6, vib=None)
    s.pad('st', 4, [(12, 'G3 D4')], .28, .5, atk=2, rel=2)
