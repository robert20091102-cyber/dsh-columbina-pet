#!/usr/bin/env python3
"""重建 F 組。 python build.py F01 F04 F05   [--no-wav]
輸出：試聽/ (AAC，進版控)、masters/ (48 kHz 24-bit WAV，不進版控)、data/<ID>.json (長度、觸發、量測)。"""
import glob
import importlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(v, '1')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def one(tid, wavs):
    import numpy as np
    from engine import score, layer, qa
    t = time.time()
    trk = importlib.import_module(f'tracks.{tid.lower()}')
    trk.STEM_LV = {k: trk.BASE_LUFS + d for k, d in dict(dict(air_thin=-16.5, air_dense=-12.5, con_thin=-16, con_dense=-12), **getattr(trk, 'TRIM', {})).items()}
    out = score.render(trk, layer.SECTIONS + getattr(trk, 'EXTRA', ()), layer.STEMS)
    q = qa.run(trk, out)
    y = layer.timeline(trk, out, **layer.SOLO)
    g = 10 ** ((-19 - score.lufs(score.blocks(y))) / 20)
    g = min(g, .84 / np.abs(y).max())
    os.makedirs(f'{HERE}/試聽', exist_ok=True)
    os.makedirs(f'{HERE}/data', exist_ok=True)
    layer.m4a(f'{HERE}/試聽/{trk.DIR}_單獨疊層.m4a', y * g)
    N = out['loop'][0].N
    np.savez(f'{HERE}/masters/{tid}.npz', **{f'{s}_{k}': v for s in out for k, v in out[s][1].items()}) if os.path.isdir(f'{HERE}/masters') else None
    files = layer.export_masters(trk, out, f'{HERE}/masters') if wavs else {}
    meta = dict(id=trk.ID, title=trk.TITLE, place=trk.PLACE, base=trk.BASE, bpm=trk.BPM, meter='4/4', key=trk.KEY, sample_rate=48000, loop_bars=16, loop_start=0, loop_end=N,
                loop_seconds=round(N / 48000, 4), interface_bars=2, interface_samples=out['enter'][0].mus, exit_rule=trk.STOP, entry_grid=getattr(trk, 'GRID_NOTE', f"每 {getattr(trk, 'GRID', 2)} 小節的格線"), duck={k: [dict(b_stem=a, hz=b, db_at_100=c, octaves=d) for a, b, c, d in v] for k, v in trk.DUCK.items()},
                preview_gain_db=round(20 * np.log10(g), 1), marks=[(b + 1, x) for b, x in out['loop'][0].marks], files=files, qa=q)
    json.dump(meta, open(f'{HERE}/data/{tid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)
    return tid, time.time() - t, q


if __name__ == '__main__':
    ids = [a.upper() for a in sys.argv[1:] if a[0] != '-'] or sorted(os.path.basename(p)[:-3].upper() for p in glob.glob(HERE + '/tracks/f*.py'))
    os.makedirs(f'{HERE}/masters', exist_ok=True)
    with ProcessPoolExecutor(min(3, len(ids))) as ex:
        for f in as_completed([ex.submit(one, i, '--no-wav' not in sys.argv) for i in ids]):
            tid, dt, q = f.result()
            print(f'== {tid} {dt:.0f}s'), print(json.dumps(q, ensure_ascii=False, default=float), flush=True)
