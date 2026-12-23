"""B12 晷司・瑟菈／主爐日晷宮  90 BPM  D 小調向 D 大調借色
主音色：金屬鐘 (dial，每八小節轉完一圈的和弦)、弦樂四重奏 (v1 v2 va vc)。第三聲：低笙氣柱 (sheng)。
掌中黑球 (orb)＝圍著主音 D 游移的低音。背環分擊 (ringL／ringR) 兩側反向展開，中央留給對講。
二階內聲部加密；日冕展開 (第 17–24 小節) 抽掉鼓，只留極近的四人弦樂 (n1 n2 na nc)。
結尾引用「回家」D–A–B–F♯，最後一音不解決。"""
from engine.score import Ch, parse, pitch
ID, DIR, TITLE, PLACE = 'B12', 'B12_晷司瑟菈', '晷司・瑟菈', '主爐日晷宮'
BPM, KEY, LUFS = 90, 'D 小調向 D 大調借色', -18.5
COLOURS = ['金屬鐘（日晷和弦）', '弦樂四重奏', '低笙氣柱']
TONE = (('hs', 2200, 8.), ('pk', 300, -1.5, .7), ('pk', 55, -1.2, .8))
SPACE = dict(rt=3.2, bright=.55, pre=32, early=((41, .14), (86, .12), (137, .08)), seed=1212)
_q = dict(rev=.30)
CH = dict(
    hearth=Ch('field', 'bow', -32, rev=.3, gm=None),
    dial=Ch('field', 'modal', -23, rev=.45, gm=14, mode='bell', t60=4.5, click=.06, clickf=2600, ramp=.0004),
    sheng=Ch('field', 'reed', -25, rev=.35, gm=109, body='sheng', fc=1100, width=.4, beat=1.2),
    drum=Ch('pulse', 'drum', -20, rev=.25, drum=36, t60=.75, drop=1.5, thud=.22),
    pend=Ch('pulse', 'modal', -28, rev=.2, drum=76, mode='bell', t60=.25, click=.3, clickf=3600, ramp=.0004),
    pizz=Ch('pulse', 'pluck', -21.5, pan=.05, rev=.18, gm=45, body='cello', t60=.8, bright=.4, damp=.6, nail=.08),
    v1=Ch('theme', 'bow', -20.5, pan=-.34, gm=40, body='violin', fc=2400, noise=.045, **_q),
    v2=Ch('theme', 'bow', -24, pan=-.14, gm=40, body='violin', fc=1900, noise=.045, **_q),
    va=Ch('theme', 'bow', -23.5, pan=.18, gm=41, body='viola', fc=1800, noise=.05, **_q),
    vc=Ch('theme', 'bow', -22.5, pan=.36, gm=42, body='cello', fc=1600, noise=.05, **_q),
    n1=Ch('theme', 'bow', -18.5, pan=-.40, rev=.03, gm=40, body='violin', fc=2900, noise=.10),
    n2=Ch('theme', 'bow', -20.5, pan=-.16, rev=.03, gm=40, body='violin', fc=2400, noise=.10),
    na=Ch('theme', 'bow', -20.5, pan=.18, rev=.03, gm=41, body='viola', fc=2200, noise=.11),
    nc=Ch('theme', 'bow', -19.5, pan=.40, rev=.03, gm=42, body='cello', fc=2000, noise=.10),
    orb=Ch('threat', 'bass', -21.5, rev=.10, gm=38, fc=420, sub=.6, wob=.4, eq=(('lp', 1300, 1),)),
    ringL=Ch('threat', 'modal', -25, rev=.35, gm=11, mode='bell', t60=1.1, click=.15, clickf=3000, ramp=.0004),
    ringR=Ch('threat', 'modal', -25, rev=.35, gm=11, mode='bell', t60=1.1, click=.15, clickf=3000, ramp=.0004),
)
Q = dict(atk=.12, rel=.35, port=.05, vib=(17, 5.2, .35), swell=.25, leg=.78)
N = dict(atk=.07, rel=.22, port=.04, vib=(20, 5.4, .25), swell=.35, leg=.7)
PA = dict(v1='F4/3 E4/1*.8 | D4/1 F4/3 | Bb4/2 A4/1*.85 G4/1*.8 | ~A4/3 E4/1*.8 | A4/2 ~D5/2 | Bb4/1 A4/1*.85 G4/2 | G4/1 F4/1*.85 E4/2 | ~F#4/3.5 r/.5',
          v2='D4/4 | D4/4 | D4/2 Bb3/2 | C#4/4 | D4/4 | D4/4 | D4/2 C#4/2 | D4/3.5 r/.5',
          va='A3/4 | F3/2 Bb3/2 | G3/4 | G3/2 E3/2 | A3/4 | Bb3/4 | A3/4 | A3/3.5 r/.5',
          vc='D3/4 | Bb2/4 | G2/4 | A2/4 | F2/4 | G2/4 | A2/4 | D3/2 D2/1.5 r/.5', orb='DDDCDFED')
PB = dict(v1='D5/3 C5/1*.8 | E5/2 D5/1*.85 C5/1*.8 | A4/2 D5/1 F5/1 | ~F#5/3 D5/1*.8 | B4/2 ~D5/2 | Bb4/2 D5/1 C5/1*.8 | A4/2 ~F#4/2 | G4/1 F#4/1*.85 E4/1.5 r/.5',
          v2='F4/4 | G4/4 | F4/4 | F#4/4 | G4/4 | G4/4 | D4/4 | C#4/3.5 r/.5',
          va='Bb3/4 | C4/4 | A3/4 | B3/4 | D4/2 B3/2 | D4/2 Bb3/2 | A3/4 | A3/2 G3/1.5 r/.5',
          vc='Bb2/4 | C3/4 | D3/4 | B2/4 | G2/4 | G2/4 | A2/4 | A2/3.5 r/.5', orb='DCDBDbCD')
# 日晷：八小節一圈，每次敲亮和弦的下一個音；圈尾借到 F♯
DIAL = [(0, 'D3'), (2.5, 'A3'), (6, 'D4'), (9, 'F4'), (12, 'E4'), (15.5, 'A4'), (18, 'C5'), (21, 'G4'), (24, 'A3'), (27.5, 'F#4')]
ORB = {'D': 'D2/1.5 ~Eb2/.5 ~D2/1 C#2/.5 r/.5', 'C': 'C2/1.5 ~D2/1 ~C#2/1 r/.5', 'F': 'F2/1.5 ~E2/.5 ~D2/1.5 r/.5', 'E': 'E2/1 ~Eb2/1 ~D2/1.5 r/.5', 'B': 'B1/1.5 ~C#2/.5 ~D2/1.5 r/.5', 'b': 'Bb1/1.5 ~C2/.5 ~D2/1.5 r/.5'}


def hearth(s, **k):
    s.bed('hearth', [(55, .4, 1., 4), (180, .4, .5, 6), (700, .5, .2, 7), (3000, .8, .16, 5)], depth=.5, **k)


def dial(s, e, v=.7):
    for i, (t, q) in enumerate(DIAL):
        a = i / len(DIAL) * 6.283
        import math
        s.n('dial', e, t, q, 4, v * (1 if i == 0 else .75), pan=.55 * math.sin(a))


def quartet(s, e, P, v, chs=('v1', 'v2', 'va', 'vc'), art=Q, only=None, lead=1.):
    for ch, key in zip(chs, ('v1', 'v2', 'va', 'vc')):
        if only is None or key in only:
            s.p(ch, e, P[key], 0, v * (lead if key == 'v1' else 1), **art)


def rings(s, k, t, up='D4 F4 A4 D5 F5', dn='A4 F4 D4 A3 D3', v=.75, step=.25):
    """背環分擊：左下行、右上行，越走越往外。"""
    for i, (a, b) in enumerate(zip(dn.split(), up.split())):
        s.n('ringL', k, t + i * step, a, 1, v * (.75 + .06 * i), pan=-.30 - .16 * i), s.n('ringR', k, t + i * step, b, 1, v * (.75 + .06 * i), pan=.30 + .16 * i)


def pulse(s, k, v=.75, busy=False):
    s.n('drum', k, 0, 'D1', 1, v), s.n('drum', k, 2.5 if k % 2 else 2, 'D1', 1, v * .65)
    if busy:
        s.n('drum', k, 3.25, 'D1', 1, v * .4), s.n('drum', k, 1.5, 'D1', 1, v * .4)
    for b in range(4):
        s.n('pend', k, b, 'D6' if b % 2 else 'A5', .2, .6 if b % 2 == 0 else .45)
        if busy:
            s.n('pend', k, b + .5, 'F6', .2, .3)


def bassp(s, k, note_, v=.6):
    n = pitch(note_)
    s.n('pizz', k, 0, n, 1, v), s.n('pizz', k, 1.5, n + 7, .5, v * .6), s.n('pizz', k, 2, n + 12, 1, v * .7), s.n('pizz', k, 3.5, n + 7, .5, v * .5)


def roots(P):
    out, t = {}, 0.
    for m, d, _, _ in parse(P['vc']):
        if m is not None and t % 4 == 0:
            out[int(t // 4)] = m if m < 48 else m
        t += d
    return [out[i] for i in range(8)]


def intro(s):
    s.mark(0, '日晷轉動')
    hearth(s, pts=((0, .4), (3, 1), (4, 1)))
    for t, q, v in ((0, 'D3', .8), (2.5, 'A3', .6), (5, 'D4', .6), (8, 'F4', .6), (10.5, 'A4', .55), (13, 'E4', .55)):
        s.n('dial', 0, t, q, 4, v, pan=.4 * ((t / 6.5) - 1))
    s.p('sheng', 0, 'D3/14', 1, .55, atk=1.5, rel=.8, vib=None), s.p('sheng', 1, 'A3/11', 0, .45, atk=1.5, rel=.8, vib=None)
    s.p('orb', 2, ORB['D'] + ' ' + 'D2/1.5 ~C#2/1 ~D2/1', 0, .65, atk=.08, rel=.2, vib=None), s.p('vc', 2, 'D3/4 A2/3.5', 0, .5, **Q), s.p('va', 3, 'A3/2 G3/1.5', 0, .5, **Q)
    s.n('drum', 2, 0, 'D1', 1, .6), s.n('drum', 3, 0, 'D1', 1, .7), s.n('drum', 3, 2.5, 'D1', 1, .5)


def p1(s):
    s.arc((0, .90), (12, 1), (18, .93), (27, 1.05), (32, .92))
    hearth(s)
    s.mark(0, '四重奏進入'), s.mark(8, '借色樂段'), s.mark(16, '黑球與低笙'), s.mark(24, '合')
    for n, (e, P) in enumerate(((0, PA), (8, PB), (16, PA), (24, PB))):
        dial(s, e, .7)
        r = roots(P)
        for b in range(8):
            pulse(s, e + b, .75), s.p('orb', e + b, ORB[P['orb'][b]], 0, .75, atk=.05, rel=.12, vib=None)
            if n != 2:
                bassp(s, e + b, r[b], .6)
        if n == 2:
            quartet(s, e, P, .62, only=('v2', 'va')), s.p('vc', e, PA['v1'], 0, .8, tr=-12, **Q)
            s.p('sheng', e, 'D3/15.5', 0, .7, atk=1., rel=.8, vib=None), s.p('sheng', e, 'A3/15.5', .1, .55, atk=1., rel=.8, vib=None), s.p('sheng', e + 4, 'G2/7.5 A2/7.5', 0, .5, atk=.8, rel=.6, vib=None)
        else:
            quartet(s, e, P, .74, lead=1.08)
            s.p('sheng', e, 'D3/15 r/1', 0, .45, atk=1.2, rel=.8, vib=None)
    for k, t in ((3, 2), (7, 0), (11, 2.5), (14, 1), (19, 2), (22, .5), (27, 2), (30, 1)):
        rings(s, k, t, *(('D4 F4 A4 D5 F5', 'A4 F4 D4 A3 D3') if k % 2 else ('D4 G4 A4 D5 E5', 'A4 G4 E4 D4 A3')), v=.7)


def trans(s):
    s.mark(0, '背環分開')
    hearth(s, pts=((0, 1.4), (2, 1)))
    s.n('dial', 0, 0, 'D3', 6, 1.), s.n('dial', 0, 0, 'A3', 6, .7), s.n('drum', 0, 0, 'D1', 1, 1.), s.n('drum', 1, 0, 'D1', 1, .85), s.n('drum', 1, 2, 'D1', 1, .7)
    rings(s, 0, .5, v=.9), rings(s, 1, 0, 'E4 G4 A4 C#5 E5', 'A4 G4 E4 C#4 A3', v=.85)
    s.p('orb', 0, 'D2/1 ~F2/1 ~Eb2/1 ~C2/1 ~C#2/2 ~D2/1.5', 0, .9, atk=.02, rel=.2, vib=None)
    for ch, q in (('v1', 'D5/3 C5/1 | E5/2 C#5/1.5'), ('v2', 'A4/4 | G4/3.5'), ('va', 'F4/4 | E4/3.5'), ('vc', 'D3/4 | A2/3.5')):
        s.p(ch, 0, q, 0, .82, **{**Q, 'atk': .04})
    s.p('sheng', 0, 'D3/7', 0, .7, atk=.2, rel=.6, vib=None)


def inner(s, e, P, v, chs=('v2', 'va'), art=None, skip=()):
    """內聲部加密：長音拆成十六分音型，仍踩在原來的和聲音上。"""
    for ch, key, pat in ((chs[0], 'v2', (0, 1, 0, 2)), (chs[1], 'va', (0, 2, 1, 0))):
        t = 0
        o = 'va' if key == 'v2' else 'v2'
        for m, d, _, _ in parse(P[key]):
            if m is not None:
                x = [z for z, dd, tt in _span(P[o]) if tt <= t < tt + dd][0]
                while x - m > 7:
                    x -= 12
                while m - x > 7:
                    x += 12
                y = m + 12 if key == 'v2' and m < 64 else m
                cell = (m, x, y)
                q = [(cell[pat[i % 4]], .25, 1. if i % 4 == 0 else .68, False) for i in range(int(d * 4))]
                s.p(ch, e, q, t, v, **(art or dict(atk=.012, rel=.08, port=.012, vib=None, leg=.5, swell=.05)))
            t += d


def _span(q):
    t, o = 0, []
    for m, d, _, _ in parse(q):
        if m is not None:
            o.append((m, d, t))
        else:
            o[-1] = (o[-1][0], o[-1][1] + d, o[-1][2])
        t += d
    return o


def p2(s):
    s.arc((0, 1), (14, 1.05), (17, 1), (27, 1.07), (32, 1))
    hearth(s)
    s.mark(0, '內聲部加密'), s.mark(16, '日冕：鼓抽掉，只留很近的四人'), s.mark(24, '全體回來')
    for n, (e, P) in enumerate(((0, PA), (8, PB), (16, PB), (24, PA))):
        if n == 2:
            continue
        dial(s, e, .8)
        r = roots(P)
        for b in range(8):
            pulse(s, e + b, .88, True), bassp(s, e + b, r[b], .72), s.p('orb', e + b, ORB[P['orb'][b]], 0, .88, atk=.03, rel=.1, vib=None)
        s.p('v1', e, P['v1'], 0, .86, tr=12 if n == 3 else 0, **Q), s.p('vc', e, P['vc'], 0, .8, **Q), inner(s, e, P, .72)
        s.p('sheng', e, 'D3/15 r/1 D3/15', 0, .55, atk=1., rel=.6, vib=None)
    # 日冕：四個人站到面前。沒有鼓、沒有鐘、沒有黑球
    M1 = 'D5/3 C5/1*.8 | E5/2 D5/1*.85 C5/1*.8 | A4/1 D5/1 F5/2 | ~F#5/3 D5/1*.8 | B4/2 ~G5/2 | F5/1 D5/1 Bb4/1 C5/1*.8 | A4/2 ~F#4/2 | A4/1.5 G4/.5*.8 E4/2'
    s.p('n1', 16, M1, 0, .92, **N)
    s.p('n2', 16, 'F4/2 A4/2*.9 | G4/3 E4/1*.8 | F4/4 | F#4/2 B4/2 | D4/2 G4/2 | G4/4 | D4/1 E4/1 D4/2 | C#4/4', 0, .8, **N)
    s.p('na', 16, 'Bb3/1 D4/1 F4/2 | C4/4 | A3/2 D4/2 | B3/4 | D4/1 B3/1 D4/2 | D4/2 Bb3/2 | A3/4 | A3/2 G3/2', 0, .8, **N)
    s.p('nc', 16, 'Bb2/4 | C3/3 G2/1*.8 | D3/2 A2/2 | B2/2 F#2/2 | G2/4 | G2/2 Bb2/2 | A2/4 | A2/2 ~A2/2', 0, .84, **N)
    for k, t in ((2, 2), (5, .5), (9, 2.5), (12, 1), (14, 2), (25, 1), (28, 2.5), (31, 0)):
        rings(s, k, t, *(('D4 F4 A4 D5 F5', 'A4 F4 D4 A3 D3') if k % 2 else ('D4 G4 A4 D5 E5', 'A4 G4 E4 D4 A3')), v=.85)


def out(s):
    s.mark(1, '回家動機 D–A–B–F♯，最後一音不解決')
    hearth(s, pts=((0, 1), (3, .7), (6, .1)))
    s.n('dial', 0, 0, 'D3', 6, .7), s.n('drum', 0, 0, 'D1', 1, .6), s.p('orb', 0, 'D2/3 ~C#2/1.5', 0, .6, atk=.04, rel=.6, vib=None, cresc=(1, .4))
    s.p('sheng', 0, 'D3/9', 0, .5, atk=.4, rel=1.2, vib=None, cresc=(1, .5))
    s.p('v1', 1, 'D4/2 A4/2 ~B4/3 ~F#4/5', 0, .72, **{**Q, 'rel': 1.6}, cresc=(1, .75))
    s.p('v2', 1, 'r/2 E4/2 D4/3 C#4/4.5', 0, .5, **{**Q, 'rel': 1.4}, cresc=(1, .7)), s.p('va', 1, 'A3/4 G3/3 A3/4.5', 0, .5, **{**Q, 'rel': 1.4}, cresc=(1, .7)), s.p('vc', 0, 'D3/4 D3/4 G2/3 E2/4.5', 0, .55, **{**Q, 'rel': 1.4}, cresc=(1, .7))
    for t, q, v in ((4, 'D4', .45), (6, 'A4', .42), (8, 'B4', .4), (11, 'F#4', .42)):
        s.n('dial', 0, t, q, 4, v)
