#!/usr/bin/env python3
"""接首領試聽：python join.py C01 …
從 B 組分支讀同編號開場（只讀），把第一拍對在 Dout 的迄 sample，產生 listen/<ID>_接B組開場.m4a。"""
import io, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from engine.export import rd24, aac, Q
from engine.score import SR, lufs, blocks
from pack import folder, meta
REF = os.environ.get('B_REF', 'origin/claude/hopeful-clarke-67qok5')
TOP = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip()


def git(*a):
    return subprocess.run(['git', '-C', TOP, '-c', 'core.quotepath=off', *a], capture_output=True, check=True).stdout


for t in sys.argv[1:]:
    b = 'B' + t[1:]
    fs = git('ls-tree', '-r', '--name-only', REF, 'Music/B/out').decode().split('\n')
    f = [x for x in fs if x.endswith(f'/mix/{b}_intro.ogg')]
    if not f:
        print(t, 'B 組還沒有這首'); continue
    y, sr = sf.read(io.BytesIO(git('show', f'{REF}:{f[0]}')))
    assert sr == SR
    J = json.loads(git('show', f'{REF}:' + next(x for x in fs if x.endswith(f'/{b}_loop.json'))))
    M = meta(t)
    s = M['sections']['Dout']
    x = rd24(f'{folder(t)}/{s["wav"]}') / Q
    e = s['end_sample']
    z = np.zeros((max(len(x), e + len(y)), 2))
    z[:len(x)] += x
    z[e:e + len(y)] += y
    z = z[:e + len(y)]
    z[-SR:] *= np.linspace(1, 0, SR)[:, None]
    a = z[e - int(.4 * SR):e]; c = z[e:e + int(.4 * SR)]
    assert J.get('bpm', M['bpm']) == M['bpm'], '拍速不同'
    print(t, 'B bpm', J.get('bpm'), J.get('key'), f'首領第一拍 {e / SR:.3f}s  D {lufs(blocks(x[:e])):.1f} → B 開場 {lufs(blocks(y)):.1f} LUFS  峰值 {20 * np.log10(np.abs(z).max()):.1f} dB  接點前後 {20 * np.log10(a.std() + 1e-9):.1f}/{20 * np.log10(c.std() + 1e-9):.1f} dB')
    aac(f'{folder(t)}/listen/{t}_接B組開場.m4a', z / max(1, np.abs(z).max() / .98), '192k', f'{t}→{b}')
