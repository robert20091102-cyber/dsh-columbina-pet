#!/usr/bin/env python3
"""用法: python3 build.py <組> [輸出夾]   組 = base a01 a07 a08 a09 a10 a11 a12
輸出 48 kHz/24-bit WAV 分軌與混音、量測 JSON、音符表 JSON。"""
import sys, os, json, time, importlib, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from engine.core import *; from engine import meter
OUT = os.environ.get('OUT', '/tmp/a_out')
def _one(a):
    s, name, parts = a; o = np.zeros((s.L, 2), 'f4')
    for p in parts: o += s.part(p)
    return name, o
def lint(s, stems, mixes, tol=.45):
    """同時發聲的半音／小九度衝突（持續 ≥ tol 拍、低於 C6）；大七度屬和弦音不計。只檢查會同時出現的分軌。"""
    bad = set(); T = s.body/s.beat
    for mn, ms in mixes.items():
        ev = [(e['beat'], e['beat']+e['dur'], e['n']+(e['gliss'][2] if e['gliss'] else 0), p.name) for k in ms for p in stems[k] for e in p.ev if not isinstance(p.inst, (One, Felt))]
        for i, a in enumerate(ev):
            for b in ev[i+1:]:
                ov = min(a[1], b[1])-max(a[0], b[0])
                if ov >= tol and abs(a[2]-b[2]) in (1, 13): bad.add((round(max(a[0], b[0])//s.bpb+1), tuple(sorted([(a[3], a[2]), (b[3], b[2])])), round(ov, 2)))
    return sorted(bad)
G_ = {}
def _mix(a):
    """平行：量測並寫出一個混音或一條分軌。"""
    kind, k, ms, g, path, loop = a; raw = G_['raw']
    if g is None: x = sum(raw[q] for q in ms); return k, (meter.lufs(x), meter.tp(x))
    if kind == 'stem': v = np.round(raw[k]*g*2**23)/2**23; save(path, v); return k, dict(rms=float(20*np.log10(np.sqrt((v**2).mean())+1e-9)), lufs=meter.lufs(v))
    v = sum(raw[q] for q in ms)*g; save(path, v); e = sum(np.round(raw[q]*g*2**23)/2**23 for q in ms)-v
    return k, dict(stems=ms, lufs=meter.lufs(v), tp=meter.tp(v), sum_err_db=float(20*np.log10(np.abs(e).max()+1e-12)), **({'seam': meter.seam(v)} if loop else {}), mono=meter.mono(v), sec=len(v)/SR)
def save(p, x): os.makedirs(os.path.dirname(p), exist_ok=True); sf.write(p, x, SR, subtype='PCM_24')
def run(mod, out=OUT):
    t = time.time(); m = importlib.import_module('score.'+mod); M = {}
    for item in (m.builds() if hasattr(m, 'builds') else [m.build()]):
        s, stems, mixes = item; L = lint(s, stems, mixes); print(s.id, 'lint', len(L), L[:12])
        with ProcessPoolExecutor(4) as ex: raw = dict(ex.map(_one, [(s, k, v) for k, v in stems.items()]))
        tgt, ref = getattr(m, 'MASTER', {}).get(s.id, (-18, list(mixes)[0])); G_['raw'] = raw; d = f'{out}/{s.id}'
        with ProcessPoolExecutor(4) as ex:
            pre = dict(ex.map(_mix, [('mix', k, v, None, None, 0) for k, v in mixes.items()]))
            # 整族共用一個固定增益：以 ref 對齊目標響度，且所有合法混音真峰值 ≤ −1 dBTP；不用限幅器
            g = min(db(tgt-pre[ref][0]), db(-1.05-max(v[1] for v in pre.values())))
            rs = dict(ex.map(_mix, [('stem', k, None, g, f'{d}/stems/{k}.wav', 0) for k in raw]))
            rm = dict(ex.map(_mix, [('mix', k, v, g, f'{d}/{k}.wav', s.loop) for k, v in mixes.items()]))
        rep = dict(song=s.id, bpm=SR*60/s.beat, bars=s.bars, beat=s.beat, L=s.L, body=s.body, loop=s.loop, gain_db=float(20*np.log10(g)), lint=[str(q) for q in L], mixes=rm, stems=rs)
        for k, r in rm.items(): print(f"  {k:42s} {r['lufs']:6.1f} LUFS tp {r['tp']:5.1f} sum {r['sum_err_db']:.0f} mono −{r['mono']['loss']:.1f} dB corr {r['mono']['corr']:.2f}"+(f" seam {r['seam']['pct']:.0f}%" if s.loop else ''))
        print('  stems', ' '.join(f"{k}:{r['lufs']:.0f}" for k, r in rs.items()))
        M[s.id] = rep; os.makedirs(f'{d}', exist_ok=True); json.dump(rep, open(f'{d}/report.json', 'w'), ensure_ascii=False, indent=1)
        N = {k: [dict(part=p.name, bar=int(e['beat']//s.bpb)+1, beat=round(e['beat'] % s.bpb+1, 3), sample=int(round(e['beat']*s.beat)), midi=e['n'], dur_beats=e['dur'], vel=round(e['vel'], 3), **({'gliss': e['gliss']} if e['gliss'] else {})) for p in v for e in sorted(p.ev, key=lambda e: e['beat'])] for k, v in stems.items()}
        json.dump(N, open(f'{d}/notes.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(mod, f'{time.time()-t:.0f}s'); return M
if __name__ == '__main__': run(sys.argv[1])
