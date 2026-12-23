"""各場地共用的算圖流程。cfg：here、id、OFF、SIZE、fog、world、sun、look(v, 段)、views、mob、boss。
python render.py <Room|Sim|A|B|B2|C|D|Whole|WholeB2> [視角…]"""
from view import *
from near import near
def figure(v, x, z, y=0, body='#23262c', hair='#c9ced2', weapon=None, h=1.75):
    """首領替身（只在預覽）：深衣淺髮的比例人，可加長兵器 [(起點), (終點), 半徑, 色]。"""
    v.dummy(x, z, y, body, h); m = bpy.data.materials.new('_h'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*srgb(hair), 1); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.155 * h / 1.75, location=C((x, y + 1.67 * h / 1.75, z - .03))); o = bpy.context.object; o.scale = (1, 1, .95); o.data.materials.append(m); o.name = '_hair'
    for a, b, r, c in weapon or ():
        q = bpy.data.materials.new('_w'); q.use_nodes = True; next(n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*srgb(c), 1); a, b = C((x + a[0], y + a[1], z + a[2])), C((x + b[0], y + b[1], z + b[2])); bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=(b - a).length, location=(a + b) / 2, rotation=(b - a).to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(q)
def turn(name, axis, deg): o = bpy.data.objects[name]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = o.rotation_quaternion @ Matrix.Rotation(math.radians(deg), 4, axis).to_quaternion()
def slide(name, d): bpy.data.objects[name].location += C(d)
def main(cfg):
    here, fid, OFF, SIZE = cfg['here'], cfg['id'], cfg['OFF'], cfg['SIZE']; a = sys.argv.pop(1); want = [q for q in sys.argv[1:]]
    def stage(parts, far=None):
        v = View(here, {f'{fid}_{p}.glb': OFF.get(p, (0, 0)) for p in parts}, far or cfg['fog']); v.world(*cfg['world']); s = cfg['sun']; v.light('SUN', s[0], (0, 0, 0), s[1], s[2], angle=s[3] if len(s) > 3 else .009); cfg.get('look') and [cfg['look'](v, p, OFF.get(p, (0, 0))) for p in parts]; return v
    top = dict(w=1500, h=1000); P = cfg['room']['spec']; W, D = P['size']; px, pz = P['p']; hide = tuple(cfg.get('hide_plan', ())) + ('Sky',)
    if a in ('Room', 'Sim'):
        v = stage(['Room'] + ([x for x in ('Seal', 'Curtain') + tuple(cfg.get('extra', ())) if os.path.exists(f'{here}/{fid}_{x}.glb')] if a == 'Sim' else [])); cfg['boss'](v); al = ((-4, 0, 'rin'), (4, 0, 'bastion'), (-2, 2.5, 'vesper'), (2, 2.5, 'iris')); e = P['e'][0]
        [v.char(n, px + dx, pz + dz, face=e) for dx, dz, n in (al if a == 'Sim' else ((-4, -4.5, 'rin'), (4.4, -5, 'bastion')))]; V_ = dict(cfg['sim'] if a == 'Sim' else cfg['views'])
        if a == 'Room': V_['room_plan'] = dict(at=(W / 2, 90, D / 2), to=(W / 2, 0, D / 2), o=max(W * 1.35, D * 1.35 * 1.5), hide=hide, **top); E = V_['room_entry']; V_['room_neutral'] = dict(E, neutral=1); V_.update(near(v.roots[f'{fid}_Room.glb'], 'room', 4))
        v.shoot(V_)
    elif a.startswith('Whole'):
        L = ['Room', 'D', 'C', 'B2' if a == 'WholeB2' else 'B', 'A']; zz = OFF['A'][1] + SIZE['A'][1]; F_ = cfg['fog']; v = stage([p for p in L if os.path.exists(f'{here}/{fid}_{p}.glb')], far=(F_[0], zz * .9, zz * 2.6, F_[3] * .7));   # 俯瞰全圖時霧要退到路線後面
        n = a.lower().replace('b2', '_b2'); v.shoot({n: dict(at=(px - zz * .42, zz * .36, zz * .9), to=(px, 0, zz * .47), fov=43, w=1800, h=1000, hide=hide), n + '_plan': dict(at=(px, 200, zz / 2), to=(px, 0, zz / 2), o=zz * 1.12, w=900, h=1800, hide=hide)})
    else:
        x0, z0 = OFF[a]; v = stage([a] + [q for q in [dict(D='Room', C='D', B='C', B2='C', A='B')[a]] if os.path.exists(f'{here}/{fid}_{q}.glb')]); q = lambda p: (p[0] + x0, p[1], p[2] + z0); [v.char(c, x + x0, z + z0, y, face=(x + x0, z + z0 + 40)) if c != 'x' else v.dummy(x + x0, z + z0, y, '#3a2f35') for c, x, y, z in cfg['mob'].get(a, ())]; W, D = SIZE[a]; V_ = {k: dict(at=q(t[0]), to=q(t[1]), fov=60, **(t[2] if len(t) > 2 else {})) for k, t in cfg['segs'][a].items()}; V_[a.lower() + '_high'] = dict(at=q((-D * .36 - 4, D * .42 + 4, D * 1.02)), to=q((W / 2, 0, D * .44)), fov=48, hide=hide, **top)
        if a == 'D': [v.char(n, x0 + x, z0 + z, face=(x0 + 8, 0)) for n, x, z in (('rin', 5.4, 6.2), ('bastion', 10.8, 6), ('vesper', 5.2, 9.6), ('iris', 10.6, 9.8))]
        V_.update(near(v.roots[f'{fid}_{a}.glb'], a.lower())); v.shoot(V_)
