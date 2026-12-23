"""C04 巨鉗與翼刃／折返線・雙軌拆解月台  104 BPM  B 小調
兩條軌：左軌 2+2（四個八分成對），右軌 3+1（附點加一），每兩小節換邊承重，折返點一起落地。
低音沿用 B04 四小節低音的前兩小節；後兩小節（落到 A♯ 的結局）不在這裡奏出，改停在 F♯。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE, LANDMARK = 'C04', 'C04_Claw_Wing', '巨鉗與翼刃', '折返線・雙軌拆解月台', '分岔又折回的雙線鐵軌'
BPM, KEY, LUFS = 104, 'B 小調', -19
AREAS = dict(A='隧道避車灣', B='轉轍坡', B2='抽空的車庫', C='卸貨前坪', D='月台前')
LEAK = 'B04 翼刃三音 F♯–D–B（C 段第 4、8、12、16 小節，每次只有一組半）；低音只奏四小節低音的上半句'
THEME = '未使用共用記憶點'
NOTES = '左軌 2+2、右軌 3+1，每兩小節交替承重；空車庫把輪緣節奏拿掉，只留它的回音；C 段短促三音；低音半句停在 F♯，不交代結局。'
SPACE = dict(rt=1.9, bright=.5, pre=14, early=((13, .22), (29, .18), (47, .12), (71, .07)), seed=404)
SPACE_B2 = dict(rt=4.2, bright=.42, pre=60, early=((83, .20), (171, .14), (259, .09)))
CH = dict(
    air=Ch('field', 'bow', -37, rev=.3, gm=None),
    hum=Ch('field', 'rail', -29, rev=.3, gm=89, eq=(('lp', 900, 1),)),
    bell=Ch('field', 'modal', -32, pan=.45, rev=.8, far=.3, gm=14, mode='plate', t60=2.4, soft=.02, click=.05),
    gnd=Ch('low', 'bass', -21.5, rev=.04, gm=38, fc=460, sub=.58, eq=(('lp', 1500, 1),)),
    gbow=Ch('low', 'bow', -26, rev=.15, gm=43, body='bass', fc=850, noise=.05),
    raL=Ch('tick', 'modal', -30, pan=-.42, rev=.2, drum=76, mode='wood', t60=.16, click=.2, clickf=2200),
    raR=Ch('tick', 'modal', -30, pan=.42, rev=.2, drum=77, mode='wood', t60=.16, click=.2, clickf=2200),
    slab=Ch('drive', 'felt', -23, rev=.18, drum=36, t60=.42, drop=1.7),
    tom=Ch('drive', 'felt', -26, rev=.25, drum=45, t60=.30, drop=1.4),
    flange=Ch('drive', 'modal', -31, rev=.25, drum=75, mode='plate', t60=.10, click=.15, clickf=3000, soft=.004),
    ghost=Ch('drive', 'modal', -28, rev=1.0, gm=14, mode='plate', t60=.18, click=.1, soft=.004, echo=(1.5, .62, .8)),
    br=Ch('inner', 'brass', -25.5, pan=-.3, rev=.35, gm=57, fc=900, players=2, spread=.25),
    vla=Ch('inner', 'bow', -27, pan=.1, rev=.35, gm=41, body='viola', fc=1500, noise=.07, players=3, spread=.55),
    spin=Ch('lead', 'bow', -26, pan=.42, rev=.4, gm=48, body='violin', fc=2300, noise=.05, players=2, spread=.2),
    lam=Ch('lead', 'modal', -27, pan=.5, rev=.5, gm=8, mode='lamella', t60=1.3, click=.1, clickf=3400),
    horn=Ch('lead', 'brass', -26, pan=-.4, rev=.6, far=.25, gm=60, fc=700),
)
L22, R31 = 'X.o.x.o.X.o.x.o.', 'X..x..x...,.x...'          # 2+2；3+1 的附點走法


def tracks(s, bars, v=.55, start=0):
    """兩軌交替：主軌清楚，另一軌退成影子。"""
    for b in range(start, bars, 2):
        left = (b // 2) % 2 == 0
        s.pat('raL', (b, b + 2), L22, ['F#4', 'D4'], v * (1 if left else .55))
        s.pat('raR', (b, b + 2), 'X.....x.X.....x.' if left else 'X..,..x.X..,..x.', ['B4', 'F#4'], v * (.55 if left else 1))


def base(s, bars, v=.5):
    s.bed('air', [(70, .5, 1., 5), (260, .3, .5, 7), (2400, .5, .10, 6)])
    s.p('hum', 0, f'B1/{bars * 4}', 0, v, atk=2, rel=1.5, vib=None, swell=0)


def A(s):
    base(s, 16)
    tracks(s, 16, .5)
    for b in range(0, 16, 4):
        s.p('gnd', b, 'B1/1.5 B1/.5*.6 r/2 D2/1.5*.75 r/.5 C#2/2*.8 | B1/1.5 B1/.5*.6 r/2 F#1/3*.8 r/1', 0, .7, atk=.012, rel=.08, vib=None, gate=.86)
    s.pat('slab', (4, 16), 'x.......o.......|x.........o.....', 'B1', .6)
    s.pat('flange', (8, 16), '..o...,...o...,.', 'F#5', .45, pans=(-.5, .5))
    s.n('bell', 2, 2, 'F#4', 3, .5), s.n('bell', 6, 2, 'D4', 3, .5), s.n('bell', 10, 2, 'F#4', 3, .5), s.n('bell', 14, 2, 'C#4', 3, .45)
    s.p('horn', 3, 'B3/1.5 D4/.5 C#4/2.5', 0, .5, atk=.12, rel=.5), s.p('horn', 11, 'F#3/1.5 B3/.5 A3/2.5', 0, .5, atk=.12, rel=.5)
    s.pad('vla', 8, [(8, 'D3 F#3'), (8, 'D3 G3'), (8, 'E3 G3'), (8, 'C#3 F#3')], .4, .4, atk=1.2, rel=1)


HALF = [('B1', 0, 1.5, 1), ('B1', 1.5, .5, .6), ('F#2', 2, 1, .7), ('B1', 3, 1, .7), ('D2', 4, 1.5, .75), ('D2', 5.5, .5, .55), ('C#2', 6, 2, 1)]
OPEN = [('G1', 0, 1.5, 1), ('G1', 1.5, .5, .6), ('D2', 2, 1, .7), ('G1', 3, 1, .7), ('F#1', 4, 2, .85), ('F#1', 6, 1.5, .7)]


def low_B(s):
    for b in range(0, 16, 2):
        for q, t, d, a in (HALF if b % 4 == 0 else OPEN):
            s.p('gnd', b, f'{q}/{d}', t, .8 * (.45 + .55 * a), atk=.012, rel=.06, vib=None, gate=.86)
    for b in range(0, 16, 4):
        s.p('gbow', b, 'B1/4 D2/2 C#2/2 G1/4 F#1/4', 0, .55, atk=.12, rel=.25, port=.1, leg=.55, vib=None)


CHB = [(4, 'D3 F#3 B3'), (4, 'F#3 A3 C#4'), (4, 'D3 G3 B3'), (4, 'E3 F#3 B3')] * 4


def B(s):
    base(s, 16, .4)
    tracks(s, 16, .6)
    s.pat('slab', 16, 'X.....o.x.......|x.......X.....o.', {0: 'B1'}, .78)
    s.pat('tom', 16, '......o......o..|....o.....o...o.', ['F#2', 'D2', 'B2'], .6, pans=(-.3, .3))
    s.pat('flange', 16, '..x...o...x.o.,.', ['F#5', 'D5'], .55, pans=(-.55, .55))
    s.pad('vla', 0, CHB, .5, .6, atk=.18, rel=.3)
    for b, m in ((0, 'B2/3 r/1 F#3/2 E3/2'), (4, 'B2/2 D3/2 C#3/3 r/1'), (8, 'D3/3 r/1 F#3/2 A3/2'), (12, 'G3/2 F#3/2 E3/1 F#3/2.5 r/.5')):
        s.p('br', b, m, 0, .6, atk=.07, rel=.25)
    s.seq('lam', 3, 'F#5/.5 E5/.5 D5/1.5', 1, .5), s.seq('lam', 11, 'D5/.5 C#5/.5 B4/1.5', 1, .5)
    s.p('horn', 6, 'D4/1 C#4/1 B3/3', 0, .5, atk=.1, rel=.5), s.p('horn', 14, 'F#4/1 E4/1 F#4/3', 0, .5, atk=.1, rel=.5)


def B2(s):
    """抽空的車庫：輪緣節奏只敲第一下，剩下的由 1.5 拍的回音自己走完 3+1。"""
    s.bed('air', [(110, .5, 1., 3), (330, .3, .6, 4)], width=1)
    s.p('hum', 0, 'B1/64', 0, .25, atk=2, rel=1.5, vib=None, swell=0)
    s.pat('raL', 16, 'X...............', 'F#4', .55), s.pat('raR', 16, '........x.......', 'B4', .5)
    for b in range(0, 16, 2):
        s.n('ghost', b, 0, ('B4', 'F#4', 'D5', 'C#5')[b // 2 % 4], .3, .7, pan=-.4 if b % 4 == 0 else .4)
        s.n('ghost', b + 1, 2.5, ('F#4', 'D4', 'B4', 'A4')[b // 2 % 4], .3, .45, pan=.4 if b % 4 == 0 else -.4)
    s.pat('slab', 16, 'x...............', 'B1', .55)
    for b, m in ((1, 'F#3/2 A3/1 B3/4'), (5, 'D4/2 C#4/1 A3/4'), (9, 'B3/2 D4/1 E4/4'), (13, 'C#4/2 B3/1 F#3/4')):
        s.p('horn', b, m, 1, .6, atk=.2, rel=.8, swell=.3)
    s.pad('vla', 0, [(16, 'B2 F#3'), (16, 'D3 F#3'), (16, 'D3 G3'), (16, 'E3 F#3')], .3, .7, atk=1.8, rel=1.6)


def C(s):
    """卸貨前坪：兩軌同時全開，第四小節翼刃三音閃過。"""
    base(s, 16, .4)
    s.pat('raL', 16, L22, ['F#4', 'D4'], .66), s.pat('raR', 16, 'X..x..x...x.x...', ['B4', 'F#4', 'A4'], .62)
    s.pat('slab', 16, 'X..o..x.X...x.o.|X.....x.X..o....', {0: 'B1'}, .88)
    s.pat('tom', 16, '..o..x....o..x.o|....x..o..x...x.', ['F#2', 'D2', 'B2', 'C#3'], .7, pans=(-.4, .4, 0))
    s.pat('flange', 16, 'o.x.o.x,o.x.o.x.', ['F#5', 'D5', 'A5'], .62, pans=(-.6, .6))
    R = [HALF, OPEN, HALF, OPEN, OPEN, HALF, HALF, OPEN]
    for i, part in enumerate(R):
        for q, t, d, a in part:
            s.p('gnd', i * 2, f'{q}/{d}', t, .9 * (.45 + .55 * a), atk=.01, rel=.05, vib=None, gate=.82)
            if d >= 1:
                s.p('gnd', i * 2, f'{q}/.25', t + d - .25, .5, atk=.008, rel=.04, vib=None)
        s.p('gbow', i * 2, 'B1/4 D2/2 C#2/2' if part is HALF else 'G1/4 F#1/4', 0, .65, atk=.1, rel=.2, vib=None)
    for i, c in enumerate(['B2 F#3 D4', 'F#3 A3 C#4', 'B2 G3 D4', 'E3 F#3 C#4', 'B2 F#3 D4', 'F#3 A3 C#4', 'B2 G3 D4', 'E3 F#3 B3', 'G3 B3 D4', 'E3 F#3 C#4', 'D3 F#3 B3', 'F#3 A3 E4', 'B2 F#3 D4', 'F#3 A3 C#4', 'B2 G3 E4', 'E3 F#3 C#4']):
        for t, d in ((0, 1.2), (1.5, .4), (3, .8)):       # 銅管短句跟著 3+1
            for j, n in enumerate(c.split()):
                s.p('vla', i, f'{n}/{d}', t, .62 if t == 0 else .48, atk=.03, rel=.12, vib=None, pan=(-.6, 0, .6)[j])
    for b, m in ((0, 'B2/1.5 r/.5 B2/.5 F#3/1.5'), (2, 'G2/2 F#2/1.5'), (4, 'B2/1.5 r/.5 D3/.5 F#3/1.5'), (6, 'G3/2 F#3/1.5'), (8, 'G2/1.5 r/.5 B2/.5 D3/1.5'), (10, 'B2/2 F#3/1.5'), (12, 'D3/1.5 r/.5 F#3/.5 A3/1.5'), (14, 'G3/2 F#3/1.5')):
        s.p('br', b, m, 0, .72, atk=.035, rel=.2)
    for i, b in enumerate((3, 7, 11, 15)):
        ln = 'F#5/.5 D5/.5*.7 B4/.5*.7 F#5/.5 D5/.5*.7' if i % 2 == 0 else 'A5/.5 F#5/.5*.7 D5/.5*.7 A5/.5'
        s.p('spin', b, ln, .5 if i % 2 else 1, .7, atk=.025, rel=.12, port=.02, leg=.45, vib=None)
        s.seq('lam', b, 'D6/.5 B5/.5' if i % 2 == 0 else 'C#6/.5 A5/.5', 3, .5)


def D(s):
    """右軌一個人走完，低音只剩半句。"""
    s.bed('air', [(70, .5, 1., 3), (260, .3, .5, 3)])
    s.p('hum', 0, 'B1/30', 0, .35, atk=1.5, rel=1.4, vib=None, swell=0)
    s.pat('raR', 8, 'x..o..x.........|x..o............', ['B4', 'F#4'], .5)
    s.pat('raL', 8, '............o...|................', 'F#4', .4)
    s.p('gnd', 0, 'B1/1.5 B1/.5*.6 F#2/1*.7 B1/1*.7 D2/1.5*.75 D2/.5*.5 C#2/3', 0, .65, atk=.012, rel=.1, vib=None, gate=.88)
    s.p('gnd', 4, 'B1/1.5 B1/.5*.6 r/2 F#1/4*.8', 0, .55, atk=.012, rel=.2, vib=None, gate=.88)
    s.n('bell', 2, 2, 'F#4', 4, .55), s.n('bell', 6, 0, 'D4', 4, .5)
    s.p('horn', 3, 'B3/1.5 D4/.5 C#4/3', 0, .45, atk=.2, rel=.9), s.pad('vla', 4, [(8, 'D3 F#3'), (5, 'C#3 F#3')], .35, .6, atk=1.4, rel=1.6)
