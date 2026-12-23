"""E01–E12 樂譜。單位＝拍；音高＝MIDI（C4=60），原調中心 D。
骨架聲部只用 D/E/G/A（1 2 4 5 級），可疊在大調或小調宿主上；色彩音只放在 lead / strain / color 類分軌。
共用記憶點 D4 A4 B4 F#4（4 分、8 分、8 分、2 分）完整句只在 E10「全員全機返還」出現。"""
import numpy as np
import engine as e

D1, A1, G1 = 38, 33, 31   # 低音提琴可用低音（D2, A1, G1）
CUES = {}


def N(ins, beat, midi, dur=.5, vel=.5, **k):
    i, a = ins.split('.'); return dict(i=i, a=a, b=beat, m=midi, d=dur, v=vel, **k)


def S(notes=(), lv=-26, space='bunker', wet=.18, pan=0., width=.6, hp=45, lp=7000, bells=(), mid=(), synth=None, npitch=False, note=''):
    return dict(notes=list(notes), lv=lv, space=space, wet=wet, pan=pan, width=width, hp=hp, lp=lp, bells=bells, mid=mid, synth=synth, np=npitch, note=note)


def cue(id, title, stems, mixes, beats=32, loop=True, tail=0., secs=None, **meta):
    CUES[id] = dict(id=id, title=title, stems=stems, mixes=mixes, beats=beats, loop=loop, tail=tail, secs=secs, meta=meta)


MID = ((1900, .8, -4.5),)           # 中央退讓：只削 M 聲道 1.9 kHz 一帶
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

# ───────────────── E01 ─────────────────
pno = []
for b, ns in {0: (50, 57), 8: (43, 50), 16: (47, 54), 24: (45, 52)}.items():
    pno += [N('piano.hit', b + .02 * i, m, 5.5, .40) for i, m in enumerate(ns)]
for b, m, d, v in [(0, 62, 1.1, .46), (1, 69, .6, .42), (1.5, 71, 2.6, .44), (6, 64, 1.8, .32), (8, 69, 1.1, .42), (9, 71, .6, .40), (9.5, 74, 3, .44),
                   (14, 76, 1.8, .28), (16, 62, 1.1, .42), (17, 69, 3, .40), (21, 64, 1, .34), (22, 62, 2, .32), (24.5, 67, 1.4, .36), (26, 64, 3, .34), (30, 57, 1.8, .26)]:
    pno.append(N('piano.hit', b, m, d, v))
sysn = []
for bar in range(8):
    seq = [50, 57, 64, 57, 62, 57, 64, 57] if bar % 4 < 2 else [55, 57, 62, 57, 64, 57, 62, 57]
    for k, m in enumerate(seq):
        if bar % 2 and k in (5, 6): continue
        sysn.append(N('harp.pluck', bar * 4 + k * .5, m, .3, .30 if k % 4 == 0 else .2, pan=-.45 if k % 2 else .45))
    sysn += [N('marimba.hit', bar * 4, 50, .5, .34), N('marimba.hit', bar * 4 + 2.5, 57, .5, .24)]


def hum_core(n, sr, key):
    k = 2 ** (key / 12)
    y = e.periodic_partials(n, [(73.42 * k, .5), (110 * k, .22), (146.8 * k, .32), (220.2 * k, .08)], ('core',), .18); return np.stack([y, y], 1)


def hum_wide(n, sr, key):
    k = 2 ** (key / 12); d = SRn = sr / n
    L = e.periodic_partials(n, [(146.8 * k, .5), (220 * k, .4), (293.7 * k, .25), (440 * k, .10), (587 * k, .04)], ('w', 0), .35)
    R = e.periodic_partials(n, [(146.8 * k + 3 * d, .5), (220 * k + 4 * d, .4), (293.7 * k - 5 * d, .25), (440 * k + 6 * d, .10), (659 * k, .04)], ('w', 1), .35)
    return np.stack([L, R], 1)


cue('E01_LOOP', '出發與感官接入｜三停點共用循環', dict(
    piano_near=S(pno, -25, 'room', .10, width=.55, lp=6500, note='暖琴・貼耳。文字框開啟時壓低'),
    piano_far=S(pno, -29, 'far', .85, width=1., hp=160, lp=2300, note='同一段演奏搬到遠處'),
    hum_core=S(synth=hum_core, lv=-31, wet=0, lp=900, note='無人機低頻・單聲道'),
    hum_wide=S(synth=hum_wide, lv=-29, wet=0, lp=2500, hp=120, note='低頻上方分音・展寬'),
    systems=S(sysn, -28, 'bunker', .22, width=.7, lp=4200, mid=MID, note='機體自檢律動，提供拍點'),
), {'A_選機': dict(piano_near=0, hum_core=-10), 'B_戴面罩': dict(piano_near=-14, piano_far=0, hum_core=-2),
    'C_機甲睜眼': dict(piano_far=-5, hum_core=0, hum_wide=0, systems=0)},
    trigger='進入選機畫面起播；面罩、睜眼由畫面狀態切混音快照', recover='離開流程 400 ms 淡出', fadein=.25)


def t1(n, sr, key):
    t = np.arange(n) / sr; k = 2 ** (key / 12); env = np.minimum(t / .35, 1) ** 2 * np.exp(-np.maximum(t - .35, 0) / .32)
    y = sum(g * np.sin(2 * np.pi * f * k * t) for f, g in ((73.42, .4), (146.8, .5), (220, .3), (330, .12))) * env
    return np.stack([y, y], 1)


def t2(n, sr, key):
    t = np.arange(n) / sr; k = 2 ** (key / 12); env = np.minimum(t / .6, 1) ** 2 * np.exp(-np.maximum(t - .6, 0) / .38); w = np.clip(t / 1.0, 0, 1)
    o = []
    for s in (-1, 1):
        o.append(sum(g * np.sin(2 * np.pi * (f * k + s * w * det) * t + s * w * ph) for f, g, det, ph in ((73.42, .4, 0, 0), (146.8, .5, .5, .5), (220, .35, .8, .9), (293.7, .22, 1.1, 1.2), (440, .1, 1.5, 1.4))) * env)
    return np.stack(o, 1)


cue('E01_T1', '選機→面罩 轉場', dict(swell=S(synth=t1, lv=-29, space='bunker', wet=.3, lp=1400), string=S([N('viola.sus', 0, 62, 0, .3, sec=.75, attack=.45, release=.4), N('viola.sus', 0, 57, 0, .3, sec=.75, attack=.45, release=.4)], -32, 'far', .5, lp=2200, width=.4)),
    {'mix': dict(swell=0, string=0)}, loop=False, secs=1.3, trigger='面罩畫面狀態確認後', recover='自然結束；可被下一轉場取代', fadein=0)
cue('E01_T2', '面罩→機甲睜眼 轉場', dict(swell=S(synth=t2, lv=-28, space='bunker', wet=.3, lp=2200), string=S([N('cello.sus', 0, 50, 0, .35, sec=1.0, attack=.6, release=.5), N('viola.sus', 0, 69, 0, .3, sec=1.0, attack=.7, release=.5, pan=.5), N('viola.sus', 0, 62, 0, .3, sec=1.0, attack=.7, release=.5, pan=-.5)], -30, 'far', .5, lp=3000, width=1.)),
    {'mix': dict(swell=0, string=0)}, loop=False, secs=1.8, trigger='機體視野開啟後', recover='自然結束', fadein=0)

# ───────────────── E02 ─────────────────
pul, thin, skin, cnt, npp = [], [], [], [], []
root = [38, 38, 38, 38, 43, 43, 45, 45]
for bar in range(8):
    r = root[bar]; hi = r + 12 if r < 43 else 50 if r == 43 else 52
    fig = [r, hi, r, 45 if r != 45 else 40, hi, r, 45 if r == 38 else r, hi]
    acc = [.72, .38, .42, .66, .38, .42, .56, .40]
    for k in range(8):
        if bar % 2 and k in (4, 5): continue                       # 每第二小節缺兩格
        b = bar * 4 + k * .5
        pul.append(N('cello.spic', b, fig[k], .28, acc[k], release=.1, pan=-.35 if k % 2 else -.12))
        npp.append(N('slit.hit', b, 0 if k in (0, 3, 6) else 1, .3, acc[k] * .8, pan=.35 if k % 2 else -.35))
        if k in (0, 3): pul.append(N('bass.pizz', b, {38: 38, 43: 31, 45: 33}[r], .45, .62, pan=.1))
        if k in (0, 3, 6) and not (bar % 2 and k == 6):
            thin.append(N('cello.spic', b, fig[k], .3, acc[k], release=.1, pan=-.2)); thin.append(N('bass.pizz', b, {38: 38, 43: 31, 45: 33}[r], .45, .55, pan=.1))
        if k in (0, 3, 6): skin.append(N('tumba.hit', b, 0 if k else -4, .4, .55 if k else .7, pan=.18 if k == 3 else -.1))
    if bar % 2 == 0: skin.append(N('bdrum.hit', bar * 4, 0, 1.2, .55))
    up = {38: (57, 62, 64), 43: (55, 62, 67), 45: (57, 64, 69)}[r]
    seq = [(1, 1, .62), (2, 0, .40), (4, 1, .46), (5, 2, .64), (7, 1, .58)] if bar % 2 == 0 else [(1, 2, .62), (2, 1, .42), (4, 0, .60), (4.5, 0, .40), (5, 1, .66), (5.5, 1, .42), (7, 2, .56)]
    for k, j, v in seq: cnt.append(N('viola.spic', bar * 4 + k * .5, up[j], .18, v, release=.07, pan=.55 if j else .3))
    if bar % 2: cnt += [N('viola.pizz', bar * 4 + 2, up[0], .3, .5, pan=-.5), N('viola.pizz', bar * 4 + 2.5, up[1], .3, .5, pan=-.5)]
lead2 = []
for b, m, d, v in [(12, 62, 1, .5), (13, 69, .5, .52), (13.5, 72, 1.7, .5), (28, 69, 1, .5), (29, 67, .5, .46), (29.5, 64, 2, .44)]:
    lead2 += [N('viola.sus', b, m, d, v, attack=.05, pan=.3), N('cello.sus', b, m - 12, d, v * .9, attack=.06, pan=-.3)]
cue('E02_LOOP', '普通交火至精英壓制', dict(
    pulse=S(pul, -24, wet=.12, lp=6000, mid=MID, note='八分律動，偶數小節第 5、6 格留空'),
    pulse_thin=S(thin, -26, wet=.12, lp=6000, mid=MID, note='精英進場後的骨架'),
    skin=S(skin, -30, 'room', .2, lp=3200, npitch=True, note='軟皮面鼓，無固定音高'),
    mid_counter=S(cnt, -25, wet=.16, lp=6500, width=.7, mid=MID, note='中弦反相，填住缺格'),
    lead=S(lead2, -28, wet=.25, lp=5000, mid=MID, note='主奏殘句；文字框開啟時退開'),
    np_pulse=S(npp, -27, 'room', .2, lp=4500, npitch=True, note='無固定音高替代律動'),
), {'A_普通交火': dict(pulse=0, skin=0, lead=0), 'B_精英壓制': dict(pulse_thin=0, skin=0, mid_counter=0, lead=-3), 'NP_無音高': dict(np_pulse=0, skin=2)},
    trigger='交火已成立（任一方命中或已被發現）後進 A；精英已現身並交戰後切 B', recover='最後一名普通兵離開：下一拍播 E02_OUT 並淡出循環', fadein=.03)
o = [N('cello.spic', b, m, .28, v, pan=-.2) for b, m, v in [(0, 38, .6), (.5, 50, .34), (1, 38, .36), (1.5, 45, .5), (4, 38, .42)]]
cue('E02_OUT', '交火鬆脫（不奏凱）', dict(pulse=S(o + [N('bass.pizz', 0, 38, .5, .5), N('bass.pizz', 4, 38, 1.5, .4)], -26, wet=.2, lp=5000),
    ring=S([N('cello.sus', 1.5, 38, 4, .34, attack=.4, release=1.4, pan=-.2), N('cello.sus', 1.5, 45, 4, .30, attack=.5, release=1.4, pan=.2), N('viola.sus', 3, 64, 3, .26, attack=.5, release=1.6, pan=.4)], -30, 'far', .35, lp=3200)),
    {'mix': dict(pulse=0, ring=0)}, beats=8, loop=False, tail=2.2, trigger='最後一名普通兵離開後的下一拍', recover='回探索底樂；再交火可直接打斷', fadein=0)

# ───────────────── E03 ─────────────────
wl, wm, pl, cov, n3 = [], [], [], [], []
for i, (c1, c2, bs) in enumerate([(38, 45, 38), (38, 43, 38), (43, 50, 31), (40, 45, 33)]):
    b = i * 8; wl += [N('cello.trem', b, c1, 8.3, .42 + .05 * (i % 2), attack=.5, release=.7, pan=-.3), N('cello.trem', b, c2, 8.3, .38, attack=.6, release=.7, pan=.3), N('bass.sus', b, bs, 8.2, .5, attack=.4, release=.6)]
for i, (a, c) in enumerate([(57, 64), (55, 62), (57, 62), (52, 55)]):
    b = i * 8; wm += [N('viola.trem', b, a, 8.4, .34, attack=1., release=.9, pan=-.6), N('viola.trem', b + 4, a, 4.4, .42, attack=1.2, release=.9, pan=-.6), N('viola.trem', b, c, 8.4, .34, attack=1., release=.9, pan=.6), N('viola.trem', b + 4, c, 4.4, .42, attack=1.2, release=.9, pan=.6)]
for bar in range(8):
    bs = [38, 38, 38, 38, 31, 31, 33, 33][bar]; c = [38, 38, 38, 38, 43, 43, 45, 45][bar]
    for b, v in ((0, .62), (1.5, .46), (3, .5)):
        pl += [N('bass.pizz', bar * 4 + b, bs, .9, v), N('cello.pizz', bar * 4 + b, c + (12 if b == 1.5 else 0), .8, v * .8)]
        pl += [N('marimba.hit', bar * 4 + b, c + 12, .5, v * .8, pan=-.35), N('viola.pizz', bar * 4 + b, c + 12 if c > 35 else 50, .3, v * .8, pan=.4)]
        n3 += [N('tumba.hit', bar * 4 + b, -5, .4, v), N('slit.hit', bar * 4 + b, 0, .3, v)]
    for j, b in enumerate((0, .5, 1.5, 2, 3, 3.5)):
        v = (.6, .36, .5, .36, .55, .34)[j]; m = c + (12 if j % 2 else 0)
        cov += [N('cello.pizz', bar * 4 + b, m, .07, v, release=.05, pan=-.3 if j % 2 else .3), N('viola.pizz', bar * 4 + b, max(m + 12, 50), .05, v * .7, release=.04, pan=.3 if j % 2 else -.3)]


def grain(n, sr, key):
    t = np.arange(n) / n; dur = n / sr; o = []
    for c in range(2):
        x = e.shaped_noise(n, ('g', c), [(150, 1.2, 1.), (330, 1.0, .5), (700, .8, .1)]); r = round(11.5 * dur) + c
        o.append(x * (.55 + .45 * np.sin(2 * np.pi * r * t) ** 2) * (.8 + .2 * np.sin(2 * np.pi * 2 * t + c)))
    return np.stack(o, 1)


cue('E03_LOOP', '首領已突入後排', dict(
    weave_low=S(wl, -26, wet=.15, lp=2600, width=.8, note='低弦碎弓織度'),
    weave_mid=S(wm, -31, wet=.25, lp=3600, width=.8, mid=((1500, .7, -5),), note='中弦織度，左右對稱、不帶方位'),
    pulse_low=S(pl, -23.5, wet=.12, lp=5000, note='長撥奏拍點'),
    cover=S(cov, -25, 'room', .12, lp=6000, note='有人掩護：同拍點收短音值'),
    np_grain=S(n3, -28, 'room', .15, lp=2000, synth=grain, npitch=True, note='無音高擦弦顆粒 + 軟皮拍點'),
), {'A_已受壓': dict(weave_low=0, weave_mid=0, pulse_low=0), 'B_有人掩護': dict(weave_low=-4, weave_mid=-3, cover=0), 'NP_無音高': dict(np_grain=0)},
    trigger='後排實際受傷，或與首領的交火已成立，才淡入；起手、假動作、位移一律不觸發', recover='後排脫離威脅：600 ms 淡出；換另一位後排時循環續播、不重觸發、不改聲像', fadein=.15)

# ───────────────── E04 ─────────────────
br, tr, ed, an, n4 = [], [], [], [], []
for i in range(4):
    br += [N('cello.sus', i * 8, 38, 8.3, .55, attack=.25, release=.5, pan=-.35, rr=i), N('cello.sus', i * 8 + 4, 45, 8.3, .50, attack=.3, release=.5, pan=.35, rr=i)]
br += [N('bass.sus', 2, 38, 16.3, .55, attack=.3, release=.5), N('bass.sus', 18, 38, 16.3, .55, attack=.3, release=.5)]
for bar in range(8):
    v = .40 + .10 * (bar % 4) / 3
    tr += [N('cello.trem', bar * 4, 50, 4.3, v, attack=.35, release=.5, pan=-.5, rr=bar), N('viola.trem', bar * 4, 57, 4.3, v * .9, attack=.4, release=.5, pan=.5), N('cello.trem', bar * 4 + 2, 45, 4.3, v * .9, attack=.4, release=.5, pan=.1)]
    an += [N('cello.spic', bar * 4, 38, .4, .6, pan=-.2), N('cello.spic', bar * 4 + 2.5, 45, .4, .44, pan=.2), N('bass.pizz', bar * 4, 38, .8, .5)]
    an += [N('viola.pizz', bar * 4, 50, .3, .55, pan=.4), N('marimba.hit', bar * 4, 50, .4, .5, pan=-.4), N('viola.pizz', bar * 4 + 2.5, 57, .3, .46, pan=.4), N('marimba.hit', bar * 4 + 2.5, 57, .4, .42, pan=-.4)]
    n4 += [N('slit.hit', bar * 4, 0, .3, .6), N('slit.hit', bar * 4 + 2.5, 1, .3, .46)]
    n4 += [N('tumba.hit', bar * 4, -5, .5, .6), N('tumba.hit', bar * 4 + 2.5, -3, .5, .42)]
for b, m in ((0, 57), (8, 55), (16, 57), (24, 52)): ed += [N('viola.sus', b, m, 8.3, .42, attack=.5, release=.7, pan=.45), N('viola.sus', b, 62, 8.3, .34, attack=.7, release=.7, pan=-.45)]


def fric(n, sr, key):
    t = np.arange(n) / n
    return np.stack([e.shaped_noise(n, ('f', c), [(110, .9, 1.), (240, .8, .6), (520, .7, .12)]) * (.8 + .2 * np.sin(2 * np.pi * 4 * t + c * .6)) for c in range(2)], 1)


cue('E04_LOOP', '重裝護衛／劍士挑釁成功', dict(
    brace=S(br, -25, wet=.12, lp=2800, width=.7, note='頂住的低弓，換弓錯開不斷音'),
    anchor=S(an, -23.5, wet=.12, lp=5500, note='拍點'),
    edge=S(ed, -31, wet=.25, lp=3600, width=.8, mid=((1500, .7, -5),), note='守線長音'),
    tremble=S(tr, -27.5, wet=.15, lp=3200, width=.8, note='首領猛壓時加入的顫弓'),
    np_brace=S(n4, -28, 'room', .15, lp=1800, synth=fric, npitch=True, note='無音高低摩擦 + 拍點'),
), {'A_頂住': dict(brace=0, anchor=0, edge=0), 'B_猛壓顫動': dict(brace=0, anchor=0, edge=-3, tremble=0), 'NP_無音高': dict(np_brace=0)},
    trigger='挑釁判定成功後先播 E04_IN 再接循環；挑釁失敗：不播任何音樂', recover='主動脫離或挑釁結束：E04_OUT，循環 500 ms 淡出', fadein=.4)
cue('E04_IN', '挑釁成功・上弓', dict(bow=S([N('cello.spic', 0, 38, .5, .75, pan=-.2), N('cello.spic', 0, 45, .5, .7, pan=.2), N('bass.pizz', 0, 38, 1.5, .7), N('cello.sus', 0, 38, 3.4, .55, attack=.5, release=.8, pan=-.35), N('cello.sus', .5, 45, 3, .5, attack=.5, release=.8, pan=.35)], -23, wet=.15, lp=4500)),
    {'mix': dict(bow=0)}, beats=4, loop=False, tail=1.0, trigger='挑釁判定成功的當下（可不等拍）', recover='自然交疊進循環', fadein=0)
cue('E04_OUT', '撤層・收弓', dict(bow=S([N('cello.sus', 0, 38, 1.6, .45, attack=.05, release=1.5, pan=-.35), N('cello.sus', 0, 45, 2.4, .38, attack=.08, release=1.6, pan=.35), N('harp.pluck', 2, 50, 3, .3, pan=-.3), N('harp.pluck', 2.5, 57, 3, .26, pan=.3)], -27, wet=.3, lp=3600)),
    {'mix': dict(bow=0)}, beats=4, loop=False, tail=1.8, trigger='主動脫離／挑釁時間結束', recover='回宿主底樂', fadein=0)

# ───────────────── E05 ─────────────────


def subdrop(n, sr, key):
    t = np.arange(n) / sr; f = 36 + 46 * np.exp(-t / .13); y = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / .16) + .35 * np.sin(4 * np.pi * np.cumsum(f) / sr) * np.exp(-t / .10)
    y[:48] *= np.linspace(0, 1, 48); return np.stack([y, y], 1) * 5


ch, n5 = [], []
for b, ns, v in [(1, (50, 57, 64, 69), .62), (1.5, (50, 57, 64, 69), .5), (3, (55, 62, 69), .6), (4.5, (50, 57, 62, 64), .6), (5, (50, 57, 62, 64), .48), (6.5, (57, 62, 67), .5)]:
    for j, m in enumerate(ns): ch += [N('viola.spic' if m >= 57 else 'cello.spic', b, m, .25, v, pan=(-.55, .5, -.3, .6)[j]), N('harp.pluck', b, m, .35, v * .7, pan=(.5, -.5, .3, -.6)[j]), N('piano.hit', b, m, .22, v * .8, release=.12)]
    n5 += [N('slit.hit', b, 1, .3, v, pan=-.3), N('tumba.hit', b, 3, .3, v, pan=.3)]
cue('E05_BREAK', '護盾破裂', dict(
    release=S([N('bdrum.hit', 0, 0, 1, .7)], -22, 'room', .1, synth=subdrop, lp=900, hp=28, npitch=True, note='低頻瞬間鬆開（下滑後消失）；同時宿主低頻分軌靜音 0.9 拍'),
    chords=S(ch, -23, wet=.16, lp=6500, width=.8, mid=MID, note='短和弦，留給反攻'),
    ring=S([N('viola.sus', 1, 64, 5, .26, attack=.4, release=1.4, pan=.5), N('viola.sus', 1, 57, 5, .26, attack=.4, release=1.4, pan=-.5)], -32, 'far', .4, lp=3500),
    np_hits=S(n5, -25, 'room', .2, lp=4500, npitch=True, note='無音高替代短擊'),
), {'mix': dict(release=0, chords=0, ring=0), 'NP_無音高': dict(release=0, np_hits=0)}, beats=8, loop=False, tail=1.6,
    trigger='破盾結果確認（連擊或反擊皆同），立即播', recover='2 小節自然結束；鎖定 2 秒，多段命中不重播', fadein=0)


def glass(n, sr, key):
    t = np.arange(n) / sr; y = np.zeros(n)
    for t0, f0, g in ((0, 1130, .5), (.07, 1610, .5)):
        q = np.maximum(t - t0, 0); on = (t >= t0)
        for r, a, d in ((1, 1, .22), (1.47, .5, .14), (2.09, .3, .09), (2.83, .15, .05)): y += on * g * a * np.sin(2 * np.pi * f0 * r * q) * np.exp(-q / d) * np.minimum(q / .001, 1)
    return np.stack([y, y], 1)


cue('E05_COUNTER', '反擊成功・輕回應', dict(
    light=S([N('glock.hit', 0, 81, 0, .3, sec=1.0, pan=-.25), N('glock.hit', 0, 88, 0, .26, sec=1.0, delay=.07, pan=.25), N('harp.pluck', 0, 69, 0, .4, sec=1.0, pan=-.2), N('harp.pluck', 0, 76, 0, .36, sec=1.0, delay=.07, pan=.2)], -27, 'room', .2, lp=8000, hp=250, width=.15),
    np_light=S(synth=glass, lv=-30, space='room', wet=.15, lp=6000, hp=300, npitch=True)),
    {'mix': dict(light=0), 'NP_無音高': dict(np_light=0)}, loop=False, secs=1.5, trigger='反擊判定成功；若同一刻破盾，與 E05_BREAK 同起點疊放', recover='自然結束；0.4 秒內不重觸發', fadein=0)

# ───────────────── E06 ─────────────────
clk, p0, m1, m2, m3, m4 = [], [], [], [], [], []
for bar in range(8):
    B = bar * 4; g = bar in (4, 5); a = bar in (6, 7)
    clk += [N('tumba.hit', B, -3, .4, .6, pan=-.1), N('tumba.hit', B + 2, 0, .4, .45, pan=.1)] + [N('slit.hit', B + k + .5, 2, .2, .34, pan=.3 if k % 2 else -.3) for k in range(4)]
    r = 31 if g else 33 if a else 38
    m1 += [N('bass.pizz', B, r, 1.3, .62), N('cello.sus', B, 43 if g else 45 if a else 38, 2.2, .42, attack=.08, release=.4), N('bass.pizz', B + 2.5, 38 if g else 33, 1, .48), N('cello.pizz', B + 2.5, 50 if g else 45, .8, .46)]
    u = (62, 67, 69) if g else (64, 69, 72 - 3) if a else (62, 64, 69)
    m2 += [N('viola.spic', B + 1.5, u[0], .2, .46), N('viola.spic', B + 1.75, u[1], .2, .5), N('viola.spic', B + 2, u[2], .3, .62)] + ([N('viola.pizz', B + 3.75, u[1], .2, .4)] if bar % 2 else [])
    h = (55, 62, 67) if g else (57, 62, 64) if a else (57, 62, 64)
    m3 += [N('harp.pluck', B + 2.5, h[0], .9, .46), N('harp.pluck', B + 3, h[1], .9, .44), N('harp.pluck', B + 3.5, h[2] + 12 * (bar % 2), 1.2, .42)]
    m4 += [N('marimba.hit', B + .5, 62 if not g else 55, .4, .5), N('marimba.hit', B + 1, 57 if not g else 62, .4, .56)] + ([N('marimba.hit', B + 3.25, 64, .3, .4)] if bar % 2 == 0 else [N('marimba.hit', B + 3, 57, .3, .42)])
for b, m, d, v in [(0, 62, 1, .44), (1, 69, 1.8, .42), (6, 64, 1, .34), (8, 69, 1, .42), (9, 67, .5, .38), (9.5, 64, 2, .40), (16, 67, 1, .42), (17, 71, 2, .40), (24, 69, 1, .40), (25, 64, 2, .36), (30, 62, 1.8, .3)]:
    p0.append(N('piano.hit', b, m, d, v))
CTR = ((1200, .7, -4), (2600, .8, -3))
cue('E06_LOOP', '隊友倒地・少一人的合奏', dict(
    clock=S(clk, -28, 'room', .2, lp=4000, npitch=True, note='不變的拍子'),
    p0_self=S(p0, -26, 'room', .25, pan=0, width=.5, lp=4800, mid=CTR, note='主角：舊琴'),
    m1_guard=S(m1, -25, wet=.12, pan=-.12, lp=4000, note='隊員 1（暫配重裝護衛）：低弦'),
    m2_blade=S(m2, -26, wet=.15, pan=.6, lp=6500, note='隊員 2（暫配劍士）：中提琴短弓'),
    m3_member=S(m3, -26, wet=.2, pan=-.62, lp=6000, note='隊員 3：豎琴'),
    m4_member=S(m4, -26, wet=.15, pan=.35, lp=5000, note='隊員 4：馬林巴'),
), {'FULL_五人': dict(clock=0, p0_self=0, m1_guard=0, m2_blade=0, m3_member=0, m4_member=0),
    'DOWN_1': dict(clock=0, p0_self=0, m2_blade=0, m3_member=0, m4_member=0), 'DOWN_2': dict(clock=0, p0_self=0, m1_guard=0, m3_member=0, m4_member=0),
    'DOWN_3': dict(clock=0, p0_self=0, m1_guard=0, m2_blade=0, m4_member=0), 'DOWN_4': dict(clock=0, p0_self=0, m1_guard=0, m2_blade=0, m3_member=0),
    'NEAR_1_接近救援': dict(clock=5, p0_self=-60, m2_blade=-3, m3_member=-3, m4_member=-8), 'NP_無音高': dict(clock=3)},
    trigger='倒地狀態確認後抽掉該員分軌（120 ms 淡出，拍子不停）；進入救援距離切 NEAR 快照', recover='隊員恢復：下一小節起點以 250 ms 淡回該員分軌', fadein=.12)

# ───────────────── E07 ─────────────────
dy = []
for i in range(4): dy += [N('viola.sus', i * 8, 57, 8.6, .40, attack=.6, release=.9, pan=-.12, rr=i), N('viola.sus', i * 8 + 4, 59, 8.6, .38, attack=.7, release=.9, pan=.12, rr=i)]
nm = [N('harp.pluck', b, m, d, v) for b, m, d, v in [(0, 62, 1.5, .5), (1, 69, 1, .46), (1.5, 71, 3, .48), (8, 67, 1.5, .44), (9, 69, 1, .42), (9.5, 64, 3, .44), (16, 62, 1.5, .48), (17, 69, 3, .44), (22, 64, 1.5, .32), (24, 64, 1.5, .42), (25, 62, 1, .40), (25.5, 57, 3, .38)]]
lk = []; n7 = []
for bar in range(8):
    lk += [N('cello.pizz', bar * 4, 50 if bar < 6 else 45, .5, .48, release=.12), N('cello.pizz', bar * 4 + 2.5, 57, .3, .36, release=.1)]
    n7 += [N('slit.hit', bar * 4, 0, .3, .5), N('slit.hit', bar * 4 + 2.5, 1, .3, .36)]
NAR = ((900, .6, 3),)
cue('E07_LOOP', '連結外骨骼・肩側視野', dict(
    dyad=S(dy, -27, 'room', .15, width=.25, lp=2600, hp=180, note='A3–B3 相黏二音，交替換弓'),
    narrow_motif=S(nm, -26, 'chair', .3, pan=.22, width=.1, hp=420, lp=2600, bells=NAR, note='原旋律縮進窄頻肩側；固定位置、非方向提示'),
    pulse_link=S(lk, -26, 'room', .12, width=.3, lp=2800, hp=90, note='拍點'),
    np_link=S(n7, -28, 'room', .2, width=.3, lp=3000, npitch=True, synth=lambda n, sr, key: np.repeat(e.shaped_noise(n, ('lk',), [(420, .7, 1.)])[:, None], 2, 1) * .12, note='無音高替代'),
), {'mix': dict(dyad=0, narrow_motif=0, pulse_link=0), 'NP_無音高': dict(np_link=0)},
    trigger='隊友失能且約定允許、連結完成後', recover='恢復自主：E07_RECOVER；主動或被迫斷開：E07_RELEASE；兩者皆以循環 300 ms 淡出交疊', fadein=.3)
cue('E07_RECOVER', '恢復自主', dict(
    open=S([N('viola.sus', 0, 57, 1.8, .38, attack=.12, release=.5, pan=-.1), N('viola.sus', 0, 59, 1.6, .36, attack=.12, release=.5, pan=.1), N('viola.sus', 2, 57, 4.4, .4, attack=.25, release=1.6, pan=-.55), N('viola.sus', 2, 64, 4.4, .4, attack=.3, release=1.6, pan=.55), N('cello.sus', 2, 50, 4.4, .4, attack=.25, release=1.6)], -27, wet=.25, lp=4500, width=.9),
    harp=S([N('harp.pluck', 2 + .5 * i, m, 3, .42 - .03 * i, pan=(-.5, .4, -.2, .6)[i]) for i, m in enumerate((62, 64, 69, 74))], -27, wet=.3, lp=6000)),
    {'mix': dict(open=0, harp=0)}, beats=8, loop=False, tail=2.0, trigger='隊友恢復自主', recover='回 E06 FULL 或宿主底樂', fadein=0)
cue('E07_RELEASE', '平順斷開', dict(let_go=S([N('viola.sus', 0, 57, 0, .38, sec=1.15, attack=.06, release=.8, pan=-.1), N('viola.sus', 0, 59, 0, .36, sec=.35, attack=.06, release=.7, pan=.1)], -28, 'room', .25, width=.25, lp=2600, hp=180)),
    {'mix': dict(let_go=0)}, loop=False, secs=2.0, trigger='斷開連結', recover='回宿主底樂', fadein=0)

# ───────────────── E08 ─────────────────
hl, st, rt, n8 = [], [], [], []
for i, (a, c, b_) in enumerate([(38, 45, 38), (38, 43, 38), (38, 45, 38), (40, 45, 33)]):
    B = i * 8; hl += [N('cello.sus', B, a, 8.4, .62, attack=.3, release=.6, pan=-.35), N('cello.sus', B + .5, c, 8.2, .56, attack=.35, release=.6, pan=.35), N('bass.sus', B, b_, 8.4, .62, attack=.25, release=.6)]
for b, ns in ((0, (51, 57)), (8, (55, 61)), (16, (53, 58)), (24, (56, 62))): st += [N('viola.sus', b, ns[0], 8.5, .48, attack=.8, release=.9, pan=-.55), N('viola.sus', b + 1, ns[1], 7.5, .46, attack=.9, release=.9, pan=.55)]
who = ['viola.pizz', 'harp.pluck', 'marimba.hit', 'both']
for p in range(4):
    B = p * 8; run = [(0, 62), (.5, 64), (1.5, 69), (2, 67), (3, 64), (3.5, 69), (4, 74), (4.5, 69), (5.5, 74)]
    for k, (b, m) in enumerate(run):
        x = -.72 + 1.44 * b / 5.5; v = .62 - .035 * k
        for w in (['viola.pizz', 'harp.pluck'] if who[p] == 'both' else [who[p]]): rt.append(N(w, B + b, m, .35, v * (.8 if who[p] == 'both' else 1), pan=x))
        n8.append(N('slit.hit', B + b, (1, 2, 3)[k % 3], .3, v, pan=x))
    n8 += [N('tumba.hit', B, -5, .5, .6), N('tumba.hit', B + 4, -5, .5, .5)]
cue('E08_LOOP', '強行掩護', dict(
    hold_low=S(hl, -24, wet=.14, lp=2600, width=.7, note='低弦長弓，頂住'),
    anchor=S([q for bar in range(8) for q in (N('cello.spic', bar * 4, 50, .4, .55, pan=-.3), N('viola.pizz', bar * 4, 50, .3, .55, pan=.35), N('bass.pizz', bar * 4, 38 if bar < 6 else 33, .8, .5), N('cello.pizz', bar * 4 + 2, 57, .3, .42, pan=.3), N('marimba.hit', bar * 4 + 2, 57, .4, .42, pan=-.35))], -25, wet=.14, lp=5000, note='拍點，隊友撤退時退後'),
    strain=S(st, -28, wet=.25, lp=3200, width=.8, mid=((1500, .7, -5),), note='不穩定音；宿主和聲衝突時關掉'),
    retreat=S(rt, -23.5, wet=.18, lp=6500, note='四位隊友輪流從旁穿過的撤退節奏（固定編排，非方位資訊）'),
    np_push=S(n8, -27, 'room', .2, lp=4000, synth=lambda n, sr, key: fric(n, sr, key) * .3, npitch=True, note='無音高替代'),
), {'A_頂住': dict(hold_low=0, strain=0, anchor=0), 'B_隊友撤退中': dict(hold_low=-1, strain=-3, anchor=-7, retreat=0), 'NP_無音高': dict(np_push=0)},
    trigger='機甲已擋住路線後進 A；有隊友開始撤離切 B', recover='可無限延長；掩護結束播 E08_OUT。結局由事件決定（E09 或 E10）', fadein=.25)
cue('E08_OUT', '掩護結束（中性）', dict(low=S([N('cello.sus', 0, 38, 2.5, .5, attack=.06, release=1.8, pan=-.35), N('cello.sus', 0, 45, 3.5, .46, attack=.08, release=1.8, pan=.35), N('viola.sus', 0, 57, 1.5, .4, attack=.1, release=.6, pan=.4), N('viola.sus', 1.5, 55, 3.5, .36, attack=.3, release=1.6, pan=.4)], -26, wet=.25, lp=3200),
    pluck=S([N('harp.pluck', 2, 62, 2, .4, pan=-.4), N('viola.pizz', 3.5, 64, .5, .36, pan=.5), N('harp.pluck', 4, 57, 3, .34, pan=-.2)], -29, wet=.3)),
    {'mix': dict(low=0, pluck=0)}, beats=8, loop=False, tail=1.8, trigger='掩護結束且結果未定', recover='依實際結果接 E09／E10／宿主', fadein=0)

# ───────────────── E09 ─────────────────


def collapse(n, sr, key):
    t = np.arange(n) / sr; k = 2 ** (key / 12); w = np.exp(-t / .28); o = []
    for s in (-1, 1):
        x = e.shaped_noise(n, ('col', s), [(180, 1.2, 1.), (420, 1., .3)]) * .25
        y = sum(g * np.sin(2 * np.pi * f * k * t * (1 - .02 * t) + s * w * p) for f, g, p in ((146.8, .5, .8), (220, .4, 1.1), (330, .2, 1.4)))
        o.append((y + x) * np.exp(-t / .26))
    a = np.stack(o, 1); a[:240] *= np.linspace(0, 1, 240)[:, None]; m = a.mean(1, keepdims=True); ww = np.clip(1 - t / .9, 0, 1)[:, None]
    return m + (a - m) * ww


def chair(n, sr, key):
    y = e.shaped_noise(n, ('room',), [(140, 1., 1.), (300, 1.2, .5), (900, 1., .05)]); return np.stack([y, y], 1) * .8 + .2 * np.stack([e.shaped_noise(n, ('rm', c), [(200, 1.4, 1.)]) for c in range(2)], 1)


cue('E09_CUT', '斷線收束', dict(collapse=S(synth=collapse, lv=-29, space='room', wet=.15, lp=1500, note='機甲遠景向單聲道塌縮，0.9 秒後只剩乾室')), {'mix': dict(collapse=0)}, loop=False, secs=1.8,
    trigger='畫面斷線的同一刻；宿主與所有 E 層 15 ms 收掉', recover='接 E09_EP；爆炸由音效負責', fadein=0)
cue('E09_EP', '椅邊・電鋼琴補白', dict(ep=S([N('ep.x', 1, 50, 2.6, .42), N('ep.x', 1.03, 57, 2.6, .36), N('ep.x', 1.06, 64, 2.8, .42), N('ep.x', 3.5, 71, .6, .34), N('ep.x', 5, 69, 3, .38)], -25, 'chair', .35, width=.25, lp=4200)), {'mix': dict(ep=0)}, beats=8, loop=False, tail=2.4,
    trigger='本體畫面出現後（可跳過）', recover='接 E09_HOLD 或直接切 E07／E10／E12', fadein=0)
eph = []
for b, ns, d, v in [(1, (50, 57, 64), 5, .40), (5.5, (69,), 2, .32), (9, (43, 50, 59), 5, .38), (14, (64,), 2.5, .3), (17, (50, 57), 5, .38), (21.5, (71,), .6, .32), (22, (69,), 2.5, .34), (25, (45, 52, 55, 62), 5, .38), (30, (64,), 1.8, .28)]:
    eph += [N('ep.x', b + .03 * i, m, d, v) for i, m in enumerate(ns)]
sm = []; n9 = []
for bar in range(8):
    for b, v in ((0, .5), (1.5, .36), (3, .42)): sm.append(N('cello.pizz', bar * 4 + b, (50, 57, 50)[int(b / 1.5)], .12, v, release=.08)); n9.append(N('slit.hit', bar * 4 + b, 0 if b == 0 else 1, .25, v))
cue('E09_HOLD', '椅邊停留循環', dict(
    ep=S(eph, -27, 'chair', .35, width=.25, lp=4000, mid=((2400, .8, -3),), note='電鋼琴'),
    room=S(synth=chair, lv=-46, wet=0, lp=1200, note='乾室環境（極輕）'),
    still_moving=S(sm, -28, 'chair', .3, width=.3, lp=3000, note='仍有隊友在撤退：遠遠的拍點'),
    np_tick=S(n9, -30, 'chair', .3, width=.3, lp=3000, npitch=True, note='無音高替代'),
), {'A_只剩本體': dict(ep=0, room=0), 'B_仍可救援': dict(ep=0, room=0, still_moving=0), 'NP_無音高': dict(room=3, np_tick=0)},
    trigger='E09_EP 之後停留；仍有救援可能時切 B', recover='玩家行動後 200 ms 淡出', fadein=.3)

# ───────────────── E10 ─────────────────
ph = []
for ins, o_, v, p in (('piano.hit', 0, .5, 0), ('harp.pluck', 0, .46, -.35), ('viola.sus', 0, .46, .35), ('cello.sus', -12, .46, -.25)):
    for b, m, d in ((0, 62, 1), (1, 69, .5), (1.5, 71, .55)): ph.append(N(ins, b, m + o_, d, v, pan=p, **(dict(attack=.05, release=.3) if 'sus' in ins else {})))
n4_ = []
for ins, o_, v, p in (('piano.hit', 0, .5, 0), ('harp.pluck', 0, .46, -.35), ('viola.sus', 0, .46, .35), ('cello.sus', -12, .46, -.25)): n4_.append(N(ins, 2, 66 + o_, 3.6, v, pan=p, **(dict(attack=.06, release=1.6) if 'sus' in ins else {})))
bd = [N('cello.sus', 0, 38, 5.8, .44, attack=.08, release=1.8, pan=-.3), N('cello.sus', 0, 45, 5.8, .40, attack=.1, release=1.8, pan=.3), N('bass.pizz', 0, 38, 2, .55), N('piano.hit', 0, 50, 3.5, .42), N('piano.hit', .02, 57, 3.5, .38),
      N('bass.pizz', 4, 31, 2, .46), N('harp.pluck', 4, 55, 3, .4, pan=-.4), N('harp.pluck', 4.5, 62, 3, .38, pan=.1), N('harp.pluck', 5, 69, 3, .34, pan=.4), N('marimba.hit', 2.5, 57, .5, .4), N('marimba.hit', 3, 62, .5, .36), N('cello.pizz', 6, 50, 1.5, .4), N('bass.pizz', 6, 38, 4, .42)]
col = [N('glock.hit', 4, 88, 2, .26, pan=.35), N('glock.hit', 4.5, 85, 2.5, .24, pan=-.3), N('viola.sus', 3.5, 76, 3, .36, attack=.4, release=1.8, pan=.5), N('viola.sus', 4, 73, 2.6, .32, attack=.5, release=1.8, pan=-.5), N('piano.hit', 4, 76, 3, .36), N('piano.hit', 4.5, 73, 3, .3)]
cue('E10_END', '安全撤離', dict(
    band=S(bd, -26, wet=.22, lp=6000, note='小隊合奏'), phrase3=S(ph, -24, wet=.22, lp=6000, note='D4 A4 B4，三顆'),
    note4=S(n4_, -24, wet=.25, lp=6000, note='F♯4，最後一顆；全員全機返還才放'), color=S(col, -28, wet=.3, lp=8000, note='九度與大七度色彩')),
    {'A_機甲未歸': dict(band=0, phrase3=0), 'B_全員全機': dict(band=0, phrase3=0, note4=0, color=0)}, beats=8, loop=False, tail=3.0,
    trigger='撤離結果確認。A：小隊回、機甲留下；B：全員全機返還。兩者都不檢查首領是否擊破', recover='接 E10_REST；按繼續可隨時離開', fadein=0)
rb, rp, rc = [], [], []
for i, ns in enumerate([(38, 45, 64), (43, 50, 62), (38, 45, 55), (45, 52, 62)]):
    rb += [N('cello.sus' if m < 57 else 'viola.sus', i * 8 + .5 * j, m, 8.3, .34, attack=.9, release=1.2, pan=(-.4, .4, .1)[j]) for j, m in enumerate(ns)]
for bar in range(8):
    s = [(50, 57, 64, 57), (50, 57, 62, 57), (55, 62, 69, 62), (55, 62, 64, 62), (50, 57, 62, 57), (50, 55, 62, 55), (52, 57, 62, 57), (52, 57, 64, 57)][bar]
    rp += [N('harp.pluck', bar * 4 + k, m, 1.4, .36 if k == 0 else .27, pan=(-.4, .1, .4, -.1)[k]) for k, m in enumerate(s)] + [N('bass.pizz', bar * 4, (38, 38, 31, 31, 38, 38, 33, 33)[bar], 1.5, .4)] + ([N('marimba.hit', bar * 4 + 2.5, 57, .5, .3)] if bar % 2 else [])
for b, m, d, v in [(2, 78, 2, .3), (6, 76, 2, .28), (11, 71, 2, .3), (18, 73, 2, .28), (19, 76, 2, .28), (27, 73, 1, .26), (28, 74, 3, .28)]: rc += [N('piano.hit', b, m, d, v), N('viola.sus', b, m - 12 if m > 74 else m, d, v, attack=.3, release=.8, pan=.4)]
cue('E10_REST', '撤離後停留循環', dict(bed=S(rb, -29, 'far', .25, lp=3600, width=.8), soft_pulse=S(rp, -26.5, wet=.22, lp=5000), color_bed=S(rc, -30, wet=.3, lp=6000, note='只在 B 開')),
    {'A_機甲未歸': dict(bed=0, soft_pulse=0), 'B_全員全機': dict(bed=0, soft_pulse=0, color_bed=0)}, trigger='E10_END 第 2 小節末起接', recover='關閉結算／進下一畫面 500 ms 淡出', fadein=.6)

# ───────────────── E11 ─────────────────
cue('E11_STOP', '行動中止與整備', dict(
    wood=S([N('marimba.hit', 0, 69, 1, .55, pan=-.2), N('slit.hit', 0, 2, .3, .3, pan=-.2), N('marimba.hit', 1, 64, 1.5, .5, pan=.2), N('slit.hit', 1, 1, .3, .28, pan=.2)], -24, 'room', .28, lp=6000, note='兩顆下行木音'),
    chord=S([N('cello.sus', 1.5, 45, 4.6, .36, attack=.35, release=1.0, pan=-.3), N('viola.sus', 1.5, 55, 4.6, .34, attack=.4, release=1.0, pan=.4), N('viola.sus', 1.5, 62, 4.6, .34, attack=.4, release=1.0, pan=-.45), N('viola.sus', 1.5, 64, 4.6, .3, attack=.5, release=1.0, pan=.55)] + [N('piano.hit', 1.5, m, 4, .3) for m in (45, 55, 62, 64)], -28, wet=.25, lp=3800, note='A7sus，不解決'),
    np_wood=S([N('slit.hit', 0, 2, .3, .5, pan=-.2), N('slit.hit', 1, 0, .3, .46, pan=.2)], -26, 'room', .3, npitch=True)),
    {'mix': dict(wood=0, chord=0), 'NP_無音高': dict(np_wood=0)}, beats=8, loop=False, tail=.6, trigger='行動中止確認', recover='按重試：任何時刻 60 ms 淡出；否則 2 小節內接機庫底樂', fadein=0)

# ───────────────── E12 ─────────────────
cod = [N('piano.hit', .02 * i, m, 3.9, .42, release=.7) for i, m in enumerate((62, 50, 57))] + [N('piano.hit', b, m, d, v, release=.9) for b, m, d, v in ((1, 69, .8, .40), (1.5, 71, 2.5, .42), (4, 67, 1.6, .36), (5, 64, 2.6, .34), (6, 43, 7, .32), (6.03, 50, 7, .3), (6.06, 57, 7, .3), (6.5, 62, 6.5, .28))]


def res_mech(n, sr, key):
    a = collapse(n, sr, key); t = np.arange(n) / sr; return a * np.exp(-t / .5)[:, None]


def res_cam(n, sr, key):
    t = np.arange(n) / sr; x = e.shaped_noise(n, ('cam',), [(700, .5, 1.)]) * np.exp(-t / .12) + .9 * np.sin(2 * np.pi * 587 * 2 ** (key / 12) * t) * np.exp(-t / .18) * .5; x[:96] *= np.linspace(0, 1, 96); return np.stack([x, x], 1)


def res_body(n, sr, key):
    t = np.arange(n) / sr; return chair(n, sr, key) * (np.minimum(t / .5, 1) * np.clip((n / sr - t) / .8, 0, 1))[:, None]


cue('E12_CODA', '實戰回聲歸零', dict(
    old_piano=S(cod, -25, 'room', .14, width=.5, lp=6500, note='E01 的舊琴，第 0 sample 就起音；四種銜接共用同一份 PCM'),
    s1_mech=S([N('cello.trem', 0, 38, 0, .5, sec=.25, attack=.004, release=1.2, pan=-.4), N('cello.sus', 0, 45, 0, .5, sec=.2, attack=.004, release=1.3, pan=.4)], -31, 'far', .6, synth=res_mech, lp=1600, width=1., note='從機甲切回：寬的低弦殘響收窄'),
    s2_camera=S(synth=res_cam, lv=-35, space='chair', wet=.3, pan=.15, width=.1, hp=400, lp=2200, note='從救援攝影機切回：小鏡頭窄頻熄滅'),
    s3_link=S([N('viola.sus', 0, 57, 0, .4, sec=.9, attack=.004, release=.8, pan=-.1), N('viola.sus', 0, 59, 0, .38, sec=.3, attack=.004, release=.7, pan=.1)], -33, 'room', .3, width=.25, hp=180, lp=2400, note='從外骨骼連結切回：相黏二音依序放手'),
    s4_body=S(synth=res_body, lv=-46, space='chair', wet=0, lp=1200, note='從斷訊靜默切回：只剩值守室')),
    {'S1_機甲戰鬥': dict(old_piano=0, s1_mech=0), 'S2_救援攝影機': dict(old_piano=0, s2_camera=0), 'S3_外骨骼連結': dict(old_piano=0, s3_link=0), 'S4_本體斷訊': dict(old_piano=0, s4_body=0)},
    beats=8, loop=False, tail=3.0, trigger='值守室畫面出現；前一段 8 ms 硬切後同刻起播，依前一機體選 S1–S4', recover='自然結束後接值守室底樂；可隨時跳過', fadein=0)

# ───────────────── 示範用宿主（非交付 BGM）─────────────────
lo, rh, pd = [], [], []
for bar in range(8):
    r = (38, 38, 31, 31, 38, 38, 33, 33)[bar]; B = bar * 4
    lo += [N('bass.spic', B + b, r, .4, .6) for b in (0, 1.5, 2.5)] + [N('bass.sus', B, r, 4.1, .4, attack=.1)]
    rh += [N('bdrum.hit', B, 0, 1, .7), N('bdrum.hit', B + 2.5, 0, 1, .55)] + [N('tumba.hit', B + k * .5, 4 if k % 4 == 2 else 0, .3, .55 if k in (2, 6) else .3, pan=.3) for k in range(8)]
    rh += [N('viola.pizz', B + k * .5, (62, 57, 64, 57, 62, 57, 65 if bar < 6 else 64, 57)[k], .25, .4, pan=-.5) for k in range(8)]
for i, ns in enumerate([(57, 60, 64), (55, 59, 62), (57, 60, 65), (57, 62, 64)]): pd += [N('viola.sus', i * 8, m, 8.3, .4, attack=.6, release=.8, pan=(-.5, 0, .5)[j]) for j, m in enumerate(ns)]
cue('HOST_DEMO', '示範用宿主底樂（不是交付曲）', dict(low=S(lo, -26, wet=.1, lp=3000), rhythm=S(rh, -26, wet=.15, lp=5000), pad=S(pd, -29, 'far', .3, lp=3000)), {'mix': dict(low=0, rhythm=0, pad=0)}, trigger='', recover='')
