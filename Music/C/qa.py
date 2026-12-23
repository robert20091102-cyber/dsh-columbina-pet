#!/usr/bin/env python3
"""檢查成品 WAV（只讀輸出檔，不重算）。 python qa.py C01 C02
接縫、分軌相加、長度、B/B2 共用低音、單聲道、窄喇叭節拍、對講帶、峰值。結果寫進 out/<圖>/qa.json。"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from engine.score import SR, STEMS, SPARSE, blocks, lufs
from engine.export import rd24, Q
HERE = os.path.dirname(os.path.abspath(__file__))


def bpf(x, lo, hi):
    return sosfilt(butter(4, [lo, hi], 'band', fs=SR, output='sos'), x)


def beat_strength(m, bpm):
    """窄喇叭 (350–7000 Hz、單聲道) 起音函數在一拍的自相關；再看拍點附近起音量是不是高於平均。"""
    y = bpf(m, 350, 7000)
    h = 240
    e = np.sqrt(np.add.reduceat(y ** 2, np.arange(0, len(y) - h, h)) / h)
    e = np.convolve(np.log(e / (e.max() + 1e-12) + 1e-3), np.ones(3) / 3, 'same')
    o = np.maximum(np.diff(e, prepend=e[-1]), 0)
    z = o - o.mean()
    ac = np.fft.irfft(np.abs(np.fft.rfft(z, 2 * len(z))) ** 2)[:len(z)]
    lag = 60 / bpm * SR / h

    def at(k):
        i = int(round(k))
        return float(ac[max(1, i - 2):i + 3].max() / (ac[0] + 1e-12))
    pos = (np.arange(len(o)) / lag) % 1
    on = o[(pos < .08) | (pos > .94)].mean() / (o.mean() + 1e-12)
    return round(max(at(lag), at(2 * lag), at(4 * lag)), 3), round(float(on), 2)


def one(tid):
    root = os.path.join(HERE, 'out')
    d = os.path.join(root, next(x for x in os.listdir(root) if x.startswith(tid)))
    M = json.load(open(f'{d}/{tid}.json', encoding='utf-8'))
    R, bad = {}, []
    for name, s in M['sections'].items():
        mix = rd24(f'{d}/{s["wav"]}')
        st = {k: rd24(f'{d}/{f}') for k, f in s['stems'].items()}
        r = {}
        r['null'] = int(np.abs(sum(st.values()) - mix).max())
        r['len_ok'] = all(len(v) == len(mix) == s['file_samples'] for v in st.values())
        x = mix / Q
        m = x.mean(1)
        if s['loop']:
            r['len_ok'] &= len(mix) == round(s['bars'] * 4 * 60 / M['bpm'] * SR) == s['loop_end']
            y = np.concatenate([x, x, x])
            n = len(x)
            dd = np.abs(np.diff(y, axis=0)).max(1)
            loc = np.concatenate([dd[n - 12001:n - 2], dd[n + 1:n + 12000]])
            r['seam_step_ratio'] = round(float(max(dd[n - 1], dd[2 * n - 1]) / (loc.max() + 1e-9)), 3)      # ≤1：接點跳動不大於前後 0.25 秒自然波形
            d2 = np.abs(np.diff(y, 2, axis=0)).max(1)
            loc2 = np.concatenate([d2[n - 12001:n - 4], d2[n + 2:n + 12000]])
            r['seam_curv_ratio'] = round(float(d2[n - 3:n + 1].max() / (loc2.max() + 1e-9)), 3)
            r['seam_pct'] = round(float((d2 < d2[n - 3:n + 1].max()).mean() * 100), 2)     # 接點曲率在全段的百分位；鼓點起音本來就高
            # 接點前後 50 ms 能量變化，跟其他 2 小節線比
            w = 2400

            def jump(p):
                a, b = y[p - w:p], y[p:p + w]
                return 10 * np.log10(((b ** 2).mean() + 1e-9) / ((a ** 2).mean() + 1e-9))
            js = [jump(n + p) for p in s['switch_samples'][1:-1]]
            r['seam_jump_db'], r['bar_jump_range_db'] = round(float(jump(n)), 1), [round(float(min(js)), 1), round(float(max(js)), 1)]
            # 鼓點剛好落在第一拍時，接點曲率本來就高；拿沒有接縫的其他 2 小節線當對照
            bars = max(float(d2[n + p - 3:n + p + 300].max()) for p in s['switch_samples'][1:-1])
            r['seam_vs_barline'] = round(float(d2[n - 3:n + 300].max() / (bars + 1e-9)), 3)
            if max(r['seam_step_ratio'], r['seam_curv_ratio']) > 1 and r['seam_pct'] > 99.9 and r['seam_vs_barline'] > 1.2:
                bad.append(f'{name} 接縫')
        r['true_peak_db'] = round(float(20 * np.log10(max(np.abs(resample_poly(x[:, c], 4, 1)).max() for c in (0, 1)))), 2)
        r['mono_loss_db'] = round(lufs(blocks(np.stack([m, m], 1))) - lufs(blocks(x)), 1)
        sp = sum(st[k] for k in SPARSE) / Q
        r['beat_full'], r['beat_sparse'] = beat_strength(m, M['bpm']), beat_strength(sp.mean(1), M['bpm'])
        tk = sum(st[k] for k in STEMS if k != 'lead') / Q
        mid, side = tk.mean(1), (tk[:, 0] - tk[:, 1]) / 2
        r['talk_band_mid_db'] = round(float(20 * np.log10(np.sqrt((bpf(mid, 1000, 4000) ** 2).mean()) + 1e-9)), 1)
        r['talk_band_side_db'] = round(float(20 * np.log10(np.sqrt((bpf(side, 1000, 4000) ** 2).mean()) + 1e-9)), 1)
        r['stem_lufs'] = {k: round(lufs(blocks(v / Q)), 1) for k, v in st.items()}
        r['half_db'] = [round(float(10 * np.log10((q ** 2).mean() + 1e-12)), 1) for q in np.array_split(m, 8)]
        if r['null'] or not r['len_ok']:
            bad.append(f'{name} 分軌')
        if r['true_peak_db'] > -1:
            bad.append(f'{name} 峰值')
        if r['mono_loss_db'] < -3.5:
            bad.append(f'{name} 單聲道')
        R[name] = r
    if M['sections']['B']['stems']['low'] != M['sections']['B2']['stems']['low']:
        bad.append('B2 低音')
    json.dump(dict(problems=bad, sections=R), open(f'{d}/qa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return tid, bad, R


if __name__ == '__main__':
    ids = [x.upper() for x in sys.argv[1:]] or sorted(x[:3] for x in os.listdir(HERE + '/out') if x[0] == 'C' and x[1:3].isdigit())
    with ProcessPoolExecutor(3) as ex:
        for tid, bad, R in ex.map(one, ids):
            print('==', tid, bad or '通過')
            for k, r in R.items():
                print(f"{k:4} null{r['null']} 縫{r.get('seam_step_ratio', '-')}/{r.get('seam_curv_ratio', '-')} 跳{r.get('seam_jump_db', '-')}∈{r.get('bar_jump_range_db', '-')} TP{r['true_peak_db']} 單{r['mono_loss_db']} 拍{r['beat_full']} 疏{r['beat_sparse']} 講M{r['talk_band_mid_db']} S{r['talk_band_side_db']} {r['stem_lufs']} {r['half_db']}")
