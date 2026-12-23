"""遊戲交付：一次算出整個循環的分軌 → 六個同步層 → 五階成品、夜班、停電、銜接片段、連播試聽、清單。"""
import os, json, numpy as np
from engine.core import *
from build import form, enc, layer_gain, LAY, STAGE, phone
TARGET = {1: -22., 2: -21., 3: -20., 4: -19., 5: -18.5}; NIGHT, BLACK = -24., -26.
def build(m, d):
    T = m.TRK; tid = T['id']; [os.makedirs(f'{d}/{x}', exist_ok=True) for x in ('loops', 'layers', 'oneshots', 'midi')]
    F = form(m, 'loop'); st = F.render(); F.midi(f'{d}/midi/{tid}_loop_all_layers.mid'); N = F.n(); lay = {}
    for n, y in st.items():
        L = F.parts[n].layer
        if L != 'EVT': lay[L] = lay.get(L, 0) + y
    del st; res = {}; mixes = {}; man = {}
    for s in range(1, 6):
        g = {L: layer_gain(m, L, None, s) for L in lay}; x = sum(lay[L] * db(v) for L, v in g.items() if v is not None); mk = TARGET[s] - lufs(x); mixes[s] = x * db(mk); man[s] = (g, mk)
    ref = man[4][1]                                        # 層檔以第四階增益出檔；其餘各階差值寫進清單
    over = max(true_peak(lay[L] * db(ref)) for L in lay); assert over < -1, over
    for L in lay: enc(lay[L] * db(ref), f'{d}/layers/{tid}_layer_{L}.ogg', q=T.get('loop_q', 3), title=f'{tid} {T["title"]} {L}', loop=N)
    for s in mixes: enc(mixes[s], f'{d}/loops/{tid}_stage{s}.ogg', q=T.get('loop_q', 4), title=f'{tid} {T["title"]}｜{s} {STAGE[s-1]}', loop=N); res[f'stage{s}'] = meas(mixes[s])
    for k, tg in (('night', NIGHT), ('blackout', BLACK)):
        f = form(m, k); x = sum(f.render().values()); x *= db(tg - lufs(x)); mixes[k] = x; f.midi(f'{d}/midi/{tid}_{k}.mid'); enc(x, f'{d}/loops/{tid}_{k}.ogg', q=T.get('loop_q', 4), title=f'{tid} {T["title"]} {k}', loop=N); res[k] = meas(x)
    shots = {}
    for k in ('exit', 'pickup', 'event'):
        f = form(m, k); x = sum(f.render().values()); x *= db({'exit': -21., 'pickup': -22., 'event': -18.5}[k] - lufs(x)); tp = true_peak(x); x *= db(min(0, -1.5 - tp)); n = min(len(x), int((.02 if k == 'pickup' else .8) * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
        shots[k] = x; f.midi(f'{d}/midi/{tid}_{k}.mid'); enc(x, f'{d}/oneshots/{tid}_{k}.ogg', q=4, title=f'{tid} {k}'); res[k] = {**meas(x), 'grid_beats': f.beats}
    # 五階連播：1–4 階各半個循環、同一時間軸不中斷；第 5 階整輪；句尾 → 夜班 → 停電
    H = N // 2; X = int(T['bpb'] * F.spb * SR); seg = []; cue = []; pos = 0; out = np.zeros((H * 4 + N + len(shots['exit']) + 2 * H + 3 * X, 2)); prev = None
    def put(x, at, fi=X, fo=X):
        x = x.copy(); a = min(fi, len(x)); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None] if fi else 1
        if fo: x[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None]
        out[at:at + len(x)] += x[:len(out) - at]
    two = lambda k: np.vstack([mixes[k], mixes[k], mixes[k][:X]])
    for s in range(1, 6):
        ln = N if s == 5 else H; o = pos % N; put(two(s)[o:o + ln + (X if s < 5 else SR // 8)], pos, 0 if s == 1 else X, X if s < 5 else SR // 8); cue.append((pos / SR, f'第{s}階 {STAGE[s-1]}')); pos += ln
    put(shots['exit'], pos, 0, 0); cue.append((pos / SR, '句尾延音')); pos += int(len(shots['exit']) * .8)
    for k, z in (('night', '夜班稀疏版'), ('blackout', '停電保底版')): put(two(k)[:H + X], pos, X, X); cue.append((pos / SR, z)); pos += H
    out = out[:pos + X]; enc(limiter(out * db(3.5), -1.5), f"{d}/{tid}_{T['title']}_五階連播.mp3", '144k', title=f"{tid} {T['title']}｜五階→夜班→停電", tr=tid[1:])
    seam = {k: seamtest(mixes[k]) for k in mixes}
    J = dict(id=tid, title=T['title'], style=T['style'], bpm=T['bpm'], bpm_note=T.get('bpm_note', ''), time_signature='%d/%d' % T['sig'], quarter_beats_per_bar=T['bpb'], bars=T['bars'], key=T['key'], sample_rate=SR, loop_samples=N, loop_seconds=round(N / SR, 4),
             loops={**{f'stage{s}': f'loops/{tid}_stage{s}.ogg' for s in range(1, 6)}, 'night': f'loops/{tid}_night.ogg', 'blackout': f'loops/{tid}_blackout.ogg'}, layers={L: f'layers/{tid}_layer_{L}.ogg' for L in sorted(lay)},
             stage_layer_gain_db={f'stage{s}': {L: (None if v is None else round(v + man[s][1] - ref, 2)) for L, v in sorted(man[s][0].items())} for s in man},
             layer_parts={L: [p.name for p in F.parts.values() if p.layer == L and p.notes] for L in sorted(lay)}, oneshots={k: f'oneshots/{tid}_{k}.ogg' for k in shots}, event_meaning=m.EVENT,
             measured=res, seam_step_db=seam, listen_cues=[dict(sec=round(a, 1), text=b) for a, b in cue], audition=json.load(open(f'{d}/audition.json')) if os.path.exists(f'{d}/audition.json') else None, human_listened=False)
    json.dump(J, open(f'{d}/manifest.json', 'w'), ensure_ascii=False, indent=1)
    np.savez(f'{d}/.demo.npz', s4=mixes[4].astype('f4'), amb=(lay['AMB'] * db(ref)).astype('f4'), **{k: v.astype('f4') for k, v in shots.items()})
def meas(x): return dict(lufs=round(lufs(x), 2), true_peak=round(true_peak(x), 2), phone_lufs=round(phone(x), 2), seconds=round(len(x) / SR, 3))
def seamtest(x):
    """接點台階（dB）：用接點前 12 個取樣外推第一個取樣，誤差相對於接點前後 50 ms 的音量。低於 -20 dB 會被同時發生的正拍起音蓋住。"""
    m = np.asarray(x).mean(1); s = abs(m[0] - np.polyval(np.polyfit(np.arange(-12, 0), m[-12:], 2), 0)); r = np.sqrt((np.r_[m[-2400:], m[:2400]] ** 2).mean()); return round(float(20 * np.log10(s / r + 1e-9)), 1)
