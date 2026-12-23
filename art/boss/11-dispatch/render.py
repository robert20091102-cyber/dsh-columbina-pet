import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[76, 64], p=[38, 56], e=[[38, 10]]); SIZE = dict(Room=(76, 64), D=(16, 18), C=(48, 100), B=(44, 120), B2=(44, 120), A=(34, 106)); OFF = dict(Room=(0, 0), D=(30, 64), C=(14, 82), B=(16, 182), B2=(16, 182), A=(21, 302))
def gate(): [slide(f'Pivot_RailGate_{k}', (0, -2.74, 0)) for k in range(1, 6)]
def boss(v): figure(v, 38, 10, hair='#e4e2de', body='#3d3743', weapon=[((s * .25, 1.55, -.25), (s * a, b, -.6), .07, '#7a5f9a') for s in (-1, 1) for a, b in ((2.6, 3.0), (3.0, 1.9), (2.2, .9))] + [((.45, 1.1, .2), (1.0, .5, 1.1), .03, '#b5483f')])
def look(v, seg, o):
    if seg == 'B2': [v.light('AREA', (22 + o[0], 2.0, z + o[1]), (22 + o[0], -4, z + o[1] - .01), '#f3efe0', 1000, size=9, size_y=4, shape='RECTANGLE') for z in (86, 66, 46, 32)]
main(dict(here=HERE, id='dispatch', OFF=OFF, SIZE=SIZE, fog=('#c3ced1', 110, 560, .55), world=('#c9d4d8', '#90a5b2', .95, '#79756a'), sun=((-52, 50, 34), '#fff2de', 3.9, .012), look=look, boss=boss, room=dict(spec=F), hide_plan=(),
    views=dict(room_entry=dict(at=(38, 1.65, 56), to=(38, 7.5, 0), fov=68), room_reverse=dict(at=(71, 1.65, 50), to=(20, 6, 10), fov=68), room_south=dict(at=(38, 1.65, 6), to=(40, 4, 64), fov=66), room_west=dict(at=(46, 1.65, 34), to=(0, 4, 26), fov=64), room_east=dict(at=(44, 1.65, 40), to=(80, 3, 44), fov=62), room_rescue=dict(at=(61, .55, 53), to=(76, 2, 50), fov=62), room_heavy=dict(at=(38, 2.15, 56), to=(38, 7, 0), fov=68)),
    sim=dict(sim_south=dict(at=(36, 1.65, 36), to=(38, 3, 64), fov=58), sim_departed=dict(at=(56, 1.65, 40), to=(86, 3, 27), fov=62, hide=('LastCar_Leaves',)), sim_open=dict(at=(36, 1.65, 53), to=(38.6, 2.4, 70), fov=66, hide=('Story',), pre=gate)),
    segs=dict(A=dict(a_entry=((17, 1.65, 102), (17, 3, 50)), a_window=((9.8, .62, 97), (2, 1.0, 88)), a_canopy=((19, 1.65, 84), (22, 3, 50)), a_crest=((17, 3.65, 30), (17, 9, -40))),
        B=dict(b_entry=((22, 1.65, 116), (20, 4, 60)), b_upper=((12, 5.15, 74), (30, 6, 36)), b_lower=((32, -.8, 76), (18, 0, 40)), b_exit=((34, 3.6, 26), (30, 10, -60))),
        B2=dict(b2_entry=((22, 1.65, 117), (22, -.6, 70)), b2_window=((27, -1.85, 84), (38, 1, 60)), b2_split=((22, -1.85, 72), (18, -1, 40)), b2_exit=((22, -.9, 30), (24, 10, -60))),
        C=dict(c_entry=((24, 1.65, 96), (24, 4, 40)), c_boxes=((25, 3.05, 72), (24, 4, 30)), c_canopy=((22, 1.65, 33), (25, 8, -20)), c_exit=((24, 1.65, 12), (24, 9, -50))),
        D=dict(d_entry=((8, 1.65, 16), (8, 4.4, -14), dict(pre=gate)), d_desk=((9, 1.65, 13.6), (-2, 1.8, 8.4)))),
    mob=dict(A=[('guard', 18.6, 0, 82), ('guard', 20.6, 0, 56), ('guard', 28.4, 1.05, 57), ('x', 17, 1.03, 15)], B=[('guard', 12, 3.5, 71), ('guard', 31.4, 3.5, 47), ('x', 10, -1.2, 24), ('guard', 34, 2.1, 28)], B2=[('x', 27, -3.5, 80), ('x', 32, -3.5, 54), ('guard', 13.4, -2.3, 60), ('guard', 24, -1.36, 18)], C=[('x', 20, 1.4, 72), ('x', 31, 1.2, 48), ('guard', 31, 0, 12.4), ('guard', 21, .46, 40.6)], D=[])))
