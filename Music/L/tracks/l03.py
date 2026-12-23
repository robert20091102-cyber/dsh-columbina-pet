"""L03 首領對首領  128 BPM  D。對稱低音 (小節內與 32 小節都左右對稱)＋左右兩側小編制。
兩個角色各用自己 B 組曲子裡的一小段音型，移到同一個主音 D；出場次數與響度相等，左右互為鏡像。沒有放入任何一首完整戰鬥曲。"""
from engine.score import Ch, pitch
BPM, LUFS, PLACE = 128, -20.5, '演武場・首領對首領'
STEMS = dict(drums='對稱鼓組', bass='對稱低音', left='左側角色', right='右側角色')
SECTIONS = [('loop', 32, True, 0)]
REF, DIP, EQUAL = ('loop', tuple(STEMS)), ('drums', 'bass'), (('left', 'right'),)
SPACE = dict(rt=1.5, bright=.55, pre=16, early=((17, .15), (37, .12), (61, .08)), seed=1203)
BASE = dict(
    kick=Ch('drums', 'drum', -22.5, rev=.06, drum=36, t60=.3, drop=1.9, thud=.3),
    clap=Ch('drums', 'burst', -28, rev=.25, drum=39, bw=.7, t60=.13, atk=.002),
    tl=Ch('drums', 'modal', -30, pan=-.45, rev=.2, drum=76, mode='wood', t60=.1, click=.3),
    tr=Ch('drums', 'modal', -30, pan=.45, rev=.2, drum=77, mode='wood', t60=.1, click=.3),
    bass=Ch('bass', 'bass', -20.5, rev=.04, gm=38, fc=560, sub=.5, grit=.12, eq=(('lp', 2200, 1),)),
    pad=Ch('bass', 'bow', -30, rev=.35, gm=48, body='cello', fc=900, noise=.05, players=4, spread=.8),
)
UNITS = 'DCDFGCDA'
UNITS += UNITS[::-1]
ROOT = dict(D=('D2', 'A2'), C=('C2', 'G2'), F=('F1', 'C2'), G=('G1', 'D2'), A=('A1', 'D2'))
FIFTH = dict(D='D3 A3', C='C3 G3', F='F3 C4', G='G3 D4', A='A3 D4')      # A 用四度，避開各角色音階外的 E♮／F 相撞
#   兩小節一格的出場表；第 u 格換邊後等於第 15-u 格
PLAN = ['A1', '', 'B1', '', 'A2', 'B2', 'A1', 'B1', 'A1', 'B1', 'A2', 'B2', '', 'A1', '', 'B1']


def base(s):
    s.arc((0, .94), (8, .98), (14, 1.05), (18, 1.05), (24, .98), (32, .94))
    s.mark(0, '甲先說'), s.mark(4, '乙回答'), s.mark(12, '兩側緊接'), s.mark(20, '鏡像返回')
    for k in range(32):
        a, b = ROOT[UNITS[k // 2]]
        for x, q, v in ((0, a, 1), (3, a, .7), (6, b, .8), (9, b, .8), (12, a, .7), (15, a, .6)):      # 十六分格 x 與 15-x 音高相同
            s.p('bass', k, [(pitch(q), .45 if x % 6 == 0 else .3, 1., False)], x / 4, .85 * v, atk=.006, rel=.05, vib=None)
        mid = k in (6, 7, 24, 25)
        s.hits('kick', k, [0, 2] if mid else [0, (1, .7), (2, .95), (3, .7)], 'D1', .85)
        if not mid:
            s.hits('clap', k, [1, 3], 1700, .6)
        for x in range(16):
            v = .55 if x % 4 == 2 else .35 if x % 2 == 0 else .22
            if x % 3 == 0 or x % 4 == 2:
                s.n('tl', k, x / 4, 'D5', .1, v, hum=2), s.n('tr', k, (15 - x) / 4, 'D5', .1, v, hum=2)
        if k % 2 == 0:
            for q in FIFTH[UNITS[k // 2]].split():
                s.p('pad', k, f'{q}/7.6', 0, .5, atk=.25, rel=.4, vib=None)


# ---- 六位角色的引用。每人：聲部、主句 q1 (兩小節)、答句 q2、伴奏型 comp；全部移到 D
#      來源：Music/B/tracks/b05、b07、b09、b08、b01、b02，分支 claude/hopeful-clarke-67qok5
S5 = dict(atk=.05, rel=.2, port=.06, vib=(16, 4.8, .35), scoop=.35)


def mozhu(p):
    ch = dict(mz_x=dict(inst='xiao', lv=-21, rev=.35, gm=77, breath=.14, edge=.5), mz_q=dict(inst='pluck', lv=-23.5, rev=.22, gm=107, body='qin', t60=2.4, bright=.55, damp=.45, nail=.12, beat=2))

    def q1(s, k):
        s.p('mz_x', k, 'E4/1 G4/1 ~A4/3 B4/1 ~A4/1.5', 0, .82, tr=10, **S5), s.seq('mz_q', k, 'E3/1.5 B3/1.5 A3/3', vel=.7, tr=-2)

    def q2(s, k):
        s.p('mz_x', k, 'G4/1 A4/1 ~E4/2.5 r/.5 G4/.5 ~E4/2', 0, .8, tr=10, **S5), s.seq('mz_q', k, 'G3/1 A3/1.5 B3/.5*.7 D4/2 B3/1*.7', vel=.7, tr=-2)

    def comp(s, k, v):
        for t in (0, 1.5, 3, 4.5, 6):
            s.n('mz_q', k, t, ('D3', 'A3', 'G3', 'C4', 'A3')[int(t / 1.5)], .8, v, choke=.25)
    return ch, q1, q2, comp


def shuangchan(p):
    ch = dict(sc_s=dict(inst='modal', lv=-22, rev=.35, gm=14, mode='stone', t60=1.1, click=.10, clickf=4200), sc_t=dict(inst='flag', lv=-22.5, rev=.4, gm=48, players=3, spread=.2, air=.05))
    F = dict(atk=.03, rel=.25, port=.012, vib=None, swell=.1, leg=.8)

    def jump(s, k, ts, v):
        for t, q in zip(ts, ('D5', 'F5', 'A5')):
            s.n('sc_s', k, t, q, .5, v, hum=1.2)

    def q1(s, k):
        s.p('sc_t', k, 'E5/4 D5/3.6', 0, .75, tr=5, **F), jump(s, k, (1.5, 2.5, 3.5), .75), jump(s, k + 1, (.5, 1.5, 3.5), .75)

    def q2(s, k):
        s.p('sc_t', k, 'G5/4 E5/3.6', 0, .75, tr=5, **F), jump(s, k, (1.5, 2, 3.5), .75), jump(s, k + 1, (.5, 2.5, 3.5), .75)

    def comp(s, k, v):
        for i, t in enumerate((.5, 1.5, 3.5, 4.5, 5.5, 7.5)):
            s.n('sc_s', k, t, ('A4', 'D5', 'C5')[i % 3], .4, v, hum=1.2)
    return ch, q1, q2, comp


def officer(p):
    ch = dict(of_s=dict(inst='bow', lv=-21.5, rev=.2, gm=42, body='cello', fc=1800, noise=.06), of_h=dict(inst='brass', lv=-26, rev=.55, gm=56, fc=1700, mute=.35))
    LV = dict(atk=.04, rel=.1, port=.05, vib=(16, 5., .3), swell=.1, leg=.6)

    def q1(s, k):
        s.p('of_s', k, 'C3/1.5 D3/.5*.8 Eb3/1 G2/1*.85', 0, .8, tr=14, **LV), s.p('of_s', k + 1, 'Eb3/2 G3/1 Bb3/1*.9', 0, .78, tr=2, **LV)

    def q2(s, k):
        s.p('of_s', k, 'G3/1.5 F3/.5*.8 Eb3/1 C3/1*.85', 0, .8, tr=2, **LV), s.p('of_h', k + 1, 'G4/.75 C5/.75', 1, .7, tr=2, atk=.03, rel=.35, port=.015, leg=.4)

    def comp(s, k, v):
        for i in range(16):
            if i % 4 != 1:
                s.p('of_s', k, [(pitch('D3') if i % 8 < 5 else pitch('A2'), .25, 1., False)], i / 2, v * (1 if i % 4 == 0 else .7), atk=.008, rel=.05, gate=.55, vib=None)
    return ch, q1, q2, comp


def raven(p):
    ch = dict(rv_w=dict(inst='pluck', lv=-23, rev=.2, gm=25, body='ruan', t60=.7, bright=.85, damp=.35, pos=.08, nail=.22, choke=.16), rv_v=dict(inst='bow', lv=-22, rev=.3, gm=40, body='violin', fc=2500, noise=.045))
    VN = dict(atk=.08, rel=.3, port=.06, vib=(18, 5.4, .4), swell=.15, leg=.88)
    W = ('D4', 'A4', 'C5', 'F4', 'A4')

    def wires(s, k, v):                                    # 每五個十六分重新起句
        for i in range(32):
            j = i % 5
            if j != 3 or (i // 5) % 3 == 2:
                s.n('rv_w', k, i / 4, W[j], .25, v * (1 if j == 0 else .55), hum=2)

    def q1(s, k):
        s.p('rv_v', k, 'D5/3 ~B5/4.5', 0, .8, **VN), wires(s, k, .5)

    def q2(s, k):
        s.p('rv_v', k, 'D5/3 F5/1 ~E5/3 C5/.7', 0, .78, **VN), wires(s, k, .5)
    return ch, q1, q2, wires


def nyx(p):
    ch = dict(ny_s=dict(inst='pluck', lv=-20.5, rev=.28, gm=28, body='ruan', t60=1.4, bright=.5, damp=.6, pos=.12, nail=.12, eq=(('pk', 700, 2, .8),)), ny_c=dict(inst='modal', lv=-24.5, rev=.4, gm=11, mode='copper', t60=2.6, soft=.008, click=.05))

    def q1(s, k):
        s.seq('ny_s', k, 'D3/1.5 A3/1 F3/1.5 E3/2.5 r/.5 A2/.5*.7 C3/.5*.8', vel=.85), s.seq('ny_s', k, 'D3/1.5 A3/1 F3/1.5 E3/2.5', vel=.5, tr=12), s.n('ny_c', k, 0, 'D3', 4, .6), s.n('ny_c', k + 1, 0, 'A3', 3, .5)

    def q2(s, k):
        s.seq('ny_s', k, 'D3/1.5 A3/1 F3/1.5 E3/1 D3/1.5*.8 r/.5 C3/1*.7', vel=.85), s.seq('ny_s', k, 'D3/1.5 A3/1 F3/1.5 E3/1', vel=.5, tr=12), s.n('ny_c', k, 0, 'D3', 4, .6), s.n('ny_c', k + 1, 2, 'F3', 2, .5)

    def comp(s, k, v):
        for t in (0, 1.5, 2.5, 4, 5.5, 7.5):
            s.n('ny_s', k, t, 'D3' if t in (0, 4) else 'A3', .4, v, choke=.2)
    return ch, q1, q2, comp


def cloak(p):
    ch = dict(ck_g=dict(inst='glass', lv=-24, rev=.45, gm=92, hair=.06, width=.2), ck_v=dict(inst='bow', lv=-21.5, rev=.3, gm=41, body='viola', fc=1600, noise=.13), ck_r=dict(inst='pluck', lv=-26, rev=.2, gm=45, body='viola', t60=.35, bright=.55, damp=.5, nail=.5, choke=.10))
    V = dict(atk=.08, rel=.2, port=.06, vib=(15, 5.3, .4), swell=.25)

    def both(s, k, q, b):
        s.p('ck_v', k, q, b, .8, tr=1, **V), s.p('ck_g', k, q, b, .6, tr=13, **{**V, 'atk': .2, 'vib': None})

    def q1(s, k):                                          # 從弱拍進、跨過重拍
        both(s, k, 'G#4/2.5 A4/.5*.8 F#4/.5*.8 ~E4/2.5', 1.5)

    def q2(s, k):
        both(s, k, 'E4/2.5 D#4/.5*.8 F#4/.5*.8 ~G#4/2.5', 1.5)

    def comp(s, k, v):
        for b in range(8):
            s.n('ck_r', k, b, ('D3', 'A3', 'F3')[b % 3], .3, v), s.n('ck_r', k, b + .5, ('A3', 'F3', 'D3')[b % 3], .2, v * .6), s.n('ck_r', k, b + .75, ('A3', 'F3', 'D3')[b % 3], .2, v * .75)
    return ch, q1, q2, comp


class Duel:
    BPM, LUFS, PLACE, STEMS, SECTIONS, REF, DIP, EQUAL, SPACE = BPM, LUFS, PLACE, STEMS, SECTIONS, REF, DIP, EQUAL, SPACE

    def __init__(t, ID, TITLE, KEY, A, B):
        t.ID, t.TITLE, t.KEY = ID, TITLE, KEY
        t.CH, t.P = dict(BASE), {}
        for side, stem, f, pan in (('A', 'left', A, -.55), ('B', 'right', B, .55)):
            ch, *t.P[side] = f(pan)
            for k, c in ch.items():
                t.CH[k] = Ch(stem, pan=pan, **c)

    def loop(t, s):
        base(s)
        for u, w in enumerate(PLAN):
            k = u * 2
            for side in 'AB':
                q1, q2, comp = t.P[side]
                if w and w[0] == side:
                    (q1 if w[1] == '1' else q2)(s, k)
                elif w or (side == 'A') == (u in (1, 12)):      # 對手說話時在旁輕輕應著；空格輪流留給一側
                    comp(s, k, .42 if w else .5)


TRACKS = [Duel('L03a', '墨竹對霜蟬', 'D 羽調式（D F G A C）', mozhu, shuangchan), Duel('L03b', '軍官對Raven', 'D 多利亞', officer, raven), Duel('L03c', 'Nyx對斗篷女', 'D 小調', nyx, cloak)]
