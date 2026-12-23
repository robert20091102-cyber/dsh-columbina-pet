#!/usr/bin/env python3
"""三處跨組銜接的試接與量測。先用各組 build 產生 WAV，再執行：
  python3 join_test.py <WAV 根目錄> <build 用的 Music 目錄> [g21 g16 k]
WAV 根目錄需有 G/（H 引擎輸出）、A/（A 組 build.py base）、T/（T 組 build.py T06 game…）；K 與 C 讀 Music 目錄內的 masters/、out/。
輸出：本資料夾的 *.m4a 試聽與 量測.json。增益全部維持各組交付值，不替任何一邊調音量。"""
import glob, importlib, json, os, subprocess, sys
import numpy as np
import soundfile as sf
import pyloudnorm
from scipy.signal import find_peaks

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
W, M = sys.argv[1], sys.argv[2]
METER = pyloudnorm.Meter(SR)
NAMES = 'C C# D D# E F F# G G# A A# B'.split()
db = lambda v: round(float(20 * np.log10(max(v, 1e-9))), 1)


def rd(p):
    if p.endswith('.ogg'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    x, r = sf.read(p, always_2d=True)
    assert r == SR, p
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)


def lufs(x):
    return round(float(METER.integrated_loudness(x)), 1) if len(x) > .5 * SR and np.abs(x).max() > 1e-5 else None


def onset(x, beat):
    """新段落第一個明顯起音離第一拍多遠（毫秒）；一拍內沒有起音就回 None。"""
    e = np.sqrt(np.convolve((x[:int(beat)] ** 2).mean(1), np.ones(240) / 240, 'same'))
    d = np.diff(e[::48])
    if not len(d) or d.max() < 1e-4:
        return None
    return int(np.argmax(d > d.max() * .5))


def join(old_tail, new, before, beat):
    """old_tail：接點後仍在響的前段尾音；new：新段；before：接點前的聲音。"""
    n = 3 * SR
    t = old_tail[:n]
    mix = new[:n].copy()
    mix[:min(len(t), len(mix))] += t[:len(mix)]
    la, lb = lufs(before[-n:]), lufs(mix)
    w = np.vstack([before[-2400:], mix[:2400]])
    dd = np.abs(np.diff(w, axis=0)).max(1)
    ctx = np.abs(np.diff(np.vstack([before[-SR:], mix[:SR]]), axis=0)).max(1)
    return dict(接點前_LUFS=la, 接點後_LUFS=lb, 音量差_dB=None if None in (la, lb) else round(lb - la, 1), 疊合峰值_dBFS=db(np.abs(mix).max()), 接點跳差比=round(float(dd[2396:2404].max() / np.percentile(ctx, 99.9)), 2),
                尾音音量_dBFS=db(np.sqrt((t[:SR] ** 2).mean())) if len(t) else None, 新曲第一個起音_ms=onset(new, beat))


def m4a(name, y):
    y = y / max(1, np.abs(y).max() / .95)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', '160k', f'{HERE}/{name}.m4a'], input=y.astype('<f4').tobytes(), check=True)


class Line:
    """時間軸：put 在指定 sample 疊上一段。"""
    def __init__(s):
        s.ev, s.end = [], 0

    def put(s, x, at):
        s.ev.append((int(at), x))
        s.end = max(s.end, int(at) + len(x))

    def mix(s, until=None):
        y = np.zeros((until or s.end, 2))
        for o, x in s.ev:
            n = min(len(x), len(y) - o)
            if n > 0:
                y[o:o + n] += x[:n]
        return y


def fade(x, i=0, o=0):
    x = x.copy()
    if i:
        x[:i] *= np.sin(np.linspace(0, np.pi / 2, i))[:, None]
    if o:
        x[-o:] *= np.cos(np.linspace(0, np.pi / 2, o))[:, None]
    return x


def g21():
    """結局讀文字 → to_T0x → T 組基地循環第 0 拍。T 用第五階（戰後）與第一階各量一次。"""
    R, tot = {}, []
    for t, at in (('T06', 240000), ('T07', 137143), ('T08', 303158)):
        g = f'{W}/G/G21_{t}'
        man = json.load(open(f'{g}/G21_{t}_manifest.json'))
        T = json.load(open(f'{W}/T/{t}/manifest.json'))
        rl, to = rd(f'{g}/G21_{t}_read_loop.wav'), rd(f'{g}/G21_{t}_to_{t}.wav')
        b = int(60 / man['bpm'] * SR)            # G 組規則：離開時循環在一拍內淡出，結束段同時起播
        tail = fade(rl[:b], 0, b)
        r = dict(G=dict(拍速=man['bpm'], 拍號=man['meter'], 調性=man['key']), T=dict(拍速=T['bpm'], 拍號=T['time_signature'], 調性=T['key']))
        for st in (5, 1):
            x = rd(f'{W}/T/{t}/loops/{t}_stage{st}.ogg')
            r[f'接第{st}階'] = join(to[at:], x, to[:at], 60 / T['bpm'] * SR)
            if st == 5:
                L = Line()
                L.put(np.vstack([rl, tail]), 0)
                L.put(to, len(rl))
                L.put(fade(x[:20 * SR], 0, 3 * SR), len(rl) + at)
                tot += [L.mix(), np.zeros((SR, 2))]
        r['讀文字循環→to_T'] = join(tail, to, rl, b)
        R[t] = r
    m4a('G21_三個結局接基地曲', np.vstack(tot))
    return R


def g16():
    """A 組五階分軌倒序撤除，全程疊 G16 的 ward_wood。每層 8 小節，在小節線用一拍交叉淡接。"""
    d = f'{W}/A'
    sub = next(x for x in [d] + [f'{d}/{q}' for q in sorted(os.listdir(d))] if os.path.isdir(f'{x}/stems') and os.path.exists(f'{x}/stems/core_ep.wav'))
    rep = json.load(open(f'{sub}/report.json'))
    sets = [('第五階 A06', rep['mixes']['A06_region']['stems']), ('第四階 A05', rep['mixes']['A05_military']['stems']), ('第三階 A04', rep['mixes']['A04_settlement']['stems']),
            ('第二階 A03', rep['mixes']['A03_outpost']['stems']), ('第一階 只剩琴與撥弦', ['core_ep', 'core_pluck']), ('只剩病房木音', [])]
    st = {k: rd(f'{sub}/stems/{k}.wav') for k in {q for _, s in sets for q in s}}
    ward = rd(f'{W}/G/G16/stems/G16_tiers5_main__ward_wood.wav')[320000:1600000]
    end = rd(f'{W}/G/G16/G16_end.wav')
    bar, beat, seg = 160000, 40000, 1280000
    N = seg * len(sets)
    y, R = np.zeros((N + len(end), 2)), {}
    lay = [sum((st[k] for k in s), np.zeros((5120000, 2))) for _, s in sets]
    ramp = np.linspace(0, np.pi / 2, beat)
    for i, (nm, s) in enumerate(sets):
        o = i * seg
        idx = (o + np.arange(seg)) % 5120000
        x = lay[i][idx].copy()
        if i:                                   # 兩邊共有的分軌不能用等功率（會鼓起），所以只淡接差異分軌，共有的照原增益
            both = [k for k in s if k in sets[i - 1][1]]
            old = [k for k in sets[i - 1][1] if k not in s]
            new = [k for k in s if k not in both]
            q = idx[:beat]
            z = sum((st[k][q] for k in both), np.zeros((beat, 2)))
            z = z + sum((st[k][q] for k in old), np.zeros((beat, 2))) * np.cos(ramp)[:, None] + sum((st[k][q] for k in new), np.zeros((beat, 2))) * np.sin(ramp)[:, None]
            x[:beat] = z
        y[o:o + seg] += x + ward
        v = dict(基地分軌_LUFS=lufs(lay[i][idx]), 木音_LUFS=lufs(ward), 合計_LUFS=lufs(y[o:o + seg]), 峰值_dBFS=db(np.abs(y[o:o + seg]).max()))
        if s:                                   # 玩家可停在任何一層，所以四輪 8 小節都要量
            q = [lay[i][z * seg:(z + 1) * seg] for z in range(4)]
            v['整輪32小節_LUFS'] = lufs(lay[i])
            v['四輪_LUFS'] = [lufs(z) for z in q]
            v['四輪_木音清楚度_dB'] = [clear(z, ward) for z in q]
            v['四輪_最差一擊_dB'] = [clear(z, ward, np.min) for z in q]
            v['木音與基地樂譜的半音對'] = wood_notes(sub, s)
            assert wood_notes(sub, s, 1), '反向測試：木音移高半音卻沒報衝突，比對程式失效'
        if i:
            w = y[o - SR:o + SR]
            dd = np.abs(np.diff(w, axis=0)).max(1)
            v['切層跳差比'] = round(float(dd[SR - 4:SR + 4].max() / np.percentile(dd, 99.9)), 2)
        R[nm] = v
    y[N:] += end
    m4a('G16_拆掉基地五階_疊病房木音', y)
    return R


def hits(w):
    e = np.sqrt(np.convolve((w ** 2).mean(1), np.ones(480) / 480, 'same'))[::480]
    p = find_peaks(e, height=e.max() * .3, distance=20)[0]
    return [int(i) * 480 for i in p]


def clear(base, w, how=np.median):
    """木音每次敲擊當下，它自己的主頻帶比基地同頻帶高多少 dB（預設取中位數）。負值表示被蓋住。"""
    v = []
    for h in hits(w):
        a, b = w[h:h + 9600].mean(1), base[h:h + 9600].mean(1)
        if len(a) < 9600:
            continue
        A, B = np.abs(np.fft.rfft(a * np.hanning(9600))) ** 2, np.abs(np.fft.rfft(b * np.hanning(9600))) ** 2
        k = int(np.argmax(A[20:400])) + 20
        s = slice(max(0, k - 6), k + 7)
        v.append(10 * np.log10(A[s].sum() / (B[s].sum() + 1e-12)))
    return round(float(how(v)), 1) if v else None


def wood_notes(sub, stems, shift=0):
    """木音譜（拍, MIDI, 拍長）每 8 小節重複；對照同時在響的基地音符。"""
    ward = [(2.5, 62, 1.5), (10.5, 57, 1.5), (18.5, 59, 1.5), (26.5, 64, .5), (27, 62, 1)]
    N = json.load(open(f'{sub}/notes.json'))
    r = []
    for rnd in range(4):
        for t, m, d in ward:
            t += rnd * 32
            m += shift
            for q in stems:
                for e in N[q]:
                    u = (e['bar'] - 1) * 4 + e['beat'] - 1
                    if min(t + d, u + e['dur_beats']) - max(t, u) > .1 and abs(e['midi'] - m) in (1, 13):
                        r.append(f'第{int(t // 4) + 1}小節 {NAMES[m % 12]}{m // 12 - 1}–{NAMES[int(e["midi"]) % 12]}{int(e["midi"]) // 12 - 1}（{q}）')
    return sorted(set(r))


def k():
    """K 的直通與改道出口接 C 組長圖 A 段：先 4 小節疏版（還沒接戰），再 4 小節全奏。"""
    sys.path.insert(0, f'{M}/C')
    from engine.export import walk, rd24
    from engine.score import STEMS
    R = {}
    PAIR = {'K01': ('C04', 'C09'), 'K02': ('C06', 'C07'), 'K03': ('C11', 'C12'), 'K04': ('C02', 'C03'), 'K05': ('C09', 'C09')}
    for kid, (c1, c2) in PAIR.items():
        kd = glob.glob(f'{M}/K/masters/{kid}_*')[0]
        J = json.load(open(f'{M}/K/data/{kid}.json'))['sections']
        fn = lambda s: next(f for f in J if f.split('_')[1] == s and f.endswith('_mix.wav'))
        out = dict(原樣=[], 建議=[])
        r = {}
        for lab, seq, cid in (('接道1直通', ('h1', 'w1', 'g1'), c1), ('接道2直通', ('h2', 'w2', 'g2'), c2), ('改道跳過中關', ('h1', 'w1', 'd1'), c2)):
            cd = glob.glob(f'{M}/C/out/{cid}_*')[0]
            trk = importlib.import_module(f'maps.{cid.lower()}')
            assert J[fn(seq[-1])]['bpm'] == trk.BPM, (kid, lab, J[fn(seq[-1])]['bpm'], trk.BPM)
            stems = {'A': {s: rd24(f'{cd}/stems/{cid}_A_{s}.wav') for s in STEMS}}
            y, _, end = walk(trk, stems, [('A', 0, 4, 'sparse'), ('A', 4, 4, 'full')])
            y = fade(y[:end], 0, 2 * SR)
            cut = 0.
            for ver in ('原樣', '建議'):
                L, o = Line(), 0
                for s in seq:
                    x, n = rd(f'{kd}/{fn(s)}'), J[fn(s)]['music_samples']
                    if s == seq[-1] and cut:            # 建議版：出口 4 小節內把 K 線性（dB）降下來，長圖不動
                        x = x * 10 ** (np.interp(np.arange(len(x)), [0, n], [0, -cut]) / 20)[:, None]
                    L.put(x, o)
                    last, lo = x, o
                    o += n
                v = {**join(last[o - lo:], y, L.mix(o), 60 / trk.BPM * SR), '全奏後_LUFS': lufs(y[int(16 * 60 / trk.BPM * SR):][:int(12 * 60 / trk.BPM * SR)])}
                L.put(y, o)
                out[ver] += [L.mix(), np.zeros((SR, 2))]
                if ver == '原樣':
                    cut = max(0., round(-v['音量差_dB'] - 2., 1))
                    v['建議出口漸降_dB'] = -cut
                r[f'{lab}→{cid}・{ver}'] = v
        for ver, z in out.items():
            m4a(f'{kid}_接道接長圖_{c1}_{c2}_{ver}', np.vstack(z))
        R[kid] = r
    return R


if __name__ == '__main__':
    p = f'{HERE}/量測.json'
    D = json.load(open(p)) if os.path.exists(p) else {}
    for n in sys.argv[3:] or ['g21', 'g16', 'k']:
        D[n] = globals()[n]()
        print(n, json.dumps(D[n], ensure_ascii=False, indent=1))
        json.dump(D, open(p, 'w'), ensure_ascii=False, indent=1)
