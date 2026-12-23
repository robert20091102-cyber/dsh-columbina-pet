"""10 救援三件｜繩盤立放用的收尾姿勢。python build_rescue_stowed.py → rescue_TowReel_StrapEnd_Stowed.glb、rescue_TowReel_Stowed.blend。
只含帶頭一件：帶子由出帶口向外繞一小圈，掛鉤扣在右下方的連桿上。原點與父座標和原 TowReel_StrapEnd 相同，立放時顯示這件、隱藏原件即可。"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
from stage import *; import meshkit
meshkit.SCALE[0] = .15; st = Stage(__file__, 'rescue_TowReel_Stowed'); IV, R, BL, S, B, W, X, F, Y = 'P_Ivory', 'P_Rubber', 'P_Clip', 'P_Steel', 'P_Bright', 'P_Web', 'P_Black', 'P_Foam', 'P_Yellow'
procs({IV: ('#d9d2be', .42, dict(edge=.45, wear='#f0ecdf', primer='#c9c1ab', grime=.3, streak=.05, var=.07)), BL: ('#2f6fa8', .38, dict(edge=.45, wear='#8fb4d1', primer='#4b83b3', grime=.2, streak=0)), W: ('#c8bfa6', .92, dict(edge=.3, wear='#ded7c4', primer='#b5ac93', grime=.35, streak=0)), F: ('#33383a', .97, dict(edge=.2, wear='#474d4f', primer='#383e40', grime=.15, streak=0)), 'P_Tape': ('#b9b39c', .6, dict(edge=.6, wear='#8f8a77', primer='#a7a08a', grime=.35, streak=0))}); st.flats(); D = math.radians
CY = -.176   # 線盤軸心高度，同 build_rescue.py
def tail():
    """帶頭：原點在出帶口；掛鉤套住 338 度的連桿（局部 x .019、y .0434）。"""
    g = G(); a = np.linspace(D(-160), D(0), 9); P = [(0., 0.), (.0085, -.0006)] + [(.0215 + .0115 * math.cos(q), -.006 + .0115 * math.sin(q)) for q in a] + [(.033, .006)]; n = []
    for i in range(len(P)): u = V((*P[min(i + 1, len(P) - 1)], 0)) - V((*P[max(i - 1, 0)], 0)); u.normalize(); n.append((-u.y, u.x))
    g.loft([[(x + m[0] * h, y + m[1] * h, z) for z, h in ((-.024, 0), (.024, 0), (.024, .0022), (-.024, .0022))] for (x, y), m in zip(P, n)], W)
    g.box((.0285, .003, -.026), (.0355, .019, .026), S, .0015); [g.box((.0355, .006 + i * .0045, -.018), (.0362, .0075 + i * .0045, .018), Y, .0002) for i in range(3)]
    b = np.linspace(0, D(235), 15); g.sweep([(.0325, .019, 0), (.0329, .028, 0)] + [(.0175 + .0155 * math.cos(q), .038 + .0155 * math.sin(q), 0) for q in b], [.004, .0042] + [.0042] * 11 + [.0036, .003, .0024, .0016], B, 10); return g
R_ = place('TowReel_Stowed', None, st.col); T = st.put(tail(), 'TowReel_StrapEnd_Stowed', R_, (.121, CY - .1, 0), 32); st.atlas('Stowed', [T]); st.export('rescue_TowReel_StrapEnd_Stowed.glb', [R_]); st.finish()
