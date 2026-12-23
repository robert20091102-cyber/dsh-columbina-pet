"""python build.py <Room|Seal|D|C|B|B2|A|Curtain> … ：從空場景重建各件 GLB 與 src/*.blend。"""
import sys; from mailkit import *
F = {"id": "mail", "name": "斷郵高架・風廊轉運庭", "size": [50, 44], "cut": 6, "p": [25, 37], "out": [10, 35], "obj": [[9, 18], [41, 27]], "e": [[25, 10]], "wall": [[5, 22, 5, 4], [40, 15, 5, 4]], "low": [[14, 12, 4, 2], [32, 30, 4, 2]], "air": [[15, 19], [34, 21], [25, 28]]}
def near(x, z, r): return np.hypot(np.maximum(np.maximum(r[0] - x, x - r[0] - r[2]), 0), np.maximum(np.maximum(r[1] - z, z - r[1] - r[3]), 0))
def lift(g, r, num='n03'):
    """郵袋升降櫃 5×4×3.2：四面都有用途，格架裡是郵袋、側面是鏈條與操作盤。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); H = 3.2; g.box((0, 0, 0), (w, .2, d), COD, .04); g.box((.02, .19, .02), (w - .02, .26, d - .02), YEL, .012); g.box((0, 2.92, 0), (w, H, d), TEA, .04); [g.box((a, .25, b), (a + .26, 2.93, b + .26), TEA, .025) for a in (.01, w - .27) for b in (.01, d - .27)]; g.box((.3, .25, .34), (w - .3, 2.93, d - .34), 'Paint#4b6469', 0, 'bt')
    for s, zz, f in ((1, d, 's'), (-1, 0, 'n')):   # 長邊：三格，中間升降口、兩側格架
        q = lambda k: zz - s * k
        for i, (a, b) in enumerate(((.3, 1.62), (1.74, 3.26), (3.38, 4.7))):
            if i == 1:
                g.box((a, .3, q(.3)), (b, 2.86, q(.2)), CRM, .02); g.box((a + .12, .42, q(.22)), (b - .12, 1.5, q(.12)), OLD, .02); [g.box((a + .12, .5 + k * .2, q(.13)), (b - .12, .56 + k * .2, q(.1)), ALU, .01) for k in range(5)]; g.box((a + .3, 1.02, q(.12)), (b - .3, 1.12, q(.05)), INK, .015); g.decal('chip', ((a + b) / 2, 1.02, q(.115)), .7, .4, 'Decal#ffffff', f, .012); g.box((a + .1, 1.62, q(.22)), (b - .1, 2.5, q(.17)), INK, .0); g.decal(num, ((a + b) / 2, 2.05, q(.168)), .95, .6, 'Decal#e6dfc9', f); g.decal('lift', ((a + b) / 2, 3.06, q(0)), 1.3, .24, 'Decal#e9e4d2', f)
            else:
                g.box((a, .3, q(.32)), (b, 2.88, q(.28)), IDK, 0); [g.box((a, y, q(.3)), (b, y + .06, q(.03)), ALU, .01) for y in (.34, 1.14, 1.94)]; [g.box((a, y + .26, q(.06)), (b, y + .3, q(.03)), ALL, .008) for y in (.34, 1.14, 1.94)]; r_ = np.random.default_rng(i + (s > 0) * 5)
                for y in (.4, 1.2, 2.0):
                    for k in range(3):
                        if r_.random() < .82: mailbag(g, a + .24 + k * .42, y, q(.2 - .0), .56 + .1 * r_.random(), int(r_.random() * 99), BAG if r_.random() > .3 else BGD) if False else g.rbox((a + .05 + k * .43, y, q(.27)), (a + .43 + k * .43, y + .42 + .2 * r_.random(), q(.075)), .07, BAG if r_.random() > .35 else BGD, 'y', .05, 2)
    for s, xx, f in ((1, w, 'e'), (-1, 0, 'w')):   # 短邊：檢修門、鏈輪護罩、配電
        q = lambda k: xx - s * k; g.box((q(.3), .3, .3), (q(.16), 2.88, d - .3), OLD if s > 0 else CRM, .02); g.box((q(.18), .45, .45), (q(.1), 2.7, 1.55), TEA, .02); g.box((q(.1), 1.25, 1.36), (q(.05), 1.6, 1.42), YEL, .01); g.box((q(.18), 1.5, 1.85), (q(.06), 2.6, 2.7), CRM, .025); g.box((q(.18), .45, 1.85), (q(.08), 1.35, d - .45), ALU, .02); [g.box((q(.09), .58 + k * .16, 1.98), (q(.06), .64 + k * .16, d - .58), INK, 0) for k in range(5)]; [g.lathe((q(.065), 2.35, 2.05 + k * .2), (s, 0, 0), [(0, .05), (.03, .05), (.04, .035)], (YEL, 'Paint#5d8a78', CRM)[k], 10, (False, True)) for k in range(3)]; g.decal('duty' if s > 0 else 'w', (q(.06), 1.88, 2.27), .62, .42 if s > 0 else .19, 'Decal#ffffff' if s > 0 else 'Decal#38565b', f); g.pipe([(q(.12), 2.9, 3.0), (q(.12), 1.9, 3.0), (q(.12), 1.9, 3.45), (q(.12), .3, 3.45)], .04, YEL, 8); g.decal('streak', (q(.155), 2.4, 3.2), .9, .8, 'Decal#ffffff', f)
    g.pop()
def stopbox(g, r):
    """車輪止動箱 4×2×0.95：斜面吃過輪胎，頂上放兩塊楔木。"""
    x, z, w, d = r; g.push(tr(x, 0, z)); g.box((0, 0, 0), (w, .18, d), COD, .04); g.box((.08, .17, .08), (w - .08, .72, d - .08), TEA, .02); g.box((0, .7, 0), (w, .86, d), YEL, .035); g.box((.06, .85, .06), (w - .06, .95, d - .06), RUB, .03)
    for s, zz, f in ((1, d, 's'), (-1, 0, 'n')): q = lambda k: zz - s * k; [g.box((.28 + i * 1.22, .24, q(.1)), (1.32 + i * 1.22, .66, q(.03)), 'Paint#456469', .02) for i in range(3)]; [g.box((.62 + i * 1.22, .42, q(.04)), (.98 + i * 1.22, .47, q(.0)), ALL, .01) for i in range(3)]; g.decal('hazard', (w / 2, .78, zz), 3.6, .14, 'Decal#ffffff', f); g.decal('chip2', (1.6, .5, q(.03)), .4, .3, 'Decal#ffffff', f)
    for s, xx, f in ((1, w, 'e'), (-1, 0, 'w')): g.box((xx - s * .1, .24, .3), (xx - s * .02, .66, d - .3), 'Paint#456469', .02); g.decal('stop', (xx - s * .02, .45, d / 2), .36, .36, 'Decal#e6dfc9', f)
    g.pop()
def room():
    p = Piece(__file__, 'mail', 'Room', F['size'], F['name'], groups=('Floor', 'Shell', 'Cover', 'Exterior', 'Story', 'Points'), spec=F); setup(p.T); W, D, c = 50, 44, 6; OUT = [(c, 0), (W - c, 0), (W, c), (W, D - c), (W - c, D), (c, D), (0, D - c), (0, c)]
    # ---- 橋面：乾濕分塊、橫向接縫、停車格、補丁 ----
    dry, wet = 'Deck#9da4a2', 'DeckWet#6b7f8d'; mk = []
    for a in (blob(11, 31, 5.5, 2.6, 1), blob(31, 24.5, 6.5, 2.4, 2), blob(20.5, 6, 5, 2.2, 3), blob(43.5, 9.5, 3.4, 2.4, 4), blob(24, 40.4, 3.8, 1.5, 5), blob(5.2, 11.5, 2.2, 2.8, 8)): mk.append((a, wet))
    mk += [(rect(20.2, 15.4, 24.6, 18.9), 'Deck#7f898c'), (rect(36.5, 35.2, 40.1, 39.2), 'Deck#99a09e'), (rect(2.4, 27.4, 5.2, 30.6), 'Deck#7f898c')]
    for z in (7.2, 14.4, 21.6, 28.8, 36.0): x0, x1 = (0, W); mk += [(rect(x0, z - .16, x1, z + .16), 'Metal#5e6b70'), (rect(x0, z - .035, x1, z + .035), 'Rubber#2f383c')]   # 伸縮縫：每 7.2 m，量懸浮高度和距離用
    for x in (13., 37.): mk += [(rect(x - .07, z0 + .9, x + .07, z0 + 4.6), 'Deck#c9cbc0') for z0 in (0.6, 7.8, 15., 22.2, 29.4)]
    for z in (1.5, 40.8): mk += [(rect(8, z, 42, z + .13), 'Deck#c9cbc0')]
    for x in (17.3, 19.0, 31.0, 32.7): mk += [(rect(x - .13, z0 + .2, x + .13, z0 + 6.8), 'Metal#6a777d') for z0 in (.2, 7.4, 14.6, 21.8, 29.0)] + [(rect(x - .045, z0 + .2, x + .045, z0 + 6.8), 'Metal#aeb8ba') for z0 in (.2, 7.4, 14.6, 21.8, 29.0)]   # 嵌平的電軌：車從北側開進來，斷橋後就停用了
    for i in range(5): z = 9.2 + i * 5.6; mk += [(rect(.5, z, 4.4, z + .11), YEL.replace('Paint', 'Deck')), (rect(45.6, z, 49.5, z + .11), YEL.replace('Paint', 'Deck'))]
    for x, z in ((27.4, 11.2), (22.2, 26.), (38.6, 30.9), (10.6, 19.3)): mk += [(rect(x, z, x + 1.3, z + .9), 'Metal#7d898d'), (rect(x + .08, z + .08, x + 1.22, z + .82), 'Metal#909c9f')]
    def tint(x, z):
        k = 1 + .05 * np.sin(x * .23 + z * .11) + .035 * np.sin(z * .5 - x * .13)
        for r in F['wall'] + F['low']: k = k - .1 * np.clip(1 - near(x, z, r) / 1.4, 0, 1)
        e = np.minimum.reduce([x, W - x, z, D - z, (x + z - c) / 1.414, (W - x + z - c) / 1.414, (x + D - z - c) / 1.414, (W - x + D - z - c) / 1.414]); return k - .1 * np.clip(1 - e / 1.6, 0, 1)
    g = ground(G(), OUT, dry, mk, tint=tint, step=1.6); p.put(g, 'Deck', 'Floor'); g = G()
    for x, z, w, h, n, t in ((18, 33, 1.5, 4.5, 'tire', 8), (31, 14, 1.5, 4.5, 'tire', -24), (24.9, 32.8, .95, 2.3, 'arrow', 0), (30.3, 38.5, 1.0, 2.4, 'slow', 0), (19.4, 41.3, 1.3, 1.3, 'stop', 0)): g.decal(n, (x, 0, z), w, h, 'Decal#e4e2d4' if n != 'tire' else 'Decal#ffffff', 't', .005, t)
    p.put(g, 'Deck_Marks', 'Floor')
    # ---- 掩體 ----
    for i, r in enumerate(F['wall']): g = G(); lift(g, r, ('n03', 'n12')[i]); p.put(g, f'Wall_MailLift_{"WE"[i]}', 'Cover', grad=(0, 2.4, .86, 1.03))
    for i, r in enumerate(F['low']): g = G(); stopbox(g, r); p.put(g, f'Low_WheelStop_{"NS"[i]}', 'Cover', grad=(0, .8, .88, 1.02))
    # ---- 邊界：北側防撞牆、東側護網、西側嵌車窗、南側隔音牆 ----
    def crash(g, L, i=0): jersey(g, L, 1.1, COL, .45, i % 2 == 0); g.box((-L / 2 + .02, 1.08, -.4), (L / 2 - .02, 1.16, -.2), TEA, .015); i % 3 == 1 and g.decal('chip2', (.4, .8, -.13), .9, .4, 'Decal#ffffff')
    g = G(); run(g, [(0, c), (c, 0), (W - c, 0), (W, c)], 4., crash); p.put(g, 'Boundary_North_CrashWall', 'Shell', grad=(0, 1.1, .84, 1.04))
    g = G(); run(g, [(W, c), (W, D - c)], 4., netf); p.put(g, 'Boundary_East_Net', 'Shell')
    g = G(); run(g, [(W, D - c), (W - c, D)], 4.24, noise); run(g, [(W - c, D), (28.7, D)], 3.83, noise, start=2); run(g, [(21.3, D), (c, D)], 3.83, noise, start=6); p.put(g, 'Boundary_South_NoiseWall', 'Shell', grad=(0, 3, .84, 1.03))
    g = G(); jw = lambda g, L, i=0: jersey(g, L, .5, COL, .24, False)
    run(g, [(0, D - c), (0, c)], 4., jw); g.box((-.5, 3.3, 5.8), (-.02, 3.62, 38.2), TEA, .03); [g.box((-.42, .4, z - .12), (-.06, 3.32, z + .12), TEA, .02) for z in (6., 22., 38.)]; p.put(g, 'Boundary_West_Frame', 'Shell', grad=(0, 3, .86, 1.03))
    g = G()   # 西側列車：車窗獨立材質 M_Reflection，可換成真正的倒影
    for i, z in enumerate((14., 30.)): g.push(tr(-1.62, 0, z) @ rot('Y', 90)); mailcar(g, 15.2, 2.9, 3.2, glass='Mirror#7d98ab', num=('n12', 'n07')[i], doors=(.02,), sides=(1,)); g.pop()
    p.put(g, 'Window_Train_West', 'Shell', grad=(0, 2.6, .86, 1.04))
    # 斷橋側外的撕裂封條、淡玻璃
    g = G(); g.quad([(-.3, 1.3, 25.4), (-.3, 1.3, 22.6), (-.3, 3.3, 22.6), (-.3, 3.3, 25.4)], 'Glass#c6d6dc', double=False); g.sweep([(-.14, 3.1, 26.4), (-.12, 2.5, 25.2), (-.1, 1.75, 24.6), (-.08, 1.2, 24.5)], .012, BGD, 5); [g.box((-.16 + i * .012, 2.9 - i * .34, 25.2 - i * .16), (-.145 + i * .012, 3.16 - i * .34, 26.6 - i * .4), 'Cloth#d9cfae', 0) for i in range(5)]; g.decal('seal', (-.13, 3.03, 25.9), 1.3, .22, 'Decal#ffffff', 'e', .012); p.put(g, 'West_PaleGlass_TornSeal', 'Shell')
    # ---- 南門：龍門架、翻板車閘 ----
    g = G(); [g.box((x - .3, 0, D + .02), (x + .3, 6.3, D + .8), TEA, .04) for x in (21.0 + .35, 29.0 - .35)]; [g.box((x - .42, 0, D + .01), (x + .42, .9, D + .95), COL, .05) for x in (21.25, 28.75)]; g.box((20.8, 5.5, D + .1), (29.2, 6.1, D + .7), IND, .04); g.box((20.8, 5.44, D + .05), (29.2, 5.52, D + .75), YEL, .012); g.decal('to', (25, 5.8, D + .1), 2.6, .46, 'Decal#ffffff', 'n'); g.decal('gate', (25, 5.8, D + .7), 3.2, .52, 'Decal#ffffff', 's'); [g.box((x - .16, 4.4, D - .0), (x + .16, 5.2, D + .1), INK, .03) for x in (21.35, 28.65)]; [g.lathe((x, 4.95 - k * .3, D + .0), (0, 0, -1), [(0, .1), (.05, .1), (.02, .001)], (YEL, 'Paint#6f8f86')[k], 12, (False, False)) for x in (21.35, 28.65) for k in (0, 1)]
    for x in (21.9, 28.1): g.cyl((x, .25, D + .62), (x, 1.35, D + .3), .07, ALL, 10); g.box((x - .16, 0, D + .5), (x + .16, .4, D + .85), INK, .03)
    p.put(g, 'Gate_South_Gantry', 'Shell', grad=(0, 5, .86, 1.04)); pv = p.pivot('Pivot_SouthFlap', (25, .06, D + .2), 'Shell', axis='x', open_deg=88, note='交付時立起封場；繞 +x 轉 88 度，朝南倒平在 D 的地面上')
    g = G(); g.box((-3.05, 0, -.09), (3.05, 2.5, .0), 'Metal#7e8b91', .02); [g.box((-3.0 + i * 1.02, .1, 0), (-2.9 + i * 1.02, 2.4, .1), ALD, .01) for i in range(7)]; [g.box((-3.02, y, .0), (3.02, y + .1, .07), ALD, .01) for y in (.08, 1.2, 2.36)]; g.decal('hazard', (0, 2.2, -.09), 5.8, .42, 'Decal#ffffff', 'n'); g.decal('stop', (0, 1.25, -.09), 1.2, 1.2, 'Decal#e6dfc9', 'n'); [g.decal('tire', (x, .95, -.09), .7, 1.6, 'Decal#ffffff', 'n', .008) for x in (-1.7, 1.7)]; p.put(g, 'SouthFlap_Plate', pv)
    # ---- 西南斜邊：轉運便門、門外接應坡道 ----
    M = tr(3, 0, 41) @ rot('Y', 135 + 90); g = G(); g.push(tr(3, 0, 41) @ rot('Y', -math.degrees(math.atan2(-1, -1))))   # 局部 +z 朝場內
    for s in (-1, 1): g.box((s * 1.65, 0, -.32), (s * 4.24, 3.4, -.02), 'Paint#8fa0a3', .03); g.box((s * 1.9, .3, -.04), (s * 4.0, 1.25, .0), IND, .02); g.box((s * 1.62, 0, -.42), (s * 1.92, 3.7, .0), YEL, .03)
    g.box((-1.93, 3.2, -.43), (1.93, 3.75, .012), YEL, .03); g.box((-4.23, 3.41, -.31), (4.23, 4.3, -.05), IND, .03); g.decal('mail', (-2.95, 3.85, -.05), 1.7, .46, 'Decal#e9e4d2'); g.decal('late', (2.9, 2.2, -.02), 1.7, .6); g.decal('tally', (-2.8, 1.9, -.02), .7, .42); g.box((-.5, 3.3, 0), (.5, 3.55, .06), 'LampWarm#ffe2ae', .0); g.pop(); p.put(g, 'Gate_SW_Frame', 'Shell', grad=(0, 3.4, .86, 1.04))
    r2 = 2 ** .5 / 2; loc = lambda x, z: (3 + x * -r2 + z * r2, 41 + x * -r2 + z * -r2); ryd = -math.degrees(math.atan2(-1, -1))
    for s, n in ((-1, 'L'), (1, 'R')):
        a, b = loc(s * 1.6, -.22); q = p.pivot(f'Pivot_SWDoor_{n}', (a, 0, b), 'Shell', ryd, axis='y', open_deg=-s * 100, note='朝界外開'); g = G(); g.box((0, .04, -.05), (-s * 1.58, 3.14, .05), 'Paint#c79a4c', .02); g.box((-s * .16, .3, -.06), (-s * 1.42, 1.3, .06), 'Paint#b5893f', .02); g.box((-s * .3, 1.7, -.055), (-s * 1.3, 2.7, .055), 'Mirror#a9bfca', 0); [g.box((-s * 1.36, 1.0, e * .05), (-s * 1.46, 1.55, e * .13), ALL, .012) for e in (-1, 1)]; g.decal('chip', (-s * 1.35, 1.25, .06), .5, .6, 'Decal#ffffff', 's', .008); p.put(g, f'SWDoor_{n}', q)
    g = G(); g.push(tr(3, 0, 41) @ rot('Y', ryd)); h = lambda x, z: np.minimum(0, (z + 3) / 8.2) * (z < -3); ground(g, [(-2.6, -18), (2.6, -18), (2.6, 0), (-2.6, 0)], 'Deck#848e90', [(rect(-2.6, -10.1, 2.6, -9.8), 'Metal#5e6b70')], h=lambda x, z: np.where(z < -3, np.maximum((z + 3) / 8.2, -1.5), 0), breaks=[[(-2.6, -3), (2.6, -3)], [(-2.6, -15.3), (2.6, -15.3)]], skirt=1.6, sm=CON); g.decal('arrow', (0, .005, -1.8), .9, 1.9, 'Decal#e4e2d4', 't', .004)
    g.tint = []
    for s in (-1, 1): run(g, [(s * 2.6, -18 if s > 0 else -.45), (s * 2.6, -.45 if s > 0 else -18)][::1] if s > 0 else [(-2.6, -.45), (-2.6, -18)], 3.5, lambda g, L, i=0: (g.push(rot('Y', 180) if s > 9 else tr(0, 0, 0)), rail(g, L, i), g.pop()), h=lambda x, z: np.where(z < -3, np.maximum((z + 3) / 8.2, -1.5), 0))
    g.pop(); p.put(g, 'SW_PickupRamp', 'Exterior', grad=(-2, 1, .9, 1.02)); g = G(); a, b = loc(0, -21.5); g.push(tr(a, -1.5, b) @ rot('Y', ryd - 90) @ tr(-3.3)); truck(g, True, True); g.pop(); a, b = loc(0, -22); g.push(tr(3, 0, 41) @ rot('Y', ryd)); g.box((-6, -2.4, -29), (6, -1.52, -18.02), COD, .05); g.pop(); p.put(g, 'SW_PickupTruck', 'Exterior', grad=(-1.5, 1.2, .88, 1.03))
    # ---- 界外：東側空車、斷橋、雙拱、城市 ----
    g = G()
    for i, z in enumerate((13.6, 28.8)): g.push(tr(52.75 + i * .5, 0, z) @ rot('Y', 90)); mailcar(g, 14, 2.9, 3.2, IND if i else 'Paint#6d7f84', CRM, num=('n03', 'n12')[i], sides=(-1,), broken=(3, 4) if i else ()); g.pop()
    p.put(g, 'EmptyTrain_East', 'Exterior', grad=(0, 2.6, .84, 1.02)); g = G(); sl = 'Deck#838d90'
    jag = [(-3, -9.2), (3, -8.1), (6.5, -10.4), (11, -8.6), (14.5, -11.6), (19, -9.4), (23.5, -7.4), (28, -9.9), (32, -8.3), (36.5, -11.8), (41, -9.6), (45, -10.8), (49, -7.9), (53, -9.1)]; ground(g, [(-3, 6), (-3, -.6)] and [(-3, 5.4), (5.5, -.45), (44.5, -.45), (53, 5.4)] + jag[::-1], sl, [(rect(0, -6.1, 50, -5.8), 'Metal#5e6b70')], skirt=.7, sm=COD, step=3, y=-.02); g.tint = []
    r_ = np.random.default_rng(4)
    for (x0, z0), (x1, z1) in zip(jag, jag[1:]):
        for k in range(3): t = (k + r_.random()) / 3; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; l = .5 + 1.3 * r_.random(); g.sweep([(x, -.4, z + .2), (x + .1, -.4 - .05 * l, z - l * .6), (x + (r_.random() - .5) * .6, -.45 - l * .5, z - l)], .024, IRN, 5)
    g.extrude([(8, -.6), (42, -.6), (38, -3.4), (12, -3.4)], -7.2, 46, CON, 'z'); [g.box((14, -24, z - 1.6), (36, -3.3, z + 1.6), CON, .2, 'b') for z in (2, 34)]; g.box((-1.2, -.62, .02), (51.2, -.08, 45), COD, 0, 'n'); g.box((-3.6, -.6, 3), (0, -.03, 41), COD, .03); g.box((50, -.6, 3), (56.5, -.03, 41), COD, .03); p.put(g, 'BrokenBridge_Near', 'Exterior', grad=(-8, 0, .82, 1.02))
    g = G(); ground(g, [(6, -70), (44, -70), (44, -54), (39, -51.5), (33, -53.8), (27, -50.6), (20, -53), (13, -51), (6, -54)], sl, skirt=.8, sm=COD, step=6, y=-.5); g.tint = []; g.extrude([(10, -1.2), (40, -1.2), (36, -4), (14, -4)], -110, -54.5, CON, 'z'); g.box((6, -1.3, -110), (44, -.5, -70), COD, 0); [g.box((17, -24, z - 1.6), (33, -4, z + 1.6), CON, .2, 'b') for z in (-60, -92)]; [run(g, [(x, -108), (x, -56)] if x > 25 else [(x, -56), (x, -108)], 6.5, lambda g, L, i=0: (g.push(tr(0, -.5, 0)), rail(g, L, i), g.pop())) for x in (6.4, 43.6)]; p.put(g, 'BrokenBridge_Far', 'Exterior'); landmark(p, (0, 0)); city(p, (0, 0)); skydome(p)
    g = G(); [lampost(g, x, z, 0, r) for x, z, r in ((51.2, 6.6, -90), (51.2, 24, -90), (51.2, 37.6, -90), (-3.6, 40, 90))]; p.put(g, 'LampPosts', 'Exterior', grad=(0, 6, .9, 1.04)); g = G()   # 燈柱上的郵務布旗：給遠處一點色塊，都在界外
    for x, z, s in ((51.2, 6.6, 1), (51.2, 24, 1), (51.2, 37.6, 1), (-3.6, 40, 1)): g.beam((x, 6.4, z), (x, 6.4, z + .95), .04, .04, ALD); g.loft([[(x + .05 * math.sin(k * 1.4 + z), 6.36 - k * .42, z + .12 + e * .74) for e in (0, 1)] for k in range(6)], 'Cloth#46607c', close=False, caps=(False, False)); [g.decal('post', (x + f * .06, 5.3, z + .49), .56, .56, 'Decal#e9e2cc', n, .02) for f, n in ((1, 'e'), (-1, 'w'))]
    p.put(g, 'PostBanners', 'Exterior')
    # ---- 任務物：全部在界外或貼界，隱藏後不留洞 ----
    p.group('Story_DamagedTruck', 'Story'); g = G(); g.push(tr(38.6, .02, -3.2) @ rot('Y', 24) @ rot('Z', -1.5)); truck(g, True, False); g.pop(); [mailbag(g, 37.4 + a, 0, -1.7 - b, .95, i) for i, (a, b) in enumerate(((0, 0), (.9, .5), (-.8, .9), (.2, 1.4)))]; p.put(g, 'DamagedMailTruck', 'Story_DamagedTruck', grad=(0, 2, .86, 1.03)); g = G(); [mailbag(g, x, .0, z, 1., i + 9, BAG if i % 2 else BGD) for i, (x, z) in enumerate(((51.4, 8.2), (51.9, 9.1), (51.3, 10.2)))]; trolley(g, 8.5, 45.4, 90); p.put(g, 'MailCargo', 'Story')
    # ---- 定位點 ----
    p.pt('P_Player', 25, 37, ry=180); [p.pt(f'P_Ally_{i + 1}', 25 + a, 37 + b, ry=180) for i, (a, b) in enumerate(((-4, 0), (4, 0), (-2, 2.5), (2, 2.5)))]; p.pt('P_Boss_1', 25, 10, boss='Briar'); [p.pt(f'Obj_{i + 1}', *q, radius=2) for i, q in enumerate(F['obj'])]; p.pt('Out', *F['out']); [p.pt(f'Air_{i + 1}', *q, note='飛行參考投影，不是平台') for i, q in enumerate(F['air'])]
    p.pt('Gate', 25, D, width=6.1, height=5.4, pivot='Pivot_SouthFlap'); p.pt('Gather', 25, 38.5, size=[14, 9]); a, b = loc(0, -.2); p.pt('Exit', a, b, width=3.1, height=3.1); a, b = loc(0, -16.5); p.pt('Exit_Pickup', a, b, -1.5); p.pt('In', 25, D, width=6, height=5, facing='S'); [p.pt(f'Thorn_{i + 1}', *q, note='界外荊棘附著參考點，特效由遊戲端做') for i, q in enumerate(((-.6, 9, 3.3), (-.6, 35, 3.3), (12, -.5, 1.15), (38, -.5, 1.15), (50.3, 12, 3.9), (50.3, 32, 3.9)))]; p.limit(OUT)
    p.meta['cover'] = [dict(node=n, rect=r, h=h) for n, r, h in zip(('Wall_MailLift_W', 'Wall_MailLift_E', 'Low_WheelStop_N', 'Low_WheelStop_S'), F['wall'] + F['low'], (3.2, 3.2, .95, .95))]; p.export(); p.save()
from segs import *
S = dict(Room=room, Seal=seal, Curtain=curtain, A=seg_a, B=seg_b, B2=seg_b2, C=seg_c, D=seg_d)
if __name__ == '__main__': [S[a]() for a in sys.argv[1:] or S]
