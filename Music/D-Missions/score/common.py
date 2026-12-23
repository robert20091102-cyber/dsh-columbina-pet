import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'engine'))
from core import *

def H(txt):
    """和聲表：每列『名稱 低音 | 上方聲部』，每列兩小節，共 16 列＝32 小節。"""
    o = []
    for l in txt.strip().splitlines():
        a, b = l.split('|'); nm, bass = a.split(); o.append(dict(name=nm, bass=P(bass), up=[P(x) for x in b.split()]))
    assert len(o) == 16; return o

def winds(p, bar, text, vel=72, lo=58, hi=114, tr=0, shape=6):
    """管樂／弓弦線：休止之間視為一口氣，套力度弧線，句尾自然放掉（換氣留空，不發吸氣聲）。"""
    p.line(bar, text, vel, art=.97, shape=shape, tr=tr); b = (bar - 1) * 4.; st = None
    for t in text.replace('|', ' ').split() + ['r:0']:
        a, d = t.split(':')
        if a == 'r':
            if st is not None: p.swell(st, b - st, lo, hi, .5)
            st = None
        elif st is None: st = b
        b += float(d)
    return p

def pads(p, trk, voices, vel=60, bars=range(1, 33, 2), hold=7.6, sw=(48, 104)):
    """每兩小節一個和弦的長音；voices(和弦)→音列。"""
    for b in bars:
        p.n((b - 1) * 4, hold, voices(trk.ch(b)), vel)
        if sw: p.swell((b - 1) * 4, hold, sw[0], sw[1], .45)
    return p

def fold(p, lo, hi):
    while p < lo: p += 12
    while p >= hi: p -= 12
    return p
