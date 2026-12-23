"""H 組譜面：八首共用 72 BPM、4/4 與同一條 8 小節和聲
| Gmaj9 | Em9 | Cmaj7 | D | Em9 | Bm7 | Cmaj9 | Dsus |，所以任何人都能疊在任何人旁邊。"""
from score import P, Part, shift, rep, cut
TITLE = {}
ROOTS = 'G2 E2 C3 D3 E2 B2 C3 D3'.split()
CH = ['G3,D4', 'G3,D4', 'E3,B3', 'F#3,A3', 'G3,B3', 'F#3,A3', 'E3,D4', 'A3,D4']   # 內聲，刻意避開 F#4–G4 給 Iris
def bed(vel=.35, inst='celli', gain=-9, room='hall'):
    return [Part(inst, P(' | '.join(f'[{c}]:4' for c in CH), vel=vel), gain + 8, .0, room, -6, dry=-5)]
def roots(inst='bass', gain=-8, vel=.4): return [Part(inst, P(' | '.join(f'{r}:3.6 r:.4' for r in ROOTS), vel=vel), gain + 8, 0, 'room', -12)]
def epch(gain=-7, pat='c:1.5 c:.5 c:1 r:1', vel=.4):
    return [Part('ep', P(' | '.join(pat.replace('c', f'[{c}]') for c in CH), vel=vel), gain + 6, -.25, 'room', -10)]

# ---- H01 主角：只有 D、A（低音偶爾用 E、G 走路），B 與 F♯ 的位置永遠是空的
PNO = P('''D3:1 A3:.5 r:.5 D4:1 r:1 | E3:1 A3:.5 r:.5 D4:.5 E4:1.5 | G2:1 A3:.5 r:.5 E4:1 D4:1 | D3:1 A3:.5 r:.5 r:1 A4:1 |
 E3:1 A3:.5 r:.5 G4:1 D4:1 | D3:1 A3:.5 r:.5 D4:.5 A4:1.5 | G2:1 D3:.5 r:.5 E4:1.5 D4:.5 | D3:1 A3:.5 r:2.5 |''', vel=.55)
ANSB = P('r:13.5 B3:2 r:14 B3:.5 r:2 |', vel=.5)            # 其他樂器補上的 B
ANSF = P('r:30 F#3:2 |', vel=.5)                             # 最後才補上的 F♯
def h01():
    near = [Part('piano', PNO, 0, -.12, 'near', -14, ring=.5, wob=.007)]; far = [Part('piano', PNO, 0, -.12, 'room', -13, ring=.8, wob=.007)]
    cutp = P('''D3:1 A3:1 r:2 | r:2 D4:2 | D3:1 A3:1 r:2 | r:4 | E3:1 A3:1 r:2 | r:2 D4:2 | D3:1 r:3 | r:1 A3:3 |''', vel=.45)
    return dict(title='主角／工程師', bpm=72, key='G 大調／E 小調（旋律只用 D、A、E、G）', loops=dict(
        linked=(8, dict(piano=far, bed=bed(.3, gain=-11), low=roots(gain=-11))),
        cut=(8, dict(piano=[Part('piano', cutp, 0, 0, 'near', -26, ring=.6, wob=.006)])),
        returned=(8, dict(piano=far, bed=bed(.35, gain=-9), low=roots(gain=-9), clarinet_B=[Part('clarinet', ANSB, -2, .3, 'room', -10)], viola_Fsharp=[Part('viola', ANSF, -2, -.4, 'room', -9)]))),
        shots=dict(end=(2, dict(piano=[Part('piano', P('D3:1 A3:1 r:2 | r:4 |', vel=.45), 0, -.12, 'near', -14, ring=3)]))),
        audition=['linked', 'cut:4', 'returned', 'end'],
        trig='主角立繪或文字框出現＝linked；機體斷線畫面＝cut（當下切，40 ms 淡接）；連線恢復文字框＝returned，下一小節線切入', rec='回復到 linked 或交還場景音樂；離開時播 end',
        notes='主角的鋼琴全程沒有 B 與 F♯；returned 才由單簧管（第 4、8 小節）與中提琴（第 8 小節）補上。')

# ---- H02 Rin：撥弦兩個八分搶在前，長弓等足兩拍
RP = P('''D4:.5 A4:.5 r:3 | G4:.5 B4:.5 r:3 | E4:.5 C5:.5 r:3 | F#4:.5 A4:.5 r:2 D5:.5 A4:.5 |
 E4:.5 B4:.5 r:3 | D4:.5 F#4:.5 r:3 | E4:.5 G4:.5 r:3 | D4:.5 A4:.5 r:2 E4:.5 G4:.5 |''', vel=.7)
RB = P('''r:1 B4:2 r:1 | r:1 F#4:2 E4:1 | r:1 G4:2 r:.5 A4:.5 | r:1 D5:2 r:1 | r:1 G4:2 F#4:1 | r:1 D5:2 B4:1 | r:1 C5:2 B4:1 | r:1 A4:3 |''', vel=.55)
def rin(g=0): return dict(rin_pluck=[Part('pluck', RP, g, .32, 'room', -13, ring=.5)], rin_bow=[Part('violin', RB, g - 3, -.3, 'room', -8)])
def h02():
    alone = P('''D4:.5 A4:.5 r:3 | r:4 | E4:.5 B4:.5 r:3 | r:4 | D4:.5 A4:.5 r:3 | r:4 | E4:.5 G4:.5 r:3 | r:4 |''', vel=.5)
    hold = P('''r:1 B4:2 r:1 | r:4 | r:1 F#4:2 r:1 | r:4 | r:1 B4:2 r:1 | r:4 | r:1 D5:2 r:1 | r:4 |''', vel=.4)
    return dict(title='Rin／突進劍士', bpm=72, key='E 小調／G 大調', loops=dict(
        theme=(8, dict(**rin(), low=roots('bass', -8), inner=epch(-10, 'r:2 c:1.5 r:.5', .35))),
        waiting=(8, dict(rin_pluck=[Part('pluck', alone, 3, .32, 'room', -10, ring=.8)], rin_bow=[Part('violin', hold, 0, -.3, 'room', -6)], low=roots('bass', -8, .3)))),
        shots=dict(end=(2, dict(rin_pluck=[Part('pluck', P('D4:.5 A4:.5 r:3 | r:4 |', vel=.6), 0, .32, 'room', -13, ring=2)], rin_bow=[Part('violin', P('r:1 B4:3 | r:4 |', vel=.45), -3, -.3, 'room', -7)], low=[Part('bass', P('G2:4 | r:4 |', vel=.35), -9)]))),
        audition=['theme', 'waiting:4', 'theme', 'end'],
        trig='Rin 立繪或文字框＝theme；受困等待畫面＝waiting', rec='只有 Rin 本人確認連結的文字框才由 waiting 回 theme；音樂不自動推進，也不倒數',
        notes='waiting 是同一組撥弦與長弓的稀疏版，可無限停留。')

# ---- H03 Bastion：木箱＋低音提琴
BB = P('''D2:1 A2:.5 B2:.5 G2:1.5 D2:.5 | E2:1.5 B1:.5 E2:1 G2:1 | C2:1 G2:.5 A2:.5 E2:1.5 C2:.5 | D2:1 A2:.5 A2:.25 A2:.25 D2:2 |
 E2:1.5 B2:.5 E2:1 G2:1 | B1:1 F#2:.5 A2:.5 D2:2 | C2:1 G2:.5 A2:.5 G2:1 E2:1 | D2:1 C2:.5 B1:.25 A1:.25 D2:2 |''', vel=.65)
BX = P('''D3:1 r:1 G3:1.5 D3:.5@.4 | D3:1.5 D3:.5@.4 G3:2 | D3:1 r:1 G3:1.5 D3:.5@.4 | D3:1 r:.5 A3:.25@.5 A3:.25@.6 D3:2 |
 D3:1.5 D3:.5@.4 G3:2 | D3:1 r:1 G3:2 | D3:1 r:1 G3:1 G3:1@.4 | D3:1 r:.5 A3:.25@.45 A3:.25@.55 D3:2@.75 |''', vel=.6)
def bastion(late, g=0):
    s = .5 if late else 0.
    return [Part('bpizz', shift(BB, s), g, .1, 'room', -15, ring=.25), Part('box', shift(BX, s), g - 4, -.18, 'room', -11)]
def h03():
    ref = epch(-6, 'c:1 r:1 c:1 r:1', .45) + [Part('clarinet', P('''r:4 | r:2 B3:1 D4:1 | r:4 | r:3 A3:1 | r:4 | r:2 D4:1 F#4:1 | r:4 | r:4 |''', vel=.4), -8, .35, 'room', -9)]
    return dict(title='Bastion／重鎚先鋒', bpm=72, key='G 大調', loops=dict(late=(8, dict(bastion=bastion(True), others=ref)), ontime=(8, dict(bastion=bastion(False), others=ref))),
        shots=dict(end=(2, dict(bastion=[Part('bpizz', P('D2:1 A2:.5 B2:.5 G2:2 | r:4 |', vel=.6), 0, .1, 'room', -14, ring=2), Part('box', P('D3:1 r:1 G3:1 | ' .replace('|', '') + 'r:1 | r:4 |', vel=.55), -4, -.18, 'room', -11)], others=[Part('ep', P('[G3,D4]:4 | r:4 |', vel=.4), -6, -.25)]))),
        audition=['late', 'ontime', 'end'], trig='Bastion 立繪或文字框：一般章節用 late；終幕、G22 用 ontime', rec='兩版同長同起點，任何小節線可互換；離開播 end',
        notes='late 的木箱與低音提琴比旁人固定晚半拍（20000 samples），ontime 剛好落在拍點。第 4、8 小節的連兩下是同一句裡的玩笑。')

# ---- H04 Vesper
VF = P('''D6:2 A5:2 | B5:3.5 r:.5 | r:4 | r:4 | G5:2 D6:2 | F#6:3 r:1 | r:4 | r:4 |''', vel=.4)
VC = P('''r:4 | r:4 | E4:1 G4:.5 A4:.5 B4:2 | A4:1.5 F#4:.5 D4:2 | r:4 | r:3 D4:1 | E4:.5 G4:.5 C5:1 B4:1 G4:1 | A4:3 r:1 |''', vel=.6)
def vesper(g=0): return dict(vesper_far=[Part('flag', VF, g - 5, .45, 'hall', -3, dry=-9)], vesper_near=[Part('clarinet', VC, g, -.2, 'room', -15)])
def h04():
    AR = 'G2,D3,B3,D3 E2,B2,G3,B2 C3,G3,E4,G3 D3,A3,F#4,A3 E2,B2,G3,B2 B2,F#3,D4,F#3 C3,G3,D4,G3 D3,A3,D4,A3'.split()
    road = P(' | '.join(' '.join(f'{n}:1' for n in a.split(',')) for a in AR), vel=.42)
    return dict(title='Vesper／機動射手', bpm=72, key='G 大調', loops=dict(theme=(8, dict(**vesper(), road=[Part('pluck', road, -1, .3, 'room', -13, ring=1)], low=bed(.3, gain=-14)))),
        shots=dict(end=(2, dict(vesper_far=[Part('flag', P('D6:3 r:1 | r:4 |', vel=.35), -5, .45, 'hall', -3, dry=-9)], vesper_near=[Part('clarinet', P('r:2 A4:2 | G4:3 r:1 |', vel=.45), -1, -.2)], road=[Part('pluck', P('G2:1 D3:3 | r:4 |', vel=.4), -5, .3, ring=3)]))),
        trig='Vesper 立繪或文字框', rec='離開播 end；文字框開著時 vesper_near 可降 6 dB', notes='泛音只出現在第 1–2、5–6 小節，單簧管在第 3–4、7–8 小節接手，兩者不搶。')

# ---- H05 Iris：反覆核對 F♯4 / G4，最輕的 D5 每兩小節一次、位置不固定
IT = P('''F#4:1 G4:.5 F#4:1.5 r:1 | G4:1 F#4:.5 G4:1.5 r:1 | F#4:.5 G4:2 r:1.5 | F#4:1.5 G4:.5 F#4:1 r:1 |
 G4:1 F#4:.5 G4:1.5 r:1 | r:1 F#4:1 G4:.5 F#4:1.5 | F#4:.5 G4:1.5 F#4:.5 G4:1.5 | G4:1 F#4:2 r:1 |''', vel=.5)
IQ = P('''r:4 | r:3 D5:4 r:1 | r:3.5 D5:3.5 r:1 | r:4 | r:3 D5:3 r:2 | r:3.5 D5:4 r:.5 |'''.replace('|', ''), vel=.2)
IL = P('''[G2,D3]:4 | [E2,B2]:4 | [C3,E3]:4 | [D3,A3]:4 | [E2,B2]:3 D3:1 | [B2,A3]:4 | [C3,E3]:3 B2:1 | [D3,A3]:4 |''', vel=.42)
def iris(g=0): return dict(iris_check=[Part('felt', IT, g, -.22, 'room', -13, ring=.4)], iris_quiet=[Part('felt', IQ, g + 3, .38, 'room', -9, ring=1)])
def h05():
    return dict(title='Iris／醫療支援', bpm=72, key='E 小調／G 大調', loops=dict(theme=(8, dict(**iris(), left=[Part('felt', IL, 0, -.3, 'room', -13, ring=.6)], strings=[Part('viola', P('r:4 | r:4 | B3:4 | A3:4 | B3:4 | A3:4 | D4:4 | A3:4 |', vel=.3), -7, .3, 'hall', -4)]))),
        shots=dict(end=(2, dict(iris_check=[Part('felt', P('F#4:1 G4:3 | r:4 |', vel=.45), 0, -.22, ring=2)], iris_quiet=[Part('felt', P('r:2 D5:2 | r:4 |', vel=.22), 3, .38, 'room', -9, ring=3)], left=[Part('felt', P('[G2,D3]:4 | r:4 |', vel=.4), -4, -.3, ring=3)]))),
        trig='Iris 立繪或文字框、治療相關畫面', rec='離開播 end', notes='核對音型的間隔不等長、同音不等距重複、基頻低於 600 Hz、全部是毛氈起音，避免聽成監護儀器。和弦在 D5 附近留空。')

# ---- H06–H08 三具機體（互斥）
FA = [('G2', 'D3'), ('E2', 'B2'), ('C3', 'G2'), ('D3', 'A2'), ('E2', 'B2'), ('B2', 'F#3'), ('C3', 'G2'), ('D3', 'A2')]
def frame(g=0):
    c = P(' | '.join(f'{a}:1 {b}:1@.45 {a}:1 {b}:1@.45' for a, b in FA), vel=.6); c = [(t, m + 12, d, v) for t, m, d, v in c]
    r = P(' | '.join(f'r:1.5 {x}:.5 r:1.5 {y}:.5@.45' for x, y in [('D4', 'A4'), ('B3', 'G4'), ('E4', 'B4'), ('A4', 'F#4'), ('G4', 'B3'), ('F#4', 'D4'), ('E4', 'G4'), ('D4', 'A4')]), vel=.55)
    tk = [(i / 2, 81 if i % 2 else 74, .1, .3 if i % 2 else .45) for i in range(64)]
    return [Part('arm', c, g, 0, 'near', -14, wob=0), Part('tick', tk, g - 15, 0, 'near', -12, wob=0), Part('arm', r, g - 3, .62, 'room', -12, late=.012, wob=.022)]
HV = P('''D3:2 A3:1 B3:1 | G3:3.5 r:.5 | E3:3 D3:1 | A2:3.5 r:.5 | D3:2 A3:1 B3:1 | F#3:3.5 r:.5 | C3:3 B2:1 | A2:2 D3:2 |''', vel=.65)
def heavyT(g=0):
    sub = P(' | '.join(f'{r}:4' for r in 'G1 E1 C2 D2 E1 B1 C2 D2'.split()), vel=.5); kn = P(' | '.join('G2:2 D2:2@.4' for _ in range(8)), vel=.5)
    return [Part('heavy', HV, g, -.08, 'room', -12), Part('bass', sub, g - 8, 0, 'room', -18), Part('mute', kn, g - 7, .12, 'plant', -12, wob=.002)]
LT = [('D4', 'A4', 'B4'), ('E4', 'B4', 'G4'), ('E4', 'G4', 'B4'), ('F#4', 'A4', 'D5'), ('E4', 'B4', 'G4'), ('D4', 'F#4', 'A4'), ('E4', 'G4', 'D5'), ('D4', 'G4', 'A4')]
def light(g=0):
    a = []; wall = []; near = []
    for b, (x, y, z) in enumerate(LT):   # 16 分音符 3+3+3+3+4：每組「低-高-回」，組距跨過拍點
        for gI, s in enumerate((0, 3, 6, 9, 12)):
            tri = (x, z, y) if (gI + b) % 2 == 0 else (y, x, z)
            for j, nn in enumerate(tri):
                if gI == 3 and j == 2 or gI == 4 and j == 1: continue
                a.append((b * 4 + (s + j) * .25, P(nn + ':1')[0][1], .25, .62 if j == 0 else .36))
    for b, n in ((1, 'E5'), (3, 'F#5'), (5, 'D5'), (7, 'E5')): m = P(n + ':1')[0][1]; wall.append((b * 4 + 1.75, m, .5, .6)); near.append((b * 4 + 3.25, m, .5, .5))
    lo = P(' | '.join(f'{r}:1.5 r:1.5 {f}:1@.4' for r, f in zip('G2 E2 C3 D3 E2 B2 C3 D3'.split(), 'D3 B2 G2 A2 B2 F#2 G2 A2'.split())), vel=.5)
    return [Part('short', a, g, .22, 'near', -13, wob=.003), Part('short', wall, g - 9, -.6, 'wall', 3, dry=-99), Part('short', near, g, -.3, 'near', -13), Part('bpizz', lo, g - 5, 0, 'room', -16)]
def _mach(ID, title, fn, trig, notes, endev):
    def f():
        return dict(title=title, bpm=72, key='G 大調／E 小調', loops=dict(theme=(8, dict(machine=fn(), pad=bed(.28, gain=-13)))), shots=dict(end=(2, dict(machine=endev(), pad=[Part('celli', P('[G3,D4]:4 | r:4 |', vel=.28), -5, 0, 'hall', -6, dry=-5)]))),
            trig=trig, rec='三具機體同起點同長度，於下一小節線交叉淡接 1 拍；同時只准一軌出聲', notes=notes)
    return f
h06 = _mach('H06', 'Frame／自製機體', frame, '出勤選擇 Frame，或 Frame 操作畫面', '每下機械音前緣都疊主角鋼琴起音；中央聲部零誤差，右側固定晚 12 ms 並有 ±22 ms 手工誤差。沒有旋律句，不當成隊員。', lambda: [Part('arm', P('G3:1 D4:1@.4 r:2 | r:4 |', vel=.55), 0, 0, 'near', -14, wob=0), Part('arm', P('r:1.5 D4:.5 r:2 | r:4 |', vel=.45), -3, .62, late=.015)])
h07 = _mach('H07', '重型搬運機', heavyT, '出勤選擇重型搬運機', '動機下移八度並拉長一倍；飽和產生的 200 Hz 以上諧波保留給手機。', lambda: [Part('heavy', P('D3:2 G3:2 | r:4 |', vel=.55), 0, -.08), Part('bass', P('G1:4 | r:4 |', vel=.45), -8), Part('mute', P('G2:4 | r:4 |', vel=.45), -7, .12, 'plant', -12)])
h08 = _mach('H08', '輕型巡路機', light, '出勤選擇輕型巡路機', '16 分音符 3+3+3+3+4 跨拍；高音先只給牆後殘響，1.5 拍後才回到近處，不做上行雙音提示。', lambda: [Part('short', P('D4:.25 B4:.25 A4:.25 r:.25 r:3 | r:4 |', vel=.5), 0, .22, 'near', -13), Part('short', P('r:1.75 D5:.5 r:1.75 | r:4 |', vel=.55), -9, -.6, 'wall', 3, dry=-99), Part('bpizz', P('G2:4 | r:4 |', vel=.5), -5)])

# ---- 同軸 16 小節團隊合奏
def team():
    T1 = P('''D4:1 A4:.5 B4:.5 F#4:2 | G4:1 B4:.5 A4:.5 E4:2 | E4:1 G4:.5 A4:.5 B4:2 | A4:3 r:1 |''', vel=.62)
    # 第一輪逐一到齊；第 9 小節五人第一次一起說完整句
    pn = PNO + shift(T1, 32, .95) + shift(P('D3:4 | E3:4 | G2:4 | D3:2 A3:2 |', vel=.45), 32) + shift(cut(PNO, 16, 32), 32)
    rp = cut(RP, 16, 32) + shift(P('[G3,D4]:.5 A4:.5 r:3 | [E3,B3]:.5 G4:.5 r:3 | [E3,B3]:.5 G4:.5 r:3 | F#4:.5 A4:.5 r:2 D5:.5 A4:.5 |', vel=.55), 32) + shift(cut(RP, 16, 32), 32)
    rb = cut(RB, 16, 32) + shift(T1, 32) + shift(cut(RB, 16, 32), 32)
    vf = cut(VF, 0, 8) + shift(P('r:4 | r:4 | r:4 | r:4 | r:4 | F#6:3 r:1 |', vel=.35), 32); vc = P('r:24 E4:.5 G4:.5 G4:2 E4:1 A4:3', vel=.6) + shift(T1, 32, .85) + shift(P('r:4 | r:3 D4:1 | E4:.5 G4:.5 G4:2 E4:1 | r:1.5 B3:.5 r:2 |', vel=.55), 48)
    va = shift(P('r:2 F#3:2 |', vel=.5), 60)
    ic = cut(IT, 8, 32) + shift(cut(IT, 16, 32), 32); iq = cut(IQ, 4, 32) + shift(cut(IQ, 16, 31), 32)
    arc = bastion(True); on = bastion(False); two = lambda A, B: [Part(p.inst, p.ev[:] if False else [e for e in p.ev if e[0] < 31.5] + shift(q.ev, 32), p.gain, p.pan, p.room, p.wet, p.ring) for p, q in zip(A, B)]
    dbl = lambda A: [Part(p.inst, rep(p.ev, 2, 32), p.gain, p.pan, p.room, p.wet, p.ring, p.late, p.wob, p.dry) for p in A]
    st = dict(hero_piano=[Part('piano', pn, 0, -.12, 'room', -13, ring=.7)], rin_pluck=[Part('pluck', rp, -3, .42, 'room', -13, ring=.5)], rin_bow=[Part('violin', rb, -4, -.4, 'room', -8)],
              bastion_arc=two(arc, on), vesper_far=[Part('flag', vf, -7, .5, 'hall', -3, dry=-9)], vesper_near=[Part('clarinet', vc, -3, .28, 'room', -12)], fsharp_answer=[Part('viola', va, -3, -.5, 'room', -9)],
              iris_felt=[Part('felt', ic, -2, -.3, 'room', -13, ring=.4), Part('felt', iq, 1, .4, 'room', -9, ring=1)], bed=dbl(bed(.32, gain=-10)),
              machine_frame=dbl(frame(1)), machine_heavy=dbl(heavyT(-6)), machine_light=dbl(light(-1)), bastion_ontime=dbl(on))
    return dict(title='同軸 16 小節團隊合奏', bpm=72, key='G 大調／E 小調', loops=dict(team=(16, st)), alt=('machine_heavy', 'machine_light', 'bastion_ontime'),
        shots=dict(end=(2, dict(hero_piano=[Part('piano', P('D3:1 A3:.5 r:2.5 | [G2,D3]:4 |', vel=.5), 0, -.12, ring=3)], vesper_near=[Part('clarinet', P('r:1.5 B3:.5 r:2 | r:4 |', vel=.5), -3, .28)], fsharp_answer=[Part('viola', P('r:2 F#3:2 | G3:3 r:1 |', vel=.45), -3, -.5, 'room', -9)], bastion_arc=[Part('box', P('r:4 | G3:1 r:3 |', vel=.5), -4, -.18), Part('bpizz', P('r:4 | G2:4 |', vel=.55), 0, .1, ring=2)]))),
        audition=['team', 'end'], trig='五人同場的團聚畫面、出勤編隊完成；機體軌由選裝決定', rec='混音母帶用 Frame；換機體時只切 machine_* 分軌。第二次循環起把 bastion_arc 換成 bastion_ontime',
        notes='alt 分軌不在混音母帶裡：machine_* 三選一互斥，bastion_arc／bastion_ontime 二選一。第 9 小節是本組唯一以原速說完 D–A–B–F♯ 的地方。')
PIECES = dict(H01=h01, H02=h02, H03=h03, H04=h04, H05=h05, H06=h06, H07=h07, H08=h08, H_TEAM=team)
