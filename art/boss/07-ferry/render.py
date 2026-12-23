import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[48, 56], p=[24, 49], e=[[24, 10]]); SIZE = dict(Room=(48, 56), D=(16, 18), C=(38, 86), B=(32, 96), B2=(32, 96), A=(24, 84)); OFF = dict(Room=(0, 0), D=(16, 56), C=(5, 74), B=(8, 160), B2=(8, 160), A=(12, 256))
def gate(): [turn(f'Pivot_WindDoor_{n}{k}', 'Z', d) for n, k, d in (('W', 1, -90), ('W', 2, 180), ('E', 1, 90), ('E', 2, -180))]
def boss(v): figure(v, 24, 10, hair='#f0f3f5', body='#dfe4e8', weapon=[((.4, 1.1, .3), (.9, 1.7, 1.1), .03, '#cfe3ec')])
def look(v, seg, o):
    L = lambda x, y, z, c, w, s: v.light('AREA', (x + o[0], y, z + o[1]), (x + o[0], y - 5, z + o[1] - .01), c, w, size=s)
    if seg == 'B': [L(23, 2.9, z, '#ffd9a8', 300, 4) for z in (72, 60, 47, 35, 23)]; [v.light('AREA', (14.5 + o[0], 2.4, z + o[1]), (24 + o[0], -1.5, z + o[1]), '#c9d8e2', 260, size=4) for z in (60.5, 47.5, 34.5)]
    if seg == 'B2': [L(16, 3.6, z, '#ffd9a8', 330, 4) for z in (84, 75, 68)]
main(dict(here=HERE, id='ferry', OFF=OFF, SIZE=SIZE, fog=('#8d9ba3', 60, 420, .6), world=('#a9b8c1', '#74899a', .78, '#5e6264'), extra=('RopesCut',), sun=((22, 60, 34), '#f3e4cf', 4.0, .02), look=look, boss=boss, room=dict(spec=F), hide_plan=(),
    views=dict(room_entry=dict(at=(24, 1.65, 49), to=(24, 5.4, 0), fov=62), room_air=dict(at=(4, 1.0, 44), to=(26, 11, 22), fov=66), room_reverse=dict(at=(24, 1.65, 4), to=(22, 2.6, 56), fov=64), room_west=dict(at=(30, 1.65, 40), to=(-10, 5, 12), fov=62), room_ferry=dict(at=(12, 1.65, 40), to=(-8, .6, 46), fov=62), room_rescue=dict(at=(34, .55, 26), to=(48, 1.4, 17), fov=62), room_heavy=dict(at=(24, 2.15, 49), to=(24, 5.4, 0), fov=62)),
    sim=dict(sim_south=dict(at=(24, 1.65, 16), to=(24, 3, 56), fov=62, hide=('Ropes_Cut',)), sim_cut=dict(at=(30, 1.65, 44), to=(6, 9, 8), fov=66, hide=('Ropes_Taut',)), sim_open=dict(at=(21, 1.65, 46), to=(25, 2.4, 58), fov=66, hide=('Story', 'Ropes_Cut'), pre=gate), sim_ferry=dict(at=(9, 1.65, 43), to=(-4, 1, 45.4), fov=62, hide=('Story', 'Ropes_Cut'), pre=lambda: turn('Pivot_FerryDoor', 'Z', -100))),
    segs=dict(A=dict(a_entry=((12, 1.65, 81), (12, 3, 30)), a_split=((12, 1.65, 66), (15, 3.4, 20)), a_gale=((21, 3.65, 33), (-40, 4, 16)), a_lower=((5.6, 1.65, 58), (5.4, 2, 10))),
        B=dict(b_entry=((16, 1.65, 93), (14, 2.6, 50)), b_gallery=((5, 1.65, 70), (7, 2.6, 20)), b_cave=((23, -.35, 68), (22, 1.0, 20)), b_window=((24, -.35, 50.6), (6, 1.0, 46))),
        B2=dict(b2_entry=((16, 1.65, 94), (16, -.6, 50)), b2_bed=((16, -1.35, 63), (15, 3, 10)), b2_split=((26.6, -1.35, 57), (18, 1, 20)), b2_ramp=((16, -1.35, 31), (12, 9, -60))),
        C=dict(c_entry=((19, 1.65, 83), (24, 4.4, 50)), c_deck=((26, 4.15, 53.6), (-20, 3, 44)), c_turn=((8, 4.15, 46), (9, 3, 0)), c_last=((22, 1.65, 28), (10, 2, 4))),
        D=dict(d_entry=((8, 1.65, 16.4), (8, 4.0, -10), dict(pre=gate)), d_lamp=((9, 1.65, 12.6), (-6, 2.6, 2)))),
    mob=dict(A=[('x', 18.4, 2, 37), ('x', 5.4, 0, 27), ('guard', 18.6, 1.4, 20.6)], B=[('x', 24, -2, 30.4), ('guard', 6.4, 0, 60), ('x', 4.4, 0, 34)], B2=[('x', 16, -3, 52), ('x', 27.6, -3, 46), ('guard', 27.4, -2.4, 27.6), ('x', 16, -.36, 8.4)], C=[('guard', 12, 2.5, 50.4), ('guard', 27, 0, 26), ('x', 6.4, 0, 6.6)], D=[])))
