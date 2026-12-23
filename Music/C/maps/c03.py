"""C03 蝕刻官／轉播塔・消磁檔案廳  124 BPM  F♯ 小調
噪聲過窄帶濾波成和聲。兩層庫房是同一條聲部一前一後（後者晚兩拍、在另一側、低五度）。
C 段用四個內聲；清除精英後的 D 段少一個，留下那個位置不補。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C03', 'C03_Etcher', '蝕刻官', '轉播塔・消磁檔案廳', '劈開屋頂的雙叉天線'
BPM, KEY, LUFS = 124, 'F♯ 小調', -19.5
AREAS = dict(A='拉線坡', B='雙層帶庫', B2='天線維修臺', C='消磁線', D='塔心前')
MOT = 'r/.5 C#5/.5 D5/.5 C#5/.5 A4/1.5'
LEAK = 'B03 中提琴笑句 C♯–D–C♯–A（C 段第 8 小節一次、第 16 小節截成前三音），改由電鋼琴說'
THEME = '未使用共用記憶點'
NOTES = '窄帶噪聲和聲；雙層帶庫前後模仿；維修臺加稀疏電鋼琴；D 段比 C 段少一個內聲（A3–B3 那條），像磁帶被抹去。'
SPACE = dict(rt=2.6, bright=.5, pre=22, early=((19, .2), (37, .16), (74, .13)), seed=303)
SPACE_B2 = dict(rt=1.1, bright=.75, pre=34, early=((41, .10), (90, .07)))
CH = dict(
    air=Ch('field', 'bow', -39, rev=.2, gm=None),
    hissch=Ch('field', 'nband', -30, rev=.5, gm=94, bw=22, width=.8),
    guy=Ch('field', 'flag', -33, rev=.7, far=.3, gm=92, players=2, spread=.8, air=.12),
    bas=Ch('low', 'bass', -22, rev=.03, gm=38, fc=620, sub=.55, grit=.15, eq=(('lp', 1800, 1),)),
    reel=Ch('tick', 'stylus', -32, pan=.25, rev=.15, drum=75, t60=.045),
    hub=Ch('tick', 'felt', -28, rev=.12, drum=41, t60=.2, drop=1.3),
    kick=Ch('drive', 'felt', -23.5, rev=.1, drum=36, t60=.32, drop=1.7),
    tape=Ch('drive', 'nband', -28.5, rev=.2, gm=None, bw=60, width=.6, hiss=.15),
    wire=Ch('drive', 'pluck', -28, rev=.4, gm=25, t60=.9, bright=.75, inh=8e-4, damp=.45),
    choir=Ch('inner', 'nband', -25.5, rev=.35, gm=91, bw=9, width=.5),
    epx=Ch('inner', 'ep', -25.5, pan=-.28, rev=.45, gm=4, t60=3.4, wow=9),
    up=Ch('lead', 'reed', -27, pan=-.5, rev=.35, gm=20, fc=1100),
    dn=Ch('lead', 'reed', -28.5, pan=.5, rev=.6, far=.2, gm=20, fc=900),
    leak=Ch('lead', 'ep', -26, pan=.25, rev=.5, gm=4, t60=2.4, wow=14),
)
R4 = {0: 'F#1', 4: 'D2', 8: 'B1', 12: 'C#2'}


def base(s, bars, v=.5):
    s.bed('air', [(300, .5, .7, 4), (1800, .6, .4, 6), (6000, .5, .25, 5)], width=1)
    s.pat('reel', bars, 'x.,.o.,.x.,.o.,,', ['F#5', 'C#5', 'E5', 'C#5'], v, pans=(0, .3, -.3))
    s.pat('hub', bars, 'X.......x.......', 'F#2', v + .1)


def A(s):
    """拉線坡：遠處整座天線，拉線的泛音一根根響。"""
    base(s, 16)
    s.pad('hissch', 0, [(32, 'F#3 C#4 E4'), (16, 'F#3 A3 E4'), (8, 'E3 B3 D4'), (8, 'E3 B3 C#4')], .5, .7, atk=2.5, rel=2)
    s.p('guy', 0, 'C#6/12 r/4 E6/12 r/4 A5/12 r/4 B5/12 r/4', 0, .45, atk=2, rel=2, vib=(5, 4, 1))
    for b in range(0, 16, 2):
        r = ['F#1', 'F#1', 'F#1', 'F#1', 'D2', 'D2', 'B1', 'C#2'][b // 2]
        s.p('bas', b, f'{r}/1.5 r/3 {r}/.5*.6 r/1 {r}/1*.7', 0, .7, atk=.012, rel=.08, vib=None)
    s.pat('kick', (8, 16), 'x.........o.....', 'F#1', .55)
    s.pat('wire', 16, 'x...............|......o.........|..........x.....|................', ['F#4', 'C#5', 'E5', 'A4', 'B4'], .6, 1.5, pans=(-.6, .6, -.3, .3))
    s.p('up', 3, 'C#4/1 E4/1 F#4/1.5', 0, .5, atk=.1, rel=.3), s.p('dn', 7, 'F#3/1 A3/1 B3/1.5', 0, .5, atk=.1, rel=.3)
    s.p('up', 11, 'A4/1 F#4/1 E4/1.5', 0, .52, atk=.1, rel=.3), s.p('dn', 15, 'B3/1 A3/1 G#3/1.5', 0, .5, atk=.1, rel=.3)
    s.pad('choir', 8, [(16, 'A3 C#4'), (8, 'B3 D4'), (8, 'G#3 C#4')], .4, .5, atk=1.2, rel=1.2)


def low_B(s):
    for b in range(16):
        r = R4[b // 4 * 4]
        up = {'F#1': 'C#2', 'D2': 'A1', 'B1': 'F#1', 'C#2': 'G#1'}[r]
        for t, n, d, v in (((0, r, .45, 1), (.75, r, .2, .5), (1.5, r, .45, .75), (2.5, r, .2, .55), (3, up, .45, .7)) if b % 2 == 0 else ((0, r, .45, .95), (1.5, r, .45, .7), (2, r, .2, .5), (3, r, .45, .65), (3.5, up, .3, .55))):
            s.p('bas', b, f'{n}/{d}', t, .82 * v, atk=.007, rel=.04, vib=None)


SUBJ = ['F#4/1 A4/.5 C#5/1.5 B4/1 A4/.5 G#4/1.5 F#4/2', 'D4/1 F#4/.5 A4/1.5 G#4/1 F#4/.5 E4/1.5 F#4/2',
        'B3/1 D4/.5 F#4/1.5 E4/1 D4/.5 C#4/1.5 D4/2', 'C#4/1 E4/.5 G#4/1.5 F#4/1 E4/.5 C#4/2.5 r/1']


def B(s):
    """雙層帶庫：上層先說，下層晚兩拍跟著說。"""
    base(s, 16, .55)
    s.pat('kick', 16, 'X.......x.....o.|X.....o.x.......', R4, .72)
    ch = [(16, 'F#3 A3 C#4'), (16, 'F#3 A3 D4'), (16, 'F#3 B3 D4'), (8, 'E3 G#3 C#4'), (8, 'E#3 G#3 C#4')]
    s.pad('hissch', 0, ch, .4, .8, atk=1.2, rel=1)
    for b in range(16):                       # 磁帶：窄帶噪聲切成後半拍的短句
        q = ['A3', 'A3', 'B3', 'G#3'][b // 4]
        for t in (.5, 1.5, 2.75, 3.5):
            s.p('tape', b, f'{q}/.22', t, .6 if t != 2.75 else .4, atk=.02, rel=.05, vib=None, pan=.4 if t in (.5, 2.75) else -.4)
    s.pad('choir', 0, [(8, 'F#3 A3'), (8, 'E3 A3'), (8, 'F#3 A3'), (8, 'D3 A3'), (8, 'F#3 B3'), (8, 'D3 B3'), (8, 'E3 G#3'), (8, 'E#3 G#3')], .5, .6, atk=.4, rel=.6)
    for i, m in enumerate(SUBJ):
        s.p('up', i * 4, m, 0, .6, atk=.05, rel=.18, swell=.15)
        s.p('dn', i * 4, m, 2, .52, tr=-12, atk=.05, rel=.18, swell=.15)


def B2(s):
    """天線維修臺：同一條低音上只剩電鋼琴，手邊的小零件敲在拉線上。"""
    s.bed('air', [(500, .6, 1., 5), (1600, .6, .5, 7)], width=1)
    s.pat('reel', 16, 'x.......o.....,.', ['F#5', 'C#5'], .45)
    s.pat('hub', 16, 'X.......x.......', 'F#2', .55)
    s.p('guy', 0, 'C#6/14 r/2 A5/14 r/2 B5/14 r/2 G#5/13 r/3', 0, .5, atk=2, rel=2, vib=(5, 4, 1))
    for b, c in ((0, 'F#3 E4 A4'), (2, 'C#4 G#4'), (4, 'D3 F#4 C#5'), (6, 'A3 E4'), (8, 'B2 A3 D4'), (10, 'F#4 C#5'), (12, 'C#3 E4 B4'), (14, 'E#4 G#4')):
        for i, n in enumerate(c.split()):
            s.n('epx', b, .5 * (b % 4 == 2) + .02 * i, n, 5, .62 - .05 * i, pan=.25 * i)
    for b, m in ((1, 'A4/.5 G#4/.5 E4/2'), (5, 'C#5/.5 A4/.5 F#4/2'), (9, 'D5/.5 C#5/.5 A4/2'), (13, 'B4/.5 G#4/.5 E4/2')):
        s.seq('epx', b, m, 1.5, .5, pan=.35)
    s.pat('wire', 16, '..........o.....|....x...........', ['F#5', 'C#5', 'A4', 'E5'], .5, 1, pans=(.6, -.6))
    s.pat('kick', (8, 16), 'x...............', R4, .5)


def C(s):
    """消磁線：四個內聲同時走，噪聲被切成十六分。"""
    base(s, 16, .62)
    R = {0: 'F#1', 4: 'D2', 6: 'E2', 8: 'B1', 10: 'D2', 12: 'C#2'}
    s.pat('kick', 16, 'X.....x.X.....o.|X.....x.X...o...', R, .85)
    for b in range(16):
        r = R[max(x for x in R if x <= b)]
        for t in (0, .5, .75, 1.5, 2, 2.75, 3, 3.5):
            s.p('bas', b, f'{r}/{.4 if t % 1 == 0 else .2}', t, .85 if t % 2 == 0 else .55, atk=.006, rel=.035, vib=None, tr=12 if t == 2.75 else 0)
    ch = [(8, 'F#3 A3 C#4 E4'), (8, 'F#3 B3 C#4 E4'), (8, 'F#3 A3 D4 E4'), (8, 'E3 A3 C#4 E4'), (8, 'F#3 B3 D4 F#4'), (8, 'F#3 A3 D4 F#4'), (8, 'E3 B3 C#4 G#4'), (8, 'E#3 B3 C#4 G#4')]
    s.pad('choir', 0, ch, .62, .8, atk=.25, rel=.45)
    s.pad('hissch', 0, [(16, 'F#3 C#4'), (16, 'F#3 A3'), (24, 'F#3 B3'), (8, 'C#3 B3')], .35, .9, atk=1, rel=1)
    for b in range(16):
        tops = ch[b // 2][1].split()
        for i, t in enumerate((0, .75, 1.25, 1.5, 2.25, 2.75, 3.25, 3.5)):
            s.p('tape', b, f'{tops[i % 4]}/.14', t, .7 if i % 3 == 0 else .48, atk=.012, rel=.03, vib=None, pan=(-.55, .55, -.2, .2)[i % 4])
    s.arp('wire', 0, [c for _, c in ch], '....d.......b...|..c.......d.....', .6, .7, per=2, pans=(.6, -.6))
    s.p('up', 2, 'C#5/.5 B4/.5 A4/.5 F#4/1.5', 0, .55, atk=.04), s.p('dn', 2, 'C#5/.5 B4/.5 A4/.5 F#4/1.5', 2, .5, tr=-12, atk=.04)
    s.p('up', 10, 'D5/.5 C#5/.5 B4/.5 A4/1.5', 0, .55, atk=.04), s.p('dn', 10, 'D5/.5 C#5/.5 B4/.5 A4/1.5', 2, .5, tr=-12, atk=.04)
    s.seq('leak', 7, MOT, vel=.72), s.seq('leak', 15, 'r/.5 C#5/.5 D5/.5 C#5/1.5', vel=.7)


def D(s):
    """少了第二聲：C 段的 F♯–A–C♯–E 只剩 F♯–C♯–E。"""
    s.bed('air', [(300, .5, .7, 2), (1800, .6, .3, 3)], width=1)
    s.pat('reel', 8, 'x.......o.......|x.....,.........', ['F#5', 'C#5'], .42)
    s.pat('hub', 8, 'x...............', 'F#2', .5)
    for i, v in enumerate(('F#3/12 r/4 F#3/10', 'C#4/12 r/4 B3/10', 'E4/12 r/4 E4/10')):
        s.p('choir', 0, v, 0, .5, pan=(-.7, .2, .7)[i], atk=1.2, rel=1.6, swell=0)
    s.p('bas', 0, 'F#1/3', 0, .55, atk=.05, rel=.6, vib=None), s.p('bas', 4, 'B1/3', 0, .5, atk=.05, rel=.6, vib=None)
    s.p('guy', 1, 'C#6/10', 0, .4, atk=2, rel=2, vib=None)
    s.n('epx', 3, 2, 'E4', 3, .4), s.n('epx', 7, 0, 'C#4', 3, .35)
