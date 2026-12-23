"""python render_preview.py 視角… ：重新匯入 pump.glb，在獨立的 PREVIEW 集合放燈光與相機，算圖到 preview/。"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); import bpy, numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'pump.glb')); sc = bpy.context.scene
PV = bpy.data.collections.new('PREVIEW'); sc.collection.children.link(PV); C = lambda p: Vector((p[0], -p[2], p[1]))
srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
def aim(o, at, to): o.location = C(at); o.rotation_euler = (C(to) - C(at)).to_track_quat('-Z', 'Y').to_euler()
def light(kind, at, to, col, e, **k):
    d = bpy.data.lights.new(kind, kind); d.color = srgb(col); d.energy = e; [setattr(d, a, b) for a, b in k.items()]; o = bpy.data.objects.new(kind, d); PV.objects.link(o); aim(o, at, to); return o
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*srgb('#8fa5b8'), 1); bg.inputs[1].default_value = .8
beam = light('SPOT', (-31.7, 22.9, -.7), (19, 0, 18), '#b9cede', 260000, spot_size=math.radians(9.5), spot_blend=.05, shadow_soft_size=.12)  # 唯一一束直射光，穿過西側缺玻璃的高窗
for i, (at, to) in enumerate((((-.3, 8.8, z), (12, 3, z)) for z in (3.6, 10.8, 18, 25.2, 32.4, 40))): light('AREA', at, to, '#a9bdcc', 1040, shape='RECTANGLE', size=5, size_y=2.5)
for z in (3.6, 10.8, 18, 25.2, 32.4, 40): light('AREA', (48.3, 8.8, z), (36, 3, z), '#a3b4c2', 800, shape='RECTANGLE', size=5, size_y=2.5)
for x in (4.8, 14.4, 33.6, 43.2): light('AREA', (x, 8.8, -.3), (x, 3, 12), '#a9bdcc', 960, shape='RECTANGLE', size=5, size_y=2.5); light('AREA', (x, 8.8, 46.3), (x, 3, 34), '#a3b4c2', 800, shape='RECTANGLE', size=5, size_y=2.5)
light('SPOT', (-.22, 4.7, 40), (1.6, 0, 40), '#ffb566', 1500, spot_size=math.radians(150), spot_blend=.9, shadow_soft_size=.1); light('POINT', (-1.8, 3.2, 40), (0, 0, 0), '#ffb566', 110, shadow_soft_size=.2)
VIEWS = {  # 名稱: (位置, 目標, 焦段或正交寬, 寬, 高, 樣本)
 'entry': ((24, 1.65, 39), (24, 2.9, 0), 24, 1600, 900, 96), 'pump': ((14.6, 1.75, 29.8), (9.2, 1.75, 24), 30, 1600, 900, 96), 'plan': ((24, 60, 23), (24, 0, 23), 'o', 1470, 1410, 48),
 'exit': ((14, 1.65, 38.2), (0, 2.1, 40), 26, 1600, 900, 80), 'gauge': ((21.6, 2.6, 5.4), (24, 5.3, 0), 34, 1400, 900, 80), 'shaft': ((14.3, 2.15, 25.3), (11.0, 1.88, 23.75), 45, 1400, 900, 80), 'east': ((27, 1.65, 31), (38, 1.6, 24), 28, 1400, 800, 64), 'lid': ((18.4, 2.1, 35.2), (17.2, .8, 32), 35, 1200, 800, 64), 'mark': ((11, 1.65, 15.6), (11, 0, 12.8), 30, 1200, 800, 64), 'high': ((5, 8.5, 43), (28, 2, 12), 22, 1600, 900, 64), 'heavy': ((24, 2.15, 39), (24, 2.9, 0), 24, 1600, 900, 64), 'north': ((14, 1.65, 6), (22, 2.2, -.4), 26, 1400, 800, 64), 'west': ((3, 1.65, 33), (4.5, 1.6, 10), 24, 1400, 800, 48)}
if 'entry' in sys.argv[1:] or len(sys.argv) == 1:  # 進場圖加一點空氣感，讓光束看得見
    me = bpy.data.meshes.new('air'); v = [C((x, y, z)) for x in (-.4, 48.4) for y in (-.5, 11.9) for z in (-.4, 38.2)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); AIR = bpy.data.objects.new('air', me); PV.objects.link(AIR); m = bpy.data.materials.new('air'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); q = nt.nodes.new('ShaderNodeVolumeScatter'); q.inputs['Density'].default_value = .006; nt.links.new(q.outputs[0], o.inputs['Volume']); me.materials.append(m)
else: AIR = None
K = float(os.environ.get('SCALE', 1)); SP = float(os.environ.get('SP', 1)); os.makedirs(os.environ.get('OUT', HERE + '/preview'), exist_ok=True)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 6; sc.cycles.sample_clamp_indirect = 4; sc.cycles.transparent_max_bounces = 12; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.use_persistent_data = True
vl = bpy.context.view_layer; vl.use_pass_normal = True; vl.cycles.denoising_store_passes = True
from pyoidn import denoise
from PIL import Image
def aces(x, e): c = x * e; c = c @ np.array([[.59719, .076, .0284], [.35458, .90834, .13383], [.04823, .01566, .83777]]); c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .432951) + .238081); c = np.clip(c @ np.array([[1.60475, -.10208, -.00327], [-.53108, 1.10813, -.07276], [-.07367, -.00605, 1.07602]]), 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
for n in sys.argv[1:] or VIEWS:
    at, to, f, W, H, sp = VIEWS[n]; d = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, d); PV.objects.link(o); aim(o, at, to); sc.camera = o; d.clip_end = 200
    hid = [q for q in bpy.data.objects if n in ('plan', ) and (q.name == 'Roof' or (q.parent and q.parent.name in ('Roof', 'Crane')))]
    if AIR: AIR.hide_render = n != 'entry'
    if f == 'o': d.type = 'ORTHO'; d.ortho_scale = 49 * max(1, W / H) + .5; o.rotation_euler = (0, 0, 0)
    else: d.lens = f
    [setattr(q, 'hide_render', True) for q in hid]; sc.render.resolution_x, sc.render.resolution_y = int(W * K), int(H * K); sc.cycles.samples = max(4, int(sp * SP)); p = f"/tmp/_pv_{os.getpid()}.exr"; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); [setattr(q, 'hide_render', False) for q in hid]
    im = bpy.data.images.load(p); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = np.ascontiguousarray(a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]); bpy.data.images.remove(im); os.remove(p); a = denoise(np.clip(a, 0, 100), hdr=True)
    lum = np.exp(np.log(np.maximum(a.mean(2), 1e-3)).mean()); e = float(np.clip(.2 / lum, .5, 6)); Image.fromarray((aces(a, e) * 255 + .5).astype(np.uint8)).save(os.path.join(os.environ.get('OUT', HERE + '/preview'), n + '.png')); print(n, f'曝光 {e:.2f}', flush=True)
