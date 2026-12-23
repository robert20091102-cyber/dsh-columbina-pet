import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[60, 48], p=[30, 41], e=[[30, 8]]); SIZE = dict(Room=(60, 48), D=(16, 18), C=(44, 80), B=(40, 102), B2=(40, 102), A=(38, 94)); OFF = dict(Room=(0, 0), D=(22, 48), C=(8, 66), B=(10, 146), B2=(10, 146), A=(11, 248))
def gate(): slide('Pivot_WaterGate_W', (-3.2, 0, 0)); slide('Pivot_WaterGate_E', (3.2, 0, 0))
def ferry(): turn('Pivot_FerryDoor_L', 'Z', -95); turn('Pivot_FerryDoor_R', 'Z', 95)
def look(v, seg, o):
    if seg == 'B2': [v.light('AREA', (20 + o[0], 6.4, z + o[1]), (20 + o[0], -3, z + o[1] - .01), '#eef0ea', 1500, size=5, size_y=3, shape='RECTANGLE') for z in (28.5, 43.5, 58.5, 73.5)]; [v.light('POINT', (36 + o[0], .0, z + o[1]), (36, 0, 0), '#ffdfb0', 190) for z in (45, 57)]
def boss(v): figure(v, 30, 8, hair='#5fb79a', body='#e2e2da', weapon=[((.5, .5, .4), (1.4, 1.5, 1.0), .03, '#6b6353'), ((1.4, 1.5, 1.0), (1.75, 1.95, 1.2), .05, '#7fd0b4')])
main(dict(here=HERE, id='river', OFF=OFF, SIZE=SIZE, fog=('#dbe0dc', 60, 460, .62), world=('#dfe3e0', '#86a9bd', .85, '#a39c8c'), sun=((44, 52, 40), '#ffe9c8', 4.6, .012), look=look, boss=boss, room=dict(spec=F), hide_plan=(),
    views=dict(room_entry=dict(at=(30, 1.65, 41), to=(30, 4.6, 0), fov=62), room_reverse=dict(at=(56, 1.65, 41), to=(10, 1.6, 22), fov=62), room_east=dict(at=(22, 1.65, 34), to=(60, 1.2, 20), fov=62), room_west=dict(at=(5, 1.65, 12), to=(-20, -5.5, 30), fov=62), room_south=dict(at=(30, 1.65, 9), to=(30, 2.4, 48), fov=62), room_rescue=dict(at=(44, .55, 31), to=(56, 1.4, 42), fov=62), room_heavy=dict(at=(30, 2.15, 41), to=(30, 4.6, 0), fov=62)),
    sim=dict(sim_south=dict(at=(30, 1.65, 12), to=(30, 2.6, 48), fov=62), sim_open=dict(at=(27, 1.65, 40), to=(31, 2.2, 50), fov=66, hide=('Story',), pre=gate), sim_ferry=dict(at=(49, 1.65, 37), to=(58, 1.2, 46), fov=62, hide=('Story',), pre=ferry)),
    segs=dict(A=dict(a_entry=((19, 1.65, 90), (21, 1.2, 40)), a_trough=((25, .15, 66), (18, 1.8, 20)), a_shoal=((36, .15, 40), (34, 6, -60)), a_jetty=((3, 1.65, 70), (9, .6, 30))),
        B=dict(b_entry=((19, 1.65, 98), (18, 3, 50)), b_quay=((13, 3.65, 60), (15, 3.4, 10)), b_low=((32, 1.65, 58), (32, 2, 10)), b_bridge=((30.5, 1.65, 53), (14, 2.4, 44))),
        B2=dict(b2_entry=((20, 1.65, 99), (20, 0, 60)), b2_vault=((18, -1.35, 66), (21, -.2, 20)), b2_bypass=((36, -1.35, 60), (35.6, -1.6, 40)), b2_exit=((19, -1.35, 30), (21, 4, -30))),
        C=dict(c_entry=((22, 1.65, 77), (22, 4, 40)), c_gate=((20, 3.65, 54), (25, 5, 38)), c_fan=((30, 1.65, 18), (18, 3.4, 44)), c_out=((22, 3.65, 39), (22, 6, -60))),
        D=dict(d_entry=((8, 1.65, 16.4), (8, 4.6, -10), dict(pre=gate)), d_portal=((3, 1.65, 11.6), (20, 1.4, 5)))),
    mob=dict(A=[('guard', 18.6, -1.5, 41.4), ('guard', 23.6, -1.5, 46), ('guard', 4.4, 0, 22)], B=[('guard', 9, 2, 62), ('guard', 12.6, 2, 36), ('x', 33, 0, 21.4)], B2=[('x', 20, -3, 52), ('guard', 13.4, -3, 44.6), ('guard', 35.8, -3, 50), ('guard', 24.4, -.36, 8.4)], C=[('guard', 14.6, 2, 37.6), ('guard', 33, 0, 25), ('guard', 40.4, 0, 7.4), ('x', 25, 2, 40.4)], D=[])))
