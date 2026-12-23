"""只留曲目實際用到（含輪替候選）的取樣。先跑過完整 build.py 再執行。"""
import json, os
import engine as e
u = set().union(*(x['used'] for x in json.load(open(os.path.join(e.ROOT, 'out', 'render.json'))).values()))
json.dump([r for r in e.INDEX if r['f'] in u], open(os.path.join(e.BANK, 'index.json'), 'w'), indent=0)
for r in e.INDEX:
    if r['f'] not in u: os.remove(os.path.join(e.BANK, r['f']))
print(len(e.INDEX), '->', len(u))
