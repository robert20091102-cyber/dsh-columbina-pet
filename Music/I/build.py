#!/usr/bin/env python3
"""python3 build.py [ID…] → 48 kHz/24-bit WAV、量測、完成表、試聽、每批串接試音。需先建好 ../A 的取樣快取（BANK）。"""
import sys, os, json, csv, subprocess, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from score import *; from engine import meter; from meta import META, BATCH
OUT = os.environ.get('OUT', '/tmp/a_out')+'/I'; H = os.path.dirname(os.path.abspath(__file__))
def render(j):
    i, v, body, tail, tgt, stems, note, beat, bpb = V[j]; s = Song(f'{i}_{v}', beat, body, bpb=1, loop=False, tail=tail); raw = {k: sum(s.part(q) for q in ps) for k, ps in stems.items()}
    m = sum(raw.values()); g = min(db(tgt-meter.lufs(m)), db(-1.05-meter.tp(m))); q = {k: np.round(x*g*2**23)/2**23 for k, x in raw.items()}; m = m*g
    os.makedirs(f'{OUT}/stems', exist_ok=True); W = lambda p, x: sf.write(p, x, SR, subtype='PCM_24'); n = f'{i}_{v}'; W(f'{OUT}/{n}.wav', m)
    if len(q) > 1: W(f'{OUT}/stems/{n}_mel.wav', q['mel']); W(f'{OUT}/{i}_bed'+(v[4:] if v.startswith('open_') else '')+'.wav', q['bed'])
    a = np.abs(m).max(1); e = np.convolve(a, np.ones(480)/480, 'same'); on = int(np.argmax(a > a.max()*.05)); aud = int(len(e)-np.argmax(e[::-1] > e.max()*.01))
    c = []; ev = [(e_['beat'], e_['beat']+e_['dur'], e_['n']+(e_['gliss'][2] if e_['gliss'] else 0), abs(e_['cents']) > 0) for ps in stems.values() for q_ in ps if not isinstance(q_.inst, (One, Felt)) for e_ in q_.ev]
    for x in range(len(ev)):
        for y in ev[x+1:]:
            if min(ev[x][1], y[1])-max(ev[x][0], y[0]) > .12 and round(abs(ev[x][2]-y[2]), 1) in (1, 13): c.append((ev[x], y))
    F = np.abs(np.fft.rfft(m.mean(1)))**2; f = np.fft.rfftfreq(len(m), 1/SR)
    return dict(ID=i, 版本=v, 檔名=n+'.wav', 檔長秒=round(len(m)/SR, 3), 檔長sample=len(m), 可聽長度秒=round(aud/SR, 2), 起音ms=round(on/48, 1), LUFS=round(meter.lufs(m), 1), 真峰值dBTP=round(meter.tp(m), 1), 單聲道損失LU=round(meter.mono(m)['loss'], 1), 分軌相加誤差dB=round(20*np.log10(np.abs(sum(q.values())-m).max()+1e-12)), 三千Hz以上能量dB=round(10*np.log10(F[f > 3000].sum()/F.sum()+1e-12)), 說明=note, _c=[str(z) for z in c])
def enc(w, o, br='96k'): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-c:a', 'aac', '-b:a', br, '-movflags', '+faststart', o], check=True)
def medley(k, R):
    ids = BATCH[k]; o = []; A = os.environ['OUT']+'/A02-A06/A02_lab_recycle.wav'
    for i in ids:
        for r in [r for r in R if r['ID'] == i]:
            x, _ = sf.read(f"{OUT}/{r['檔名']}"); o += [x, np.zeros((int(.7*SR), 2))]
            if i == 'I12' and r['版本'] == 'open' and os.path.exists(A):    # 示範：四拍之後由基地首拍接完
                b, _ = sf.read(A); o.pop(); y = np.zeros((160000+8*40000, 2)); y[:len(x)] += x; b = b[:8*40000].copy(); b[-96000:] *= np.linspace(1, 0, 96000)[:, None]; y[160000:] += b; o[-1] = y; o.append(np.zeros((SR, 2)))
        if i == 'I07':     # 示範：剛缺電 0.35 秒就復電，I06 以 80 ms 淡出讓位
            a, _ = sf.read(f'{OUT}/I06_open.wav'); b, _ = sf.read(f'{OUT}/I07_open.wav'); n = int(.35*SR); y = np.zeros((n+len(b), 2)); a = a[:n+3840].copy(); a[n:] *= np.linspace(1, 0, 3840)[:, None]; y[:len(a)] += a; y[n:] += b; o += [y, np.zeros((int(.7*SR), 2))]
        o.append(np.zeros((int(.8*SR), 2)))
    x = np.concatenate(o); w = f'{OUT}/medley_{ids[0]}-{ids[-1]}.wav'; sf.write(w, x, SR, subtype='PCM_24'); enc(w, f'{H}/listen/串接試音_{ids[0]}-{ids[-1]}.m4a', '128k'); print('串接', ids, round(len(x)/SR, 1), 's peak', round(np.abs(x).max(), 2))
if __name__ == '__main__':
    os.makedirs(f'{H}/listen', exist_ok=True)
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(render, range(len(V)), chunksize=4))
    for r in R:
        c = r.pop('_c'); print(r['檔名'], r['檔長秒'], '可聽', r['可聽長度秒'], '起音', r['起音ms'], 'ms', r['LUFS'], r['真峰值dBTP'], 'mono', r['單聲道損失LU'], 'sum', r['分軌相加誤差dB'], '>3k', r['三千Hz以上能量dB'], '衝突 '+str(c) if c else ''); enc(f"{OUT}/{r['檔名']}", f"{H}/listen/{r['檔名'][:-4]}.m4a")
    T = []
    for r in R:
        m = META[r['ID']]; T.append(dict(ID=r['ID'], 名稱=m[0], **{k: r[k] for k in r if k not in ('ID', '說明')}, 拍速='72 BPM 四拍' if r['ID'] == 'I12' else '自由（依事件）', 拍號='4/4' if r['ID'] == 'I12' else '—', 調性=m[1], 起點sample=0, 迄點sample=160000 if r['ID'] == 'I12' else r['檔長sample'], 觸發=m[2]+('；'+r['說明'] if r['說明'] else ''), 回復=m[3], 冷卻秒=m[4]))
    with open(f'{H}/catalog.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.DictWriter(f, T[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(T)
    t = open(f'{H}/完成表_head.md').read()
    for i, m in META.items():
        t += f"\n### {i} {m[0]}（{m[1]}）\n\n觸發：{m[2]}。回復：{m[3]}。同類冷卻 {m[4]} 秒。\n\n| 檔名 | 檔長 s | 可聽 s | 起→迄 sample | LUFS／dBTP | 備註 |\n|---|---|---|---|---|---|\n"+''.join(f"| `{r['檔名']}` | {r['檔長秒']} | {r['可聽長度秒']} | 0→{r['迄點sample']} | {r['LUFS']}／{r['真峰值dBTP']} | {next(q['說明'] for q in R if q['檔名'] == r['檔名']) or '—'} |\n" for r in T if r['ID'] == i)
        t += f"\n無旋律底層：`{i}_bed*.wav`；`open` 版 ＝ 底層＋`stems/{i}_open*_mel.wav`，同起點同長度。\n"
    open(f'{H}/完成表.md', 'w').write(t)
    for k in BATCH: medley(k, R)
