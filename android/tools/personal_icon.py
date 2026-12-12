#!/usr/bin/env python3
"""用自己的圖片當 App 圖示（只放進自己建置的 APK，不進版本控制）。

用法：python3 tools/personal_icon.py 圖片路徑 [中心x 中心y 邊長]（像素，預設自動取整張圖的置中正方形）
會產生 app/src/personal/res/（已加入 .gitignore），build.gradle.kts 偵測到就會覆蓋預設圖示。
"""
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'app', 'src', 'personal', 'res')


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    im = Image.open(sys.argv[1]).convert('RGBA')
    w, h = im.size
    if len(sys.argv) >= 5:
        cx, cy, side = (int(v) for v in sys.argv[2:5])
    else:
        cx, cy, side = w // 2, h // 2, max(w, h)
    # 以白色補邊，裁成正方形
    canvas = Image.new('RGBA', (side, side), (255, 255, 255, 255))
    canvas.paste(im, (side // 2 - cx, side // 2 - cy), im)
    os.makedirs(os.path.join(OUT, 'drawable-nodpi'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'mipmap-anydpi-v26'), exist_ok=True)
    # 自適應圖示的前景 108dp（xxxhdpi = 432px），啟動器只會顯示中間約 2/3
    canvas.resize((432, 432), Image.LANCZOS).convert('RGB').save(
        os.path.join(OUT, 'drawable-nodpi', 'ic_launcher_personal.png'), optimize=True)
    with open(os.path.join(OUT, 'mipmap-anydpi-v26', 'ic_launcher.xml'), 'w', encoding='utf-8') as f:
        f.write('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/white" />
    <foreground android:drawable="@drawable/ic_launcher_personal" />
</adaptive-icon>
''')
    print('icon written to', OUT)


if __name__ == '__main__':
    main()
