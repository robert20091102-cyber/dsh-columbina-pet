"""預覽：重新匯入 GLB，在獨立 PREVIEW 集合打燈、算圖、降噪。各資料夾的 render_preview.py 只寫燈光與視角。"""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
C = lambda p: Vector((p[0], -p[2], p[1])); srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
class View:
    def __init__(s, file, glbs):
        s.here = os.path.dirname(os.path.abspath(file)); bpy.ops.wm.read_factory_settings(use_empty=True); s.objs = {}; s.base = {}
        for g in glbs: a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(s.here, g)); s.objs[g] = [o for o in bpy.data.objects if o not in a]
        s.col = bpy.data.collections.new('PREVIEW'); bpy.context.scene.collection.children.link(s.col); s.fog = None
        sc = s.sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 6; sc.cycles.sample_clamp_indirect = 4; sc.cycles.transparent_max_bounces = 16; sc.view_settings.view_transform = 'Standard'; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER' if False else 'OPEN_EXR'
        vl = bpy.context.view_layer; vl.use_pass_z = True; sc.render.image_settings.color_depth = '32'
    def move(s, f, d=(0, 0, 0), ry=0):
        """預覽時擺位（只動頂層節點）。"""
        for o in s.objs[f]:
            if not o.parent: s.base.setdefault(o.name, o.matrix_world.copy()); o.matrix_world = Matrix.Translation(C(d)) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ s.base[o.name]
        bpy.context.view_layer.update()
    def world(s, col, e, top=None):
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); bg.inputs[1].default_value = e; bg.inputs[0].default_value = (*srgb(col), 1)
        if top: t = nt.nodes.new('ShaderNodeTexCoord'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*srgb(col), 1); r.color_ramp.elements[1].color = (*srgb(top), 1); r.color_ramp.elements[1].position = .6; nt.links.new(t.outputs['Generated'], x.inputs[0]); nt.links.new(x.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
    def light(s, kind, at, to, col, e, **k):
        d = bpy.data.lights.new(kind, kind); d.color = srgb(col); d.energy = e; [setattr(d, a, b) for a, b in k.items()]; o = bpy.data.objects.new(kind, d); s.col.objects.link(o); o.location = C(at); o.rotation_euler = (C(to) - C(at)).to_track_quat('-Z', 'Y').to_euler(); return o
    def ground(s, col='#5a6062', size=40, rough=.7):
        me = bpy.data.meshes.new('gnd'); q = size / 6; pr = [(0, 0)] + [(q * k, 0) for k in (.5, 1)] + [(q + q * math.sin(a), q - q * math.cos(a)) for a in np.linspace(.1, 1.57, 12)] + [(2 * q, 3 * q)]; n = 64; me.from_pydata([(r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau), z - .001) for r, z in pr for i in range(n)], [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); m = bpy.data.materials.new('gnd'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*srgb(col), 1); b.inputs['Roughness'].default_value = rough; me.materials.append(m); s.col.objects.link(bpy.data.objects.new('gnd', me))
    def studio(s, r=2., col='#5b6365'):
        """道具攝影棚：主光、冷側光、輪廓光。r 為物件半徑。"""
        s.world('#8c9698', .35); s.ground(col, r * 30); k = r * r; a = dict(shape='RECTANGLE'); s.light('AREA', (-r * 1.5, r * 2.4, -r * 1.7), (0, r * .4, 0), '#fff1dc', 300 * k, size=r * 1.2, size_y=r * 1.2, **a); s.light('AREA', (r * 2.4, r * 1.3, -r * .9), (0, r * .4, 0), '#b9d0de', 130 * k, size=r * 1.6, size_y=r * 1.6, **a); s.light('AREA', (r * .4, r * 2.2, r * 2.4), (0, r * .4, 0), '#e6eef2', 240 * k, size=r * 1.4, size_y=r * .8, **a); s.light('AREA', (0, r * 1.2, -r * 3), (0, r * .4, 0), '#dfe6e8', 60 * k, size=r * 2, size_y=r * 2, **a)
    def shoot(s, views, key=.2):
        """views：名稱→dict(at,to,f 焦段 或 o 正交寬, w,h, n 樣本, hide 節點, pre 函式)。"""
        from pyoidn import denoise
        from PIL import Image
        K = float(os.environ.get('SCALE', 1)); SP = float(os.environ.get('SP', 1)); out = os.environ.get('OUT', s.here + '/preview'); os.makedirs(out, exist_ok=True); sc = s.sc
        for n in [a for a in sys.argv[1:] if a in views] or views:
            v = views[n]; d = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, d); s.col.objects.link(o); o.location = C(v['at']); o.rotation_euler = (C(v['to']) - C(v['at'])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; d.clip_start = .01; d.clip_end = 600
            if 'o' in v: d.type = 'ORTHO'; d.ortho_scale = v['o']
            if 'o' in v and v['at'][0] == v['to'][0] and v['at'][2] == v['to'][2]: o.rotation_euler = (0, 0, 0)
            d.lens = v.get('f', 35); hid = [q for q in bpy.data.objects if any(s.up(q, h) for h in v.get('hide', ()))]; [setattr(q, 'hide_render', True) for q in hid]; v.get('pre', lambda: None)(); sc.render.resolution_x, sc.render.resolution_y = int(v.get('w', 1600) * K), int(v.get('h', 900) * K); sc.cycles.samples = max(4, int(v.get('n', 48) * SP)); p = os.path.join(out, f'_{n}_{os.getpid()}.exr'); sc.render.filepath = p
            def shot(sp=None): sc.cycles.samples = sp or sc.cycles.samples; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = np.ascontiguousarray(a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]); bpy.data.images.remove(im); os.remove(p); return a
            a = denoise(np.clip(shot(), 0, 60), hdr=True)
            if s.fog and not v.get('nofog'):  # 遠景霧：用深度混色，只在預覽
                m = bpy.data.materials.get('_z') or bpy.data.materials.new('_z')
                if not m.use_nodes or 'zz' not in m.node_tree.nodes: m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); cd = nt.nodes.new('ShaderNodeCameraData'); em = nt.nodes.new('ShaderNodeEmission'); em.name = 'zz'; ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(cd.outputs[2], em.inputs[1]); nt.links.new(em.outputs[0], ou.inputs[0])
                vl = bpy.context.view_layer; vl.material_override = m; w = sc.world.node_tree; bg = next(q for q in w.nodes if q.type == 'BACKGROUND'); l = [(x.from_socket, x.to_socket) for x in bg.inputs[0].links]; [w.links.remove(x) for x in list(bg.inputs[0].links)]; c0, e0 = tuple(bg.inputs[0].default_value), bg.inputs[1].default_value; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1e4; z = shot(4)[..., 0]; vl.material_override = None; bg.inputs[0].default_value = c0; bg.inputs[1].default_value = e0; [w.links.new(*x) for x in l]
                col, d0, d1, mx = s.fog; t = np.clip((z - d0) / (d1 - d0), 0, 1) ** .8 * mx; t = np.where(z > 5e3, 0, t); a = a + (np.array(col) - a) * t[..., None]
            [setattr(q, 'hide_render', False) for q in hid]; v.get('post', lambda: None)(); a = np.maximum(a, 0); lum = np.exp(np.log(np.maximum(a.mean(2), 1e-3)).mean()); e = float(np.clip(v.get('key', key) / lum, .2, 8))
            c = a * e; c = c @ np.array([[.59719, .076, .0284], [.35458, .90834, .13383], [.04823, .01566, .83777]]); c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .432951) + .238081); c = np.clip(c @ np.array([[1.60475, -.10208, -.00327], [-.53108, 1.10813, -.07276], [-.07367, -.00605, 1.07602]]), 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((c * 255 + .5).astype(np.uint8)).save(os.path.join(out, n + '.png')); print('SHOT', n, f'{e:.2f}', flush=True)
    def up(s, o, name):
        while o: 
            if o.name == name: return True
            o = o.parent
        return False
