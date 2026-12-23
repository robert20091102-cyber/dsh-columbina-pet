"""用法: build.py <pieces 模組> <輸出 WAV 目錄> <試聽目錄> [ID...]
每個 ID 輸出：main（前奏＋循環，smpl 循環點）、loop（尾音已摺回）、單次段、分軌、AAC 試聽、manifest。"""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ[_v] = '1'
import sys, json, importlib, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import *
TARGET = -18.0

def sumst(d): return sum(d.values())
def build(a):
    mod, wd, ad, ID = a; t0 = time.time(); M = importlib.import_module(mod); it = M.PIECES[ID](); pc = Piece(it['bpm'], it.get('bar', 4)); bar = pc.bar
    blocks, warn = {}, []       # name -> (bars, {stem: linear})
    def rend(name, bars, stems):
        blocks[name] = (bars, {k: render(pc, v, bars * bar) for k, v in stems.items() if v})
    if it.get('intro'): rend('intro', *it['intro'])
    for n, (b, s) in it['loops'].items():
        # 共用分軌只算一次：同一個 Part 清單物件重用渲染結果
        blocks[n] = (b, {})
        for k, v in s.items():
            for m, (b2, s2) in it['loops'].items():
                if m != n and m in blocks and s2.get(k) is v and k in blocks[m][1]: blocks[n][1][k] = blocks[m][1][k]; break
            else: blocks[n][1][k] = render(pc, v, b * bar)
        ev = {k + ':' + p.inst: p.ev for k, v in s.items() for p in v if p.inst not in ('box', 'tick', 'mute')}
        c = clashes(ev, .9 * pc.bpm / 72)
        if c: warn.append((n, 'clash', c[:6]))
    for n, (b, s) in it.get('shots', {}).items(): rend(n, b, s)
    first = next(iter(it['loops'])); lb = it['loops'][first][0]; ib = it['intro'][0] if it.get('intro') else 0
    base = {n: sumst({k: v for k, v in blocks[n][1].items() if k not in it.get('alt', ())}) for n in blocks}
    ref = fold(base[first], pc.smp(lb * bar)); g = 10 ** ((it.get('lufs', TARGET) - lufs(np.tile(ref, (2, 1)))) / 20)
    pk = max(np.abs(x).max() for x in base.values()) * g
    lim = 10 ** (-2.0 / 20)
    if pk > lim: warn.append(('gain', f'峰值限制 {20*np.log10(lim/pk):.1f} dB')); g *= lim / pk
    d = f'{wd}/{ID}'; files = {}; pad = np.zeros((1, 2))
    def out(path, stems, info, loop=None, a=None, b=None):
        x = sumst({k: v for k, v in stems.items() if k not in it.get('alt', ())}) * g; wav(f'{d}/{path}.wav', x, loop)
        for k, v in stems.items():
            if len(stems) > 1: wav(f'{d}/stems/{path}__{k}.wav', v * g, loop)
        files[path + '.wav'] = {**info, **measure(x, a, b), 'stems': [f'stems/{path}__{k}.wav' for k in stems] if len(stems) > 1 else []}
        q = lambda z: np.round(np.clip(z, -1, 1) * 8388607)
        files[path + '.wav']['stem_sum_err_lsb'] = int(np.abs(q(x) - sum(q(v * g) for k, v in stems.items() if k not in it.get('alt', ()))).max())
        return x
    folded = {}
    for n in it['loops']:
        b, s = blocks[n]; L = pc.smp(b * bar); bi = ib if n == first or it.get('intro_all') else 0
        I = blocks['intro'][1] if bi else {}
        z = {}; st = {}
        for k in list(dict.fromkeys(list(s) + list(I))):
            z[k], la, lz, st[k] = build_main(pc, I.get(k, np.zeros((1, 2))), s.get(k, np.zeros((1, 2))), bi, b)
        if n == first or not it.get('subset') or not set(s) <= set(blocks[first][1]): out(f'{ID}_{n}_main', z, dict(kind='main', bars=bi + b + 2, loop_start=la, loop_end_exclusive=lz, body_start=pc.smp(bi * bar)), (la, lz), la, lz)
        x = sumst({k: v for k, v in st.items() if k not in it.get('alt', ())}) * g; wav(f'{d}/{ID}_{n}_loop.wav', x, (0, L)); files[f'{ID}_{n}_loop.wav'] = dict(kind='loop', bars=b, loop_start=0, loop_end_exclusive=L, **measure(x, 0, L)); folded[n] = x
        t3 = np.tile(x, (3, 1)); files[f'{ID}_{n}_loop.wav']['triple_seams'] = [round(seam(np.roll(t3, -L // 2, 0), 0, len(t3)), 3), round(seam(t3, 0, L), 3), round(seam(t3, L, 2 * L), 3)]
    for n, (b, s) in it.get('shots', {}).items():
        T = pc.smp(b * bar) + int(6.5 * SR); y = {k: v[:T] for k, v in s2.items()} if (s2 := blocks[n][1]) else {}
        e = sumst(y); nz = np.nonzero(np.abs(e).max(1) > 3e-6)[0]; T = min(T, nz[-1] + 480 if len(nz) else SR); f = np.ones(T); f[-480:] = np.linspace(1, 0, 480)
        out(f'{ID}_{n}', {k: v[:T] * f[:, None] for k, v in y.items()}, dict(kind='oneshot', bars=b))
    # 試聽：每一塊以線性渲染疊接，尾音自然跨段
    seq = []; t = 0
    for step in it.get('audition') or ((['intro'] if ib else []) + [first, first] + (['end'] if 'end' in it.get('shots', {}) else [])):
        nm, *ov = step.split('+'); nm, _, br = nm.partition(':'); b = float(br) if br else blocks[nm][0]; X = base[nm]
        if br: k = pc.smp(b * bar); X = X[:k + SR // 3].copy(); X[k - SR // 5:] *= np.linspace(1, 0, len(X) - k + SR // 5)[:, None]
        seq.append((pc.smp(t * bar), X * g))
        for o in ov: o, _, at = o.partition('@'); seq.append((pc.smp((t + float(at or 0)) * bar), base[o] * g))
        t += b
    A = mixat(pc.smp(t * bar) + 5 * SR, seq); pk = np.abs(A).max()
    if pk > lim: A *= lim / pk
    A[-SR:] *= np.linspace(1, 0, SR)[:, None]; aac(f'{ad}/{ID}_試聽.m4a', A)
    np.save(f'{wd}/.{ID}_aud.npy', A.astype(np.float32))
    man = dict(id=ID, title=it['title'], bpm=it['bpm'], meter=it.get('meter', f'{bar}/4'), key=it['key'], sample_rate=SR, trigger=it['trig'], recover=it['rec'], notes=it.get('notes', ''), gain_db=round(20 * np.log10(g), 2), alt_stems=list(it.get('alt', ())), bar_samples=pc.smp(bar), events=it.get('events', {}), unverified=it.get('unv', ''), audition=f'{ID}_試聽.m4a', audition_sec=round(len(A) / SR, 2), files=files)
    json.dump(man, open(f'{d}/{ID}_manifest.json', 'w'), ensure_ascii=False, indent=1)
    s = [f'{ID} {it["title"]} {time.time()-t0:.0f}s']
    for n, f in files.items(): s.append(f'   {n:34} {f["sec"]:7.2f}s LUFS {f["lufs"]:6} TP {f["tp"]:5} mono {f["mono_delta"]:+.1f} phone {f["phone_delta"]:+.1f} dc {f["dc"]:.0e}' + (f' seam {f["seam"]}' if 'seam' in f else '') + (f' x3 {f["triple_seams"]}' if 'triple_seams' in f else '') + (f' sumerr {f["stem_sum_err_lsb"]}' if 'stem_sum_err_lsb' in f else ''))
    # 分軌輕重（循環段，未加權前的 LUFS）
    s.append('   stems ' + ' '.join(f'{k}:{lufs(v * g):.0f}' for k, v in blocks[first][1].items())); s += [f'   !! {w}' for w in warn]
    return '\n'.join(s)

if __name__ == '__main__':
    mod, wd, ad, *ids = sys.argv[1:]; sys.path.insert(0, os.path.dirname(os.path.abspath(mod))); mod = os.path.basename(mod).removesuffix('.py')
    os.makedirs(wd, exist_ok=True); M = importlib.import_module(mod); ids = ids or list(M.PIECES)
    order = sorted(ids, key=lambda i: -sum(b * (1 + len(s)) for b, s in M.PIECES[i]()['loops'].values()))   # 重的先跑
    with Pool(4) as p:
        for r in p.imap_unordered(build, [(mod, wd, ad, i) for i in order]): print(r, flush=True)
