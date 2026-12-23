#!/usr/bin/env python3
"""用法：python3 build.py D01 D02 …　　產出 out/<ID>/（WAV 母帶、分軌、起播段、尾音）、midi/、preview/、meta/<ID>.json"""
import sys, os, json, time, subprocess, importlib
from concurrent.futures import ProcessPoolExecutor
R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R + '/engine', R + '/score']
from core import *
MOD = dict(D01='d01_d02_pump', D02='d01_d02_pump', D03='d03_d04_works', D04='d03_d04_works', D05='d05_d06_green', D06='d05_d06_green',
           D07='d07_d08_yard', D08='d07_d08_yard', D09='d09_d10_platform', D10='d09_d10_platform', D11='d11_d12_tea', D12='d11_d12_tea')
PAIR = {a: (a, b) if int(a[1:]) % 2 else (b, a) for a, b in ((f'D{i:02d}', f'D{i + 1 if i % 2 else i - 1:02d}') for i in range(1, 13))}
GAINS = R + '/engine/pair_gain.json'      # 每對共用一個固定增益（線性），寫死以便重現
MASTERS = {'D02': ['restart', 'teardown']}  # 互斥狀態各出一支母帶；其餘以第一狀態為母帶

def aac(src, dst, br='160k', extra=()):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *extra, '-c:a', 'aac', '-b:a', br, '-movflags', '+faststart', dst], check=True)

def load(id): return getattr(importlib.import_module(MOD[id]), id.lower())()

def job(a):
    id, st = a; t0 = time.time(); lo, li = render(load(id), [st]); os.makedirs(R + '/out/.cache', exist_ok=True)
    np.save(f'{R}/out/.cache/{id}_{st}_loop.npy', lo[st].astype(np.float32)); np.save(f'{R}/out/.cache/{id}_{st}_lin.npy', li[st]); return f'{id}/{st} {time.time() - t0:.0f}s'

def build(id):
    t0 = time.time(); trk = load(id)
    loops, lin = ({k: np.load(f'{R}/out/.cache/{id}_{k}_{w}.npy', mmap_mode='r') for k in trk.stems} for w in ('loop', 'lin'))
    loops = {k: v.astype(np.float64) for k, v in loops.items()}; g = json.load(open(GAINS)).get(PAIR[id][0], 0.) if os.path.exists(GAINS) else 0.
    out = f'{R}/out/{id}'; os.makedirs(out + '/stems', exist_ok=True)
    for d in ('midi', 'preview', 'meta'): os.makedirs(f'{R}/{d}', exist_ok=True)
    write_midi(trk, f'{R}/midi/{id}.mid'); info = {}
    for st in trk.stems:
        x = loops[st] * db(g); write_wav(f'{out}/stems/{id}_{st}.wav', x, (0, trk.L))
        info[st] = dict(lufs=round(lufs(x), 1), peak_db=round(20 * np.log10(np.abs(x).max()), 1))
    H4 = 16 * trk.beat; first = next(iter(trk.states)); ms = {}
    for s, sts in trk.states.items():
        x = sum(loops[k] for k in sts) * db(g); mst = s in MASTERS.get(id, [first]); up = signal.resample_poly(x, 4, 1, axis=0) if mst else x
        ms[s] = dict(stems=sts, lufs=round(lufs(x), 1), peak_db=round(20 * np.log10(np.abs(up).max()), 1))
        if mst:
            f = f'{out}/{id}_master_{s}.wav'; write_wav(f, x, (0, trk.L)); aac(f, f'{R}/preview/{id}_{s}.m4a')
            y = master_eq(sum(lin[k].astype(np.float64) for k in sts)) * db(g)
            write_wav(f'{out}/{id}_start_{s}.wav', y[PRE:PRE + H4]); write_wav(f'{out}/{id}_tail_{s}.wav', y[PRE + trk.L:PRE + trk.L + 5 * SR] * np.r_[np.ones(4 * SR), np.linspace(1, 0, SR)][:, None])
            ms[s]['master'] = os.path.basename(f)
    json.dump(dict(id=id, title=trk.title, bpm=trk.bpm, bpm_exact=60 * SR / trk.beat, beat_samples=trk.beat, bar_samples=4 * trk.beat, bars=trk.bars, meter='4/4', key=trk.key,
                   length_samples=trk.L, length_sec=round(trk.L / SR, 4), loop_start=0, loop_end_exclusive=trk.L, pair_gain_db=g, chords=[c['name'] for c in trk.harmony], stems=info, states=ms,
                   start_samples=H4, start_joins_loop_at=H4, tail_samples=5 * SR), open(f'{R}/meta/{id}.json', 'w'), ensure_ascii=False, indent=1)
    return f"{id} {time.time() - t0:.0f}s " + ' '.join(f"{k}:{v['lufs']}/{v['peak_db']}" for k, v in ms.items()) + '\n   ' + ' '.join(f"{k}:{v['lufs']}/{v['peak_db']}" for k, v in info.items())

if __name__ == '__main__':
    # D01 只重組；D01:lead,clock 重渲染指定分軌；加 + 重渲染全部（D01+）
    ids, jobs = [], []
    for a in sys.argv[1:] or [i + '+' for i in sorted(MOD)]:
        id, _, st = a.rstrip('+').partition(':'); ids.append(id); sts = load(id).stems
        jobs += [(id, k) for k in (sts if a.endswith('+') else st.split(',') if st else [k for k in sts if not os.path.exists(f'{R}/out/.cache/{id}_{k}_lin.npy')])]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(job, jobs): print(r, end='  ', flush=True)
        print()
        for r in ex.map(build, ids): print(r, flush=True)
