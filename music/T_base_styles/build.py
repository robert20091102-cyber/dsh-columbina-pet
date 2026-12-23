#!/usr/bin/env python3
"""用法：python3 build.py T01 [all|aud|game|parts]　輸出到 out/<曲號>/"""
import sys, os, json, importlib, subprocess, shutil, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np, soundfile as sf
from engine.core import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('T_OUT', HERE + '/out')
AUD_LUFS = -16.0; LAY = ['L1', 'L2', 'L3', 'L4', 'L5']
STAGE = ['地下實驗室', '地下據點', '生存聚落', '軍事基地', '區域勢力']
T_ID = lambda m: m.TRK['id']
def mod(t): return importlib.import_module('tracks.' + t.lower())
def form(m, kind):
    T = m.TRK; bb = T['bpb']
    if kind in ('loop', 'night', 'blackout'): F = Form(T, T['bars'] * bb, True, kind)
    elif kind == 'aud': F = Form(T, T['aud_bars'] * bb, False, 'stage4_audition', tail=1.45)
    else: F = Form(T, {'exit': 8, 'pickup': m.PICKUP if hasattr(m, 'PICKUP') else 2 * bb if bb == 3 or T['id'] in ('T01', 'T03') else bb, 'event': 8}[kind], False, kind, tail=.05 if kind == 'pickup' else 3.0)
    getattr(m, kind if kind != 'exit' else 'exit_')(F)
    if kind != 'aud' and 'loop_pk' in T:
        for p in F.parts.values(): p.pk = min(p.pk, T['loop_pk'])
    return F
def enc(x, path, br=None, q=None, title='', tr='', loop=None):
    x = np.clip(x, -1, 1); c = ['-c:a', 'libmp3lame', '-b:a', br] if path.endswith('mp3') else ['-c:a', 'libvorbis', '-q:a', str(q)]
    md = ['-metadata', f'title={title}', '-metadata', f'track={tr}', '-metadata', 'album=明早六點 基地配樂分支 T']
    if loop: md += ['-metadata', 'LOOPSTART=0', '-metadata', f'LOOPLENGTH={loop}']
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *c, *md, path], input=x.astype('<f4').tobytes(), check=True)
def layer_gain(m, layer, name, stage):
    """第 stage 階時某聲部的音量（dB）；None＝不出現。低階聲部在高階時略退後，把位置讓出來。"""
    own = {'AMB': m.TRK.get('amb_from', 2), 'EVT': 9}.get(layer) or int(layer[1])
    if own > stage: return None
    return round(-.8 * (stage - own), 2) if layer != 'AMB' else 0.0
def ride(x, thr=-15.2, ratio=.6):
    h = SR // 2; w = 3 * SR; c = np.arange(0, len(x), h); v = np.array([lufs(x[max(0, i - w // 2):i + w // 2]) for i in c])
    g = np.convolve(np.pad(-ratio * np.maximum(0, v - thr), 2, 'edge'), np.ones(5) / 5, 'valid'); return x * db(np.interp(np.arange(len(x)), c, g))[:, None]
def phone(x): return lufs(filt(x, 'highpass', 250, 2))               # 手機喇叭大約聽得到的部分
def audition(m, d):
    F = form(m, 'aud'); st = F.render(); x = sum(st.values()); n = int(1.3 * SR); x[-n:] *= (np.cos(np.linspace(0, np.pi, n)) * .5 + .5)[:, None]
    x = x * db(AUD_LUFS - lufs(x)); x = ride(x)                      # 八首共用同一條慢速推桿：高潮不會因為較響而占便宜
    for _ in range(4):
        x = limiter(x * db(AUD_LUFS - lufs(x)), -1.6)
        if abs(lufs(x) - AUD_LUFS) < .05: break
    T = m.TRK; p = f"{d}/{T['id']}_{T['title']}_第四階軍事基地_試聽.mp3"; enc(x, p, '192k', title=f"{T['id']} {T['title']}｜{T['style']}｜第四階試聽", tr=T['id'][1:]); F.midi(f"{d}/midi/{T['id']}_stage4_audition.mid")
    np.save(f'{d}/.aud.npy', x.astype('f4')); np.savez(f'{d}/.audst.npz', **{k: v.astype('f4') for k, v in st.items()})
    json.dump(dict(cues=[dict(sec=round(b * F.spb, 2), beat=b, text=t) for b, t in sorted(F.cues)], seconds=round(len(x) / SR, 2), lufs=round(lufs(x), 2), true_peak=round(true_peak(x), 2), short_term_max=round(st_max(x), 2), phone_lufs=round(phone(x), 2)), open(f'{d}/audition.json', 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    t0 = time.time(); m = mod(sys.argv[1]); what = sys.argv[2] if len(sys.argv) > 2 else 'all'; d = f"{OUT}/{m.TRK['id']}"; os.makedirs(d + '/midi', exist_ok=True)
    if what in ('aud', 'all'): audition(m, d)
    if what == 'parts':                                                 # 每個聲部各一個 32-bit WAV，給 DAW 重混
        os.makedirs(d + '/parts', exist_ok=True); F = form(m, 'loop')
        for k, v in F.render().items(): sf.write(f"{d}/parts/{T_ID(m)}_{F.parts[k].layer}_{k}.wav", v.astype('f4'), SR, subtype='FLOAT')
    if what in ('game', 'all'): import game; game.build(m, d)
    print(m.TRK['id'], what, 'done', round(time.time() - t0, 1), 's')
