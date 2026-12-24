"""blender -b Yapi_Kutuphanesi.blend --python 9_kutuphane_aktar.py -> 03_kutuphane/<kategori>/<tip>.glb (LOD0/1/2 bir arada)"""
import bpy, os, json, shutil
KOK = os.path.dirname(os.path.dirname(bpy.data.filepath)); O = KOK+'/03_kutuphane/'; S = json.load(open(KOK+'/01_veri/islenmis/kutuphane.json')); sc = bpy.data.scenes.new('_a'); bpy.context.window.scene = sc if bpy.context.window else sc; K = []
for ad, b in S.items():
    os.makedirs(O+b['kategori'], exist_ok=True); obs = []
    for l in (0, 1, 2): o = bpy.data.objects.new(f'{ad}_L{l}', bpy.data.meshes[f'{ad}_LOD{l}']); sc.collection.objects.link(o); obs.append(o)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]): bpy.ops.export_scene.gltf(filepath=O+f"{b['kategori']}/{ad}.glb", export_format='GLB', use_active_scene=True, export_animations=False)
    [bpy.data.objects.remove(o) for o in obs]; K.append(dict(tip=ad, dosya=f"{b['kategori']}/{ad}.glb", kategori=b['kategori'], en_m=round(b['en'], 1), boy_m=round(b['boy'], 1), yukseklik_m=b['yukseklik'], kat=b['kat'], ucgen_lod=b['ucgen']))
json.dump(dict(not_='Köken taban ortasında, ön cephe -Y (glTF: +Z). Her GLB içinde _L0/_L1/_L2 düğümleri.', tipler=K), open(O+'katalog.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('KUTUPHANE', len(K))
