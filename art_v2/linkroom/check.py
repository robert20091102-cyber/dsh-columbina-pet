"""REFS=<參考目錄> python check.py：重新匯入 linkroom.glb，核對淨空、視線、活動件行程、角色與椅子的接觸，寫出 check.json 與 manifest.json。
參考檔只讀取。需要 REFS 內有 handpainted/link/link.glb、cast/Operator.glb、cast/Frame.glb。"""
import hashlib, json, math, os, struct, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage
H = os.path.dirname(os.path.abspath(__file__)); RF = os.environ.get('REFS', 'refs'); SP = json.load(open(H + '/spec.json')); OUT = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(f): b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); return [o for o in bpy.data.objects if o not in b]
def arr(o):
    """網格 → 場地座標頂點與三角面（含骨架變形）。"""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); n = len(me.vertices); c = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); e.to_mesh_clear(); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], -1).astype(float), t.reshape(-1, 3)
def tree(L):
    P, T, k = [], [], 0
    for p, t in L: P.append(p); T.append(t + k); k += len(p)
    return BVHTree.FromPolygons(np.vstack(P).tolist(), np.vstack(T).tolist())
def place(p, at, ry): c, s = math.cos(math.radians(ry)), math.sin(math.radians(ry)); return p @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + np.array(at)
room = {o.name: o for o in load(H + '/linkroom.glb')}; bpy.context.view_layer.update(); up = lambda o: [o.name] + (up(o.parent) if o.parent else [])
G = {n: arr(o) for n, o in room.items() if o.type == 'MESH'}; grp = {n: up(room[n]) for n in G}; glass = {n for n in G if 'Glass_Divider' in grp[n]}; roof = {n for n in G if 'Roof' in grp[n]}
chair = {o.name: arr(o) for o in load(RF + '/handpainted/link/link.glb') if o.type == 'MESH'}; dc = SP['operator_fit']['root']; CH = [5, 0, 8.4]; chw = {n: (place(p, CH, 0), t) for n, (p, t) in chair.items()}; body = [k for k in chair if k not in ('Headset', 'Pivot_Visor')]

# ---------- 角色 ----------
def cast(f, clip):
    new = load(f); arm = [o for o in new if o.type == 'ARMATURE'][0]; a = [x for x in bpy.data.actions if x.name.split('_')[0].split('.')[0] == clip][-1]; [setattr(t, 'mute', True) for t in arm.animation_data.nla_tracks]; return arm, a, {o.name.split('.')[0]: o for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere')}
AX = dict(X=(1, 0, 0), Y=(0, 0, 1), Z=(0, -1, 0))
def pose(arm, a, k, bones=()):
    arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]; r = a.frame_range; bpy.context.scene.frame_set(round(r[0] + (r[1] - r[0]) * k)); bpy.context.view_layer.update(); arm.animation_data.action = None
    for n, ax, d in bones: b = arm.pose.bones[n]; m = b.matrix.copy(); h = m.translation.copy(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(d), 4, AX[ax]) @ Matrix.Translation(-h) @ m; bpy.context.view_layer.update()
def depth(P, T):
    """頂點在封閉面內側的最深距離（到最近表面）。"""
    r = 0; w = None
    for p in P:
        h = T.find_nearest(Vector(p), .25)
        if h[0] is not None and h[3] > r and (Vector(p) - h[0]).dot(h[1]) < 0: r = h[3]; w = [round(float(x), 2) for x in p]
    return round(r, 3), w
op, oa, om = cast(RF + '/cast/Operator.glb', 'Linked'); parts = ('Outfit', 'Sculpt', 'Crown', 'Gauntlets', 'Fingertips', 'Link • case', 'Link • glass', 'Link • cushion', 'Link • clasp'); solid = [k for k in body if not k.startswith('Story')]; CT = {k: tree([chw[k]]) for k in solid}; HS = tree([chw['Headset'], chw['Pivot_Visor']])
def fit(k, bones, at):
    pose(op, oa, k, bones); P = {n: place(arr(om[n])[0], at, 180) for n in parts}; E = place(arr(om['Optics'])[0], at, 180).mean(0); al = np.vstack([P[n] for n in parts])[::5]; r = {n: d for n, t in CT.items() if (d := depth(al, t))[0] > .002}; hs = depth(np.vstack([P[n] for n in ('Sculpt', 'Crown', 'Link • case', 'Link • glass', 'Link • cushion')])[::2], HS); mask = np.vstack([P[n] for n in parts if n.startswith('Link')]); near = min(CT['Seat_Back'].find_nearest(Vector(p))[3] for p in mask[::6]); return E, dict(眼睛=[round(float(x), 3) for x in E], 最深重疊=r, 與椅上頭戴器重疊=hs, 面罩與椅背重疊=depth(mask, CT['Seat_Back']), 後腦與椅背重疊=depth(np.vstack([P['Sculpt'], P['Crown']]), CT['Seat_Back']), 面罩到椅背最近=round(near, 3)), P
_, r0, _ = fit(0, (), CH); OUT['坐姿'] = {'原姿勢直接放 Dock_Chair': r0}
for k in (0, .5): EYE, r1, PO = fit(k, SP['operator_fit']['bones'], dc['at']); OUT['坐姿'][f'建議坐姿（Linked {int(k * 100)}%）'] = r1
EYE, _, PO = fit(0, SP['operator_fit']['bones'], dc['at'])
fr, fa, fm = cast(RF + '/cast/Frame.glb', 'Idle'); pose(fr, fa, 0); FR = {n: arr(o) for n, o in fm.items()}; fe = FR['Sight'][0].mean(0); fh = max(p[:, 1].max() for p, _ in FR.values())

# ---------- 重疊 ----------
R = {n: tree([g]) for n, g in G.items()}; ov = lambda t, skip=(): {n: k for n, q in R.items() if n not in skip and (k := len(t.overlap(q)))}
OUT['角色與椅子對房間的穿插'] = {'連線椅': ov(tree([chw[k] for k in chw]), ('Floor_Main',)), '主角（建議坐姿）': ov(tree([(p, arr(om[n])[1]) for n, p in PO.items()])), **{d: ov(tree([(place(p, at, 0), t) for p, t in FR.values()]), ('Floor_Main',)) for d, at in (('機體在 Dock_Light', (3.45, 0, 2.55)), ('機體在 Dock_Heavy', (6.55, 0, 2.55)))}}
OUT['機體高度'] = round(float(fh), 3); OUT['椅後線纜接口'] = {'Socket_ChairCable 與椅上 Socket_Cable 距離 mm': round(float(np.linalg.norm(np.array([5, .125, 9.297]) - (np.array(CH) + [0, .125, .897]))) * 1000, 2)}

# ---------- 視線 ----------
SC = tree([g for n, g in G.items() if n not in glass]); allc = tree([g for n, g in G.items() if n not in glass] + list(chw.values()))
def sees(a, b, t=SC): a, b = Vector(a), Vector(b); d = b - a; h = t.ray_cast(a, d.normalized(), d.length - .03); return True if h[0] is None else [round(x, 2) for x in h[0]]
E = tuple(EYE); f = lambda x: {'眼': (x, float(fe[1]), 2.75), '胸': (x, 1.4, 2.75), '腳': (x, .05, 2.8)}; g_ = (3.25, 1.6, 8.95)
OUT['視線'] = {'主角 → 輕型工位': {k: sees(E, p) for k, p in f(3.45).items()}, '主角 → 重型工位': {k: sees(E, p) for k, p in f(6.55).items()}, '主角 → 狀態燈': [sees(E, (x, 2.76, 5.215)) for x in (4.5, 5, 5.5)], '主角 → 工單': sees(E, (5, 1.47, 2.42)), '守衛 → 主角頭': sees(g_, E), '守衛 → 斷線桿握把': sees(g_, (2.36, 1.28, 8.75)), '守衛 → 入口四角與中心': [sees(g_, (9.85, y, z)) for y, z in ((.1, 7.95), (2.1, 7.95), (.1, 9.05), (2.1, 9.05), (1.1, 8.5))], '輕型機 → 主角臉': sees((float(fe[0]) + 3.45, float(fe[1]), 2.55 + float(fe[2]) + .1), (E[0], E[1], E[2] - .12)), '玻璃中間直框（掃描 121 條）': sum(sees((x, y, 5.6), (x, y, 4.4)) is not True for x in np.linspace(2.1, 7.9, 41) for y in (.6, 1.4, 2.4))}

# ---------- 淨通道 ----------
rng = np.random.default_rng(0)
def pts(L, lo, hi):
    o = []
    for p, t in L: a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; k = np.clip((ar * 4000).astype(int), 4, 60000); i = np.repeat(np.arange(len(t)), k); u = rng.random((len(i), 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]; o.append(a[i] + (b - a)[i] * u[:, :1] + (c - a)[i] * u[:, 1:])
    q = np.vstack(o); return q[(q[:, 1] > lo) & (q[:, 1] < hi)]
def grid(L, S=.02, hi=2.0):
    q = pts(L, .02, hi); m = np.zeros((int(13.5 / S), int(11 / S)), bool); i = ((q[:, 2] + 1) / S).astype(int); j = ((q[:, 0] + .5) / S).astype(int); k = (i >= 0) & (i < m.shape[0]) & (j >= 0) & (j < m.shape[1]); m[i[k], j[k]] = 1; return m, S
mv = lambda n, d: (G[n][0] + np.array(d), G[n][1]); opened = {'HangarDoor_Leaf_1': (0, 2.7, 0), 'HangarDoor_Leaf_2': (0, 1.8, 0), 'HangarDoor_Leaf_3': (0, .9, 0), 'Move_EntryDoor': (0, 0, -1.32)}
sd = G['Pivot_SideDoor'][0] - np.array([9.7, 0, 4.88]); sd = place(sd, (9.7, 0, 4.88), -90)
L = [((mv(n, opened[n])) if n in opened else (sd, g[1]) if n == 'Pivot_SideDoor' else g) for n, g in G.items() if n not in roof]; m, S = grid(L + list(chw.values())); D = ndimage.distance_transform_edt(~m) * S; ix = lambda p: (int((p[1] + 1) / S), int((p[0] + .5) / S))
def widest(a, b):
    """兩點間能通過的最大圓直徑。"""
    lo, hi = .1, 1.6
    for _ in range(9):
        k = (lo + hi) / 2; lab = ndimage.label(D >= k)[0]; q = [{x for x in lab[max(0, i - 25):i + 26, max(0, j - 25):j + 26].ravel() if x} for i, j in (ix(a), ix(b))]; lo, hi = (k, hi) if q[0] & q[1] else (lo, k)
    return round(lo * 2, 2)
side = lambda z, x0, s: next((round(abs(x - x0), 2) for x in np.arange(x0, x0 + s * 4.6, s * .02) if m[ix((x, z))]), 4.6)
cz = np.arange(7.55, 9.25, .1); cx = [np.vstack([p for p, _ in chw.values()])[:, 0].min(), np.vstack([p for p, _ in chw.values()])[:, 0].max()]
OUT['淨通道（公尺，y 0.02–2.0）'] = {'椅子西側最窄': min(side(z, cx[0] - .03, -1) for z in cz), '椅子東側最窄': min(side(z, cx[1] + .03, 1) for z in cz), '入口→椅前→守衛側': widest((9.2, 8.5), (3.5, 6.6)), '椅前→西牆側': widest((3.5, 6.6), (1.3, 9.0)), '值守室→側門→機庫': widest((9.1, 6.2), (8.6, 3.6)), '工位前走道': widest((1.8, 3.9), (8.2, 3.9)), '輕型工位外側→門前': widest((1.8, 3.9), (5, .75)), '重型工位外側→門前': widest((8.2, 3.9), (5, .75)), '機庫門洞': widest((5, .8), (5, -.8))}
c = G['Cable_Link'][0]; low = c[(c[:, 1] < .33)]; OUT['貼地線纜範圍 x、z'] = [[round(float(v), 2) for v in (low[:, 0].min(), low[:, 0].max())], [round(float(v), 2) for v in (low[:, 2].min(), low[:, 2].max())]]

# ---------- 行程 ----------
def sweep(name, poses, skip=()): 
    base = {n: len(tree([poses(n0)]).overlap(q)) for n0 in (0,) for n, q in R.items() if n != name and n not in skip}; bad = {}
    for k in np.linspace(0, 1, 13)[1:]:
        t = tree([poses(k)])
        for n in base:
            c = len(t.overlap(R[n]))
            if c > 0 and base[n] == 0: bad.setdefault(n, []).append(round(float(k), 2))
    return bad or '無碰撞'
def turn(n, at, ax, a0, a1):
    p, t = G[n]; at = np.array(at)
    def f(k): M = np.array(Matrix.Rotation(math.radians((a1 - a0) * k), 3, ax)); return ((p - at) @ M.T + at, t)
    return f
leaf = [n for n in G if n.startswith('HangarDoor_Leaf')]
OUT['行程碰撞'] = {**{n: sweep(n, lambda k, n=n: (G[n][0] + np.array(opened[n]) * k, G[n][1]), leaf) for n in leaf + ['Move_EntryDoor']}, 'Pivot_SideDoor 0→−90°': sweep('Pivot_SideDoor', turn('Pivot_SideDoor', (9.7, 0, 4.88), 'Y', 0, -90)), 'Pivot_Cutoff −18→72°': sweep('Pivot_Cutoff', turn('Pivot_Cutoff', (2.45, .985, 8.75), 'Z', 0, -90))}
tr = [[G[n][0] + np.array(opened[n]) * k for n in leaf] for k in np.linspace(0, 1, 11)]; OUT['行程碰撞']['三片門互相'] = max(len(tree([(q[i], G[leaf[i]][1])]).overlap(tree([(q[j], G[leaf[j]][1])]))) for q in tr for i, j in ((0, 1), (1, 2), (0, 2)))
OUT['門全開後淨高'] = round(float(min(G[n][0][:, 1].min() + opened[n][1] for n in leaf)), 3)
json.dump(OUT, open(H + '/check.json', 'w'), ensure_ascii=False, indent=1, default=lambda x: x.item())

# ---------- manifest ----------
def info(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bs = 20 + n + 8; acc = j['accessors']; tri = [sum(acc[p['indices']]['count'] // 3 for p in m['primitives']) for m in j['meshes']]; im = []
    for i in j.get('images', []):
        v = j['bufferViews'][i['bufferView']]; d = b[bs + v.get('byteOffset', 0):][:v['byteLength']]; k = bpy.data.images.new('q', 1, 1); k.pack(data=d, data_len=len(d)); k.source = 'FILE'; im.append([i.get('name'), *k.size])
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), nodes=len(j['nodes']), meshes=len(j['meshes']), materials=len(j['materials']), images=len(im), triangles_unique=sum(tri), triangles_scene=sum(tri[q['mesh']] for q in j['nodes'] if 'mesh' in q), texture_mib_rgba8_mips=round(sum(w * h * 16 / 3 for _, w, h in im) / 2 ** 20, 2), textures=im, external_uris=sum('uri' in i for i in j.get('images', []) + j['buffers']))
man = dict(id='linkroom', unit='metre', up='Y', models=[dict(path='linkroom.glb', use='連結值守室與隔窗機庫的房間本體；不含連線椅、角色、燈光、相機', **info(H + '/linkroom.glb'))], references=[dict(path=p, use=u, included=False, bytes=os.path.getsize(f'{RF}/{p}'), sha256=hashlib.sha256(open(f'{RF}/{p}', 'rb').read()).hexdigest()) for p, u in (('handpainted/link/link.glb', '放在 Dock_Chair'), ('cast/Operator.glb', '預覽校準坐姿'), ('cast/Frame.glb', '預覽校準工位高度'))])
json.dump(man, open(H + '/manifest.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(OUT, ensure_ascii=False, indent=1, default=lambda x: x.item())); print(json.dumps(man['models'], ensure_ascii=False))
