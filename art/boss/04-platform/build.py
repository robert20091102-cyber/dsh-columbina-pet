"""python build.py <A|B|B2|C|D> …（首領房不在這裡，見 art/platform）"""
import sys; from segs import *
S = dict(A=seg_a, B=seg_b, B2=seg_b2, C=seg_c, D=seg_d)
if __name__ == '__main__': [S[a]() for a in sys.argv[1:] or S]
