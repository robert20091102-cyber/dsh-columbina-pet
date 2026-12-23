"""手機試聽：獨奏（各快照依序）、有底樂示範、三項一批的串接試音、連播三次接縫檢查。AAC 只供試聽，循環點以 WAV 為準。"""
import os, subprocess, sys
from multiprocessing.pool import ThreadPool
import numpy as np, soundfile as sf
import engine as e, render as R
from score import CUES
from demo import rd, norm, OUT

SR = R.SR; PV = os.path.join(e.ROOT, 'preview')
GROUP = {g: [c for c in CUES if c.startswith(g)] for g in sorted({c[:3] for c in CUES if c[0] == 'E'})}
BATCH = {1: ('E01', 'E02', 'E03'), 2: ('E04', 'E05', 'E06'), 3: ('E07', 'E08', 'E09'), 4: ('E10', 'E11', 'E12')}


def enc(x, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', '144k', '-movflags', '+faststart', path], input=x.astype('<f4').tobytes(), check=True)


def solo(a):
    g, bpm = a; o = []; gap = np.zeros((int(.7 * SR), 2)); order = sorted(GROUP[g], key=lambda c: 0 if c.endswith('_IN') or c == 'E09_CUT' else 1 if c == 'E09_EP' else 2)
    for cid in order:
        for k in CUES[cid]['mixes']:
            al = R.alias(CUES[cid], k); x = rd(cid, bpm, 'stem' if al else 'mix', al or R.code(k))
            if CUES[cid]['loop']: x = x.copy(); x[:480] *= e.fade(480)[:, None]; x[-2400:] *= e.fade(2400, False)[:, None]
            o += [x, gap]
    enc(norm(np.concatenate(o), -19), os.path.join(PV, 'solo', f'{g}_solo_{bpm}.m4a'))


def demo(a): x, _ = sf.read(os.path.join(OUT, 'demo', f'{a[0]}_demo_with_host_{a[1]}.wav')); enc(x, os.path.join(PV, 'demo', f'{a[0]}_demo_{a[1]}.m4a'))


def reel(b):
    o = []
    for g, bpm in zip(BATCH[b], (84, 108, 144)): o += [sf.read(os.path.join(OUT, 'demo', f'{g}_demo_with_host_{bpm}.wav'))[0], np.zeros((SR // 2, 2))]
    enc(np.concatenate(o), os.path.join(PV, f'批次{b}_{BATCH[b][0]}-{BATCH[b][2]}_串接試音.m4a'))


def seam(cid):
    k = next(iter(CUES[cid]['mixes'])); x = rd(cid, 108, 'mix', R.code(k)); enc(norm(np.concatenate([x, x, x]), -19), os.path.join(PV, 'loop3x', f'{cid}_108_連播三次.m4a'))


if __name__ == '__main__':
    J = [(solo, (g, b)) for g in GROUP for b in R.TEMPOS] + [(demo, (g, b)) for g in GROUP for b in R.TEMPOS] + [(reel, b) for b in BATCH] + [(seam, c) for c in CUES if CUES[c]['loop'] and c[0] == 'E']
    with ThreadPool(4) as P: P.map(lambda j: j[0](j[1]), J, chunksize=1)
    print(len(J), 'previews')
