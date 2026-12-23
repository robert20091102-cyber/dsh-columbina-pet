#!/usr/bin/env python3
"""批次交付。 python pack.py 1 L01 L02 L03a … → 試聽/第1批_串接.m4a、masters/zip/<ID>_WAV.zip；重寫 完成表.md。只重寫表：python pack.py"""
import glob
import json
import os
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import SR, m4a      # noqa: E402
from engine.qa import rd       # noqa: E402
CUE = {
    'L01': ('進入演武場選單畫面', '開戰倒數畫面出現時，在下一個小節線 1 秒淡出；從試招或戰報回來，接續原播放位置', 'strings −6 dB'),
    'L02': ('進入試招畫面', '拖時間軸、倒放、逐格、換角色、換鏡頭都不動音樂。使用者選「安靜」時切 `quiet_nodrum`，或直接關 drums 分軌並把另外兩軌降 4 dB，1 秒走完；離開時 1.5 秒淡出', '不需要'),
    'L03a': ('墨竹對霜蟬，開打畫面', '分出結果的畫面在下一個小節線 0.6 秒淡出，接 L06', 'left、right −5 dB'),
    'L03b': ('軍官對 Raven，開打畫面', '同 L03a', 'left、right −5 dB'),
    'L03c': ('Nyx 對斗篷女，開打畫面', '同 L03a', 'left、right −5 dB'),
    'L04': ('小隊對三人組，開打畫面。護衛成功確認 → 下一拍起 0.3 秒收掉 sharp。敵方接手確認 → 下一個小節線用 40 ms 帶進 low', 'sharp 在 8 小節後的小節線回來；low 在接手狀態結束後的小節線收掉。兩個狀態各自獨立、可並存，重複觸發只延長、不疊播', 'five、three −5 dB'),
    'L05': ('按下「重開」', '見下方規則；`retry.py` 是參考實作', '旋律分軌 −5 dB'),
    'L06': ('結果畫面出現，播 `win` 或 `lose` 一次', '16 小節播完、或玩家提早打開戰報，都用 1 秒交叉到 `review` 循環。之後翻頁、捲動、重開戰報都不重播 `win`／`lose`；離開戰報 1 秒淡出', 'clarinet −4 dB'),
}
SRC = '''L03 引用的首領音型取自 B 組分支 `claude/hopeful-clarke-67qok5`，**已與 B 對齊**（照抄音高輪廓與節奏，再移到共同主音 D）：

| 角色 | 取自 | 引用的音型 | 移調 |
|---|---|---|---|
| 墨竹 | B05 `A1` 第一句、`REPLY` | E–G–A–B（簫）、G–A–E 答句；古琴 E–B–A | 簫 +10 半音、琴 −2 |
| 霜蟬 | B07 `LONG` 開頭、`JUMP` | 四拍長音 E–D、G–E；弱拍三跳 | +5 |
| 軍官 | B09 `A[0]`、`A[2]`、`A[4]`、`horn` | C–D–E♭–G；兩音軍號 G–C | +2（開頭一小節再高八度） |
| Raven | B08 `L1` 第三句 (D–B 六度)、`WIRE` | D–B；每五個十六分重新起句 | 原調 |
| Nyx | B01 `a`、`a2` | D–A–F–E | 原調 |
| 斗篷女 | B02 `T[0]` 前後半句 | G♯–A–F♯–E、E–D♯–F♯–G♯，從弱拍進 | +1 |

拍值略縮以放進兩小節；B 組若再改主題，要重新核對。'''


def meta(i):
    return json.load(open(f'{HERE}/data/{i}.json', encoding='utf-8'))


def zipit(i):
    os.makedirs(f'{HERE}/masters/zip', exist_ok=True)
    d, p = meta(i)['folder'], f'{HERE}/masters/zip/{i}_WAV.zip'
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for r, _, fs in os.walk(f'{HERE}/masters/{d}'):
            for f in sorted(fs):
                z.write(f'{r}/{f}', os.path.relpath(f'{r}/{f}', f'{HERE}/masters'))
        z.write(f'{HERE}/data/{i}.json', f'{d}/{i}.json')
        z.write(f'{HERE}/完成表.md', f'{d}/完成表.md')
        if i == 'L05':
            z.write(f'{HERE}/retry.py', f'{d}/retry.py')
    return p, os.path.getsize(p) / 1e6


def chain(no, ids):
    """串接試音：循環曲取最後 8 小節接回開頭 8 小節 (中點就是循環點)；L06 取勝版全長"""
    out, k = [], SR // 2
    for i in ids:
        m = meta(i)
        d = f'{HERE}/masters/{m["folder"]}/'
        n = int(8 * 240 / m['bpm'] * SR)
        if i == 'L06':
            x = rd(d + 'L06_win.wav')
        else:
            x = rd(d + (m['sections']['loop'].get('mix') or 'L05_with_a.wav'))
            x = np.concatenate([x[-n:], x[:n]])
        x[:240] *= np.linspace(0, 1, 240)[:, None]
        x[-k:] *= np.linspace(1, 0, k)[:, None]
        out += [x, np.zeros((k, 2))]
    m4a(f'{HERE}/試聽/第{no}批_串接_{"-".join(ids)}.m4a', np.concatenate(out))


def table():
    ms = [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(HERE + '/data/L*.json'))]
    L = ['# L 組完成表：演武場、試招與模擬戰', '', '**未經人耳試聽。** 以下都是讀回 WAV 後的量測結果。48 kHz／24-bit WAV、分軌與 MIDI 另以壓縮包交付，不在版控內；可用 `python build.py <ID>` 重建。', '',
         '| ID | 曲名 | 檔案 | 拍速・拍號 | 調性 | 小節 | 長度 | 起訖 sample | 響度 | 峰值 | 單聲道損失 | 接縫比 | 分軌相加殘差 |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for m in ms:
        for n, e in m['sections'].items():
            for f, w in m['qa']['段落'][n]['檔案'].items():
                L.append(f"| {m['id']} | {m['title']} | `{f}` | {m['bpm']}・4/4 | {m['key']} | {e['bars']}{'（循環）' if e['loop'] else ''} | {e['music_samples'] / SR:.3f} 秒 | 0 → {e['music_samples']}{'' if e['loop'] else '，尾音到 ' + str(e['file_samples'])} | {w['LUFS']} | {w['峰值']} | {w['單聲道損失']} | {w.get('接縫比', '—')} | {w['分軌相加殘差']} |")
    L += ['', '- 響度單位 LUFS，峰值 dBFS，單聲道損失與殘差為 dB。循環終點不含端點；WAV 內另有 `smpl` 標記（終點含端點，等於長度減 1）。',
          '- 循環檔整檔首尾相接，不用交叉淡化，殘響已繞回開頭。接縫比＝連播三次時，接點的波形變化 ÷ 其他小節線的最大變化，小於 1 表示不比曲中任何一拍突兀。',
          '- L04 拍速 106，每拍不是整數 sample，總長捨入誤差不到 1 sample；循環長度含大質數，頻域處理用補零到快速長度再環狀摺回。', '',
          '## 觸發與回復', '', '| ID | 觸發 | 回復 | 有文字框時 |', '|---|---|---|---|']
    for m in ms:
        L.append(f"| {m['id']} | " + ' | '.join(CUE[m['id']]) + ' |')
    L += ['', '全組共用：', '', '- **音樂永遠照實際時間播。** 0.25、0.5、1、1.5、2 倍速和切換鏡頭都不可改音樂的播放速率或音高；音樂不要掛在遊戲時間縮放底下。量化到小節線時，用音樂自己的播放位置算，不用遊戲時間。',
          '- 同一首的分軌要同一個 sample 起播、增益 1.0；靜音任何一軌都不影響其他軌。', '- 文字框開啟時照上表在 0.25 秒內降低主奏，關閉後 0.5 秒回來。', '- 暫停可保留播放位置。離開演武場時全部 250 ms 淡出並清掉播放位置。', '- 同一時間只播一首戰鬥曲；L03 不可和 B 組的完整首領曲同時播放。', '',
          '### L05 重試規則', '', '1. 拍點與低音分軌一直循環，按重開不重設播放位置。', '2. 按下時，目前的旋律分軌 90 ms 淡出，下一個八分音符播它的收尾短句 `tail_a` 或 `tail_b`（一次）。',
          '3. 新的戰鬥在下一個小節線切入：另一個旋律分軌用 6 ms 斜坡打開，同時播 `enter`。離小節線不到一拍時，改等再下一個小節線。', '4. 等待期間再按，不重播短句，只重算切入點。所以連按任意次，最多一個短句、一次切入。',
          '5. 同一套規則也能用在 L03、L04：鼓與低音當伴奏，角色分軌當旋律。L03 調性相容，可直接用 L05 的 `tail` 與 `enter`；L04 拍速和調性不同，只套淡出與小節切入，不播短句。', '',
          '## 各首檢查', '']
    for m in ms:
        q = m['qa']
        L += [f"### {m['id']} {m['title']}", '', '- 分軌：' + '、'.join(f'`{k}` {v}' for k, v in m['stems'].items()) + (f"（預設關：{'、'.join(m['default_off'])}）" if m['default_off'] else '')]
        for a in m['alternates']:
            L.append(f"- `{a['file']}`：{a['name']}（" + '、'.join(f'{k} {v:+g} dB' if v else k for k, v in a['gains_db'].items()) + '）')
        for k, v in q['專項'].items():
            if v != [] and k != '相撞清單':
                L.append(f'- {k}：{"、".join(map(str, v)) if isinstance(v, list) else {True: "是", False: "否"}.get(v, v) if isinstance(v, bool) else v}')
        t = [x for e in q['段落'].values() for x in e['音準_音分'].values()]
        if t:
            L.append(f"- 音準：各聲部中位誤差最大 {max(abs(x[0]) for x in t)} 音分（逐聲部見 `data/{m['id']}.json`）。離調音 {sum(len(e['離調音']) for e in q['段落'].values())} 個。")
        L += ['- 試聽：' + '、'.join(f'`試聽/{os.path.basename(f)}`' for f in sorted(glob.glob(f"{HERE}/試聽/{m['id']}_*"))), '']
    L += ['## 共用動機', '', '「D4 A4 B4 F♯4」的完整句沒有在本組出現，保留給真正的團聚。L01、L04 的五音句和 L05 旋律甲只用前三個音的輪廓（根–五–六），接到別的音去；L06 第 9 小節的單簧管也用了這個開頭，收在別的音上；L02、L03 沒有引用。', '',
          '## 來源與授權', '', '全部由本目錄程式合成，沒有取樣、沒有外部素材、沒有付費服務，可用於遊戲。`engine/synth.py`、`engine/bscore.py` 原樣取自同一委託 B 組的合成引擎。', '', SRC, '',
          '## 未驗項', '', '- 未經人耳試聽：旋律好不好聽、音色像不像、久聽會不會煩、引用的音型能不能被認出來，都還沒有人確認。', '- 沒有在遊戲引擎、實體手機喇叭上測過；倍速不變調、狀態切換與重試規則只有離線模擬。',
          '- L02 刻意不強調拍點，單聲道小喇叭上的拍感很弱（一拍自相關 0.09）；如果試招畫面需要明顯節拍，要再加重輕鼓。', '- 弓弦、簫、單簧管、鋼琴是合成音色，不是真人錄音。', '- MIDI 不含滑音與力度曲線，沒有在編曲軟體裡打開過。', '- 手機試聽為 AAC，有編碼延遲，循環點以 WAV 的 sample 為準。', '']
    open(f'{HERE}/完成表.md', 'w', encoding='utf-8').write('\n'.join(L))


if __name__ == '__main__':
    a = sys.argv[1:]
    table()
    if a:
        with ThreadPoolExecutor(4) as ex:
            f = ex.submit(chain, a[0], a[1:])
            for p, mb in ex.map(zipit, a[1:]):
                print(p, round(mb), 'MB')
            f.result()
