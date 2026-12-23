"""離線算譜引擎：音符 → 取樣／合成 → 聲部 → 分軌 → 混音。
原則：全部處理皆為線性（逐音音色處理除外），因此「分軌相加 = 混音」到量化誤差；
循環以環狀緩衝寫入，殘響補零到快速長度做線性摺積後摺回開頭，不在循環長度上直接做大質數 FFT。"""
import os, re, pickle, zlib, numpy as np
from numba import njit
from scipy.fft import rfft, irfft, next_fast_len
from scipy.signal import butter, sosfilt, tf2sos
from . import bank as _b
SR = 48000
_B = None
def B():
    global _B
    if _B is None: _B = pickle.load(open(_b.BANK, 'rb'))
    return _B
def rng(*k): return np.random.default_rng(zlib.crc32('|'.join(map(str, k)).encode()))
def db(x): return 10**(x/20)
PCN = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def P(s):
    m = re.fullmatch(r'([A-G][#b]?)(-?\d)', s); return PCN[m[1]]+12*(int(m[2])+1)
def hz(n): return 440*2**((n-69)/12)

# ---------- 數值核心 ----------
@njit(cache=True, fastmath=True)
def warp(x, pos):
    """四點三次內插，pos 為來源位置（可變速，供滑音）。"""
    n = len(pos); N = len(x); o = np.zeros((n, 2), np.float32)
    for i in range(n):
        p = pos[i]; k = int(p)
        if k < 1 or k+2 >= N: continue
        f = p-k
        for c in range(2):
            a, b, d, e = x[k-1, c], x[k, c], x[k+1, c], x[k+2, c]
            o[i, c] = b+.5*f*(d-a+f*(2*a-5*b+4*d-e+f*(3*(b-d)+e-a)))
    return o
@njit(cache=True, fastmath=True)
def lp1(x, a):
    y = np.empty_like(x)
    for c in range(x.shape[1]):
        s = 0.; r = 0.
        for i in range(len(x)):
            s += a*(x[i, c]-s); r += a*(s-r); y[i, c] = r
    return y
@njit(cache=True)
def addmod(buf, x, at):
    L = len(buf)
    for i in range(len(x)):
        k = (at+i) % L
        buf[k, 0] += x[i, 0]; buf[k, 1] += x[i, 1]

def env(n, a, r, dur):
    """n 樣本；a 起音、r 收尾（樣本），dur 為按住長度。"""
    e = np.ones(n, 'f4'); a = max(8, min(a, n)); e[:a] = np.sin(np.linspace(0, np.pi/2, a))**2
    if dur < n:
        k = np.arange(n-dur); e[dur:] *= np.exp(-k/max(1, r)*4.6)*np.clip((n-dur-k)/max(1, (n-dur)*.25), 0, 1)
    return e

# ---------- 取樣樂器 ----------
class Smp:
    def __init__(s, key, sus=False, atk=.004, rel=.18, bright=9000, vb=1.0, vexp=1.3, shape=.18, ring=1.0):
        s.__dict__.update(key=key, sus=sus, atk=atk, rel=rel, bright=bright, vb=vb, vexp=vexp, shape=shape, ring=ring)
    def note(s, n, dur, vel, r, cents=0., gliss=None):
        S = B()[s.key]; dyn = sorted({q['dyn'] for q in S}); want = dyn[min(len(dyn)-1, int(vel*len(dyn)*.999))]
        c = sorted(S, key=lambda q: (abs(q['note']-n)+.9*abs(q['dyn']-want), q['f'])); d0 = abs(c[0]['note']-n)+.9*abs(c[0]['dyn']-want)
        c = [q for q in c if abs(q['note']-n)+.9*abs(q['dyn']-want) <= d0+.01]; q = c[int(r.integers(len(c)))]
        ratio = 2**((n-q['note']-(q['cents']-cents)/100)/12); x = q['x']
        rel = int(s.rel*SR); N = dur+rel
        if s.sus:
            # 可用長音區：能量仍在中段 55% 以上；不夠長就在中段做 0.6 秒等功率交疊延長
            h = SR//10; e = np.sqrt((x[:len(x)//h*h].mean(1).reshape(-1, h)**2).mean(1)); md = np.median(e[3:max(8, len(e)//2)])
            ok = np.where(e > md*.55)[0]; end = min(len(x)-10, (ok[-1]+1)*h) if len(ok) else len(x)-10
            need = int(N*ratio*(1.6 if gliss else 1.02))+64
            if need > end:
                a = min(int(.9*SR), end//3); xf = min(int(.6*SR), (end-a)//3); out = [x[:end-xf]]; tot = end-xf
                w = np.linspace(0, np.pi/2, xf)[:, None].astype('f4')
                while tot < need:
                    j = x[end-xf:end]*np.cos(w)+x[a:a+xf]*np.sin(w); out += [j, x[a+xf:end-xf]]; tot += end-a-xf
                x = np.concatenate(out)
            pos = np.arange(N)*ratio
            if gliss:
                g0, g1, dn = gliss; t = np.clip((np.arange(N)-g0)/max(1, g1-g0), 0, 1); t = t*t*(3-2*t)
                pos = np.cumsum(ratio*2**(dn*t/12))
            y = warp(x, pos.astype('f8')+1); y *= .1/max(q['rms'], 1e-5)
            k = np.arange(N)/max(1, dur); sh = 1-s.shape+s.shape*np.sin(np.pi*np.clip(k, 0, 1))**.8
            y *= (env(N, int(s.atk*SR), rel, dur)*sh)[:, None]
        else:
            M = min(int(len(x)/ratio)-4, int(dur*s.ring)+rel if s.ring < 50 else 10**9)
            y = warp(x, np.arange(M)*ratio+1.); pk = np.abs(x[:SR//2]).max(); y *= .3/max(pk, 1e-5)
            y *= env(M, int(s.atk*SR), rel, min(M, int(dur*s.ring)))[:, None]
        fc = min(18000, 1.8*s.bright*(.35+.9*vel*s.vb)); return lp1(y, 1-np.exp(-2*np.pi*fc/SR))*vel**s.vexp

# ---------- 合成樂器 ----------
class EP:
    """舊電鋼琴：音叉基音＋快衰減泛音（約 6.3 倍）經偏心拾音非線性產生偶次諧波；每個琴鍵固定微走音，附極輕的鍵盤木聲。"""
    def __init__(s, age=3.5, bright=1., rel=.16, trem=.05): s.age, s.bright, s.rel, s.trem = age, bright, rel, trem
    def note(s, n, dur, vel, r, cents=0., gliss=None):
        k = rng('key', n); f = hz(n)*2**((cents+np.clip(k.normal(0, s.age*.5), -s.age, s.age))/1200)
        tau = 3.2*2**(-(n-55)/17); N = int(min(dur+s.rel*SR*2, tau*5*SR)); t = np.arange(N)/SR
        a = vel**1.1; x = np.exp(-t/tau)*(1-.25*(1-np.exp(-t/.25)))*np.sin(2*np.pi*f*t)
        tn = a**1.3*.42*s.bright*np.exp(-t/(.22*2**(-(n-55)/24)))*np.sin(2*np.pi*f*6.27*t+.4)*(f*6.27 < 9000)
        tn += .10*s.bright*np.exp(-t/.5)*np.sin(2*np.pi*f*2.0*t+1)
        u = (x*(.35+.75*a)+tn); of = .32
        dr = 1.5+.9*a; y = (np.tanh(dr*(u+of))-np.tanh(dr*of))/dr*1.3; y = y+.16*np.diff(y, prepend=0)*SR/(2*np.pi*900)   # 拾音器對弦速的反應：輕微高頻上揚
        e = env(N, int(.0025*SR), int(s.rel*SR), min(dur, N))
        ph = r.uniform(0, 6.28); lfo = s.trem*np.sin(2*np.pi*(4.7+k.uniform(-.2, .2))*t+ph)
        nz = r.standard_normal(min(N, 1600)); nz = np.convolve(nz, np.hanning(60)/30, 'same')*np.exp(-np.arange(len(nz))/300.)*.018*a
        y[:len(nz)] += nz; y = y*e*vel**.9*.42
        return np.stack([y*(1+lfo), y*(1-lfo)], 1).astype('f4')
class Pluck:
    """指腹撥弦：弦的有勁度分音＋撥點梳狀＋木箱共振增益＋指肉起音。"""
    def __init__(s, soft=1., pos=.19, body=1., damp=1., bright=1.): s.__dict__.update(soft=soft, pos=pos, body=body, damp=damp, bright=bright)
    def note(s, n, dur, vel, r, cents=0., gliss=None):
        f = hz(n)*2**((cents+r.normal(0, 1.2))/1200); tau0 = 1.9*2**(-(n-50)/20)*s.damp; rel = int(.09*SR)
        N = int(min(dur+rel*2, tau0*5*SR)); t = np.arange(N)/SR; y = np.zeros(N); p = s.pos+r.uniform(-.025, .025)
        fc = (1500+4200*vel)*s.bright/s.soft
        for h in range(1, 26):
            fh = f*h*np.sqrt(1+6e-5*h*h)
            if fh > 10000: break
            g = abs(np.sin(np.pi*h*p))/h*(1+(fh/fc)**2)**-.8
            g *= 1+s.body*(.9*np.exp(-((fh-108)/28)**2)+.7*np.exp(-((fh-215)/45)**2)+.35*np.exp(-((fh-430)/90)**2))
            y += g*np.exp(-t/tau0*(1+.16*h+(fh/5000)**1.5))*np.sin(2*np.pi*fh*t+r.uniform(0, .5))
        m = min(N, 4000); nz = np.convolve(r.standard_normal(m), np.hanning(40)/20, 'same')*np.exp(-np.arange(m)/420.)
        y[:m] += nz*.08*s.body*(.5+vel)
        y *= env(N, int((.0022+.0022*s.soft)*SR), rel, min(dur, N))*vel**1.15*.55
        return np.stack([y, y], 1).astype('f4')
class Felt:
    """毛氈鼓：下滑低頻膜音＋毛氈觸面，另帶 170/260 Hz 分音讓窄喇叭聽得到拍點。"""
    def note(s, n, dur, vel, r, cents=0., gliss=None):
        N = int(1.1*SR); t = np.arange(N)/SR; f = hz(n)
        ph = 2*np.pi*np.cumsum(f*(1+.5*np.exp(-t/.022)))/SR
        y = np.exp(-t/.28)*np.sin(ph)+.42*np.exp(-t/.11)*np.sin(2*np.pi*f*2.3*t)+.25*np.exp(-t/.07)*np.sin(2*np.pi*f*3.6*t)
        nz = np.convolve(r.standard_normal(N), np.hanning(90)/45, 'same')*np.exp(-t/.018)*.35
        y = (y+nz)*env(N, 150, 9000, N-9000)*vel**1.3*.45; return np.stack([y, y], 1).astype('f4')
class One:
    """無音高取樣（木點、鼓）。"""
    def __init__(s, key, pat, bright=8000, rate=1., hp=0, rel=.3): s.__dict__.update(key=key, pat=pat, bright=bright, rate=rate, hp=hp, rel=rel)
    def note(s, n, dur, vel, r, cents=0., gliss=None):
        c = [q for q in B()[s.key] if re.search(s.pat, q['f'])]; q = c[int(r.integers(len(c)))]; x = q['x'][:int(1.5*SR)]
        y = warp(x, np.arange(int(len(x)/s.rate)-4)*s.rate+1.); y *= .3/np.abs(y).max(); y *= env(len(y), 40, int(s.rel*SR), int(.05*SR))[:, None]
        if s.hp: y = sosfilt(butter(2, s.hp, 'high', fs=SR, output='sos'), y, axis=0).astype('f4')
        return lp1(y, 1-np.exp(-2*np.pi*s.bright*(.4+vel*.8)/SR))*vel**1.3

# ---------- 空間 ----------
_IR = {}
def ir(kind):
    """合成脈衝響應：各頻帶獨立衰減的去相關噪音＋早期反射；能量正規化。"""
    if kind in _IR: return _IR[kind]
    T, pre, hi, er = {'room': (.45, .004, .55, 1.), 'shop': (1.1, .012, .45, .7), 'hall': (2.3, .028, .35, .4), 'far': (3.4, .045, .22, .15)}[kind]
    r = rng('ir', kind); N = int((T*1.25+pre)*SR); o = np.zeros((N, 2)); t = np.arange(N)/SR
    w_ = [.95, .8, .55, .3, .15, .1]   # 低頻左右共用成分，單聲道相加不抵消
    ed = [60, 180, 400, 900, 2000, 4500, 10000]
    for i in range(6):
        d = T*(1.1 if i < 2 else 1.)*hi**(max(0, i-2)/3); g = .8 if i == 0 else 1.
        z = sosfilt(butter(2, ed[i:i+2], 'band', fs=SR, output='sos'), (lambda q: q[:, :2]*np.sqrt(1-w_[i])+q[:, 2:]*np.sqrt(w_[i]))(r.standard_normal((N, 3))), axis=0)
        o += g*z*np.exp(-6.9*t/d)[:, None]*db(-2.2*max(0, i-2)/(hi+.4))
    p = int(pre*SR); o = np.concatenate([np.zeros((p, 2)), o[:N-p]]); o /= np.sqrt((o**2).sum(0).mean())
    for j in range(7):
        k = p//2+int(r.uniform(.002, .02+pre)*SR); o[k, j % 2] += er*.16*r.choice([-1, 1])*.85**j
    o *= np.minimum(1, (N-np.arange(N))/2400)[:, None]
    _IR[kind] = (o/np.sqrt((o**2).sum(0).mean())).astype('f4'); return _IR[kind]
def conv(x, h, loop):
    """線性摺積（補零到快速長度）；循環時把尾巴摺回開頭。"""
    L = len(x); n = next_fast_len(L+len(h), real=True)
    y = irfft(rfft(x, n, axis=0, workers=2)*rfft(h, n, axis=0, workers=2), n, axis=0, workers=2)[:L+len(h)-1].astype('f4')
    if not loop: return y[:L]
    o = y[:L].copy(); tail = y[L:]
    for i in range(0, len(tail), L): q = tail[i:i+L]; o[:len(q)] += q
    return o
def filt(x, sos, loop):
    if not loop: return sosfilt(sos, x, axis=0).astype('f4')
    k = min(len(x), SR*2); return sosfilt(sos, np.concatenate([x[-k:], x]), axis=0)[k:].astype('f4')   # 先用結尾暖機，等同環狀穩態
def eq(kind, f, g=0, q=.8):
    if kind in ('hp', 'lp'): return butter(2, f, {'hp': 'high', 'lp': 'low'}[kind], fs=SR, output='sos')
    A = 10**(g/40); w = 2*np.pi*f/SR; al = np.sin(w)/2/q; c = np.cos(w)
    if kind == 'pk': b, a = [1+al*A, -2*c, 1-al*A], [1+al/A, -2*c, 1-al/A]
    else:
        k = 2*np.sqrt(A)*al; s = 1 if kind == 'ls' else -1
        b = [A*((A+1)-s*(A-1)*c+k), s*2*A*((A-1)-s*(A+1)*c), A*((A+1)-s*(A-1)*c-k)]
        a = [(A+1)+s*(A-1)*c+k, -s*2*((A-1)+s*(A+1)*c), (A+1)+s*(A-1)*c-k]
    return tf2sos(b, a)
def airnoise(L, bands, seed, width=.6):
    """週期噪音：長度 L 的白噪環狀濾波，首尾本來就是相鄰樣本。bands=[(Hz, Q, dB)]"""
    r = rng('air', seed); o = np.zeros((L, 2), 'f4')
    for (f, q, d) in bands:
        c = r.standard_normal((L, 3)).astype('f4'); s = tf2sos(*_bp(f, q)); c = filt(c, s, True)
        c /= c.std(); x = np.stack([c[:, 0]+width*c[:, 1], c[:, 0]+width*c[:, 2]], 1); o += x*db(d)
    return o
def _bp(f, q):
    w = 2*np.pi*f/SR; al = np.sin(w)/2/q; return [al, 0, -al], [1+al, -2*np.cos(w), 1-al]

# ---------- 譜 ----------
class Part:
    """一個聲部。seq() 用小節字串寫譜：'D4:1 A4:.5 B4:.5 r:2'；和弦 'G3+B3+D4:2'；'!0.8' 力度倍率；'@+12' 音分。"""
    def __init__(s, name, inst, pan=0., gain=0., room=None, eqs=(), width=1., human=(.006, .05), roll=.0, legato=1., vel=.6, swing=0.):
        s.__dict__.update(name=name, inst=inst, pan=pan, gain=gain, room=room or {'room': -14}, eqs=eqs, width=width, human=human, roll=roll, legato=legato, vel=vel, swing=swing); s.ev = []
    def add(s, beat, notes, dur, vel=None, cents=0., gliss=None):
        for i, n in enumerate(notes if isinstance(notes, (list, tuple)) else [notes]):
            s.ev.append(dict(beat=float(beat), n=P(n) if isinstance(n, str) else int(n), dur=float(dur), vel=s.vel if vel is None else vel, cents=cents, gliss=gliss, i=i))
        return s
    def seq(s, bar, txt, v=1., tr=0, bpb=4):
        for k, b in enumerate(txt.split('|')):
            t = 0.
            for tok in b.split():
                m = re.fullmatch(r'([^:]+):([\d.]+)(?:!([\d.]+))?(?:@([+-]?\d+))?', tok); d = float(m[2])
                if m[1] != 'r': s.add((bar-1+k)*bpb+t, [P(q)+tr for q in m[1].split('+')], d, s.vel*v*float(m[3] or 1), float(m[4] or 0))
                t += d
            assert abs(t-bpb) < 1e-6 or not b.strip(), (s.name, bar+k, b, t)
        return s
    def clone(s, name, **kw):
        q = Part(name, s.inst); d = dict(s.__dict__); d.update(kw); d['name'] = name; q.__dict__.update(d); q.ev = [dict(e) for e in s.ev]; return q
class Song:
    """beat: 每拍樣本數；bars: 小節；loop: 是否循環；tail: 單次曲目的收尾秒數。"""
    def __init__(s, id, beat, bars, bpb=4, loop=True, tail=0.): s.id, s.beat, s.bars, s.bpb, s.loop = id, beat, bars, bpb, loop; s.body = int(beat*bars*bpb); s.L = s.body+int(tail*SR)
    def part(s, p):
        """渲染單一聲部為處理後立體聲。"""
        buf = np.zeros((s.L, 2), 'f4')
        for j, e in enumerate(sorted(p.ev, key=lambda e: (e['beat'], e['n']))):
            r = rng(s.id, p.name, round(e['beat'], 4), e['n'], j); t = e['beat']
            if p.swing and abs((t*2) % 2-1) < 1e-6: t += p.swing
            at = t*s.beat+np.clip(r.normal(0, p.human[0]), -2.2*p.human[0], 2.2*p.human[0])*SR+e['i']*p.roll*SR
            v = float(np.clip(e['vel']*(1+r.normal(0, p.human[1])), .05, 1)); g = e['gliss']
            if g: g = (int(g[0]*s.beat), int(g[1]*s.beat), g[2])
            y = p.inst.note(e['n'], int(e['dur']*s.beat*p.legato), v, r, e['cents'], g); at = int(round(at))
            if not s.loop:
                at = max(0, at)      # 單次檔不得切掉起音
                y = y[:max(0, s.L-at)]
            addmod(buf, y, at)
        return s.space(p, buf)
    def space(s, p, buf):
        m = buf.mean(1, keepdims=True); d = buf-m; a = (p.pan+1)*np.pi/4; g = db(p.gain)
        buf = np.concatenate([m*np.cos(a)*1.414, m*np.sin(a)*1.414], 1)+d*p.width*.8
        for q in p.eqs: buf = filt(buf, eq(*q), s.loop)
        out = np.zeros_like(buf); src = None
        for k, lv in p.room.items():
            if k == 'dry': out += buf*db(lv); continue
            out += conv(buf, ir(k), s.loop)*db(lv)
        if 'dry' not in p.room: out += buf
        if not s.loop and s.L > s.body: k = min(SR, s.L-s.body); out[-k:] *= np.cos(np.linspace(0, np.pi/2, k))[:, None]**2   # 單次檔尾端收乾淨
        # gain＝該聲部的閘控響度（LU），相對於主奏電鋼琴 0；0 對應 −20 LUFS
        from .meter import lufs
        return (out*db(-20-lufs(out))*g).astype('f4')
