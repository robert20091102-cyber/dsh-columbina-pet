"""預覽：重新匯入 GLB 後打燈算圖。燈光、霧、比例人都只在這裡，不進模型。
python render.py <視角…>；環境變數 SCALE 縮放、SPP 取樣、OUT 輸出資料夾、CHARS 角色 GLB 資料夾。"""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from PIL import Image
C = lambda p: Vector((p[0], -p[2], p[1])); srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
class View:
    def __init__(s, here, glbs, fog=None):
        """glbs：{檔名: (x, z) 世界位移}。"""
        s.here = here; bpy.ops.wm.read_factory_settings(use_empty=True); s.roots = {}
        for f, (x, z) in glbs.items():
            a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(here, f)); new = set(bpy.data.objects) - a
            for o in new:
                if not o.parent: o.location = C((x, 0, z)); s.roots[f] = o
        s.col = bpy.data.collections.new('PREVIEW'); sc = s.sc = bpy.context.scene; sc.collection.children.link(s.col); sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.max_bounces = 5; c.diffuse_bounces = 3; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 3; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.caustics_reflective = c.caustics_refractive = False; sc.view_settings.view_transform = 'Standard'; sc.render.use_persistent_data = True
        for o in bpy.data.objects:
            if o.name.startswith('Sky') and o.type == 'MESH': o.visible_shadow = o.visible_diffuse = False
        skies = [o for o in bpy.data.objects if o.name.startswith('Sky') and o.type == 'MESH']; [setattr(o, 'hide_render', True) for o in skies[1:]]
        for n in ('City', 'Landmark_Arch_1', 'Landmark_Arch_2'):   # 多段同時載入時遠景只留一份
            for o in [o for o in bpy.data.objects if o.name.startswith(n) and o.type == 'MESH'][1:]: o.hide_render = True
        W = [o for o in bpy.data.objects if o.name.startswith('SharedWorld')]; keep = next((o for o in W if 'Room' in (o.parent.parent or o.parent).name), W[0] if W else None)   # 共用外景只留一份，優先留房間那份
        for w in W:
            for o in w.children_recursive:
                if o.type == 'MESH' and w is not keep: o.hide_render = True
                elif o.type == 'MESH' and o.name.startswith('Sky'): o.hide_render = False
        if keep: [setattr(o, 'hide_render', True) for o in skies if o not in keep.children_recursive]
        s.nofog = {'_sky'}
        if fog: s.fog(*fog)
    def fog(s, col, d0, d1, mx):
        """深度混色的遠景霧，只作用在相機光線。"""
        for m in list(bpy.data.materials):
            if not m.use_nodes or m.name.startswith('Sky'): continue
            nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
            if not out or not out.inputs[0].links: continue
            src = out.inputs[0].links[0].from_socket; N = nt.nodes.new; cd = N('ShaderNodeCameraData'); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; [setattr(mr.inputs[i], 'default_value', v) for i, v in ((1, d0), (2, d1), (3, 0), (4, mx))]; lp = N('ShaderNodeLightPath'); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(col), 1); mx_ = N('ShaderNodeMixShader'); L = nt.links.new; L(cd.outputs[2], mr.inputs[0]); L(mr.outputs[0], mu.inputs[0]); L(lp.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx_.inputs[0]); L(src, mx_.inputs[1]); L(em.outputs[0], mx_.inputs[2])
            a = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if a and a.inputs['Alpha'].links: tb = N('ShaderNodeBsdfTransparent'); m2 = N('ShaderNodeMixShader'); L(a.inputs['Alpha'].links[0].from_socket, m2.inputs[0]); L(tb.outputs[0], m2.inputs[1]); L(em.outputs[0], m2.inputs[2]); L(m2.outputs[0], mx_.inputs[2])
            L(mx_.outputs[0], out.inputs[0])
    def world(s, hor, zen, e=1., gnd=None):
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); t = nt.nodes.new('ShaderNodeTexCoord'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); q = r.color_ramp.elements; q[0].position = .42; q[0].color = (*srgb(gnd or hor), 1); q[1].position = 1; q[1].color = (*srgb(zen), 1); k = q.new(.5); k.color = (*srgb(hor), 1); a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .5; a.inputs[2].default_value = .5; nt.links.new(t.outputs['Generated'], x.inputs[0]); nt.links.new(x.outputs[2], a.inputs[0]); nt.links.new(a.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = e; s.bg = bg
    def light(s, kind, at, to, col, e, **k):
        d = bpy.data.lights.new(kind, kind); d.color = srgb(col); d.energy = e; [setattr(d, a, b) for a, b in k.items()]; o = bpy.data.objects.new(kind, d); s.col.objects.link(o); o.location = C(at); o.rotation_euler = (C(to) - C(at)).to_track_quat('-Z', 'Y').to_euler(); return o
    def neutral(s, on):
        """中性光：白光、無色偏，用來核對底色本身的明暗分層。"""
        if on: s.keep = [(l, tuple(l.color), l.energy) for l in bpy.data.lights]; [(setattr(l, 'color', (1, 1, 1)), setattr(l, 'energy', l.energy * .55)) for l in bpy.data.lights]; r = next(n for n in s.sc.world.node_tree.nodes if n.type == 'VALTORGB'); s.kr = [tuple(e.color) for e in r.color_ramp.elements]; [setattr(e, 'color', (.8, .8, .8, 1)) for e in r.color_ramp.elements]
        else: [(setattr(l, 'color', c), setattr(l, 'energy', e)) for l, c, e in s.keep]; r = next(n for n in s.sc.world.node_tree.nodes if n.type == 'VALTORGB'); [setattr(e, 'color', c) for e, c in zip(r.color_ramp.elements, s.kr)]
    def char(s, name, x, z, y=0, face=(0, 0)):
        """放一個既有角色；面向 face 指定的地面點。"""
        d = os.environ.get('CHARS', ''); f = os.path.join(d, f'char_{name}.glb')
        if not os.path.exists(f): return s.dummy(x, z, y, '#39444a')
        a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in a]; m = bpy.data.materials.get('_char')
        if not m: m = bpy.data.materials.new('_char'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; nt.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
        th = math.degrees(math.atan2(face[0] - x, face[1] - z)); E = bpy.data.objects.new('_who', None); s.col.objects.link(E); E.location = C((x, y, z)); E.rotation_euler = (0, 0, math.radians(th))
        for o in new:
            if o.name.endswith('_line') or '_line' in o.name: o.hide_render = True
            if o.type == 'MESH' and '_line' not in o.name:
                me = o.data; v = m.node_tree.nodes.get('Color Attribute'); ca = me.color_attributes
                if ca: v.layer_name = ca[0].name
                for i, sl in enumerate(o.material_slots):
                    if 'glow' not in sl.material.name: sl.material = m
            if not o.parent: o.parent = E
        return E
    def dummy(s, x, z, y=0, col='#2a2d33', h=1.75):
        """比例人（只在預覽）。"""
        m = bpy.data.materials.new('_d'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*srgb(col), 1); b.inputs['Roughness'].default_value = .7
        def lathe(pr, off=(0, 0, 0), n=16): me = bpy.data.meshes.new('d'); me.from_pydata([(r * math.cos(i / n * math.tau) + off[0], r * math.sin(i / n * math.tau) - off[2], q + off[1]) for q, r in pr for i in range(n)], [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new('_d', me); s.col.objects.link(o); o.location = C((x, y, z)); return o
        k = h / 1.75; [lathe([(a * k, r * k) for a, r in p], [q * k for q in f]) for p, f in (([(0, .1), (.45, .1), (.9, .13)], (-.12, 0, 0)), ([(0, .1), (.45, .1), (.9, .13)], (.12, 0, 0)), ([(.85, .2), (1.1, .19), (1.38, .25), (1.48, .1)], (0, 0, 0)), ([(1.46, .06), (1.52, .115), (1.63, .13), (1.72, .09), (1.75, .01)], (0, 0, 0)), ([(.8, .05), (1.1, .06), (1.42, .07)], (-.31, 0, 0)), ([(.8, .05), (1.1, .06), (1.42, .07)], (.31, 0, 0)))]
    def briar(s, x, z, y=.9, scythe=(1.9, 1.0)):
        """斗篷女替身：深色長裙懸浮比例人，鐮刀離身。"""
        m = bpy.data.materials.new('_b'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*srgb('#23222b'), 1); b.inputs['Roughness'].default_value = .75; r2 = bpy.data.materials.new('_r'); r2.use_nodes = True; q = next(n for n in r2.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = (*srgb('#7a2230'), 1)
        def obj(v, f, mt=m, sm=True): me = bpy.data.meshes.new('b'); me.from_pydata([C(p) for p in v], [], f); me.materials.append(mt); me.polygons.foreach_set('use_smooth', [sm] * len(f)); o = bpy.data.objects.new('_b', me); s.col.objects.link(o); o.location = C((x, y, z))
        n = 22; pr = [(0, .62, .2), (.25, .5, .1), (.6, .34, .03), (.95, .19, 0), (1.2, .22, 0), (1.36, .3, 0), (1.44, .17, 0), (1.5, .16, 0), (1.66, .19, 0), (1.82, .12, 0), (1.92, .01, 0)]; v = [((r + w * .4 * math.sin(i * 5 / n * math.tau)) * math.cos(i / n * math.tau), h - w * .8 * (i % 2), (r + w * .4 * math.sin(i * 5 / n * math.tau)) * .8 * math.sin(i / n * math.tau)) for h, r, w in pr for i in range(n)]; obj(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(pr) - 1) for i in range(n)])
        for e in (-1, 1): a, b_ = Vector((e * .27, 1.36, 0)), Vector((e * .62, .98, .18)); d = (b_ - a).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = d.cross(u); obj([a + d * t + (u * math.cos(i / 8 * math.tau) + w * math.sin(i / 8 * math.tau)) * r for t, r in ((0, .08), (.35, .06), (.54, .1)) for i in range(8)], [(j * 8 + i, (j + 1) * 8 + i, (j + 1) * 8 + (i + 1) % 8, j * 8 + (i + 1) % 8) for j in range(2) for i in range(8)])
        sx, sy = scythe; t = .025; obj([(sx + a, sy + h, c) for h in (-.6, 1.5) for a, c in ((-t, -t), (t, -t), (t, t), (-t, t))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, False); k = 12; pts = []
        for i in range(k + 1): f = i / k; a = math.radians(95 + 95 * f); pts += [(sx + .0 + 1.25 * math.cos(a) * 1. + .05, sy + .45 + 1.05 * math.sin(a), .0), (sx + (1.25 - .34 * (1 - f)) * math.cos(a) + .05, sy + .45 + (1.05 - .34 * (1 - f)) * math.sin(a), 0)]
        obj(pts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)], r2, False)
    def shoot(s, views, exposure=1.):
        k = float(os.environ.get('SCALE', 1)); spp = int(os.environ.get('SPP', 48)); out = os.environ.get('OUT', s.here + '/preview'); os.makedirs(out, exist_ok=True); sc = s.sc; L = [a for a in sys.argv[1:] if a in views] or list(views)
        for n in L:
            v = views[n]; d = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, d); s.col.objects.link(o); o.location = C(v['at']); o.rotation_euler = (C(v['to']) - C(v['at'])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; d.clip_start = .05; d.clip_end = 2000; sc.render.resolution_x, sc.render.resolution_y = int(v.get('w', 1600) * k), int(v.get('h', 900) * k)
            if 'o' in v: d.type = 'ORTHO'; d.ortho_scale = v['o']; v.get('plan', 1) and setattr(o, 'rotation_euler', (0, 0, 0))
            elif 'fov' in v: d.sensor_fit = 'VERTICAL'; d.angle = math.radians(v['fov'])
            else: d.lens = v.get('f', 24)
            hid = [q for q in bpy.data.objects if not q.hide_render and any(s.up(q, h) for h in v.get('hide', ()))]; [setattr(q, 'hide_render', True) for q in hid]; v.get('pre', lambda: None)(); v.get('neutral') and s.neutral(True); sc.cycles.samples = int(v.get('n', 1) * spp); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.render.image_settings.file_format = 'OPEN_EXR'; p = os.path.join(out, f'_{n}_{os.getpid()}.exr'); sc.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]; bpy.data.images.remove(im); os.remove(p); v.get('neutral') and s.neutral(False); [setattr(q, 'hide_render', False) for q in hid]
            a = np.maximum(a, 0); ev = v.get('ev', exposure) * (float(np.clip(.17 / max(1e-3, np.median(a.mean(-1))), 1, 2.6)) if '_near' in n else 1)   # 近照依畫面中位亮度補曝光
            if '_near' in n and float(np.median(a.mean(-1))) < .012: print('SKIP', n, '死角太暗'); continue
            a = a * ev; a = np.where(a < .6, a, .6 + .4 * (1 - np.exp(-(a - .6) / .4))); a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, n + '.png')); print('SHOT', n, flush=True)
    @staticmethod
    def up(o, name):
        while o:
            if o.name == name or o.name.startswith(name + '.'): return True
            o = o.parent
        return False
