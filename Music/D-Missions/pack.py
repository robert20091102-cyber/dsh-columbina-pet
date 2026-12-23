#!/usr/bin/env python3
"""python3 pack.py docs｜1 2 3 4　docs：重產曲目清單與接入規格；數字：打包該批（母帶 WAV＋試聽＋MIDI 一包，分軌 FLAC 一包）。"""
import sys, os, json, glob, csv, subprocess, zipfile; R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R, R + '/engine', R + '/score']
from concurrent.futures import ThreadPoolExecutor
from events import *

def docs():
    ms = [json.load(open(f)) for f in sorted(glob.glob(R + '/meta/D??.json'))]; vs = {m['id']: json.load(open(f"{R}/meta/{m['id']}_verify.json")) for m in ms if os.path.exists(f"{R}/meta/{m['id']}_verify.json")}
    cue = []
    with open(R + '/曲目清單.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow('ID 曲名 狀態 狀態名 拍速(標稱) 拍速(實際) 拍號 調性 小節 長度(秒) 循環起(sample) 循環訖(sample,不含) 每拍(sample) 整體響度LUFS 啟用分軌 觸發 淡變(小節) 回復 母帶檔'.split(' '))
        for m in ms:
            st = {}
            for s, d in m['states'].items():
                n, tr, fd, rs = STATES[m['id']][s]; st[s] = dict(name=n, stems=d['stems'], trigger=tr, fade_bars=fd, restore=rs, master=d.get('master'), lufs=d['lufs'])
                w.writerow([m['id'], m['title'], s, n, m['bpm'], round(m['bpm_exact'], 4), m['meter'], m['key'], m['bars'], m['length_sec'], 0, m['length_samples'], m['beat_samples'], d['lufs'], ' + '.join(d['stems']), tr, fd, rs, d.get('master', '')])
            cue.append(dict(id=m['id'], title=m['title'], bpm=m['bpm'], bpm_exact=m['bpm_exact'], meter=m['meter'], key=m['key'], bars=m['bars'], loop=dict(start=0, end_exclusive=m['length_samples']), beat_samples=m['beat_samples'], bar_samples=m['bar_samples'],
                            start_segment=dict(samples=m['start_samples'], then_loop_at=m['start_samples']), stems={k: f"{m['id']}_{k}" for k in m['stems']}, states=st, dialogue_duck=dict(stems=DUCK[m['id']], gain_db=-12, fade_beats=2),
                            partner=dict(track=next(b for a in DEMO.values() for b in a[:2] if m['id'] in a[:2] and b != m['id']), sample_position='same', shared=['tempo', 'length', 'gain']), handoff=HANDOFF.get(m['id']), memory_theme=MEMORY.get(m['id'], '未使用'), chords_per_2_bars=m['chords'], proposal=True))
    json.dump(dict(sample_rate=48000, rules=dict(quantize='下一小節線；離場可在下一拍', exit='任何狀態皆可直接淡出：1 小節；失利、救人、撤離、回程共用；不以首領死亡為條件', instance='每首只存在一個播放實例；狀態用目標音量表示，重複觸發只改目標值，不新增播放',
              skip='快翻、跳過或長停留不影響音樂位置；事件只認畫面與旗標', overlap='同類事件不疊播'), tracks=cue), open(R + '/cues.json', 'w'), ensure_ascii=False, indent=1)
    o = ['# 曲目清單', '', '全部 4/4、32 小節、48 kHz；循環點以 PCM 為準，起點 0，訖點不含。', '', '| ID | 曲名 | 拍速 | 調性 | 長度 | 循環起–訖 (sample) | 每小節 (sample) | 記憶點 |', '|---|---|---|---|---|---|---|---|']
    o += [f"| {m['id']} | {m['title']} | {m['bpm']} | {m['key']} | {m['length_sec']:.2f} s | 0–{m['length_samples']} | {m['bar_samples']} | {MEMORY.get(m['id'], '未使用')} |" for m in ms]
    for m in ms:
        o += ['', f"## {m['id']} {m['title']}", '', '| 狀態 | 觸發 | 淡變 | 回復 | 分軌 |', '|---|---|---|---|---|'] + [f"| {STATES[m['id']][s][0]} `{s}` | {STATES[m['id']][s][1]} | {STATES[m['id']][s][2]} 小節 | {STATES[m['id']][s][3]} | {'、'.join(d['stems'])} |" for s, d in m['states'].items()]
        o += ['', f"對話框開：{'、'.join(DUCK[m['id']])} 退 12 dB，兩拍內完成；關閉後原路回來。" + (f" 銜接：{HANDOFF[m['id']]}。" if m['id'] in HANDOFF else '')]
    o += ['', '# 45 秒事件試聽', '']
    for k, (a, b, off, ev) in DEMO.items():
        bs = next((m['bar_samples'] for m in ms if m['id'] == a), None)
        if bs: o += [f'**{DEMO_NAME[k]}** `demo_{k}_45s`', ''] + [f'- {t * bs / 48000:4.1f} 秒　{n}' for t, _, _, _, n in ev] + ['- 最後 1.25 小節　離場淡出', '']
    open(R + '/曲目清單.md', 'w').write('\n'.join(o)); return f'docs：{len(ms)} 首，驗證通過 {sum(v["ok"] for v in vs.values())}'

LOC = {1: ['pump'], 2: ['works', 'green'], 3: ['yard'], 4: ['platform', 'tea']}
def pack(n):
    os.makedirs(R + '/out/pkg', exist_ok=True); a = f'{R}/out/pkg/D組_第{n}批_母帶與工程.zip'; b = f'{R}/out/pkg/D組_第{n}批_分軌FLAC.zip'
    with zipfile.ZipFile(a, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for i in BATCH[n]:
            for f in sorted(glob.glob(f'{R}/out/{i}/*.wav')): z.write(f, f'{i}/' + os.path.basename(f))
            for f in glob.glob(f'{R}/preview/{i}_*.m4a'): z.write(f, 'preview/' + os.path.basename(f))
            z.write(f'{R}/midi/{i}.mid', f'midi/{i}.mid'); z.write(f'{R}/meta/{i}_verify.json', f'meta/{i}_verify.json')
        for f in [f'preview/batch{n}_medley.m4a'] + [f'preview/demo_{l}_45s.m4a' for l in LOC[n]] + ['曲目清單.md', '曲目清單.csv', 'cues.json', 'README.md', 'LICENSES.md']: z.write(f'{R}/{f}', f)
    ff = [f for i in BATCH[n] for f in sorted(glob.glob(f'{R}/out/{i}/stems/*.wav'))]
    def fl(f): subprocess.run(['flac', '-s', '-f', '-5', f, '-o', f[:-4] + '.flac'], check=True, stderr=subprocess.DEVNULL); subprocess.run(['flac', '-s', '-t', f[:-4] + '.flac'], check=True); return f[:-4] + '.flac'
    with ThreadPoolExecutor(3) as ex: ff = list(ex.map(fl, ff))
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_STORED) as z:
        for f in ff: z.write(f, os.path.basename(f)[:3] + '/' + os.path.basename(f)); os.remove(f)
        z.writestr('讀我.txt', '分軌為 48 kHz／24-bit FLAC，位元等同 WAV。還原：flac -d *.flac。同一曲所有分軌同起點、同長度、同增益，直接相加即為母帶。\n')
    return f'{n}: {os.path.getsize(a) / 1e6:.0f} MB, {os.path.getsize(b) / 1e6:.0f} MB'
if __name__ == '__main__':
    for x in sys.argv[1:]: print(docs() if x == 'docs' else pack(int(x)), flush=True)
