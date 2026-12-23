"""python build.py <Link1|Link2|Elbow1|Elbow2|Link1_Direct|Link1_Detour|Link2_Direct|Link2_Detour|LookBack> …"""
import sys; from segs import *
S = dict(Link1=link1, Link2=link2, Elbow1=lambda: elbow(1), Elbow2=lambda: elbow(2), LookBack=lookback, **{f'Link{k}_{s}': (lambda k=k, s=s: state(k, s)) for k in (1, 2) for s in ('Direct', 'Detour')})
if __name__ == '__main__': [S[a]() for a in sys.argv[1:] or S]
