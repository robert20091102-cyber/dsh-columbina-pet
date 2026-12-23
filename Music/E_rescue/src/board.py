"""產生觸發試聽板的資料與 FLAC（108 BPM）到 out/board/。頁面本體是 board/index.html。"""
import json, os, shutil
from multiprocessing.pool import ThreadPool
import soundfile as sf, engine as e, render as R
from score import CUES
from demo import rd, OUT
from catalog import ROLE
D = os.path.join(OUT, 'board'); os.makedirs(os.path.join(D, 'a'), exist_ok=True); jobs = []; J = []
for cid, c in CUES.items():
    n0, n = R.length(c, 108); q = dict(id=cid, t=c['title'].split('｜')[-1], loop=c['loop'], beats=c['beats'] if not c['secs'] else round(c['secs'] * 1.8, 2), fade=c['meta'].get('fadein', 0), trig=c['meta']['trigger'], rec=c['meta']['recover'], n=n0)
    q['mixes'] = [dict(k=R.code(k), t=k, g={s: round(R.db(v), 4) for s, v in sn.items() if v > -60}) for k, sn in c['mixes'].items()]
    if c['loop']:
        q['stems'] = [dict(k=k, lead=k in ROLE, note=s['note'], on=sorted({(round(x['b'] % 32, 2), min(round(x['d'], 2), 9)) for x in s['notes']})) for k, s in c['stems'].items()]; jobs += [(cid, 'stem', k, k) for k in c['stems']]
    else: jobs += [(cid, 'stem' if R.alias(c, k) else 'mix', R.alias(c, k) or R.code(k), R.code(k)) for k in c['mixes']]
    J.append(q)
def put(j): sf.write(os.path.join(D, 'a', f'{j[0]}.{j[3]}.flac'), rd(j[0], 108, j[1], j[2]), 48000, subtype='PCM_16')
with ThreadPool(4) as P: P.map(put, jobs)
json.dump(J, open(os.path.join(D, 'cues.json'), 'w'), ensure_ascii=False)
shutil.copy(os.path.join(e.ROOT, 'board', 'index.html'), D)
print(len(jobs), 'files', round(sum(os.path.getsize(os.path.join(D, 'a', f)) for f in os.listdir(os.path.join(D, 'a'))) / 1e6, 1), 'MB')
