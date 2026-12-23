#!/usr/bin/env python3
"""python build.py L01 L03a …（不寫就是全部）→ masters/（48 kHz 24-bit WAV、分軌、MIDI）、data/*.json、試聽/*.m4a。需要 ffmpeg。"""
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
from engine.score import SR, render, midi, blocks, lufs      # noqa: E402
from retry import simulate                                    # noqa: E402
ALL = ['L01', 'L02', 'L03a', 'L03b', 'L03c', 'L04', 'L05', 'L06']


def track(i):
    m = importlib.import_module('tracks.' + i[:3].lower())
    return next(t for t in m.TRACKS if t.ID == i) if hasattr(m, 'TRACKS') else m


def wav(path, x, loop):
    """24-bit PCM；循環檔含 smpl 循環點 (0 → N-1，含端點)"""
    q = np.clip(np.round(x.astype(np.float64) * 8388608), -8388608, 8388607).astype('<i4')
    d = q.reshape(-1, 1).view('u1').reshape(-1, 4)[:, :3].tobytes()
    ch = b'fmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 6, 6, 24)
    if loop:
        ch += b'smpl' + struct.pack('<I9I6I', 60, 0, 0, round(1e9 / SR), 60, 0, 0, 0, 1, 0, 0, 0, 0, len(x) - 1, 0, 0)
    body = b'WAVE' + ch + b'data' + struct.pack('<I', len(d)) + d
    with open(path, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', len(body)) + body)


def m4a(path, x, kb=160):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', f'{kb}k', '-movflags', '+faststart', path], input=np.asarray(x, np.float32).tobytes(), check=True)


def fade(x, a=.02, b=2.):
    x = x.copy()
    i, j = int(a * SR), int(b * SR)
    x[:i] *= np.linspace(0, 1, i)[:, None]
    x[-j:] *= np.cos(np.linspace(0, np.pi / 2, j))[:, None] ** 2
    return x


def env(n, pts):
    """pts: [(秒, 0/1)]，每次用 40 ms 走到"""
    g, cur = np.zeros(n), pts[0][1]
    g[:] = cur
    k = int(.04 * SR)
    for t, v in pts[1:]:
        i = int(t * SR)
        g[i:] = v
        g[i:i + k] = cur + (v - cur) * np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        cur = v
    return g[:, None]


def previews(t, out, mix):
    """回傳 {說明: 波形}"""
    i, bar = t.ID, 240 / t.BPM * SR
    if i == 'L06':
        w, l, r = mix['win'], mix['lose'], mix['review']
        gap = np.zeros((SR, 2), np.float32)
        return {'勝版接戰報': np.concatenate([w, fade(np.concatenate([r, r[:int(2 * bar)]]))]), '負版接戰報': np.concatenate([l, fade(r)]), '只聽最後四小節_勝後負': np.concatenate([w[int(12 * bar):], gap, l[int(12 * bar):]])}
    s, st = out['loop']
    if i == 'L05':
        shots = {k: mix[k] for k in ('tail_a', 'tail_b', 'enter')}
        b = 60 / t.BPM
        P = [4 * 4 * b + 1.3 * b, 8 * 4 * b + .4 * b, 8 * 4 * b + .9 * b, 8 * 4 * b + 1.5 * b, 12 * 4 * b + 3.6 * b]
        y, _ = simulate(st, shots, P, 17 * 4 * b)
        return {'重試模擬_按一次_連按三次_壓線按': fade(y), '一輪': np.concatenate([st['pulse'] + st['bass'] + st['mel_a'], fade(st['pulse'] + st['bass'] + st['mel_b'])])}
    x = mix['loop']
    y = {'一輪加接回': fade(np.concatenate([x, x[:int(8 * bar)]]))}
    if i == 'L02':
        q = mix['quiet_nodrum']
        y['有鼓轉無鼓'] = fade(np.concatenate([x[:int(6 * bar)], q[int(6 * bar):int(14 * bar)]]))
    if i == 'L04':
        k = s.N
        g1 = env(k, [(0, 1), (8 * bar / SR, 0), (16 * bar / SR, 1)])
        g2 = env(k, [(0, 0), (16 * bar / SR, 1), (24 * bar / SR, 0)])
        y['狀態_原樣_護衛成功_敵方接手_復原'] = fade(sum(st[z] for z in ('drums', 'bass', 'five', 'three')) + st['sharp'] * g1 + st['low'] * g2)
    return y


def build(i):
    t = track(i)
    out, cut = render(t)
    d = f'{HERE}/masters/{i}_{t.TITLE}'
    os.makedirs(d + '/stems', exist_ok=True)
    os.makedirs(f'{HERE}/試聽', exist_ok=True)
    off = getattr(t, 'DEFAULT_OFF', ())
    secs, mix = {}, {}
    for name, (s, st) in out.items():
        e = dict(bars=s.bars, loop=s.loop, music_samples=s.mus, file_samples=s.N, marks=s.marks, stems={})
        used = [k for k in t.STEMS if np.abs(st[k]).max() > 1e-6]
        for k in used:
            e['stems'][k] = f'stems/{i}_{name}_{k}.wav'
            wav(f'{d}/{e["stems"][k]}', st[k], s.loop)
        mix[name] = sum(st[k] for k in used if k not in off)
        if not (getattr(t, 'NO_FULL_MIX', False) and name == 'loop'):
            e['mix'] = f'{i}_{name}.wav'
            wav(f'{d}/{e["mix"]}', mix[name], s.loop)
        midi(t, s, f'{d}/{i}_{name}.mid')
        secs[name] = e
    alt = []
    for suf, sec, g, zh in getattr(t, 'MIXES', ()):
        st = out[sec][1]
        mix[suf] = sum(st[k] * np.float32(10 ** (v / 20)) for k, v in g.items())
        wav(f'{d}/{i}_{suf}.wav', mix[suf], out[sec][0].loop)
        alt.append(dict(file=f'{i}_{suf}.wav', section=sec, gains_db=g, name=zh))
    for zh, y in previews(t, out, mix).items():
        m4a(f'{HERE}/試聽/{i}_{t.TITLE}_{zh}.m4a', y)
    json.dump(dict(id=i, title=t.TITLE, place=t.PLACE, bpm=t.BPM, meter='4/4', key=t.KEY, sample_rate=SR, bits=24, stems=t.STEMS, default_off=list(off), sections=secs, alternates=alt, ref=[t.REF[0], list(t.REF[1])],
                   equal=getattr(t, 'EQUAL', ()), level_cut_db=round(cut, 1), folder=os.path.basename(d), tempo_locked_to_real_time=True, notes={n: [[c, round(b, 3), l, round(float(m), 2), round(float(v), 2)] for c, b, l, m, v in s.midi] for n, (s, _) in out.items()}),
              open(f'{HERE}/masters/{i}.meta.json', 'w', encoding='utf-8'), ensure_ascii=False)
    return i


if __name__ == '__main__':
    ids = sys.argv[1:] or ALL
    with ProcessPoolExecutor(min(3, len(ids))) as ex:
        for i in ex.map(build, ids):
            print(i, 'ok', flush=True)
