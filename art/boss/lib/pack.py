"""python pack.py <場地資料夾>：預覽轉 JPG，並做 640×360 的彩色／灰階對照 compare_640.jpg（左：正常光、右：中性光）。"""
import glob, os, sys
from PIL import Image
P = os.path.join(sys.argv[1], 'preview')
for f in glob.glob(P + '/*.png'): Image.open(f).convert('RGB').save(f[:-4] + '.jpg', quality=88, optimize=True); os.remove(f)
A = [Image.open(f'{P}/{n}.jpg').resize((640, 360), Image.LANCZOS) for n in ('room_entry', 'room_neutral') if os.path.exists(f'{P}/{n}.jpg')]
if A:
    o = Image.new('RGB', (1280, 720)); [(o.paste(i, (k * 640, 0)), o.paste(i.convert('L').convert('RGB'), (k * 640, 360))) for k, i in enumerate(A)]; o.save(P + '/compare_640.jpg', quality=90)
