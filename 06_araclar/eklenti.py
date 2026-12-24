# ŞEHİRCİLİK PANELİ — 3B görünümde N tuşu > "Şehircilik" sekmesi
bl_info = {"name": "Sehircilik", "author": "Sehircilik projesi", "version": (1, 0), "blender": (4, 2, 0), "category": "Object"}
import bpy, os, json, math
import numpy as np
from bpy.props import FloatProperty, EnumProperty, BoolProperty
XM, YM, ADIM, NX, NY = 6500., 4000., 10., 1301, 801
def zemin(): return bpy.data.objects.get('ZEMIN_Elazig')
def kot_oku(me):
    a = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def kot_yaz(me, a): me.vertices.foreach_set('co', a.ravel()); me.update()
def kayit(me):
    v = np.empty(len(me.vertices), 'f4'); me.attributes['oturan_kot'].data.foreach_get('value', v); return v
def kayit_yaz(me, v): me.attributes['oturan_kot'].data.foreach_set('value', np.asarray(v, 'f4'))
def ornek(z, x, y):
    fx = np.clip((np.asarray(x)+XM)/ADIM, 0, NX-1.0001); fy = np.clip((np.asarray(y)+YM)/ADIM, 0, NY-1.0001); i, j = fx.astype(int), fy.astype(int); u, v = fx-i, fy-j
    a, b, c, d = z[j, i], z[j, i+1], z[j+1, i+1], z[j+1, i]; return np.where(u >= v, a+(b-a)*u+(c-b)*v, a+(c-d)*u+(d-a)*v)
def kitap(): return os.path.join(os.path.dirname(bpy.data.filepath), 'Yapi_Kutuphanesi.blend')
def orguler(adlar):
    """Kütüphaneden gereken modelleri bağlar (yoksa yükler)."""
    eks = [a for a in set(adlar) if a not in bpy.data.meshes]
    if eks:
        with bpy.data.libraries.load(kitap(), link=True, relative=True) as (a, b): b.meshes = [q for q in eks if q in a.meshes]
    return {a: bpy.data.meshes[a] for a in adlar if a in bpy.data.meshes}
def yapilar(): 
    k = bpy.data.collections.get('YAPILAR'); return list(k.all_objects) if k else []
def oturt():
    """Zemindeki kot farkını yapılara, yollara, ağaçlara taşır. Dönen: en büyük fark (m)."""
    me = zemin().data
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    z = kot_oku(me)[:, 2]; d = (z-kayit(me)).reshape(NY, NX); mx = float(abs(d).max())
    if mx < 1e-4: return 0.
    obs = yapilar()+list(getattr(bpy.data.collections.get('KALDIRILANLAR'), 'all_objects', []))
    if obs:
        xy = np.array([o.location[:2] for o in obs]); dz = ornek(d, xy[:, 0], xy[:, 1])
        for i in np.flatnonzero(abs(dz) > 1e-4): obs[i].location.z += float(dz[i])
    for ad in ('YOLLAR', 'BITKI_ve_SOKAK', 'ZEMIN'):
        for o in getattr(bpy.data.collections.get(ad), 'all_objects', []):
            if o.type != 'MESH' or o.name == 'ZEMIN_Elazig': continue
            a = kot_oku(o.data); q = ornek(d, a[:, 0], a[:, 1])
            if o.name == 'ZEMIN_Kesit': q = np.where(a[:, 2] <= -159, 0, q)
            if abs(q).max() > 1e-4: a[:, 2] += q; kot_yaz(o.data, a)
    kayit_yaz(me, z); return mx
def merkezler(c):
    s = [o for o in c.selected_objects if o != zemin() and o.name.find('ZEMIN')]; return np.array([o.matrix_world.translation[:2] for o in s]) if s else np.array([c.scene.cursor.location[:2]])
class SEH_OT_zemin(bpy.types.Operator):
    bl_idname = 'sehir.zemin'; bl_label = 'Zemini ayarla'; bl_options = {'REGISTER', 'UNDO'}; bl_description = 'Seçili yapıların (seçim yoksa 3B imlecin) çevresindeki zemini değiştirir'
    islem: EnumProperty(items=[('YUKSELT', 'Yükselt', ''), ('ALCALT', 'Alçalt', ''), ('DUZLE', 'Düzleştir', ''), ('YUMUSAT', 'Yumuşat', '')])
    def execute(s, c):
        if c.object and c.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
        p = c.scene.sehircilik; me = zemin().data; a = kot_oku(me); z = a[:, 2].reshape(NY, NX).copy(); gx, gy = np.linspace(-XM, XM, NX), np.linspace(-YM, YM, NY)
        for x, y in merkezler(c):
            r = np.hypot(gx[None]-x, gy[:, None]-y); w = np.clip(1-r/p.yaricap, 0, 1); w = w*w*(3-2*w); w = np.clip(w*(2. if s.islem == 'DUZLE' else 1.), 0, 1)
            if s.islem == 'YUKSELT': z += w*p.miktar
            elif s.islem == 'ALCALT': z -= w*p.miktar
            elif s.islem == 'DUZLE': z += (float(ornek(z, x, y))-z)*w
            else:
                q = np.pad(z, 1, 'edge'); o = (q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:]+4*z)/8; z += (o-z)*w
        a[:, 2] = z.ravel(); kot_yaz(me, a)
        if p.oto: oturt()
        return {'FINISHED'}
class SEH_OT_oturt(bpy.types.Operator):
    bl_idname = 'sehir.oturt'; bl_label = 'Yapıları zemine oturt'; bl_options = {'REGISTER', 'UNDO'}; bl_description = 'Elle (Sculpt) yaptığın zemin değişikliğini yapı, yol ve ağaçlara uygular'
    def execute(s, c): m = oturt(); s.report({'INFO'}, f'En büyük kot farkı {m:.2f} m uygulandı'); return {'FINISHED'}
class SEH_OT_carpan(bpy.types.Operator):
    bl_idname = 'sehir.carpan'; bl_label = 'Yükseklik çarpanını uygula'; bl_options = {'REGISTER', 'UNDO'}; bl_description = 'Tüm arazinin dikey abartısını değiştirir (1 = gerçek ölçek)'
    def execute(s, c):
        me = zemin().data; k = c.scene.sehircilik.carpan; e = me.get('carpan', 1.); a = kot_oku(me); o = 61.; a[:, 2] = (a[:, 2]-o)*k/e+o; kot_yaz(me, a); me['carpan'] = k; oturt(); return {'FINISHED'}
class SEH_OT_ilk(bpy.types.Operator):
    bl_idname = 'sehir.gercek_kot'; bl_label = 'Gerçek araziye dön'; bl_options = {'REGISTER', 'UNDO'}; bl_description = 'Zemini uydudan gelen ilk haline döndürür'
    def execute(s, c): me = zemin().data; a = kot_oku(me); v = np.empty(len(a), 'f4'); me.attributes['gercek_kot'].data.foreach_get('value', v); a[:, 2] = v; kot_yaz(me, a); me['carpan'] = 1.; c.scene.sehircilik.carpan = 1.; oturt(); return {'FINISHED'}
class SEH_OT_kaldir(bpy.types.Operator):
    bl_idname = 'sehir.kaldir'; bl_label = 'Seçili yapıları kaldır'; bl_options = {'REGISTER', 'UNDO'}; bl_description = 'Yapıyı haritadan alır, KALDIRILANLAR içinde saklar (geri getirilebilir)'
    def execute(s, c):
        k = bpy.data.collections['KALDIRILANLAR']; n = 0
        for o in [o for o in c.selected_objects if 'kategori' in o]:
            o['eski_grup'] = o.users_collection[0].name
            for u in list(o.users_collection): u.objects.unlink(o)
            k.objects.link(o); n += 1
        s.report({'INFO'}, f'{n} yapı kaldırıldı'); return {'FINISHED'}
class SEH_OT_geri(bpy.types.Operator):
    bl_idname = 'sehir.geri'; bl_label = 'Son kaldırılanı geri getir'; bl_options = {'REGISTER', 'UNDO'}
    hepsi: BoolProperty(default=False)
    def execute(s, c):
        k = bpy.data.collections['KALDIRILANLAR']; L = list(k.objects)
        for o in (L if s.hepsi else L[-1:]): k.objects.unlink(o); bpy.data.collections[o.get('eski_grup', '01_Konut')].objects.link(o)
        return {'FINISHED'}
class SEH_OT_lod(bpy.types.Operator):
    bl_idname = 'sehir.lod'; bl_label = 'Detay seviyesi'; bl_options = {'REGISTER', 'UNDO'}; seviye: EnumProperty(items=[('0', 'Yüksek', ''), ('1', 'Orta', ''), ('2', 'Düşük', '')])
    def execute(s, c):
        L = [o for o in yapilar() if o.type == 'MESH' and '_LOD' in o.data.name]; h = [o.data.name.rsplit('_LOD', 1)[0]+'_LOD'+s.seviye for o in L]; M = orguler(h)
        for o, a in zip(L, h): o.data = M.get(a, o.data)
        return {'FINISHED'}
def tipler(s, c):
    global _T
    if not _T:
        with bpy.data.libraries.load(kitap(), link=True) as (a, b): _T = sorted({m.rsplit('_LOD', 1)[0] for m in a.meshes if '_LOD' in m})
    return [(t, t.replace('_', ' '), '') for t in _T]
_T = []
class SEH_OT_tip(bpy.types.Operator):
    bl_idname = 'sehir.tip'; bl_label = 'Seçilenlerin tipini değiştir'; bl_options = {'REGISTER', 'UNDO'}; bl_property = 'tip'; tip: EnumProperty(items=tipler)
    def invoke(s, c, e): c.window_manager.invoke_search_popup(s); return {'FINISHED'}
    def execute(s, c):
        me = orguler([s.tip+'_LOD0'])[s.tip+'_LOD0']
        for o in c.selected_objects:
            if 'kategori' in o and '_LOD' in o.data.name: o.data = me; o['tip'] = s.tip; o['kategori'] = me.get('kategori', o['kategori'])
        return {'FINISHED'}
class SEH_OT_ekle(bpy.types.Operator):
    bl_idname = 'sehir.ekle'; bl_label = 'İmlece yapı ekle'; bl_options = {'REGISTER', 'UNDO'}; bl_property = 'tip'; tip: EnumProperty(items=tipler)
    def invoke(s, c, e): c.window_manager.invoke_search_popup(s); return {'FINISHED'}
    def execute(s, c):
        me = orguler([s.tip+'_LOD0'])[s.tip+'_LOD0']; kt = me.get('kategori', '01_Konut'); o = bpy.data.objects.new(s.tip, me); bpy.data.collections[kt].objects.link(o); x, y, _ = c.scene.cursor.location
        z = kot_oku(zemin().data)[:, 2].reshape(NY, NX); o.location = (x, y, float(ornek(z, x, y))); o['kategori'] = kt; o['tip'] = s.tip; o['id'] = max([int(q.get('id', 0)) for q in yapilar()]+[0])+1; o['kaynak'] = 'elle'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); c.view_layer.objects.active = o; return {'FINISHED'}
class SEH_OT_aktar(bpy.types.Operator):
    bl_idname = 'sehir.aktar'; bl_label = 'Oyuna aktar'; bl_description = '04_oyun klasörünü sahnenin şu anki haliyle yeniler'
    def execute(s, c):
        oturt(); k = os.path.dirname(os.path.dirname(bpy.data.filepath)); g = {}; f = k+'/06_araclar/7_aktar.py'; exec(compile(open(f, encoding='utf8').read(), f, 'exec'), {'__name__': 'aktar', 'KOK': k}); s.report({'INFO'}, '04_oyun güncellendi'); return {'FINISHED'}
class SEH_ayar(bpy.types.PropertyGroup):
    yaricap: FloatProperty(name='Yarıçap (m)', default=80, min=15, max=2500); miktar: FloatProperty(name='Miktar (m)', default=5, min=.1, max=200); carpan: FloatProperty(name='Dikey çarpan', default=1, min=.1, max=4); oto: BoolProperty(name='Yapılar zeminle birlikte gelsin', default=True)
class SEH_PT_panel(bpy.types.Panel):
    bl_label = 'Şehircilik'; bl_space_type = 'VIEW_3D'; bl_region_type = 'UI'; bl_category = 'Şehircilik'
    def draw(s, c):
        l = s.layout; p = c.scene.sehircilik; o = c.object
        b = l.box(); b.label(text='Zemin yüksekliği', icon='RNDCURVE'); b.prop(p, 'yaricap'); b.prop(p, 'miktar'); r = b.row(align=True); r.operator('sehir.zemin', text='Yükselt', icon='TRIA_UP').islem = 'YUKSELT'; r.operator('sehir.zemin', text='Alçalt', icon='TRIA_DOWN').islem = 'ALCALT'
        r = b.row(align=True); r.operator('sehir.zemin', text='Düzleştir').islem = 'DUZLE'; r.operator('sehir.zemin', text='Yumuşat').islem = 'YUMUSAT'; b.prop(p, 'oto'); b.operator('sehir.oturt', icon='SNAP_ON'); r = b.row(align=True); r.prop(p, 'carpan'); r.operator('sehir.carpan', text='Uygula'); b.operator('sehir.gercek_kot', icon='LOOP_BACK')
        b = l.box(); b.label(text='Yapılar', icon='HOME')
        if o and 'kategori' in o: b.label(text=str(o.get('ad') or o.get('tip', o.name)).replace('_', ' ')); b.label(text=f"{o['kategori']}  |  {o.get('kat', '-')} kat")
        b.operator('sehir.kaldir', icon='TRASH'); r = b.row(align=True); r.operator('sehir.geri', text='Son kaldırılanı getir').hepsi = False; r.operator('sehir.geri', text='Hepsini').hepsi = True; b.operator('sehir.tip', icon='FILE_REFRESH'); b.operator('sehir.ekle', icon='ADD')
        b = l.box(); b.label(text='Detay seviyesi', icon='MESH_ICOSPHERE'); r = b.row(align=True); [setattr(r.operator('sehir.lod', text=t), 'seviye', q) for q, t in (('0', 'Yüksek'), ('1', 'Orta'), ('2', 'Düşük'))]
        l.operator('sehir.aktar', icon='EXPORT')
S_ = (SEH_ayar, SEH_OT_zemin, SEH_OT_oturt, SEH_OT_carpan, SEH_OT_ilk, SEH_OT_kaldir, SEH_OT_geri, SEH_OT_lod, SEH_OT_tip, SEH_OT_ekle, SEH_OT_aktar, SEH_PT_panel)
def register():
    for k in S_:
        try: bpy.utils.register_class(k)
        except ValueError: pass
    bpy.types.Scene.sehircilik = bpy.props.PointerProperty(type=SEH_ayar)
def unregister():
    for k in reversed(S_): bpy.utils.unregister_class(k)
if __name__ in ('__main__', 'sehircilik_panel', 'sehircilik_panel.py'): register()
