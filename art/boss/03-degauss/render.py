import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[46, 42], p=[23, 35], e=[[22, 7]]); SIZE = dict(Room=(46, 42), D=(16, 18), C=(32, 78), B=(36, 88), B2=(36, 88), A=(30, 92)); OFF = dict(Room=(0, 0), D=(15, 42), C=(7, 60), B=(5, 138), B2=(5, 138), A=(8, 226))
def look(v, seg, o):
    """室內補光：只在預覽。冷白頂燈、天窗散光。"""
    A = lambda x, y, z, e, sx, sy, c='#dbe6ee', to=0: v.light('AREA', (x + o[0], y, z + o[1]), (x + o[0], to, z + o[1] - .01), c, e, size=sx, size_y=sy, shape='RECTANGLE')
    if seg == 'Room': A(8, 12.6, 20, 1350, 10, 30); A(38, 12.6, 22, 1350, 10, 30); A(23, 13.2, 12, 1500, 5.6, 22, '#f1e6d4')
    if seg == 'Seal': A(23, 5.4, 45, 140, 5, 2)
    if seg == 'D': A(8, 5.4, 9, 300, 10, 8, '#cfdbe6'); A(1.2, 1.9, 8, 4, .3, .3, '#ffcf94')
    if seg == 'C': A(8, 5.2, 58, 800, 6, 26); A(24, 5.2, 58, 800, 6, 26); A(16, 11, 19, 1700, 6, 32, '#eee6d8'); A(27, 10.4, 20, 600, 3, 30)
    if seg == 'B': [A(x, 6.2, z, 420, 4, 24, c) for x, c in ((7.6, '#eee6d8'), (16, '#dbe6ee'), (28, '#eee6d8')) for z in (18, 44, 70)]
def doors(): [slide(n, (d, 0, 0)) for n, d in (('Pivot_SoundDoor_L1', -3.33), ('Pivot_SoundDoor_L2', -1.81), ('Pivot_SoundDoor_R1', 3.33), ('Pivot_SoundDoor_R2', 1.81))]
def boss(v): figure(v, 22, 7, hair='#d3d6da', body='#25272e', weapon=[((.35, 1.3, .1), (.7, 1.35, .75), .05, '#d0813c'), ((-.33, .9, .1), (-.5, .75, .6), .025, '#c9d2d6')])
main(dict(here=HERE, id='degauss', OFF=OFF, SIZE=SIZE, fog=('#cdced0', 70, 560, .55), world=('#d2d4d6', '#7c97b0', .8, '#7f8b90'), sun=((-26, 60, 58), '#ffe0b8', 5.4, .012), look=look, boss=boss, room=dict(spec=F), hide_plan=('SplitRoof', 'Landmark_Fork', 'Ceiling', 'QuietRoom_Ceiling', 'SortHall_Roof', 'Roof'),
    views=dict(room_entry=dict(at=(23, 1.65, 35), to=(23, 3.9, 6), fov=60), room_reverse=dict(at=(8, 1.65, 10), to=(28, 2.2, 38), fov=62), room_slit=dict(at=(30, 1.65, 34), to=(22, 9.5, 6), fov=66), room_exit=dict(at=(27, 1.65, 26), to=(45, 1.8, 35), fov=60), room_vault=dict(at=(15.6, 1.65, 11), to=(0, 1.7, 9), fov=60), room_rescue=dict(at=(19, .55, 24), to=(36, 1.3, 34), fov=65), room_heavy=dict(at=(23, 2.15, 35), to=(23, 3.6, 6), fov=60)),
    sim=dict(sim_south=dict(at=(23, 1.65, 12), to=(23, 2.6, 42), fov=62), sim_open=dict(at=(21, 1.65, 32), to=(27, 2, 43), fov=66, hide=('Story', 'Cabinet_Contents_Full'), pre=lambda: [doors(), turn('Pivot_ExitDoor_N', 'Z', -100), turn('Pivot_ExitDoor_S', 'Z', 100)]), sim_exit=dict(at=(36, 1.65, 31), to=(47, 1.4, 35.4), fov=62, hide=('Story', 'Cabinet_Contents_Full'))),
    segs=dict(A=dict(a_entry=((15, 1.65, 89), (17, 4, 40)), a_crest=((22, 4.15, 58), (15, 9, -20)), a_corridor=((5.4, 1.65, 70), (2, 3, 20)), a_back=((16, 1.65, 8), (18, 2.6, 50))),
        B=dict(b_entry=((18, 1.65, 84), (15, 2.2, 40)), b_stack=((7.4, 1.65, 62), (8, 3.2, 20)), b_trench=((28, -.35, 58), (26, 1.4, 14)), b_merge=((21, 1.65, 18), (14, 1.8, 2))),
        B2=dict(b2_entry=((18, 1.65, 84), (10, 4, 40)), b2_outer=((5, 3.65, 52), (9, 6, -20)), b2_inner=((15.4, 3.65, 52), (16, 3.4, 20)), b2_gate=((17, 1.65, 13), (18, 6, -30))),
        C=dict(c_entry=((16, 1.65, 74), (16, 2, 40)), c_gate=((16, 1.65, 44), (16, 3.4, 10)), c_hall=((9.6, 1.65, 33), (20, 4.4, 2)), c_dock=((3.4, 2.65, 25), (22, 2, 4))),
        D=dict(d_entry=((8, 1.65, 16.4), (8, 3.2, -10), dict(pre=doors)), d_window=((5.4, 1.65, 4.6), (-1.5, 1.9, -14)), d_desk=((11, 1.65, 11), (0, 1.0, 4)))),
    mob=dict(A=[('guard', 22.6, 2.5, 60), ('guard', 13.6, 1.8, 36.6)], B=[('x', 16.4, 0, 48), ('x', 31.4, -2, 47), ('guard', 7.4, 0, 14)], B2=[('guard', 14.8, 2, 57), ('guard', 4.6, 1.74, 33), ('x', 17.6, 2, 42.6)], C=[('x', 24.6, 0, 45.6), ('guard', 4.2, 1, 21), ('x', 16, 0, 36.4)], D=[])))
