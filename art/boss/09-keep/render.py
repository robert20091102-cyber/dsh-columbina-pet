import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[46, 44], p=[23, 37], e=[[23, 9]]); SIZE = dict(Room=(46, 44), D=(16, 18), C=(36, 88), B=(42, 112), B2=(42, 112), A=(34, 98)); OFF = dict(Room=(0, 0), D=(15, 44), C=(5, 62), B=(2, 150), B2=(2, 150), A=(6, 262))
def gate(): slide('Pivot_DropGate', (0, 5.5, 0))
def boss(v): figure(v, 23, 9, hair='#b9a27c', body='#33373f', weapon=[((-.45, 1.1, .2), (-1.0, .5, 1.1), .025, '#c8d2d8'), ((.45, 1.1, .2), (1.0, .5, 1.1), .025, '#c8d2d8')])
def look(v, seg, o):
    if seg == 'B2': [v.light('AREA', (21 + o[0], 1.6, z + o[1]), (21 + o[0], -3, z + o[1] - .01), '#ffe2c4', 420, size=8, size_y=3, shape='RECTANGLE') for z in (86, 65, 47, 28)]
    if seg == 'C': [v.light('AREA', (x + o[0], 7.6, z + o[1]), (x + o[0], 0, z + o[1] - .01), '#ffe4c8', 520, size=6) for x in (8, 28) for z in (76, 56, 34)]
V_ = ('DropGate_Damaged', 'Rig_Cut_Upper', 'Rig_Cut_Lower', 'LiftDoor_Rail_Jammed')
main(dict(here=HERE, id='keep', OFF=OFF, SIZE=SIZE, fog=('#b7b4b4', 90, 560, .6), world=('#c2c9d4', '#8ea6c6', 1.35, '#86817e'), sun=((-60, 44, 26), '#ffdcb0', 4.0, .012), look=look, boss=boss, extra=('GateDamaged', 'RigCut'), room=dict(spec=F), hide_plan=(),
    views=dict(room_entry=dict(at=(23, 1.65, 37), to=(23, 6, 0), fov=64), room_reverse=dict(at=(44, 1.1, 17), to=(16, 2.4, 34), fov=66), room_south=dict(at=(23, 1.65, 6), to=(22, 5, 44), fov=66), room_west=dict(at=(30, 1.65, 26), to=(0, 3.2, 25), fov=62), room_lift=dict(at=(33, 1.65, 23), to=(47, 2.2, 17), fov=62), room_rescue=dict(at=(30, .55, 30), to=(46, 1.8, 35), fov=62), room_heavy=dict(at=(23, 2.15, 37), to=(23, 6, 0), fov=64)),
    sim=dict(sim_south=dict(at=(23, 1.65, 14), to=(23, 3.6, 44), fov=62, hide=V_), sim_cut=dict(at=(18, 1.65, 34), to=(29, 8, -8), fov=64, hide=('DropGate_Damaged', 'Rig_Load_Whole', 'LiftDoor_Rail_Jammed')), sim_damaged=dict(at=(21, 1.65, 32), to=(24, 2.6, 44), fov=62, hide=('DropGate_Intact', 'Rig_Cut_Upper', 'Rig_Cut_Lower')), sim_open=dict(at=(21, 1.65, 34), to=(23.6, 2.6, 50), fov=66, hide=('Story',) + V_, pre=gate)),
    segs=dict(A=dict(a_entry=((17, 1.65, 94), (17, 5, 40)), a_barrier=((14, 1.65, 66), (20, 4, 20)), a_service=((28.8, -.35, 70), (28, 1, 20)), a_gate=((17, 1.65, 26), (19, 5, -40))),
        B=dict(b_entry=((21, 1.65, 108), (20, 4, 56)), b_redoubt=((10, 4.65, 72), (18, 4.6, 40)), b_ring=((31, 1.65, 82), (33, 2.6, 40)), b_gate=((24, 1.65, 28), (21, 4.4, 0))),
        B2=dict(b2_entry=((21, 1.65, 109), (21, -.6, 60)), b2_belly=((21, -1.35, 80), (21, 0, 30)), b2_hole=((20, -1.35, 63), (21, 9, 20)), b2_out=((21, -1.35, 33), (21, 8, -60))),
        C=dict(c_entry=((18, 1.65, 84), (17, 3, 50)), c_alley=((17, 1.65, 68), (19, 3, 40)), c_line=((18, 3.15, 42), (19, 3.4, 0)), c_corner=((23, 3.0, 18), (16, 9, -50))),
        D=dict(d_entry=((8, 1.65, 16), (8, 5.4, -14), dict(pre=gate)), d_bell=((8.6, 1.65, 12.4), (-2, 1.9, 7.6)))),
    mob=dict(A=[('guard', 13.4, 0, 65), ('guard', 8, 0, 47.4), ('guard', 4.6, 0, 10.8), ('guard', 28.8, 0, 5.6)], B=[('x', 25.4, 0, 78), ('x', 34.6, 0, 40), ('guard', 24.4, 3, 57.6), ('guard', 9.4, 3, 46)], B2=[('x', 15, -3, 71), ('x', 27, -3, 52), ('guard', 13.4, -3, 41), ('guard', 21, -.92, 13.4)], C=[('guard', 9.6, 0, 69.6), ('guard', 26.4, 0, 57), ('x', 18, 1.5, 34), ('guard', 23.6, 1.1, 15.4)], D=[])))
