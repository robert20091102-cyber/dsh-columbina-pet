"""光照烘焙：剔除玩家看不到的面 → 展 UV → Cycles 算燈光與全域反彈 → OIDN 降噪 → WebP。
太陽／月光的直射不烘進去，留給網頁即時陰影；反彈光則包含它。"""
import math, os, time
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
RANGE = 8.0  # 存成 (E/π/RANGE)^(1/3)，暗部才不會斷階；網頁端還原
conv = lambda p: Vector((p[0], -p[2], p[1]))

def cull(ob, eyes):
    """從可走範圍取樣的眼點往每個面打線，全看不到就刪；省下面數與貼圖解析度。回傳被刪部分（只當遮蔽物）。"""
    me = ob.data; V = [v.co.copy() for v in me.vertices]; tree = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in me.polygons]); eyes = [conv(e) for e in eyes]; dead = []
    for p in me.polygons:
        n = p.normal; c = p.center; vs = [V[i] for i in p.vertices]
        pts = [c + n * .004] + [c.lerp(v, .92) + n * .004 for v in vs]
        if p.area > 3: pts += [a.lerp(b, .5).lerp(c, .3) + n * .004 for a, b in zip(vs, vs[1:] + vs[:1])]
        ok = False
        for q in pts:
            for e in sorted(eyes, key=lambda e: (e - q).length_squared)[:14] + eyes[::5]:
                d = e - q
                if d.dot(n) <= 0: continue
                L = d.length
                if tree.ray_cast(q, d / L, L - .01)[0] is None: ok = True; break
            if ok: break
        if not ok: dead.append(p.index)
    import bmesh
    other = ob.copy(); other.data = me.copy(); bpy.context.collection.objects.link(other); dead = set(dead)
    for o, kill in ((ob, dead), (other, set(range(len(me.polygons))) - dead)):
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in kill], context='FACES'); bm.to_mesh(o.data); bm.free()
    return other, len(dead)

def light(kind, at, to, col, power, **k):
    d = bpy.data.lights.new(kind, kind); d.color = col; d.energy = power
    for a, b in k.items(): setattr(d, a, b)
    o = bpy.data.objects.new(kind, d); bpy.context.collection.objects.link(o); o.location = conv(at); o.rotation_euler = (conv(to) - conv(at)).to_track_quat('-Z', 'Y').to_euler(); return o

def srgb(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))

def target(ob, img, albedo=True):
    m = bpy.data.materials.new('bake'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(b.outputs[0], o.inputs[0])
    if albedo: v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; nt.links.new(v.outputs[0], b.inputs[0])
    if img: t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.nodes.active = t; t.select = True
    old = [s.material for s in ob.material_slots]
    for s in ob.material_slots: s.material = m
    if not old: ob.data.materials.append(m)
    return old

def dilate(a, mask, n):
    from scipy import ndimage as nd
    i = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True); return a[i[0], i[1]]

def run(name, ob, extra, L, lamps, size, out, res, spp):
    t0 = time.time(); os.makedirs(out, exist_ok=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 6; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = False
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = srgb(L['sky']) + (1,); bg.inputs[1].default_value = L.get('ambient', 0)
    for o in bpy.data.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='FRACTION', margin=1.6 / res, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    for e in extra: target(e, None)
    W, D = size; sun = light('SUN', [W / 2 + L['sun'][0], L['sun'][1], D / 2 + L['sun'][2]], [W / 2, 0, D / 2], srgb(L['sunCol']), L['sunPow'], angle=.02)
    for a in lamps:
        if a['kind'] == 'spot': light('SPOT', a['at'], a.get('to', [a['at'][0], 0, a['at'][2]]), srgb(a['col']), a['pow'] * 12, spot_size=math.radians(a.get('cone', 120)), spot_blend=.8, shadow_soft_size=.22)
        elif a['kind'] == 'point': light('POINT', a['at'], [a['at'][0], 0, a['at'][2]], srgb(a['col']), a['pow'] * 12, shadow_soft_size=a.get('r', .15))
        else: light('AREA', a['at'], a['to'], srgb(a['col']), a['pow'] * 12, shape='RECTANGLE', size=a['w'], size_y=a['h'])
    pr = 160; img = bpy.data.images.new('lm', res, res, float_buffer=True, alpha=True); old = target(ob, img)
    me = bpy.data.meshes.new('probe'); me.from_pydata([conv((0, 1.15, 0)), conv((0, 1.15, D)), conv((W, 1.15, D)), conv((W, 1.15, 0))], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UV')
    for i, q in enumerate(((0, 1), (0, 0), (1, 0), (1, 1))): uv.data[i].uv = q
    pb = bpy.data.objects.new('probe', me); bpy.context.collection.objects.link(pb); pim = bpy.data.images.new('pr', pr, pr, float_buffer=True, alpha=True); target(pb, pim, False)
    for k in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission', 'visible_volume_scatter'): setattr(pb, k, False)
    def bake(o, im, s, mode):
        for q in bpy.data.objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = s; im.generated_color = (0, 0, 0, 0)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter=mode, margin=0, use_clear=True); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[::-1].copy()
    pb.hide_render = True; ind = bake(ob, img, spp, {'INDIRECT'}); sun.hide_render = True; dr = bake(ob, img, max(8, spp // 2), {'DIRECT'}); sun.hide_render = False
    pb.hide_render = False; pi = bake(pb, pim, 96, {'INDIRECT'}); sun.hide_render = True; pd = bake(pb, pim, 48, {'DIRECT'}); sun.hide_render = False
    from pyoidn import denoise; from PIL import Image; mask = ind[..., 3] > .5; pack = []
    for a in (ind, dr): q = dilate(a[..., :3], mask, 8); pack.append(denoise(np.ascontiguousarray(np.clip(q, 0, 60)), filter_type='RTLightmap'))
    lm = dilate(pack[0] + pack[1], mask, 8)
    def save(a, f, q): v = np.clip(a / RANGE, 0, 1) ** (1 / 3); Image.fromarray((v * 255 + .5).astype(np.uint8)).save(os.path.join(out, f), quality=q, method=6)
    save(lm, name + '_lm.webp', 90)
    p = pi[..., :3] + pd[..., :3]; ok = p.sum(2) > .004; from scipy import ndimage as nd; p = dilate(p, ok, 8); p = nd.gaussian_filter(p, (1, 1, 0)); save(p, name + '_probe.webp', 95)
    for s, m in zip(ob.material_slots, old): s.material = m
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' or o is pb: bpy.data.objects.remove(o)
    print(f'{name} 烘焙 {res}px/{spp}spp：{time.time() - t0:.0f} 秒，使用率 {mask.mean():.0%}，平均亮度 {lm[mask].mean():.2f}', flush=True)
