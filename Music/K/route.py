"""K 組接道的共用規格：段落、銜接、檢查。
每條接道 (1＝第一關→第二關，2＝第二關→第三關)：
  h 收束 4 小節（舊拍速，去鼓）→ w 等待循環 8 小節（無拍或半拍，可無限延長）→ 出口 4 小節
  g 直通（新拍速，前兩小節半拍、後兩小節全拍）；d 改道（接道 1：跳過中關直達第三關；接道 2：停在開放音程，不指定去處）；b 封閉返回（回到舊調，靜止收住）
h 尾端兩小節與出口開頭兩小節已混入 w 的首尾，所以 h→w→w→…→出口 逐段相接時波形連續。"""
import numpy as np
SR = 48000
STEMS = ('place', 'tone', 'pulse', 'extra')
ZH = dict(place='場所空氣', tone='和聲與材質', pulse='脈搏', extra='變體層')
SEC = [(f'{k}{i}', 8 if k == 'w' else 4, k == 'w', 0. if k == 'w' else (5. if k in 'bd' else 3.)) for i in (1, 2) for k in 'hwgdb']
SEC_ZH = dict(h='收束', w='等待_循環', g='直通', d='改道', b='封閉返回')
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
pcs = lambda s: {(PC[x[0]] + x.count('#') - x[1:].count('b')) % 12 for x in s.split()}
SCALE = {'D 多利亞': 'D E F G A B C', 'B 小調': 'B C# D E F# G A A#', 'C 小調': 'C D Eb F G Ab Bb B', 'E 羽': 'E G A B D', 'G 羽': 'G Bb C D F', 'A 羽': 'A C D E G',
         'E♭ 小調': 'Eb F Gb Ab Bb Cb Db D', 'D 小調': 'D E F G A Bb C C# F# B', 'C♯ 小調': 'C# D# E F# G# A B B#', 'F♯ 小調': 'F# G# A B C# D E E#'}


def weld(out, tempo, bpm):
    """把等待循環的尾段疊進 h 末兩小節（淡入）、頭段疊進各出口前兩小節（淡出）。"""
    for i in '12':
        w = out['w' + i][1]
        n = int(round(2 * 240 / tempo.get('w' + i, bpm) * SR))
        up = np.sin(np.linspace(0, np.pi / 2, n))[:, None].astype(np.float32) ** 2
        for k in STEMS:
            hs, hst = out['h' + i]
            m = min(n, hs.mus)
            hst[k][hs.mus - m:hs.mus] += w[k][-m:] * up[-m:]
            for x in 'gdb':
                out[x + i][1][k][:n] += w[k][:n] * up[::-1]


def join(out, names, stems=STEMS, gain=None):
    """依遊戲內方式串接：下一段在小節線開始，前一段的尾音疊過去。"""
    tot = sum(out[n][0].mus for n in names) + 5 * SR
    y = np.zeros((tot, 2), np.float32)
    o, marks = 0, []
    for n in names:
        s, st = out[n]
        x = sum(st[k] * (1 if gain is None else gain.get((n, k), gain.get(k, 1))) for k in stems)
        m = min(len(x), tot - o)
        y[o:o + m] += x[:m]
        marks.append(o)
        o += s.mus
    return y[:o + 5 * SR], marks, o


def harmony(trk, out):
    """h、b 用舊調；w 只准用兩調的共通音；g 用新調；d1 後兩小節用第三關的調；d2 用等待段共通音。出口第 1 拍前的共通音一律放行。"""
    a, b, c = (pcs(SCALE[x]) for x in trk.KEYS)
    bad, n = [], 0
    for name, (s, _) in out.items():
        k, i = name
        old, new = (a, b) if i == '1' else (b, c)
        piv = old & new
        for ch, t, d, m, v in s.midi:
            ok = dict(h=old, b=old, w=piv, g=new | (piv if t < 8 else set()), d=(c | piv if t < 8 else c) if i == '1' else piv | getattr(trk, 'OPEN', set()))[k]
            n += 1
            if int(round(m)) % 12 not in ok:
                bad.append(f'{name}:{ch}@{t:.1f}:{int(round(m)) % 12}')
    return n, sorted(set(bad))
