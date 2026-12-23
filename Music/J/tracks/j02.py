"""J02 值守室：低速循環扇、隔窗機庫低頻、設備暖機。"""
from engine.kit import *
ID, TITLE, PLACE, T, SEED = 'J02', '值守室', '本體連線值守的小房間', 72, 202
STATES = [dict(id='linked', zh='連線後：室內音淡出，只留隔窗低頻', off=['room', 'fan', 'gear'], on=[], fade_out=1.8, fade_in=.9, trigger='連線畫面完成', restore='拔線（或強制斷線）時 0.9 秒淡回；從原播放位置接續')]


def render(a):
    small = lambda k, x, w=.35, d=.9: a.room(k, x, (.45, .32, .2), [(5.1, .4, -.7), (7.3, .36, .75), (11.9, .25, -.4), (14.2, .22, .5)], w, d, 0, 7000)
    t = np.arange(a.N) / a.N
    room = at(a.noise('room', lambda f: (bump(f, 95, .9) + .4 * bump(f, 420, 1.)) / np.sqrt(np.maximum(f, 20)), .3), -42) + air(a, -48)
    # 循環扇：擺頭 9 秒一回，亮度和左右隨擺頭慢慢換
    sw = np.sin(2 * np.pi * 8 * t + .35 * np.sin(2 * np.pi * 16 * t))
    blow = a.noise('blow', lambda f: (bump(f, 380, .8) + .45 * bump(f, 1050, .6)) / np.sqrt(np.maximum(f, 20)), .15)
    airy = a.noise('airy', lambda f: bump(f, 1700, .55) / np.sqrt(np.maximum(f, 20)), .05)
    blade = 1 + .09 * np.sin(2 * np.pi * round(39.2 * T) * t + .6 * a.lfo('bl', .1, .8))
    near = np.stack([1 - .22 * sw, 1 + .22 * sw], 1)
    fan = at(blow, -36) * near * blade[:, None] + at(airy, -46) * near ** 2.5
    motor = a.hum('motor', [(39.2, .3), (78.4, .5), (117.6, .4), (235.2, .16), (352.8, .1)], .003, .1, .35)
    fan = at(small('fanr', fan + at(motor, -45)), -35)
    # 設備暖機：電源低鳴、風口、塑膠外殼受熱的細小聲響
    coil = a.hum('coil', [(120, .7), (240, .5), (360, .28), (480, .2), (600, .1), (720, .07)], .0002, .12, -.5, .2)
    vent = a.noise('gv', lambda f: bump(f, 640, .5) / np.sqrt(np.maximum(f, 20)), .2)
    r = a.rng('tk')
    tick = scatter(a, 'tick', .32, [modes(r, np.array([430, 760, 1180, 1750]) * r.uniform(.85, 1.2), r.uniform(.004, .014, 4), [1, .7, .4, .2], .0015) for _ in range(40)], 1.2, .5, .45, .9)
    tick = level(same(tick, lambda x: a.eq(small('tr', x, .5, .6), lambda f: lp(f, 2800, 1))), -50)
    gear = add([at(small('gearr', at(coil, -43) + at(vent, -43)), -37.5)] * 4, tick)
    # 隔窗機庫：大空間低頻、玻璃擋掉高頻，慢慢起伏
    g = a.lfo('hang', .03, .15)
    big = a.wind('big', [(62, .5, 1.), (118, .5, .75), (205, .5, .4), (390, .5, .16)], g, .3, .8)
    hangar = at(a.room('hangr', big, (3.6, 2.2, .8), [(58, .3, -.8), (91, .25, .8)], .7, .5, .02, 700), -36)
    return dict(room=stem('底噪', '小房間室內底噪', room), fan=stem('設備', '低速循環扇', fan), gear=stem('設備', '設備暖機', gear),
                hangar=stem('天候', '隔窗機庫低頻與氣壓', trims(hangar, (0, -.5, -1, -1.5))))
