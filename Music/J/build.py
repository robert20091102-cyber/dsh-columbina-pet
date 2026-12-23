#!/usr/bin/env python3
"""python build.py J01 J02 …（不寫就是全部）→ masters/（48 kHz 24-bit WAV）、data/*.json、試聽/*.m4a。需要 ffmpeg。"""
import importlib
import json
import os
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine.amb import SR, Amb, lufs      # noqa: E402
TARGET, NAMES = -28., ['main', 'sparse1', 'sparse2', 'sparse3']
ZH = ['主版', '微疏', '疏', '極疏']


def wav(path, x, loop=True):
    """24-bit PCM，含 smpl 循環點 (0 → N-1，含端點)"""
    q = np.clip(np.round(x.astype(np.float64) * 8388608), -8388608, 8388607).astype('<i4')
    d = q.reshape(-1, 1).view('u1').reshape(-1, 4)[:, :3].tobytes()
    ch = b'fmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 6, 6, 24)
    if loop:
        ch += b'smpl' + struct.pack('<I9I6I', 60, 0, 0, round(1e9 / SR), 60, 0, 0, 0, 1, 0, 0, 0, 0, len(x) - 1, 0, 0)
    body = b'WAVE' + ch + b'data' + struct.pack('<I', len(d)) + d
    with open(path, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', len(body)) + body)


def m4a(path, x, kb=128):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', f'{kb}k', '-movflags', '+faststart', path], input=np.asarray(x, np.float32).tobytes(), check=True)


def preview_gain(x):
    """試聽檔固定 +10 dB；峰值會超過 -1.5 dBFS 時少加一點"""
    return min(10 ** .5, 10 ** (-1.5 / 20) / np.abs(x).max())


def build(i):
    t = importlib.import_module(f'tracks.{i.lower()}')
    a = Amb(t.T, t.SEED)
    S = t.render(a)
    mix = [sum(s['v'][k] for s in S.values() if s['on']) for k in range(4)]
    g = np.float32(10 ** ((TARGET - lufs(mix[0])) / 20))
    d = f'{HERE}/masters/{i}_{t.TITLE}'
    os.makedirs(d + '/stems', exist_ok=True)
    os.makedirs(f'{HERE}/試聽', exist_ok=True)
    mix = [m * g for m in mix]
    files, stems = [], {}
    for k in range(4):
        wav(f'{d}/{i}_{NAMES[k]}.wav', mix[k])
        files.append(f'{i}_{NAMES[k]}.wav')
    for n, s in S.items():
        e = dict(layer=s['layer'], name=s['zh'], default_on=s['on'], files=[], gain_db=[0, 0, 0, 0])
        dbs = getattr(s['v'], 'dbs', None)
        for k in range(1 if s['shared'] or dbs else 4):
            f = f'stems/{i}_stem_{n}{"" if k == 0 else "_" + NAMES[k]}.wav'
            wav(f'{d}/{f}', s['v'][k] * g)
            e['files'].append(f)
        if dbs:
            e['gain_db'] = dbs
        e['lufs'] = round(lufs(s['v'][0] * g), 1)
        stems[n] = e
    demo, states = [], []
    for q in t.STATES:
        y = mix[0] + g * (sum(S[n]['v'][0] for n in q['on']) if q['on'] else 0) - g * sum(S[n]['v'][0] for n in q['off'])
        wav(f'{d}/{i}_state_{q["id"]}.wav', y)
        files.append(f'{i}_state_{q["id"]}.wav')
        states.append(dict(q, file=files[-1]))
        # 示範：原狀態 9 秒 → 切換 → 12 秒 → 回復
        n, fo, fi = 30 * SR, int(q['fade_out'] * SR), int(q['fade_in'] * SR)
        c = np.zeros(n)
        c[9 * SR:21 * SR] = 1
        c[9 * SR:9 * SR + fo], c[21 * SR:21 * SR + fi] = np.linspace(0, 1, fo), np.linspace(1, 0, fi)
        off, on = np.cos(c * np.pi / 2)[:, None], np.sin(c * np.pi / 2)[:, None]
        z = mix[0][:n] + sum((off - 1) * S[m]['v'][0][:n] * g for m in q['off'])
        demo.append(z + sum(on * S[m]['v'][0][:n] * g for m in q['on']))
    # 稀疏度示範：同一時基每 14 秒換一級，2 秒等功率交叉
    n = 14 * SR
    v = np.concatenate([mix[k][k * n:(k + 1) * n] for k in range(4)])
    for k in range(1, 4):
        c = np.linspace(0, np.pi / 2, 2 * SR)[:, None]
        sl = slice(k * n, k * n + 2 * SR)
        v[sl] = mix[k - 1][sl] * np.cos(c) ** 2 + mix[k][sl] * np.sin(c) ** 2     # 內容相關，用等增益
    demo = [v] + demo
    pg = preview_gain(np.concatenate([mix[0]] + demo))
    for y in demo:
        r = SR // 2
        y[:r] *= np.linspace(0, 1, r)[:, None]
        y[-r:] *= np.linspace(1, 0, r)[:, None]
    m4a(f'{HERE}/試聽/{i}_{t.TITLE}_主版一輪.m4a', mix[0] * pg)
    m4a(f'{HERE}/試聽/{i}_{t.TITLE}_稀疏度與狀態.m4a', np.concatenate(demo) * pg)
    json.dump(dict(id=i, title=t.TITLE, place=t.PLACE, sample_rate=SR, bits=24, seconds=t.T, tempo=None, meter=None, key=None, loop_start=0, loop_end_exclusive=a.N, smpl_end_inclusive=a.N - 1,
                   variants=dict(zip(NAMES, ZH)), files=files, stems=stems, states=states, preview_gain_db=round(float(20 * np.log10(pg)), 1), folder=os.path.basename(d)),
              open(f'{HERE}/data/{i}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return i


if __name__ == '__main__':
    ids = sys.argv[1:] or [f'J0{k}' for k in range(1, 9)]
    with ProcessPoolExecutor(min(3, len(ids))) as ex:
        for i in ex.map(build, ids):
            print(i, 'ok', flush=True)
