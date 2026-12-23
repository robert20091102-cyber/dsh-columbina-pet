#!/usr/bin/env python3
"""串燒頻譜圖：python spec.py C01  → out/C01_*/spec.png（只供自查）"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import stft
HERE = os.path.dirname(os.path.abspath(__file__))
for tid in sys.argv[1:]:
    d = next(HERE + '/out/' + x for x in os.listdir(HERE + '/out') if x.startswith(tid))
    M = json.load(open(f'{d}/{tid}.json', encoding='utf-8'))
    x = np.load(f'{d}/demo.npy').mean(1)
    f, t, Z = stft(x, 48000, nperseg=8192, noverlap=4096)
    S = 20 * np.log10(np.abs(Z) + 1e-7)
    fig, ax = plt.subplots(2, 1, figsize=(20, 8), height_ratios=(3, 1), sharex=True)
    ax[0].pcolormesh(t[::2], f[2:1800], S[2:1800, ::2], vmin=-100, vmax=-30, cmap='magma')
    ax[0].set_yscale('log'); ax[0].set_ylim(30, 10000)
    n = 4800; e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1))
    ax[1].plot(np.arange(len(e)) * .1, 20 * np.log10(e + 1e-6)); ax[1].set_ylim(-60, -10)
    for p in M['demo']:
        for v in p['events']:
            ax[0].axvline(v['t'], color='w', lw=.6); ax[0].text(v['t'], 9000, f"{v['sec']} {v['state'][:2]}", color='w')
        ax[0].axvline(p['boss_downbeat'], color='c')
    fig.tight_layout(); fig.savefig(f'{d}/spec.png', dpi=60); plt.close(fig)
