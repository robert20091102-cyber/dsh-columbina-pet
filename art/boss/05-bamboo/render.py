import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[56, 52], p=[28, 45], e=[[28, 8]]); SIZE = dict(D=(16, 18), C=(38, 76), B=(36, 96), B2=(36, 96), A=(28, 88)); OFF = dict(D=(20, 53.4), C=(9, 71.4), B=(10, 147.4), B2=(10, 147.4), A=(14, 243.4))
def gate(): [slide(f'Pivot_WoodGate_{n}', (s * 3.68, 0, 0)) for n, s in (('W', -1), ('E', 1))]
def look(v, seg, o):
    if seg == 'C': [v.light('AREA', (19 + o[0], 5, z + o[1]), (19 + o[0], 0, z + o[1] - .01), '#fff0d8', 170, size=4) for z in (71, 64)]
    if seg == 'B': [v.light('AREA', (18 + o[0], 5.6, z + o[1]), (18 + o[0], 0, z + o[1] - .01), '#fff0d8', 170, size=4) for z in (28, 20, 12)]
main(dict(here=HERE, id='bamboo', OFF=OFF, SIZE=SIZE, fog=('#cfdadb', 90, 460, .62), world=('#cdd8dc', '#94aab6', 1.05, '#807f72'), sun=((-44, 46, 36), '#fff0da', 3.9, .014), look=look, boss=None, room=dict(spec=F),
    segs=dict(A=dict(a_entry=((14, 1.65, 84), (13, 2.0, 40)), a_canal=((7, 1.65, 62), (10, 2.0, 20)), a_ridge=((22, 3.65, 62), (21, 3.4, 20)), a_exit=((9, 1.65, 26), (14, 4.6, -30))),
        B=dict(b_entry=((18, 1.65, 92), (18, 4.2, 50)), b_west=((5, 2.85, 74), (12, 3.4, 40)), b_across=((4, 2.85, 58), (30, 3.6, 56)), b_gallery=((18, 2.85, 36), (18, 2.2, 0))),
        B2=dict(b2_entry=((18, 1.65, 92), (18, 1.0, 50)), b2_sluice=((23, -.85, 66), (22, -.3, 30)), b2_slit=((21, -.85, 53), (34, 1.4, 49)), b2_bank=((7, 1.65, 72), (9, 1.8, 20))),
        C=dict(c_entry=((19, 1.65, 74), (19, 2.4, 40)), c_near=((19, 1.65, 57), (17, 2.2, 20)), c_far=((16, 3.05, 25), (30, 3.4, 6)), c_exit=((19, 2.6, 15), (19, 5, -40))),
        D=dict(d_entry=((8, 1.65, 16), (8, 3.6, -20), dict(pre=gate)), d_shut=((9.6, 1.65, 13.4), (5, 2.6, 0)), d_wall=((9.6, 1.65, 11), (0, 1.3, 6.6)))),
    mob=dict(A=[('x', 7.6, 0, 54), ('x', 21.6, 2, 40), ('guard', 6.4, 0, 15)], B=[('x', 5.4, 1.2, 56), ('x', 30.6, 1.2, 62), ('guard', 18, .4, 24)], B2=[('x', 19.8, -2.5, 50), ('x', 21, -2.5, 33), ('guard', 8, 0, 30)], C=[('x', 7.4, 0, 47), ('x', 23, 0, 42), ('guard', 17, 1.4, 21), ('guard', 30.4, 1.4, 18)], D=[])))
