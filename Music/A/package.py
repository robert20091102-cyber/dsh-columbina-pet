#!/usr/bin/env python3
"""用法: python3 package.py table          產生 完成表.md、catalog.csv、spec/*.json
        python3 package.py listen <ID…>    產生手機試聽 listen/*.m4a（AAC 112k，僅供試聽，循環點以 PCM 為準）"""
import sys, os, json, glob, csv, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
from catalog import C
OUT = os.environ['OUT']; H = os.path.dirname(os.path.abspath(__file__))
def reps(): return [json.load(open(p)) for p in sorted(glob.glob(f'{OUT}/A*/report.json'))]
def table():
    rows = []
    for r in reps():
        for k, m in r['mixes'].items():
            if k not in C: print('缺說明', k); continue
            i, key, trig, back = C[k]; bpm = '無節拍' if 'seam_' in k else f"{r['bpm']:.4f}".rstrip('0').rstrip('.')
            rows.append(dict(ID=i, 檔名=k+'.wav', 拍速=bpm, 拍號='—' if 'seam_' in k else '4/4', 調性=key, 小節='—' if 'seam_' in k else r['bars'], 長度秒=round(r['L']/48000, 3), 循環='是' if r['loop'] else '單次', 起點sample=0, 迄點sample=r['body'], 檔案總sample=r['L'], LUFS=round(m['lufs'], 1), 真峰值dBTP=round(m['tp'], 1), 單聲道損失LU=round(m['mono']['loss'], 1), 分軌相加誤差dB=round(m['sum_err_db']), 分軌='＋'.join(m['stems']), 觸發=trig, 回復=back))
    rows.sort(key=lambda x: x['ID'])
    with open(f'{H}/catalog.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    t = open(f'{H}/完成表_head.md').read()+'\n'
    for i in sorted({x['ID'] for x in rows}):
        t += f'\n### {i}\n\n| 檔名 | 拍速 | 小節／長度 | 起→迄 sample | LUFS／dBTP | 觸發 | 回復 |\n|---|---|---|---|---|---|---|\n'
        for x in rows:
            if x['ID'] == i: t += f"| `{x['檔名']}` | {x['拍速']}・{x['拍號']}・{x['調性']} | {x['小節']}／{x['長度秒']} s {'循環' if x['循環'] == '是' else '單次'} | 0→{x['迄點sample']}{'' if x['循環'] == '是' else '（檔長 '+str(x['檔案總sample'])+'）'} | {x['LUFS']}／{x['真峰值dBTP']} | {x['觸發']} | {x['回復']} |\n"
    open(f'{H}/完成表.md', 'w').write(t); os.makedirs(f'{H}/spec', exist_ok=True)
    for r in reps(): shutil.copy(f"{OUT}/{r['song']}/notes.json", f"{H}/spec/{r['song']}_notes.json")
    print(len(rows), '列')
def enc(a): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a[0], '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart', a[1]], check=True)
def listen(ids):
    os.makedirs(f'{H}/listen', exist_ok=True); J = []
    for r in reps():
        for k in r['mixes']:
            if k in C and C[k][0] in ids: J.append((f"{OUT}/{r['song']}/{k}.wav", f'{H}/listen/{k}.m4a'))
    with ThreadPoolExecutor(4) as ex: list(ex.map(enc, J)); print(len(J), '個試聽檔')
if __name__ == '__main__': table() if sys.argv[1] == 'table' else listen(sys.argv[2:])
