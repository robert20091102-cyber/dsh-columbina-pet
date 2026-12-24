# python3 c640.py <夾> 名稱×3：縮到 640×360，上排彩色、下排灰階
import sys,os
from PIL import Image
P=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),sys.argv[1],'preview',''); L=sys.argv[2:]; C=Image.new('RGB',(640*len(L)+4*(len(L)-1),724),'#111')
for i,n in enumerate(L):
    f=P+n+('.png' if os.path.exists(P+n+'.png') else '.jpg'); q=Image.open(f).convert('RGB').resize((640,360),Image.LANCZOS); C.paste(q,(i*644,0)); C.paste(q.convert('L').convert('RGB'),(i*644,364))
C.save(P+'compare_640_routes.jpg',quality=90)
