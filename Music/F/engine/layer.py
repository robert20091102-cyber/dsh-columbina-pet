"""疊層：控制曲線、時間軸自動化、輸出。
兩個獨立控制 air、con，各 0–100%：
  稀薄軌增益 = smoothstep(c / 30%)          30% 時滿
  濃重軌增益 = ((c - 30%) / 70%) ^ 0.8       80% 時約 -2.3 dB，100% 時滿
四條循環軌一直跟 BGM 同步在跑（增益 0），所以任何時刻都能進出，不會錯位。"""
import json
import os
import subprocess
import numpy as np
from .synth import SR
from .score import blocks, lufs, eq_curve

STEMS = ('air_thin', 'air_dense', 'con_thin', 'con_dense')
ZH = dict(air_thin='空氣天候_稀薄', air_dense='空氣天候_濃重', con_thin='異物污染_稀薄', con_dense='異物污染_濃重')
SECTIONS = (('loop', 16, True, 0.), ('enter', 2, False, 3.5), ('exit', 2, False, 4.5))


def g_thin(c):
    x = np.clip(np.asarray(c, float) / .3, 0, 1)
    return x * x * (3 - 2 * x)


def g_dense(c):
    return np.clip((np.asarray(c, float) - .3) / .7, 0, 1) ** .8


def enc(path, x, *a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-map_metadata', '-1', '-fflags', '+bitexact',
                    '-flags:a', '+bitexact', *a, path], input=np.asarray(x, np.float32).tobytes(), check=True)


def wav(path, x):
    enc(path, x, '-c:a', 'pcm_s24le')


def m4a(path, x, kbps=128):
    enc(path, x, '-c:a', 'aac', '-b:a', f'{kbps}k', '-movflags', '+faststart')


def tile(x, n):
    return np.concatenate([x] * (n // len(x) + 1))[:n]


def timeline(trk, out, bars, air, con, cues, tail=5.0):
    """依控制點 [(小節, 0–1)...] 把四軌疊起來。cues=[(小節, 'enter'|'exit', 'air'|'con')]。"""
    bar = 240 / trk.BPM * SR
    n = int(bars * bar + tail * SR)
    t = np.arange(n) / bar
    y = np.zeros((n, 2), np.float32)
    lp = out['loop'][1]
    for name, pts in (('air', air), ('con', con)):
        c = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
        y += tile(lp[name + '_thin'], n) * g_thin(c)[:, None].astype(np.float32) + tile(lp[name + '_dense'], n) * g_dense(c)[:, None].astype(np.float32)
    for b, k, name in cues:
        i = int(round(b * bar))
        c = out[k][1][name + '_thin'] + out[k][1][name + '_dense']
        m = min(len(c), n - i)
        y[i:i + m] += c[:m]
    return y


# 試聽流程 (小節)：進場 30%，80%，100%，還原，退場；再分別單獨開空氣、單獨開異物
SOLO = dict(bars=44,
            air=[(0, 0), (2, .3), (6, .3), (8, .8), (12, .8), (14, 1), (18, 1), (22, .3), (24, .3), (26, 0), (28, 0), (30, .8), (34, .8), (36, 0), (44, 0)],
            con=[(0, 0), (2, .3), (6, .3), (8, .8), (12, .8), (14, 1), (18, 1), (22, .3), (24, .3), (26, 0), (36, 0), (38, .8), (42, .8), (44, 0)],
            cues=[(0, 'enter', 'air'), (0, 'enter', 'con'), (24, 'exit', 'air'), (24, 'exit', 'con'), (28, 'enter', 'air'), (34, 'exit', 'air'), (36, 'enter', 'con'), (42, 'exit', 'con')])


def export_masters(trk, out, root):
    d = os.path.join(root, trk.DIR)
    os.makedirs(d, exist_ok=True)
    lp, bar = out['loop'][1], 240 / trk.BPM * SR
    files = {}

    def put(fn, x, **kw):
        wav(f'{d}/{fn}', x)
        files[fn] = dict(samples=len(x), seconds=round(len(x) / SR, 4), lufs=round(lufs(blocks(x)), 1), sample_peak_db=round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1), **kw)
    N = out['loop'][0].N
    for k in STEMS:
        put(f'{trk.ID}_loop_{k}.wav', lp[k], role=ZH[k], loop_start=0, loop_end=N)
    put(f'{trk.ID}_loop_mix100.wav', sum(lp.values()), role='四軌相加（兩控制皆 100%）', loop_start=0, loop_end=N)
    for sec, zh in (('enter', '進場'), ('exit', '退場')) + (('halt', '停爐'),) * ('halt' in out):
        st = out[sec][1]
        for name, z in (('air', '空氣天候'), ('con', '異物污染')):
            put(f'{trk.ID}_{sec}_cue_{name}.wav', st[name + '_thin'] + st[name + '_dense'], role=f'{z}{zh}單發，2 小節＋尾音', music_samples=out[sec][0].mus)
    # 給不能做參數混音的引擎：已含淡入淡出的 2 小節接口，波形直接接循環首尾
    m = out['enter'][0].mus
    x = np.linspace(0, 1, m)[:, None]
    for sec, body, c in (('enter', 1, x), ('exit', 0, 1 - x)):
        st = out[sec][1]
        cue = sum(st.values())
        y = cue.copy()
        for name in ('air', 'con'):
            for w, g in (('_thin', g_thin), ('_dense', g_dense)):
                seg = lp[name + w][-m:] if body else lp[name + w][:m]
                y[:m] += seg * g(c * .8).astype(np.float32)
        put(f'{trk.ID}_{sec}_baked80.wav', y, role='已烘焙接口（目標 80%）', music_samples=m)
    return files


def db(x):
    return float(20 * np.log10(np.abs(x) + 1e-12))
