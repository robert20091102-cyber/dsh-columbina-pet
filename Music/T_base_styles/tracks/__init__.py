class Kit:
    """k.聲部名 → 依 SPEC 建立／取得該聲部。"""
    def __init__(s, F, SPEC): s.__dict__.update(_F=F, _S=SPEC)
    def __getattr__(s, n):
        q = dict(s._S[n]); return s._F.part(n, q.pop('inst'), **q)
def ramp(p, b0, b1, v0, v1): p.expr((b0, v0), (b1, v1))
def swells(p, b, step, count, lo, hi):
    """每 step 拍一次弓法起伏。"""
    for i in range(count): p.expr((b + i * step, lo), (b + (i + .45) * step, hi), (b + (i + .98) * step, lo))
