#!/usr/bin/env python3
"""打包：python pack.py C01 C02 C03
產生 out/pack/：該批串接試音、曲目清單、試聽與工程包、WAV 母帶包、分軌包（FLAC 24-bit，無損）。"""
import csv
import importlib
import json
import os
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from engine.export import walk, rd24, aac
from engine.score import SR, STEMS, SPARSE
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f'{HERE}/out'
PACK = f'{OUT}/pack'
# 觸發與回復：全部是「等下一個 2 小節接點」；狀態變化不等接點，一拍漸變
RULE = dict(
    A=('踏進 A 地形段並第一次與普通兵接戰；還沒接戰先放疏版', '停戰 → 一拍內退回疏版，位置不重置；再接戰 → 一拍內補回。往前走：下一接點換 B 或 B2，短關換 C'),
    B=('踏進主路 B 地形段（從 A，或從 C 折返）', '停戰退疏版。折返 A 或改走 B2：下一接點換段；B↔B2 低音同一份，換過去接同一小節'),
    B2=('踏進岔路 B2 地形段（從 A，或從 B 改道）', '停戰退疏版。回主路：下一接點換 B 的同一小節'),
    C=('踏進 C 地形段並與精英接戰（從 B、B2，短關從 A）', '停戰退疏版。精英清除且全隊到齊：下一接點換 D；折返則換回 B／B2'),
    D=('精英清除、隊伍在首領門前整隊；停多久就循環多久', '首領觸發：在下一接點換到 Dout 的同一小節，讓它走完。退回地圖：下一接點換 C 疏版'),
    Dout=('確定要進首領房', '單次播放。end_sample 那一點就是同編號 B 組的第一拍；其後 6 秒是 D 的尾音，疊在 B 組底下，不要截斷'))


def folder(tid):
    return next(f'{OUT}/{x}' for x in sorted(os.listdir(OUT)) if x.startswith(tid + '_'))


def meta(tid):
    return json.load(open(f'{folder(tid)}/{tid}.json', encoding='utf-8'))


def stems_of(tid, names):
    M, d = meta(tid), folder(tid)
    return {n: {k: rd24(f'{d}/{f}') for k, f in M['sections'][n]['stems'].items()} for n in names}


def audition(ids, path):
    """每張約一分鐘：A 4 疏 → A 4 → B 4 → B2 4 → C 8 → D 8，三張首尾相接，中間不報名。"""
    plan = [('A', 0, 2, 'sparse'), ('A', 2, 4, 'full'), ('B', 6, 4, 'full'), ('B2', 10, 4, 'full'), ('C', 0, 8, 'full'), ('D', 0, 8, 'full')]
    parts, cue, o = [], [], 0
    for t in ids:
        trk = importlib.import_module(f'maps.{t.lower()}')
        y, ev, mus = walk(trk, stems_of(t, ('A', 'B', 'B2', 'C', 'D', 'Dout')), plan)
        y = y[:mus + int(4.5 * SR)]
        y[-SR:] *= np.linspace(1, 0, SR)[:, None]
        cue.append(f'{int(o / SR // 60)}:{o / SR % 60:04.1f}  {t} {trk.TITLE}（{trk.PLACE}）')
        parts.append(y)
        o += len(y)
    x = np.concatenate(parts)
    assert np.abs(x).max() < 1
    aac(path, x, '192k', f'明早六點 C 組 {ids[0]}–{ids[-1]} 串接試音')
    return cue


def rpp(tid):
    """REAPER 工程：六分軌各一軌（讀分軌包的 FLAC），A B B2 C D Dout 依序排開，區段標記在整小節上。"""
    M = meta(tid)
    L = [f'<REAPER_PROJECT 0.1 "6.0"', f'  TEMPO {M["bpm"]} 4 4', '  SAMPLERATE 48000 1 0']
    pos, off = 0., {}
    for i, (n, s) in enumerate(M['sections'].items()):
        off[n] = pos
        e = pos + s['end_sample'] / SR
        L += [f'  MARKER {i + 1} {pos:.9f} "{n} {s["area"]}" 1', f'  MARKER {i + 1} {e:.9f} "" 1']
        g = 240 / M['bpm']
        pos += (np.ceil(s['file_samples'] / SR / g) + (0 if s['loop'] else 1)) * g
    for k in STEMS:
        L += ['  <TRACK', f'    NAME "{k} {M["stems"][k]}"', '    VOLPAN 1 0 -1 -1 1']
        for n, s in M['sections'].items():
            L += ['    <ITEM', f'      POSITION {off[n]:.9f}', f'      LENGTH {s["file_samples"] / SR:.9f}', '      LOOP 0', f'      NAME "{n}"', '      <SOURCE FLAC', f'        FILE "{s["stems"][k][:-4]}.flac"', '      >', '    >']
        L += ['  >']
    L += ['>']
    open(f'{folder(tid)}/{tid}.rpp', 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def table():
    """重寫整份曲目清單（目前已建好的全部長圖）。"""
    ids = sorted(x[:3] for x in os.listdir(OUT) if x[0] == 'C' and x[1:3].isdigit() and os.path.exists(f'{OUT}/{x}/qa.json'))
    rows = []
    for t in ids:
        M, qa = meta(t), json.load(open(f'{folder(t)}/qa.json', encoding='utf-8'))
        for n, s in M['sections'].items():
            sp = '、'.join(SPARSE)
            rows.append({'ID': f'{t}_{n}', '曲名': M['title'], '地圖': M['place'], '段': s['name'], '地形': s['area'], 'BPM': M['bpm'], '拍號': '4/4', '調性': M['key'], '小節': s['bars'],
                         '長度(秒)': s['seconds'], '起 sample': 0, '迄 sample': s['end_sample'], '檔案總 sample': s['file_samples'], '循環': '是' if s['loop'] else '否（單次＋6 秒尾音）',
                         '接點 sample（每 2 小節）': ' '.join(map(str, s['switch_samples'])), '觸發': RULE[n][0], '回復': RULE[n][1], '疏版分軌': sp, '對白時': '關 lead', '響度 LUFS': s['lufs'], '疏版 LUFS': s['lufs_sparse'],
                         '真峰值 dBTP': qa['sections'][n]['true_peak_db'], '首領洩露': M['leak'] if n == 'C' else '', '母帶': s['wav'], 'SHA-256': s['sha256']})
    with open(f'{HERE}/曲目清單.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader(), w.writerows(rows)
    json.dump(dict(rule=dict(cell_bars=2, switch='下一個接點；新段準點進，舊段在接點前 100 ms 到後 20 ms 淡出', state='不等接點，一拍漸變', sparse=list(SPARSE), talk_mute=['lead'], sections={k: dict(trigger=a, recover=b) for k, (a, b) in RULE.items()}),
                   tracks=[meta(t) for t in ids]), open(f'{HERE}/曲目清單.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return ids


def flac(a):
    src, dst = a
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-map_metadata', '-1', '-c:a', 'flac', '-sample_fmt', 's32', '-bits_per_raw_sample', '24', '-compression_level', '8', dst], check=True)


def main(ids):
    os.makedirs(PACK, exist_ok=True)
    tag = f'{ids[0]}-{ids[-1]}'
    for t in ids:
        rpp(t)
    done = table()
    cue = audition(ids, f'{PACK}/{tag}_串接試音.m4a')
    open(f'{PACK}/{tag}_串接試音.txt', 'w', encoding='utf-8').write('\n'.join(cue) + '\n每張：A 疏版 2 小節 → A 4 → B 4 → B2 4 → C 8 → D 8\n')
    with zipfile.ZipFile(f'{PACK}/{tag}_試聽與工程.zip', 'w', zipfile.ZIP_STORED) as z:
        z.write(f'{PACK}/{tag}_串接試音.m4a', f'{tag}_串接試音.m4a'), z.write(f'{PACK}/{tag}_串接試音.txt', f'{tag}_串接試音.txt')
        for f in ('README.md', '曲目清單.csv', '曲目清單.json', 'requirements.txt', 'build.py', 'qa.py', 'pack.py', 'notes.py', 'spec.py', 'run.sh'):
            z.write(f'{HERE}/{f}', f)
        for p in ('engine', 'maps'):
            for f in sorted(os.listdir(f'{HERE}/{p}')):
                if f.endswith('.py'):
                    z.write(f'{HERE}/{p}/{f}', f'{p}/{f}')
        for t in ids:
            d = folder(t)
            b = 'out/' + os.path.basename(d)
            for f in (f'{t}.json', f'{t}.mid', f'{t}.rpp', 'qa.json', *('listen/' + x for x in sorted(os.listdir(d + '/listen')))):
                z.write(f'{d}/{f}', f'{b}/{f}')
    with zipfile.ZipFile(f'{PACK}/{tag}_WAV母帶.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for t in ids:
            d = folder(t)
            for f in sorted(os.listdir(d + '/wav')):
                z.write(f'{d}/wav/{f}', f'out/{os.path.basename(d)}/wav/{f}')
    for t in ids:                       # 分軌轉 FLAC：無損、同長度；要 WAV 可解回或用 build.py 重建
        d = folder(t)
        os.makedirs(f'{d}/flac', exist_ok=True)
        js = [(f'{d}/stems/{f}', f'{d}/flac/{f[:-4]}.flac') for f in sorted(os.listdir(d + '/stems'))]
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(flac, js))
        with zipfile.ZipFile(f'{PACK}/{t}_分軌FLAC.zip', 'w', zipfile.ZIP_STORED) as z:
            for _, f in js:
                z.write(f, f'out/{os.path.basename(d)}/stems/{os.path.basename(f)}')
    for f in sorted(os.listdir(PACK)):
        print(f'{os.path.getsize(f"{PACK}/{f}") / 1e6:8.1f} MB  {f}')
    print('曲目清單含', done)


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    main([x.upper() for x in sys.argv[1:]])
