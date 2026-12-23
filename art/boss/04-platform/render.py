import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'lib'), HERE]
from shots import *
F = dict(size=[68, 54], p=[34, 47], e=[[33, 11]]); SIZE = dict(D=(16, 18), C=(44, 84), B=(42, 108), B2=(42, 108), A=(26, 94)); OFF = dict(D=(26, 55.2), C=(12, 73.2), B=(13, 157.2), B2=(13, 157.2), A=(21, 265.2))
def gate(): [slide(f'Pivot_SmokeDoor_{n}', (s * 3.72, 0, 0)) for n, s in (('W', -1), ('E', 1))]
def look(v, seg, o):
    if seg == 'A': [v.light('AREA', (13 + o[0], 3.6, z + o[1]), (13 + o[0], -2, z + o[1] - .01), '#ffe6c6', 330, size=3) for z in (84, 76, 55, 34, 12)]; [v.light('AREA', (x + o[0], 7.6, z + o[1]), (x + o[0], -2, z + o[1] - .01), '#dfe0ee', 900, size=5) for x, z in ((4.6, 66), (21.6, 44), (4.6, 23))]
    if seg == 'C': [v.light('AREA', (x + o[0], 7.2, z + o[1]), (x + o[0], 0, z + o[1] - .01), '#ffe3bd', 420, size=6) for x in (12, 32) for z in (72, 56, 44)]
    if seg == 'B2': [v.light('AREA', (x + o[0], 5.2, z + o[1]), (x + o[0], -2, z + o[1] - .01), '#ffe3bd', 260, size=5) for x in (6.7, 36.6) for z in (80, 60, 40, 24)]
main(dict(here=HERE, id='platform', OFF=OFF, SIZE=SIZE, fog=('#dcc0a8', 110, 520, .55), world=('#e0c9b8', '#8f9cc4', 1.0, '#8a7a72'), sun=((-58, 36, 30), '#ffd9a6', 4.2, .012), look=look, boss=None, room=dict(spec=F),
    segs=dict(A=dict(a_entry=((13, 1.65, 90), (13, .8, 60)), a_bay=((14.6, .05, 73), (4, .8, 62)), a_second=((12, .05, 56), (20, .6, 40)), a_exit=((13, .05, 24), (13, 2.0, -20))),
        B=dict(b_entry=((21, 1.65, 104), (21, 1.6, 56)), b_upper=((12, 4.65, 72), (32, 4.6, 30)), b_lower=((31, -1.35, 72), (15, -.6, 40)), b_exit=((32, 2.6, 22), (24, 7, -40))),
        B2=dict(b2_entry=((21, 1.65, 104), (21, 1.8, 50)), b2_pit=((7.4, -.35, 76), (6.4, 0, 40)), b2_yard=((28, 1.65, 78), (16, 1.6, 30)), b2_exit=((19, 1.65, 24), (21, 4, -40))),
        C=dict(c_entry=((22, 1.65, 80), (22, 3.6, 40)), c_dock=((7.6, 2.75, 66), (12, 2.4, 20)), c_cut=((22, 1.65, 46), (23, 7.4, 22)), c_exit=((20, 1.65, 20), (22, 5, -30))),
        D=dict(d_entry=((8, 1.65, 16), (8, 3.2, -20), dict(pre=gate)), d_shut=((9.4, 1.65, 13.4), (5, 2.4, 0)), d_wall=((9.6, 1.65, 13), (0, 1.8, 7)))),
    mob=dict(A=[('x', 4.6, -1.6, 66.6), ('x', 21.2, -1.6, 44), ('guard', 5.2, -1.6, 23)], B=[('guard', 20, 3, 56), ('x', 31.4, -3, 72), ('x', 11.6, -3, 36), ('x', 9.5, -1.65, 21)], B2=[('guard', 31, 0, 88), ('guard', 16.4, 0, 34), ('guard', 22, 0, 64), ('guard', 6.7, -1.78, 26.4)], C=[('x', 36.4, 1.1, 42), ('guard', 7.8, 1.1, 44), ('guard', 22, 0, 33)], D=[])))
