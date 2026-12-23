"""音檔驗證（只讀 WAV 成品）：格式、長度、分軌相加＝母帶、三連播接縫、起播段接合、單聲道、小喇叭拍點、中央聲像。
用法：python3 engine/verify.py D01 …　→ meta/<ID>_verify.json"""
import sys, os, json, glob; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R + '/engine']
from concurrent.futures import ProcessPoolExecutor
from core import *

def onset(x, fr=480):
    """頻譜通量，10 ms 格。"""
    n = 1024; k = (len(x) - n) // fr; idx = np.arange(k)[:, None] * fr + np.arange(n)
    S = np.log1p(200 * np.abs(np.fft.rfft(x[idx] * np.hanning(n), axis=1))); return np.maximum(0, np.diff(S, axis=0)).sum(1)

def seam(x, L):
    """三連播：接縫處取樣跳動與頻譜突變，和 32 個小節線內部位置比排名。"""
    y = np.tile(x, (3, 1)); d = np.abs(np.diff(y, axis=0)).max(1); d2 = np.abs(np.diff(y, 2, axis=0)).max(1); r = []
    for s in (L, 2 * L):
        near = np.r_[d2[s - 4800:s - 4], d2[s + 4:s + 4800]]; r.append(float(d2[s - 2:s + 1].max() / (max(near.max(), 0) + 1e-12)))
    e = lambda a: 10 * np.log10(np.mean(a ** 2) + 1e-12)
    bar = L // 32; steps = [abs(e(y[L + i * bar:L + i * bar + 960]) - e(y[L + i * bar - 960:L + i * bar])) for i in range(32)]
    return dict(click_ratio=round(max(r), 3), click_vs_loop_max=round(float(d2[L - 2:L + 1].max() / d2[4:L - 4].max()), 3), level_step_db=round(steps[0], 2), level_step_rank=int(sorted(steps).index(steps[0]) + 1), level_step_max_db=round(max(steps), 2))

def check(id):
    m = json.load(open(f'{R}/meta/{id}.json')); L = m['length_samples']; o = f'{R}/out/{id}'; res = {}; fail = []
    st = {k: read_wav(f'{o}/stems/{id}_{k}.wav') for k in m['stems']}
    for k, v in st.items():
        if len(v) != L: fail.append(f'{k} 長度 {len(v)}')
        if np.abs(v).max() >= .9999: fail.append(f'{k} 削波')
    for s, d in m['states'].items():
        sm = sum(st[k] for k in d['stems']); r = {}
        if 'master' in d:
            x = read_wav(f"{o}/{d['master']}"); r['null_peak_db'] = round(20 * np.log10(np.abs(x - sm).max() + 1e-12), 1)
            if len(x) != L: fail.append(s + ' 母帶長度')
            if r['null_peak_db'] > -120: fail.append(s + ' 分軌相加不等於母帶')
            h = read_wav(f'{o}/{id}_start_{s}.wav'); j = len(h); a = h[-2400:] - x[j - 2400:j]; r['start_join_err_db'] = round(20 * np.log10(np.abs(a).max() + 1e-12), 1)
            if r['start_join_err_db'] > -60: fail.append(s + ' 起播段接合')
            probe = subprocess_len(f'{R}/preview/{id}_{s}.m4a'); r['aac_sec'] = probe
        r |= seam(sm, L)
        if r['click_ratio'] > 1.5 and r['click_vs_loop_max'] > .9: fail.append(f"{s} 接縫爆音 {r['click_ratio']}")
        M = sm.mean(1); r['mono_loss_db'] = round(lufs(np.stack([M, M], 1)) - lufs(sm), 1)
        if r['mono_loss_db'] < -3.5: fail.append(f'{s} 單聲道掉 {r["mono_loss_db"]}')
        hp = signal.sosfilt(signal.butter(4, 300, 'high', fs=SR, output='sos'), floor(M[:, None])[:, 0]); f = onset(hp); f = f - f.mean(); b = m['beat_samples'] / 480
        ac = lambda lag: np.mean(f[:-int(lag) - 1] * ((1 - lag % 1) * f[int(lag):len(f) - 1] + (lag % 1) * f[int(lag) + 1:])[:len(f) - int(lag) - 1]) / np.mean(f ** 2)
        r['phone_beat_corr'] = round(float(max(ac(b), ac(2 * b), ac(4 * b))), 2); r['phone_offbeat_corr'] = round(float(ac(b * 1.37)), 2)
        B = signal.sosfilt(signal.butter(2, [1000, 4000], 'band', fs=SR, output='sos'), floor(sm), axis=0); r['center_1_4k_db'] = round(10 * np.log10(np.mean(B.mean(1) ** 2) / np.mean(sm.mean(1) ** 2)), 1)
        res[s] = r
    json.dump(dict(id=id, ok=not fail, fail=fail, states=res), open(f'{R}/meta/{id}_verify.json', 'w'), ensure_ascii=False, indent=1)
    return id + (' 通過' if not fail else ' 失敗 ' + str(fail)) + ''.join('\n   ' + s + ' ' + ' '.join(f'{k}={v}' for k, v in r.items()) for s, r in res.items())

def subprocess_len(f):
    import subprocess; return round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout), 2)

if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(check, sys.argv[1:]): print(r, flush=True)
