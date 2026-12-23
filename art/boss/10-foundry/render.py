import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[56, 56], p=[28, 49], e=[[28, 10]]); SIZE = dict(Room=(56, 56), D=(16, 18), C=(42, 92), B=(40, 106), B2=(40, 106), A=(34, 92)); OFF = dict(Room=(0, 0), D=(20, 56), C=(7, 74), B=(8, 166), B2=(8, 166), A=(11, 272))
def swing(name, deg): o = bpy.data.objects[name]; o.rotation_mode = 'XYZ'; o.rotation_euler.z += math.radians(deg)
def gate(): swing('Pivot_DustDoor_W', -90); swing('Pivot_DustDoor_E', 90)
def boss(v): figure(v, 28, 10, hair='#3a3a44', body='#2e3138', weapon=[((1.15 * math.cos(t), 1.5 + 1.15 * math.sin(t), -.35), (1.15 * math.cos(t + .5), 1.5 + 1.15 * math.sin(t + .5), -.35), .05, '#7d6aa8') for t in np.arange(0, 6.2, .7)] + [((s * .45, 1.0, .2), (s * .8, .7, .9), .07, '#5fb3b0') for s in (-1, 1)])
def look(v, seg, o):
    if seg == 'C': [v.light('AREA', (x + o[0], 8, z + o[1]), (x + o[0], -1, z + o[1] - .01), '#eef0ea', 380, size=6) for x in (8, 34) for z in (76, 52, 28)]
L_ = ('Carriage_Lifted_Body', 'Carriage_Lifted_Bogies', 'Carriage_Lifted_Slings')
main(dict(here=HERE, id='foundry', OFF=OFF, SIZE=SIZE, fog=('#bcc3c2', 90, 520, .58), world=('#c6ccca', '#8fa3ad', .95, '#75706a'), sun=((-46, 58, 40), '#fff0dc', 3.8, .012), look=look, boss=boss, extra=('CarLifted',), room=dict(spec=F), hide_plan=(),
    views=dict(room_entry=dict(at=(28, 1.65, 49), to=(28, 9.5, 0), fov=68), room_up=dict(at=(9, 1.65, 26), to=(34, 15, -4), fov=74), room_east=dict(at=(12, 1.65, 25), to=(56, 3, 32), fov=64), room_reverse=dict(at=(28, 1.65, 6), to=(27, 4, 56), fov=66), room_well=dict(at=(1.6, 1.75, 21.6), to=(-14, -4, 34), fov=66), room_rescue=dict(at=(20, .55, 38), to=(6, 2, 50), fov=60), room_heavy=dict(at=(28, 2.15, 49), to=(28, 9, 0), fov=68)),
    sim=dict(sim_south=dict(at=(30, 1.65, 26), to=(28, 3.4, 56), fov=60, hide=L_), sim_lifted=dict(at=(16, 1.65, 28), to=(-9, 7, 25), fov=68, hide=('Carriage_Landed',)), sim_open=dict(at=(26, 1.65, 46), to=(28.6, 2.6, 62), fov=66, hide=L_ + ('Carriage_Landed',), pre=gate)),
    segs=dict(A=dict(a_entry=((17, 1.65, 88), (17, 3.6, 40)), a_nut=((3.4, 1.65, 81.2), (-.6, 1.2, 79.6)), a_curve=((13, 3.0, 62), (21, 4, 20)), a_exit=((18, 2.9, 24), (20, 10, -60))),
        B=dict(b_entry=((20, 1.65, 102), (18, 3.4, 40)), b_canal=((11, -.9, 76), (11, 1.4, 30)), b_bank=((25, 1.65, 78), (29, 3, 30)), b_exit=((14, .4, 24), (22, 9, -50))),
        B2=dict(b2_entry=((20, 1.65, 103), (18, 5, 40)), b2_outer=((14, 4.65, 72), (11, 4, 36)), b2_inner=((29, 4.65, 74), (30, 5, 44)), b2_exit=((20, 4.4, 30), (24, 12, -60))),
        C=dict(c_entry=((21, 1.65, 88), (21, 4, 30)), c_wheels=((13, .3, 66), (23, 2.2, 46)), c_car=((22, .15, 48), (36, 2, 30)), c_exit=((21, 1.0, 20), (24, 11, -40))),
        D=dict(d_entry=((8, 1.65, 16), (8, 6.4, -14), dict(pre=gate)), d_dial=((11, 1.65, 13), (0, 2.2, 8.4)), d_window=((4.4, 1.65, 13), (17, 2.6, 9)))),
    mob=dict(A=[('x', 24.4, 1.5, 60), ('x', 8, 1.5, 34), ('x', 30.4, .54, 17)], B=[('guard', 26.6, 0, 60), ('guard', 1.8, 0, 44), ('guard', 25, 0, 30), ('x', 11, -3, 51)], B2=[('x', 13.6, 3, 61), ('x', 30.6, 3, 68.6), ('guard', 13.6, 3, 38), ('guard', 23, .9, 14.4)], C=[('x', 14.4, -1.5, 61), ('x', 28.4, -1.5, 49.6), ('guard', 30.6, 0, 9.6), ('guard', 17.4, -1.5, 30)], D=[])))
