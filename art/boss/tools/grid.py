# python3 grid.py <夾> <輸出> <欄> 名稱…（不給則全部 png）；每格自動貼合
import sys,glob,os; from PIL import Image,ImageDraw
d,o,c,*L=sys.argv[1:]; c=int(c); L=L or sorted(os.path.basename(f)[:-4] for f in glob.glob(d+'/*.png')); w=1840//c; h=w*9//16
I=Image.new('RGB',(w*c,h*((len(L)+c-1)//c)))
for i,n in enumerate(L):
    f=f'{d}/{n}.png'; f=f if os.path.exists(f) else f'{d}/{n}.jpg'
    q=Image.open(f).convert('RGB'); k=min(w/q.width,h/q.height); q=q.resize((int(q.width*k),int(q.height*k))); I.paste(q,(i%c*w,i//c*h)); ImageDraw.Draw(I).text((i%c*w+4,i//c*h+3),n,fill='#ff0')
I.save(o)
