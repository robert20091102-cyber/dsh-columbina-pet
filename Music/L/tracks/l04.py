"""L04 小隊對三人組  106 BPM  G 多利亞。五音句 (小隊五人) 和三音句 (三人組) 互相切換。
護衛成功：抽掉 sharp 分軌；敵方接手：加入 low 分軌。兩者都不改和聲、不改調性，也都停在開放音程，不暗示誰贏。"""
from engine.score import Ch, pitch
ID, TITLE, PLACE = 'L04', '小隊對三人組', '演武場・小隊模擬戰'
BPM, KEY, LUFS = 106, 'G 多利亞', -20.5
STEMS = dict(drums='鼓組', bass='低音與和聲', five='五音句', three='三音句', sharp='尖銳層（護衛成功抽掉）', low='加掛低音（敵方接手加入）')
SECTIONS = [('loop', 32, True, 0)]
REF, DIP, EQUAL = ('loop', ('drums', 'bass', 'five', 'three', 'sharp')), ('drums', 'bass'), (('five', 'three'),)
MIXES = [('state_guarded', 'loop', dict(drums=0, bass=0, five=0, three=0), '護衛成功：抽掉尖銳層'), ('state_enemy_takeover', 'loop', dict(drums=0, bass=0, five=0, three=0, sharp=0, low=0), '敵方接手：加低音')]
DEFAULT_OFF = ('low',)
SPACE = dict(rt=1.3, bright=.55, pre=15, early=((16, .15), (33, .12), (58, .08)), seed=1204)
CH = dict(
    kick=Ch('drums', 'drum', -22.5, rev=.06, drum=36, t60=.32, drop=1.8, thud=.3),
    snare=Ch('drums', 'burst', -27, pan=.05, rev=.2, drum=38, bw=.8, t60=.15, atk=.001),
    tom=Ch('drums', 'drum', -27, pan=-.3, rev=.2, drum=45, t60=.3, drop=1.4, thud=.2),
    hat=Ch('drums', 'burst', -35, pan=.3, rev=.08, drum=42, bw=.5, t60=.05),
    bass=Ch('bass', 'bass', -21.5, rev=.04, gm=38, fc=500, sub=.55, eq=(('lp', 2000, 1),)),
    ep=Ch('bass', 'piano', -28, pan=.2, rev=.25, gm=4, hard=.3, t60=2.5),
    hrn=Ch('five', 'brass', -23, pan=-.38, rev=.35, gm=60, fc=1300, players=2, spread=.2),
    vla=Ch('five', 'bow', -23, pan=-.5, rev=.28, gm=41, body='viola', fc=1900, noise=.07, players=2, spread=.2),
    clar=Ch('three', 'bcl', -22.5, pan=.48, rev=.3, gm=71, fc=1100, breath=.06),
    ruan=Ch('three', 'pluck', -23.5, pan=.42, rev=.22, gm=105, body='ruan', t60=1., bright=.65, damp=.45, nail=.16),
    shr=Ch('sharp', 'bow', -27.5, pan=-.15, rev=.2, gm=44, body='violin', fc=3400, noise=.12, players=2, spread=.8, grit=.25),
    met=Ch('sharp', 'modal', -31, pan=.3, rev=.25, drum=56, mode='plate', t60=.25, click=.4, clickf=4200),
    sub=Ch('low', 'bow', -21.5, rev=.15, gm=43, body='bass', fc=700, noise=.05, players=2, spread=.3),
    syn=Ch('low', 'bass', -21, rev=.03, gm=39, fc=260, sub=.8, eq=(('lp', 900, 1),)),
)
ROOT = dict(G='G1', C='C2', F='F1', D='D2', B='Bb1')
VO = dict(G='G3 D4 F4 Bb4', C='G3 C4 E4 Bb4', F='F3 C4 G4 A4', D='F3 A3 D4 G4', B='F3 Bb3 D4 C5')
PROG = 'GGCC' 'GGFD' 'BBFF' 'GGCD' 'GGCC' 'BBFD' 'CCGG' 'FFDD'
# 五音句：前三音是共用動機的輪廓 (根–五–六)，後兩音轉走；每次恰好五個音
F1, F2, F3 = 'G4/1 D5/.5 E5/.5 C5/1 D5/1.6', 'F4/1 C5/.5 D5/.5 A4/1 G4/1.6', 'Bb4/.5 C5/.5 D5/1 F5/1 D5/1.6'
# 三音句：恰好三個音
T1, T2, T3 = 'Bb4/1.5 A4/.5*.85 D4/1.7', 'E4/1.5 G4/.5*.85 D4/1.7', 'A4/1 F4/1*.85 G4/1.7'
FV = dict(atk=.03, rel=.14, port=.035, vib=(14, 5.2, .35), leg=.6)
TV = dict(atk=.025, rel=.12, port=.03, vib=(12, 4.8, .4), leg=.6)


def five(s, k, q, v=.8):
    s.p('hrn', k, q, 0, v * .8, tr=-12, **FV), s.p('vla', k, q, 0, v, **FV)


def three(s, k, q, v=.8, b=0):
    s.p('clar', k, q, b, v, tr=-12, **TV), s.seq('ruan', k, q, b, v * .85)


def loop(s):
    s.arc((0, .95), (8, 1), (16, .93), (24, 1.04), (32, .95))
    s.mark(0, '兩小節輪流'), s.mark(8, '一小節輪流'), s.mark(16, '兩側分開'), s.mark(24, '緊接')
    for k, h in enumerate(PROG):
        r = ROOT[h]
        s.p('bass', k, f'{r}/.7 r/.3 {r}/.4*.6 {r}/.6*.8 r/.5 {r}/.4*.7 r/.1 {r}/.8*.75', 0, .85, atk=.008, rel=.06, vib=None)
        s.hits('kick', k, [0, (1.5, .6), (2, .85)] if k % 2 == 0 else [0, (2, .85), (2.75, .5)], 'G1', .85)
        s.hits('snare', k, [1, 3], 1400, .65)
        if k % 4 == 3:
            s.hits('tom', k, [(3, .6), (3.33, .7), (3.67, .85)] if k % 8 == 3 else [(2.5, .6), (3, .7), (3.5, .85)], 'G2', .8)
        for e in range(8):
            s.n('hat', k, e / 2, 7000, .1, .5 if e % 2 else .3)
        for t, v in ((.5, .5), (2.5, .42)):
            for q in VO[h].split()[1 if k % 2 else 0:]:
                s.n('ep', k, t, q, .8, v)
        # 尖銳層：高把位短弓與薄金屬，節奏跟著鼓，不自己成旋律
        a = VO[h].split()
        for e in range(16):
            if e % 4 in (2, 3) or (e + k) % 7 == 0:
                s.p('shr', k, [(pitch(a[2 if e % 8 < 4 else 1]) + 12, .25, 1., False)], e / 4, .7 if e % 4 == 2 else .5, atk=.006, rel=.04, gate=.5, vib=None)
        s.hits('met', k, [(1.5, .7), (3.5, .8)] if k % 2 else [(2.5, .7)], 'D6', .7)
        # 加掛低音：低弦長弓與次低音，只加重量
        s.p('sub', k, f'{r}/1.8 {r}/1.8', 0, .8, tr=12, atk=.04, rel=.1, vib=None)
        s.p('syn', k, f'{r}/.9 r/.6 {r}/.4 {r}/1.7', 0, .85, atk=.01, rel=.08, vib=None)
    # 0–7：各兩小節 (句一次、餘一小節)；8–15：每小節換手；16–23：一方長、一方只剩句尾；24–31：半小節疊接
    for k, w, q in ((0, 5, F1), (1, 5, F3), (2, 3, T2), (3, 3, T1), (4, 5, F1), (5, 5, F2), (6, 3, T1), (7, 3, T3),
                    (8, 5, F3), (9, 3, T1), (10, 5, F2), (11, 3, T3), (12, 5, F1), (13, 3, T1), (14, 5, F2), (15, 3, T3),
                    (16, 3, T1), (17, 3, T1), (18, 5, F1), (19, 5, F1), (20, 3, T1), (21, 3, T3), (22, 5, F2), (23, 5, F2),
                    (24, 5, F1), (25, 3, T2), (26, 5, F1), (27, 3, T1), (28, 5, F2), (29, 3, T3), (30, 5, F3), (31, 3, T3)):
        (five if w == 5 else three)(s, k, q, .82 if k >= 24 or k < 8 else .76)
