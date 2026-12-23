"""A12 離線回來：72 BPM、G 大調；第 1–8 小節引入（電鋼琴停在 A02 開頭那句 D–A–B，由木管接走），第 9–16 小節三種結尾擇一，第 17 小節（sample 2560000）接任一基地版本的第 1、9、17、25 小節。"""
from engine.core import *; from score.base import ww
BEAT = 40000; ek = dict(room={'room': -10, 'shop': -19}, eqs=[('pk', 230, -2.5, .7), ('pk', 1900, 2, .7)], legato=1.12)
def epp(n, g=0, v=.55): return Part(n, EP(age=4.5), pan=-.16, gain=g, vel=v, roll=.014, **ek)
def intro(night=False):
    e = epp('intro_ep', -1 if not night else -4, .55 if not night else .4).seq(1, "D4:1 A4:.5 B4:1 r:1.5" if not night else "D4:1 A4:.5 B4:1 r:1.5"); l = epp('intro_ep_low', -6, .42).seq(1, "r:4 | r:4 | r:1 F#2+D3+A3:3 | r:4 | E2+B2+G3:4 | r:2 D3+B3:2!.7 | C3+G3+B3:4 | r:4")
    if night: return [e, l, ww('cl', 'intro_clar').seq(3, "r:2 D4:2!.7 | A3:3!.7 r:1").seq(6, "r:1 G3:1!.7 E3:2!.7")]
    c = ww('cl', 'intro_clar').seq(2, "r:2.5 D4:.5!.7 A4:.5!.8 B4:.5!.9 | A4:1.5 F#4:.5 E4:1 D4:1 | A3:2 r:2"); f = ww('fl', 'intro_flute').seq(4, "r:2 A4:1!.8 B4:1 | D5:1.5 B4:.5 G4:2 | r:4 | r:2 G4:.5!.8 B4:.5 D5:1 | E5:2.5 r:1.5"); b = ww('bn', 'intro_bassoon').seq(6, "r:.5 E3:.5!.8 G3:.5 B3:.5 A3:1 G3:1 | E3:2 r:2")
    p = Part('intro_pluck', Pluck(soft=1.25, bright=.95), pan=.22, gain=-7, vel=.5, room={'room': -13}, legato=1.6).seq(5, "r:4 | r:2.5 B3:.5!.8 D4:1 | r:1 G3:.5 E4:.5 r:2 | r:2 C3:.5!.8 G3:.5 B3:1"); return [e, l, c, f, b, p]
def end(kind):
    if kind == 'normal':
        return [epp('end_ep').seq(9, "r:.5 D4:.5 G4:.5 A4:.5 B4:2 | r:1 A4:.5 B4:.5 D5:2 | A4:1.5 F#4:.5 E4:2 | r:4 | G4:1.5 B4:.5 A4:2 | r:1 G4:.5 E4:.5 D4:2 | E4:1 G4:1 B4:2 | r:4"), epp('end_ep_low', -6, .42).seq(9, "G2+D3+B3:4 | r:4 | F#2+D3+A3:4 | r:2 A2+D4:2!.7 | E2+B2+G3:4 | r:4 | C3+G3+B3:4 | r:2.5 G3+D4:1.5!.6"),
         Part('end_pluck2', Smp('harp', bright=4200, ring=1.6, rel=.25), pan=.6, gain=-6, vel=.5, room={'room': -11, 'shop': -14}).seq(9, "r:4 | r:3 D4:.5!.8 G4:.5 | r:4 | r:1.5 A3:.5 D4:.5 F#4:1.5 | r:4 | r:3 B3:.5!.8 E4:.5 | r:4 | r:1 G3:.5 E4:.5 G4:2!.8"),
         ww('fl', 'end_flute').seq(12, "r:2 D5:1 E5:1!.8 | D5:2 r:2"), ww('bn', 'end_bassoon').seq(9, "G2:3 r:1 | r:4 | D3:3 r:1 | r:4 | E3:2 r:2 | r:4 | r:2 G3:1 E3:1 | G3:3!.8 r:1"), Part('end_bass', Smp('cbp', ring=60, rel=.4, bright=2600), gain=-8, vel=.55, room={'room': -14}).seq(9, "G1:4 | r:2 D2:2!.7 | F#1:4 | r:2 D2:2!.7 | E1:4 | r:2 B1:2!.7 | C2:4 | r:3 D2:1!.7")]
    if kind == 'halt':   # 停工：節拍收掉，問句停在 A
        return [epp('end_ep', -1, .45).seq(9, "r:1 D4:1!.8 B3:2 | r:4 | r:1 E4:1!.8 D4:2 | r:4 | r:2 B3:1!.8 D4:1 | r:4 | E4:3!.8 r:1 | r:4"), epp('end_ep_low', -6, .38).seq(9, "G2+D3:4 | r:4 | F#2+A2:4 | r:4 | E2+B2:4 | r:4 | C3+G3:4 | r:4"), Part('end_low_bow', Smp('cb', 1, atk=.8, rel=1.4, bright=1500, shape=.5), pan=.05, gain=-9, vel=.38, room={'room': -11, 'shop': -10}).seq(9, "G1:4 | r:4 | F#1:4 | r:4 | E1:4 | r:4 | C2:4 | r:4"), ww('cl', 'end_clar').seq(14, "r:2 G3:1!.8 B3:1!.8 | A3:3!.7 r:1")]
    if kind == 'repair':   # 機體尚在修復：不等距的軟木點，和維修架同一種長氣
        m = Part('end_mallet', Smp('mar', bright=1900, ring=60), pan=.42, gain=-7, vel=.42, room={'room': -9, 'shop': -14}).seq(9, "D3:1 r:1.5 B3:.5!.7 r:1 | r:3 D3:1!.7 | r:1 D3:1 r:2 | A3:1!.8 r:3 | r:.5 E3:1 r:2.5 | r:2 G3:1!.8 r:1 | E3:1 r:1.5 G3:.5!.7 r:1 | r:3 G3:1!.6")
        a = Part('end_longair', Smp('clar', 1, atk=.35, rel=.55, bright=3200, shape=.55), pan=-.38, gain=-5, vel=.42, room={'room': -10, 'shop': -14}).seq(9, "D3:3.5 r:.5 | B3:3.2 r:.8 | D3:3.5 r:.5 | A3:3.2 r:.8 | E3:3.5 r:.5 | G3:3.2 r:.8 | E3:3.5 r:.5 | G3:3.2 r:.8")
        return [m, a, epp('end_ep', -3, .45).seq(10, "r:1 A4:1!.8 G4:2!.8 | r:4 | r:2 D4:1!.8 E4:1!.8 | r:4 | r:1 B4:.5!.7 A4:.5!.7 G4:2!.7 | r:4 | r:4"), epp('end_ep_low', -7, .4).seq(9, "G2+D3+B3:4 | r:4 | F#2+D3+A3:4 | r:4 | E2+B2+G3:4 | r:4 | C3+G3+B3:4 | r:4")]
    return [epp('end_ep', -4, .4).seq(9, "G2+D3+B3:4 | r:2 D4:2!.7 | F#2+D3+A3:4 | r:4 | E2+B2+G3:4 | r:2 B3:2!.7 | C3+G3:4 | r:4")]
MASTER = {'A12': (-19, 'A12_return_delivered')}
def build():
    return Song('A12', BEAT, 16, loop=False, tail=4.), {'intro': intro(), 'end_delivered': end('normal'), 'end_halted': end('halt'), 'end_repairing': end('repair'), 'night_intro': intro(True), 'night_end': end('night')}, {'A12_return_delivered': ['intro', 'end_delivered'], 'A12_return_halted': ['intro', 'end_halted'], 'A12_return_repairing': ['intro', 'end_repairing'], 'A12_night': ['night_intro', 'night_end']}
