"""Ortak ayarlar: oyun alanı, koordinat sistemi, yardımcılar."""
import os, json, numpy as np
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI, ISL = KOK+'/01_veri/', KOK+'/01_veri/islenmis/'
CRS = 'EPSG:32637'                 # UTM 37K, birim metre
E0, N0, Z0 = 518000., 4281000., 1000.   # yerel (0,0,0) = bu nokta, deniz seviyesinden 1000 m
XM, YM = 6500., 4000.              # harita yarı boyutları (13 x 8 km)
ADIM = 10.                         # zemin ızgarası (m)
PARCA = 1000.                      # zemin parçası (m)
NX, NY = int(2*XM/ADIM)+1, int(2*YM/ADIM)+1
def oku(ad): return json.load(open(VERI+'harita/overture_%s.geojson'%ad))['features']
def yerel():
    from pyproj import Transformer
    T = Transformer.from_crs(4326, 32637, always_xy=True)
    def f(x, y, z=None):
        e, n = T.transform(x, y); return np.asarray(e)-E0, np.asarray(n)-N0
    return f
def raster(yol, adim, yontem, dtype='f4', bant=1, kaynak=None):
    """Bir rasterı yerel ızgaraya (satır0 = güney) oturtur."""
    import rasterio
    from rasterio.warp import reproject
    from rasterio.transform import from_origin
    nx, ny = int(2*XM/adim)+1, int(2*YM/adim)+1
    out = np.zeros((ny, nx), dtype)
    t = from_origin(E0-XM-adim/2, N0+YM+adim/2, adim, adim)
    with rasterio.open(yol) as d:
        reproject(rasterio.band(d, bant), out, dst_transform=t, dst_crs=CRS, resampling=yontem)
    return out[::-1]
def ornek(z, x, y, adim=ADIM):
    """Zeminin üçgenlenmiş yüzeyinden birebir yükseklik (köşegen: sol-alt -> sağ-üst)."""
    fx = np.clip((np.asarray(x)+XM)/adim, 0, z.shape[1]-1.0001); fy = np.clip((np.asarray(y)+YM)/adim, 0, z.shape[0]-1.0001)
    i, j = fx.astype(int), fy.astype(int); u, v = fx-i, fy-j
    a, b, c, d = z[j, i], z[j, i+1], z[j+1, i+1], z[j+1, i]
    return np.where(u >= v, a+(b-a)*u+(c-b)*v, a+(c-d)*u+(d-a)*v)
