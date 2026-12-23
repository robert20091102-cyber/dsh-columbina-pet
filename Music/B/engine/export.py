"""輸出：混音、分軌、試聽、MIDI、循環資料、REAPER 工程。"""
import json
import os
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from .score import SR, STEMS, STEM_ZH, SECTIONS, SEC_ZH, blocks, lufs

TPQ = 480


def enc(path, x, *args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-map_metadata', '-1',
                    '-fflags', '+bitexact', '-flags:a', '+bitexact', *args, path], input=np.asarray(x, np.float32).tobytes(), check=True)


def vlq(n):
    b = [n & 127]
    while n > 127:
        n >>= 7
        b.append(n & 127 | 128)
    return bytes(b[::-1])


def midi(trk, secs, path):
    """整曲 MIDI：五段依序排開，含速度、拍號、段落與循環標記；每聲部一軌。滑音以標記文字說明。"""
    def chunk(ev):
        ev.sort(key=lambda e: (e[0], e[1]))
        d, last = b'', 0
        for t, _, m in ev:
            d += vlq(t - last) + m
            last = t
        d += b'\0\xff\x2f\0'
        return b'MTrk' + struct.pack('>I', len(d)) + d

    def text(k, s):
        b = s.encode()
        return bytes([255, k]) + vlq(len(b)) + b
    off, o = {}, 0
    head = [(0, 0, text(3, f'{trk.ID} {trk.TITLE}')), (0, 0, b'\xff\x51\x03' + int(round(6e7 / trk.BPM)).to_bytes(3, 'big')), (0, 0, b'\xff\x58\x04\x04\x02\x18\x08')]
    for name, bars, loop in SECTIONS:
        off[name] = o
        head.append((o * TPQ, 1, text(6, f'{name}{"_loopStart" if loop else ""}')))
        o += bars * 4
        if loop:
            head.append((o * TPQ, 0, text(6, f'{name}_loopEnd')))
        for b, tx in secs[name][0].marks:
            head.append(((off[name] + b * 4) * TPQ, 2, text(1, tx)))
    tr = [chunk(head)]
    free = [c for c in range(16) if c != 9]
    k = 0
    for ch, c in trk.CH.items():
        if c.gm is None and c.drum is None:
            continue
        if c.drum:
            cc = 9
        else:
            cc = free[k % 15]
            k += 1
        ev = [(0, 0, text(3, f'{STEM_ZH[c.stem]} {ch}'))]
        if not c.drum:
            ev.append((0, 1, bytes([192 | cc, c.gm])))
        ev.append((0, 1, bytes([176 | cc, 10, int(np.clip(64 + c.pan * 63, 0, 127))])))
        for name, bars, loop in SECTIONS:
            for e, b, d, m, v in secs[name][0].midi:
                if e != ch:
                    continue
                key = c.drum or int(np.clip(round(m), 0, 127))
                a = int(round((off[name] + max(b, 0)) * TPQ))
                z = min(int(round((off[name] + max(b, 0) + d) * TPQ)), (off[name] + bars * 4) * TPQ)
                ev.append((a, 3, bytes([144 | cc, key, int(np.clip(v * 105, 1, 127))])))
                ev.append((max(z, a + 10), 2, bytes([128 | cc, key, 0])))
        tr.append(chunk(ev))
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 1, len(tr), TPQ) + b''.join(tr))


def rpp(trk, meta, path):
    """REAPER 工程：四分軌依段落排在時間軸，循環段落為 region。"""
    L = ['<REAPER_PROJECT 0.1 "6.0" 0', f'  TEMPO {trk.BPM} 4 4', f'  SAMPLERATE {SR} 1 0']
    pos, P = 0., {}
    for i, (name, bars, loop) in enumerate(SECTIONS):
        P[name] = pos
        L.append(f'  MARKER {i + 1} {pos:.9f} "{SEC_ZH[name]}" 1')
        pos += meta['sections'][name]['music_samples'] / SR
        L.append(f'  MARKER {i + 1} {pos:.9f} "" 1')
    for st in STEMS:
        L += ['  <TRACK', f'    NAME "{STEM_ZH[st]} {st}"']
        for name, bars, loop in SECTIONS:
            m = meta['sections'][name]
            L += ['    <ITEM', f'      POSITION {P[name]:.9f}', f'      LENGTH {m["file_samples"] / SR:.9f}', '      LOOP 0', f'      NAME "{SEC_ZH[name]}"',
                  '      <SOURCE VORBIS', f'        FILE "stems/{m["stems"][st]}"', '      >', '    >']
        L.append('  >')
    L.append('>')
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def export(trk, out, info, root, flac=False):
    d = os.path.join(root, trk.DIR)
    for s in ('', 'mix', 'stems'):
        os.makedirs(os.path.join(d, s), exist_ok=True)
    meta = dict(id=trk.ID, title=trk.TITLE, place=trk.PLACE, bpm=trk.BPM, meter='4/4', key=trk.KEY, sample_rate=SR, colours=trk.COLOURS,
                stems={k: STEM_ZH[k] for k in STEMS}, note='mix = 四分軌直接相加；loop 檔整檔循環 (0 → file_samples)；非循環段在 music_samples 接下一段，其後為可疊放的尾音。',
                sections={})
    prev, jobs, tp = [], [], ThreadPoolExecutor(2)
    for name, bars, loop in SECTIONS:
        s, st = out[name]
        mix = sum(st.values())
        fn = f'{trk.ID}_{name}' + ('_loop' if loop else '')
        ext, a = ('flac', ['-c:a', 'flac', '-sample_fmt', 's32', '-bits_per_raw_sample', '24']) if flac else ('ogg', ['-c:a', 'libvorbis', '-q:a', '5'])
        jobs.append(tp.submit(enc, f'{d}/mix/{fn}.{ext}', mix, *a))
        for k in STEMS:
            jobs.append(tp.submit(enc, f'{d}/stems/{fn}_{k}.{ext}', st[k], *(a if flac else ['-c:a', 'libvorbis', '-q:a', '4'])))
        meta['sections'][name] = dict(name=SEC_ZH[name], bars=bars, loop=loop, music_samples=s.mus, file_samples=s.N, seconds=round(s.mus / SR, 3),
                                      loop_start=0 if loop else None, loop_end=s.N if loop else None, lufs=round(lufs(blocks(mix)), 1),
                                      sample_peak_db=round(float(20 * np.log10(np.abs(mix).max())), 2), **{k: round(v, 2) for k, v in info[name].items()},
                                      mix=f'{fn}.{ext}', stems={k: f'{fn}_{k}.{ext}' for k in STEMS})
        prev.append((s, mix))
    # 試聽：引入 → 一階一輪 → 轉階 → 二階一輪 → 脫戰，尾音照遊戲內方式疊放
    tot = sum(s.mus for s, _ in prev) + int(7 * SR)
    pv = np.zeros((tot, 2), np.float32)
    o = 0
    for s, m in prev:
        x = m
        pv[o:o + len(x)] += x[:tot - o]
        o += s.mus
    pv = np.clip(pv, -.985, .985)
    enc(f'{d}/{trk.ID}_試聽.mp3', pv, '-c:a', 'libmp3lame', '-b:a', '192k')
    for j in jobs:
        j.result()
    json.dump(meta, open(f'{d}/{trk.ID}_loop.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    midi(trk, out, f'{d}/{trk.ID}.mid')
    if not flac:
        rpp(trk, meta, f'{d}/{trk.ID}.rpp')
    return meta
