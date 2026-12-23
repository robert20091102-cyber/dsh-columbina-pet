"""用法: verify.py <WAV 目錄> <試聽目錄>　重新讀取已寫出的檔案做獨立複驗。"""
import sys, json, glob, os, struct, subprocess
import numpy as np
from multiprocessing import Pool
def rd(p):
    b = open(p, 'rb').read(); i = 12; lp = None; x = None
    while i < len(b) - 8:
        k, n = b[i:i + 4], struct.unpack('<I', b[i + 4:i + 8])[0]; d = b[i + 8:i + 8 + n]
        if k == b'fmt ': f = struct.unpack('<HHIIHH', d[:16]); assert f[1] == 2 and f[2] == 48000 and f[5] == 24
        if k == b'smpl': lp = struct.unpack('<2I', d[44:52])
        if k == b'data': r = np.frombuffer(d, np.uint8).reshape(-1, 3); x = (r[:, 0].astype(np.int32) | r[:, 1].astype(np.int32) << 8 | r[:, 2].astype(np.int8).astype(np.int32) << 16).reshape(-1, 2)
        i += 8 + n + n % 2
    return x, lp
def chk(m):
    d = json.load(open(m)); w = os.path.dirname(m); e = []; alt = d['alt_stems']; n = 0
    for f, i in d['files'].items():
        x, lp = rd(f'{w}/{f}'); n += 1
        if len(x) != i['samples']: e.append(f + ' 長度不符')
        if np.abs(x).max() >= 8388607: e.append(f + ' 削波')
        if np.abs(x[-1]).max() > 40 and i['kind'] == 'oneshot': e.append(f + ' 尾端未歸零')
        if i['kind'] in ('main', 'loop'):
            if lp != (i['loop_start'], i['loop_end_exclusive'] - 1): e.append(f + ' smpl 不符')
        if i['kind'] == 'main':
            y, _ = rd(f'{w}/{f.replace("_main", "_loop")}'); B = int(d['meter'].split('/')[0]) * 60 * 48000 / d['bpm']; P = round(2 * B); a, b = i['loop_start'], i['loop_end_exclusive']
            if b - a != len(y) or abs(len(y) - round(len(y) / B) * B) > .5 + 1e-6: e.append(f + ' 循環非整小節')
            z = np.abs(x[a:b] - np.roll(y, -P, 0)).max()
            if z > 1: e.append(f'{f} 與 loop 不一致 {z}')
        s = [rd(f'{w}/{q}')[0] for q in i.get('stems', [])]; n += len(s)
        if s and {len(q) for q in s} != {len(x)}: e.append(f + ' 分軌長度不一')
        if s and (z := np.abs(sum(q for q, nm in zip(s, i['stems']) if nm.split('__')[1][:-4] not in alt) - x).max()) > 8: e.append(f'{f} 分軌相加差 {z}')
        for q, nm in zip(s, i.get('stems', [])):
            if np.abs(q).max() < 200: e.append(nm + ' 幾乎無聲')
    p = f'{A}/{d["audition"]}'; s = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
    if abs(s - d['audition_sec']) > .1: e.append('試聽長度不符')
    return d['id'], n, e
W, A = sys.argv[1:3]
if __name__ == '__main__':
    with Pool(4) as p: R = p.map(chk, sorted(glob.glob(f'{W}/*/*_manifest.json')), 1)
    for i, n, e in R: print(i, n, '檔', 'OK' if not e else e)
    print('總檔數', sum(r[1] for r in R), '錯誤', sum(len(r[2]) for r in R))
