#!/usr/bin/env python3
"""每三項一段串接試音：真的照遊戲方式切換（同位置交叉淡化、整小節接入），不是把檔案頭尾相接。python3 medley.py <批號>"""
import os, sys, subprocess, numpy as np, soundfile as sf
OUT = os.environ['OUT']; H = os.path.dirname(os.path.abspath(__file__)); BAR = 160000; B = 'A02-A06/'
# (檔案, 起始小節 0 起算, 小節數或 None=整檔含尾音, 每小節樣本)；同族相鄰段用 60 ms 交叉淡化
M = {1: ('A01-A03', [('A01/A01_opening', 0, 7, 1), (B+'A02_lab_recycle', 0, 8, 0), (B+'A02_lab_repair', 8, 8, 0), (B+'A02_lab_blackout', 16, 4, 0), (B+'A02_lab_recycle', 20, 12, 0), (B+'A03_outpost_before-first-truck', 0, 8, 0), (B+'A03_outpost', 8, 16, 0)]),
     2: ('A04-A06', [(B+'A03_outpost', 8, 8, 0), (B+'A04_settlement', 16, 16, 0), (B+'A04_settlement_night', 0, 8, 0), (B+'A04_settlement_short-shift_no-bassoon', 8, 8, 0), (B+'A05_military', 16, 8, 0), (B+'A05_military_guard-outside', 24, 8, 0), (B+'A06_region', 0, 16, 0), (B+'A06_region_contract', 16, 16, 0)]),
     3: ('A07-A09', [('A07/A07_A_before-link', 0, 8, 0), ('A07_seam_in/A07_seam_in', 0, 8, 1, 48000), ('A07/A07_B_linked', 8, 8, 0), ('A07_seam_out/A07_seam_out', 0, 8, 1, 48000), ('A07/A07_A_before-link', 0, 4, 0), ('A08/A08_hangar', 0, 4, 0, 115200), ('A08/A08_light', 4, 8, 0, 115200), ('A08/A08_heavy', 12, 8, 0, 115200), ('A08/A08_rescue', 4, 8, 0, 115200), ('A09/A09_map', 0, 12, 0, 144000), ('A09/A09_map_expedition', 12, 16, 0, 144000)]),
     4: ('A10-A12', [(B+'A04_settlement', 4, 4, 0), ('A10/A10_L3_night-shift', 8, 8, 0), ('A10/A10_L2', 16, 4, 0), ('A10/A10_L1', 20, 4, 0), ('A10/A10_L0_power-out', 24, 4, 0), (B+'A04_settlement', 28, 4, 0), ('A11/A11_ease', 0, 8, 0, 169412), ('A11/A11_hesitate', 8, 8, 0, 169412), ('A11/A11_disagree', 16, 8, 0, 169412), ('A12/A12_return_delivered', 0, 16, 1), (B+'A03_outpost', 0, 4, 0), ('A12/A12_return_halted', 0, 16, 1), (B+'A02_lab_blackout', 8, 4, 0), ('A12/A12_return_repairing', 0, 16, 1), (B+'A05_military', 16, 8, 0)])}
def make(segs, bar=BAR):
    tot = sum(s[2]*(s[4] if len(s) > 4 else bar) for s in segs)+48000*4; o = np.zeros((tot, 2)); at = 0; X = 2880
    for i, s in enumerate(segs):
        b = s[4] if len(s) > 4 else bar; x, _ = sf.read(f'{OUT}/{s[0]}.wav'); L = len(x); n = s[2]*b
        if s[3]: y = x[s[1]*b:]; o[at:at+len(y)] += y[:tot-at]                      # 單次檔：尾音疊進下一段
        else:
            k = np.arange(s[1]*b, s[1]*b+n+X) % L; y = x[k].copy(); 
            if i and not segs[i-1][3]: y[:X] *= np.sin(np.linspace(0, np.pi/2, X))[:, None]
            y[n:] *= np.cos(np.linspace(0, np.pi/2, X))[:, None]
            if i == len(segs)-1: f = min(n, 48000*5); y[n-f:n] *= np.linspace(1, 0, f)[:, None]**1.5; y[n:] = 0
            o[at:at+len(y)] += y
        at += n
    return o[:at+(48000*3 if segs[-1][3] else 4800)]
if __name__ == '__main__':
    n, segs = M[int(sys.argv[1])]; o = make(segs); w = f'{OUT}/medley_{n}.wav'; sf.write(w, o, 48000, subtype='PCM_24'); os.makedirs(f'{H}/listen', exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', f'{H}/listen/串接試音_{n}.m4a'], check=True); print(n, len(o)/48000, 'peak', np.abs(o).max())
