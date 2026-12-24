# python3 hit.py <glb> ox oy oz tx ty tz：從 o 往 t 射一條線，印出打到的物件、位置與材質（查破洞、黑面用）
import bpy,sys; from mathutils import Vector as V
f,*a=sys.argv[1:]; a=list(map(float,a)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
o=V((a[0],-a[2],a[1])); t=V((a[3],-a[5],a[4])); dg=bpy.context.evaluated_depsgraph_get()
r=bpy.context.scene.ray_cast(dg,o,(t-o).normalized()); ob=r[4]
print(ob and (ob.name, tuple(round(x,2) for x in r[1]), ob.data.materials[ob.data.polygons[r[3]].material_index].name))
if ob:
    p=ob.data.polygons[r[3]]
    for l in ob.data.uv_layers: print(l.name,[tuple(round(x,3) for x in l.data[i].uv) for i in p.loop_indices])
    print([tuple(round(x,2) for x in ob.data.vertices[i].co) for i in p.vertices])
