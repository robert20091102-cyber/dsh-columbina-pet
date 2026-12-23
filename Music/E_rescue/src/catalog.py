"""產生 catalog.csv / catalog.json / 曲目清單.md（起訖 sample、觸發、回復、快照增益）。"""
import csv, json, os
import engine as e, render as R
from score import CUES

ROOT = e.ROOT; PC = 'C C♯ D E♭ E F F♯ G G♯ A B♭ B'.split(); SAFE = {2, 4, 7, 9}
ROLE = {'lead': '主奏', 'piano_near': '主奏', 'p0_self': '主奏', 'narrow_motif': '主奏', 'ep': '主奏', 'old_piano': '主奏', 'phrase3': '主奏', 'note4': '主奏'}


def pcs(s):
    if s['np']: return '無固定音高'
    p = sorted({q['m'] % 12 for q in s['notes'] if q['i'] not in ('slit', 'tumba', 'bdrum')}, key=lambda x: (x - 2) % 12)
    return ' '.join(PC[x] for x in p) or 'D A'


def rows():
    for cid, c in CUES.items():
        if cid == 'HOST_DEMO': continue
        for bpm in ((None,) if c['secs'] else R.TEMPOS):
            n0, n = R.length(c, bpm or 108); tag = str(bpm or 'free')
            for k, sn in c['mixes'].items():
                al = R.alias(c, k); f = f'wav/{tag}/{cid}/{cid}_{tag}_' + (f'stem_{al}' if al else f'mix_{R.code(k)}') + '.wav'
                yield dict(ID=cid[:3], 段落=cid, 名稱=c['title'], 快照=k, 檔案=f, BPM=bpm or '無拍', 拍號='4/4' if bpm else '—', 小節=c['beats'] // 4 if bpm else '—',
                           調性='無固定音高' if R.code(k).startswith('NP') else 'D 中心（可移調）', 類型='循環' if c['loop'] else '單次', 長度秒=round(n / R.SR, 4), 起始sample=0,
                           循環終點或音樂終點sample=n0, 檔尾sample=n, 進場淡入ms=int(c['meta'].get('fadein', 0) * 1000), 觸發=c['meta']['trigger'], 回復=c['meta']['recover'],
                           分軌增益dB=' '.join(f'{s}:{g:g}' for s, g in sn.items() if g > -60))


if __name__ == '__main__':
    rs = list(rows())
    with open(os.path.join(ROOT, 'catalog.csv'), 'w', newline='', encoding='utf-8-sig') as f: w = csv.DictWriter(f, rs[0].keys()); w.writeheader(); w.writerows(rs)
    J = {}
    for cid, c in CUES.items():
        if cid == 'HOST_DEMO': continue
        J[cid] = dict(id=cid[:3], title=c['title'], loop=c['loop'], meter='4/4' if not c['secs'] else None, beats=None if c['secs'] else c['beats'], key='D', trigger=c['meta']['trigger'], recover=c['meta']['recover'], fade_in_ms=int(c['meta'].get('fadein', 0) * 1000),
                      variants={('free' if not b else str(b)): dict(bpm=b, start_sample=0, end_sample=R.length(c, b or 108)[0], file_samples=R.length(c, b or 108)[1]) for b in ((None,) if c['secs'] else R.TEMPOS)},
                      stems={k: dict(role=ROLE.get(k, '無音高' if s['np'] else '伴奏'), pitch_classes=pcs(s), note=s['note']) for k, s in c['stems'].items()}, snapshots_db={k: {s: g for s, g in sn.items() if g > -60} for k, sn in c['mixes'].items()})
    json.dump(dict(sample_rate=48000, bit_depth=24, master_key='D', items=J), open(os.path.join(ROOT, 'catalog.json'), 'w'), ensure_ascii=False, indent=1)
    o = ['# E 組曲目清單', '', '取樣率 48 kHz、24-bit、立體聲、4/4，起點一律 sample 0。循環檔的終點＝檔尾。單次檔的「音樂終點」後面是自然尾音。', '調性中心 D；完整逐檔列表見 `catalog.csv`，程式可讀版見 `catalog.json`。', '',
         '| 段落 | 名稱 | 類型 | 84 終點 sample（秒） | 108 | 144 | 觸發 | 回復 |', '|---|---|---|---|---|---|---|---|']
    for cid, v in J.items():
        def cell(b):
            if 'free' in v['variants']: q = v['variants']['free']; return f"{q['end_sample']}（{q['end_sample'] / 48000:.2f}）" if b == 84 else '同左'
            q = v['variants'][str(b)]; t = '' if q['file_samples'] == q['end_sample'] else f"，檔尾 {q['file_samples']}"; return f"{q['end_sample']}（{q['end_sample'] / 48000:.3f}）{t}"
        kind = ('循環 %d 小節' if v['loop'] else '單次 %d 小節') % (v['beats'] // 4) if v['beats'] else '單次・無拍'
        o.append(f"| {cid} | {v['title'].replace('|', '／')} | {kind} | {cell(84)} | {cell(108)} | {cell(144)} | {v['trigger']} | {v['recover']} |")
    o += ['', '## 分軌與快照', '', '快照＝同一組分軌的增益表，切換時不必換檔、不必等小節。沒列出的分軌＝靜音。', '']
    for cid, v in J.items():
        o += [f"### {cid}　{v['title']}", '', '| 分軌 | 角色 | 用到的音級 | 說明 |', '|---|---|---|---|'] + [f"| {k} | {s['role']} | {s['pitch_classes']} | {s['note']} |" for k, s in v['stems'].items()] + ['']
        o += [f"- **{k}**：" + '、'.join(f'{s} {g:+g} dB' if g else f'{s} 0' for s, g in sn.items()) for k, sn in v['snapshots_db'].items()] + ['']
    open(os.path.join(ROOT, '曲目清單.md'), 'w').write('\n'.join(o)); print(len(rs), 'rows')
    bad = [(c, s, v['pitch_classes']) for c, q in J.items() for s, v in q['stems'].items() if v['role'] == '伴奏' and not set(v['pitch_classes'].split()) <= {'D', 'E', 'G', 'A'}]
    print('含色彩音的伴奏分軌：', bad)
