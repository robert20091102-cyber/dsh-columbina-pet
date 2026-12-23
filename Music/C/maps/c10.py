"""C10 玄曜／倒懸鑄造井  92 BPM  E♭ 小調
音高尺度＝物件尺度：A 段是螺釘（E♭7 一帶），一路降到車廂（E♭1）。冷卻渠沒有低頻，直到第 9 小節才放進來。
C 段的低鼓每四小節往後挪一個八分，前兩小節還在，後兩小節找不到第一拍；輕拍始終是準的，跟著它走就不會迷路。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C10', 'C10_Xuanyao', '玄曜', '倒懸鑄造井', '高懸在井口的巨大半截鑄環'
BPM, KEY, LUFS = 92, 'E♭ 小調', -19.5
AREAS = dict(A='廢模堆場', B='冷卻渠', B2='爐背高線', C='懸吊車間', D='井口')
LEAK = 'B10 低音單簧管的 E♭–G♭–F 三音（C 段第 8、16 小節），不奏落下去的 B♭'
THEME = '未使用共用記憶點'
NOTES = '小螺釘的高泛音逐步被巨大共振吞沒；冷卻渠上層先濾掉低頻；爐背高線用逆向泛音；車間重拍逐次後移，第一拍消失，輕拍不動。B 與 B2 共用同一條低音，低音本身也延後到第 5 小節才完整。'
SPACE = dict(rt=3.2, bright=.5, pre=26, early=((29, .16), (63, .13), (118, .1)), seed=1010, modes=((155.6, 1.4, .3), (233.1, 1.0, .2)))
CH = dict(
    air=Ch('field', 'bow', -37, rev=.3, gm=None),
    ring=Ch('field', 'pipeharm', -28, rev=.6, gm=89, parts=(1, 2, 3, 4, 5, 7), width=.7),
    bas=Ch('low', 'bass', -22.5, rev=.04, gm=38, fc=360, sub=.66, eq=(('lp', 1200, 1),)),
    mass=Ch('low', 'modal', -26, rev=.4, gm=14, mode='bell', t60=4.5, soft=.03, click=0, bright=.5),
    screw=Ch('tick', 'modal', -32, pan=.25, rev=.35, drum=80, mode='nut', t60=.16, click=.2, clickf=6000),
    anv=Ch('tick', 'felt', -27.5, rev=.2, drum=41, t60=.24, drop=1.25),
    kick=Ch('drive', 'felt', -23.5, rev=.2, drum=36, t60=.5, drop=1.5),
    chain=Ch('drive', 'modal', -29, rev=.35, gm=13, mode='plate', t60=.25, click=.12, soft=.003),
    slag=Ch('drive', 'shaker', -34, rev=.3, drum=70, t60=.13, atk=.05),
    st=Ch('inner', 'bow', -27, rev=.4, gm=48, body='viola', fc=1300, noise=.07, players=4, spread=.65),
    back=Ch('inner', 'rev', -27, rev=.5, gm=14, src='modal', mode='copper'),
    nut=Ch('lead', 'modal', -27, pan=.4, rev=.5, gm=9, mode='nut', t60=.9, click=.08),
    cop=Ch('lead', 'modal', -25, pan=-.35, rev=.5, gm=11, mode='copper', t60=2.6, soft=.01, click=.04),
    bcl=Ch('lead', 'bcl', -26, pan=.3, rev=.5, gm=71, fc=600),
)


def base(s, bars, v=.5):
    s.bed('air', [(100, .5, 1., 4), (380, .5, .5, 5), (2600, .7, .14, 6)], width=1)
    s.pat('screw', bars, 'x...o...x...o.,.', ['Eb6', 'Bb5', 'Gb6', 'Bb5'], v, pans=(0, .35, -.35))
    s.pat('anv', bars, 'X...,...x...,...', 'Eb3', v)


def A(s):
    """廢模堆場：螺釘、螺帽、法蘭——音高每四小節降一層。"""
    base(s, 16)
    for i, (o, v) in enumerate((('Eb6 Bb6 Gb6 F6', .55), ('Bb5 Gb5 Eb5 Db5', .58), ('Eb5 Bb4 Ab4 Gb4', .6), ('Gb4 Eb4 Db4 Bb3', .62))):
        n = o.split()
        for t, k in ((0, 0), (1.5, 1), (2.5, 2), (6, 3), (8.5, 1), (10, 0), (13, 2)):
            s.n('nut', i * 4, t, n[k], 1, v, t60=.7 + .5 * i, pan=(-.7, 0, -.35, .1)[k])
        s.n('mass', i * 4 + 2, 0, ('Eb3', 'Bb2', 'Gb2', 'Eb2')[i], 6, .4 + .1 * i)
    for b, r in zip(range(0, 16, 2), ('Eb2', 'Eb2', 'Eb2', 'Db2', 'Cb2', 'Cb2', 'Ab1', 'Bb1')):
        s.p('bas', b, f'{r}/1.6 r/2.4 {r}/1.2*.75', 0, .62, atk=.02, rel=.12, vib=None)
    s.pat('kick', (8, 16), 'x...............|........o.......', 'Eb2', .5), s.pat('slag', (4, 16), '......,...o.....', 'C7', .45, pans=(-.5, .5))
    s.p('bcl', 6, 'Bb3/1.5 Ab3/.5 Gb3/2.5', 1, .52, atk=.12, rel=.5), s.p('bcl', 14, 'Gb3/1.5 F3/.5 Eb3/2.5', 1, .52, atk=.12, rel=.5)
    s.pad('st', 8, [(8, 'Eb3 Gb3'), (8, 'Eb3 Ab3'), (8, 'Eb3 Cb4'), (7, 'Eb3 Gb3')], .3, .5, atk=1.5, rel=1)


ROOT = ['Eb2', 'Eb2', 'Cb2', 'Cb2', 'Ab1', 'Ab1', 'Bb1', 'Bb1']


def low_B(s):
    for i, r in enumerate(ROOT):
        f = {'Eb2': 'Bb2', 'Cb2': 'Gb2', 'Ab1': 'Eb2', 'Bb1': 'F2'}[r]
        k = i * 2
        full = i >= 2
        for t, q, d, v in ((0, r, 1.2, 1), (3, f, .6, .55), (4, r, 1.2, .85), (6.5, f, .5, .55), (7, r, .6, .65)):
            if full or t in (0, 4):
                s.p('bas', k, f'{q}/{d}', t, (.8 if full else .5) * v, atk=.014, rel=.09, vib=None)
        if full:
            s.n('mass', k, 0, r, 7, .6)


CHB = [(8, 'Eb4 Gb4 Bb4'), (8, 'Eb4 Gb4 Db5'), (8, 'Eb4 Gb4 Cb5'), (8, 'Eb4 Ab4 Cb5'), (8, 'Eb3 Ab3 Cb4'), (8, 'F3 Ab3 Eb4'), (8, 'F3 Bb3 Db4'), (7.5, 'F3 Bb3 D4')]


def B(s):
    """冷卻渠：前八小節只有中高頻，第 9 小節低頻從牆後進來。"""
    base(s, 16, .55)
    s.p('ring', 8, 'Eb2/31', 0, .6, atk=2.5, rel=1.4, vib=None, swell=0)
    s.pat('slag', 16, '..o...,...x...,.', 'D7', .55, pans=(-.6, .6))
    s.pat('chain', 16, 'x.....o...o.....|..o.....x.....o.', ['Bb4', 'Eb5', 'Gb4', 'Db5'], .55, .4, pans=(-.55, .4, .6, -.3))
    s.pat('kick', (8, 16), 'X.........x.....|x.....o...x.....', {8: 'Ab1', 12: 'Bb1'}, .78)
    s.pad('st', 0, CHB, .5, .7, atk=.6, rel=.7)
    s.seq('cop', 0, 'Bb4/1.5 Ab4/.5 Gb4/2 Eb4/1 Gb4/2', vel=.6), s.seq('cop', 4, 'Eb5/1.5 Db5/.5 Cb5/2 Bb4/1 Ab4/2', vel=.6)
    s.seq('cop', 8, 'Eb4/1.5 Cb4/.5 Ab3/2 Bb3/1 Cb4/2', vel=.66), s.seq('cop', 12, 'Db4/1.5 Bb3/.5 F3/2 Ab3/1 Bb3/2', vel=.66)
    s.p('bcl', 6, 'Cb4/1 Bb3/.5 Ab3/2.5', 1, .54, atk=.1, rel=.4), s.p('bcl', 14, 'Ab3/1 Gb3/.5 F3/2.5', 1, .54, atk=.1, rel=.4)


def B2(s):
    """爐背高線：每個泛音都從尾巴長回來，落在拍點上就停。"""
    s.bed('air', [(160, .5, 1., 4), (900, .5, .4, 6), (3600, .6, .2, 5)], width=1)
    s.pat('screw', 16, 'x.......o.......', ['Eb6', 'Bb5'], .5), s.pat('anv', 16, 'X...,...x...,...', 'Eb3', .52)
    seq = ['Eb4 Bb4 Gb5', 'Eb4 Bb4 F5', 'Eb4 Gb4 Eb5', 'Db4 Gb4 Cb5', 'Ab3 Eb4 Cb5', 'Ab3 F4 Eb5', 'Bb3 F4 Db5', 'Bb3 F4 D5']
    for i, c in enumerate(seq):
        n = c.split()
        for t, q, ln, v, pn in ((0, 0, 1.8, .7, -.3), (3, 1, 1.4, .55, .5), (4, 2, 2.2, .62, .1), (6.5, 1, 1.2, .5, -.6)):
            s.n('back', i * 2, t - ln, n[q], ln, v, pan=pn)
    s.pat('kick', (4, 16), 'x...............|..........o.....', {4: 'Cb2', 8: 'Ab1', 12: 'Bb1'}, .5)
    s.pad('st', 0, [(16, 'Gb4 Bb4'), (16, 'Gb4 Cb5'), (16, 'Eb4 Cb5'), (15.5, 'F4 Bb4')], .32, .8, atk=1.8, rel=1.4)
    for b, q in ((3, 'Bb5'), (7, 'Ab5'), (11, 'Gb5'), (15, 'F5')):
        s.n('nut', b, 0, q, 1, .5), s.n('nut', b, 2.5, q, 1, .32)


def C(s):
    """懸吊車間：重拍每四小節往後挪一個八分。"""
    base(s, 16, .62)
    s.p('ring', 0, 'Eb2/60', 0, .6, atk=2, rel=1.4, vib=None, swell=0)
    Rr = ['Eb2', 'Eb2', 'Cb2', 'Ab1', 'Eb2', 'Gb1', 'Ab1', 'Bb1']
    for i, r in enumerate(Rr):
        sh = (0, .5, 1., 1.5)[i // 2]
        for t, v in ((0, 1), (1.5, .55), (3, .75), (4, .95), (6, .6), (7, .7)):
            s.n('kick', i * 2, t + sh, r, .3, .86 * v)
        for t, d, v in ((0, 1.2, 1), (1.5, .4, .6), (3, .7, .75), (4, 1.2, .95), (6, .6, .6), (7, .6, .7)):
            s.p('bas', i * 2, f'{r}/{d}', t + sh, .86 * v, atk=.01, rel=.07, vib=None)
        s.n('mass', i * 2, sh, r, 7, .75)
        for t in range(8):                          # 吊鏈：七個十六分一圈，跟誰都不對齊
            s.n('chain', i * 2, (t * 1.75 / 2 + sh) % 8, ('Eb4', 'Bb4', 'Gb4', 'Db5', 'Ab4')[(t + i) % 5], .4, .62 if t % 3 == 0 else .45, pan=(-.6, .6, 0)[t % 3])
    s.pat('slag', 16, 'o...x...o...x.,.', 'C7', .6, pans=(-.55, .55))
    ch = [(8, 'Eb3 Gb3 Bb3 F4'), (8, 'Eb3 Gb3 Cb4 F4'), (8, 'Eb3 Gb3 Cb4 Bb4'), (8, 'Eb3 Ab3 Cb4 Eb4'), (8, 'Eb3 Gb3 Bb3 Ab4'), (8, 'Db3 Gb3 Bb3 F4'), (8, 'Eb3 Ab3 Cb4 F4'), (7.5, 'D3 Ab3 Bb3 F4')]
    s.pad('st', 0, ch, .62, .8, atk=.35, rel=.5)
    s.seq('cop', 2, 'Bb3/1.5 Cb4/.5 Gb3/2', 2, .66), s.seq('cop', 10, 'Gb3/1.5 Ab3/.5 Db3/2', 2, .66)
    s.p('bcl', 4, 'Gb4/1.5 F4/.5 Eb4/1.5 Db4/2', 1, .6, atk=.08, rel=.35), s.p('bcl', 12, 'Cb4/1.5 Bb3/.5 Ab3/1.5 F3/2', 1, .6, atk=.08, rel=.35)
    s.p('bcl', 7, 'Eb4/1 Gb4/1 ~F4/1.8', 0, .74, atk=.06, rel=.4), s.p('bcl', 15, 'Eb4/1 Gb4/1 ~F4/1.8', 0, .74, atk=.06, rel=.4)


def D(s):
    """最大的那一件掛在井口：只有一次共振，等它自己停。"""
    s.bed('air', [(100, .5, 1., 2), (380, .5, .5, 3)], width=1)
    s.p('ring', 0, 'Eb2/29', 0, .5, atk=2, rel=1.8, vib=None, swell=0)
    s.n('mass', 0, 0, 'Eb2', 12, .8), s.n('mass', 4, 0, 'Bb1', 12, .55)
    s.pat('screw', 8, 'x...............|x.......,.......', ['Eb6', 'Bb5'], .45), s.pat('anv', 8, 'x...............', 'Eb3', .45)
    s.n('back', 2, 1, 'Bb4', 3, .55, pan=.4), s.n('back', 6, 1, 'Gb4', 3, .5, pan=-.4)
    s.pad('st', 2, [(16, 'Eb3 Bb3')], .28, .5, atk=2.5, rel=2)
