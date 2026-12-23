"""用兩邊的實際樂譜核對 K 出口尾音與 C 組 A 段第 1 小節有沒有半音（或小九度）相撞。
  python3 score_check.py <build 用的 Music 目錄>"""
import os,sys,importlib,glob,mido
from concurrent.futures import ProcessPoolExecutor
M=sys.argv[1] if len(sys.argv)>1 else os.environ['JOIN_MUSIC'];os.environ['JOIN_MUSIC']=M;sys.path[:0]=[M+'/K',M+'/F']
SHIFT=int(os.environ.get('SHIFT','0'))   # 反向測試用：SHIFT=1 應該要報出衝突
N='C C# D D# E F F# G G# A A# B'.split();nm=lambda n:N[n%12]+str(n//12-1)
PAIR={'K01':('C04','C09'),'K02':('C06','C07'),'K03':('C11','C12'),'K04':('C02','C03'),'K05':('C09','C09')}
def c_notes(c,beats):
    r=[]
    m=mido.MidiFile(glob.glob(f'{M}/C/out/{c}_*/{c}.mid')[0])
    for t in m.tracks:
        z=0;nme=t.name.encode('latin1','ignore').decode('utf8','ignore')
        for q in t:
            z+=q.time
            if z/m.ticks_per_beat>=beats: break
            if q.type=='note_on' and q.velocity and q.channel!=9: r.append((nme,round(z/m.ticks_per_beat,2),q.note))
    return r
def one(k):
    import route
    from engine import score
    t=importlib.import_module('tracks.'+k.lower());a,b,c=t.BPMS;t.BPM=a
    t.TEMPO=dict(h1=a,w1=a,g1=b,d1=c,b1=a,h2=b,w2=b,g2=c,d2=b,b2=b);o=[]
    for name,bars,loop,tail in route.SEC:
        if name not in('g1','g2','d1'): continue
        s=score.Section(t,name,bars,loop,tail);getattr(t,name)(s)
        end=[(x[0],float(x[1]),float(x[2]),int(round(x[3]))) for x in s.midi if x[1]+x[2]>=bars*4-1]
        c=PAIR[k][0 if name=='g1' else 1];C=c_notes(c,4)
        kp=sorted({e[3] for e in end});cp=sorted({q[2]+SHIFT for q in C})
        hit=[(nm(i),nm(j)) for i in kp for j in cp if abs(i-j)in(1,13)]
        o.append(f"{k} {name}→{c}  K尾音 {[nm(i) for i in kp]}  C第1小節 {[(q[0],q[1],nm(q[2])) for q in C]}  半音 {hit}")
    return o
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,PAIR): print('\n'.join(r))
