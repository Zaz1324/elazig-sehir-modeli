"""Bina izi -> kategorili yapı yerleşimi; ağaç, araç, lamba, direk noktaları."""
import collections, pickle
from ortak import *; from tipler import *
import shapely
from shapely.geometry import shape, box, LineString, Point, Polygon
from shapely import affinity
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from rasterio.warp import Resampling as R
rng = np.random.default_rng(23); f = yerel(); zem = np.load(ISL+'zemin.npy'); K = pickle.load(open(ISL+'binalar.pkl', 'rb')); Y = pickle.load(open(ISL+'yollar.pkl', 'rb'))
dens = np.load(ISL+'zemin_ham.npz')['yogunluk']; alan = box(-XM, -YM, XM, YM)
def g_yerel(x): return shapely.make_valid(shapely.transform(shape(x['geometry']), f, interleaved=False))
LU = collections.defaultdict(list); isim = []
for x in oku('land_use'):
    g = g_yerel(x); p = x['properties']
    if g.geom_type in ('Polygon', 'MultiPolygon') and g.intersects(alan): LU[p['class']].append((g, (p.get('names') or {}).get('primary')))
def ic(c):
    t = shapely.union_all([g for k in c for g, _ in LU.get(k, [])]) if any(LU.get(k) for k in c) else Polygon(); shapely.prepare(t); return t
okul, uni, hast, san, askeri = ic(['school']), ic(['university', 'college']), ic(['hospital']), ic(['industrial']), ic(['military'])
PL = collections.defaultdict(list)
for x in oku('place'):
    p = x['properties']
    if p['confidence'] < .6: continue
    q = np.array(f(*x['geometry']['coordinates'])); PL[p.get('basic_category')].append((*q, p['names']['primary']))
def agac(*k): v = [q[:2] for c in k for q in PL[c]]; return cKDTree(v or [[9e9, 9e9]])
tY = {k: agac(*v) for k, v in dict(yakit=['gas_station', 'fueling_station'], otel=['hotel'], okul=['elementary_school', 'middle_school', 'high_school'],
      hast=['hospital'], devlet=['government_office'], polis=['police_station'], itf=['fire_station'], spor=['sport_or_fitness_facility'],
      dukkan=['restaurant', 'cafe', 'fashion_and_apparel_store', 'food_and_beverage_store', 'electronics_store', 'casual_eatery', 'bank_or_credit_union', 'pharmacy_and_drug_store', 'personal_or_beauty_service', 'hardware_home_and_garden_store', 'shopping']).items()}
import rasterio
with rasterio.open(VERI+'uydu/sentinel2_visual.tif') as d0: pass
rgb = np.dstack([raster(VERI+'uydu/sentinel2_visual.tif', ADIM, R.average, bant=b) for b in (1, 2, 3)])
red = raster(VERI+'uydu/sentinel2_red.tif', ADIM, R.average); nir = raster(VERI+'uydu/sentinel2_nir.tif', ADIM, R.average); ndvi = (nir-red)/(nir+red+1)
wc = raster(VERI+'uydu/esa_worldcover.tif', ADIM, R.mode, 'u1'); np.savez_compressed(ISL+'uydu10.npz', rgb=rgb.astype('u1'), ndvi=ndvi.astype('f4'), wc=wc)
def px(a, x, y): return a[np.clip(np.round((np.asarray(y)+YM)/ADIM).astype(int), 0, NY-1), np.clip(np.round((np.asarray(x)+XM)/ADIM).astype(int), 0, NX-1)]
# yollar
ana = [y for y in Y if y['sinif'] in ('AnaYol', 'Cadde', 'Sokak')]
yp = np.vstack([y['xy'] for y in ana]); ytree = cKDTree(yp); ysin = np.concatenate([[{'AnaYol': 2, 'Cadde': 1, 'Sokak': 0}[y['sinif']]]*len(y['xy']) for y in ana]); ct = cKDTree(yp[ysin >= 1])
yb = [LineString(y['xy']).buffer(y['w']/2+.4, cap_style='flat') for y in Y if y['sinif'] != 'YayaYolu']; yt = shapely.STRtree(yb)
KAYNAK = 'harita'; gyE, gxE = np.gradient(zem, ADIM); EGIM = nd.maximum_filter(np.hypot(gxE, gyE), 5)
_sur = [np.array(shapely.transform(shape(x['geometry']), f, interleaved=False).coords if x['geometry']['type'] == 'LineString' else shapely.transform(shape(x['geometry']), f, interleaved=False).exterior.coords) for x in oku('infrastructure') if x['properties']['class'] == 'city_wall']
KALE_IC = shapely.concave_hull(shapely.MultiPoint(np.vstack(_sur)), .35).buffer(4)
OUT = []; say = collections.Counter(); IZ = []
def dik(x, y, a, w, d):
    c, s = np.cos(a), np.sin(a); return Polygon([(x+c*i*w/2-s*j*d/2, y+s*i*w/2+c*j*d/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def yola_cevir(x, y, a, d):
    """Ön cepheyi (-Y) en yakın yola döndürür."""
    e, i = ytree.query([x, y], k=3); v = yp[i].mean(0)-[x, y]; n = np.array([np.sin(a), -np.cos(a)]); return a if v@n >= 0 else a+np.pi
def koy(tip, x, y, a, w, d, ad=None, esit=False, lim=(.72, 1.4), kaydir=True):
    T = TIP[tip]; p = dik(x, y, a, w, d)
    if kaydir:
        for _ in range(4):
            h = yt.query(p, 'intersects')
            if not len(h): break
            u = shapely.union_all([yb[i] for i in h]).intersection(p)
            if u.is_empty or u.area < .02*p.area: break
            if u.area > .55*p.area: say['yol_ustu_silindi'] += 1; return
            c = np.array(u.centroid.coords[0]); v = np.array([x, y])-c; v /= np.linalg.norm(v)+1e-6; m = min(3., .5+u.area/max(w, d))
            x += v[0]*m*.6; y += v[1]*m*.6; w, d = w*.95, d*.95; p = dik(x, y, a, w, d)
    sx, sy = w/T['w'], d/T['d']
    if esit: sx = sy = np.sqrt(sx*sy)
    sx, sy = np.clip([sx, sy], *lim); kos = np.array(dik(x, y, a, T['w']*sx, T['d']*sy).exterior.coords)[:4]; zk = ornek(zem, kos[:, 0], kos[:, 1])
    OUT.append(dict(id=len(OUT), tip=tip, kategori=T['kategori'], x=round(float(x), 2), y=round(float(y), 2), z=round(float(np.percentile(zk, 70)), 2),
        rot=round(float((a+np.pi) % (2*np.pi)-np.pi), 4), sx=round(float(sx), 3), sy=round(float(sy), 3), sz=1.0, kat=T['kat'], ad=ad, kaynak=KAYNAK))
    IZ.append(dik(x, y, a, T['w']*sx, T['d']*sy)); say[T['kategori']] += 1
def boy_sec(w, d, b): return min(b, key=lambda k: abs(np.log(w/b[k][0]))+abs(np.log(d/b[k][1])))
simge = {n: (e-E0, no-N0) for n, (_, e, no, _) in SIMGE.items()}; SP = {}
for n, (x, y) in simge.items():
    k = min(K, key=lambda k: k['poly'].distance(Point(x, y))+(0 if k['alan'] > 500 else 200)-(.0002*k['alan'])); k['simge'] = n
    SP[n] = dict(poly=[np.array(k['poly'].exterior.coords)[:-1].tolist()]+[np.array(q.coords)[:-1].tolist() for q in k['poly'].interiors], alan=k['alan'], osm=k['ad'])
    print(n, k['ad'], round(k['alan']))
KALE = next(k for k in K if k['ad'] and 'Ulu Cami' in k['ad'] and 'Harput' in k['ad']); KALE['simge'] = 'UluCami_Harput'
for k in K:
    x, y, A, ad = k['cx'], k['cy'], k['alan'], k['ad']; s = k['sinif']; q = Point(x, y); rk = k['rects']; b0 = max(rk, key=lambda r: r[3]*r[4]) if rk else None
    if not rk or KALE_IC.contains(q) or (not k.get('simge') and any(Polygon(SP[n]['poly'][0]).contains(q) for n in SP)): continue
    if k.get('simge'):
        if k['simge'] == 'UluCami_Harput': TIP.setdefault('UluCami_Harput', dict(kategori=TAR, w=36, d=30, kat=1)); mr = b0; koy('UluCami_Harput', x, y, mr[2], mr[3], mr[4], ad, esit=True, kaydir=False); continue
        n = k['simge']; c = k['poly'].centroid; kos = np.array(k['poly'].exterior.coords); z = float(np.percentile(ornek(zem, kos[:, 0], kos[:, 1]), 75))
        SP[n].update(cx=c.x, cy=c.y, z=z); OUT.append(dict(id=len(OUT), tip=n, kategori=SIMGE[n][0], x=round(c.x, 2), y=round(c.y, 2), z=round(z, 2), rot=0., sx=1., sy=1., sz=1., kat=SIMGE[n][3], ad=ad or n.replace('_', ' '))); IZ.append(Polygon(k['poly'].exterior)); say[SIMGE[n][0]] += 1; continue
    r, gg, bb = px(rgb, x, y); kirmizi = (float(r)-float(bb))/(float(r)+float(bb)+1); parlak = (r+gg+bb)/3
    harput = x > 3500 and y > 2550
    def tek(tip, **kw): koy(tip, *b0[:2], yola_cevir(*b0[:3], b0[4]), b0[3], b0[4], ad, **kw)
    if s == 'mosque' or (ad and ('Cami' in ad or 'Mescid' in ad and 'Türbe' not in ad)):
        mr = b0; a = min((mr[2]+i*np.pi/2 for i in range(4)), key=lambda a: -(-np.cos(a)))   # kapı kuzeye, mihrap güneye (kıble)
        L = np.sqrt(A); koy('Cami_S' if L < 15.5 else 'Cami_M' if L < 26 else 'Cami_L', x, y, a, L, L, ad, esit=True, kaydir=False); continue
    if ad and 'Türbe' in ad: koy('Kumbet_A', x, y, b0[2], 9, 9, ad, esit=True, kaydir=False); continue
    if s == 'church' or (ad and 'Kilise' in ad): a = b0[2]+np.pi/2; koy('Kilise_A', x, y, a, b0[4], b0[3], ad, kaydir=False); continue
    ys, yi = ct.query([x, y]); yakin = lambda t, m: tY[t].query([x, y])[0] < m
    if ad and ('İtfaiye' in ad): tek('Itfaiye_A'); continue
    if ad and ('Polis Merkezi' in ad): tek('Karakol_A'); continue
    if A > 60 and A < 700 and yakin('yakit', 16) and ys < 70: tek('Akaryakit_A', esit=True, lim=(.6, 1.1)); PL['kul'].append(1); continue
    tur = None
    if A > 260 and hast.contains(q): tur = 'hast'
    elif A > 220 and uni.contains(q): tur = 'uni'
    elif A > 260 and (okul.contains(q) or s in ('school', 'university') or (yakin('okul', 18) and A > 420)): tur = 'okul'
    elif A > 450 and yakin('hast', 14): tur = 'hast'
    elif A > 350 and yakin('devlet', 15): tur = 'devlet'
    elif A > 250 and yakin('otel', 12): tur = 'otel'
    kk = 1 if harput else 1.12
    h = k['h_wsf']*kk; h = max(h, k['h_dsm']*1.3) if A > 250 and px(EGIM, x, y) < .13 else h
    kat = k['kat'] or h/2.9
    if not k['kat']:
        if A < 60: kat = 1
        elif A < 115: kat = min(kat, 2.4)
        elif A < 170: kat = min(kat, 4.4)
        elif k['h_wsf'] < 2.2 and 230 < A < 900 and len(rk) < 3 and dens[int((y+YM)/ADIM), int((x+XM)/ADIM)] > .1 and ndvi[int((y+YM)/ADIM), int((x+XM)/ADIM)] < .3 and k['h_dsm'] > .7: kat = 5   # 2012 sonrası yeni konut alanları
        kat = kat+rng.normal(0, .45)
    if harput: kat = min(kat, 3)
    kat = int(np.clip(round(kat), 1, 12))
    carsi = -300 < x < 2900 and -1150 < y < 900 and not san.contains(q)
    sanayi = san.contains(q) or (parlak > 178 and A > 260 and kat <= 3 and kirmizi < .16 and not (carsi and A < 900)) or s in ('industrial', 'warehouse', 'hangar') or (A > 1500 and kat <= 4 and not tur and not carsi) or (3050 < x < 3800 and -1250 < y < -380 and A > 120)
    sanayi = sanayi and not harput
    for (rx, ry, ra, rw, rd) in rk:
        a = yola_cevir(rx, ry, ra, rd); ar = rw*rd
        if tur == 'hast': koy('Hastane_A' if ar > 800 else 'Hastane_B' if ar > 380 else 'SaglikOcagi_A', rx, ry, a, rw, rd, ad); continue
        if tur == 'uni': koy('Fakulte_A' if ar > 780 else 'Fakulte_B' if ar > 330 else 'ResmiDaire_B', rx, ry, a, rw, rd, ad); continue
        if tur == 'okul': koy('Okul_A' if ar > 700 else 'Okul_B' if ar > 330 else 'SaglikOcagi_A', rx, ry, a, rw, rd, ad); continue
        if tur == 'devlet': koy('ResmiDaire_A' if ar > 480 else 'ResmiDaire_B', rx, ry, a, rw, rd, ad); continue
        if tur == 'otel': koy('Otel_A' if kat >= 6 else 'Otel_B', rx, ry, a, rw, rd, ad); continue
        if sanayi:
            if rw/rd > 2.6 and rd < 18: tp = 'SanayiDukkan_A'
            elif ar > 1500: tp = 'Fabrika_'+rng.choice(['A', 'B'])
            elif ar > 520: tp = 'Depo_'+rng.choice(['A', 'B'])
            else: tp = 'Atolye_'+rng.choice(['A', 'B'])
            T = TIP[tp]; n = max(1, round(rw/(T['w']*1.35))); m = max(1, round(rd/(T['d']*1.35))); c, sn = np.cos(a), np.sin(a)
            for i in range(n):
                for j in range(m): u, v = ((i+.5)/n-.5)*rw, ((j+.5)/m-.5)*rd; koy(tp, rx+c*u-sn*v, ry+sn*u+c*v, a, rw/n, rd/m, ad)
            continue
        if carsi and A > 1500 and ar > 900 and not harput and kat <= 5:
            if ar > 2300: koy('AVM_Genel', rx, ry, a, rw, rd, ad, lim=(.5, 1.5)); continue
            n = max(1, round(rw/32)); c, sn = np.cos(a), np.sin(a); [koy(f'IsHani_{4 if kat < 5 else 6}K_{rng.choice(["A", "B"])}', rx+c*((i+.5)/n-.5)*rw, ry+sn*((i+.5)/n-.5)*rw, a, rw/n, rd, ad) for i in range(n)]; continue
        if harput and ar >= 260:
            n, m_ = max(1, round(rw/13)), max(1, round(rd/11)); c, sn = np.cos(a), np.sin(a)
            for i in range(n):
                for j in range(m_): u, v = ((i+.5)/n-.5)*rw, ((j+.5)/m_-.5)*rd; koy('HarputEvi_'+rng.choice(['A', 'B']), rx+c*u-sn*v, ry+sn*u+c*v, a, rw/n*.96, rd/m_*.96, ad)
            continue
        if harput and ar < 700: koy('HarputEvi_'+rng.choice(['A', 'B']), rx, ry, a, rw, rd, ad); continue
        if ar < 48: koy('Kulube_'+rng.choice(['A', 'B']), rx, ry, a, rw, rd, ad, lim=(.55, 1.5)); continue
        kir = kirmizi+rng.normal(0, .03) > .17
        if kat <= 2 and ar < 330:
            v = rng.choice(['A', 'B', 'C'] if kir else ['D', 'C', 'D'])
            koy(('Villa_'+rng.choice(['A', 'B'])) if kat == 2 and 130 < ar < 330 and ndvi[int((ry+YM)/ADIM), int((rx+XM)/ADIM)] > .22 else f'Ev_{kat}K_{v}', rx, ry, a, rw, rd, ad, lim=(.6, 1.5)); continue
        kt = max(3, kat); c, sn = np.cos(a), np.sin(a)
        if kt >= 8 and rw > 17 and rd > 13:
            tb = dict(S=(22, 20), L=(32, 18)); n = max(1, round(rw/33)); m = max(1, round(rd/24)); kk_ = min((8, 10, 12), key=lambda q: abs(q-kt))
            for i in range(n):
                for j in range(m):
                    u, v = ((i+.5)/n-.5)*rw, ((j+.5)/m-.5)*rd; bs = boy_sec(rw/n, rd/m, tb); koy(f'Blok_{bs}_{kk_}K_{rng.choice(["A", "B"])}', rx+c*u-sn*v, ry+sn*u+c*v, a, rw/n, rd/m, ad)
            continue
        if s == 'apartments' and 400 < ar < 900 and abs(kt-5) < 2: koy('TOKI_5K_'+rng.choice(['A', 'B']), rx, ry, a, rw, rd, ad); continue
        if 'TOKI' not in str(ad) and k['h_wsf'] < 2.2 and kt == 5 and ar > 380 and rw/rd < 1.8: koy('TOKI_5K_'+('A' if x > 0 else 'B'), rx, ry, a, rw, rd, ad); continue
        n = max(1, int(np.ceil(rw/36))) if rw > 36 else 1; n = max(n, round(rw/26)); m = max(1, round(rd/17)); dk = ys < 24 and kt >= 3 or tY['dukkan'].query([rx, ry])[0] < 13
        dsay = len(tY['dukkan'].query_ball_point([rx, ry], 35))
        for i in range(n):
            for j in range(m):
                u, v = ((i+.5)/n-.5)*rw, ((j+.5)/m-.5)*rd; kt2 = int(np.clip(kt+(rng.integers(-1, 2) if n*m > 1 else 0), 3, 7)); bs = boy_sec(rw/n, rd/m, BOY); aa = a+np.pi if m > 1 and j == m-1 else a
                if dsay > 14 and rw/n > 17 and rng.random() < .3: tp = f'IsHani_{4 if kt2 < 6 else 6}K_{rng.choice(["A", "B"])}'
                elif dk: tp = f'DukkanliApt_{bs}_{kt2}K_{rng.choice(["A", "B"]) if kir else "C"}'
                else: tp = f'Apartman_{bs}_{kt2}K_{rng.choice(["A", "B"] if kir else ["C", "D"])}'
                koy(tp, rx+c*u-sn*v, ry+sn*u+c*v, aa, rw/n, rd/m, ad)
# --- uydudan tamamlama: haritada izi olmayan ama kırmızı çatısı görünen yerler
from rasterio import features as rf; from rasterio.transform import from_origin as fo
KAYNAK = 'uydu'; AD2 = 2.; w2, h2 = int(2*XM/AD2), int(2*YM/AD2); t2 = fo(-XM, YM, AD2, AD2)
yasak = [p.buffer(1.6) for p in IZ]+[LineString(y['xy']).buffer(y['w']/2+2.6) for y in Y if y['sinif'] != 'YayaYolu']+[g for c in ('park', 'cemetery', 'pitch', 'stadium', 'playground', 'military', 'railway') for g, _ in LU[c]]
DOLU = rf.rasterize([(g, 1) for g in yasak if not g.is_empty], (h2, w2), transform=t2, dtype='u1').astype(bool)
F4 = rgb.astype('f4'); RG = (F4[..., 0]-F4[..., 1])/(F4[..., 0]+F4[..., 1]+1); RB = (F4[..., 0]-F4[..., 2])/(F4[..., 0]+F4[..., 2]+1); LM = F4.mean(-1)
sk = nd.uniform_filter((wc == 50).astype('f4'), 9) > .55; cat = (RG > .128) & (RB > .245) & (LM > 80) & (LM < 200) & (ndvi < .36) & (wc == 50) & sk & (nd.uniform_filter(dens, 25) > .05)
jj, ii = np.nonzero(cat); o = np.argsort(-RG[jj, ii]); print('çatı izi pikseli', len(o)); wsfr = None
wz = nd.gaussian_filter(np.where(np.load(ISL+'zemin_ham.npz')['wsf'] < 0, 0, np.load(ISL+'zemin_ham.npz')['wsf']), 1); n0 = len(OUT)
BY = [(28, 15), (20, 14), (14, 11), (11, 9)]; Uu = np.linspace(-.5, .5, 9)
for q in o:
    x0, y0 = ii[q]*ADIM-XM, jj[q]*ADIM-YM; e, k_ = ytree.query([x0, y0], k=4)
    if e[0] > 90 or abs(x0) > XM-30 or abs(y0) > YM-30: continue
    v = yp[k_[1]]-yp[k_[0]]; a0 = np.arctan2(v[1], v[0]); h = px(wz, x0, y0)*1.12; kt = int(np.clip(round(h/2.9+rng.normal(0, .5)), 1, 7)); ok = False
    for w_, d_ in BY[(0 if kt >= 3 else 2):]:
        for a1 in (a0, a0+np.pi/2):
            for ox, oy in ((0, 0), (5, 0), (-5, 0), (0, 5), (0, -5)):
                c, s_ = np.cos(a1), np.sin(a1); uu, vv = np.meshgrid(Uu*w_, Uu*d_); X_, Y_ = x0+ox+c*uu-s_*vv, y0+oy+s_*uu+c*vv; ci, ri_ = ((X_+XM)/AD2).astype(int), ((YM-Y_)/AD2).astype(int)
                if ci.min() < 0 or ri_.min() < 0 or ci.max() >= w2 or ri_.max() >= h2 or DOLU[ri_, ci].any() or px(cat, X_, Y_).mean() < .45: continue
                ok = True; break
            if ok: break
        if ok: break
    if not ok: continue
    bs = {28: 'L', 20: 'M', 14: 'S', 11: None}[w_]; a1 = yola_cevir(x0+ox, y0+oy, a1, d_); yd, _ = ct.query([x0, y0]); dk = yd < 26 or tY['dukkan'].query([x0, y0])[0] < 16
    if kt >= 3 and bs: tp = f'DukkanliApt_{bs}_{kt}K_{rng.choice(["A", "B"])}' if dk else f'Apartman_{bs}_{kt}K_{rng.choice(["A", "B"])}'
    else: tp = f'Ev_{min(kt, 2)}K_{rng.choice(["A", "B", "C"])}'
    m0 = len(OUT); koy(tp, x0+ox, y0+oy, a1, w_*rng.uniform(.94, 1.05), d_*rng.uniform(.94, 1.05))
    if len(OUT) > m0: X_, Y_ = [np.round(z_, 3) for z_ in (X_, Y_)]; g = IZ[-1].buffer(2.2); bx0, by0, bx1, by1 = g.bounds; r0, r1, c0, c1 = int((YM-by1)/AD2), int((YM-by0)/AD2)+1, int((bx0+XM)/AD2), int((bx1+XM)/AD2)+1; sub = rf.rasterize([(g, 1)], (r1-r0, c1-c0), transform=fo(-XM+c0*AD2, YM-r0*AD2, AD2, AD2), dtype='u1').astype(bool); DOLU[r0:r1, c0:c1] |= sub[:h2-r0, :w2-c0]
print('uydudan tamamlanan yapı', len(OUT)-n0); KAYNAK = 'harita'
# sahalar, direkler, duraklar
bt = shapely.STRtree(IZ); bos = lambda p: not len(bt.query(p, 'intersects'))
for c in ('pitch', 'stadium', 'playground'):
    for g, ad in LU[c]:
        for g in getattr(g, 'geoms', [g]):
            mr = g.minimum_rotated_rectangle
            if mr.geom_type != 'Polygon' or not alan.contains(mr): continue
            q = np.array(mr.exterior.coords); e1, e2 = q[1]-q[0], q[2]-q[1]; L, W = np.hypot(*e1), np.hypot(*e2); a = np.arctan2(e1[1], e1[0])
            if L < W: L, W = W, L; a += np.pi/2
            cx, cy = mr.centroid.coords[0]; tp = 'OyunParki_A' if c == 'playground' else 'FutbolSahasi_A' if L > 70 else 'HaliSaha_A' if L > 32 else 'BasketSahasi_A'
            if c == 'stadium' or Point(cx, cy).distance(Point(*simge['Stadyum_Elazig'])) < 120: continue
            koy(tp, cx, cy, a, L, W, ad, kaydir=False, lim=(.5, 1.6))
for x in oku('infrastructure'):
    p = x['properties']; g = g_yerel(x); c = g.centroid; cl = p['class']
    if not alan.buffer(-20).contains(c): continue
    if cl == 'power_tower': koy('EnerjiDiregi_A', c.x, c.y, rng.random()*.3, 8, 8, kaydir=False)
    elif cl == 'communication_tower': koy('RadyoKulesi_A', c.x, c.y, 0, 6, 6, (p.get('names') or {}).get('primary'), kaydir=False)
    elif cl == 'bus_stop':
        e, i = ytree.query([c.x, c.y], k=2); v = yp[i[1]]-yp[i[0]]; a = np.arctan2(v[1], v[0]); koy('OtobusDuragi_A', c.x, c.y, yola_cevir(c.x, c.y, a, 2), 4.5, 1.8)
    elif cl in ('plant', 'generator') and g.geom_type == 'Polygon' and g.area > 1500:
        x0, y0, x1, y1 = g.bounds
        for yy in np.arange(y0+4, y1, 9):
            for xx in np.arange(x0+13, x1, 26):
                if g.contains(box(xx-12, yy-2, xx+12, yy+2)): koy('GunesPaneli_A', xx, yy, 0, 24, 4, kaydir=False)
# --- noktasal örnekler (ağaç, araç, lamba): [x,y,z,rot,ölçek,tip]
engel = shapely.union_all(np.array([p.buffer(1.8) for p in IZ])); shapely.prepare(engel); yolb = shapely.union_all(np.array([LineString(y['xy']).buffer(y['w']/2+1.2) for y in Y])); shapely.prepare(yolb)
N = []
def nokta(tip, xy, kontrol=True, ol=(.8, 1.25), rot=None, yolda=False):
    xy = np.asarray(xy, float).reshape(-1, 2); m = (abs(xy[:, 0]) < XM-4) & (abs(xy[:, 1]) < YM-4)
    if kontrol: m &= ~shapely.contains_xy(engel, xy[:, 0], xy[:, 1]); m &= yolda | ~shapely.contains_xy(yolb, xy[:, 0], xy[:, 1])
    xy = xy[m]; n = len(xy); tip = np.asarray(tip); tip = tip[m] if tip.ndim else np.full(n, tip); r = rng.random(n)*2*np.pi if rot is None else np.asarray(rot)[m]
    N.extend(zip(xy[:, 0], xy[:, 1], ornek(zem, xy[:, 0], xy[:, 1]), r, rng.uniform(*ol, n), tip))
gx, gy = np.meshgrid(np.linspace(-XM, XM, NX), np.linspace(-YM, YM, NY)); bah = shapely.contains_xy(ic(['park', 'grass']), gx, gy); mez = shapely.contains_xy(ic(['cemetery']), gx, gy)
yog = np.where(wc == 10, .62, 0)+np.where(ndvi > .55, .30, 0)+np.where((ndvi > .42) & (ndvi <= .55), .12, 0)+np.where((ndvi > .3) & (ndvi <= .42), .025, 0)+bah*.12+mez*.10
for tur in range(2):
    m = rng.random(gx.shape) < yog*.62; xy = np.c_[gx[m], gy[m]]+rng.uniform(-5, 5, (m.sum(), 2)); nv = px(ndvi, xy[:, 0], xy[:, 1]); sehir = px(dens, xy[:, 0], xy[:, 1]) > .06; dag = xy[:, 1] > 1400
    u = rng.random(len(xy)); tp = np.where(sehir, np.where(u < .5, 'Cinar_A', np.where(u < .75, 'Cinar_B', np.where(u < .88, 'Cam_A', 'Kavak_A'))),
        np.where(dag, np.where(u < .3, 'Cinar_B', np.where(u < .55, 'Cali_A', np.where(u < .8, 'Cam_B', 'Meyve_B'))), np.where(u < .5, 'Meyve_A', np.where(u < .75, 'Meyve_B', np.where(u < .9, 'Kavak_B', 'Cinar_A')))))
    camlik = (wc[np.clip(np.round((xy[:, 1]+YM)/ADIM).astype(int), 0, NY-1), np.clip(np.round((xy[:, 0]+XM)/ADIM).astype(int), 0, NX-1)] == 10) & (rng.random(len(xy)) < .5) & ~sehir; tp = np.where(camlik, 'Cam_A', tp); nokta(tp, xy)
gyz, gxz = np.gradient(zem, ADIM); eg = np.hypot(gxz, gyz); m = (rng.random(gx.shape) < np.clip(eg-.32, 0, .3)*.12) & (ndvi < .25); nokta(rng.choice(['Kaya_A', 'Kaya_B'], m.sum()), np.c_[gx[m], gy[m]], ol=(.6, 1.9))
m = (rng.random(gx.shape) < .010) & (ndvi > .16) & (ndvi < .3) & (dens < .04); nokta(rng.choice(['Cali_A', 'Cali_B'], m.sum()), np.c_[gx[m], gy[m]], ol=(.6, 1.2))
kav = cKDTree(yp)
for y in ana:
    ln = LineString(y['xy']); L = ln.length; w = y['w']/2
    if L < 25 or y['kopru'].any(): continue
    c = y['xy'].mean(0); sh = px(dens, *c)
    def yan(ts, of, tip, **kw):
        a = np.array([ln.interpolate(t).coords[0] for t in ts]); b = np.array([ln.interpolate(min(t+1, L)).coords[0] if t+1 < L else ln.interpolate(t-1).coords[0] for t in ts]); v = b-a; v[[t+1 >= L for t in ts]] *= -1
        v /= np.linalg.norm(v, axis=1)[:, None]+1e-9; of = np.broadcast_to(of, len(a)); q = a+np.c_[-v[:, 1], v[:, 0]]*of[:, None]; nokta(tip, q, rot=np.arctan2(v[:, 1], v[:, 0])+(kw.pop('ek', 0)), **kw)
    if y['sinif'] in ('Cadde', 'AnaYol') and sh > .04:
        ts = np.arange(14, L-8, 38.); 
        if len(ts): yan(ts, w+1.6, 'SokakLambasi_A', ol=(1, 1), ek=-np.pi/2)
        ts = np.arange(9, L-6, 13.); ts = ts[rng.random(len(ts)) < .5]
        if len(ts): yan(ts, -(w+1.7), rng.choice(['Cinar_A', 'Cinar_B'], len(ts)), ol=(.55, .85))
        ts = np.arange(10, L-8, 24.); ts = ts[rng.random(len(ts)) < .42]
        if len(ts): sg = rng.choice([-1, 1], len(ts)); [yan(ts[sg == q], q*w*.5, rng.choice(['Araba_A', 'Araba_B', 'Araba_C', 'Araba_D', 'Minibus_A', 'Otobus_A', 'Kamyon_A'], (sg == q).sum(), p=[.22, .22, .2, .14, .12, .05, .05]), ol=(1, 1), yolda=True, ek=np.pi if q == 1 else 0) for q in (-1, 1) if (sg == q).any()]
    elif y['sinif'] == 'Sokak' and sh > .1:
        ts = np.arange(9, L-9, 6.2); ts = ts[rng.random(len(ts)) < min(.28, sh*.7)]
        if len(ts): yan(ts, rng.choice([-1, 1])*(w-1.05), rng.choice(['Araba_A', 'Araba_B', 'Araba_C', 'Araba_D', 'Minibus_A'], len(ts), p=[.3, .27, .24, .13, .06]), ol=(1, 1), yolda=True)
print(say, len(OUT)); print(collections.Counter(n[5] for n in N), len(N)); print(collections.Counter(o['tip'].rsplit('_', 1)[0] for o in OUT).most_common(60))
json.dump(dict(simge=SP), open(ISL+'simgeler.json', 'w')); json.dump(OUT, open(ISL+'yapilar.json', 'w'), ensure_ascii=False)
tl = sorted({n[5] for n in N}); np.savez_compressed(ISL+'noktalar.npz', tip=np.array(tl), veri=np.array([(a, b, c, d, e, tl.index(t)) for a, b, c, d, e, t in N], 'f4'))
# Harput kalesi surları + pilon hatları
W = []
for x in oku('infrastructure'):
    if x['properties']['class'] == 'city_wall':
        g = g_yerel(x); g = g.exterior if g.geom_type == 'Polygon' else g; W.append(np.array(g.coords).tolist())
json.dump(W, open(ISL+'kale.json', 'w')); print('sur', [(len(w), np.mean(w, 0).round().tolist(), round(LineString(w).length)) for w in W])
P_ = np.vstack([np.array(w) for w in W]); o = P_.mean(0); zo = float(ornek(zem, *o)); S3 = []
for w in W:
    g = LineString(w); n = max(2, int(g.length/5)); q = np.array([g.interpolate(t).coords[0] for t in np.linspace(0, g.length, n)]); S3.append(dict(xy=q.tolist(), z=ornek(zem, q[:, 0], q[:, 1]).tolist()))
json.dump(dict(o=[*o.tolist(), zo], sur=S3), open(ISL+'kale3d.json', 'w')); print('kale kotları', min(min(s['z']) for s in S3), max(max(s['z']) for s in S3))
OUT.append(dict(id=len(OUT), tip='HarputKalesi', kategori=TAR, x=round(o[0], 2), y=round(o[1], 2), z=round(zo, 2), rot=0., sx=1., sy=1., sz=1., kat=1, ad='Harput Kalesi')); json.dump(OUT, open(ISL+'yapilar.json', 'w'), ensure_ascii=False)
