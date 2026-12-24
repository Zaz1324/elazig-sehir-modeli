"""Yol/ray ağı -> eğimleri düzeltilmiş zemin + araziye oturan yol şeritleri (parça parça)."""
import collections, pickle
from ortak import *
import shapely
from shapely.geometry import shape, box, LineString
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
d = np.load(ISL+'zemin_ham.npz'); zem = nd.gaussian_filter(d['zemin'], .8); dens = d['yogunluk']
GEN = dict(motorway=11, trunk=10, primary=10, secondary=9, tertiary=8, residential=6.4, unclassified=6, living_street=5.5, unknown=5,
           service=4.4, pedestrian=6, track=3.6, footway=2.4, path=1.8, cycleway=2.4, steps=2.4, rail=4.2)
SINIF = dict(motorway='AnaYol', trunk='AnaYol', primary='AnaYol', secondary='Cadde', tertiary='Cadde', track='ToprakYol', path='ToprakYol',
             footway='YayaYolu', cycleway='YayaYolu', steps='YayaYolu', pedestrian='YayaYolu', rail='Ray')
YUK = dict(ToprakYol=.22, YayaYolu=.26, Sokak=.30, Cadde=.36, AnaYol=.42, Ray=.50)
f = yerel(); alan = box(-XM+8, -YM+8, XM-8, YM-8); Y = []
for x in oku('segment'):
    p = x['properties']; c = 'rail' if p['subtype'] == 'rail' else p['class']
    if c not in GEN: c = 'unknown'
    g = shapely.transform(shape(x['geometry']), f, interleaved=False); L0 = g.length
    fl = p.get('road_flags') or p.get('rail_flags') or []; br = [(r.get('between') or [0, 1]) for r in fl if 'is_bridge' in r['values']]
    tn = any('is_tunnel' in r['values'] for r in fl)
    if tn or L0 < 3: continue
    n = max(1, int(np.ceil(L0/9))); s = np.unique(np.round(np.r_[np.linspace(0, L0, n+1), [g.project(shapely.Point(q)) for q in g.coords]], 1))
    s = s[np.r_[True, np.diff(s) > 1.2]]; 
    if len(s) < 2: continue
    s[-1] = L0; xy = np.array([g.interpolate(t).coords[0] for t in s]); kop = np.zeros(len(s), bool)
    for a, b in br: kop |= (s/L0 >= a-1e-3) & (s/L0 <= b+1e-3)
    ic = shapely.contains_xy(alan, xy[:, 0], xy[:, 1])
    for k in np.split(np.arange(len(s)), np.flatnonzero(np.diff(ic.astype(int)))+1):
        if ic[k[0]] and len(k) > 1:
            Y.append(dict(id=len(Y), ad=(p.get('names') or {}).get('primary'), tur=c, sinif=SINIF.get(c, 'Sokak'), w=GEN[c], xy=xy[k], kopru=kop[k]))
print('yol', len(Y), 'km', sum(LineString(y['xy']).length for y in Y)/1000, collections.Counter(y['sinif'] for y in Y))
# --- ağ düğümleri ve köprü rampaları
P = np.vstack([y['xy'] for y in Y]); ky = np.round(P, 1); _, idx = np.unique(ky, axis=0, return_inverse=True); idx = idx.ravel()
o = 0; I = []; J = []; W = []; der = collections.Counter()
for y in Y:
    n = len(y['xy']); y['dug'] = idx[o:o+n]; o += n
    I += list(y['dug'][:-1]); J += list(y['dug'][1:]); W += list(np.hypot(*np.diff(y['xy'], axis=0).T)+.01)
    for q in y['dug'][:-1]: der[q] += 1
    for q in y['dug'][1:]: der[q] += 1
N = idx.max()+1; G = coo_matrix((W, (I, J)), (N, N)).tocsr()
kal = np.zeros(N); ustN = np.zeros(N, bool); tree = shapely.STRtree([LineString(y['xy']) for y in Y]); nk = 0
for y in Y:                                    # verisi baştan sona "köprü" işaretli uzun hatlar: yalnız gerçek kesişmelerde köprü
    if y['kopru'].any() and LineString(y['xy'][y['kopru']] if y['kopru'].sum() > 1 else y['xy']).length > 300:
        ln = LineString(y['xy']); yeni = np.zeros(len(y['xy']), bool)
        for k in tree.query(ln, 'crosses'):
            o = Y[k]
            if o['id'] == y['id'] or o['kopru'].any() or o['sinif'] not in ('AnaYol', 'Cadde', 'Sokak') or set(o['dug']) & set(y['dug']): continue
            for g in getattr(ln.intersection(LineString(o['xy'])), 'geoms', [ln.intersection(LineString(o['xy']))]): yeni |= np.hypot(*(y['xy']-np.array(g.centroid.coords[0])).T) < o['w']/2+11
        print('uzun köprü düzeltildi:', y['ad'], round(ln.length), 'm ->', int(yeni.sum()), 'nokta'); y['kopru'] = yeni
for y in Y:
    if not y['kopru'].any(): continue
    b = np.flatnonzero(y['kopru']); ln = LineString(y['xy'][[max(b[0]-1, 0), *b, min(b[-1]+1, len(y['xy'])-1)]])
    kes = [k for k in tree.query(ln, 'crosses') if Y[k]['sinif'] in ('AnaYol', 'Cadde', 'Sokak', 'Ray') and not (set(Y[k]['dug']) & set(y['dug']))]
    y['ust'] = bool(kes)
    if kes:
        nk += 1; D = dijkstra(G, False, indices=np.unique(y['dug'][b]), min_only=True, limit=130); t = np.clip(1-D/130, 0, 1); t[~np.isfinite(D)] = 0; yaya = y['sinif'] == 'YayaYolu'; ustN |= D <= (.5 if yaya else 20)
        if yaya: continue
        kal = np.maximum(kal, 6.6*np.clip(t*1.12, 0, 1)**2*(3-2*np.clip(t*1.12, 0, 1)))
for y in Y: y['kopru'] = ustN[y['dug']]; y['ust'] = bool(y['kopru'].any())
print('üst geçit', nk)
# --- yol kotu: zemin boyunca yumuşatılmış profil
zp = ornek(zem, P[:, 0], P[:, 1]); zt = np.bincount(idx, zp, N)/np.maximum(np.bincount(idx, minlength=N), 1)
A = G+G.T; dg = np.maximum(np.asarray((A > 0).sum(1)).ravel(), 1); M = (A > 0).astype('f8')
z = zt.copy()
for _ in range(6): z = .5*z+.5*(M@z)/dg
z = zt+np.clip(z-zt, -1.5, 1.5)
# --- zemine işle (yol yatağı düzlenir)
def isle(zem, px, py, pz, r, guc):
    num = np.zeros_like(zem); den = np.zeros_like(zem); fx, fy = (px+XM)/ADIM, (py+YM)/ADIM; i0, j0 = np.round(fx).astype(int), np.round(fy).astype(int)
    for a in range(-2, 3):
        for b in range(-2, 3):
            i, j = i0+a, j0+b; ok = (i >= 0) & (j >= 0) & (i < NX) & (j < NY); q = np.exp(-((i-fx)**2+(j-fy)**2)*ADIM**2/(2*r*r))
            np.add.at(num, (j[ok], i[ok]), (q*pz)[ok]); np.add.at(den, (j[ok], i[ok]), q[ok])
    al = np.clip(den*1.6, 0, 1)*guc; return np.where(den > 1e-4, zem*(1-al)+num/np.maximum(den, 1e-6)*al, zem)
ana = np.concatenate([np.full(len(y['xy']), y['sinif'] in ('AnaYol', 'Cadde', 'Ray', 'Sokak')) for y in Y]); kp = np.concatenate([y['kopru'] & bool(y.get('ust')) for y in Y])
s = ana & ~kp; zem2 = isle(zem, P[s, 0], P[s, 1], (z+kal)[idx][s], 7., .92)
# --- bina platformları (temel tesviyesi)
K = pickle.load(open(ISL+'binalar.pkl', 'rb'))
bx = np.array([[r[0], r[1]] for k in K for r in k['rects']]); br = np.array([max(r[3], r[4]) for k in K for r in k['rects']])
zem3 = isle(zem2, bx[:, 0], bx[:, 1], ornek(nd.gaussian_filter(zem2, .7), bx[:, 0], bx[:, 1]), 7., .6)
yk = cKDTree(P[s]).query(np.stack(np.meshgrid(np.linspace(-XM, XM, NX), np.linspace(-YM, YM, NY)), -1).reshape(-1, 2), distance_upper_bound=12)[0].reshape(NY, NX) < 9
zem3 = np.where(yk, zem2, zem3); zem3 = np.round(zem3-Z0, 2)
print('zemin değişimi (m) p50/p95/maks', np.percentile(abs(zem3+Z0-zem), [50, 95, 100]).round(2)); np.save(ISL+'zemin.npy', zem3.astype('f4'))
# --- şerit geometrisi
G2 = collections.defaultdict(lambda: [[], [], 0]); 
def ekle(tip, V, Q, renkid):
    cx = V[Q].mean(1); ci, cj = ((cx[:, 0]+XM)//PARCA).astype(int), ((cx[:, 1]+YM)//PARCA).astype(int)
    for c in np.unique(ci*100+cj):
        m = ci*100+cj == c; u, inv = np.unique(Q[m], return_inverse=True); g = G2[(tip, int(c//100), int(c % 100))]
        g[0].append(V[u]); g[1].append(np.c_[inv.reshape(-1, 4)+g[2], np.full(m.sum(), renkid)]); g[2] += len(u)
def serit(xy, zc, ofs, dz, tip, rid, asgari=None):
    """ofs: enine kesit konumları; dz: kesit ofset kotları."""
    t = np.gradient(xy, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9; nrm = np.c_[-t[:, 1], t[:, 0]]
    seg = np.diff(xy, axis=0); seg /= np.linalg.norm(seg, axis=1)[:, None]+1e-9
    mt = np.ones(len(xy)); mt[1:-1] = 1/np.clip(np.sqrt((1+(seg[1:]*seg[:-1]).sum(1))/2), .6, 1)
    m = len(ofs); X = xy[:, None]+nrm[:, None]*(np.asarray(ofs)[None, :, None]*mt[:, None, None])
    if zc is None:
        zt_ = ornek(zem3, X[..., 0], X[..., 1]); ek = np.zeros_like(zt_)
        for a in (0, .25, .5, .75, 1):              # hiçbir noktada zemin yolun üstüne çıkmasın
            for b in (0, .5, 1):
                if m < 2: continue
                q = lambda F: (F[:-1, :-1]*(1-a)*(1-b)+F[1:, :-1]*a*(1-b)+F[:-1, 1:]*(1-a)*b+F[1:, 1:]*a*b)
                e = ornek(zem3, q(X[..., 0]), q(X[..., 1]))-q(zt_)
                for sa in (slice(None, -1), slice(1, None)):
                    for sb in (slice(None, -1), slice(1, None)): ek[sa, sb] = np.maximum(ek[sa, sb], e)
        Zv = zt_+ek
    else: Zv = np.repeat(zc[:, None], m, 1)
    V = np.dstack([X, Zv+np.asarray(dz)]).reshape(-1, 3); n = len(xy)
    a = (np.arange(n-1)[:, None]*m+np.arange(m-1)).ravel(); return V, np.c_[a, a+m, a+m+1, a+1]
def ceper(w): return 1.5 if w < 7 else 2.4
KAV = {q for q, n in der.items() if n >= 3}; kavp = cKDTree(np.array([P[np.flatnonzero(idx == q)[0]] for q in KAV])) if KAV else None
kor = []
# köprü tabliyesi kotu: ayaklarda zemin, arada ağ üzerinde doğrusal + hafif kemer
from scipy.sparse.linalg import spsolve
from scipy.sparse import diags
I_, J_, W_ = np.array(I), np.array(J), np.array(W); e = ustN[I_] | ustN[J_]; HN = np.full(N, np.nan); dk = np.unique(np.r_[I_[e], J_[e]]); no = np.full(N, -1); no[dk] = np.arange(len(dk)); xyN = np.zeros((N, 2)); xyN[idx] = P
def tabliye():
    global HN
    g_ = coo_matrix((1/W_[e], (no[I_[e]], no[J_[e]])), (len(dk),)*2).tocsr(); g_ = g_+g_.T; sabit = ~ustN[dk]; zs = ornek(zem3, xyN[dk, 0], xyN[dk, 1]); hedef = (z+kal)[dk]-Z0
    Lp = (diags(np.asarray(g_.sum(1)).ravel()+1e-7)-g_).tocsr(); h_ = np.where(sabit, zs, 0.); u_ = ~sabit; h_[u_] = spsolve(Lp[u_][:, u_].tocsc(), g_[u_][:, sabit]@zs[sabit]+1e-7*hedef[u_])
    kn_ = dijkstra(coo_matrix((W_[e], (no[I_[e]], no[J_[e]])), (len(dk),)*2).tocsr(), False, indices=np.flatnonzero(sabit), min_only=True); HN[dk] = h_+1.2*np.sin(np.clip(np.where(np.isfinite(kn_), kn_, 0)/22, 0, 1)*np.pi/2)
    dz = {}                                     # yaya üst geçitleri: düz tabliye, uçlarda merdiven
    for y in Y:
        if y['sinif'] == 'YayaYolu' and y['kopru'].any():
            ln = LineString(y['xy']); v = [float(ornek(zem3, *ln.interpolate(ln.project(ln.intersection(LineString(Y[k]['xy'])).centroid)).coords[0])) for k in tree.query(ln, 'crosses') if Y[k]['id'] != y['id'] and Y[k]['sinif'] != 'YayaYolu']
            dz[y['id']] = max(v or [float(np.nanmax(ornek(zem3, y['xy'][:, 0], y['xy'][:, 1])))-3])+6.0
    for _ in range(3):
        for a in dz:
            for b in dz:
                if a != b and set(Y[a]['dug'][Y[a]['kopru']]) & set(Y[b]['dug'][Y[b]['kopru']]): dz[a] = dz[b] = max(dz[a], dz[b])
    for a in dz: HN[Y[a]['dug'][Y[a]['kopru']]] = dz[a]
def kesisme():
    """(tabliye kotu, alttaki zemin, x, y, alttaki yol) — köprü altından geçen her yol için."""
    out = []
    for y in Y:
        u = y['kopru']
        if not u.any(): continue
        for i in np.flatnonzero(u[:-1] | u[1:]):
            L_ = LineString(y['xy'][i:i+2])
            for k in tree.query(L_, 'crosses'):
                o = Y[k]
                if o['id'] == y['id'] or o['sinif'] == 'YayaYolu': continue
                g = L_.intersection(LineString(o['xy'])).centroid; j_ = np.argmin(np.hypot(*(o['xy']-[g.x, g.y]).T))
                if o['kopru'][j_] or set(o['dug'][max(0, j_-3):j_+4]) & set(y['dug']): continue
                f_ = L_.project(g)/L_.length; h = HN[y['dug'][i]]*(1-f_)+HN[y['dug'][i+1]]*f_; 
                if y['sinif'] == 'YayaYolu' and not (y['kopru'][i] and y['kopru'][i+1]): continue   # merdiven ayağı, hemzemin
                out.append((float(h), float(ornek(zem3, g.x, g.y)), g.x, g.y, k, y['sinif']))
    return out
for tur in range(9):                            # açıklık yetmiyorsa alttaki yolu yarma ile indir (gerçek alt geçit gibi)
    tabliye(); C_ = kesisme(); kotu = [c for c in C_ if c[0]-c[1] < 5. and c[5] != 'YayaYolu']; print('köprü turu', tur, 'geçiş', len(C_), 'açıklığı <5 m', len(kotu), sorted(round(c[0]-c[1], 1) for c in C_)[:12])
    if not kotu: break
    for h, _, gx_, gy_, k, _s in kotu:
        o = Y[k]['xy']; ln = LineString(o); c0 = ln.project(shapely.Point(gx_, gy_)); t_ = np.arange(max(0, c0-90), min(ln.length, c0+90), 4.); q = np.array([ln.interpolate(v).coords[0] for v in t_]); d_ = abs(t_-c0); zz = ornek(zem3, q[:, 0], q[:, 1]); hd = np.minimum(zz, h-6.3+.09*np.maximum(d_-9, 0)); m_ = hd < zz-.05
        if m_.any(): zem3 = np.round(isle(zem3, q[m_, 0], q[m_, 1], hd[m_], 5.5, 1.), 2)
tabliye(); np.save(ISL+'zemin.npy', zem3.astype('f4'))
for y in Y:
    w, sn, xy = y['w']/2, y['sinif'], y['xy']; u = YUK[sn]; ust = y['kopru'] & bool(y.get('ust'))
    y['z'] = np.where(ust, z[y['dug']]+kal[y['dug']]-Z0, ornek(zem3, xy[:, 0], xy[:, 1]))
    if ust.any() and len(xy) > 1:
        for b in [k for k in np.split(np.arange(len(xy)), np.flatnonzero(np.diff(ust.astype(int)))+1) if ust[k[0]]]:
            b = np.arange(max(b[0]-1, 0), min(b[-1]+1, len(xy)-1)+1); q = xy[b]; s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = s_/s_[-1]; zz = HN[y['dug'][b]]; n_ = np.gradient(q, axis=0); n_ = np.c_[-n_[:, 1], n_[:, 0]]/(np.linalg.norm(n_, axis=1)[:, None]+1e-9); zz = np.maximum(zz, np.max([ornek(zem3, *(q+n_*e).T) for e in (-w, 0, w)], axis=0))
            y['z'][b] = zz
            kor.append(dict(yol=y['id'], ad=y['ad'], w=y['w']+1.6, pts=np.c_[q, zz].tolist(), sinif=sn)); V, Q = serit(q, zz, [-w, 0, w], [u]*3, 'Kopru', 0); ekle(sn, V, Q, 0)
            for i in (range(-1, 2, 2) if sn == 'Ray' else ()): V, Q = serit(q, zz, [i*.75-.09, i*.75+.09], [u+.14]*2, sn, 1); ekle('Ray', V, Q, 1)
        kn = [k for k in np.split(np.arange(len(xy)), np.flatnonzero(np.diff(ust.astype(int)))+1) if not ust[k[0]]]; parts = kn
    else: parts = [np.arange(len(xy))]
    for k in parts:
        if len(k) < 2: continue
        q = xy[k].copy()
        if sn != 'Ray' and len(k) > 1:             # uçları kavşakta kapanacak kadar uzat
            for a, b in ((0, 1), (-1, -2)):
                v = q[a]-q[b]; q[a] = q[a]+v/(np.linalg.norm(v)+1e-9)*min(w*.55, 2.6)
        c0 = xy[k].mean(0); sehir = dens[int((c0[1]+YM)/ADIM), int((c0[0]+XM)/ADIM)] > .05
        V, Q = serit(q, None, [-w, 0, w], [u]*3, sn, 0); ekle(sn, V, Q, 0)
        if sn in ('Sokak', 'Cadde', 'AnaYol') and sehir and y['tur'] not in ('service', 'unknown'):
            c = ceper(y['w'])
            for i in (-1, 1): V, Q = serit(q, None, sorted([i*(w-.2), i*(w+c)]), [u-.14, u-.14], 'Kaldirim', 0); ekle('Kaldirim', V, Q, 0)
        if sn == 'Ray':
            for i in (-1, 1): V, Q = serit(q, None, [i*.75-.09, i*.75+.09], [u+.14]*2, sn, 1); ekle('Ray', V, Q, 1)
        if sn in ('AnaYol', 'Cadde') and y['tur'] != 'tertiary' and len(k) > 2:
            ln = LineString(xy[k]); Ls = np.arange(6, ln.length-6, 9.)
            for t in Ls:
                a, b = np.array(ln.interpolate(t).coords[0]), np.array(ln.interpolate(t+3.2).coords[0])
                if kavp.query(a)[0] < 13 or np.linalg.norm(b-a) < 2: continue
                V, Q = serit(np.array([a, b]), None, [-.11, .11], [u+.07]*2, 'Cizgi', 0); ekle('Cizgi', V, Q, 0)
out = {}
for (t, i, j), g in G2.items(): out[f'{t}|{i}|{j}|v'] = np.vstack(g[0]).astype('f4'); out[f'{t}|{i}|{j}|q'] = np.vstack(g[1]).astype('i4')
np.savez_compressed(ISL+'yollar.npz', **out); pickle.dump(Y, open(ISL+'yollar.pkl', 'wb')); json.dump(kor, open(ISL+'kopruler.json', 'w'))
print({t: sum(len(v) for k, v in out.items() if k.startswith(t+'|') and k.endswith('q')) for t in {k.split('|')[0] for k in out}})
print('köprü', len(kor), 'altından geçiş açıklığı (m)', sorted(round(c[0]-c[1], 1) for c in kesisme()))
