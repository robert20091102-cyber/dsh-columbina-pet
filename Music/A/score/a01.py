"""A01 天還沒亮：72 BPM、4/4、G 大調，7 小節＋尾音；第 8 小節第 1 拍（sample 1120000）= A02 第 1 小節第 1 拍。
敲床頭是畫面／現場音效，音樂不模擬敲擊，只在它之後才進來。另拆成三個翻頁段落。"""
from engine.core import *
BEAT = 40000
CUES = [(1, 1, '黑畫面；四個「來活了！」文字框（音樂留白）'), (2, 1.5, 'Bastion 慢半拍敲到床頭（現場音效）'), (2, 3, '木琴接話 → 段落 S1 起點'), (3, 1, '兩顆不太合拍的電鋼琴音接住笑意'), (6, 1, '「……接了」文字框確認 → 段落 S3 起點'), (7, 1, '低音落定 G'), (8, 1, '交給 A02 第 1 小節第 1 拍')]
ek = dict(room={'room': -10, 'shop': -19}, eqs=[('pk', 330, -2.5, .8), ('pk', 230, -2.5, .7), ('pk', 1900, 2, .7)], legato=1.12)
def mar(n, g=-2, h=.022): return Part(n, Smp('mar', bright=3200, ring=60), pan=-.3, gain=g, vel=.55, room={'room': -11, 'shop': -17}, human=(h, .12))
def answer(o=0):
    m = mar('mallet'); x = Part('xylo_top', Smp('xyl', bright=3000, ring=60), pan=-.12, gain=-12, vel=.35, room={'room': -10, 'shop': -14}, human=(.02, .1))
    m.seq(2+o, "r:2 E4:.5!.8 G4:.5 B4:1 | r:2 A4:.5 G4:.5!.8 E4:.5!.7 D4:.5!.8 | r:.5 G4:.5 G4:.25!.6 B4:.75 r:2 | D4:1 A4:.5!.9 B4:.5!.8 r:2")
    x.seq(3+o, "r:3 E5:.5 D5:.5!.7 | r:1.25 B5:.75 r:2")
    e = Part('ep_pair', EP(age=9), pan=.2, gain=-3, vel=.5, human=(.004, .05), **ek)      # 兩顆音刻意一早一晚、一高一低
    e.add(o*4+8.09, 'B4', 1.6, .52, 10).add(o*4+8.27, 'D5', 1.3, .46, -12).add(o*4+14.1, 'A4', 1.7, .48, 9).add(o*4+14.31, 'F#4', 1.4, .42, -11)
    b = Part('ep_low', EP(age=4.5), pan=-.16, gain=-7, vel=.42, roll=.014, **ek)
    b.seq(3+o, "r:.5 C3+G3:3!.8 r:.5 | r:2 D3+A3:2!.8 | r:1 E3+G3+B3:3!.8"); return [m, x, e, b]
def accept(o=0):
    b = Part('ep_land', EP(age=4.5), pan=-.16, gain=-3.5, vel=.48, roll=.016, **ek).seq(6+o, "C3+G3+E4:2!.7 D3+A3+D4:2!.65 | G2+D3+A3+B3:4")
    l = Part('low_land', Smp('cbp', ring=60, rel=.6, bright=2600), pan=.04, gain=-8, vel=.55, room={'room': -13}, eqs=[('pk', 175, 3, .8)]).seq(6+o, "r:2 D2:2!.7 | G1:4")
    a = Part('arco_land', Smp('cb', 1, atk=.25, rel=.8, bright=1800, shape=.4), pan=.04, gain=-14, vel=.4, room={'room': -12}).add((6+o)*4, 'G1', 3.6)
    p = Part('pluck_land', Pluck(soft=1.25, bright=.95), pan=.22, gain=-7, vel=.5, room={'room': -13}, legato=1.6).seq(7+o, "r:2 D4:.5!.8 G4:1.5!.7"); return [b, l, a, p]
def hold():
    """段落 S2：文字框停著時的 4 小節循環，比短句更疏，可任意停留。"""
    b = Part('hold_ep', EP(age=4.5), pan=-.16, gain=-6, vel=.38, roll=.014, **ek).seq(1, "C3+G3+B3:4 | r:2 D4:1!.7 E4:1!.7 | E3+G3+D4:4 | r:3 B3:1!.7")
    return [b, mar('hold_mallet', -11).seq(1, "r:4 | r:4 | r:2 G4:.5!.7 E4:1.5!.6 | r:4")]
MASTER = {'A01_S1_answer': (-19.7, 'A01_S1_answer'), 'A01_S3_accept': (-20, 'A01_S3_accept'), 'A01': (-19, 'A01_opening'), 'A01_S2_hold': (-24, 'A01_S2_hold')}
def builds():
    A = Song('A01', BEAT, 7, loop=False, tail=3.); yield A, {'answer': answer(), 'accept': accept()}, {'A01_opening': ['answer', 'accept']}
    for k, ps, o, bars in (('A01_S1_answer', answer(), 6, 3.5), ('A01_S3_accept', accept(), 20, 2)):   # 翻頁段落：檔案起點就是觸發點
        for q in ps:
            for e in q.ev: e['beat'] -= o
        yield Song(k, BEAT, bars, loop=False, tail=3.), {'seg': ps}, {k: ['seg']}
    H = Song('A01_S2_hold', BEAT, 4); yield H, {'hold': hold()}, {'A01_S2_hold': ['hold']}
