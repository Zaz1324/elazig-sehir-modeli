"""Mini modelleme araç seti (Blender içinde çalışır): tek palet dokusu, LOD farkındalıklı parçalar."""
import bpy, math, random
from mathutils import Vector as V, Matrix
RENK = dict(  # ad: (r,g,b sRGB 0-255, pürüz, metal)
 krem=(233,220,192,.9,0), sari=(236,208,150,.9,0), somon=(226,178,150,.9,0), yesilimsi=(200,209,180,.9,0), bej=(214,197,170,.9,0), beyaz=(238,236,229,.85,0), gri=(188,187,183,.9,0), mavigri=(172,186,196,.9,0),
 kiremit=(176,88,62,.85,0), kiremit2=(154,76,56,.85,0), kahve=(132,92,70,.9,0), tugla=(170,104,80,.9,0), bordo=(122,34,44,.7,0), koyugri=(92,94,98,.8,0), antrasit=(58,61,66,.7,0), beton=(170,167,160,.95,0),
 cam=(70,94,112,.18,.1), camacik=(116,148,164,.15,.1), camkoyu=(44,58,72,.2,.1), cerceve=(244,243,238,.7,0), kapi=(110,74,52,.7,0), temel=(150,144,134,.95,0), teras=(166,160,150,.95,0), teras2=(146,148,150,.95,0),
 tas=(196,178,146,.95,0), taskoyu=(158,138,108,.95,0), kesme=(214,200,170,.95,0), kursun=(122,134,142,.45,.4), altin=(212,172,84,.35,.8), metal=(178,184,188,.4,.5), metalkoyu=(110,118,124,.45,.5), sacmavi=(78,118,156,.5,.2),
 sackirmizi=(166,62,52,.5,.2), sacyesil=(92,132,108,.5,.2), panel=(34,46,78,.2,.3), tank=(222,226,228,.35,.2), tabkirmizi=(198,52,46,.6,0), tabmavi=(42,98,164,.6,0), tabsari=(232,178,52,.6,0), tabyesil=(58,140,90,.6,0),
 tente=(208,120,70,.85,0), asfalt=(78,80,84,.95,0), cizgi=(236,234,224,.8,0), cim=(96,140,66,.95,0), cimkoyu=(80,122,56,.95,0), kosu=(176,82,62,.9,0), parke=(186,176,160,.95,0),
 yaprak1=(104,134,66,.95,0), yaprak2=(84,114,58,.95,0), yaprak3=(128,150,82,.95,0), igne=(62,92,62,.95,0), igne2=(74,104,68,.95,0), govde=(104,82,62,.95,0), kaya=(166,154,136,.95,0), kaya2=(142,130,114,.95,0),
 lastik=(38,38,40,.9,0), arabeyaz=(236,236,234,.3,.1), aragri=(142,148,154,.3,.4), arasiyah=(50,52,58,.3,.3), arakirmizi=(170,44,40,.3,.2), aramavi=(52,86,138,.3,.2), havuz=(84,168,188,.15,0), ahsap=(150,108,72,.85,0),
 sokak=(104,104,104,.95,0), cadde=(88,89,92,.95,0), anayol=(74,76,80,.95,0), kaldirim=(178,172,161,.95,0), toprakyol=(168,144,112,.95,0), balast=(126,118,108,.95,0))
AD = list(RENK); HUC = 32; GN = 10; DOKU = GN*HUC
def malzeme(klasor):
    import numpy as np
    m = bpy.data.materials.get('M_Palet')
    if m: return m
    A, B = np.ones((DOKU, DOKU, 4), 'f4'), np.ones((DOKU, DOKU, 4), 'f4')
    for i, a in enumerate(AD):
        r, g, b, pu, me = RENK[a]; x, y = (i % GN)*HUC, (i//GN)*HUC
        gr = np.linspace(.80, 1.04, HUC)[:, None, None]; A[y:y+HUC, x:x+HUC, :3] = np.clip(np.array([r, g, b])/255*gr, 0, 1)
        B[y:y+HUC, x:x+HUC, :3] = (1, pu, me)
    ims = []
    for ad, X, cs in (('palet_renk', A, 'sRGB'), ('palet_orm', B, 'Non-Color')):
        im = bpy.data.images.new(ad, DOKU, DOKU); im.colorspace_settings.name = cs; im.pixels.foreach_set(X.ravel()); im.filepath_raw = klasor+f'/{ad}.png'; im.file_format = 'PNG'; im.save(); im.source = 'FILE'; ims.append(im)
    m = bpy.data.materials.new('M_Palet'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = [nt.nodes.new('ShaderNodeTexImage') for _ in ims]
    for n, im, y in zip(t, ims, (300, 0)): n.image = im; n.location = (-700, y)
    s = nt.nodes.new('ShaderNodeSeparateColor'); s.location = (-350, 0); nt.links.new(t[0].outputs[0], b.inputs['Base Color']); nt.links.new(t[1].outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    return m
class Yapi:
    def __init__(s, lod=0): s.v, s.f, s.uv, s.sm, s.lod, s.mat = [], [], [], [], lod, Matrix()
    def yuz(s, ps, c, n=None, g=None, sm=False):
        ps = [V(p) for p in ps]
        if n is not None:
            a = V((0, 0, 0))
            for i in range(len(ps)): a += ps[i].cross(ps[(i+1) % len(ps)])
            if a.dot(V(n)) < 0: ps.reverse(); g = list(reversed(g)) if g else g
        i = AD.index(c); x, y = (i % GN+.5)/GN, (i//GN)/GN; k = len(s.v); s.v += [s.mat@p for p in ps]; s.f.append(tuple(range(k, k+len(ps))))
        s.uv += [(x, y+(.12+.76*(g[j] if g else .8))/GN) for j in range(len(ps))]; s.sm.append(sm)
    def kutu(s, x0, y0, z0, x1, y1, z1, c, ust=None, alt=False, yan='xXyY'):
        g = (0, 0, 1, 1)
        if 'y' in yan: s.yuz([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], c, (0, -1, 0), g)
        if 'Y' in yan: s.yuz([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], c, (0, 1, 0), g)
        if 'x' in yan: s.yuz([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], c, (-1, 0, 0), g)
        if 'X' in yan: s.yuz([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], c, (1, 0, 0), g)
        if ust != 0: s.yuz([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], ust or c, (0, 0, 1))
        if alt: s.yuz([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], c, (0, 0, -1), (0, 0, 0, 0))
    def temel(s, x0, y0, x1, y1): s.kutu(x0-.15, y0-.15, -12, x1+.15, y1+.15, .35, 'temel')
    def cepheler(s, x0, y0, x1, y1): return dict(y=((x0, y0), (1, 0), (0, -1), x1-x0), Y=((x1, y1), (-1, 0), (0, 1), x1-x0), x=((x0, y1), (0, -1), (-1, 0), y1-y0), X=((x1, y0), (0, 1), (1, 0), y1-y0))
    def pano(s, cf, u0, z0, u1, z1, c, d=.05, g=(.1, .1, .9, .9)):
        (ox, oy), (dx, dy), (nx, ny), L = cf; P = lambda u, z: (ox+dx*u+nx*d, oy+dy*u+ny*d, z); s.yuz([P(u0, z0), P(u1, z0), P(u1, z1), P(u0, z1)], c, (nx, ny, 0), g)
    def cikma(s, cf, u0, z0, u1, z1, d, c, ust=None, alt=True, d0=0):
        (ox, oy), (dx, dy), (nx, ny), L = cf; a, b = (ox+dx*u0+nx*d0, oy+dy*u0+ny*d0), (ox+dx*u1+nx*d, oy+dy*u1+ny*d); s.kutu(min(a[0], b[0]), min(a[1], b[1]), z0, max(a[0], b[0]), max(a[1], b[1]), z1, c, ust, alt)
    def pencere(s, cf, u, z, w, h, cam='cam', cer='cerceve'):
        if s.lod == 0 and cer: s.pano(cf, u-w/2-.13, z-.13, u+w/2+.13, z+h+.13, cer, .05)
        s.pano(cf, u-w/2, z, u+w/2, z+h, cam, .10 if s.lod == 0 else .08)
    def cephe(s, cf, z0, kat, kh, aks=3.3, w=1.45, h=1.45, cam='cam', cer='cerceve', atla=(), pay=.5):
        L = cf[3]
        if s.lod == 2:
            for k in range(kat): s.pano(cf, L*.12, z0+k*kh+1., L*.88, z0+k*kh+1.+h*.8, cam, .1)
            return []
        n = max(1, int((L-pay*2)/aks)); a = (L-pay*2)/n; us = [pay+a*(i+.5) for i in range(n)]
        for k in range(kat):
            for i, u in enumerate(us):
                if i in atla: continue
                s.pencere(cf, u, z0+k*kh+.95, w, h, cam, cer)
        return us
    def balkon(s, cf, u, z, w, d=1.25, c='beyaz', kor='cerceve', tent=None):
        if s.lod == 2: return
        if s.lod == 1: s.cikma(cf, u-w/2, z-.1, u+w/2, z+.95, d, kor); s.pano(cf, u-w/2+.2, z+.95, u+w/2-.2, z+2.2, 'camkoyu', .07); return
        s.cikma(cf, u-w/2, z-.18, u+w/2, z, d, c); s.pano(cf, u-w/2+.25, z, u+w/2-.25, z+2.25, 'camkoyu', .07)
        s.cikma(cf, u-w/2, z, u+w/2, z+.95, d, kor, ust=kor, alt=False, d0=d-.1)
        (ox, oy), (dx, dy), (nx, ny), L = cf
        for e, sg in ((u-w/2, -1), (u+w/2, 1)): p = lambda q, zz: (ox+dx*e+nx*q, oy+dy*e+ny*q, zz); s.yuz([p(0, z), p(d, z), p(d, z+.95), p(0, z+.95)], kor, (dx*sg, dy*sg, 0), (0, 0, 1, 1)); s.yuz([p(0, z), p(d, z), p(d, z+.95), p(0, z+.95)], kor, (-dx*sg, -dy*sg, 0), (0, 0, 1, 1))
    def kirma(s, x0, y0, x1, y1, z, h, c='kiremit', sac=.55, alin='cerceve'):
        x0 -= sac; y0 -= sac; x1 += sac; y1 += sac; W, D = x1-x0, y1-y0; k = min(W, D)/2; z1 = z+.22
        if s.lod < 2: s.kutu(x0, y0, z, x1, y1, z1, alin, ust=0, alt=True)
        else: z1 = z
        if W >= D: a, b = (x0+k, (y0+y1)/2, z1+h), (x1-k, (y0+y1)/2, z1+h)
        else: a, b = ((x0+x1)/2, y0+k, z1+h), ((x0+x1)/2, y1-k, z1+h)
        A, B, C, D_ = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1); g4, g3 = (.25, .25, 1, 1), (.15, .15, .9)
        if W >= D: s.yuz([A, B, b, a], c, (0, -1, .5), g4); s.yuz([C, D_, a, b], c, (0, 1, .5), g4); s.yuz([B, C, b], c, (1, 0, .5), g3); s.yuz([D_, A, a], c, (-1, 0, .5), g3)
        else: s.yuz([B, C, b, a], c, (1, 0, .5), g4); s.yuz([D_, A, a, b], c, (-1, 0, .5), g4); s.yuz([A, B, a], c, (0, -1, .5), g3); s.yuz([C, D_, b], c, (0, 1, .5), g3)
    def besik(s, x0, y0, x1, y1, z, h, c, duvar, sac=.4):
        ym = (y0+y1)/2; a, b = (x0-sac, x1+sac); e = h*sac/((y1-y0)/2)
        s.yuz([(a, y0-sac, z-e), (b, y0-sac, z-e), (b, ym, z+h), (a, ym, z+h)], c, (0, -1, 1), (.2, .2, 1, 1)); s.yuz([(a, y1+sac, z-e), (b, y1+sac, z-e), (b, ym, z+h), (a, ym, z+h)], c, (0, 1, 1), (.2, .2, 1, 1))
        for x, n in ((x0, -1), (x1, 1)): s.yuz([(x, y0, z), (x, y1, z), (x, ym, z+h)], duvar, (n, 0, 0), (.8, .8, 1))
        if s.lod == 0:
            for sg, yy in ((-1, y0-sac), (1, y1+sac)): s.yuz([(a, yy, z-e-.15), (b, yy, z-e-.15), (b, yy, z-e), (a, yy, z-e)], 'metalkoyu', (0, sg, 0))
    def teras(s, x0, y0, x1, y1, z, c, zemin='teras', h=.9, k=.25):
        if s.lod == 2: s.yuz([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], zemin, (0, 0, 1)); return
        i = (x0+k, y0+k, x1-k, y1-k); s.kutu(x0, y0, z, x1, y1, z+h, c, ust=0)
        s.yuz([(i[0], i[1], z+.05), (i[2], i[1], z+.05), (i[2], i[3], z+.05), (i[0], i[3], z+.05)], zemin, (0, 0, 1), (.6,)*4)
        for a, b, n in (((x0, y0), (x1, y0), (0, 1)), ((x0, y1), (x1, y1), (0, -1)), ((x0, y0), (x0, y1), (1, 0)), ((x1, y0), (x1, y1), (-1, 0))):
            a2, b2 = [(min(max(p[0], i[0]), i[2]), min(max(p[1], i[1]), i[3])) for p in (a, b)]
            s.yuz([(*a, z+h), (*b, z+h), (*b2, z+h), (*a2, z+h)], c, (0, 0, 1), (1,)*4); s.yuz([(*a2, z+.05), (*b2, z+.05), (*b2, z+h), (*a2, z+h)], c, (*n, 0), (.3, .3, .8, .8))
    def gunisi(s, x, y, z, aci=0):   # çatı güneş enerjisi: panel + depo
        if s.lod: return
        m = s.mat; s.mat = m@Matrix.Translation((x, y, z))@Matrix.Rotation(aci, 4, 'Z'); s.yuz([(-1, -.8, .15), (1, -.8, .15), (1, .5, 1.15), (-1, .5, 1.15)], 'panel', (0, -1, 1)); s.yuz([(-1, -.8, .15), (1, -.8, .15), (1, .5, 1.15), (-1, .5, 1.15)], 'metal', (0, 1, -1)); s.kutu(-1.05, .5, .95, 1.05, 1.05, 1.5, 'tank', alt=True); s.kutu(-.9, .7, 0, -.8, .8, .95, 'metal', ust=0); s.kutu(.8, .7, 0, .9, .8, .95, 'metal', ust=0); s.mat = m
    def baca(s, x, y, z, h=1.6, c='tugla'):
        if s.lod == 0: s.kutu(x-.35, y-.35, z-1, x+.35, y+.35, z+h, c, ust=0); s.kutu(x-.45, y-.45, z+h, x+.45, y+.45, z+h+.15, 'beton', alt=True)
    def klima(s, x, y, z, w=1.6, d=1.2, h=1.1, c='metal'):
        if s.lod < 2: s.kutu(x-w/2, y-d/2, z, x+w/2, y+d/2, z+h, c)
    def silindir(s, x, y, z0, z1, r0, r1, c, n=12, ust=True, sm=True, faz=0, alt=False):
        n = max(5, n//(1+s.lod)); a = [2*math.pi*(i+faz)/n for i in range(n)]
        for i in range(n):
            p, q = a[i], a[(i+1) % n]; m_ = (p+(2*math.pi/n)/2); N = (math.cos(m_), math.sin(m_), .001)
            if r1 > 1e-4: s.yuz([(x+r0*math.cos(p), y+r0*math.sin(p), z0), (x+r0*math.cos(q), y+r0*math.sin(q), z0), (x+r1*math.cos(q), y+r1*math.sin(q), z1), (x+r1*math.cos(p), y+r1*math.sin(p), z1)], c, N, (0, 0, 1, 1), sm)
            else: s.yuz([(x+r0*math.cos(p), y+r0*math.sin(p), z0), (x+r0*math.cos(q), y+r0*math.sin(q), z0), (x, y, z1)], c, N, (.2, .2, 1), sm)
        if ust and r1 > 1e-4: s.yuz([(x+r1*math.cos(p), y+r1*math.sin(p), z1) for p in a], c, (0, 0, 1))
        if alt: s.yuz([(x+r0*math.cos(p), y+r0*math.sin(p), z0) for p in a], c, (0, 0, -1), (0,)*n)
    def kubbe(s, x, y, z, r, c='kursun', n=16, m=4, yari=None, yh=1.):
        n = max(6, n//(1+s.lod)); m = max(2, m-s.lod); A = [2*math.pi*i/n for i in range(n+1)]
        if yari is not None: k = n//2; A = [yari-math.pi/2+math.pi*i/k for i in range(k+1)]
        for j in range(m):
            t0, t1 = math.pi/2*j/m, math.pi/2*(j+1)/m; P = lambda a, t: (x+r*math.cos(t)*math.cos(a), y+r*math.cos(t)*math.sin(a), z+r*yh*math.sin(t))
            for a, b in zip(A[:-1], A[1:]):
                q = [P(a, t0), P(b, t0), P(b, t1), P(a, t1)]; q = q[:3] if j == m-1 else q; mm = (a+b)/2; s.yuz(q, c, (math.cos(mm), math.sin(mm), .6), [.2+.8*j/m, .2+.8*j/m, .2+.8*(j+1)/m, .2+.8*(j+1)/m][:len(q)], True)
    def bitir(s, ad, mat):
        me = bpy.data.meshes.new(ad); me.from_pydata([tuple(v) for v in s.v], [], s.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [c for p in s.uv for c in p]); me.polygons.foreach_set('use_smooth', s.sm); me.materials.append(mat)
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0008); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=.0005); b.to_mesh(me); b.free()
        me.validate(); me.update(); return me
