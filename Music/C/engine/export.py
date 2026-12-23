"""輸出：24-bit WAV 母帶與分軌、AAC 試聽、MIDI、示範串燒、接點資料。串燒只用成品波形，照 manifest 的規則接，等於實際播放器的行為。"""
import hashlib
import json
import os
import struct
import subprocess
import numpy as np
from .score import SR, STEMS, STEM_ZH, SPARSE, SECTIONS, SEC_ZH, CELL, blocks, lufs

TPQ = 480
Q = 8388607.
FADE_PRE, FADE_POST = .10, .02      # 換段：舊段在接點前 100 ms 開始收，接點後 20 ms 收完；新段準點進


def wav24(path, x):
    """x: int32 (N,2)，24-bit 範圍。"""
    b = np.asarray(x, '<i4').reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with open(path, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', 36 + len(b)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 6, 6, 24) + b'data' + struct.pack('<I', len(b)) + b)


def rd24(path):
    b = np.frombuffer(open(path, 'rb').read()[44:], np.uint8).reshape(-1, 3)
    y = np.zeros((len(b), 4), np.uint8)
    y[:, 1:] = b
    return (y.view('<i4')[:, 0] >> 8).reshape(-1, 2)


def aac(path, x, rate='192k', title=None):
    m = ['-metadata', f'title={title}'] if title else []
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-map_metadata', '-1', '-fflags', '+bitexact',
                    '-flags:a', '+bitexact', *m, '-c:a', 'aac', '-b:a', rate, '-movflags', '+faststart', path], input=np.asarray(x, np.float32).tobytes(), check=True)


def _vlq(n):
    b = [n & 127]
    while n > 127:
        n >>= 7
        b.append(n & 127 | 128)
    return bytes(b[::-1])


def midi(trk, secs, path):
    """A→B→B2→C→D 依序排開，含速度、拍號、段落標記；每聲部一軌。"""
    def chunk(ev):
        ev.sort(key=lambda e: (e[0], e[1]))
        d, last = b'', 0
        for t, _, m in ev:
            d += _vlq(t - last) + m
            last = t
        d += b'\0\xff\x2f\0'
        return b'MTrk' + struct.pack('>I', len(d)) + d

    def text(k, s):
        b = s.encode()
        return bytes([255, k]) + _vlq(len(b)) + b
    S = [x for x in SECTIONS if x[2]]
    off, o = {}, 0
    head = [(0, 0, text(3, f'{trk.ID} {trk.TITLE}')), (0, 0, b'\xff\x51\x03' + int(round(6e7 / trk.BPM)).to_bytes(3, 'big')), (0, 0, b'\xff\x58\x04\x04\x02\x18\x08')]
    for name, bars, _ in S:
        off[name] = o
        head.append((o * TPQ, 1, text(6, f'{name}_loopStart')))
        o += bars * 4
        head.append((o * TPQ, 0, text(6, f'{name}_loopEnd')))
    tr, k = [chunk(head)], 0
    free = [c for c in range(16) if c != 9]
    for ch, c in trk.CH.items():
        if c.gm is None and c.drum is None:
            continue
        cc = 9 if c.drum else free[k % 15]
        k += 0 if c.drum else 1
        ev = [(0, 0, text(3, f'{STEM_ZH[c.stem]} {ch}'))]
        if not c.drum:
            ev.append((0, 1, bytes([192 | cc, c.gm])))
        ev.append((0, 1, bytes([176 | cc, 10, int(np.clip(64 + c.pan * 63, 0, 127))])))
        for name, bars, _ in S:
            for e, b, d, m, v in secs[name][0].midi:
                if e != ch:
                    continue
                b = b % (bars * 4)
                key = c.drum or int(np.clip(round(m), 0, 127))
                a = int(round((off[name] + b) * TPQ))
                z = min(int(round((off[name] + b + d) * TPQ)), (off[name] + bars * 4) * TPQ)
                ev += [(a, 3, bytes([144 | cc, key, int(np.clip(v * 105, 1, 127))])), (max(z, a + 10), 2, bytes([128 | cc, key, 0]))]
        tr.append(chunk(ev))
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 1, len(tr), TPQ) + b''.join(tr))


def barpos(trk, b):
    return int(round(b * 4 * 60 / trk.BPM * SR))


def walk(trk, stems, plan):
    """照接點規則播放成品分軌。plan=[(段, 起始小節, 小節數, 狀態)]；狀態 full / sparse / talk。回傳 float 波形與事件。"""
    mute = dict(full=(), sparse=[k for k in STEMS if k not in SPARSE], talk=['lead'])
    tot = barpos(trk, sum(p[2] for p in plan)) + int(6 * SR) + 8
    y = np.zeros((tot, 2))
    o, ev, cum = 0, [], 0
    ramp = int(60 / trk.BPM * SR)                   # 同段內開關分軌：一拍
    level = None
    for i, (sec, b0, nb, state) in enumerate(plan):
        last = i == len(plan) - 1
        src = 'Dout' if sec == 'D' and last else sec
        N = barpos(trk, dict((s[0], s[1]) for s in SECTIONS)[sec])
        a, L = barpos(trk, b0), barpos(trk, cum + nb) - o
        cont = i > 0 and plan[i - 1][0] == sec and (plan[i - 1][1] + plan[i - 1][2]) % 16 == b0 % 16
        cont_next = not last and plan[i + 1][0] == sec and (b0 + nb) % 16 == plan[i + 1][1] % 16
        post = int(6 * SR) if last else 0 if cont_next else int(FADE_POST * SR)
        idx = a + np.arange(L + post)
        idx = idx if src == 'Dout' else idx % N
        w = np.ones(L + post)
        if not cont:
            m = int((.4 if i == 0 else .003) * SR)
            w[:m] *= np.sin(np.linspace(0, np.pi / 2, m)) ** 2
        if not last and not cont_next:
            m = int(FADE_PRE * SR) + post
            w[-m:] *= np.cos(np.linspace(0, np.pi / 2, m))
        new = {}
        for k in STEMS:
            tgt = 0. if k in mute[state] else 1.
            was = level[k] if cont and level else tgt
            g = np.full(L + post, tgt)
            g[:ramp] = np.linspace(was, tgt, ramp)
            new[k] = tgt
            if max(was, tgt) > 0:
                src_x = stems[src][k]
                q = np.minimum(idx, len(src_x) - 1)
                y[o:o + L + post] += src_x[q] / Q * (g * w)[:, None]
        level = new
        ev.append(dict(t=round(o / SR, 2), sec=sec, bar=b0 + 1, bars=nb, state=state))
        o += L
        cum += nb
    return y, ev, o


# 示範：路徑一走主路並在精英段停戰一次；路徑二走岔路並折返。short 為 A→C→D 短關
PATHS = (('路徑一 A→B→C→D', [('A', 0, 8, 'full'), ('B', 0, 12, 'full'), ('C', 0, 6, 'full'), ('C', 6, 4, 'sparse'), ('C', 10, 6, 'full'), ('D', 0, 8, 'full')]),
         ('路徑二 A→B2→C→D', [('A', 8, 4, 'sparse'), ('A', 12, 4, 'full'), ('B2', 0, 16, 'full'), ('C', 0, 8, 'full'), ('D', 0, 8, 'full')]))


def export(trk, out, info, root):
    d = os.path.join(root, trk.DIR)
    for s in ('wav', 'stems', 'listen'):
        os.makedirs(os.path.join(d, s), exist_ok=True)
    meta = dict(id=trk.ID, title=trk.TITLE, place=trk.PLACE, landmark=trk.LANDMARK, bpm=trk.BPM, meter='4/4', key=trk.KEY, sample_rate=SR, bit_depth=24,
                stems=STEM_ZH, sparse=list(SPARSE), cell_bars=CELL, leak=trk.LEAK, theme=trk.THEME, notes=trk.NOTES, areas=trk.AREAS, sections={})
    stems = {}
    for name, bars, loop in SECTIONS:
        s, st = out[name]
        stems[name] = st
        mix = sum(st.values())
        assert np.abs(mix).max() < Q
        fn = f'{trk.ID}_{name}'
        wav24(f'{d}/wav/{fn}.wav', mix)
        files = {}
        for k in STEMS:
            if name == 'B2' and k == 'low':
                assert np.array_equal(st[k], stems['B'][k]), 'B 與 B2 的低音應為同一份波形'
                files[k] = files_B['low']
                continue
            files[k] = f'{trk.ID}_BB2_low.wav' if name == 'B' and k == 'low' else f'{fn}_{k}.wav'
            wav24(f'{d}/stems/{files[k]}', st[k])
        if name == 'B':
            files_B = files
        x = mix / Q
        if loop:
            aac(f'{d}/listen/{fn}.m4a', x, '160k', f'{trk.ID} {name} {SEC_ZH[name]}')
        sp = sum(st[k] for k in SPARSE) / Q
        meta['sections'][name] = dict(
            name=SEC_ZH[name], area=trk.AREAS.get(name.replace('Dout', 'D'), ''), bars=bars, loop=loop, seconds=round(s.mus / SR, 3),
            start_sample=0, end_sample=s.mus, file_samples=s.N, loop_start=0 if loop else None, loop_end=s.N if loop else None,
            switch_samples=[barpos(trk, b) for b in range(0, bars + 1, CELL)], boss_downbeat_sample=None if loop else s.mus,
            lufs=round(lufs(blocks(x)), 1), lufs_sparse=round(lufs(blocks(sp)), 1), sample_peak_db=round(float(20 * np.log10(np.abs(x).max())), 2),
            **{k: round(v, 2) for k, v in info[name].items()}, wav=f'wav/{fn}.wav', stems={k: f'stems/{v}' for k, v in files.items()},
            sha256=hashlib.sha256(open(f'{d}/wav/{fn}.wav', 'rb').read()).hexdigest())
    demo, tl, o = [], [], 0
    for nm, plan in PATHS:
        y, ev, mus = walk(trk, stems, plan)
        tl.append(dict(path=nm, start=round(o / SR, 2), boss_downbeat=round((o + mus) / SR, 2), events=[{**e, 't': round(e['t'] + o / SR, 2)} for e in ev]))
        demo.append(y)
        o += len(y)
    demo = np.concatenate(demo)
    aac(f'{d}/listen/{trk.ID}_串燒_兩種路徑.m4a', demo, '192k', f'{trk.ID} {trk.TITLE} 兩種路徑')
    np.save(f'{d}/demo.npy', demo.astype(np.float32))
    meta['demo'] = tl
    midi(trk, out, f'{d}/{trk.ID}.mid')
    json.dump(meta, open(f'{d}/{trk.ID}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return meta
