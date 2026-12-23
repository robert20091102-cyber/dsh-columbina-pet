"""L01 演武場選單  96 BPM  E 多利亞。柔軟電子鼓、短弦。前四小節就把開頭短句說完；32 小節循環。
共用動機只用前三個音的輪廓 (根–五–六)，接到別處去，完整句不出現。"""
from engine.score import Ch
ID, TITLE, PLACE = 'L01', '演武場選單', '演武場選角與整備'
BPM, KEY, LUFS = 96, 'E 多利亞', -20
STEMS = dict(drums='電子鼓', bass='低音', keys='電鋼琴與玻璃', strings='短弦')
SECTIONS = [('loop', 32, True, 0)]
REF, DIP = ('loop', tuple(STEMS)), ('drums', 'keys')
SPACE = dict(rt=1.1, bright=.5, pre=14, early=((13, .16), (29, .12), (47, .07)), seed=1201)
CH = dict(
    kick=Ch('drums', 'drum', -24, rev=.05, drum=36, t60=.28, drop=1.9, thud=.18),
    snap=Ch('drums', 'burst', -29, pan=.08, rev=.28, drum=39, bw=.7, t60=.13, atk=.002),
    hat=Ch('drums', 'burst', -36, pan=-.28, rev=.1, drum=42, bw=.5, t60=.045),
    shk=Ch('drums', 'burst', -37, pan=.4, rev=.15, drum=70, bw=.5, t60=.07, atk=.02),
    bass=Ch('bass', 'bass', -22.5, rev=.03, gm=38, fc=420, sub=.6, eq=(('lp', 1800, 1),)),
    ep=Ch('keys', 'piano', -26, pan=-.25, rev=.3, gm=4, hard=.22, t60=3.),
    glass=Ch('keys', 'glass', -31, pan=.2, rev=.5, gm=92, hair=.05, width=.6),
    pizz=Ch('strings', 'pluck', -26, pan=.34, rev=.25, gm=45, body='viola', t60=.5, bright=.5, damp=.5, nail=.14),
    spic=Ch('strings', 'bow', -25.5, pan=-.3, rev=.25, gm=48, body='violin', fc=2300, noise=.09, players=3, spread=.35),
    cel=Ch('strings', 'bow', -25.5, pan=.3, rev=.28, gm=42, body='cello', fc=1500, noise=.06),
)
V = dict(E=('E2', 'G3 B3 D4 F#4'), A=('A1', 'G3 C#4 E4 B4'), B=('B1', 'F#3 A3 D4 E4'), G=('G1', 'F#3 B3 D4 A4'), D=('D2', 'F#3 A3 E4 A4'))
PROG = 'EAEB' 'EAGD' 'GDAE' 'BAGD'                 # 每格兩小節
SH = dict(atk=.012, rel=.09, gate=.5, vib=None, swell=0)
LG = dict(atk=.09, rel=.3, port=.06, vib=(16, 5.1, .35), swell=.25)
H1 = 'E4/1 B4/.5*.8 C#5/.5*.9 A4/1 r/1 | r/.5 B4/.5*.8 C#5/.5*.8 E5/.5 C#5/1*.8 B4/1*.7'
H2 = 'E4/1 B4/.5*.8 D5/.5*.9 B4/1 r/1 | A4/.5*.8 F#4/.5*.7 G4/.5*.7 A4/.5*.8 F#4/1 r/1'
H3 = 'E4/1 B4/.5*.8 C#5/.5*.9 E5/1 r/.5 D5/.5*.7 | C#5/.5*.8 B4/.5*.7 A4/1 G4/.5*.7 A4/.5*.8 B4/1'
H4 = 'D5/.5 B4/.5*.8 G4/1 r/.5 A4/.5*.7 B4/.5*.8 D5/.5 | A4/1 F#4/.5*.7 E4/.5*.8 F#4/2*.8'


def loop(s):
    s.arc((0, .95), (8, 1), (16, .95), (24, .82), (28, .95), (32, .95))
    s.mark(0, '四小節短句'), s.mark(8, '短句換尾'), s.mark(16, '大提琴長線'), s.mark(24, '鼓退、撥弦織度')
    for i, h in enumerate(PROG):
        k, (r, vo) = i * 2, V[h]
        vo = vo.split()
        thin = 12 <= i < 14
        for b in (0, 1):
            s.p('bass', k + b, f'{r}/.9 r/.6 {r}/.4*.6 r/.6 {r}/.4*.7' if b == 0 else f'{r}/.6*.9 r/1.4 {r}/.4*.6 r/.1 {r}/.9*.7', 0, .8 if not thin else .55, atk=.012, rel=.08, vib=None)
            if not thin:
                s.hits('kick', k + b, [0, (2.5, .75)] + ([(3.75, .4)] if (i + b) % 3 == 1 else []), 'E1', .8)
                s.hits('snap', k + b, [1, (3, .9)], 1500, .6)
            else:
                s.hits('kick', k + b, [0], 'E1', .5)
            for e in range(8):
                s.n('hat', k + b, e / 2 + (.04 if e % 2 else 0), 7200, .1, (.45 if e % 2 else .3) * (.6 if thin else 1))
            for e in (.75, 1.75, 2.25, 3.75):
                s.n('shk', k + b, e, 5200, .1, .35)
        for b, t, v in ((0, .5, .6), (0, 2.5, .45), (1, 1.5, .55)):
            for j, q in enumerate(vo[:3] if t == 2.5 else vo):
                s.n('ep', k + b, t + .012 * j, q, 1.1 if b else .8, v * (.9 if j else 1))
        if i % 4 == 3 or 8 <= i < 12:
            s.p('glass', k, f'{vo[2]}/4 {vo[3]}/3.5', 0, .5, atk=.6, rel=.8, port=.15, vib=None)
    for k, q, v in ((0, H1, .85), (2, H2, .82), (4, H1, .8), (6, H2, .8), (8, H1, .85), (10, H3, .85), (12, H4, .8), (14, H2, .75), (28, H4, .75), (30, H2, .7)):
        s.p('spic', k, q, 0, v, **SH)
        s.seq('pizz', k, q, 0, v * .8, tr=-12, gate=.8)
    # 中段：大提琴長線，短弦只留零星回應
    s.p('cel', 16, 'B3/3 D4/1*.8 | ~A3/3 G3/1*.8 | F#3/2 A3/2 | ~D4/3.5 r/.5', 0, .75, **LG)
    s.p('cel', 20, 'C#4/3 E4/1*.8 | ~B3/2 A3/2 | G3/2 B3/1 D4/1 | ~B3/3.5 r/.5', 0, .78, **LG)
    for k, q in ((17, 'E5/.5 D5/.5*.7 B4/1'), (19, 'A4/.5 B4/.5*.7 F#4/1'), (21, 'E5/.5 C#5/.5*.7 A4/1'), (23, 'B4/.5 A4/.5*.7 G4/1')):
        s.p('spic', k, q, 2, .6, **SH)
    for i, h in enumerate('BA'):
        vo = V[h][1].split()
        for b in (0, 1):
            for e in range(8):
                s.n('pizz', 24 + i * 2 + b, e / 2, vo[(e * 3 + b) % 4], .4, .62 if e % 4 == 0 else .42)
    s.p('spic', 27, 'E4/.5 B4/.5*.8 C#5/1*.9', 2, .55, **SH)
