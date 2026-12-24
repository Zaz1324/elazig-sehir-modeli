"""Sahnenin şu anki halini 04_oyun klasörüne aktarır (panelden 'Oyuna aktar' ya da: blender -b Elazig_Sehir.blend --python 7_aktar.py)."""
import bpy, os, json, zlib, struct, numpy as np
KOK = globals().get('KOK') or os.path.dirname(os.path.dirname(bpy.data.filepath)); O = KOK+'/04_oyun/'; XM, YM, AD_, NX, NY = 6500., 4000., 10., 1301, 801
for k in ('zemin', 'yollar', 'yerlesim'): os.makedirs(O+k, exist_ok=True)
def png16(yol, a):
    h, w = a.shape; ham = b''.join(b'\0'+a[i].astype('>u2').tobytes() for i in range(h)); c = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d)); open(yol, 'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR', struct.pack('>IIBBBBB', w, h, 16, 0, 0, 0, 0))+c(b'IDAT', zlib.compress(ham, 9))+c(b'IEND', b''))
zo = bpy.data.objects['ZEMIN_Elazig'].data; co = np.empty(len(zo.vertices)*3, 'f4'); zo.vertices.foreach_get('co', co); Z = co.reshape(-1, 3)[:, 2].reshape(NY, NX)
a, b = float(np.floor(Z.min())), float(np.ceil(Z.max())); png16(O+'zemin/yukseklik_16bit.png', np.round((Z[::-1]-a)/(b-a)*65535)); json.dump(dict(genislik_m=2*XM, boy_m=2*YM, adim_m=AD_, piksel=[NX, NY], z_min=a, z_maks=b, sifir_kotu_deniz_seviyesi_m=1000, formul='z = z_min + piksel/65535*(z_maks-z_min)', satir_sirasi='üst satır = kuzey', merkez_utm37n=[518000, 4281000]), open(O+'zemin/yukseklik_16bit.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
# --- yapılar ve noktalar
Y = []
for o in bpy.data.collections['YAPILAR'].all_objects:
    if o.type != 'MESH': continue
    x, y, z = o.location; t = o.get('tip', o.name); Y.append(dict(id=int(o.get('id', -1)), tip=o.data.name if t == 'Kopru' else t, kategori=o.get('kategori'), ad=o.get('ad'), kat=int(o.get('kat', 1)), kaynak=o.get('kaynak', 'elle'), konum=[round(x, 2), round(y, 2), round(z, 2)], aci=round(o.rotation_euler[2], 4), olcek=[round(q, 3) for q in o.scale], parca=[int((x+XM)//1000), int((y+YM)//1000)]))
json.dump(dict(aciklama='Konum metre, Z yukarı, X doğu, Y kuzey. glTF/Unity/Godot gibi Y-yukarı motorlarda: (x, z, -y). aci: Z ekseni etrafında radyan.', sayi=len(Y), yapilar=Y), open(O+'yerlesim/yapilar.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
N = {}
for o in bpy.data.collections['BITKI_ve_SOKAK'].objects:
    if o.type != 'MESH' or 'tipler' not in o.data: continue
    m = o.data; n = len(m.vertices); c = np.empty(n*3, 'f4'); m.vertices.foreach_get('co', c); c = c.reshape(-1, 3); r, s, t = np.empty(n, 'f4'), np.empty(n, 'f4'), np.empty(n, 'i4'); m.attributes['aci'].data.foreach_get('value', r); m.attributes['olcek'].data.foreach_get('value', s); m.attributes['tip'].data.foreach_get('value', t)
    for i, ad in enumerate(m['tipler']): k = t == i; N[ad] = np.c_[c[k], r[k], s[k]].round(2).tolist()
N = {k: [[round(float(e), 2) for e in q] for q in v] for k, v in N.items()}; json.dump(dict(bicim='[x, y, z, aci, olcek]', **N), open(O+'yerlesim/bitki_arac_lamba.json', 'w'), separators=(',', ':'))
# --- zemin parçaları (LOD0 10 m, LOD1 20 m, LOD2 50 m, etekli) + yollar
sc = bpy.data.scenes.new('_aktar'); eski = bpy.context.window.scene if bpy.context.window else None
if eski: bpy.context.window.scene = sc
def orgu(ad, v, f, uv, mat):
    me = bpy.data.meshes.new(ad); me.from_pydata(v.tolist(), [], f.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[f.ravel()].astype('f4').ravel()); me.polygons.foreach_set('use_smooth', [True]*len(f)); me.materials.append(mat); me.update(); return me
gy, gx = np.gradient(Z, AD_); NRM = np.dstack([-gx, -gy, np.ones_like(Z)]); NRM /= np.linalg.norm(NRM, axis=2)[..., None]
def disa(yol, obs, **k):
    ort = dict(filepath=yol, export_format='GLB', use_active_scene=True, export_apply=False, export_animations=False, export_yup=True, export_image_format='AUTO')
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]): bpy.ops.export_scene.gltf(**ort)
    for o in obs: 
        m = o.data; bpy.data.objects.remove(o)
        if m.users == 0 and k.get('sil'): bpy.data.meshes.remove(m)
YO = {}
for o in bpy.data.collections['YOLLAR'].all_objects: YO.setdefault(tuple(int(q) for q in o.name.split('_')[1:3]), []).append(o)
top = [0, 0, 0]
for i in range(13):
    for j in range(8):
        mt = bpy.data.materials.new(f'M_Zemin_{i:02d}_{j:02d}'); mt.use_nodes = True; nt = mt.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value = .97; im = bpy.data.images.load(KOK+f'/02_blender/dokular/zemin/zemin_{i:02d}_{j:02d}.jpg'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; nt.links.new(t.outputs[0], bs.inputs['Base Color']); obs = []
        for l, ad in enumerate((1, 2, 5)):
            jj, ii = np.arange(j*100, j*100+101, ad), np.arange(i*100, i*100+101, ad); n = len(ii); I, J = np.meshgrid(ii, jj); v = np.dstack([(I-i*100)*AD_, (J-j*100)*AD_, Z[J, I]]).reshape(-1, 3); uv = np.c_[(v[:, 0]/1000), (v[:, 1]/1000)]; nr = NRM[J, I].reshape(-1, 3)
            jq, iq = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing='ij'); q = (jq*n+iq).ravel(); f = np.r_[np.c_[q, q+1, q+n+1], np.c_[q, q+n+1, q+n]]
            kn = np.r_[np.arange(n), np.arange(2*n-1, n*n, n), np.arange(n*n-2, n*(n-1)-1, -1), np.arange(n*(n-2), 0, -n)]; e = v[kn].copy(); e[:, 2] -= 12*(l+1); b0 = len(v); v = np.r_[v, e]; uv = np.r_[uv, uv[kn]]; nr = np.r_[nr, nr[kn]]; m = len(kn); k0 = np.arange(m); k1 = (k0+1) % m; f = np.r_[f, np.c_[kn[k0], b0+k0, b0+k1], np.c_[kn[k0], b0+k1, kn[k1]]]
            me = orgu(f'Zemin_{i:02d}_{j:02d}_LOD{l}', v, f, uv, mt); me.normals_split_custom_set_from_vertices(nr.tolist()); o = bpy.data.objects.new(me.name, me); o.location = (i*1000-XM, j*1000-YM, 0); sc.collection.objects.link(o); obs.append(o); top[l] += len(f)
        disa(O+f'zemin/zemin_{i:02d}_{j:02d}.glb', obs, sil=True); bpy.data.materials.remove(mt); bpy.data.images.remove(im)
        if (i, j) in YO: obs = [bpy.data.objects.new('x_'+o.name, o.data) for o in YO[i, j]]; [sc.collection.objects.link(o) for o in obs]; disa(O+f'yollar/yol_{i:02d}_{j:02d}.glb', obs)
K = [o for o in bpy.data.collections['YAPILAR'].all_objects if o.get('tip') == 'Kopru']; obs = []
for o in K: q = bpy.data.objects.new(o.data.name, o.data); q.matrix_world = o.matrix_world; sc.collection.objects.link(q); obs.append(q)
if obs: disa(O+'yollar/kopruler.glb', obs)
if eski: bpy.context.window.scene = eski
bpy.data.scenes.remove(sc); print('AKTARILDI yapı', len(Y), 'nokta', sum(map(len, N.values())), 'zemin üçgen LOD0/1/2', top)
