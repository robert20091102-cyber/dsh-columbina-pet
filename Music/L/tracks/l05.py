"""L05 模擬重試  128 BPM  D。伴奏 (拍點＋和聲踏板) 永遠不停；旋律兩軌輪流：上一段收掉、下一小節換另一段進。
和聲固定在 D 踏板與開放五度，所以任何一小節切入都合。收尾短句 (tail) 與切入提示 (enter) 是一次性檔案。規則見 retry.py。"""
from engine.score import Ch, pitch
ID, TITLE, PLACE = 'L05', '模擬重試', '演武場・按重開'
BPM, KEY, LUFS = 128, 'D（開放五度踏板，多利亞音階）', -20.5
STEMS = dict(pulse='拍點', bass='低音與踏板', mel_a='旋律甲', mel_b='旋律乙')
SECTIONS = [('loop', 16, True, 0), ('tail_a', 1, False, 2.), ('tail_b', 1, False, 2.), ('enter', 1, False, 1.5)]
REF, DIP, EQUAL = ('loop', ('pulse', 'bass', 'mel_a')), ('pulse', 'bass'), ()
MIXES = [('with_a', 'loop', dict(pulse=0, bass=0, mel_a=0), '伴奏＋旋律甲'), ('with_b', 'loop', dict(pulse=0, bass=0, mel_b=0), '伴奏＋旋律乙'), ('bed', 'loop', dict(pulse=0, bass=0), '只有伴奏')]
NO_FULL_MIX = True
SPACE = dict(rt=1.2, bright=.55, pre=14, early=((15, .15), (31, .11), (53, .07)), seed=1205)
CH = dict(
    kick=Ch('pulse', 'drum', -22.5, rev=.06, drum=36, t60=.3, drop=1.9, thud=.3),
    clap=Ch('pulse', 'burst', -28, rev=.22, drum=39, bw=.7, t60=.12, atk=.002),
    wood=Ch('pulse', 'modal', -30, pan=.35, rev=.2, drum=76, mode='wood', t60=.1, click=.3),
    hat=Ch('pulse', 'burst', -35, pan=-.35, rev=.08, drum=42, bw=.5, t60=.05),
    bass=Ch('bass', 'bass', -21, rev=.04, gm=38, fc=520, sub=.55, eq=(('lp', 2000, 1),)),
    pad=Ch('bass', 'bow', -29, rev=.35, gm=48, body='cello', fc=900, noise=.05, players=4, spread=.8),
    ma=Ch('mel_a', 'pluck', -21.5, pan=-.4, rev=.28, gm=105, body='ruan', t60=1.2, bright=.65, damp=.45, nail=.14),
    ma2=Ch('mel_a', 'bow', -23.5, pan=-.45, rev=.3, gm=41, body='viola', fc=1800, noise=.08),
    mb=Ch('mel_b', 'modal', -19.5, pan=.4, rev=.3, gm=12, mode='lamella', t60=1.1, click=.08),
    mb2=Ch('mel_b', 'bcl', -21, pan=.45, rev=.3, gm=71, fc=1200, breath=.06),
)
L = dict(atk=.04, rel=.12, port=.04, vib=(14, 5, .4), leg=.65)
A = ['D4/1 A4/.5*.8 B4/.5*.85 G4/1 A4/1', 'r/.5 C5/.5 B4/.5*.8 A4/.5*.8 E4/1.5 r/.5', 'D4/1 A4/.5*.8 C5/.5*.85 B4/1 G4/1', 'A4/1.5 G4/.5*.8 E4/1.5 r/.5']
B = ['A4/.5 r/.5 G4/.5*.8 E4/.5*.8 F4/1 A4/1', 'D5/1.5 C5/.5*.8 A4/1.5 r/.5', 'A4/.5 r/.5 G4/.5*.8 F4/.5*.8 E4/1 G4/1', 'A4/1 E4/.5*.8 G4/.5*.8 D4/1.5 r/.5']


def loop(s):
    for k in range(16):
        s.p('bass', k, 'D2/.45 r/.3 D2/.3*.7 A2/.4*.8 r/.35 A2/.3*.6 D2/.4*.9 r/.5 D2/.3*.6 r/.2 C2/.4*.7', 0, .85, atk=.006, rel=.05, vib=None)
        s.hits('kick', k, [0, (1, .7), (2, .95), (3, .7)], 'D1', .85), s.hits('clap', k, [1, 3], 1700, .6)
        for i in range(16):
            if i % 4 != 0:
                s.n('hat', k, i / 4, 7400, .1, .5 if i % 4 == 2 else .28, hum=2)
        s.hits('wood', k, [(.75, .6), (1.5, .8), (2.75, .6), (3.5, .7)], 'D5', .6)
        if k % 2 == 0:
            for q in ('D3', 'A3'):
                s.p('pad', k, f'{q}/7.6', 0, .5, atk=.25, rel=.4, vib=None)
        j = k % 4
        v = .85 if k < 8 else .8
        s.seq('ma', k, A[j], 0, v), s.seq('mb', k, B[j], 0, v)
        if k >= 8:
            s.p('ma2', k, A[j], 0, .7, tr=-12, **L), s.p('mb2', k, B[j], 0, .7, tr=-12, **L)
        elif j in (1, 3):
            s.p('ma2', k, 'E4/1.5', 2, .6, tr=-12, **L), s.p('mb2', k, ('A4' if j == 1 else 'D4') + '/1.5', 2, .6, tr=-12, **L)


def tail_a(s):
    s.seq('ma', 0, 'A4/.5 E4/.5*.8 D4/1*.7', 0, .75), s.p('ma2', 0, 'A4/.5 E4/.5*.8 ~D4/1*.7', 0, .6, tr=-12, **L)


def tail_b(s):
    s.seq('mb', 0, 'G4/.5 A4/.5*.8 D4/1*.7', 0, .75), s.p('mb2', 0, 'G4/.5 A4/.5*.8 ~D4/1*.7', 0, .6, tr=-12, **L)


def enter(s):
    s.n('kick', 0, 0, 'D1', .5, .5), s.n('clap', 0, 0, 1700, .1, .5), s.n('wood', 0, 0, 'D5', .1, .7), s.n('wood', 0, .25, 'A5', .1, .5)
    s.p('pad', 0, 'D3/1.5', 0, .7, atk=.03, rel=.3, vib=None), s.p('pad', 0, 'A3/1.5', 0, .7, atk=.03, rel=.3, vib=None)
