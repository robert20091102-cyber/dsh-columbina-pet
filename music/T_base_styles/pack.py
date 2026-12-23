#!/usr/bin/env python3
"""每兩路一包：成品＋MIDI＋清單＋完整可重算工程。"""
import os, zipfile, glob
from build import OUT, HERE
SRC = [f for p in ('*.py', '*.sh', '*.txt', '*.md', 'engine/*.py', 'tracks/*.py') for f in glob.glob(p, root_dir=HERE)]
os.makedirs(OUT + '/packs', exist_ok=True)
for a in (1, 3, 5, 7):
    z = zipfile.ZipFile(f'{OUT}/packs/明早六點_基地配樂_T0{a}-T0{a+1}.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=1); z.write(HERE + '/README.md', '說明.md')
    for f in SRC: z.write(f'{HERE}/{f}', '工程/' + f)
    for t in (f'T0{a}', f'T0{a+1}'):
        for r, _, fs in os.walk(f'{OUT}/{t}'):
            for f in fs:
                if not f.startswith('.') and f != 'audition.json' and '/parts' not in r: z.write(f'{r}/{f}', os.path.relpath(f'{r}/{f}', OUT))
    for f in glob.glob(OUT + '/transitions/*'): z.write(f, '切換示範/' + os.path.basename(f))
    z.close(); print(z.filename, round(os.path.getsize(z.filename) / 1e6, 1), 'MB', len(zipfile.ZipFile(z.filename).namelist()))
