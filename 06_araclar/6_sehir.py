"""blender -b --python 6_sehir.py -> 02_blender/Elazig_Sehir.blend"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector as V
from mk import *
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ISL = KOK+'/01_veri/islenmis/'; XM, YM, ADIM = 6500., 4000., 10.
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0; YOL = KOK+'/02_blender/Elazig_Sehir.blend'; bpy.ops.wm.save_as_mainfile(filepath=YOL); sc = bpy.context.scene; sc.name = 'Elazig'; sc.unit_settings.system = 'METRIC'
def kol(ad, ust=None): c = bpy.data.collections.new(ad); (ust or sc.collection).children.link(c); return c
kz, ky, kb, kt, kr = kol('ZEMIN'), kol('YAPILAR'), kol('YOLLAR'), kol('BITKI_ve_SOKAK'), kol('KALDIRILANLAR')
with bpy.data.libraries.load(KOK+'/02_blender/Yapi_Kutuphanesi.blend', link=True, relative=True) as (a, b): b.meshes = list(a.meshes); b.materials = ['M_Palet']
M = {m.name: m for m in bpy.data.meshes if m.library}; MAT = bpy.data.materials['M_Palet']
# --- zemin: tek parça, düzenlenebilir ızgara
z = np.load(ISL+'zemin.npy'); ny, nx = z.shape; X, Y = np.meshgrid(np.linspace(-XM, XM, nx), np.linspace(-YM, YM, ny)); co = np.dstack([X, Y, z]).reshape(-1, 3).astype('f4')
j, i = np.meshgrid(np.arange(ny-1), np.arange(nx-1), indexing='ij'); a = (j*nx+i).ravel(); F = np.stack([np.c_[a, a+1, a+nx+1], np.c_[a, a+nx+1, a+nx]], 1).reshape(-1, 3)
def orgu(ad, v, f, uv=None, mat=None, duz=True):
    me = bpy.data.meshes.new(ad); k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype='i4')*k)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(f), duz)); me.update(calc_edges=True); me.materials.append(mat) if mat else None; return me
mz = bpy.data.materials.new('M_Zemin'); mz.use_nodes = True; nt = mz.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = bpy.data.images.load(KOK+'/02_blender/dokular/zemin_tam.jpg'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; bs.inputs['Roughness'].default_value = .97
# yakın plan için ince toprak/ot dokusu
tc = nt.nodes.new('ShaderNodeNewGeometry'); n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .35; n1.inputs['Detail'].default_value = 5; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .84; mr.inputs[4].default_value = 1.14
mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; nt.links.new(tc.outputs['Position'], n1.inputs['Vector']); nt.links.new(n1.outputs[0], mr.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs['Scale']); nt.links.new(mx.outputs[0], bs.inputs['Base Color'])
uvv = np.c_[(co[:, 0]+XM)/(2*XM), (co[:, 1]+YM)/(2*YM)]; me = orgu('ZEMIN_Elazig', co, F, uvv[F.ravel()], mz)
for ad in ('gercek_kot', 'oturan_kot'): me.attributes.new(ad, 'FLOAT', 'POINT').data.foreach_set('value', co[:, 2])
me['carpan'] = 1.; kz.objects.link(bpy.data.objects.new('ZEMIN_Elazig', me))
# harita kesiti (kenar): tabaka bantları
m = Yapi(); al = -160.; kn = [np.c_[np.arange(nx), np.zeros(nx, int)], np.c_[np.full(ny, nx-1), np.arange(ny)], np.c_[np.arange(nx)[::-1], np.full(nx, ny-1)], np.c_[np.zeros(ny, int), np.arange(ny)[::-1]]]
for k, N in zip(kn, ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
    k = k[::2] if (len(k)-1) % 2 == 0 else k
    for p, q in zip(k[:-1], k[1:]):
        P, Q = [(float(X[e[1], e[0]]), float(Y[e[1], e[0]]), float(z[e[1], e[0]])) for e in (p, q)]; o = 0.
        for f0, f1, c in ((0, .06, 'toprakyol'), (.06, .3, 'taskoyu'), (.3, .55, 'kaya'), (.55, 1, 'kaya2')): g = lambda E, f: (E[0], E[1], E[2]+(al-E[2])*f); m.yuz([g(P, f1), g(Q, f1), g(Q, f0), g(P, f0)], c, N, (.4, .4, .9, .9))
kz.objects.link(bpy.data.objects.new('ZEMIN_Kesit', m.bitir('ZEMIN_Kesit', MAT)))
# --- yapılar
L = json.load(open(ISL+'yapilar.json')); kats = {k: kol(k, ky) for k in sorted({o['kategori'] for o in L} | {'08_Ulasim'})}
for o in L:
    me = M[o['tip']+'_LOD0']; ob = bpy.data.objects.new(o['ad'] if o['ad'] and len(o['ad']) > 3 else o['tip'], me); ob.location = (o['x'], o['y'], o['z']); ob.rotation_euler[2] = o['rot']; ob.scale = (o['sx'], o['sy'], o['sz']); kats[o['kategori']].objects.link(ob)
    ob['id'] = o['id']; ob['tip'] = o['tip']; ob['kategori'] = o['kategori']; ob['kat'] = o['kat']
    ob['kaynak'] = o.get('kaynak', 'harita')
    if o['ad']: ob['ad'] = o['ad']
# --- yollar
R = np.load(ISL+'yollar.npz'); RK = dict(Sokak='sokak', Cadde='cadde', AnaYol='anayol', Kaldirim='kaldirim', ToprakYol='toprakyol', YayaYolu='parke', Ray='balast', Cizgi='cizgi'); say = 0
yk = {t: kol('Yol_'+t, kb) for t in RK}
def uvr(c): i_ = AD.index(c); return ((i_ % GN+.5)/GN, (i_//GN+.75)/GN)
for k in R.files:
    if not k.endswith('|v'): continue
    t_, a_, b_, _ = k.split('|'); v, q = R[k], R[k[:-1]+'q']; f = q[:, :4]; e1, e2 = v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]; ters = np.cross(e1, e2)[:, 2] < 0; f = np.where(ters[:, None], f[:, ::-1], f)
    uv = np.where(q[:, 4:5] > 0, [uvr('metalkoyu')], [uvr(RK[t_])]).repeat(4, 0); ad = f'{t_}_{int(a_):02d}_{int(b_):02d}'; yk[t_].objects.link(bpy.data.objects.new(ad, orgu(ad, v, f, uv, MAT)))
KP = json.load(open(ISL+'kopruler.json'))
def cakisir(n, p):   # korkuluk başka bir tabliyenin üstüne düşüyor mu (kavşak ağzı)?
    for m_, o_ in enumerate(KP):
        if m_ == n: continue
        for a_, b_ in zip(o_['pts'][:-1], o_['pts'][1:]):
            a_, b_ = V(a_[:2]), V(b_[:2]); d_ = b_-a_; t_ = max(0, min(1, (p-a_).dot(d_)/max(d_.length_squared, 1e-6)))
            if (a_+d_*t_-p).length < o_['w']/2-.3: return True
    return False
def yerden(p): return p.z-float(z[min(max(int(round((p.y+YM)/ADIM)), 0), ny-1), min(max(int(round((p.x+XM)/ADIM)), 0), nx-1)])
for n, k in enumerate(KP):
    P = [V(p) for p in k['pts']]; o = P[len(P)//2].copy(); m = Yapi(); w = k['w']/2
    if len(P) < 2: continue
    T = [(P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized() for i in range(len(P))]; N_ = [V((-t.y, t.x, 0)).normalized() for t in T]
    for i in range(len(P)-1):
        A, B, na, nb = P[i]-o, P[i+1]-o, N_[i]*w, N_[i+1]*w; u, d_ = V((0, 0, .16)), V((0, 0, -.9)); rr = V((0, 0, 1.2))
        m.yuz([A-na+u, B-nb+u, B+nb+u, A+na+u], 'beton', (0, 0, 1)); m.yuz([A-na+d_, B-nb+d_, B+nb+d_, A+na+d_], 'beton', (0, 0, -1), (0,)*4)
        alcak = max(yerden(P[i]), yerden(P[i+1])) < 1.4
        for s in (-1, 1):
            ea, eb = A+na*s, B+nb*s; ak = alcak or any(cakisir(n, ((ea*(1-f_)+eb*f_)+o).to_2d()) for f_ in (.1, .5, .9)); r_ = u if ak else rr
            m.yuz([ea+d_, eb+d_, eb+r_, ea+r_], 'beton', na*s, (0, 0, 1, 1))
            if not ak: m.yuz([ea+u, eb+u, eb+rr, ea+rr], 'beyaz', -na*s, (0, 0, 1, 1))
    for i in (0, len(P)-1) if len(P) < 5 else (0, len(P)//2, len(P)-1):
        for s in (-.6, .6): c = P[i]-o+N_[i]*w*s; m.kutu(c.x-.6, c.y-.6, c.z-9, c.x+.6, c.y+.6, c.z-.85, 'beton')
    ob = bpy.data.objects.new((k['ad'] or 'Ust Gecit')+' Köprüsü', m.bitir(f'Kopru_{n:02d}', MAT)); ob.location = o; ob['tip'] = 'Kopru'; ob['kategori'] = '08_Ulasim'; ob['kat'] = 1; ob['id'] = 100000+n; kats['08_Ulasim'].objects.link(ob)
# --- ağaç / araç / lamba noktaları (Geometry Nodes örneklemesi)
D = np.load(ISL+'noktalar.npz'); tl = [str(t) for t in D['tip']]; dv = D['veri']; GRUP = dict(Agaclar=('Cinar', 'Kavak', 'Cam', 'Meyve', 'Cali'), Kayalar=('Kaya',), Araclar=('Araba', 'Minibus', 'Otobus', 'Kamyon'), Lambalar=('SokakLambasi',)); pr = kol('Ornek_Kaynaklari', kt)
for gad, pre in GRUP.items():
    tp = sorted(t_ for t_ in tl if t_.split('_')[0] in pre); pc = kol('Kaynak_'+gad, pr)
    for i_, t_ in enumerate(tp): ob = bpy.data.objects.new(f'{i_:02d}_{t_}', M[t_+'_LOD0']); pc.objects.link(ob); ob.location = (i_*12, -4200, 0)
    s = np.isin(dv[:, 5], [tl.index(t_) for t_ in tp]); q = dv[s]; idx = np.array([tp.index(tl[int(e)]) for e in q[:, 5]]); me = bpy.data.meshes.new(gad); me.vertices.add(len(q)); me.vertices.foreach_set('co', q[:, :3].ravel()); me.attributes.new('aci', 'FLOAT', 'POINT').data.foreach_set('value', q[:, 3]); me.attributes.new('olcek', 'FLOAT', 'POINT').data.foreach_set('value', q[:, 4]); me.attributes.new('tip', 'INT', 'POINT').data.foreach_set('value', idx.astype('i4')); me.update(); me['tipler'] = tp
    ob = bpy.data.objects.new(gad, me); kt.objects.link(ob); g = bpy.data.node_groups.new('GN_'+gad, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); nn = g.nodes; gi, go, ip, ci = nn.new('NodeGroupInput'), nn.new('NodeGroupOutput'), nn.new('GeometryNodeInstanceOnPoints'), nn.new('GeometryNodeCollectionInfo')
    ci.inputs[0].default_value = pc; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip.inputs['Pick Instance'].default_value = True
    def oz(ad, tur): e = nn.new('GeometryNodeInputNamedAttribute'); e.data_type = tur; e.inputs[0].default_value = ad; return next(o_ for o_ in e.outputs if o_.enabled and o_.name == 'Attribute')
    cx = nn.new('ShaderNodeCombineXYZ'); g.links.new(oz('aci', 'FLOAT'), cx.inputs[2]); g.links.new(gi.outputs[0], ip.inputs['Points']); g.links.new(ci.outputs[0], ip.inputs['Instance']); g.links.new(oz('tip', 'INT'), ip.inputs['Instance Index']); g.links.new(cx.outputs[0], ip.inputs['Rotation']); g.links.new(oz('olcek', 'FLOAT'), ip.inputs['Scale']); g.links.new(ip.outputs[0], go.inputs[0]); ob.modifiers.new('Ornekle', 'NODES').node_group = g
    for i_, n_ in enumerate(nn): n_.location = (220*i_, 0)
vl = bpy.context.view_layer.layer_collection.children; vl['BITKI_ve_SOKAK'].children['Ornek_Kaynaklari'].exclude = False; pr.hide_viewport = True; pr.hide_render = True; vl['KALDIRILANLAR'].hide_viewport = True; kr.hide_render = True
# --- ışık, gökyüzü, kameralar
w = bpy.data.worlds.new('Gokyuzu'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.60, .74, .92, 1); bg.inputs[1].default_value = .6
l = bpy.data.lights.new('Gunes', 'SUN'); l.energy = 4.1; l.color = (1, .945, .85); l.angle = .012; so = bpy.data.objects.new('Gunes', l); kc = kol('ISIK_ve_KAMERA'); kc.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-42))
def zat(x, y): return float(z[int((y+YM)/ADIM), int((x+XM)/ADIM)])
KAM = dict(K1_Genel=(0, 300, 11500, 38, -6, 42), K2_Merkez=(1450, -280, 900, 40, 18, 40), K3_Harput=(4120, 2950, 900, 32, 25, 38), K4_Park23_Atasehir=(-2750, -1330, 850, 36, -25, 40), K5_Stadyum=(-855, -706, 620, 38, 30, 40), K6_SehirHastanesi=(5560, 1480, 900, 36, -20, 40), K7_Sokak=(700, 250, 260, 35, 28, 38), K8_Mahalle=(3900, 600, 480, 38, -30, 40), K9_KusBakisi=(1450, -280, 1500, 89.9, 0, 45))
for ad, (x, y, u, el, az, mm) in KAM.items():
    c = bpy.data.cameras.new(ad); c.lens = mm; c.clip_start = 2; c.clip_end = 60000; o = bpy.data.objects.new(ad, c); kc.objects.link(o); e, a = math.radians(el), math.radians(az); d = V((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); o.location = V((x, y, zat(x, y)+8))+d*u; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
sc.camera = bpy.data.objects['K1_Genel']; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.eevee.taa_render_samples = 32
tx = bpy.data.texts.new('sehircilik_panel.py'); tx.write(open(KOK+'/06_araclar/eklenti.py', encoding='utf8').read()); tx.use_module = True
kat_ = {o['tip']: o['kategori'] for o in L}
bpy.ops.wm.save_as_mainfile(filepath=YOL, compress=True, relative_remap=True); print('nesne', len(bpy.data.objects), 'örgü', len(bpy.data.meshes), 'kayıp', [m.name for m in bpy.data.meshes if m.is_missing] if hasattr(me, 'is_missing') else '')
