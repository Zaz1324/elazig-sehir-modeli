"""Zemin rengi: Sentinel-2 gerçek renk + kentsel zemin temizliği + arazi kullanımı + ince doku. Parça başına 512x512."""
from ortak import *
import shapely, pickle
from shapely.geometry import shape, LineString
from rasterio import features
from rasterio.transform import from_origin
from rasterio.warp import Resampling as R
from scipy import ndimage as nd
from PIL import Image
W, H = 6656, 4096; px = 2*XM/W; T = from_origin(-XM, YM, px, 2*YM/H); f = yerel(); rng = np.random.default_rng(5)
def buyut(a, o=1):   # yerel ızgara (güney->kuzey) -> doku (kuzey üstte)
    y = (YM-(np.arange(H)+.5)*2*YM/H+YM)/ADIM; x = ((np.arange(W)+.5)*px)/ADIM
    return nd.map_coordinates(a.astype('f4'), np.meshgrid(y, x, indexing='ij'), order=o, mode='nearest')
def cizim(gs, v=1): return features.rasterize([(g, v) for g in gs if not g.is_empty], (H, W), transform=T).astype('f4') if gs else np.zeros((H, W), 'f4')
u = np.load(ISL+'uydu10.npz'); dens = np.load(ISL+'zemin_ham.npz')['yogunluk']; zem = np.load(ISL+'zemin.npy')
c = np.dstack([buyut(raster(VERI+'uydu/sentinel2_visual.tif', ADIM, R.cubic, bant=b), 1) for b in (1, 2, 3)])/255.; ndvi = buyut(u['ndvi'])
# uydu rengini sakinleştir: parlak patlamaları bastır, kızıllığı biraz kır
lum = c@np.array([.3, .59, .11]); c = lum[..., None]+(c-lum[..., None])*.72; c = c*(np.minimum(lum, .55+.35*(1-np.exp(-(np.maximum(lum, .55)-.55)*2)))/np.maximum(lum, .02))[..., None]
pr = np.clip((lum-.5)/.3, 0, 1)[..., None]*.6; c = c*(1-pr)+(np.array([.74, .675, .56])*np.minimum(lum, .8)[..., None]/.72)*pr
c = np.clip(c, 0, 1)**1.06*np.array([.93, .98, .95])
def gur(s, k=1): a = nd.gaussian_filter(rng.standard_normal((H//s+3, W//s+3)).astype('f4'), k); a = nd.zoom(a, s, order=1)[:H, :W]; return a/a.std()
n1, n2, n3 = gur(1, .7), gur(4, .8), gur(24, .9)
# kentsel zemin: toprak/ot/beton karışımı (binaların uydu izi silinir)
kent = np.clip(nd.gaussian_filter(buyut((dens > .045).astype('f4')), 5)*1.5-.25, 0, 1); 
_b = cizim([k['poly'].buffer(9) for k in pickle.load(open(ISL+'binalar.pkl', 'rb'))]); kent = np.maximum(kent, np.clip(nd.gaussian_filter(_b, 3)*1.25, 0, 1))
kent = np.maximum(kent, np.clip(nd.gaussian_filter(buyut(((u['wc'] == 50) & (u['ndvi'] < .42)).astype('f4')), 5)*1.35, 0, 1))
yes = np.clip((nd.gaussian_filter(ndvi, 4)-.16)/.28+n2*.10, 0, 1)
ot, toprak, beton = np.array([.41, .46, .28]), np.array([.62, .55, .44]), np.array([.62, .59, .54]); yg = np.clip(buyut(nd.gaussian_filter(dens, 3))*4.2+n2*.07+n3*.05, 0, .92)
kz = (toprak*(1-yg[..., None])+beton*yg[..., None]); kz = kz*(1-yes[..., None]*.85)+ot*yes[..., None]*.85; c = c*(1-kent[..., None]*.98)+kz*kent[..., None]*.98
# arazi kullanımı poligonları
LU = {}
for x in oku('land_use')+oku('water')+oku('land'):
    g = shapely.make_valid(shapely.transform(shape(x['geometry']), f, interleaved=False))
    if g.geom_type in ('Polygon', 'MultiPolygon'): LU.setdefault(x['properties']['class'], []).append(g)
def boya(sinif, renk, g=.8, yum=1.):
    global c
    m = nd.gaussian_filter(cizim([q for s in sinif for q in LU.get(s, [])]), yum)*g; c = c*(1-m[..., None])+np.array(renk)*m[..., None]
boya(['industrial'], [.60, .585, .56], .45); boya(['school', 'hospital'], [.63, .60, .55], .45); boya(['park', 'grass'], [.41, .50, .27], .75); boya(['cemetery'], [.42, .47, .31], .6); boya(['quarry'], [.76, .72, .64], .5)
boya(['pond', 'reservoir', 'water', 'swimming_pool'], [.24, .42, .47], .95, .7)
# yamaç gölgesi (hafif) ve ince doku
gy, gx = np.gradient(zem, ADIM); eg = np.hypot(gx, gy); kav = nd.gaussian_filter(zem, 3)-zem; c *= (1-.10*np.clip(buyut(eg)*1.4, 0, 1)-.05*np.clip(buyut(kav)/2, -1, 1))[..., None]
kir = 1-kent; c *= (1+n1*(.006+.006*kir)+n2*(.012+.010*kir)+n3*.018)[..., None]; lm = c@np.array([.3, .59, .11]); kr = np.clip((.36-lm)/.2, 0, 1)[..., None]*.8*(1-kent[..., None]); c = c*(1-kr)+np.array([.345, .385, .235])*(.75+lm[..., None]*.9)*kr; c = np.clip(c, .03, .93)
im = (c*255).astype('u1'); D = KOK+'/02_blender/dokular/'; os.makedirs(D+'zemin', exist_ok=True); Image.fromarray(im).save(D+'zemin_tam.jpg', quality=91)
for i in range(13):
    for j in range(8): Image.fromarray(im[H-(j+1)*512:H-j*512, i*512:(i+1)*512]).save(D+f'zemin/zemin_{i:02d}_{j:02d}.jpg', quality=90)
# 16 bit yükseklik haritası (oyun motoru için)
O = KOK+'/04_oyun/zemin/'; os.makedirs(O, exist_ok=True); a, b = float(np.floor(zem.min())), float(np.ceil(zem.max()))
Image.fromarray(((zem[::-1]-a)/(b-a)*65535).round().astype('u2')).save(O+'yukseklik_16bit.png')
json.dump(dict(genislik_m=2*XM, yukseklik_m=2*YM, adim_m=ADIM, piksel=[NX, NY], z_min=a, z_maks=b, sifir_kotu_deniz_seviyesi_m=Z0, formul='z = z_min + piksel/65535*(z_maks-z_min)', satir_sirasi='üst satır = kuzey', merkez_utm37n=[E0, N0]), open(O+'yukseklik_16bit.json', 'w'), indent=1, ensure_ascii=False)
Image.fromarray(im).resize((1664, 1024)).save(os.environ.get('ONIZ', '/dev/null'), 'PNG') if os.environ.get('ONIZ') else None
