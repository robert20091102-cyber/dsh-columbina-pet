"""A07 共感連結值守室：72 BPM、4/4、G 大調、16 小節；和弦與 A02 同鐘（Gadd9｜D/F♯｜Em7｜Cmaj7 各兩小節 ×2）。
A＝連線前（暖、近、乾）；B＝面罩合上（同一組和弦變成遠端脈衝），A／B 同起點同長度可在任一點切換；另有無節拍接縫。"""
from engine.core import *; from score.base import ch
BEAT = 40000
V = {'Gadd9': ('G2', 'D3', 'A3', 'B3'), 'D/F#': ('F#2', 'D3', 'A3', 'E4'), 'Em7': ('E2', 'D3', 'G3', 'B3'), 'Cmaj7': ('C3', 'G3', 'B3', 'E4')}
class NoisePart(Part):
    def __init__(s, name, bands, gain, sub=3, depth=.25, **k): super().__init__(name, One('wclick', '.'), gain=gain, **k); s.bands, s.sub, s.depth, s.w = bands, sub, depth, None
    def buf(s, L):
        t = np.arange(L)/L*2*np.pi; return airnoise(L, s.bands, s.name)*(1-s.depth*np.cos(t*s.sub)*.6-s.depth*np.cos(t*2+1)*.4)[:, None].astype('f4')*(1 if s.w is None else s.w[:L, None].astype('f4'))
_sp = Song.part
def _part(s, p): return s.space(p, p.buf(s.L)) if isinstance(p, NoisePart) else _sp(s, p)
Song.part = _part
def vent(name, far=False, gain=-16):
    b = [(98, 14, -2), (147, 18, -4), (196, 22, -8), (294, 26, -12)] if not far else [(196, 20, -3), (294, 26, -4), (588, 30, -10), (1180, 9, -20)]
    return NoisePart(name, b, gain, room={'room': -12} if not far else {'dry': -6, 'hall': -4})
class Pulse:
    """遠端機械脈衝：把和弦音做成圓潤的短共振（基音＋非整數殼體分音），不用方波、不似警報。"""
    def note(s, n, dur, vel, r, cents=0., gliss=None):
        N = int(.42*SR); t = np.arange(N)/SR; f = hz(n)
        y = np.exp(-t/.13)*np.sin(2*np.pi*f*t)+.38*np.exp(-t/.07)*np.sin(2*np.pi*2*f*t)+.16*np.exp(-t/.035)*np.sin(2*np.pi*f*3.93*t)+.1*np.exp(-t/.02)*np.sin(2*np.pi*f*6.7*t)
        y *= env(N, 260, 2400, N-2400)*vel*.3; return np.stack([y, y], 1).astype('f4')
ek = dict(room={'room': -13}, eqs=[('pk', 330, -2.5, .8), ('pk', 230, -2.5, .7), ('pk', 1900, 2, .7)], legato=1.12)
def A(night=False):
    e = Part('near_ep', EP(age=4.5), pan=-.16, gain=0 if not night else -3, vel=.48 if not night else .36, roll=.016, **ek)
    n = Part('neighbour_ep', EP(age=6, bright=.6), pan=-.62, gain=-9, vel=.34, room={'room': -7}, eqs=[('lp', 2200)], legato=1.1)   # 有人坐在隔壁：同一型琴，隔著牆
    c = Part('near_cb', Smp('cbv', 1, atk=.14, rel=.4, bright=2300, shape=.3), pan=.12, gain=-5, vel=.45, room={'room': -15}, eqs=[('hp', 34), ('pk', 180, 2, .8)], human=(.012, .05))
    M = """r:2 D4:1!.8 A4:1 | r:4 | r:1 F#4:1.5!.8 E4:1.5!.7 | r:4 | r:2 B3:1!.8 G4:1 | r:2 A4:.5!.7 G4:1.5!.7 | r:1 E4:1 D4:2!.8 | r:4
| r:.5 D4:.5 A4:1 B4:2!.8 | r:4 | r:2 A4:1!.8 F#4:1!.7 | E4:3!.6 r:1 | r:.5 B3:.5 G4:1 A4:2!.8 | r:4 | r:2 G4:1!.8 E4:1!.7 | D4:3!.6 r:1""".split('|')
    N = """r:4 | r:1 B4:.5 A4:1.5 r:1 | r:4 | r:1.5 A4:.5 D4:1.5 r:.5 | r:4 | r:4 | r:4 | r:1 G4:.5 B4:1.5 r:1 | r:4 | r:2 D4:.5 B3:1.5 | r:4 | r:4 | r:4 | r:1.5 E4:.5 G4:1.5 r:.5 | r:4 | r:4""".split('|')
    B1 = {'Gadd9': ('G1', 'D2'), 'D/F#': ('F#1', 'D2'), 'Em7': ('E1', 'B1'), 'Cmaj7': ('C2', 'G1')}
    for b in range(1, 17):
        v = V[ch(b)]
        if b % 2: e.seq(b, f"{'+'.join(v)}:3.6!.8 r:.4")
        elif not night: e.seq(b, f"r:1.5 {v[2]}+{v[3]}:2.2!.6 r:.3")
        if not (night and b % 4 in (0, 2, 3)): e.seq(b, M[b-1])
        if not night: n.seq(b, N[b-1])
        if b % 2: c.add((b-1)*4, B1[ch(b)][0], 5); 
        elif not night: c.add((b-1)*4+2, B1[ch(b)][1], 1.9, .38)
    return {'A_vent': [vent('vent_near')], 'A_bass': [c], 'A_ep': [e], **({} if night else {'A_neighbour': [n]})}
def Bst():
    p = Part('link_pulse', Pulse(), pan=.0, gain=-3, vel=.5, room={'dry': -3, 'hall': -7}, eqs=[('hp', 180), ('lp', 3600)], human=(.0015, .05))
    q = Part('link_echo', Pulse(), pan=.7, gain=-13, vel=.4, room={'dry': -9, 'far': -2}, eqs=[('hp', 300), ('lp', 2600)], human=(.0015, .05))
    d = Part('link_low', Smp('cb', 1, atk=.5, rel=.9, bright=900, shape=.35), pan=0, gain=-9, vel=.35, room={'dry': -4, 'hall': -7}, eqs=[('hp', 34)])
    # 八分脈衝的重音 3+3+2，和弦音輪流出現；音高集合與 A 版同小節相同
    for b in range(1, 17):
        v = V[ch(b)]; o = (b-1)*4
        for k in range(8):
            if b % 4 == 0 and k in (5, 7): continue
            if k in (0, 3, 6): p.add(o+k/2, [v[1], v[2]] if k else [v[1], v[3]], .4, .56 if k == 0 else .46); q.add(o+k/2+.75, v[3], .4, .4)
            else: p.add(o+k/2, v[2 if k % 2 else 3], .4, .24)
        if b % 2: d.add(o, v[0] if P(v[0]) < 45 else 'C2', 7.4)
    return {'B_vent': [vent('vent_far', True, -17)], 'B_pulse': [p, q], 'B_low': [d]}
def seam(into):
    """無節拍接縫 8 秒：開頭／結尾都是 G–D 五度定音噪音。連線：近的琴音散開成遠端共振；拔線：殘響收乾，近琴一個音。"""
    a = NoisePart('seam_vent_near', [(98, 14, -2), (147, 18, -4), (196, 22, -8)], -15, room={'room': -12}); f = NoisePart('seam_vent_far', [(196, 20, -3), (294, 26, -4), (588, 30, -10)], -15, room={'dry': -6, 'hall': -4})
    L = int(8*SR); u = np.clip((np.arange(L)/L-.15)/.7, 0, 1); u = u if into else 1-u
    fd = np.minimum(1, np.minimum(np.arange(L), L-np.arange(L))/2400)
    a.w = np.cos(u*np.pi/2)*fd; f.w = np.sin(u*np.pi/2)*fd
    n = Part('seam_near_ep', EP(age=4.5), pan=-.16, gain=-3, vel=.42, roll=.03, **ek); h = Part('seam_far_harp', Smp('harp', bright=3000, ring=60), pan=.4, gain=-9, vel=.35, room={'dry': -10, 'far': 0}, human=(.05, .1)); c = Part('seam_low', Smp('cb', 1, atk=1.2, rel=1.5, bright=1000, shape=.4), gain=-9, vel=.35, room={'dry': -3, 'hall': -8})
    if into: n.add(.6, ['G2', 'D3', 'A3'], 4, .42); [h.add(t, k, 4) for t, k in ((3.1, 'D5'), (4.4, 'A5'), (6.2, 'D6'))]; c.add(3.2, 'G1', 5)
    else: [h.add(t, k, 3) for t, k in ((.3, 'D6'), (1.4, 'A5'))]; c.add(0, 'G1', 3); n.add(5.3, ['G2', 'D3', 'B3'], 4, .4)
    return [a, f, n, h, c]
MASTER = {'A07': (-19, 'A07_A_before-link'), 'A07_seam_in': (-22, 'A07_seam_in'), 'A07_seam_out': (-22, 'A07_seam_out')}
def builds():
    a = A(); b = Bst(); n = {'N'+k[1:]: v for k, v in A(True).items()}
    yield Song('A07', BEAT, 16), {**a, **b, **n}, {'A07_A_before-link': list(a), 'A07_B_linked': list(b), 'A07_night': list(n)}
    for i in (1, 0): k = 'A07_seam_'+('in' if i else 'out'); s = Song(k, SR, 8, bpb=1, loop=False); yield s, {'seam': seam(i)}, {k: ['seam']}
