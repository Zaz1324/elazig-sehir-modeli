"""Uydu yükseklik modelinden (DSM) çıplak zemini ayırır; bina izlerini dikdörtgenlere böler, kat sayısı kestirir."""
import collections, pickle
from ortak import *
from rasterio.warp import Resampling as R
from rasterio import features
from rasterio.transform import from_origin
from scipy import ndimage as nd
import shapely, shapely.ops
from shapely.geometry import shape, box
dsm = raster(VERI+'yukseklik/copernicus_glo30_N38E039.tif', ADIM, R.cubic_spline)
wsf = raster(VERI+'yukseklik/wsf3d_bina_yuksekligi.tif', ADIM, R.nearest)*.1; wsf[wsf < 0] = 0; wsf = nd.gaussian_filter(wsf, 2.5)
f = yerel(); alan = box(-XM+15, -YM+15, XM-15, YM-15)
B = []
for x in oku('building'):
    g = shapely.make_valid(shapely.transform(shape(x['geometry']), f, interleaved=False))
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon' and q.area > 14 and alan.contains(q): B.append((q, x['properties']))
print('bina izi', len(B))
t5 = from_origin(-XM-2.5, YM+2.5, 5, 5)
m = features.rasterize([q for q, _ in B], (int(2*YM/5)+1, int(2*XM/5)+1), transform=t5)[::-1].astype('f4')
dens = nd.uniform_filter(m, 7)[::2, ::2]                 # ~35 m içindeki yapı oranı
w = np.clip(nd.gaussian_filter((dens > .06).astype('f4'), 2)*1.6, 0, 1)
taban = nd.gaussian_filter(dsm, 14); r = dsm-taban
yer = nd.percentile_filter(r, 14, size=13); yer = nd.gaussian_filter(yer, 4)
zem = dsm*(1-w)+(taban+yer)*w
print('DSM-zemin farkı (yapılı)', np.percentile((dsm-zem)[w > .9], [5, 25, 50, 75, 95, 99]))
print('kot', zem.min(), zem.max(), 'merkez', ornek(zem, 1400, -300), 'Harput', ornek(zem, 3850, 2950))
np.savez_compressed(ISL+'zemin_ham.npz', dsm=dsm, zemin=zem, wsf=wsf, yogunluk=dens)
nf = nd.maximum_filter(dsm-zem, 3)

def dikdortgenler(p):
    """Poligonu yönlü dikdörtgenlere ayırır -> (x,y,açı,en,boy)."""
    mr = p.minimum_rotated_rectangle
    if mr.geom_type != 'Polygon': return []
    c = np.array(mr.exterior.coords)[:4]; e1, e2 = c[1]-c[0], c[2]-c[1]
    if np.hypot(*e1) < np.hypot(*e2): c = np.roll(c, -1, 0); e1, e2 = c[1]-c[0], c[2]-c[1]
    L, W = np.hypot(*e1), np.hypot(*e2); a = np.arctan2(e1[1], e1[0]); o = c[0]; ux, uy = e1/L, e2/W
    s90 = np.sign(ux[0]*uy[1]-ux[1]*uy[0])
    def yap(x0, x1, y0, y1): q = o+ux*(x0+x1)/2+uy*(y0+y1)/2; return (q[0], q[1], a, x1-x0, y1-y0)
    if p.area/(L*W) > .8 or p.area < 130:
        k = np.sqrt(p.area/(L*W)); return [yap(L*(1-k)/2, L*(1+k)/2, W*(1-k)/2, W*(1+k)/2)]
    h = 2. if p.area < 6000 else 4.
    nx, ny = max(2, round(L/h)), max(2, round(W/h)); hx, hy = L/nx, W/ny
    X, Y = np.meshgrid((np.arange(nx)+.5)*hx, (np.arange(ny)+.5)*hy)
    pts = o+X[..., None]*ux+Y[..., None]*uy
    G = shapely.contains_xy(p, pts[..., 0], pts[..., 1]); out = []; kalan = G.sum()*hx*hy; top = kalan
    while kalan > .1*top and len(out) < 8:
        hh = np.zeros(nx, int); best = (0,)
        for j in range(ny):
            hh = np.where(G[j], hh+1, 0); st = []
            for i in range(nx+1):
                v = hh[i] if i < nx else 0; s = i
                while st and st[-1][1] >= v:
                    s, vv = st.pop(); ar = vv*(i-s)
                    if ar > best[0]: best = (ar, s, i, j-vv+1, j+1)
                st.append((s, v))
        if best[0]*hx*hy < 45: break
        _, i0, i1, j0, j1 = best; G[j0:j1, i0:i1] = False; kalan -= best[0]*hx*hy
        out.append(yap(i0*hx, i1*hx, j0*hy, j1*hy))
    return out or [yap(0, L, 0, W)]

K = []
for q, p in B:
    cx, cy = q.centroid.coords[0]; i, j = int(round((cx+XM)/ADIM)), int(round((cy+YM)/ADIM))
    sub = p.get('subtype'); ds = p['sources'][0]['dataset']
    K.append(dict(poly=q, ad=(p.get('names') or {}).get('primary'), sinif=p.get('class'), alt=sub, kat=p.get('num_floors'),
                  h_dsm=float(nf[j, i]), h_wsf=float(wsf[j, i]), alan=q.area, cx=cx, cy=cy, rects=dikdortgenler(q)))
pickle.dump(K, open(ISL+'binalar.pkl', 'wb'))
A = np.array([[k['h_dsm'], k['h_wsf'], k['alan'], len(k['rects'])] for k in K])
for i, n in enumerate(('dsm', 'wsf', 'alan', 'parça')): print(n, np.percentile(A[:, i], [5, 25, 50, 75, 90, 99]).round(1))
s = A[:, 2] > 200; print('corr', np.corrcoef(A[s, 0], A[s, 1])[0, 1])
bk = [(k['kat'], round(k['h_dsm'], 1), round(k['h_wsf'], 1), int(k['alan'])) for k in K if k['kat']]; print(bk[::6])
