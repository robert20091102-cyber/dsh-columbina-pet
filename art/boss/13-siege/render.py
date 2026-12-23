import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
"""python render.py <Link1|Link2|Elbow|Look|Chain> [視角…]：Direct／Detour／Closed 三種路況用同一組門扇擺姿態。"""
ENV = {1: dict(fog=('#d3ccbe', 60, 420, .6), world=('#c6cfd6', '#86a0bd', 1.5, '#8b8a88'), sun=((-44, 60, 40), '#ffe6c2', 4.2, .015)), 2: dict(fog=('#dcb8a4', 60, 420, .55), world=('#e0c0ae', '#8f9cc8', 1.7, '#a0929a'), sun=((-70, 34, 20), '#ffcf9f', 4.2, .015))}
def up(*n):
    for q in n: slide(q, (0, 5.35, 0))
def pose(st): return {'Direct': ('Pivot_GateS', 'Pivot_GateN', 'Pivot_DoorDirect'), 'Detour': ('Pivot_GateS', 'Pivot_GateN', 'Pivot_DoorDetour'), 'Closed': ()}[st]
def stage(k, st, extra=()):
    e = ENV[k]; G_ = {f'siege_Link{k}.glb': (0, 0), **({f'siege_Link{k}_{st}.glb': (0, 0)} if st != 'Closed' else {}), **dict(extra)}; v = View(HERE, G_, e['fog']); v.world(*e['world']); s = e['sun']; v.light('SUN', s[0], (0, 0, 0), s[1], s[2], angle=s[3]); up(*pose(st)); L = [(3.3, 27), (3.3, 13), (12.6, 28), (12.6, 20), (12.6, 12), (8, 4.6), (8, 33.4)] if k == 1 else [(3.7, 24), (3.7, 12), (14.3, 24), (14.3, 12), (9, 32.4), (9, 4)]
    for x, z in L: v.light('AREA', (x, 5.6, z), (x, 0, z), '#fff0d8', 300 if abs(x - (8 if k == 1 else 9)) > 1 else 150, size=2.6)
    return v
a = sys.argv.pop(1); hide = ('Sky', 'Roof', 'PiersAndRoof', 'Landmark_KeepTowers', 'BridgeBelly', 'FarHills', 'YardGround')
if a in ('Link1', 'Link2'):
    k = int(a[-1]); W, D = ((16, 40), (18, 36))[k - 1]; want = sys.argv[1:]
    for st in ('Direct', 'Detour', 'Closed'):
        t = f'l{k}_{st.lower()}'; V_ = {f'{t}_entry': dict(at=(W / 2, 1.65, D - .9), to=(W / 2, 4.2, 0), fov=70), f'{t}_plan': dict(at=(W / 2, 60, D / 2), to=(W / 2, 0, D / 2), o=D * 1.12, w=900, h=1400, hide=hide)}
        if st == 'Direct': V_.update({1: dict(l1_direct_window=dict(at=(4.8, 2.65, 23.2), to=(-10, 5.2, 12), fov=62), l1_direct_ramp=dict(at=(3.2, 2.3, 28.4), to=(3.4, 2.4, 4), fov=62), l1_reverse=dict(at=(8, 1.65, 5), to=(9, 2.2, 40), fov=64), l1_neutral=dict(at=(W / 2, 1.65, D - .9), to=(W / 2, 2.4, 0), fov=64, neutral=1)), 2: dict(l2_direct_window=dict(at=(5.4, 1.65, 22.6), to=(-8, 3.2, 20.4), fov=74), l2_tower=dict(at=(2.7, 1.65, 21.75), to=(-42, 9, -.4), fov=56), l2_direct_lane=dict(at=(4, 1.65, 28.4), to=(3.8, 2.2, 2), fov=62), l2_reverse=dict(at=(9, 1.65, 4), to=(9, 2.2, 36), fov=64), l2_neutral=dict(at=(W / 2, 1.65, D - .9), to=(W / 2, 2.4, 0), fov=64, neutral=1))}[k])
        if st == 'Detour': V_[f'{t}_lane'] = dict(at=(12.8 if k == 1 else 14.4, 1.65, 30.6 if k == 1 else 27.8), to=(12.8 if k == 1 else 14.4, 1.4 if k == 1 else .6, 4), fov=62)
        if want and not any(q in V_ or q.startswith('near') for q in want): continue
        v = stage(k, st)
        if st == 'Direct': V_.update(near(v.roots[f'siege_Link{k}.glb'], f'l{k}'))
        E = (0, D); [v.char(n, x, z, y, face=(W / 2, 0)) for n, x, z, y in (((('rin', 6.6, 34.6, 0), ('bastion', 10.4, 34.2, 0)) if k == 1 else (('rin', 7.6, 31.4, 0), ('bastion', 11, 31, 0))) if st != 'Closed' else ())]; v.shoot(V_)
elif a == 'Elbow':
    for k in (1, 2): e = ENV[k]; v = View(HERE, {f'siege_Elbow{k}.glb': (0, 0)}, e['fog']); v.world(*e['world']); s = e['sun']; v.light('SUN', s[0], (0, 0, 0), s[1], s[2], angle=s[3]); [v.light('AREA', (x, 5.2, z), (x, 0, z), '#fff0d8', 240, size=2.4) for x, z in ((3, 7.1), (8.5, 7.1), (15, 4))]; v.shoot({f'elbow{k}_in': dict(at=(1.2, 1.65, 7.1), to=(16, 1.9, 6.2), fov=64)})
elif a == 'Look':
    e = ENV[2]; v = View(os.path.join(HERE, '..'), {'09-keep/keep_Room.glb': (0, 0), '13-siege/siege_LookBack.glb': (0, 0)}, ('#b7b4b4', 90, 560, .5)); v.world('#c2c9d4', '#8ea6c6', 1.35, '#86817e'); v.light('SUN', (-60, 44, 26), (0, 0, 0), '#ffdcb0', 4., angle=.012); v.shoot({'lookback': dict(at=(44.6, 1.75, 17), to=(-60, 9, -14), fov=46), 'lookback_far': dict(at=(44.6, 1.75, 17), to=(-127, 24, -66), fov=16)})
