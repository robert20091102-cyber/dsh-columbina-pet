"""渲染入口：python3 src/build.py [E01 E02 ...]（省略＝全部）
環境變數 KEY=半音移調；TEMPOS=84,108,144 可改。輸出到 out/。"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf
import engine as e, render as R
from score import CUES

KEY = int(os.environ.get('KEY', 0)); TEMPOS = tuple(int(x) for x in os.environ.get('TEMPOS', '84,108,144').split(','))
OUT = os.environ.get('OUT', os.path.join(e.ROOT, 'out'))


def one(a):
    cid, bpm = a; c = CUES[cid]; tag = 'free' if c['secs'] else str(bpm); d = os.path.join(OUT, 'wav', tag, cid); os.makedirs(d, exist_ok=True)
    st = {k: R.stem(cid, k, bpm, KEY) for k in c['stems']}; rows = []; n0, n = R.length(c, bpm)
    def put(name, x):
        assert np.isfinite(x).all() and np.abs(x).max() < .98, (cid, name, np.abs(x).max())
        sf.write(os.path.join(d, name + '.wav'), x, R.SR, subtype='PCM_24')
    for k, x in st.items():
        put(f'{cid}_{tag}_stem_{k}', x); rows.append(dict(kind='stem', name=k, peak=float(20 * np.log10(np.abs(x).max() + 1e-9)), lufs=R.lufs(x)))
    if cid != 'HOST_DEMO':
        for k, sn in c['mixes'].items():
            if R.alias(c, k): continue                          # 與單一分軌完全相同，不重複輸出
            x = R.mix(st, sn); put(f'{cid}_{tag}_mix_{R.code(k)}', x); rows.append(dict(kind='mix', name=k, peak=float(20 * np.log10(np.abs(x).max() + 1e-9)), lufs=R.lufs(x)))
    return cid, tag, n0, n, rows, sorted(e.USED)


if __name__ == '__main__':
    sel = sys.argv[1:]; ids = [k for k in CUES if not sel or any(k.startswith(s) for s in sel)]
    with Pool(4) as P:
        G = R.gains(); miss = [(c, s) for c in ids for s in CUES[c]['stems']]
        G.update(dict(P.imap_unordered(R.measure, miss))); json.dump(dict(sorted(G.items())), open(R.GAINS, 'w'), indent=0)
    with Pool(4) as P:
        J = [(c, t) for c in ids for t in ((108,) if CUES[c]['secs'] else TEMPOS)]
        res = P.map(one, J, chunksize=1)
    p = os.path.join(OUT, 'render.json'); db = json.load(open(p)) if os.path.exists(p) else {}
    for cid, tag, n0, n, rows, used in res:
        db[f'{cid}@{tag}'] = dict(n_music=n0, n_file=n, rows=rows, used=used)
        print(cid, tag, n0, n, ' '.join(f"{r['name']}:{r['lufs']:.0f}/{r['peak']:.0f}" for r in rows))
    json.dump(db, open(p, 'w'), ensure_ascii=False, indent=0)
