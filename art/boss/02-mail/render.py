import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from view import *
from near import near
OFF = dict(Room=(0, 0), Seal=(0, 0), Curtain=(0, 0), D=(17, 44), C=(6, 62), B=(8, 134), B2=(8, 134), A=(12, 230)); FOG = ('#d3dee2', 80, 560, .72)
def door(name, axis, deg):
    o = bpy.data.objects[name]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix.Rotation(math.radians(deg), 4, axis).to_quaternion() @ o.rotation_quaternion
def opened(): door('Pivot_SouthFlap', 'X', 88); door('Pivot_SWDoor_L', 'Z', 100); door('Pivot_SWDoor_R', 'Z', -100)
def sim():
    """模擬戰：只載入首領房與封口；另查門全開、任務物隱藏、低血量窗簾。"""
    v = stage(['Room', 'Seal', 'Curtain']); v.briar(25, 10); [v.char(n, x, z, face=(25, 10)) for n, x, z in (('rin', 21, 37), ('bastion', 29, 37), ('vesper', 23, 39.5), ('iris', 27, 39.5))]; cu = ('mail_Curtain',); v.shoot({
        'sim_south': dict(at=(25, 1.65, 14), to=(25, 2.2, 44), fov=60, hide=cu), 'sim_curtain': dict(at=(33, 1.65, 34), to=(2, 2.4, 14), fov=62, hide=('mail_Seal',)),
        'sim_open': dict(at=(14, 1.65, 29), to=(5, 1.4, 41), fov=62, hide=cu + ('Story', 'mail_Seal'), pre=opened), 'sim_south_open': dict(at=(27, 1.65, 30), to=(25, 2, 46), fov=62, hide=cu + ('Story', 'mail_Seal'))})
def stage(parts, fog=FOG):
    v = View(HERE, {f'mail_{p}.glb': OFF[p] for p in parts}, fog); v.world('#d3e2ec', '#86aecb', .78, '#8b9ba3'); v.light('SUN', (-46, 44, 52), (0, 0, 0), '#ffe3b8', 5.6, angle=.009); return v
def room():
    v = stage(['Room']); v.briar(25, 10); [v.char(n, x, z, face=(25, 10)) for n, x, z in (('rin', 21, 32), ('bastion', 29.5, 31.5))]; v.shoot({
        'room_entry': dict(at=(25, 1.65, 37), to=(25, 3.6, 10), fov=60), 'room_reverse': dict(at=(37, 1.65, 33.2), to=(20, 2.4, 9), fov=60), 'room_plan': dict(at=(25, 90, 19), to=(25, 0, 19), o=94, w=1500, h=1000, hide=('Landmark_Arch_1', 'Landmark_Arch_2', 'Sky')),
        'room_exit': dict(at=(24, 1.65, 26), to=(4, 1.7, 39.5), fov=60), 'room_lift': dict(at=(14.6, 1.65, 30.5), to=(8, 1.5, 24), fov=55), 'room_neutral': dict(at=(25, 1.65, 37), to=(25, 3.6, 10), fov=60, neutral=1), 'room_heavy': dict(at=(25, 2.15, 37), to=(25, 3.4, 10), fov=60), 'room_rescue': dict(at=(9, .55, 18), to=(6, 1.1, 38), fov=65), 'room_south': dict(at=(27.5, 1.65, 13), to=(24, 2.2, 40), fov=62), **near(v.roots['mail_Room.glb'], 'room', 4)})
SEG = dict(  # 各段用自己的座標；世界位移在 seg() 換算
    A=dict(a_entry=((13, 1.65, 84.5), (11, 2.4, 50)), a_crest=((8, 3.65, 45), (14.5, 6, -10)), a_layby=((20.6, 1.65, 57.5), (17.8, 1.9, 20)), a_back=((9, 1.65, 6), (12, 2.4, 50)), a_high=((-30, 34, 92), (13, 0, 36))),
    B=dict(b_entry=((17, 1.65, 92), (15, 3.2, 40)), b_gap=((15.6, 2.85, 62), (22, 2.6, 46)), b_inside=((23.2, 2.9, 41.6), (13, 2.5, 33)), b_exit=((17, 2.85, 24), (17, 6.5, -40)), b_high=((-34, 38, 104), (17, 0, 42))),
    B2=dict(b2_entry=((17, 1.65, 93), (13, -.4, 70)), b2_window=((9.5, -.85, 59), (9.2, .2, 44)), b2_cross=((8, -.85, 52), (26, -.8, 50)), b2_ramp=((25, -.85, 36), (13, 2, 4)), b2_high=((-34, 40, 104), (17, 0, 42))),
    C=dict(c_entry=((19, 1.65, 70), (19, 4.6, 30)), c_plaza=((14.2, 3.15, 46), (21, 4.4, 10)), c_gate=((19, 1.65, 16), (19, 4, -20)), c_back=((25, 3.15, 26), (10, 3.4, 60)), c_high=((-32, 36, 84), (19, 0, 32))),
    D=dict(d_entry=((8, 1.65, 16.6), (8.6, 4.6, -10)), d_truck=((5.4, 1.65, 12), (18, 1.7, 8.7)), d_west=((13, 1.65, 13), (-2, 1.4, 8)), d_high=((-16, 20, 32), (8, 0, 8))))
MOB = dict(A=[('guard', 6.4, 2, 40), ('guard', 19.4, 0, 34), ('worker', 20.8, 0, 14.6)], B=[('guard', 12.6, 1.2, 60.8), ('nyx', 18.6, 1.2, 40), ('guard', 27.6, 1.2, 20.6)], B2=[('guard', 8.4, -2.5, 50), ('guard', 23.2, -2.5, 50), ('guard', 28.6, -2.5, 36.6)], C=[('guard', 11.6, 1.4, 24), ('guard', 24, 1.5, 33), ('nyx', 32.6, .9, 19.4)], D=[('rin', 5.4, 0, 6.2), ('bastion', 10.8, 0, 6), ('vesper', 5.2, 0, 9.6), ('iris', 10.6, 0, 9.8)])
def seg(n):
    x0, z0 = OFF[n]; parts = [n] + (['Room'] if n == 'D' else []); v = stage(parts); q = lambda p: (p[0] + x0, p[1], p[2] + z0); n == 'B2' and [v.light('AREA', (x + x0, 4.9, z + z0), (x + x0, 0, z + z0), '#dbe9ee', 260, size=1.2, size_y=3) for x, z in ((9, 72), (9, 64), (9, 56), (9, 49), (18, 52), (25, 54), (25, 46), (25, 38))]; [v.char(c, x + x0, z + z0, y, face=(x0 + SIZE_W[n], z0 + 200)) for c, x, y, z in MOB[n]]; hide = ('Landmark_Arch_1', 'Landmark_Arch_2', 'Sky'); v.shoot({k: dict(at=q(a), to=q(b), fov=60, **({'w': 1500, 'h': 1000, 'f': 30, 'hide': ('Sky',)} if 'high' in k else {})) for k, (a, b) in SEG[n].items()} | near(v.roots[f'mail_{n}.glb'], n.lower()))
SIZE_W = dict(A=13, B=17, B2=17, C=19, D=8)
def whole(name, parts): v = stage(parts, (FOG[0], 285, 820, .5)); v.shoot({name: dict(at=(-150, 130, 330), to=(25, 0, 140), fov=48, w=1800, h=1000), name + '_plan': dict(at=(25, 200, 145), to=(25, 0, 145), o=360, w=900, h=1800, hide=('Sky', 'Landmark_Arch_1', 'Landmark_Arch_2'))})
if __name__ == '__main__':
    a = sys.argv.pop(1); sim() if a == 'Sim' else room() if a == 'Room' else whole('whole', ['Room', 'D', 'C', 'B', 'A']) if a == 'Whole' else whole('whole_b2', ['Room', 'D', 'C', 'B2', 'A']) if a == 'WholeB2' else seg(a)
