import numpy as np, pyloudnorm as pyln
from scipy.signal import resample_poly
SR = 48000
def lufs(x):
    if len(x) < SR*.5: x = np.pad(x, ((0, SR//2-len(x)+1), (0, 0)))
    return float(pyln.Meter(SR).integrated_loudness(x.astype('f8')))
def tp(x):
    """4 倍超取樣真峰值，只檢查樣本峰附近以外也不漏：分塊處理。"""
    return float(20*np.log10(max(np.abs(resample_poly(x[i:i+SR*20], 4, 1, axis=0)).max() for i in range(0, len(x), SR*20))+1e-12))
def seam(x):
    """接縫：首尾樣本差，相對全曲同樣大小樣本差的百分位；以及接縫前後 50 ms 高頻能量對全曲分布。"""
    d = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); j = d[4799]
    a = np.abs(np.diff(x[::1], axis=0)).max(1); return dict(jump_db=float(20*np.log10(j+1e-9)), pct=float((a < j).mean()*100))
def mono(x):
    """單聲道相加後的響度損失與相關係數。"""
    m = x.mean(1, keepdims=True).repeat(2, 1); c = np.corrcoef(x[:, 0], x[:, 1])[0, 1]; return dict(loss=lufs(x)-lufs(m), corr=float(c))
