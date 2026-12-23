#!/usr/bin/env python3
"""WAV 母帶與分軌分包（不進 git）。python3 zips.py <包名> <路徑樣式…>：每包壓縮後約 90 MB 內。"""
import sys, os, glob, zipfile, io
from concurrent.futures import ThreadPoolExecutor
import zlib
OUT = os.environ['OUT']; H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(OUT, '..', 'deliver'); os.makedirs(D, exist_ok=True)
name = sys.argv[1]; F = sorted({p for g in sys.argv[2:] for p in glob.glob(f'{OUT}/{g}')}); LIM = 90e6
def one(p):
    b = io.BytesIO(); z = zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED, compresslevel=3); z.write(p, os.path.relpath(p, OUT)); z.close(); return p, len(b.getvalue())
with ThreadPoolExecutor(3) as ex: sz = dict(ex.map(one, F))
bins = []
for p in sorted(F, key=lambda p: -sz[p]):
    for b in bins:
        if sum(sz[q] for q in b)+sz[p] < LIM: b.append(p); break
    else: bins.append([p])
def wr(a):
    i, b = a; fn = f'{D}/{name}_{i+1}of{len(bins)}.zip'
    with zipfile.ZipFile(fn, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(b): z.write(p, os.path.relpath(p, OUT))
        if i == 0:
            for q in glob.glob(f'{H}/完成表.md')+glob.glob(f'{H}/*完成表.md')+[f'{H}/catalog.csv']: z.write(q, os.path.basename(q))
    return os.path.abspath(fn), round(os.path.getsize(fn)/1e6)
with ThreadPoolExecutor(3) as ex: [print(*r) for r in ex.map(wr, enumerate(bins))]
