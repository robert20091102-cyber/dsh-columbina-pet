"""C08 Raven／第五簽字人・風切驗車場  132 BPM  D 多利亞
追道上只有一條被拉長的風聲。匝橋：左邊三個附點、右邊四個四分，兩小節一合。
那個六度（D–B）整張圖都不在旋律裡出現：前景旋律沒有任何六度跳進，B♮ 只在內聲當經過音。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C08', 'C08_Raven', 'Raven', '第五簽字人・風切驗車場', '橫跨多條車道的白色驗車尺架'
BPM, KEY, LUFS = 132, 'D 多利亞', -19.5
AREAS = dict(A='空車追道', B='交疊匝橋', B2='檢車地槽', C='空載磅房', D='驗車場前')
LEAK = '只露 B08 左臂的重音排列 3+3+4+3+3（C 段第 8、16 小節，記錄筆敲在單一音高上），不露六度'
THEME = '未使用共用記憶點'
NOTES = '一條風聲貫穿追道；匝橋三對四交叉、每兩小節會合；地槽金屬聲極近；磅房只剩記錄筆短節奏。全圖前景旋律避開六度跳進。'
SPACE = dict(rt=1.6, bright=.6, pre=34, early=((47, .12), (93, .09)), seed=808)
SPACE_B2 = dict(rt=.55, bright=.6, pre=3, early=((4, .34), (7, .27), (11, .2), (17, .14)))
CH = dict(
    road=Ch('field', 'bow', -36, rev=.2, gm=None),
    gale=Ch('field', 'aircol', -28, rev=.4, gm=77, fc=700, breath=.5, od=.4, width=.7, gust=.35),
    bas=Ch('low', 'bass', -22, rev=.03, gm=38, fc=640, sub=.52, grit=.12, eq=(('lp', 1900, 1),)),
    lane=Ch('tick', 'modal', -31.5, pan=.25, rev=.15, drum=76, mode='nut', t60=.09, click=.25, clickf=3600),
    tire=Ch('tick', 'felt', -28, rev=.1, drum=41, t60=.18, drop=1.25),
    kick=Ch('drive', 'felt', -23.5, rev=.1, drum=36, t60=.3, drop=1.7),
    rL=Ch('drive', 'modal', -27, pan=-.55, rev=.25, gm=13, mode='pipe', t60=.32, click=.12, clickf=2600),
    rR=Ch('drive', 'modal', -27, pan=.55, rev=.25, gm=13, mode='pipe', t60=.32, click=.12, clickf=2600),
    close=Ch('drive', 'modal', -25, rev=.1, gm=14, mode='plate', t60=.35, click=.15, clickf=2400, soft=.002, eq=(('pk', 900, 3, .8),)),
    pen=Ch('drive', 'stylus', -27.5, rev=.12, drum=75, t60=.055),
    st=Ch('inner', 'bow', -26.5, rev=.35, gm=48, body='viola', fc=1500, noise=.07, players=4, spread=.7),
    epx=Ch('inner', 'ep', -28, pan=-.3, rev=.35, gm=4, t60=1.8),
    wire=Ch('lead', 'glass', -28, pan=.45, rev=.5, gm=92, width=.2),
    horn=Ch('lead', 'brass', -26.5, pan=-.42, rev=.55, far=.2, gm=60, fc=800, mute=.35),
    pen2=Ch('lead', 'stylus', -28, pan=.3, rev=.3, drum=75, t60=.07),
)
R4 = {0: 'D2', 4: 'C2', 8: 'F1', 10: 'G1', 12: 'A1'}


def root(b, R=R4):
    return R[max(x for x in R if x <= b)]


def base(s, bars, v=.5, gale=.5):
    s.bed('road', [(120, .6, 1., 6), (700, .6, .4, 8), (3000, .6, .14, 7)], width=1)
    s.pat('lane', bars, 'x.o.x.o.x.o.x.o,', ['A5', 'D5', 'E5', 'D5'], v, pans=(0, .3, -.3))
    s.pat('tire', bars, 'X...o...x...o...', 'D2', v)
    if gale:
        s.p('gale', 0, 'A3/20 ~G3/12 ~D3/12 ~A3/19', 0, gale, atk=2, rel=1.5, vib=None, swell=0)


def A(s):
    """空車追道：一條風聲拉到底，低音只有落點。"""
    base(s, 16, .5, .7)
    for b in range(0, 16, 2):
        r = ['D2', 'D2', 'D2', 'C2', 'D2', 'D2', 'F1', 'G1'][b // 2]
        s.p('bas', b, f'{r}/1.2 r/.3 {r}/.3*.6 r/1.2 {r}/.6*.7 r/1.9 {r}/.3*.6 r/.2 {r}/1*.7', 0, .7, atk=.01, rel=.06, vib=None)
    s.pat('kick', (4, 16), 'x.........o.....', 'D2', .55), s.pat('kick', (8, 16), '......o.........', 'D2', .45)
    s.p('horn', 2, 'D4/3 ~E4/1 ~F4/3', 0, .5, atk=.4, rel=.8), s.p('horn', 6, 'E4/3 ~D4/1 ~C4/3', 0, .5, atk=.4, rel=.8)
    s.p('horn', 10, 'F4/3 ~G4/1 ~A4/3', 0, .52, atk=.4, rel=.8), s.p('horn', 14, 'G4/3 ~F4/1 ~E4/3', 0, .5, atk=.4, rel=.8)
    s.pad('st', 8, [(8, 'D3 A3'), (8, 'E3 A3'), (8, 'C3 A3'), (7.5, 'D3 G3')], .35, .6, atk=1.2, rel=1)
    s.pat('rL', (8, 16), 'o...............|..........,.....', 'D4', .5), s.pat('rR', (8, 16), '......,.........|o...............', 'A4', .5)


def low_B(s):
    for b in range(16):
        r = root(b)
        up = {'D2': 'A2', 'C2': 'G2', 'F1': 'C2', 'G1': 'D2', 'A1': 'E2'}[r]
        for t, q, d, v in (((0, r, .6, 1), (.75, r, .2, .5), (1.5, r, .4, .7), (2.25, r, .2, .5), (3, up, .4, .7)) if b % 2 == 0 else ((0, r, .6, .9), (1.5, up, .4, .6), (2.5, r, .4, .7), (3.25, r, .2, .45), (3.5, up, .3, .6))):
            s.p('bas', b, f'{q}/{d}', t, .82 * v, atk=.007, rel=.04, vib=None)


CHB = [(16, 'F3 A3 E4'), (16, 'E3 G3 D4'), (8, 'F3 A3 C4'), (8, 'G3 B3 D4'), (15.5, 'E3 A3 D4')]


def B(s):
    """交疊匝橋：左匝道每三個十六分乘二一次，右匝道每四個，兩小節末會合。"""
    base(s, 16, .55, .35)
    top = {0: ('D4', 'A4'), 4: ('C4', 'G4'), 8: ('F4', 'C5'), 10: ('G4', 'D5'), 12: ('A4', 'E5')}
    for b in range(0, 16, 2):
        a, c = root(b, top)
        for i in range(11):                     # 八拍內 3/4 拍一次，最後留兩個十六分等對方
            if i * .75 < 7.5:
                s.n('rL', b, i * .75, a if i % 3 else c, .3, .72 if i % 4 == 0 else .5)
        for i in range(8):
            s.n('rR', b, i * 1., c if i % 2 else a, .3, .7 if i % 4 == 0 else .48)
        s.n('rL', b, 7.5, c, .3, .75), s.n('rR', b, 7.5, a, .3, .75)
    s.pat('kick', 16, 'X.....o.x.......|X.....o...x...o.', R4, .75)
    s.pad('st', 0, CHB, .34, .6, atk=.4, rel=.5)
    s.p('horn', 2, 'A4/1.5 B4/.5 G4/2 E4/3', 0, .56, atk=.08, rel=.4), s.p('horn', 6, 'G4/1.5 F4/.5 E4/2 D4/3', 0, .56, atk=.08, rel=.4)
    s.p('wire', 10, 'D5/1.5 E5/.5 F5/2 ~D5/3', 0, .5, atk=.15, rel=.6), s.p('horn', 14, 'E4/1.5 F4/.5 G4/2 A4/3', 0, .56, atk=.08, rel=.4)
    s.arp('epx', 0, ['D4 F4 A4', 'D4 E4 A4', 'C4 E4 G4', 'C4 D4 G4', 'C4 F4 A4', 'D4 G4 B4', 'C4 E4 A4', 'D4 E4 A4'], '....a..b......c.|..b.......a.....', .5, .6, per=2)


def B2(s):
    """檢車地槽：頭頂是車底，金屬就在耳邊。"""
    s.bed('road', [(90, .4, 1., 5), (260, .4, .6, 6)], width=.5)
    s.pat('lane', 16, 'x...o...x...o...', ['D5', 'A4'], .5), s.pat('tire', 16, 'X...,...x...,...', 'D2', .6)
    s.pat('close', 16, 'x......o....,...|..o.......x.....|x...,......o....|......x.....o...', ['D3', 'A3', 'E3', 'G3', 'D3', 'C4'], .62, .3, pans=(-.35, .3, -.1, .45))
    s.pat('kick', 16, 'x...........o...', R4, .6)
    s.pad('st', 0, [(16, 'D3 A3'), (16, 'E3 G3'), (16, 'F3 A3'), (15.5, 'E3 A3')], .3, .35, atk=1, rel=.8)
    s.p('horn', 3, 'D3/1.5 E3/.5 F3/1.5', 0, .5, atk=.1, rel=.2), s.p('horn', 7, 'C3/1.5 D3/.5 E3/1.5', 0, .5, atk=.1, rel=.2)
    s.p('horn', 11, 'F3/1.5 E3/.5 D3/1.5', 0, .5, atk=.1, rel=.2), s.p('horn', 15, 'E3/1.5 G3/.5 A3/1.5', 0, .5, atk=.1, rel=.2)


def C(s):
    """空載磅房：旋律全部收起來，記錄筆在走。"""
    base(s, 16, .6, .3)
    s.pat('pen', 16, 'X.ox.oX.x.oxo.x.|X.ox.oX..xo.x.xo', ['D5', 'A4', 'D5', 'E5', 'A4'], .75, .06, pans=(-.4, .4, -.15, .15))
    R = {0: 'D2', 6: 'C2', 8: 'D2', 10: 'F1', 12: 'G1', 14: 'A1'}
    s.pat('kick', 16, 'X..x....X.x...o.|X..x..x.X...x...', R, .88)
    for b in range(16):
        r = root(b, R)
        for t in ((0, .75, 1.5, 2, 2.5, 3.5) if b % 2 == 0 else (0, .75, 1.5, 2, 2.75, 3, 3.5)):
            s.p('bas', b, f'{r}/{.4 if t % 2 == 0 else .2}', t, .88 if t % 2 == 0 else .56, atk=.006, rel=.035, vib=None, tr=12 if t == 2.75 else 0)
    ch = ['F3 A3 E4', 'F3 A3 D4', 'E3 A3 D4', 'E3 G3 D4', 'F3 A3 E4', 'F3 A3 C4', 'G3 B3 D4', 'E3 A3 D4']
    for i, c in enumerate(ch):
        for j, n in enumerate(c.split()):       # 弦樂短句只壓在磅秤的落點上
            for b, t, d, v in ((0, 0, 1.3, .66), (0, 2.5, .4, .5), (1, 0, .8, .58), (1, 1.5, .4, .48), (1, 3, .7, .55)):
                s.p('st', i * 2 + b, f'{n}/{d}', t, v, atk=.03, rel=.12, vib=None, pan=.7 * (j - 1))
    s.pat('rL', 16, '......o.........|...........o....', ['D4', 'A4'], .5), s.pat('rR', 16, '..............o.|....o...........', ['A4', 'E4'], .5)
    for b in (7, 15):
        for t in (0, .75, 1.5, 2.5, 3.25):      # 3+3+4+3+3 個十六分
            s.n('pen2', b, t, 'D5', .5, .75 if t in (0, 2.5) else .62, t60=.1)
    s.p('wire', 4, 'A5/14', 0, .35, atk=2.5, rel=2, vib=(8, 4, 1)), s.p('wire', 12, 'E5/14', 0, .35, atk=2.5, rel=2, vib=(8, 4, 1))


def D(s):
    s.bed('road', [(120, .6, 1., 3), (700, .6, .5, 4), (3000, .6, .18, 4)], width=1)
    s.p('gale', 0, 'A3/14 ~E3/14', 0, .6, atk=1.5, rel=2, vib=None, swell=0)
    s.pat('tire', 8, 'X...............', 'D2', .5), s.pat('lane', 8, 'x.......o.......|x...............', ['D5', 'A4'], .42)
    s.p('bas', 0, 'D2/3', 0, .5, atk=.03, rel=.5, vib=None), s.p('bas', 4, 'G1/3', 0, .5, atk=.03, rel=.5, vib=None)
    s.n('pen2', 3, 0, 'D5', 1, .6), s.n('pen2', 3, 1.5, 'D5', 1, .45), s.n('pen2', 7, 0, 'D5', 1, .5)
    s.p('horn', 1, 'D4/6', 0, .4, atk=1.5, rel=1.5, vib=None), s.pad('st', 4, [(12, 'D3 A3')], .3, .6, atk=2, rel=1.8)
