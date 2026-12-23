"""把 score.py 的提示段渲染成分軌與快照混音。"""
import json, os, re
import numpy as np, soundfile as sf
import engine as e
from score import CUES

SR = e.SR; TEMPOS = (84, 108, 144); REFBPM = 108
GAINS = os.path.join(e.ROOT, 'src', 'gains.json')


def code(name):
    """快照名去掉中文，當檔名"""
    return re.sub(r'_?[\u4e00-\u9fff]+$', '', name) or name


def length(c, bpm):
    if c['secs']: return int(round(c['secs'] * SR)), int(round(c['secs'] * SR))
    m = int(round(c['beats'] * 60 / bpm * SR))
    return m, m + int(round(c['tail'] * SR))


def kweight(x):
    """BS.1770 K 加權（48 kHz 係數）"""
    from scipy.signal import lfilter
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)


def loud(x, pct=90):
    p = (kweight(x) ** 2).sum(1); w = int(.4 * SR); h = w // 4
    if len(p) < w: return -0.691 + 10 * np.log10(p.mean() + 1e-12)
    c = np.concatenate([[0], np.cumsum(p)]); b = np.array([(c[i + w] - c[i]) / w for i in range(0, len(p) - w + 1, h)])
    return -0.691 + 10 * np.log10(np.percentile(b, pct) + 1e-12)


def lufs(x):
    p = (kweight(x) ** 2).sum(1); w = int(.4 * SR); h = w // 4; c = np.concatenate([[0], np.cumsum(p)])
    b = np.array([(c[i + w] - c[i]) / w for i in range(0, max(len(p) - w, 0) + 1, h)]); L = -0.691 + 10 * np.log10(b + 1e-12)
    g = b[L > -70]
    if not len(g): return -99.
    r = -0.691 + 10 * np.log10(g.mean()) - 10; g = b[(L > -70) & (L > r)]
    return float(-0.691 + 10 * np.log10(g.mean()))


def raw_stem(cid, st, bpm, key=0):
    c = CUES[cid]; s = c['stems'][st]; n0, n = length(c, bpm); loop = c['loop']; spb = 60 / bpm
    T = e.Track(n, loop)
    for i, q in enumerate(s['notes']):
        r = e.seed(cid, st, i); jit = 0 if q['b'] < .06 and not loop else r.normal(0, .0035); sus = q['a'] in ('sus', 'trem')
        pos = q['b'] * spb + q.get('delay', 0) + jit; dur = q.get('sec', q['d'] * spb)
        vel = float(np.clip(q['v'] * (1 + r.normal(0, .035)), .05, 1)); m = q['m'] + (key if q['i'] not in ('slit', 'tumba', 'bdrum') else 0)
        if q['i'] == 'ep': y = e.ep_note(m, dur, vel)
        else:
            at = q.get('attack')
            if sus and loop: pos -= min((at or .09) * .4, .12)
            soft = q['i'] in ('slit', 'tumba')                       # 磨圓起音：避免像槍聲或腳步
            y = e.sample_note(q['i'], q['a'], m, dur, vel * (.6 if q['i'] == 'slit' else 1), q.get('rr', i), .006 if soft else at, q.get('release'))
            if q['i'] == 'slit': y = e.soften(y, 1500)
        T.add(e.pan(y, q.get('pan', 0) , s['width']), pos * SR)
    x = T.x
    if s['synth']: x = x + np.asarray(s['synth'](n, SR, key)) * e.REF
    x = e.eq(x, loop, s['hp'], s['lp'], s['bells'], s['mid'])
    if s['wet']:
        w = e.apply_ir(x, s['space'], loop); k = s['wet']; x = x * (1 - k) ** .5 + w * k ** .5 * .8
    if s['pan']: x = e.pan(x, s['pan'], 1.)
    if s['width'] < .3:
        m_ = x.mean(1, keepdims=True); bal = np.array([[np.cos((s['pan'] + 1) * np.pi / 4), np.sin((s['pan'] + 1) * np.pi / 4)]]) * 1.41421; x = m_ * bal + (x - m_ * bal) * s['width']
    if cid == 'E01_LOOP' and st == 'hum_core': x = np.repeat(x.mean(1, keepdims=True), 2, 1)
    if not loop:
        k = min(int(.35 * SR), n // 4); x[-k:] *= e.fade(k, False)[:, None]
    return x


def gains():
    return json.load(open(GAINS)) if os.path.exists(GAINS) else {}


def measure(a):
    cid, st = a; c = CUES[cid]; s = c['stems'][st]; x = raw_stem(cid, st, REFBPM)
    return f'{cid}/{st}', float(s['lv'] - loud(x, 90 if c['loop'] else 100))


def stem(cid, st, bpm, key=0):
    return raw_stem(cid, st, bpm, key) * 10 ** (gains()[f'{cid}/{st}'] / 20)


def db(v): return 0. if v <= -60 else 10 ** (v / 20)


def mix(stems, snap):
    return sum(stems[k] * db(v) for k, v in snap.items())


def alias(c, k):
    """NP 快照若只有一條 0 dB 分軌，直接用該分軌檔"""
    sn = c['mixes'][k]; return next(iter(sn)) if code(k).startswith('NP') and list(sn.values()) == [0] else None
