"""用法: finish.py <組名> <WAV 目錄> <組目錄> <批次定義 '01=H01,H02,H03'>...
產生完成表.md／完成表.csv、每批串接試音、每批 WAV 壓縮包（超過上限自動分卷）。"""
import sys, os, json, csv, glob, zipfile
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import SR, aac, lufs
grp, wd, gd, *bs = sys.argv[1:]; LIM = 95 * 2 ** 20
def pack(b):
    name, ids = b.split('='); ids = ids.split(','); g = [np.load(f'{wd}/.{i}_aud.npy') for i in ids]
    cat = np.concatenate([z for x in g for z in (x, np.zeros((int(1.2 * SR), 2), np.float32))]); aac(f'{gd}/試聽/{grp}_批次{name}_串接試音.m4a', cat, '80k')
    vols = []; z = None
    for i in ids:
        for root, _, fs in sorted(os.walk(f'{wd}/{i}')):
            for f in sorted(fs):
                p = os.path.join(root, f)
                if z is None or os.path.getsize(vols[-1]) + .85 * os.path.getsize(p) > LIM:
                    if z: z.close()
                    vols.append(f'{wd}/明早六點_{grp}_批次{name}_WAV_{len(vols)+1:02}.zip'); z = zipfile.ZipFile(vols[-1], 'w', zipfile.ZIP_DEFLATED, compresslevel=1)
                z.write(p, os.path.relpath(p, wd))
    z.close(); return vols, len(cat) / SR
if bs:
    with ThreadPoolExecutor(4) as ex:
        for v, s in ex.map(pack, bs): print(f'{s:.0f}s', *[f'{x} {os.path.getsize(x)/2**20:.0f}MB' for x in v], sep='\n  ')
def bar(d): b = int(d['meter'].split('/')[0]) * 60 * SR / d['bpm']; return f'{b:.0f}' if abs(b - round(b)) < 1e-6 else f'{b:.3f}（循環總長取最接近的整數 sample，誤差 ≤0.5）'
rows = []; md = []
for m in sorted(glob.glob(f'{wd}/*/*_manifest.json')):
    d = json.load(open(m)); md += [f'\n### {d["id"]}　{d["title"]}', '', f'- 拍速 {d["bpm"]} BPM｜拍號 {d["meter"]}｜調性 {d["key"]}｜一小節 {bar(d)} samples｜全曲共用增益 {d["gain_db"]} dB',
        f'- 觸發：{d["trigger"]}', f'- 回復：{d["recover"]}'] + ([f'- 說明：{d["notes"]}'] if d['notes'] else []) + ([f'- 事件位置：' + '；'.join(f'{k}＝{v}' for k, v in d['events'].items())] if d['events'] else []) + ([f'- 不在混音母帶內的替換分軌：{"、".join(d["alt_stems"])}'] if d['alt_stems'] else []) + [
        f'- 試聽：`試聽/{d["audition"]}`（{d["audition_sec"]} 秒）', f'- 未驗：未經人耳試聽；未在遊戲引擎內測試。{d["unverified"]}', '', '| 檔案 | 類型 | 小節 | 秒 | samples | 循環起 | 循環終（不含） | LUFS | 真峰值 dBTP | 單聲道差 | 300 Hz 以上差 | 接縫 | 分軌數 | 相加誤差 LSB |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for f, i in d['files'].items():
        r = [f, i['kind'], i['bars'], i['sec'], i['samples'], i.get('loop_start', '—'), i.get('loop_end_exclusive', '—'), i['lufs'], i['tp'], i['mono_delta'], i['phone_delta'], max(i['triple_seams']) if 'triple_seams' in i else i.get('seam', '—'), len(i.get('stems', [])), i.get('stem_sum_err_lsb', '—')]
        md.append('| ' + ' | '.join(map(str, r)) + ' |'); rows.append([d['id'], d['title'], d['bpm'], d['meter'], d['key'], '自製合成，原創，無取樣'] + r + [d['trigger'], d['recover'], '未經人耳試聽；未在引擎測試。' + d['unverified']])
head = open(f'{gd}/engine_note.md').read() if os.path.exists(f'{gd}/engine_note.md') else ''
open(f'{gd}/完成表.md', 'w').write(head + '\n'.join(md) + '\n')
with open(f'{gd}/完成表.csv', 'w', encoding='utf-8-sig', newline='') as h:
    w = csv.writer(h); w.writerow('ID 名稱 BPM 拍號 調性 來源授權 檔案 類型 小節 秒 samples 循環起 循環終不含 LUFS 真峰值 單聲道差dB 高於300Hz差dB 接縫比 分軌數 相加誤差LSB 觸發 回復 未驗'.split()); w.writerows(rows)
bad = [r[6] for r in rows if (r[17] != '—' and r[17] > 1.0) or r[14] > -1.0 or (r[19] != '—' and r[19] > 8) or abs(r[15]) > 3]
print('檔案數', len(rows), '需注意:', bad)
