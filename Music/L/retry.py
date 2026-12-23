#!/usr/bin/env python3
"""L05 重試規則的參考實作與模擬。 python retry.py → 試聽與接點量測。

規則 (引擎端照做即可)：
 1. 拍點與低音分軌永遠循環，重開、暫停後續播都不重設播放位置。
 2. 按下重開：目前的旋律分軌用 90 ms 淡出。若沒有收尾短句正在播，就在下一個八分音符播該旋律的 tail；正在播就不再疊一次。
 3. 新旋律在下一個小節線切入 (兩個旋律分軌輪流)，同時播 enter。離小節線不到一拍時改等再下一個小節線。
 4. 等待期間再按：不重播 tail、不重做淡出，只重新計算切入點。所以連按任意次，最多一個 tail、一個 enter。
 5. 切入用 6 ms 斜坡，終點對齊小節線；tail 若還有尾音就讓它自然結束，樂句本身超過小節線的部分 120 ms 淡出。
"""
import numpy as np
SR = 48000


class Retry:
    def __init__(s, bpm, loop_bars):
        s.beat = 60 / bpm
        s.bar, s.len = 4 * s.beat, loop_bars * 4 * s.beat
        s.cur, s.pending, s.log = 'mel_a', None, []

    def press(s, t):
        s.tick(t)
        ev = []
        if s.pending is None:
            e8 = s.beat / 2
            ev = [('fade_out', s.cur, t, .09), ('oneshot', 'tail_' + s.cur[-1], np.ceil(t / e8 + 1e-9) * e8)]
        n = np.floor(t / s.bar + 1e-9) + 1
        if n * s.bar - t < s.beat:
            n += 1
        s.pending = n * s.bar
        s.log += ev
        return ev

    def tick(s, t):
        if s.pending is not None and t >= s.pending:
            s.cur = 'mel_b' if s.cur == 'mel_a' else 'mel_a'
            s.log += [('fade_in', s.cur, s.pending, .006), ('oneshot', 'enter', s.pending)]
            s.pending = None


def simulate(stems, shots, presses, seconds, bpm=128, loop_bars=16):
    """stems: 循環分軌；shots: 一次性檔案。回傳 (混音, 事件表)"""
    r = Retry(bpm, loop_bars)
    for t in presses:
        r.press(t)
    r.tick(1e9)
    n = int(seconds * SR)
    N = len(stems['pulse'])
    loop = lambda x: x[np.arange(n) % N]
    out = loop(stems['pulse']) + loop(stems['bass'])
    gain = dict(mel_a=np.ones(n), mel_b=np.zeros(n))
    entries = [e[2] for e in r.log if e[0] == 'fade_in']
    for e in sorted(r.log, key=lambda e: e[2]):
        i = int(round(e[2] * SR))
        if e[0] == 'fade_out':
            k = int(e[3] * SR)
            g = gain[e[1]]
            g[i:] = 0
            m = min(k, n - i)
            g[i:i + m] = np.cos(np.linspace(0, np.pi / 2, k))[:m] ** 2
        elif e[0] == 'fade_in' and i < n:
            k = int(e[3] * SR)
            gain[e[1]][i:] = 1
            gain[e[1]][i - k:i] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        elif e[0] == 'oneshot' and i < n:
            x = shots[e[1]].copy()
            if e[1].startswith('tail'):                          # 新戰鬥切入後，還沒說完的樂句讓開
                q = min((t for t in entries if t > e[2]), default=1e9)
                j, k = int((q - e[2]) * SR), int(.12 * SR)
                if j < int(2 * r.beat * SR):
                    x[j:] = 0 if j + k > len(x) else np.concatenate([x[j:j + k] * np.cos(np.linspace(0, np.pi / 2, k))[:, None] ** 2, np.zeros((len(x) - j - k, 2))])
            m = min(len(x), n - i)
            out[i:i + m] += x[:m]
    for k, g in gain.items():
        out += loop(stems[k]) * g[:, None]
    return out, sorted(r.log, key=lambda e: e[2])
