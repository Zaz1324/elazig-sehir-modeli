"""blender -b Elazig_Sehir.blend --python 8_goruntu.py -- <çıktı klasörü> [kamera ...]"""
import bpy, sys, time
a = sys.argv[sys.argv.index('--')+1:]; sc = bpy.context.scene
for o in sorted((o for o in bpy.data.objects if o.type == 'CAMERA'), key=lambda o: o.name):
    if len(a) > 1 and not any(o.name.startswith(k) for k in a[1:]): continue
    sc.camera = o; sc.render.filepath = f'{a[0]}/{o.name}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('goruntu', o.name, round(time.time()-t, 1))
