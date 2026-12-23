"""F05 墨竹／茶山引水閘・聽竹別院：竹影逆行。96 BPM E 羽調式 (E G A B D)。
空氣＝霧（低笙抹淡遠方）；異物＝影子（倒序的古琴尾音、固定缺一個音的低阮）。全部音都在五聲內，和 B05 任一低音都相容。"""
from engine.score import Ch
ID, DIR, TITLE, PLACE = 'F05', 'F05_墨竹_竹影逆行', '竹影逆行', '墨竹／茶山引水閘・聽竹別院'
BPM, KEY, BASE = 96, 'E 羽調式（E G A B D）', 'B05'
BASE_LUFS = -19
HARM = (2, ['E A E B E G A E', 'G D A E A D B E', 'E G A E G D A E', 'E A B E G A D E'])
PENTA = 'E G A B D'
SPACE = dict(rt=2.2, bright=.45, pre=24, early=((17, .16), (38, .13), (59, .08)), seed=1505)
DUCK = dict(air=[('field', 2600, -3, 1.2), ('theme', 700, -2, 1.)], con=[('pulse', 165, -2, .9), ('theme', 330, -1.5, .8)])
STOP = '霧與影同時退乾淨，最後只剩一記原來的竹節 E5。'
CH = dict(
    mist=Ch('air_thin', 'bow', -37, rev=.3, gm=None),
    shengL=Ch('air_thin', 'reed', -36, rev=.7, body='sheng', fc=500, width=.7, beat=.7, eq=(('lp', 1600, 1),)),
    shengD=Ch('air_dense', 'reed', -32, rev=.6, body='sheng', fc=650, width=.8, beat=.9, eq=(('lp', 1900, 1),)),
    veil=Ch('air_dense', 'airband', -35, rev=.6, bw=50, width=1.),
    qrev=Ch('con_thin', 'pluck', -32, rev=.5, pan=-.4, body='qin', harm=2, t60=2.2, bright=.45, damp=.5, nail=0.),
    ruan=Ch('con_dense', 'pluck', -30, rev=.3, pan=.42, body='ruan', t60=1.5, bright=.40, damp=.6, nail=.08),
    qrev2=Ch('con_dense', 'pluck', -33, rev=.7, pan=.5, body='qin', t60=2.0, bright=.4, damp=.6, nail=0.),
    shade=Ch('con_dense', 'flag', -37, rev=.8, pan=-.5, air=.14, players=2, spread=.2),
    knot=Ch('con_thin', 'modal', -31, rev=.4, pan=.12, drum=76, mode='bamboo', t60=.16, click=.2, clickf=1800),
)
# 低阮八拍型：第六個位置 (第 5 拍) 應該有音，永遠沒有
PAT = ((0, 'E2', .8), (1.5, 'B2', .55), (2.5, 'E3', .6), (3.5, 'B2', .5), (6, 'A2', .6), (7, 'B2', .5))


def loop(s):
    s.mark(0, '每四小節兩個倒序尾音'), s.mark(6, '兩小節全空')
    s.bed('mist', [(260, .5, 1., 3), (620, .5, .5, 4), (1500, .6, .18, 5)], depth=.6)
    for k in range(0, 16, 4):
        s.p('shengL', k, 'E3/15', .3, .6, atk=2.6, rel=2.4, vib=None, swell=.5)
        s.p('shengL', k, 'B3/11', 2.5, .45, atk=2.6, rel=2.4, vib=None, swell=.5)
        for q, t, d in (('E3', 0, 14), ('A3', 1.5, 8), ('B3', 6, 8), ('D4', 9, 5)):
            s.p('shengD', k, f'{q}/{d}', t, .6, atk=2.4, rel=2.2, vib=None, swell=.5)
        s.p('veil', k + 1, ('E4/5', 'B4/5', 'A4/5', 'E4/6')[k // 4], 1, .65, atk=1.6, rel=2., vib=None, swell=.6)
    for k, a, b in ((0, 'B4', 'E4'), (4, 'A4', 'E4'), (8, 'E5', 'B4'), (12, 'D5', 'A4')):
        s.n('qrev', k + 1, 2.5, a, 2, .75, rev=True), s.n('qrev', k + 3, 1., b, 2, .7, rev=True)
    for i in range(8):
        if i in (3, 7):                      # 影子的空白
            continue
        for t, q, v in PAT:
            if i in (2, 5) and t > 5:
                continue
            s.n('ruan', i * 2, t, q, 1, v)
    for k, t, q in ((2, 3.5, 'E4'), (5, 1.5, 'G4'), (10, 2.5, 'D4'), (13, .5, 'B3')):
        s.n('qrev2', k, t, q, 2, .7, rev=True)
    for k, m in ((1, 'B5/1 ~A5/1 ~E5/2.5'), (8, 'E5/1 ~A5/1 ~G5/2'), (12, 'D6/1 ~B5/1 ~A5/2.5')):   # 簫的回句 G–A–E 倒著走
        s.p('shade', k, m, 2, .55, atk=.7, rel=1.3, vib=None, swell=.4)


def enter(s):
    s.n('qrev', 0, 2, 'B4', 2, .7, rev=True), s.n('qrev', 1, 1.5, 'E4', 2, .75, rev=True)
    s.p('shengL', 0, 'E3/7', .2, .55, atk=2.2, rel=1.4, vib=None), s.n('ruan', 1, 0, 'E2', 1, .6), s.n('ruan', 1, 1.5, 'B2', 1, .4)


def exit(s):
    s.mark(1, '清明：只剩原來的竹節')
    s.p('shengL', 0, 'E3/3', 0, .5, atk=.05, rel=.9, vib=None, cresc=(1, .3)), s.n('qrev', 0, 2.5, 'E4', 2, .65, rev=True)
    s.n('knot', 1, 2, 'E5', .2, .7)
