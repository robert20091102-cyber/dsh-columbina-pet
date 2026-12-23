"""L02 試招  72 BPM  D 大調五聲 (D E F♯ A B)。很少的鍵盤與玻璃弦。
沒有強下拍、沒有段落起點感；播放位置不跟試招時間軸走。無鼓版直接拿掉鼓分軌並降 4 dB。"""
from engine.score import Ch
ID, TITLE, PLACE = 'L02', '試招', '試招與動作檢查'
BPM, KEY, LUFS = 72, 'D 大調五聲', -24
STEMS = dict(keys='鍵盤', glass='玻璃弦', drums='輕鼓（安靜版關）')
SECTIONS = [('loop', 24, True, 0)]
REF, DIP = ('loop', tuple(STEMS)), ('keys', 'drums')
MIXES = [('quiet_nodrum', 'loop', dict(keys=-4, glass=-4), '安靜無鼓版')]
SPACE = dict(rt=2.2, bright=.5, pre=24, early=((21, .12), (43, .09), (71, .06)), seed=1202)
CH = dict(
    key=Ch('keys', 'piano', -23, pan=-.28, rev=.45, gm=0, hard=.2, t60=6., rel=.3),
    lam=Ch('keys', 'modal', -31, pan=.42, rev=.5, gm=10, mode='lamella', t60=1.8, click=.03, soft=.004),
    hi=Ch('glass', 'glass', -28.5, pan=.32, rev=.6, gm=92, hair=.05, width=.5),
    lo=Ch('glass', 'flag', -28, pan=-.4, rev=.5, gm=49, players=3, spread=.4, air=.06),
    dr=Ch('drums', 'drum', -28, rev=.2, drum=41, t60=.4, drop=1.4, thud=.12),
    br=Ch('drums', 'burst', -33, pan=.2, rev=.3, drum=39, bw=.7, t60=.18, atk=.03),
)
GL = dict(atk=1.1, rel=1.4, port=.2, vib=None, swell=.35)
#          每兩小節：玻璃兩聲部、鍵盤零星幾音
BARS = [('A4', 'D3', ((0.5, 'D4', .55), (3, 'A4', .4), (5.5, 'E5', .35))), ('B4', 'E3', ((1.5, 'B3', .5), (4, 'F#4', .4))), ('F#4', 'B2', ((.5, 'B3', .5), (2.5, 'D4', .4), (6, 'A4', .35))),
        ('E4', 'A2', ((1, 'E4', .45), (4.5, 'B4', .4))), ('A4', 'G2', ((.5, 'G3', .5), (3.5, 'B3', .4), (5, 'D4', .35), (6.5, 'A4', .3))), ('B4', 'D3', ((2, 'F#4', .45), (5.5, 'E4', .35))),
        ('D5', 'B2', ((.5, 'B3', .5), (3, 'F#4', .4), (6.5, 'D5', .3))), ('E5', 'E3', ((1.5, 'B3', .45), (4, 'E4', .4))), ('A4', 'G2', ((1, 'D4', .5), (3.5, 'B4', .35))),
        ('F#4', 'D3', ((.5, 'A3', .45), (2.5, 'E4', .4), (5.5, 'F#4', .35))), ('E4', 'A2', ((2, 'B3', .4), (5, 'E4', .35))), ('F#4', 'D3', ((1.5, 'A3', .45), (6, 'B4', .3)))]


def loop(s):
    for i, (a, b, ks) in enumerate(BARS):
        k = i * 2
        s.p('hi', k, f'{a}/7', .5 if i % 2 else 0, .55, **GL), s.p('lo', k, f'{b}/7.5', 0, .55, tr=12, **GL)
        for t, q, v in ks:
            s.n('key', k, t, q, 2.5, v, hum=9)
        s.n('key', k, ks[0][0] + .02, b, 3.5, .32, hum=9)
        if i % 3 == 1:
            s.n('lam', k, 5.75, a, 1, .4), s.n('lam', k, 6.5, 'E5', 1, .3)
        for t, v in ((0, .45), (2.5, .28), (4, .4), (7, .25)):
            s.n('dr', k, t, 'D2', .4, v)
        for t in (1, 3, 5, 7):
            s.n('br', k, t, 1300, .2, .4 if t % 4 == 1 else .3)
