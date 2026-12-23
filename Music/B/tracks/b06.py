"""B06 翠衡君／懸江水府  88 BPM  G 羽調式 (G B♭ C D F)
主音色：低笙 (sheng，持 G、D)、阮 (ruan)。第三聲：從水底浮上來的大提琴 (vc)，跨小節長滑弓＝薙刀大弧。
木音 (wood) 是刀柄反轉的答句。兩小節一個重心；二階三連音藏在大拍裡，低音向下、旋律向上。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'B06', 'B06_翠衡君', '翠衡君', '懸江水府'
BPM, KEY, LUFS = 88, 'G 羽調式（G B♭ C D F）', -18.5
COLOURS = ['低笙', '阮（低弦）', '大提琴長滑弓']
SPACE = dict(rt=3.0, bright=.4, pre=26, early=((37, .16), (71, .13), (113, .08)), seed=606, modes=((98, 1.5, 1.2), (147, 1.2, 1.)))
TONE = (('hs', 2000, 9.), ('pk', 300, -1.5, .7), ('pk', 55, -1.5, .8))
CH = dict(
    river=Ch('field', 'bow', -29, rev=.2, gm=None),
    beam=Ch('field', 'drip', -30, pan=.3, rev=.8, gm=None, t60=.3, rise=.2, ring=.5),
    sheng=Ch('field', 'reed', -25, rev=.3, gm=109, body='sheng', fc=1100, width=.4, beat=1.1),
    heart=Ch('pulse', 'drum', -21.5, rev=.3, drum=36, t60=.9, drop=1.35, thud=.18),
    base=Ch('pulse', 'bass', -21.5, rev=.06, gm=38, fc=220, sub=.8, eq=(('lp', 800, 1),)),
    ruan=Ch('pulse', 'pluck', -22, pan=-.2, rev=.25, gm=106, body='ruan', t60=1.7, bright=.5, damp=.5, nail=.12),
    vc=Ch('theme', 'bow', -19.5, pan=.12, rev=.34, gm=42, body='cello', fc=1700, noise=.06),
    lead=Ch('theme', 'reed', -23, pan=-.15, rev=.4, gm=109, body='sheng', fc=1900, width=.25, beat=2.2),
    wood=Ch('threat', 'modal', -22, pan=.3, rev=.22, drum=76, mode='wood', t60=.13, click=.3, clickf=1800),
    under=Ch('threat', 'bow', -22.5, pan=-.1, rev=.3, gm=43, body='bass', fc=800, noise=.08, players=2, spread=.4),
    surge=Ch('threat', 'burst', -26, rev=.4, gm=None, bw=1.1, t60=1.6, atk=.5, curve=2.),
)
A = dict(atk=.18, rel=.4, port=.12, vib=(20, 4.8, .5), swell=.3)
K = ['G2/2 ~D3/4 C3/2*.85 | ~Bb2/3 C3/1*.8 ~G2/4', 'r/1 D3/3 ~G3/4 | F3/1.5 D3/.5*.8 ~C3/2 ~D3/3.5 r/.5',
     'C3/3 ~F3/3 D3/1*.8 C3/1*.8 | ~Bb2/4 ~G2/4', 'Bb3/3 ~G3/2 F3/1*.8 D3/2 | ~F3/3 D3/1*.8 ~C3/2 ~G2/2']
U = ['G3/3 ~Bb3/3 C4/2 | ~D4/5 C4/1*.8 ~D4/2', 'Bb3/2 ~C4/2 ~D4/3 F4/1*.85 | ~G4/6 F4/1*.8 D4/1*.8',
     'D4/3 ~F4/3 G4/2 | ~Bb4/4 G4/1*.85 F4/1*.8 ~G4/2', 'C4/2 ~D4/2 ~F4/2 ~G4/2 | ~C5/4 Bb4/1*.85 G4/1*.8 ~D4/2']
R = dict(G=('G2', 'D3', 'G3', 'Bb3'), C=('C2', 'G2', 'C3', 'F3'), B=('Bb1', 'F2', 'Bb2', 'D3'), D=('D2', 'A2', 'D3', 'G3'), F=('F2', 'C3', 'F3', 'G3'))
R['D'] = ('D2', 'G2', 'D3', 'G3')


def river(s, **k):
    s.bed('river', [(75, .5, 1., 4), (190, .4, .6, 6), (520, .5, .30, 7), (1500, .7, .22, 9), (4800, .8, .20, 5)], depth=.55, **k)


def flip(s, bar, beat, v=.7, n=3):
    """刀柄反轉：很短的木音答句。"""
    for i, (q, d) in enumerate((('G4', 0), ('D5', .25), ('Bb4', .75), ('G4', 1.))[:n]):
        s.n('wood', bar, beat + d, q, .2, v * (1, .75, .85, .6)[i])


def hold(s, k, bars, v=.55, third=None):
    for i, q in enumerate(('G2', 'D3') + ((third,) if third else ())):
        s.p('sheng', k, f'{q}/{bars * 4 - .2}', .05 * i, v * (1, .85, .6)[i], atk=1.1, rel=1.1, vib=None, swell=.35)


def intro(s):
    s.mark(0, '低笙 G、D')
    river(s, pts=((0, .5), (3, 1), (4, 1)))
    hold(s, 0, 4, .6), s.n('beam', 0, 2, 'D5', 1, .6), s.n('beam', 2, 1, 'G4', 1, .5)
    s.p('vc', 1, 'G2/3 ~D3/5 ~C3/1.5 ~D3/2', 0, .55, **{**A, 'atk': 1.}), s.n('heart', 0, 0, 'G1', 1, .6), s.n('heart', 2, 0, 'G1', 1, .75)
    s.seq('ruan', 2, 'G2/1.5 D3/1.5 G3/1 F3/1 D3/1 C3/1 D3/1', vel=.55), flip(s, 3, 2.5, .45), s.p('base', 2, 'G1/5', 0, .5, atk=.1, vib=None)


def p1(s):
    s.arc((0, .92), (12, 1), (17, .9), (27, 1.05), (32, .93))
    river(s)
    for k, t in ((0, None), (8, 'G3'), (16, None), (24, 'G3')):
        hold(s, k, 7.6, .55, t)
    prog = 'GGCG' 'GBCD' 'FCBG' 'GBCD'
    for i, h in enumerate(prog):
        k, q = i * 2, R[h]
        s.n('heart', k, 0, 'G1', 1, .85), s.n('heart', k, .75, 'G1', 1, .4), s.n('heart', k + 1, 2, 'G1', 1, .5)
        s.p('base', k, f'{q[0]}/5 r/1 {q[0]}/1.5', 0, .75, tr=-12 if q[0] in ('G2', 'F2') else 0, atk=.03, rel=.25, vib=None)
        pat = ((0, 0, 1), (1.5, 1, .6), (2.5, 2, .7), (3, 3, .55), (4.5, 2, .6), (5, 1, .5), (6, 3, .65), (6.5, 2, .5), (7.5, 1, .55)) if i % 2 == 0 else ((0, 0, .9), (1, 2, .55), (1.5, 1, .6), (3, 3, .7), (4, 1, .6), (4.5, 2, .5), (5.5, 3, .6), (7, 2, .5), (7.5, 1, .5))
        for t, j, v in pat:
            s.n('ruan', k, t, q[j], 1.5, .78 * v)
    s.mark(0, '大提琴浮上來'), s.mark(16, '笙領'), s.mark(24, '合')
    for k, q in ((0, K[0]), (4, K[1]), (8, K[2]), (12, K[1]), (24, K[3]), (28, K[0])):
        s.p('vc', k, q, 0, .8, **A)
    s.p('lead', 16, 'r/2 D4/2 ~F4/3 G4/1*.8 | ~D4/4 C4/2 ~D4/2', 0, .62, **A), s.p('lead', 20, 'F4/3 ~D4/2 C4/1*.8 Bb3/2 | ~C4/3 D4/1*.8 ~G3/4', 0, .64, **A)
    s.p('vc', 17, 'G2/1 ~G3/3 ~D3/2', 2, .62, **A), s.p('vc', 21, 'F3/2 ~C3/3 ~G2/3', 1, .62, **A)
    s.p('lead', 26, 'D4/2 ~G4/3', 2, .5, **A), s.p('lead', 10, 'F4/2 ~D4/2.5', 3, .45, **A)
    for b, t, n in ((3, 2.5, 3), (5, 3, 4), (11, 1, 3), (14, 2.5, 4), (19, 3, 3), (22, .5, 4), (27, 1.5, 3), (30, 3, 4)):
        flip(s, b, t, .75, n)
    for k, q in ((6, 'D2/7'), (14, 'C2/3 ~D2/4'), (22, 'G1/7'), (29, 'F2/3 ~D2/6')):
        s.p('under', k, q, 0, .6, atk=1.2, rel=.9, vib=None, trem=7)
    for k, t in ((9, 2), (18, 0), (25, 3)):
        s.n('surge', k, t, 380, 1, .7)
    for k, t, q in ((2, 1, 'D5'), (7, 3, 'G4'), (13, 2, 'Bb4'), (20, 3, 'D5'), (28, 1.5, 'F4')):
        s.n('beam', k, t, q, 1, .6)


def trans(s):
    s.mark(0, '江水倒流')
    river(s, pts=((0, 1.6), (1, 1.2), (2, 1)))
    hold(s, 0, 2, .75, 'G3'), s.n('heart', 0, 0, 'G1', 1, 1.), s.n('heart', 1, 0, 'G1', 1, .85), s.n('surge', 0, 0, 380, 1, .9)
    s.p('base', 0, 'G2/2 F2/2 D2/2 C2/1.8', 0, .85, tr=-12, atk=.03, port=.15, vib=None), s.p('vc', 0, 'G2/1 ~G3/3.5 ~D4/3', .25, .85, **{**A, 'atk': .08})
    for i in range(24):
        s.n('ruan', 0, i / 3, ('G2', 'D3', 'G3', 'Bb3', 'G3', 'D3')[i % 6], .4, .5 if i % 3 else .75)
    flip(s, 0, 2, .85, 4), flip(s, 1, 2.5, .7, 3), s.p('under', 0, 'G1/7', 0, .7, atk=.2, vib=None, trem=8), s.n('beam', 1, 1, 'D5', 1, .5), s.p('lead', 1, 'D4/2 ~G4/1.6', 0, .6, **{**A, 'atk': .1})


def p2(s):
    s.arc((0, 1), (13, 1.05), (17, .93), (27, 1.07), (32, 1))
    river(s)
    for k in range(0, 32, 8):
        hold(s, k, 7.6, .6, 'G3' if k % 16 else None)
    # 低音每兩小節往下走一階；旋律往上
    down = [['G2', 'F2', 'D2', 'C2', 'Bb1', 'C2', 'D2', 'D2'], ['G2', 'F2', 'D2', 'C2', 'Bb1', 'G1', 'F1', 'D2']]
    tri = dict(G='G2 D3 G3 Bb3 G3 D3', F='F2 C3 F3 G3 F3 C3', D='D2 G2 D3 F3 D3 G2', C='C2 G2 C3 F3 C3 G2', B='Bb1 F2 Bb2 D3 Bb2 F2')
    for e in range(0, 32, 8):
        for b, r in enumerate(down[e // 8 % 2]):
            k = e + b
            s.p('base', k, f'{r}/2.6 r/.4 {r}/.8', 0, .82, tr=-12 if r in ('G2', 'F2') else 0, atk=.025, rel=.15, vib=None)
            s.n('heart', k, 0, 'G1', 1, .95 if b % 2 == 0 else .6), s.n('heart', k, 2 + 2 / 3, 'G1', 1, .45)
            if b % 2:
                s.n('heart', k, 2, 'G1', 1, .5), s.n('heart', k, 3 + 1 / 3, 'G1', 1, .35)
            q = tri[r[0]].split()
            for i in range(12):
                if (i + b * 5) % 12 in (4, 7) and e != 24:
                    continue
                s.n('ruan', k, i / 3, q[(i + (b % 2) * 2) % 6] if i else q[0], .5, .82 if i % 6 == 0 else .62 if i % 3 == 0 else .42)
    s.mark(0, '低音向下、旋律向上'), s.mark(16, '笙接上行')
    s.p('vc', 0, U[0], 0, .84, **A), s.p('vc', 4, U[1], 0, .84, **A), s.p('vc', 8, U[0], 0, .84, **A), s.p('vc', 12, U[2], 0, .86, **A)
    s.p('lead', 9, 'D4/2 ~G4/4', 2, .55, **A), s.p('lead', 13, 'F4/2 ~G4/2 ~Bb4/3', 1, .55, **A)
    s.p('lead', 16, U[1], 0, .74, **A), s.p('lead', 20, U[3], 0, .74, **A), s.p('vc', 16, 'G2/1 ~D3/5 ~G2/2 | r/1 F2/1 ~D3/4 C3/1.5', 0, .7, **A), s.p('vc', 20, 'C3/1 ~G3/4 ~F3/2 D3/1 | ~C3/3 ~G3/4', 0, .7, **A)
    s.p('vc', 24, U[2], 0, .9, **A), s.p('vc', 28, U[3], 0, .9, **A), s.p('lead', 25, 'D4/2 ~F4/3 ~G4/3', 1, .6, **A), s.p('lead', 29, 'G4/2 ~F4/2 ~D4/4', 1, .6, **A)
    for b, t, n in ((1, 2.5, 4), (4, 1, 3), (7, 2.5, 4), (10, 3, 3), (13, .5, 4), (15, 2.5, 3), (18, 1, 4), (21, 2.5, 4), (23, 3, 3), (26, .5, 4), (29, 2.5, 3), (31, 1, 4)):
        flip(s, b, t, .85, n)
    for k, q in ((3, 'C2/3 ~G2/5'), (10, 'D2/3 ~G2/5'), (18, 'D2/8'), (26, 'D2/3 ~C2/5')):
        s.p('under', k, q, 0, .75, atk=.8, rel=.7, vib=None, trem=8)
    for k, t in ((2, 0), (8, 2), (14, 1), (19, 0), (24, 0), (30, 2)):
        s.n('surge', k, t, 380, 1, .75)
    for k, t, q in ((5, 1, 'D5'), (12, 3, 'G4'), (22, 1.5, 'Bb4'), (27, 3, 'F4')):
        s.n('beam', k, t, q, 1, .6)


def out(s):
    s.mark(2, '低笙獨自留在岸上')
    river(s, pts=((0, 1), (2, .55), (4, .25)))
    s.n('heart', 0, 0, 'G1', 1, .75), s.p('base', 0, 'G1/5', 0, .65, atk=.03, rel=1., vib=None), s.p('vc', 0, 'D3/2 ~C3/2 ~G2/3.5', 0, .65, **{**A, 'rel': 1.}, cresc=(1, .5))
    s.seq('ruan', 0, 'G2/1.5 D3/1.5 G3/2 D3/1.5 G2/2', vel=.6), flip(s, 1, .5, .4), s.n('beam', 1, 3, 'D5', 1, .4)
    s.p('sheng', 0, 'G2/15', 0, .6, atk=.5, rel=1.6, vib=None, cresc=(1, .75)), s.p('sheng', 0, 'D3/15.5', .1, .5, atk=.6, rel=1.8, vib=None, cresc=(1, .8))
