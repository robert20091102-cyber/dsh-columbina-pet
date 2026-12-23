import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[60, 46], p=[30, 39], e=[[31, 9]]); SIZE = dict(Room=(60, 46), D=(16, 18), C=(36, 80), B=(40, 112), B2=(40, 112), A=(28, 104)); OFF = dict(Room=(0, 0), D=(22, 46), C=(12, 64), B=(10, 144), B2=(10, 144), A=(16, 256))
def gate(): slide('Pivot_SteelGate_W', (-3.3, 0, 0)); slide('Pivot_SteelGate_E', (3.3, 0, 0))
def boss(v): figure(v, 31, 9, hair='#d9dde2', body='#2a2f3a', weapon=[((.4, 1.0, .2), (.7, .5, 1.6), .03, '#bfd3e6')])
def look(v, seg, o): pass
def three(): pass
CUT = ('Door_Cut_Upper', 'Door_Cut_Lower', 'EmptyBay_Panel')
main(dict(here=HERE, id='weigh', OFF=OFF, SIZE=SIZE, fog=('#d3ccbe', 70, 520, .62), world=('#c9ccc8', '#a7aeb0', .85, '#8a8277'), sun=((-44, 60, 40), '#ffe9c8', 3.9, .015), look=look, boss=boss, extra=('DoorCut', 'EmptyBay'), room=dict(spec=F), hide_plan=(),
    views=dict(room_entry=dict(at=(30, 1.65, 39), to=(30, 6, 0), fov=62), room_reverse=dict(at=(51, 1.65, 37), to=(24, 2.0, 12), fov=64), room_truck=dict(at=(16, 1.65, 12), to=(12, 1.9, -3), fov=62), room_south=dict(at=(31, 1.65, 6), to=(30, 3, 46), fov=64), room_west=dict(at=(44, 1.65, 30), to=(4, 3, 20), fov=62), room_rescue=dict(at=(44, .55, 20), to=(48, 1.4, 0), fov=62), room_heavy=dict(at=(30, 2.15, 39), to=(30, 6, 0), fov=62)),
    sim=dict(sim_south=dict(at=(30, 1.65, 14), to=(30, 3, 46), fov=62, hide=CUT), sim_cut=dict(at=(15, 1.65, 7), to=(12, 1.7, -3), fov=62, hide=('Door_Intact', 'EmptyBay_Panel')), sim_bay=dict(at=(22, 1.65, 14), to=(12, 1.4, -2), fov=62, hide=('EscortTruck', 'Door_Cut_Upper', 'Door_Cut_Lower', 'Story')), sim_open=dict(at=(28, 1.65, 37), to=(30.6, 2.2, 50), fov=66, hide=('Story',) + CUT, pre=gate)),
    segs=dict(A=dict(a_entry=((14, 1.65, 101), (17, 3, 50)), a_viaduct=((20, 1.65, 80), (52, 10, 46)), a_inner=((9, 3.05, 62), (9, 2.4, 20)), a_outer=((23, 1.65, 58), (21, 1.6, 10))),
        B=dict(b_entry=((20, 1.65, 109), (20, 2.4, 60)), b_upper=((12, 4.65, 68), (30, 4, 30)), b_lower=((24.4, -1.35, 65.6), (11, -1.2, 42)), b_exit=((31, 3.6, 26), (22, 6, -60))),
        B2=dict(b2_entry=((20, 1.65, 109), (20, -.6, 60)), b2_pit=((21, -.35, 74), (19, .6, 20)), b2_bay=((17, -.35, 66), (27.6, -1.0, 56)), b2_lane=((34.6, -.35, 86), (34.6, -.4, 30))),
        C=dict(c_entry=((18, 1.65, 77), (17, 3.6, 30)), c_scale=((15, 1.65, 60), (10, 2.4, 20)), c_side=((31, .45, 58), (30, 1, 10)), c_last=((18, 1.65, 22), (18, 5, -40))),
        D=dict(d_entry=((8, 1.65, 16.4), (8, 3.6, -10), dict(pre=gate)), d_slit=((11.4, 1.65, 13.4), (5.6, 1.75, .4)))),
    mob=dict(A=[('x', 22.6, 0, 45.4), ('x', 22, 0, 23.6), ('guard', 8, 0, 6.4)], B=[('x', 26.9, 3, 46), ('guard', 28.2, -3, 68), ('guard', 9, -2.5, 34), ('guard', 13.1, -3, 46)], B2=[('x', 28.6, -2, 72.4), ('x', 28.6, -2, 43.4), ('x', 20, -.84, 14)], C=[('x', 31, -1.2, 45), ('x', 30.6, -1.2, 27), ('guard', 9.4, 0, 20.6)], D=[])))
