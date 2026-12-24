# python3 compare.py <新夾> <舊夾> <輸出> 名稱…：左舊右新對照
import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
import paint; from PIL import Image,ImageDraw
N,O,out,*L=sys.argv[1:]; f=paint.font(26); w,h=960,540
def op(d,n):
    for e in('.jpg','.png'):
        if os.path.exists(f'{d}/{n}{e}'): return Image.open(f'{d}/{n}{e}').convert('RGB').resize((w,h),Image.LANCZOS)
    return Image.new('RGB',(w,h))
o=Image.new('RGB',(2*w,h*len(L)))
for i,n in enumerate(L):
    for k,(d,t) in enumerate(((O,'修改前'),(N,'修改後'))): o.paste(op(d,n),(k*w,i*h)); ImageDraw.Draw(o).text((k*w+14,i*h+10),t,font=f,fill='#fff',stroke_width=3,stroke_fill='#222')
o.save(out,quality=88)
