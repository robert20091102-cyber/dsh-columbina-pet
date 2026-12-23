import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[62, 58], p=[31, 50], e=[[31, 17]]); SIZE = dict(Room=(62, 58), D=(16, 18), C=(46, 94), B=(44, 112), B2=(44, 112), A=(36, 102)); OFF = dict(Room=(0, 0), D=(23, 58), C=(8, 76), B=(9, 170), B2=(9, 170), A=(13, 282))
def gate(): turn('Pivot_CeramicDoor_W', 'Z', -90); turn('Pivot_CeramicDoor_E', 'Z', 90)
def boss(v): figure(v, 31, 17, hair='#d8cbb0', body='#3b3140', weapon=[((.95 * math.cos(t), 1.75 + .95 * math.sin(t), -.35), (.95 * math.cos(t + .42), 1.75 + .95 * math.sin(t + .42), -.35), .035, '#d9b25e') for t in np.arange(0, 6.2, .52)])
def look(v, seg, o):
    if seg == 'B2': [v.light('AREA', (x + o[0], 1.2, z + o[1]), (x + o[0], -4, z + o[1] - .01), '#ffe9cf', 500, size=6) for x in (12, 32) for z in (72, 56, 40)]
    if seg == 'B': [v.light('AREA', (x + o[0], 9.0, z + o[1]), (x + o[0], 0, z + o[1] - .01), '#ffe9cf', 380, size=6) for x in (7.5, 40) for z in (90, 72, 54, 36, 18)]
    if seg == 'C': [v.light('AREA', (x + o[0], 5.4, z + o[1]), (x + o[0], 0, z + o[1] - .01), '#ffe9cf', 260, size=5) for x in (4.5, 41.5) for z in (80, 62, 44, 26, 10)]
    if seg in ('Room', 'Sim'): [v.light('AREA', (x, 14.6, z), (31 + (x - 31) * .7, 0, 29 + (z - 29) * .7), '#ffe6c6', 1500, size=7) for x, z in ((8, 29), (54, 29), (31, 6), (31, 52))]
main(dict(here=HERE, id='sundial', OFF=OFF, SIZE=SIZE, fog=('#c0b0b4', 110, 600, .55), world=('#d3cdd8', '#97a2c6', 1.25, '#8a7f86'), sun=((-44, 52, 34), '#ffe0b8', 4.0, .012), look=look, boss=boss, extra=('FurnaceOpen',), room=dict(spec=F), hide_plan=('Roof',),
    views=dict(room_entry=dict(at=(31, 1.65, 50), to=(31, 8.4, 0), fov=68), room_reverse=dict(at=(31, 1.65, 8), to=(32, 3.6, 58), fov=64), room_gnomon=dict(at=(40, 1.65, 40), to=(22, 21, 8), fov=74), room_west=dict(at=(42, 1.65, 36), to=(0, 4, 26), fov=64), room_east=dict(at=(24, 1.65, 30), to=(62, 4, 32), fov=64), room_console=dict(at=(26, 1.65, 6), to=(36, 2.2, -4), fov=62), room_rescue=dict(at=(50, .55, 42), to=(62, 2, 40), fov=62), room_heavy=dict(at=(31, 2.15, 50), to=(31, 8, 0), fov=68)),
    sim=dict(sim_south=dict(at=(29, 1.65, 28), to=(32, 3.8, 58), fov=60, hide=('FurnaceShroud_Open',)), sim_furnace=dict(at=(31, 1.65, 24), to=(31, 8.5, -20), fov=62, hide=('FurnaceShroud_Closed',)), sim_open=dict(at=(29, 1.65, 46), to=(31.6, 2.6, 64), fov=66, hide=('FurnaceShroud_Open', 'Story'), pre=gate)),
    segs=dict(A=dict(a_entry=((18, 1.65, 98), (18, 4.6, 50)), a_pavilion=((22, 4.15, 74), (10, 5, 60)), a_turn=((17, 4.15, 54), (22, 6, 20)), a_exit=((18, 4.0, 27), (19, 12, -60))),
        B=dict(b_entry=((22, 1.65, 108), (21, 4.4, 60)), b_upper=((8, 4.65, 72), (6, 5, 30)), b_low=((22, 1.65, 84), (28, 3.4, 50)), b_city=((9.6, 4.65, 56), (-6, 3.4, 48)), b_exit=((23, 1.65, 28), (24, 12, -60))),
        B2=dict(b2_entry=((22, 1.65, 109), (22, -.8, 64)), b2_arc=((13, -1.85, 74), (15, -1, 44)), b2_slot=((30, -1.85, 74), (26, 1.4, 44)), b2_exit=((22, .4, 26), (23, 12, -60))),
        C=dict(c_entry=((23, 1.65, 90), (23, 2.4, 40)), c_pool=((23, -.35, 54), (22, 1.6, 10)), c_west=((5, 1.65, 70), (7, 2.2, 20)), c_desks=((23, 1.65, 16), (21, 5, -20))),
        D=dict(d_entry=((8, 1.65, 16), (8, 4.4, -14), dict(pre=gate)), d_table=((9.4, 1.65, 13.4), (-2.6, 1.7, 8.6)), d_water=((6.4, 1.65, 13), (16, 1.8, 8.4)))),
    mob=dict(A=[('guard', 13, 2.24, 76), ('guard', 24, 2.5, 53), ('guard', 8.6, 2.5, 61), ('x', 28, 2.5, 39)], B=[('guard', 22.6, 0, 82), ('guard', 36.6, 0, 56), ('x', 22, 0, 32), ('guard', 7.4, 3, 48)], B2=[('x', 11, -3.5, 64), ('x', 32.6, -3.5, 54), ('x', 27, -1.57, 20), ('guard', 14, -3.5, 45)], C=[('guard', 21, -1.61, 63), ('guard', 4.6, 0, 36), ('x', 30.8, 0, 5.6), ('guard', 23, -2, 42)], D=[])))
