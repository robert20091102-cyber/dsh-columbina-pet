# OUT=輸出夾 python3 shot.py <夾> <段> <輸出名> ax ay az tx ty tz [fov]：單段任意鏡位試看（段內座標）
import sys,os,re; d,a,n=sys.argv[1:4]; P=[float(q) for q in sys.argv[4:]]; H=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),d); os.chdir(H)
src=open('render.py').read(); sys.argv=['render.py',a,n]; sys.path[:0]=[H,H+'/../lib']
import shots; import near as N
o=shots.near
def nn(root,tag,k=3,dist=1.35):
    x0,y0,z0=root.location; w=lambda p:(p[0]+x0,p[1]+z0,p[2]-y0); return {n:dict(at=w(P[:3]),to=w(P[3:6]),fov=P[6] if len(P)>6 else 58)}
shots.near=nn; N.near=nn; g={'__file__':H+'/render.py','__name__':'__main__'}; exec(compile(src,'render.py','exec'),g)
