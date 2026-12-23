"""烘焙漏洞檢查：python blackcheck.py a.glb …。逐面取 UV 中心的底色與粗糙度，兩者都接近 0 就是沒烘到。"""
import sys, json, struct, io, numpy as np; from PIL import Image
def acc(J, B, i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; n = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = np.dtype(t).itemsize * n; st = v.get('byteStride') or s
    if st == s: r = np.frombuffer(B, t, a['count'] * n, o).reshape(-1, n)
    else: r = np.stack([np.frombuffer(B, t, n, o + k * st) for k in range(a['count'])])
    return r / np.iinfo(t).max if a.get('normalized') else r
for f in sys.argv[1:]:
    d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); B = d[28 + n:]; im = {}
    def tex(i):
        if i not in im: v = J['bufferViews'][J['images'][J['textures'][i]['source']]['bufferView']]; o = v.get('byteOffset', 0); im[i] = np.asarray(Image.open(io.BytesIO(B[o:o + v['byteLength']])).convert('RGB'))
        return im[i]
    out = {}
    for me in J['meshes']:
        for p in me['primitives']:
            m = J['materials'][p['material']] if 'material' in p else {}; b = m.get('pbrMetallicRoughness', {})
            if 'baseColorTexture' not in b or 'metallicRoughnessTexture' not in b: continue
            tx = b['baseColorTexture']; rt = b['metallicRoughnessTexture']
            if rt.get('texCoord', 0) != tx.get('texCoord', 0): continue
            uv = acc(J, B, p['attributes'][f"TEXCOORD_{tx.get('texCoord', 0)}"]).astype(float); P = acc(J, B, p['attributes']['POSITION']).astype(float); ix = acc(J, B, p['indices']).ravel().astype(int).reshape(-1, 3); c = uv[ix].mean(1) % 1; A = np.linalg.norm(np.cross(P[ix[:, 1]] - P[ix[:, 0]], P[ix[:, 2]] - P[ix[:, 0]]), axis=1) / 2
            s = lambda T: T[(c[:, 1] * T.shape[0]).astype(int) % T.shape[0], (c[:, 0] * T.shape[1]).astype(int) % T.shape[1]]
            k = (s(tex(tx['index'])).max(1) < 14) & (s(tex(rt['index']))[:, 1] < 14); 
            if k.any(): out[me['name'] + '/' + m['name']] = (int(k.sum()), len(k), round(float(A[k].sum()), 3), round(float(A.sum()), 1), np.round(P[ix][k][np.argsort(-A[k])[:3]].mean(1), 2).tolist())
    print('==', f.split('/')[-1], '烘黑面：', len(out)); [print('  ', k, v) for k, v in sorted(out.items(), key=lambda q: -q[1][2])[:14]]
