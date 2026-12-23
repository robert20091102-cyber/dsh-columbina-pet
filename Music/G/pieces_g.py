"""G 組譜面。沿用 H 組的合成引擎與人物樂句。
page＝翻頁短變化：只用該曲每一小節都相容的共通音，任何小節線都能疊上去；播放中再翻頁不重疊。"""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'H'), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'H', 'engine')]
from score import P, Part, shift, rep, cut
import pieces_h as H
def A(inst, s, g=0., pan=0., room='room', wet=-12., vel=.5, at=0., tr=0, **k): return Part(inst, P(s, at, vel, tr), g, pan, room, wet, **k)
def pad(inst, s, g=-3., pan=0., room='hall', wet=-6., vel=.38, d=4, **k):   # 'D3,A3 | G2,D3 …' 每格一小節
    return A(inst, ' | '.join(f'[{c.strip()}]:{d}' for c in s.split('|')), g, pan, room, wet, vel, **{'dry': -4, **k})
def loopn(s, n): return ' | '.join([s] * n)
def swing(ev, r=.58): return [(int(t) + (t % 1) / .5 * r if t % 1 <= .5 else int(t) + r + (t % 1 - .5) / .5 * (1 - r), m, d, v) for t, m, d, v in ev]
def sel(d, ks, g=0): return {k: d[k] for k in ks.split()}
PAGE = '下一小節線疊上 page，可省略；同一時間最多一個 page'
def G(title, bpm, key, loops, shots, trig, rec, **k): return dict(title=title, bpm=bpm, key=key, loops=loops, shots=shots, trig=trig, rec=rec, lufs=-20.0, **k)

def g03():   # 兩個人用同一句話，左右輪流，從不同時說；D 持續音上三音在 F 與 B 之間擺
    lo = [pad('celli', 'D3,F3,A3 | D3,G3,B3 | D3,F3,A3 | D3,G3,B3 | D3,A3,C4 | D3,G3,B3 | D3,F3,A3 | D3,G3,A3')]
    a = [A('bclar', 'r:1 D4:1 F4:.5 E4:1.5 | r:4 | r:1 A3:1 D4:.5 F4:1.5 | r:4 | r:1 C4:1 E4:.5 D4:1.5 | r:4 | r:1 F4:1 E4:.5 D4:1.5 | r:4 |', 0, -.5, vel=.5)]
    b = [A('viola', 'r:4 | r:1 D4:1 B3:.5 G3:1.5 | r:4 | r:1 G4:1 D4:.5 B3:1.5 | r:4 | r:1 B3:1 D4:.5 G4:1.5 | r:4 | r:1 D4:1 A3:.5 G3:1.5 |', 0, .5, 'room', -9, .5)]
    pu = [A('bpizz', loopn('D2:1.5 A2:.5 r:1 D2:1', 8), 0, 0, vel=.45), A('box', loopn('r:2 D3:.5 r:1.5', 8), -2, .1, vel=.35)]
    return G('第一幕・01｜無人區的水錶', 76, 'D 小調與 G 大調浮動（D 持續音）', dict(read=(8, dict(west=a, east=b, pump=pu, strings=lo))),
        dict(page=(1, dict(page=[A('ep', 'r:1 D4:.5 A4:2.5 |', -1, .2, vel=.4)])),
             end=(2, dict(pump=[A('bpizz', 'D2:1.5 A2:2.5 | r:4 |', 0, 0, vel=.4, ring=2)], strings=[pad('celli', 'D3,G3,A3 | D3,A3', -3, vel=.3)])),
             fade_water=(2, dict(strings=[A('celli', '[D3,A3]:8', -6, 0, 'hall', -5, .3, dry=-6)]))),
        '關閉前一框進入場景＝intro；停在文字框＝read 循環；翻頁＝' + PAGE, '玩家離開對話＝end；切到水管環境聲＝fade_water（循環 1 拍淡出，水聲由遊戲接手）',
        intro=(1, dict(pump=[A('bpizz', 'D2:1.5 A2:.5 r:1 D2:1 |', 0, 0, vel=.35)], strings=[pad('celli', 'D3,A3', -4, vel=.3)])), audition=['intro', 'read', 'read+page@2+page@5', 'end'],
        notes='兩個聲部用同一個節奏輪流說話，全程不重疊；F 與 B 輪替、兩種結尾都沒有三音，不替任何一方下結論。')

def g05():   # 木音的音域每 4 小節張開一點；電波節律藏在中提琴與電鋼琴的重複音
    w = [A('marimba', '''E4:.75 F#4:.75 E4:.5 r:1 F#4:1 | E4:.75 G4:.75 F#4:.5 r:2 | E4:.75 F#4:.75 E4:.5 r:1 G4:1 | F#4:.75 E4:.75 F#4:.5 r:2 |
      D4:.75 F#4:.75 G4:.5 r:1 A4:1 | E4:.75 G4:.75 A4:.5 r:2 | D4:.75 G4:.75 A4:.5 r:1 B4:1 | A4:.75 G4:.75 E4:.5 r:2 |
      B3:.75 E4:.75 G4:.5 r:1 B4:1 | C4:.75 G4:.75 B4:.5 r:2 | B3:.75 G4:.75 A4:.5 r:1 D5:1 | A3:.75 F#4:.75 A4:.5 r:2 |
      G3:.75 E4:.75 B4:.5 r:1 D5:1 | G3:.75 D4:.75 B4:.5 r:1 E5:1 | C4:.75 G4:.75 D5:.5 r:2 | D4:.75 A4:.75 B4:.5 r:2 |''', 0, -.25, vel=.5)]
    ch = 'E3,G3 | E3,G3 | C3,G3 | D3,A3 | E3,B3 | C3,G3 | G2,D3 | D3,A3 | E3,B3 | C3,G3 | G2,D3 | D3,A3 | E3,B3 | G2,D3 | C3,G3 | D3,A3'
    st = [pad('celli', ch, -3)]
    sg = [A('viola', ' | '.join(f'{n}:.25 r:.5 {n}:.25 r:.75 {n}:.5 r:.25 {n}:.25 r:1.25' for n in 'B3 B3 G3 A3 B3 G3 B3 A3 B3 G3 B3 A3 B3 B3 G3 A3'.split()), -6, .4, 'room', -8, .4, lpf=1400)]
    hi = [A('flag', 'r:4 | r:4 | B5:3 r:1 | A5:3 r:1 | r:4 | G5:2 B5:2 | D6:4 | A5:3 r:1 | r:4 | G5:2 B5:2 | D6:4 | D6:3 r:1 | B5:4 | D6:2 E6:2 | D6:4 | A5:3 r:1 |', -6, .5, 'hall', -3, .42, dry=-9)]
    cl = [A('clarinet', 'r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:2 B4:1 A4:1 | F#4:3 r:1 | r:4 | r:4 | r:2 D5:1 B4:1 | A4:3 r:1 | r:4 | r:2 B4:1 D5:1 | G4:3 r:1 | r:4 |', -1, .2, vel=.5)]
    ro = [A('bpizz', ' | '.join(f'{r}:2.5 r:1.5' for r in 'E2 E2 C2 D2 E2 C2 G2 D2 E2 C2 G2 D2 E2 G2 C2 D2'.split()), 0, 0, vel=.45)]
    return G('第二幕・03｜有人在聽', 84, 'E 小調→G 大調', dict(closed=(16, dict(wood=w, low=ro, strings=st, signal=sg)), open=(16, dict(wood=w, low=ro, strings=st, signal=sg, high=hi, clarinet=cl))),
        dict(page=(1, dict(page=[A('marimba', 'r:.5 E4:.5 B4:1 r:2 |', 0, -.3, vel=.4)])), end=(2, dict(wood=[A('marimba', 'E4:.75 G4:.75 B4:2.5 | r:4 |', 0, -.25, vel=.45)], strings=[pad('celli', 'E3,B3 | E3,B3', -3, vel=.3)]))),
        '進入雨棚＝intro→closed；郵路接通的文字框＝下一小節線切 open；翻頁＝' + PAGE, '離開＝end；open 之後重讀舊框不退回 closed',
        intro=(1, dict(wood=[A('marimba', 'E4:.75 F#4:.75 E4:2.5 |', 0, -.25, vel=.4)])), audition=['intro', 'closed+page@6', 'open', 'end'], events={'open 切入': '任何小節線；兩版同起點同長度'},
        notes='closed 沒有任何高於 E5 的旋律音；signal 是藏在後方的不規則重複節律，沒有語音、沒有電碼內容。')

def g06():
    up = [A('vlns', '''B5:3 r:1 | G5:2.5 r:1.5 | A5:3 r:1 | E5:2 r:2 | G5:1.5 r:2.5 | B5:2 r:2 | A5:1 r:3 | E5:1.5 r:2.5 |''', -2, .25, 'hall', -5, .42)]
    dot = [A('felt', 'r:3 E4:1 | r:2.5 B3:1.5 | r:3 C4:1 | r:2 B3:2 | r:4 | r:2 G3:2 | r:4 | r:3 B3:1 |', 1, -.3, vel=.4, ring=1)]
    pl = [A('tick', loopn('E5:1@.4 B5:1@.25 E5:1@.35 B5:1@.25', 4) + ' | E5:1@.4 r:1 E5:1@.35 r:1 | E5:1@.4 r:3 | E5:1@.35 r:1 E5:1@.3 r:1 | r:4 |', -3, .15, 'near', -12, wob=0)]
    lo = [pad('celli', 'E3,B3 | E3,B3 | C3,G3 | C3,G3 | A2,E3 | A2,E3 | C3,G3 | B2,F#3', -6, vel=.32)]
    # 無拍空白：起音慢、互相錯開的長音，沒有任何敲擊
    bl = [Part('flag', [(0, 88, 7, .22), (5, 83, 7, .2), (10, 88, 6.5, .2), (14, 81, 4.5, .18)], -7, .1, 'hall', -14, dry=-6), Part('celli', [(2, 52, 9, .2), (9.5, 59, 8, .18)], -11, -.1, 'hall', -14, dry=-6)]
    return G('第二幕・04｜被抹掉的十一秒', 60, 'E 小調', dict(archive=(8, dict(edge=up, felt=dot, playback=pl, low=lo)), blank=(4, dict(still=bl))),
        dict(page=(1, dict(page=[A('felt', 'r:1 E4:3 |', 1, -.3, vel=.32, ring=1)])), end=(2, dict(felt=[A('felt', '[E3,B3]:4 | r:4 |', 1, -.3, vel=.38, ring=3)], edge=[A('vlns', 'B5:3 r:5', -4, .25, 'hall', -5, .3)]))),
        '檔案播放畫面＝intro→archive；真相那一頁翻開＝立刻 1 拍淡出 archive，進 blank', 'blank 裡任何時刻翻頁都可直接接 end 或回 archive，不等滿十一秒、不倒數',
        intro=(1, dict(playback=[A('tick', 'E5:1@.4 B5:1@.25 E5:1@.35 B5:1@.25 |', -3, .15, 'near', -12, wob=0)])), audition=['intro', 'archive+page@3', 'blank', 'blank:1', 'end'], unv='blank 刻意極輕，手機外放是否足夠需人耳確認。',
        notes='archive 的弦樂句逐小節變短、播放節拍逐漸缺格；低弦只留 200 Hz 附近底色。blank 沒有起拍，長度只是循環材料，與劇情的十一秒無關。')

def g07():
    gr = [pad('viola', 'F#3,A3 | F#3,B3 | G3,B3 | E3,A3 | F#3,A3 | F#3,B3 | G3,D4 | E3,A3', -4, -.1, vel=.36)]
    rail = [A('bpizz', ' | '.join(f'{a}:1.5 {b}:1.5 {a}:1' for a, b in [('D2', 'A2'), ('B1', 'F#2'), ('G2', 'D2'), ('A1', 'E2')] * 2), 1, 0, vel=.5), A('box', loopn('A3:.75@.4 A3:2.25@.3 A3:.75@.35 A3:.25@.25', 8), 0, .3, vel=.35)]
    h1 = [A('clarinet', 'D4:1 A4:3 | r:4 | D4:1 B4:1 A4:2 | r:4 | F#4:1 A4:3 | r:4 | G4:1 D5:1 B4:2 | r:4 |', 0, -.45, vel=.55)]
    h2 = [A('cello', 'r:4 | B3:.5 F#3:3.5 | r:4 | C#4:.5 E4:.5 A3:3 | r:4 | D4:.5 B3:.5 F#3:3 | r:4 | B3:.5 C#4:.5 A3:3 |', 0, .45, vel=.55)]
    care = [A('felt', 'r:4 | r:4 | r:4 | r:2 F#4:.5 E4:.5 D4:1 | r:4 | r:4 | r:4 | r:2 F#4:.5 E4:.5 D4:1 |', 3, 0, vel=.42, ring=1)]
    f1 = [A('cello', 'r:4 | r:2 F#3:2 | r:4 | r:2 A3:2 | r:4 | r:2 F#3:2 | r:4 | r:2 A3:2 |', -7, .6, 'hall', -3, .4, dry=-8)]
    f2 = [A('clarinet', 'r:2 A4:2 | r:4 | r:2 A4:2 | r:4 | r:2 A4:2 | r:4 | r:2 B4:2 | r:4 |', -7, -.6, 'hall', -3, .4, dry=-8)]
    lightrail = [A('bpizz', ' | '.join(f'{a}:4' for a in 'D2 B1 G2 A1 D2 B1 G2 A1'.split()), 0, 0, vel=.42)]
    return G('第二幕・05｜回程留一節', 80, 'D 大調', dict(meet=(8, dict(greenhouse=h1, rail=h2, wheel=rail, pad=gr, care=care)), keep_greenhouse=(8, dict(greenhouse=h1, far_rail=f1, wheel=lightrail, pad=gr, care=care)), keep_rail=(8, dict(rail=h2, far_greenhouse=f2, wheel=rail, pad=gr, care=care))),
        dict(page=(1, dict(page=[A('pluck', 'r:1 A3:.5 D4:2.5 |', -3, .25, vel=.45)])), end=(2, dict(care=[A('felt', 'F#4:.5 E4:.5 D4:3 | r:4 |', 3, 0, vel=.4, ring=3)], pad=[pad('viola', 'F#3,A3 | F#3,A3', -5, vel=.3)]))),
        '相遇＝intro→meet；選項確認後於下一小節線切 keep_greenhouse 或 keep_rail', '兩個選項共用同一個 end；選項停留時留在 meet',
        intro=(1, dict(wheel=[A('bpizz', 'D2:1.5 A2:1.5 D2:1 |', 1, 0, vel=.42)])), audition=['intro', 'meet+page@4', 'keep_greenhouse:4', 'keep_rail:4', 'end'],
        notes='單簧管只有前半句、大提琴只有後半句。留下的一方在近處，另一方退到遠處仍在；毛氈鋼琴 care 樂句在三個版本完全相同。')

def g08():
    b = [A('bpizz', ' | '.join(f'{r}:2 {r}:1 r:1' for r in 'G2 G2 C2 C2 E2 E2 D2 D2'.split()), 1, 0, vel=.45)]
    pd = [pad('celli', 'G3,D4 | G3,D4 | E3,G3 | E3,D4 | G3,D4 | E3,G3 | A3,D4 | G3,A3', -3)]
    n1 = [A('horn', 'G3:1 D4:3 | r:4 | r:4 | r:4 | G3:1 D4:3 | r:4 | r:4 | r:4 |', 0, -.25, vel=.5)]
    n2 = [A('horn', 'r:4 | r:2 G3:1 D4:1 | D4:3 r:1 | r:4 | r:4 | r:2 G3:1 D4:1 | D4:3 r:1 | r:4 |', -10, .45, 'plant', -1, .45, dry=-10, lpf=1500)]
    n3 = [A('horn', 'G3:1 D4:1 B4:2 | r:4 | r:4 | r:4 | G3:1 D4:1 B4:2 | r:4 | r:4 | r:4 |', 0, -.25, vel=.52)]
    n4 = [A('horn', 'r:4 | r:2 G3:1 D4:1 | B4:3 r:1 | r:4 | r:4 | r:2 G3:1 D4:1 | B4:3 r:1 | r:4 |', -10, .45, 'plant', -1, .45, dry=-10, lpf=1800)]
    ep = [A('ep', 'r:4 | r:4 | r:1 E4:1 G4:2 | r:4 | r:4 | r:4 | r:1 D4:1 A4:2 | r:4 |', 0, .15, vel=.4)]
    pl = [A('pluck', loopn('G3:.5 r:.5 D3:.5 r:2.5', 8), -4, .35, vel=.4, ring=.3)]
    a = lambda i, j: dict(first=[A(i, 'G3:1 A3:1 B3:2 | r:4 |', 0, -.3, vel=.5, ring=1)], second=[A(j, 'r:2 D3:1 E3:1 | G3:3 r:1 |', 0, .3, vel=.5, ring=1)], pad=[pad('celli', 'G3,D4 | G3,D4', -4, vel=.3)])
    return G('第二幕・06｜天亮前的第二班車', 88, 'G 大調', dict(waiting=(8, dict(near=n1, far=n2, low=b, pad=pd, keys=ep, pluck=pl)), released=(8, dict(near3=n3, far3=n4, low=b, pad=pd, keys=ep, pluck=pl))),
        dict(page=(1, dict(page=[A('pluck', 'r:.5 D4:.5 G4:3 |', -2, .3, vel=.42, ring=1)])), end_crew=(2, a('pluck', 'bpizz')), end_pump=(2, a('bpizz', 'pluck'))),
        '進入月台＝intro→waiting；閘燈放行的畫面＝下一小節線切 released；翻頁＝' + PAGE, '工班先＝end_crew；泵先＝end_pump。兩者同一終止和弦、同長度，只交換誰先說話',
        intro=(1, dict(near=[A('horn', 'G3:1 D4:3 |', -1, -.25, vel=.4)])), audition=['intro', 'waiting+page@3', 'released', 'end_crew', 'end_pump'],
        notes='waiting 的號角只有兩個音（G–D），第三個音 B 只存在於 released。')

def g09():
    one = 'D4:.5 r:.5 D4:.25 D4:.25 r:.5 A3:.5 r:.5 D4:1'
    r1 = [A('marimba', loopn(one, 16), 1, 0, vel=.42)]
    r2 = [A('pluck', 'r:4 | r:4 | r:4 | r:4 | ' + ' | '.join(f'r:1 {a}:.5 {b}:.5 r:1 {a}:.5 r:.5' for a, b in [('F#3', 'A3'), ('G3', 'B3'), ('G3', 'D4'), ('E3', 'A3')] * 3), 0, -.45, vel=.45)]
    r3 = [A('box', loopn('r:4', 8) + ' | ' + loopn('A3:1 r:.5 D3:.5 A3:.5 r:.5 D3:1', 8), 2, .45, vel=.42), A('bpizz', loopn('r:4', 8) + ' | ' + ' | '.join(f'{a}:1.5 {a}:.5 {b}:2' for a, b in [('D2', 'A2'), ('G1', 'D2'), ('G1', 'D2'), ('A1', 'E2')] * 2), 1, .1, vel=.45)]
    pd = [pad('viola', ' | '.join(['F#3,A3 | G3,B3 | G3,D4 | E3,A3'] * 4), -5, vel=.34)]
    mr = [A('marimba', loopn(one, 8), 0, 0, vel=.4)]
    ml = [A('bass', ' | '.join(f'{r}:4' for r in 'D2 D2 G1 G1 D2 D2 A1 A1'.split()), 3, 0, vel=.5), A('mute', loopn('D2:2 D2:2@.35', 8), 3, 0, vel=.45), pad('celli', 'D3,A3 | D3,A3 | G2,D3 | G2,D3 | D3,A3 | D3,A3 | A2,E3 | A2,E3', -4)]
    sw = [Part('pluck', swing(P(' | '.join(f'{a}:.5 {b}:.5 r:.5 {c}:.5 {b}:.5 {c}:.5 r:1' for a, b, c in [('D3', 'A3', 'F#4'), ('G3', 'B3', 'D4')] * 4), vel=.45)), 0, -.35), Part('bpizz', swing(P(loopn('D2:1.5 A2:.5 D2:1 F#2:.5 A2:.5 | G2:1.5 D2:.5 G2:1 B2:.5 A2:.5', 4), vel=.45)), 1, .1), Part('box', swing(P(loopn('r:1 A3:1 r:.5 D3:.5 A3:1', 8), vel=.35)), 1, .4)]
    sm = [Part('marimba', swing(P(loopn('D4:.5 r:.5 D4:.5 r:1 A3:.5 D4:1', 8), vel=.42)), 0, 0)]
    return G('第三幕・07｜誰給誰派活', 92, 'D 大調', dict(desk=(16, dict(one=r1, two=r2, three=r3, pad=pd)), army=(8, dict(one=mr, steady=ml)), mutual=(8, dict(one=sm, swing=sw))),
        dict(page=(1, dict(page=[A('ep', 'r:.5 A3:.5 D4:3 |', 0, .25, vel=.38)])), end=(2, dict(all=[A('marimba', 'D4:.5 r:.5 A3:.5 r:.5 D4:2 | r:4 |', 1, 0, vel=.42), A('bpizz', 'D2:4 | r:4 |', 1, .1, vel=.45, ring=2), A('pluck', 'r:1 A3:3 | r:4 |', 0, -.4, vel=.4, ring=2)]))),
        '進入＝intro→desk；停在軍需選項＝army；停在先聯防選項＝mutual；兩者可在每個小節線來回換', '選項未確認可無限停留；確認後播 end',
        intro=(1, dict(one=[A('marimba', one + ' |', 1, 0, vel=.36)])), audition=['intro', 'desk+page@6', 'army:4', 'mutual:4', 'end'], events={'第二人加入': 'desk 第 5 小節', '第三人加入': 'desk 第 9 小節'},
        notes='聲像從正中一點張到左右 ±0.45，代表桌子變大。army 為直拍，mutual 反拍 58%。')

def g10():
    q = [A('qinharm', 'D5:4 | r:4 | r:2 A4:2 | r:4 | B4:4 | r:4 | r:2 E5:2 | r:4 |', 3, -.3, 'hall', -12, .5)]
    qs = [A('qin', 'r:4 | r:4 | r:4 | r:2 A2:1 B2:1 | r:4 | r:4 | r:4 | r:2.5 E3:.5 D3:1 |', 1, -.2, vel=.45, ring=.5)]
    lo = [A('heavy', 'r:4 | D2:3.5 r:.5 | r:4 | A1:2 r:2 | r:4 | G2:3.5 r:.5 | r:4 | A1:2 r:2 |', -1, .2, vel=.42), A('mute', 'r:4 | D2:4 | r:4 | A2:4 | r:4 | G2:4 | r:4 | A2:4 |', 0, .25, 'plant', -8, .4)]
    pd = [pad('celli', 'D3,A3 | D3,A3 | D3,A3 | E3,A3 | D3,B3 | D3,B3 | E3,A3 | E3,A3', -7, vel=.32)]
    dry = [Part('tick', [(b * 4 + t, m, .1, v * (1 if b not in (3, 6) else .7)) for b in range(8) for t, m, v in ((0, 62, .5), (1, 69, .3), (2, 62, .42), (2.75 if b % 3 == 1 else 3, 69, .3))], -5, .1, 'near', -20, wob=.003), Part('box', [(b * 4, 38 + 12, .2, .3) for b in range(8)], -9, 0, 'near', -20)]
    return G('第三幕・08｜水往哪裡流', 66, 'D 宮／羽五聲（D E G A B）', dict(read=(8, dict(harmonic=q, stopped=qs, workshop=lo, pad=pd)), unchecked=(8, dict(old_clock=dry))),
        dict(page=(1, dict(page=[A('qinharm', 'r:1 A4:3 |', -2, -.3, 'hall', -12, .4)])), end=(2, dict(harmonic=[A('qinharm', 'D5:4 | r:4 |', 3, -.3, 'hall', -13, .45, ring=2)], workshop=[A('mute', 'r:2 D2:2 | r:4 |', 0, .2, 'plant', -8, .35)]))),
        '進入＝intro→read；翻到「未查」那一頁＝當拍切 unchecked（40 ms 淡接）', '再翻頁後於小節線回 read，或播 end',
        intro=(1, dict(harmonic=[A('qinharm', 'r:2 A4:2 |', 2, -.3, 'hall', -12, .4)])), audition=['intro', 'read+page@4', 'unchecked:4', 'end'],
        notes='泛音與工場低音從不同時起音。unchecked 沒有任何音高旋律、和聲與殘響長尾。')

def g11():
    ch = 'A2,E3,A3,D4 | A2,E3,A3,D4 | G2,D3,A3,B3 | G2,D3,A3,B3 | E3,A3,D4 | E3,A3,D4 | D3,A3,E4 | D3,A3,E4'
    sh = [pad('sheng', ch, 1, -.25, 'plant', -7, .36)]
    st = [A('stone', 'A4:4 | r:4 | r:2 D5:2 | r:4 | E4:4 | r:4 | r:2 A4:2 | r:4 |', -1, .3, 'plant', -6, .42)]
    vc = [A('cello', 'r:4 | r:1 E3:1 A3:2 | r:4 | r:1 D3:1 B3:2 | r:4 | r:1 A3:1 D4:2 | r:4 | r:1 E4:1 A3:2 |', 0, -.05, 'hall', -8, .42)]
    ind = [A('ep', '[A3,D4]:3 r:1 | r:4 | [G3,B3]:3 r:1 | r:4 | [E3,A3]:3 r:1 | r:4 | [D3,A3]:3 r:1 | r:4 |', 8, -.2, 'near', -12, .42)]
    inc = [A('pluck', 'r:4 | r:1 E4:.5 D4:.5 A3:2 | r:4 | r:1 D4:.5 B3:.5 G3:2 | r:4 | r:1 E4:.5 D4:.5 A3:2 | r:4 | r:1 A3:.5 B3:.5 D4:2 |', 5, .3, 'near', -12, .45, ring=.5)]
    inb = [A('bpizz', 'A2:4 | r:4 | G2:4 | r:4 | E2:4 | r:4 | D2:4 | r:4 |', 7, 0, 'near', -14, .42)]
    return G('第三幕・09｜過江的人', 72, 'A 羽（A C 省略，D E G A B）', dict(crossing=(8, dict(sheng=sh, stone=st, cello=vc)), indoor=(8, dict(keys=ind, pluck=inc, low=inb))),
        dict(page=(1, dict(page=[A('stone', 'r:1 A4:3 |', 4, .35, 'hall', -10, .35)])), socket=(1, dict(socket=[A('piano', 'A3:1.5 E4:2.5 |', 7, .1, 'near', -16, .42, ring=1)])),
             end=(2, dict(keys=[A('ep', '[A3,D4]:4 | r:4 |', 7, -.2, 'near', -12, .36)], low=[A('bpizz', 'A2:4 | r:4 |', 6, 0, 'near', -14, .4, ring=1)]))),
        '過江＝intro→crossing；登岸後的室內畫面＝小節線切 indoor；插座出現＝下一拍播 socket 一次', '離開＝end；重看插座不重播 socket（每次進場只一次）',
        intro=(2, dict(sheng=[pad('sheng', 'A2,E3 | A2,E3,A3', 0, -.25, 'plant', -7, .3)])), audition=['intro', 'crossing', 'indoor+socket@4', 'end'],
        notes='笙與石磬共用同一組長和弦；indoor 只用近距離空間，尺度收回到一個房間。')

def g12():
    V = dict(violin1='B4 | A4 | G4 | A4 | B4 | D5 | C5 | B4 | B4 | A4 | G4 | F#4 | G4 | A4 | G4 | F#4', violin2='G4 | F#4 | E4 | F#4 | G4 | G4 | G4 | F#4 | E4 | F#4 | E4 | D4 | E4 | E4 | E4 | E4',
             viola='E4 | D4 | C4 | D4 | D4 | B3 | E4 | D4 | B3 | D4 | C4 | A3 | B3 | C4 | B3 | B3', cello='B3 | A3 | G3 | A3 | B3 | G3 | A3 | A3 | G3 | A3 | G3 | F#3 | G3 | A3 | G3 | A3', bass='E2 | D2 | C2 | D2 | G2 | G2 | A2 | D2 | E2 | D2 | C2 | D2 | E2 | A2 | C2 | B1')
    pn = dict(violin1=.5, violin2=-.5, viola=.25, cello=-.2, bass=0); iv = dict(violin1='vlns', violin2='vlns', viola='viola', cello='celli', bass='bass')
    st = {k: [pad(iv[k], v, 1 if k == 'bass' else 0, pn[k], 'hall', -6, .4)] for k, v in V.items()}
    lamp = [A('felt', 'r:4 | r:4 | r:2 E4:2 | r:4 | r:4 | r:4 | r:3 A3:1 | r:4 | r:4 | r:1 A3:3 | r:4 | r:4 | r:2 B3:2 | r:4 | r:4 | r:4 |', 3, .1, 'near', -12, .36, ring=1)]
    al = dict(st, lamp=lamp)
    return G('幕間｜白潮過境的十八分鐘', 56, 'E 小調', {'zones5': (16, al), 'zones4': (16, sel(al, 'violin2 viola cello bass lamp')), 'zones3': (16, sel(al, 'viola cello bass lamp')), 'zones2': (16, sel(al, 'cello bass lamp')), 'zones1': (16, sel(al, 'cello lamp')), 'zones0': (16, dict(lamp=lamp))},
        dict(page=(1, dict(page=[A('felt', 'r:2 E4:2 |', 6, .1, 'near', -12, .36, ring=1)])), end=(2, dict(strings=[pad('celli', 'E3,B3 | E3,B3', 0, vel=.3)], lamp=[A('felt', 'r:4 | E4:4 |', 3, .1, 'near', -12, .34, ring=2)]))),
        '分區圖每熄一盞，在當下 2 拍內淡出對應分軌：violin1→violin2→viola→bass→cello', '復電時依相反順序淡入；任何層數可無限循環，沒有倒數；離開＝end',
        subset=True, audition=['zones5:8', 'zones3:4', 'zones2:4', 'zones1:4', 'end'], notes='zones4–zones0 只交減層混音循環，分軌共用 zones5。zones* 用的是同一套分軌，只是現成的減層混音；遊戲也可只載入 zones5 分軌自行淡出。最後仍亮著的是一顆毛氈琴音。十八分鐘是劇情尺度，音樂不計時。')

def g13():   # Raven：B08 小提琴長線 D–F–E–C–D→B 的輪廓，降八度、放慢；Iris 以兩個相鄰音接住 B
    rv = [A('violin', 'r:4 | D4:1.5 F4:.5 E4:1.5 C4:.5 | D4:1 B4:3 | r:4 | r:4 | D4:1.5 F4:.5 E4:1.5 C4:.5 | D4:1 B4:3 | r:4 |', 0, .3, 'room', -8, .5)]
    ir = [A('felt', 'r:4 | r:4 | r:4 | r:.5 B4:1 A4:.5 B4:2 | r:4 | r:4 | r:3 A4:1 | B4:1.5 A4:.5 B4:2 |', 1, -.3, vel=.45, ring=.7)]
    ho = [pad('viola', 'D3,A3 | D3,A3 | D3,A3,E4 | D3,A3,E4 | D3,A3 | D3,A3 | D3,A3,E4 | D3,A3,E4', -2, -.1, vel=.36), pad('celli', loopn('D3', 8), -5, vel=.34)]
    lo = [A('bpizz', loopn('D2:3 r:1', 8), 1, 0, vel=.4)]
    e = lambda top: dict(hold=[pad('viola', 'D3,A3,E4 | D3,A3,E4', -2, -.1, vel=.34)], top=top)
    return G('第四幕・10｜第五個簽名', 76, 'D 多利亞', dict(read=(8, dict(raven=rv, iris=ir, hold=ho, low=lo)), undecided=(8, dict(iris=[A('felt', loopn('r:4 | r:1.5 B4:1 A4:1.5 | r:4 | r:4', 2), 0, -.3, vel=.36, ring=1)], hold=ho))),
        dict(page=(1, dict(page=[A('felt', 'r:1 A4:3 |', -1, -.3, vel=.34, ring=1)])), end_public=(2, e([A('violin', 'B4:6 r:2', -2, .3, 'room', -7, .4)])), end_escort=(2, e([A('felt', 'B4:1 A4:1 B4:2 | r:4 |', 0, -.3, vel=.4, ring=3)]))),
        '進入＝intro→read；選項出現＝小節線切 undecided 停候', '公開＝end_public；護送證人＝end_escort。兩者停在同一個和弦 D–A–E–B，不解決',
        intro=(1, dict(low=[A('bpizz', 'D2:4 |', 1, 0, vel=.36)])), audition=['intro', 'read+page@4', 'undecided:4', 'end_public', 'end_escort'], unv='已與 B 組推送的 B08 譜面逐音核對輪廓；兩曲實際銜接未試播。',
        notes='Raven 的六度 D–B 與長線輪廓取自 B08（降八度、減速）；Iris 沿用 H05 的相鄰兩音核對句，改在 A–B。')

def g14():
    be = dict(low=[A('heavy', 'D2:4 | D2:4 | C2:4 | C2:4 | D2:4 | D2:4 | E2:4 | A1:4 |', -2, -.1, vel=.45)], strings=[pad('viola', 'D3,A3 | D3,G3 | E3,G3 | E3,A3 | D3,A3 | D3,G3 | E3,B3 | E3,A3', -2)], pulse=[A('mute', loopn('D2:1.5 D2:2.5@.35', 8), 3, 0, vel=.45), A('arm', loopn('r:1 A3:.5@.3 r:1.5 D4:1@.3', 8), 1, .4, vel=.3)], cello=[A('cello', 'r:4 | r:2 A3:1 G3:1 | E3:3 r:1 | r:4 | r:4 | r:2 D4:1 A3:1 | B3:3 r:1 | r:4 |', 0, -.3, vel=.45)])
    rm = [Part('piano', P('D4:4 | r:4 | r:4 | r:2 A3:2 | r:4 | D4:4 | r:4 | r:4 |', vel=.4), 2, 0, 'near', -99, ring=2)]
    return G('第四幕・11｜房間裡的五分鐘', 72, 'D（無三音）', dict(linked=(8, be), room=(8, dict(one_note=rm))),
        dict(end_airlock=(2, dict(low=[A('heavy', 'D2:2 A1:2 | D2:4 |', 0, 0, vel=.45), A('bass', 'D2:4 | D2:4 |', 0, 0, vel=.4)])), end_leave=(2, dict(low=[A('heavy', 'D2:2 C2:2 | G1:4 |', 0, 0, vel=.45), A('bass', 'D2:4 | G2:4 |', 0, 0, vel=.4)]))),
        '連線中＝intro→linked；斷線瞬間＝當下全部停止（10 ms 防爆音淡出，不接尾音），等一拍後播 room', '保住氣閘＝end_airlock；放棄工場＝end_leave。兩者同長度同音量，只有低音去向不同',
        intro=(1, dict(pulse=[A('mute', 'D2:1.5 D2:2.5@.35 |', 3, 0, vel=.4)])), audition=['intro', 'linked:6', 'room', 'end_airlock', 'end_leave'], events={'斷線': '任意 sample；以 10 ms 線性淡出切斷全部分軌與殘響'}, unv='硬切時機由遊戲執行，試聽檔以 0.2 秒淡接代替。',
        notes='room 的鋼琴完全無殘響、置中、全曲只有 D 與 A。五分鐘是劇情尺度，room 可無限停留。')

def g15():
    sup = [A('heavy', 'r:1 D3:3 | r:1 E2:3 | r:1 C3:3 | r:1 D3:3 | r:1 E2:3 | r:1 B2:3 | r:1 C3:3 | r:1 D3:3 |', -5, 0, vel=.42)]
    pd = H.bed(.32, gain=-10); rn = H.rin(-1); vs = H.vesper(-2); ii = H.iris(-1)
    talk = [Part(p.inst, cut(p.ev, 0, 8) + cut(p.ev, 16, 20), p.gain, p.pan, p.room, p.wet, p.ring) for v in rn.values() for p in v]
    ves = [Part(p.inst, cut(p.ev, 8, 16) + cut(p.ev, 23, 32), p.gain, p.pan, p.room, p.wet, p.ring, dry=p.dry) for p in vs['vesper_near']]
    iri = [Part(p.inst, cut(p.ev, 20, 31), p.gain, p.pan, p.room, p.wet, p.ring) for v in ii.values() for p in v]
    mel = [A('violin', 'r:1 B4:1 D5:.5 B4:1.5 | A4:1 G4:1 E4:2 | r:1 G4:1 B4:.5 A4:1.5 | F#4:3 r:1 | r:1 G4:1 B4:.5 D5:1.5 | D5:1 B4:1 F#4:2 | r:1 G4:1 C5:.5 B4:1.5 | A4:3 r:1 |', -1, -.25, 'room', -8, .5)]
    still = [pad('celli', 'G3,D4 | G3,D4 | G3,D4 | G3,D4', -2, vel=.32), A('flag', 'D6:7 r:9', -8, .4, 'hall', -3, .3, dry=-10)]
    return G('第四幕・12｜換你聽我們的', 72, 'G 大調／E 小調', dict(before=(8, dict(melody=mel, support=sup, bed=pd)), still=(4, dict(still=still)), listen=(8, dict(rin=talk, vesper=ves, iris=iri, support=sup, bed=pd))),
        dict(page=(1, dict(page=[A('ep', 'r:1 D4:3 |', 4, .2, vel=.34)])), end=(2, dict(rin=[A('pluck', 'D4:.5 A4:.5 r:3 | r:4 |', -1, .32, vel=.5, ring=2)], iris=[A('felt', 'r:2 G4:2 | r:4 |', 1, -.25, vel=.4, ring=3)], support=[A('heavy', 'r:1 G2:3 | r:4 |', -5, 0, vel=.4)]))),
        '進入＝intro→before；顯示「別動我」＝1 拍內淡出 before，留 still；下一個顯示允許接入的文字框＝小節線進 listen', 'still 不會自動重啟，只認允許接入的那一框；離開＝end',
        intro=(1, dict(bed=[pad('celli', 'G3,D4', 0, vel=.28)])), audition=['intro', 'before:4', 'still', 'listen', 'end'],
        notes='listen 由 Rin（第 1–2、5 小節）、Vesper（第 3–4、7–8 小節）、Iris（第 6–8 小節）自己的主題帶路，主角的鋼琴不出聲。支撐門的低音永遠晚一拍才進，且低於旋律。')

def g17():
    six = [Part(i, [(b * 4 + (k * 2 / 3 + j * 2) % 4, m, .3, .42 - .03 * k) for b in range(8) for j in range(2)], 2, p) for k, (i, m, p) in enumerate([('marimba', 47, -.6), ('marimba', 54, -.35), ('marimba', 59, -.1), ('marimba', 62, .15), ('marimba', 54, .4), ('marimba', 47, .6)]) if k % 3 != 9]
    a = 'B2:1.5 D3:.5 F#3:2 | r:4 | A2:1.5 D3:.5 E3:2 | r:4 | G2:1.5 B2:.5 D3:2 | r:4 | F#2:1.5 B2:.5 C#3:2 | r:4 |'
    b = 'r:4 | F#3:1.5 E3:.5 D3:2 | r:4 | E3:1.5 D3:.5 A2:2 | r:4 | D3:1.5 C#3:.5 B2:2 | r:4 | C#3:1.5 B2:.5 F#2:2 |'
    va = [A('cello', a, -4, -.5, vel=.55)]; vb = [A('cello', b, -4, .5, vel=.55)]
    ko = [A('vlns', 'r:4 | F#5:4 | r:4 | E5:4 | r:4 | D5:4 | r:4 | C#5:4 |', -16, .1, 'plant', -1, .36, dry=-14, lpf=2600)]
    pd = [pad('viola', 'D3,F#3 | D3,F#3 | D3,A3 | E3,A3 | D3,B3 | D3,B3 | F#3,C#4 | F#3,C#4', -7, vel=.32)]
    hb = [A('bpizz', ' | '.join(f'{r}:4' for r in 'B1 B1 A1 A1 G1 G1 F#1 F#1'.split()), 1, 0, vel=.42)]
    return G('第五幕・14｜不准任何一座城合閘', 72, 'B 小調', dict(six=(8, dict(flames=six, low=hb, pad=pd, chaos=ko)), talk=(8, dict(left=va, right=vb, low=hb, pad=pd, chaos=ko))),
        dict(page=(1, dict(page=[A('marimba', 'r:1 B3:.67 F#4:2.33 |', 0, 0, vel=.36)])), end=(2, dict(left=[A('cello', 'B2:4 | r:4 |', 0, -.5, vel=.42)], right=[A('cello', 'F#3:4 | r:4 |', 0, .5, vel=.42)], chaos=[A('vlns', 'r:2 F#5:4 r:2', -16, .1, 'plant', -1, .3, dry=-14, lpf=2600)]))),
        '六道尾焰畫面＝intro→six；進入對話＝小節線切 talk', '離開＝end；不接 B11 戰鬥曲的起音',
        intro=(1, dict(low=[A('bpizz', 'B1:4 |', 1, 0, vel=.36)])), audition=['intro', 'six', 'talk+page@4', 'end'], notes='六個拍點平均分在三連音格上，退成左右各兩小節、音數與音量相等的兩把大提琴。卡俄斯只有遠處窄頻高弦，乾聲比殘響低 13 dB。72 為 B11（144）的一半，之後切換時拍點對得上。')

def g18():
    ch = 'A2,E3,B3,D4 | A2,E3,B3,D4 | G2,D3,A3,C4 | G2,D3,A3,C4 | D3,A3,E4,G4 | D3,A3,E4,G4 | E3,B3,D4,A4 | E3,A3,B3,D4'
    st = [pad('celli', ' | '.join(','.join(c.split(',')[:2]) for c in ch.split(' | ')), 0, -.1), pad('viola', ' | '.join(','.join(c.split(',')[2:]) for c in ch.split(' | ')), 0, .2)]
    q = [A('ep', 'r:2 E4:1 D4:1 | r:4 | r:2 D4:1 C4:1 | r:4 | r:2 G4:1 E4:1 | r:4 | r:2 A4:1 D4:1 | r:4 |', 0, .25, vel=.36)]
    hv = [A('heavy', 'A2:4 | A2:4 | G2:4 | G2:4 | D3:4 | D3:4 | E2:4 | E2:4 |', -5, -.1, vel=.42)]
    co = [A('flag', 'E6:4 | B5:4 | D6:4 | A5:4 | E6:4 | D6:4 | B5:4 | D6:4 |', -6, .4, 'hall', -3, .36, dry=-9), A('qinharm', 'r:2 A4:2 | r:4 | r:2 D5:2 | r:4 | r:2 A4:2 | r:4 | r:2 B4:2 | r:4 |', -2, .3, 'hall', -6, .34)]
    return G('第五幕・15｜請在這裡簽名', 63, '懸置和聲（A／G／D／E 的 sus，全程無解決）', dict(unsigned=(8, dict(strings=st, keys=q)), cover=(8, dict(strings=st, keys=q, frame_cover=hv)), corona=(8, dict(strings=st, keys=q, corona=co))),
        dict(page=(1, dict(page=[A('felt', 'r:2 D4:2 |', 1, -.25, vel=.32, ring=1)])), exit=(2, dict(strings=[A('celli', '[D3,A3]:8', 0, 0, 'hall', -5, .34, dry=-4)], keys=[A('piano', 'r:4 | D4:4 |', 2, 0, 'near', -14, .36, ring=3)]))),
        '簽名框＝intro→unsigned；選機甲掩護＝cover；選穿過日冕＝corona（小節線切換）', '兩個選項共用 exit；爐門關上的畫面播 exit，尾音結束後接 G19 minute00（無鼓開頭）',
        intro=(1, dict(strings=[pad('celli', 'A2,E3', -1, vel=.3)])), audition=['intro', 'unsigned', 'cover:4', 'corona:4', 'exit'], notes='全首沒有任何鼓或敲擊。簽名前每個和弦都是掛留；exit 才第一次落到只有 D–A 的空五度。')

def g19():
    base = 'D4:1 r:1 A4:1.5 r:.5 | r:4 | D4:1 r:1 G4:1.5 r:.5 | r:4 | E4:1 r:1 B4:1.5 r:.5 | r:4 | D4:1 r:1 A4:2 | r:4 |'
    m0 = [A('arm', base, 5, 0, 'room', -10, .5, wob=0), A('arm', 'r:4 | r:2.5 E4:.5 D4:1 | r:4 | r:2.5 B3:.5 A3:1 | r:4 | r:2.5 G4:.5 E4:1 | r:4 | r:2.5 E4:.5 D4:1 |', 2, .35, 'room', -9, .42)]
    R = 'E2 E2 C2 C2 A2 A2 B1 B1'.split()
    t9 = [A('arm', ' | '.join(' '.join(f'{n}:.5@{.5 if i in (0, 3, 6) else .3}' for i, n in enumerate(c.split())) for c in ['E4 G4 B3 E4 G4 B3 F#4 G4', 'E4 G4 B3 E4 G4 B3 F#4 G4', 'E4 G4 C4 E4 G4 C4 F#4 G4', 'E4 G4 C4 E4 G4 C4 B3 G4', 'E4 A4 C4 E4 A4 C4 G4 A4', 'E4 A4 C4 E4 A4 C4 G4 E4', 'D#4 F#4 B3 D#4 F#4 B3 E4 F#4', 'D#4 F#4 B3 D#4 F#4 B3 E4 D#4']), 1, .1, 'near', -13, .45, wob=0)]
    s9 = [pad('celli', 'E3,B3 | E3,B3 | C3,G3 | C3,G3 | A2,E3 | A2,E3 | B2,F#3 | B2,F#3', -3, -.1, vel=.42), A('viola', 'B3:4 | A3:4 | B3:4 | C4:4 | C4:4 | E4:4 | E4:4 | F#4:4 |', -4, .3, 'room', -8, .42)]
    l9 = [A('bpizz', ' | '.join(f'{r}:1.5 {r}:1.5 {r}:1' for r in R), -3, 0, vel=.5), A('mute', ' | '.join(['E2:1.5@.5 E2:1.5@.35 E2:1@.4'] * 8), -3, 0, 'room', -14, .45)]
    # 河谷燈光：每兩小節多亮一個地方；山口那一盞（F♯）沒有回答
    v = [A('pluck', 'D4:1 A4:.5 B4:.5 r:2 | r:4 | r:4 | r:4 | D4:1 A4:.5 B4:.5 r:2 | r:4 | r:4 | r:4 |', 0, -.35, vel=.5, ring=1), A('clarinet', 'r:4 | r:4 | r:2 D4:1 E4:1 | G4:3 r:1 | r:4 | r:4 | r:2 G4:1 B4:1 | A4:3 r:1 |', -1, .3, 'room', -9, .48), A('flag', 'r:4 | r:4 | r:4 | r:4 | r:4 | D6:3 r:1 | r:4 | B5:3 r:1 |', -7, .5, 'hall', -3, .38, dry=-9)]
    pv = [pad('celli', 'G3,D4 | G3,D4 | E3,G3 | E3,G3 | G3,D4 | E3,G3 | E3,G3 | A3,D4', -3), A('bass', 'G2:4 | E2:4 | C2:4 | C2:4 | G2:4 | E2:4 | C2:4 | D2:4 |', -3, 0, vel=.42)]
    am = [A('arm', 'r:3 D4:1 | r:4 | r:3 E4:1 | r:4 | r:3 D4:1 | r:4 | r:3 E4:1 | r:4 |', -2, .1, 'near', -13, .4, wob=0)]
    return G('終幕｜最後一個值班的人', 72, 'D 五聲→E 小調→G 大調', dict(minute00=(8, dict(arm=m0)), minute09=(8, dict(arm9=t9, strings=s9, low=l9)), minute18=(8, dict(valley=v, pad=pv, arm18=am))),
        dict(page=(1, dict(page=[A('arm', 'r:1 E4:3 |', 2, .2, 'room', -9, .34)])), end=(2, dict(arm=[A('arm', 'D4:1 r:1 A4:2 | r:4 |', 1, 0, 'room', -9, .42, wob=0)], pad=[pad('celli', 'D3,A3 | D3,A3', -4, vel=.28)]))),
        '劇情時間標示第零／第九／第十八分鐘出現＝小節線切對應循環；翻頁＝' + PAGE, '三段各自可無限循環，不會自己前進；離開＝end 或接 G20',
        audition=['minute00+page@4', 'minute09', 'minute18', 'end'], notes='minute00 只有機械臂音色、無鼓，可直接接 G18 的 exit。minute09 拍速不變，只把分割加密一倍、音域收窄。minute18 的動機停在 D–A–B，山口的 F♯ 留白；和弦也避開 F♯。')

def g20():
    fr = [A('clarinet', 'r:4 | r:2 D4:1 A4:1 | B4:3 r:1 | r:4 | r:4 | r:2 G4:1 A4:1 | E4:3 r:1 | r:4 |', -2, .5, 'plant', -2, .45, dry=-9), A('horn', 'r:4 | r:4 | r:4 | r:2 D4:1 F#4:1 | r:4 | r:4 | r:4 | r:2 A3:1 D4:1 |', -4, -.5, 'plant', -2, .4, dry=-9)]
    # 五部合唱式配器（純器樂），第五聲部的旋律空著
    S = dict(v1=('viola', 'D4:4 | D4:4 | E4:4 | D4:4 | G4:4 | F#4:4 | E4:4 | D4:4 |', .25), v2=('viola', 'B3:4 | B3:4 | B3:4 | A3:4 | B3:4 | A3:4 | B3:4 | A3:4 |', -.3), v3=('celli', 'G3:4 | G3:4 | G3:4 | F#3:4 | E3:4 | D3:4 | E3:4 | F#3:4 |', -.1), v4=('bass', 'G2:4 | E2:4 | C2:4 | D2:4 | E2:4 | B1:4 | C2:4 | D2:4 |', 0))
    four = [A(i, s, 0, p, 'hall', -6, .4, dry=-4) for i, s, p in S.values()]
    seat = 'r:1 D4:.5 A4:.5 B4:2 | r:4 | r:1 E4:.5 G4:.5 B4:2 | r:2 A4:2 | r:1 G4:.5 B4:.5 D5:2 | r:2 F#4:2 | r:1 E4:.5 G4:.5 B4:2 | A4:3 r:1 |'
    fifth = [A('horn', seat, 1, .1, 'room', -10, .5)]
    kn = [A('pluck', ' | '.join(f'{r}:1 r:3' for r in 'G3 E3 E3 D3 E3 D3 E3 D3'.split()), -2, -.4, vel=.42, ring=1)]
    return G('終幕續｜回程的空位', 72, 'G 大調／E 小調', dict(far=(8, dict(far=fr, four=four)), empty_seat=(8, dict(four=four, pluck=kn)), relieved=(8, dict(four=four, pluck=kn, fifth=fifth))),
        dict(page=(1, dict(page=[A('ep', 'r:1 D4:3 |', 4, .2, vel=.34)])), end=(2, dict(four=[pad('viola', 'B3,D4 | B3,D4', 0, vel=.32), pad('celli', 'G2,G3 | G2,G3', 0, vel=.32)], fifth=[A('horn', 'r:1 D4:3 | r:4 |', -1, .1, 'room', -10, .36)]))),
        '第二十一分鐘的標示出現＝far；回程座位畫面＝empty_seat；舊友接班的文字框＝小節線切 relieved', '離開＝end；empty_seat 可無限停留',
        audition=['far', 'empty_seat', 'relieved+page@3', 'end'], notes='empty_seat 的四個聲部刻意在正中央留出第五聲部的音區與節奏；relieved 用同一段法國號旋律把它填實。')

def g22():
    bx = [Part('box', H.BX, -1, -.18, 'room', -11, wob=0), Part('bpizz', H.BB, 1, .1, 'room', -15, ring=.25, wob=0)]
    # 完整句：五人各拿自己的部分，每 8 小節說一次
    hero = [A('piano', 'D4:1 r:3 | r:4 | E3:1 A3:1 r:1 D4:1 | r:4 | G3:1 D4:1 r:2 | r:4 | r:2 E4:1 D4:1 | D3:1 A3:3 |', 0, -.12, vel=.48, ring=.7)]
    rin = [A('pluck', 'r:1 A4:.5 r:2.5 | r:4 | r:4 | r:2 F#4:.5 A4:1.5 | r:4 | r:2 D4:.5 F#4:1.5 | r:4 | r:4 |', 0, .4, vel=.5, ring=.7)]
    ves = [A('clarinet', 'r:1.5 B4:.5 r:2 | r:1 G4:1 E4:2 | r:4 | r:4 | r:1 B4:1 G4:2 | r:4 | r:1 E4:1 G4:2 | r:4 |', 0, -.35, vel=.5)]
    iri = [A('felt', 'r:2 F#4:2 | r:4 | r:2 G4:.5 F#4:.5 G4:1 | r:4 | r:4 | r:2 F#4:2 | r:4 | r:1 G4:1 F#4:2 |', 2, .3, vel=.48, ring=.8)]
    pd = H.bed(.32, gain=-10)
    return G('尾聲｜今天睡過頭了', 72, 'G 大調', dict(awake=(8, dict(bastion=bx, hero=hero, rin=rin, vesper=ves, iris=iri, bed=pd))),
        dict(knock=(1, dict(bastion=[Part('box', P('D3:1 G3:3 |', vel=.55), 0, -.18, 'near', -12, wob=0)])), page=(1, dict(page=[A('marimba', 'r:1 D4:1 A4:2 |', 0, .2, vel=.38)])),
             end_order=(1, dict(tail=[A('piano', 'D3:.5 A3:.5 D4:3 |', 0, -.12, vel=.45, ring=2), A('bpizz', 'G2:4 |', 1, .1, vel=.45, ring=1)])), end_alarm=(1, dict(tail=[A('box', 'D3:1 r:3 |', 0, -.18, 'near', -12, .5), A('ep', 'r:1 [G3,D4]:3 |', 0, -.2, vel=.36, ring=1)]))),
        '黑畫面先保持無聲；Bastion 敲床頭的畫面＝knock（起音就在 sample 0，準拍）；下一次翻頁＝awake', '接單＝end_order；關掉鬧鐘＝end_alarm；兩者各 1 小節短尾，之後回日常經營',
        audition=['knock', 'awake+page@4', 'awake:4', 'end_order', 'end_alarm'], notes='awake 第 1 小節由主角 D、Rin A、Vesper B、Iris F♯ 依序接出完整句，Bastion 的木箱零延遲落在拍點；這是 G 組唯一說完的一次動機。黑畫面空白由遊戲控制長度，不含在音檔裡。')
# ---- 與 A 組對齊：72 BPM、G 大調，和弦鐘 Gadd9｜D/F♯｜Em7｜Cmaj7 各兩小節（依 claude/music-a-i 的 SPEC_上游規格.md）
def aclock(inst='celli', g=-3, vel=.34, pan=0., **k): return pad(inst, 'G3,D4 | G3,D4 | F#3,D4 | F#3,D4 | E3,D4 | E3,D4 | E3,B3 | E3,B3', g, pan, vel=vel, **k)

def g01():
    # 第 2、6 小節第 1.5 拍（A01 敲床頭的位置）前後一整拍沒有任何起音，留給可再次出現的敲擊
    pn = [A('piano', 'D4:2.5 r:1.5 | r:2.5 A3:1.5 | D4:3 r:1 | r:2 E4:1 D4:1 | B3:2.5 r:1.5 | r:2.5 G4:1.5 | E4:3 r:1 | r:2 D4:2 |', 0, -.15, 'near', -13, .42, ring=.8)]
    wd = [A('marimba', 'r:4 | r:3 E4:.5 G4:.5 | r:4 | r:3 D4:1 | r:4 | r:3 G4:.5 E4:.5 | r:4 | r:3.5 B3:.5 |', -4, .3, vel=.36)]
    return G('序章｜天還沒亮（A01 同步版）', 72, 'G 大調', dict(read=(8, dict(piano=pn, wood=wd, low=[A('celli', '[G3,D4]:8 | [F#3,D4]:8 | [E3,D4]:8 | [E3,B3]:8 |', -8, 0, 'hall', -6, .34, dry=-4)]))),
        dict(first_piano=(1, dict(piano=[A('piano', 'D3:1 A3:3 |', 0, -.15, 'near', -13, .42, ring=1.5)])), page=(1, dict(page=[A('marimba', 'r:3 D4:1 |', -5, .3, vel=.34)])),
             skip_to_A02=(1, dict(piano=[A('piano', '[G2,D3]:2 [D3,A3]:2 |', -4, -.15, 'near', -13, .4, ring=.3)], low=[A('bpizz', 'r:2 D2:2 |', 1, 0, vel=.42)]))),
        '黑畫面與四個「來活了！」文字框：全靜音；玩家關閉第一個文字框＝first_piano，下一小節線接 read；翻頁＝' + PAGE, '任何時刻跳過＝skip_to_A02（剛好 160000 samples 一小節），結束點就是 A02 的 sample 0；完整演出改播 A01 原檔',
        audition=['first_piano', 'read+page@3', 'read:4', 'skip_to_A02'], events={'A01 敲床頭（現場音效）': 'A01 sample 180000', 'A01 木琴接話': '240000', 'A01 「……接了」確認': '800000', 'A01 交給 A02': '1120000', '本曲留給再次敲擊的空拍': 'read 第 2、6 小節第 1.5 拍＝sample 180000、820000'},
        notes='沒有重做 A01：正片的木琴與電鋼琴請直接用 A01 檔案，本項只交閱讀循環、第一顆鋼琴與跳接。空拍位置與 A01 敲擊點同在第 2 小節第 1.5 拍。')

def g02():
    hu = [A('piano', 'G3:1 r:1 B3:1 D4:1 | r:4 | F#3:1 r:1 A3:1 D4:1 | r:4 | E3:1 r:1 G3:1 D4:1 | r:4 | E3:1 r:1 B3:1 D4:1 | r:4 |', 0, -.2, 'near', -14, .45, ring=.8)]
    st = 'r:4 | G2:1 r:1 B2:1 D3:1 | r:4 | F#2:1 r:1 A2:1 D3:1 | r:4 | E2:1 r:1 G2:1 D3:1 | r:4 | E2:1 r:1 B2:1 D3:1 |'
    lo = [A('cello', st, -1, .2, 'room', -10, .45)]
    ri = [A('heavy', 'G1:4 | D2:4 | F#1:4 | D2:4 | E1:4 | B1:4 | C2:4 | G2:4 |', -8, .05, 'room', -11, .46)]
    fa = [A('flag', 'r:4 | r:2 D6:2 | r:4 | r:2 A5:2 | r:4 | r:2 B5:2 | r:4 | r:2 D6:2 |', -9, .45, 'hall', -4, .32, dry=-9)]
    return G('序章續｜同一個人，兩種高度', 72, 'G 大調', dict(human_height=(8, dict(piano=hu, low_string=lo)), machine_height=(8, dict(piano=hu, low_string=lo, rising_low=ri, far=fa, pad=[aclock(g=-10)]))),
        dict(page=(1, dict(page=[A('piano', 'r:2 D4:2 |', 0, -.2, 'near', -14, .34, ring=1)])), to_A07=(2, dict(piano=[A('piano', 'G3:1 r:1 D4:2 | r:4 |', 0, -.2, 'near', -14, .4, ring=2)], low=[A('bass', 'G1:4 | D2:4 |', 0, 0, vel=.42)]))),
        '踏上樓梯＝intro→human_height；鏡頭換到機體高度的那一格＝小節線切 machine_height（低音此時才升起）', '連線準備＝to_A07，兩小節後接 A07 的 A 版第 1 小節；跳過也用同一段',
        intro=(1, dict(piano=[A('piano', 'G3:1 r:3 |', 0, -.2, 'near', -14, .4, ring=1)])), audition=['intro', 'human_height+page@3', 'machine_height', 'to_A07'], events={'接 A07': 'to_A07 第 320000 sample＝A07 sample 0；尾音只含 G–D 五度，與 A07 seam 相同定音'},
        notes='同一級樓梯：鋼琴先在近處彈一次，下一小節低弦低八度彈同一句。和弦走法與 A02／A07 逐小節相同。')

def g04():
    R = [('G3', 'D4')] * 2 + [('A3', 'D4')] * 2 + [('G3', 'B3')] * 2 + [('G3', 'E4')] * 2
    # A02 rhythm_recycle 的齒距（奇／偶小節）與每四小節缺口，直接沿用以便無縫交接
    teeth = ' | '.join((f'{a}:.25 r:.5 {a}:.25@.32 r:3' if (i + 1) % 4 == 0 else f'{a}:.25 r:.5 {a}:.25@.32 r:.5 {b}:.25@.42 r:.25 {a}:.25@.38 r:.5 {a}:.25@.28 r:.5 {b}:.25@.32 r:.25' if i % 2 == 0 else f'r:.5 {a}:.25@.32 r:.75 {b}:.25@.42 r:.25 {a}:.25 r:.75 {a}:.25@.28 r:.75') for i, (a, b) in enumerate(R))
    key = [A('arm', 'G4:.5 D5:1.5 r:2 | r:4 | r:4 | A4:.5 D5:1.5 r:2 | r:4 | r:4 | G4:.5 B4:1.5 r:2 | r:4 |', 0, .3, 'plant', -8, .42, wob=.003)]
    kr = [A('arm', ' | '.join('r:4' if (i + 1) % 4 == 0 else f'{a}:.5@.4 r:1.5 {b}:.5@.3 r:1.5' for i, (a, b) in enumerate(R)), 0, .3, 'plant', -9, .4, tr=12, wob=.003)]
    ce = [A('bpizz', 'G2:4 | r:2 D2:2 | F#2:4 | r:2 D2:2 | E2:4 | r:2 B1:2 | C2:4 | r:2 G2:2 |', 1, 0, vel=.45)]
    ep = [A('ep', 'r:4 | r:2 A4:.5 G4:1.5 | r:4 | r:1 E4:1 D4:2 | r:4 | r:2 G4:.5 D4:1.5 | r:4 | r:1 D4:1 B3:2 |', 1, -.25, vel=.4)]
    pd = [aclock(g=-6)]
    lg = [A('bclar', ' | '.join(f'{a}:3.5 r:.5 | {b}:3.2 r:.8' for a, b in [('D3', 'B3'), ('D3', 'A3'), ('E3', 'G3'), ('E3', 'G3')]), -6, -.4, vel=.45)]
    return G('第一幕・02｜地下二樓的鑰匙', 72, 'G 大調', dict(empty_hall=(8, dict(key=key, centre=ce, ep=ep, pad=pd)), dismantle=(8, dict(key=kr, teeth=[A('short', teeth + ' |', 0, -.42, 'room', -11, .46)], centre=ce, ep=ep, pad=pd)), supply=(8, dict(key=kr, long_air=lg, centre=ce, ep=ep, pad=pd))),
        dict(page=(1, dict(page=[A('pluck', 'r:1 D4:3 |', -1, .25, vel=.4, ring=1)])), end=(1, dict(key=[A('arm', 'G4:.5 D5:1.5 r:2 |', 0, .3, 'plant', -8, .36)], centre=[A('bpizz', 'G2:2 D2:2 |', 1, 0, vel=.42, ring=1)]))),
        '進入空工場＝intro→empty_hall；停在拆泵＝dismantle；停在供水＝supply；於任何小節線互換', '確認後播 end（1 小節），結束點＝A02 sample 0：拆泵接 rhythm_recycle，供水接 rhythm_repair',
        intro=(2, dict(key=[A('arm', 'G4:.5 D5:3.5 | r:4 |', 0, .3, 'plant', -7, .42)])), audition=['intro', 'empty_hall+page@2', 'dismantle', 'supply:4', 'end'], events={'接 A02': 'end 第 160000 sample＝A02 sample 0'},
        notes='兩個選項共用同一條 centre 低音、和弦與鑰匙聲。dismantle 的齒距與 supply 的長氣音高沿用 A02 兩條節奏軌的譜面，方便直接換手。')

def g16():
    wood = [A('marimba', 'r:2.5 D4:1.5 | r:4 | r:2.5 A3:1.5 | r:4 | r:2.5 B3:1.5 | r:4 | r:2.5 E4:.5 D4:1 | r:4 |', 1, -.1, 'near', -14, .36)]
    ep = [A('ep', '[G3,B3]:3 r:1 | r:1 D4:1 A4:2 | [F#3,A3]:3 r:1 | r:1 F#4:1 E4:2 | [E3,G3]:3 r:1 | r:1 B3:1 G4:2 | [E3,G3]:3 r:1 | r:1 D4:1 B3:2 |', 0, -.16, 'near', -13, .42)]
    lift = [A('bass', 'G1:4 | D2:4 | D2:4 | F#1:4 | E1:4 | B1:4 | C2:4 | G1:4 |', 0, .05, vel=.44), A('flag', 'r:4 | D6:4 | r:4 | A5:4 | r:4 | B5:4 | r:4 | G5:4 |', -10, .55, 'hall', -4, .32, dry=-9)]
    wind = [A('clarinet', 'B4:3 r:1 | r:4 | r:4 | r:2 D4:1 F#4:1 | G4:3 r:1 | r:4 | r:4 | r:2 G4:1 A4:1 |', -2, .35, vel=.42), A('bclar', 'r:4 | r:1 D3:1 G3:2 | A3:3 r:1 | r:4 | r:4 | r:1 E3:1 B3:2 | G3:3 r:1 | r:4 |', -2, -.45, vel=.42)]
    drum = [A('mute', ' | '.join(f'{r}:2 {r}:2@.32' for r in 'G2 G2 F#2 F#2 E2 E2 C3 C3'.split()), 3, 0, vel=.44), A('horn', 'r:4 | r:2 D4:2 | D4:4 | r:4 | r:4 | r:2 B3:2 | G3:4 | r:4 |', -4, .2, 'hall', -10, .4)]
    road = [A('pluck', 'G3:.5 D4:.5 r:3 | r:2 G3:.5 D4:.5 r:1 | A3:.5 D4:.5 r:3 | r:2 A3:.5 D4:.5 r:1 | G3:.5 B3:.5 r:3 | r:2 G3:.5 B3:.5 r:1 | G3:.5 E4:.5 r:3 | r:2 G3:.5 E4:.5 r:1 |', 0, -.6, vel=.44, ring=.6), A('vlns', 'D5:4 | B4:4 | A4:4 | A4:4 | G4:4 | B4:4 | B4:4 | G4:4 |', -6, .1, 'hall', -7, .36)]
    al = dict(ward_wood=wood, tier1_core=ep, tier2_lift=lift, tier3_winds=wind, tier4_drum_horn=drum, tier5_roads=road)
    ks = list(al); lp = {f'tiers{n}': (8, {k: al[k] for k in ks[:n + 1]}) for n in (5, 4, 3, 2, 1, 0)}
    lp['loan'] = (8, dict(ward_wood=wood, tier1_core=ep, far_answer=[A('horn', 'r:4 | r:4 | r:1 A3:1 D4:2 | r:4 | r:4 | r:4 | r:1 G3:1 E4:2 | r:4 |', -8, .55, 'plant', -3, .42, dry=-10, lpf=1500), A('pluck', 'r:4 | r:4 | r:4 | r:2 D4:.5 A3:1.5 | r:4 | r:4 | r:4 | r:2 G3:.5 B3:1.5 |', -5, -.6, 'plant', -5, .4, dry=-8)]))
    return G('第五幕・13｜把工廠拆給他們', 72, 'G 大調', lp,
        dict(page=(1, dict(page=[A('ep', 'r:2 D4:2 |', 3, -.16, 'near', -13, .34)])), end=(2, dict(ward_wood=[A('marimba', 'r:2.5 D4:1.5 | r:2.5 D4:1.5 |', 1, -.1, 'near', -14, .32)]))),
        '每拆走一區＝在小節線撤掉最外層：tiers5→4→3→2→1→0；借備品選項＝loan', '選項未確認可停在任何層；離開＝end，最後只剩 ward_wood',
        subset=True, audition=['tiers5', 'tiers4:2', 'tiers3:2', 'tiers2:2', 'tiers1:4', 'tiers0:4', 'loan', 'end'], events={'接 A 組分軌': '同一和弦鐘；A06 32 小節長，本曲 8 小節循環可在任一 8 小節界對齊'},
        unv='與 A 組基地實際分軌的合奏尚未混音驗證（A 組 WAV 不在 git）。',
        notes='五層是可獨立播放的室內編制，對應 A02→A06 的角色順序。若遊戲當下正在播 A 組基地循環，改用 A 組分軌倒序撤除：INC06（換回 core＋INC03–05）→ INC05 → INC04 → INC03 → core，並疊上本曲的 ward_wood。ward_wood 在每一層都在。tiers4–0 只交混音循環，分軌共用 tiers5；loan 的 far_answer 分軌另交。')

def g21():
    ch = [pad('celli', 'D3,A3 | G2,D3 | D3,A3 | A2,E3 | D3,A3 | G2,D3 | A2,E3 | D3,A3', -5, vel=.36)]
    a = [A('ep', 'r:1 A3:1 D4:2 | r:4 | r:1 A3:1 E4:2 | r:4 | r:1 D4:1 A4:2 | r:4 | r:1 E4:1 D4:2 | r:4 |', 0, -.2, vel=.4)]
    b = [A('pluck', 'r:4 | r:2 D4:.5 G4:1.5 | r:4 | r:2 E4:.5 A3:1.5 | r:4 | r:2 G4:.5 D4:1.5 | r:4 | r:2 A3:.5 D4:1.5 |', 0, .35, vel=.42, ring=.8)]
    return G('戰後｜三種可以繼續玩的結局（共用選擇畫面）', 76, 'D／A 五度（無三音，三個出口都到得了）', dict(choose=(8, dict(keys=a, pluck=b, low=ch))),
        dict(page=(1, dict(page=[A('ep', 'r:2 D4:2 |', 2, -.2, vel=.34)])), hand_over=(1, dict(low=[A('celli', '[D3,A3]:4', -5, 0, 'hall', -6, .34, dry=-4)]))),
        '結局選擇畫面＝intro→choose', '選定後播 hand_over，尾音裡起播 G21_T08（守城）、G21_T06（分燈）或 G21_T07（再跑一趟）的 main',
        intro=(1, dict(low=[pad('celli', 'D3,A3', -1, vel=.3)])), audition=['intro', 'choose+page@3', 'hand_over'], notes='低音只給 D／A／G／E，沒有大小三度，不預告哪個結局。')
def _exit(k, title, bpm, key, loop, to, trig, note, bar=4, meter='4/4', intro=None, bars=8):
    d = G(f'戰後｜{title}', bpm, key, dict(read=(bars, loop)), {f'to_{k}': (2, to)}, trig, f'日常經營開始＝to_{k}，第 2 小節末（見事件位置）接 {k} 的 sample 0', bar=bar, meter=meter, notes=note + ' 三個出口同響度、同樣三個聲部、同樣的收尾長度（2 小節），沒有高低之分。', audition=['read', 'read', f'to_{k}'])
    d['events'] = {f'接 {k}': f'to_{k} 第 {round(2 * bar * 60 * 48000 / bpm)} sample＝{k} sample 0'}; d['unv'] = f'待與上游對齊：{k} 尚未推送到 git，拍速、拍號、調性與搖擺取自 T 組工作紀錄中的譜面標註，實際銜接待其定稿後試接。'; return d
def g21t08():
    lo = dict(piano=[A('piano', 'D4:1 A4:.5 B4:2.5 | r:4 | r:1 E4:1 D4:2 | r:4 | D4:1 F#4:1 A4:2 | r:4 | r:1 G4:1 E4:2 | r:4 |', 0, -.15, vel=.45, ring=1)], horn=[A('horn', 'r:4 | r:2 D4:1 F#4:1 | G4:3 r:1 | r:2 E4:2 | r:4 | r:2 B3:1 D4:1 | E4:3 r:1 | r:2 A3:2 |', -2, .3, 'hall', -9, .44)], low=[pad('celli', 'D3,F#3 | B2,F#3 | G2,D3 | A2,E3 | D3,A3 | B2,F#3 | E3,G3 | A2,E3', -4)])
    return _exit('T08', '守城', 76, 'D 大調', lo, dict(piano=[A('piano', 'r:2 D4:2 | F#4:4 |', 0, -.15, vel=.4, ring=1.5)], horn=[A('horn', 'A3:4 | r:4 |', -3, .3, 'hall', -9, .36)], low=[pad('celli', 'G2,D3 | D3,A3', 0, vel=.32)]), '守城結局文字框', '動機停在 B，最後那顆 F♯ 由 to_T08 的近距離琴鍵補上，對應 T08 的寫法。')
def g21t06():
    sw = lambda i, s, g, p, v=.45, **k: Part(i, swing(P(s, vel=v)), g, p, **k)
    lo = dict(ep=[sw('ep', 'Bb3:1 F4:.5 G4:1.5 r:1 | r:4 | r:.5 C4:.5 Eb4:1 D4:1 r:1 | r:4 | F4:1 D4:.5 C4:1.5 r:1 | r:4 | r:.5 Bb3:.5 D4:1 C4:1 r:1 | r:4 |', 0, -.2, .44)], bclar=[sw('bclar', 'r:4 | r:1 D3:.5 F3:1.5 r:1 | r:4 | r:1 Eb3:.5 C3:1.5 r:1 | r:4 | r:1 F3:.5 D3:1.5 r:1 | r:4 | r:1 A2:.5 C3:1.5 r:1 |', 0, .35, .46)], bass=[sw('bpizz', ' | '.join(f'{a}:1.5 {b}:.5 {a}:1 r:1' for a, b in [('Bb1', 'F2'), ('G1', 'D2'), ('C2', 'G1'), ('F1', 'C2')] * 2), 1, 0, .46), pad('viola', 'D3,F3 | D3,G3 | Eb3,G3 | Eb3,A3 | D3,F3 | D3,G3 | Eb3,G3 | C3,F3', -6, vel=.32)])
    return _exit('T06', '分燈', 96, 'B♭ 大調', lo, dict(ep=[sw('ep', '[D4,F4]:2 r:2 | r:4 |', 0, -.2, .4)], bclar=[sw('bclar', 'r:2 C3:.5 D3:1.5 | r:4 |', 0, .35, .4)], bass=[A('bpizz', 'Bb1:3 r:1 | F1:3 r:1 |', 1, 0, vel=.42)]), '分燈結局文字框', '反拍 58%，旋律每小節最後一拍留白等別的聚落回答；搖擺比例與 T06 相同（T06 本身是每四小節留一拍）。')
def g21t07():
    P.bar = 3
    try:
        lo = dict(violin=[A('violin', 'A4:3 | E5:3 | F#5:2 E5:1 | C5:3 | r:3 | r:3 | B4:3 | D5:2 B4:1 | A4:3 | G4:3 | F#4:2 G4:1 | A4:3 | r:3 | r:3 | E4:3 | G4:3 |', -3, .25, 'room', -9, .48)],
            guitar=[A('pluck', ' | '.join(f'{a}:.5 {b}:.5 {c}:.5 {b}:.5 {c}:.5 {b}:.5' for a, b, c in [('A2', 'E3', 'C4'), ('A2', 'E3', 'C4'), ('D3', 'A3', 'F#4'), ('D3', 'A3', 'F#4'), ('G2', 'D3', 'B3'), ('G2', 'D3', 'B3'), ('E3', 'B3', 'E4'), ('E3', 'B3', 'D4')] * 2), -2, -.35, vel=.42)],
            accordion=[pad('accord', 'A3,E4 | A3,E4 | A3,D4 | A3,D4 | B3,D4 | B3,D4 | G3,B3 | G3,B3 | A3,E4 | A3,E4 | A3,D4 | A3,D4 | B3,D4 | B3,D4 | G3,B3 | G3,B3', -5, .1, 'room', -8, .36, d=3), A('bpizz', ' | '.join(f'{r}:2 {r}:1@.3' for r in 'A2 A2 D2 D2 G2 G2 E2 E2'.split() * 2), 0, 0, vel=.44)])
        return _exit('T07', '再跑一趟', 126, 'A 多利亞', lo, dict(violin=[A('violin', 'E5:3 | r:3 |', -3, .25, 'room', -9, .4)], guitar=[A('pluck', 'A2:.5 E3:.5 C4:2 | A2:3 |', -2, -.35, vel=.4, ring=1)], accordion=[pad('accord', 'A3,E4 | A3,E4', -5, .1, 'room', -8, .32, d=3)]), '再跑一趟結局文字框', '小提琴句以六拍為單位，車輪弱拍落在第 3 拍，與 T07 相同。', bar=3, meter='3/4', bars=16)
    finally: P.bar = 4
PIECES = {f'G{int(k[1:]):02}': v for k, v in list(globals().items()) if len(k) == 3 and k[0] == 'g' and k[1:].isdigit()}
PIECES |= dict(G21_T06=g21t06, G21_T07=g21t07, G21_T08=g21t08)
PIECES = dict(sorted(PIECES.items()))
