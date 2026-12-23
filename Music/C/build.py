#!/usr/bin/env python3
"""重建 C 組配樂。 python build.py C01 C02   只建指定長圖
                  python build.py           全部
同一份程式每次產生相同波形；需要 numpy、scipy、ffmpeg。輸出到 out/。"""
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


def one(tid):
    from engine import score, export
    t = time.time()
    trk = importlib.import_module(f'maps.{tid.lower()}')
    out, info = score.render(trk)
    return tid, time.time() - t, export.export(trk, out, info, os.path.join(HERE, 'out'))


if __name__ == '__main__':
    ids = [x.upper() for x in sys.argv[1:]] or sorted(os.path.basename(p)[:-3].upper() for p in glob.glob(HERE + '/maps/c*.py'))
    with ProcessPoolExecutor(min(3, len(ids))) as ex:
        for f in as_completed([ex.submit(one, i) for i in ids]):
            tid, dt, m = f.result()
            print(f'{tid} {m["title"]}  {dt:.0f}s  ' + '  '.join(f'{k}:{v["lufs"]}/{v["lufs_sparse"]}LUFS {v["sample_peak_db"]}dB 限{v["limit_db"]}' for k, v in m['sections'].items()), flush=True)
