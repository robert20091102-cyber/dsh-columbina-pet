#!/usr/bin/env python3
"""重建配樂。  python build.py B01 B05 B04      只重建指定曲目
             python build.py                  全部
             python build.py --flac B01       另輸出 24-bit FLAC 母帶到 out_flac/
同一份程式每次產生相同的音樂；需要 ffmpeg。"""
import glob
import importlib
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(v, '1')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def one(tid, flac):
    from engine import score, export
    t = time.time()
    trk = importlib.import_module(f'tracks.{tid.lower()}')
    out, info = score.render(trk)
    m = export.export(trk, out, info, os.path.join(HERE, 'out_flac' if flac else 'out'), flac)
    return tid, time.time() - t, m


if __name__ == '__main__':
    a = sys.argv[1:]
    flac = '--flac' in a
    ids = [x.upper() for x in a if not x.startswith('-')] or sorted(os.path.basename(p)[:-3].upper() for p in glob.glob(HERE + '/tracks/b*.py'))
    with ProcessPoolExecutor(min(4, len(ids), os.cpu_count() or 1)) as ex:
        for f in as_completed([ex.submit(one, i, flac) for i in ids]):
            tid, dt, m = f.result()
            print(f'{tid} {m["title"]}  {dt:.0f}s  ' + '  '.join(f'{k}:{v["lufs"]}LUFS/{v["sample_peak_db"]}dB/限{v["limit_db"]}' for k, v in m['sections'].items()), flush=True)
