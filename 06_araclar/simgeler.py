# Simge yapılar: gerçek plan poligonundan kaldırılır (5_kutuphane.py içinden çalışır)
def alan2(p): return sum(p[i][0]*p[(i+1) % len(p)][1]-p[(i+1) % len(p)][0]*p[i][1] for i in range(len(p)))/2
def poli(m, dis, ic, z0, z1, c, cati, kat=0, kh=4., cam='camacik', parapet=1., aks=None, serit=(1., 2.7)):
    dis = dis if alan2(dis) > 0 else dis[::-1]; halk = [dis]+[(h if alan2(h) < 0 else h[::-1]) for h in ic]
    for h in halk:
        for i in range(len(h)):
            a, b = h[i], h[(i+1) % len(h)]; L = math.dist(a, b)
            if L < .05: continue
            dx, dy = (b[0]-a[0])/L, (b[1]-a[1])/L; n = (dy, -dx); m.yuz([(*a, z0), (*b, z0), (*b, z1+parapet), (*a, z1+parapet)], c, (*n, 0), (0, 0, 1, 1)); cf = (a, (dx, dy), n, L)
            if L > 3.5:
                for k in range(kat):
                    z = max(z0, 0)+.4+k*kh
                    if aks and m.lod < 2: q = max(1, int((L-1)/aks)); [m.pencere(cf, .5+(L-1)*(j+.5)/q, z+1, 1.7, 1.7, cam) for j in range(q)]
                    else: m.pano(cf, .6, z+serit[0], L-.6, z+serit[1], cam, .08)
    duz = [V((*p, 0)) for h in halk for p in h]
    for tr in tessellate_polygon([[V((*p, 0)) for p in h] for h in halk]): m.yuz([(duz[i].x, duz[i].y, z1) for i in tr], cati, (0, 0, 1))
def eksen(p):
    """En uzun kenar yönü ve o eksendeki sınırlar."""
    i = max(range(len(p)), key=lambda i: math.dist(p[i], p[(i+1) % len(p)])); a, b = p[i], p[(i+1) % len(p)]; t = math.atan2(b[1]-a[1], b[0]-a[0]); c, s = math.cos(t), math.sin(t); u = [q[0]*c+q[1]*s for q in p]; v = [-q[0]*s+q[1]*c for q in p]; return t, min(u), max(u), min(v), max(v)
def yerlestir(m, t, u, v, z=0): m.mat = Matrix.Rotation(t, 4, 'Z')@Matrix.Translation((u, v, z))
def ic_mi(p, x, y):
    r = False
    for i in range(len(p)):
        a, b = p[i], p[i-1]
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: r = not r
    return r
def cati_kit(m, p, z, n, w=3, sd=0, c='metal'):
    R = random.Random(sd); t, u0, u1, v0, v1 = eksen(p); k = 0
    for _ in range(300):
        u, v = R.uniform(u0+4, u1-4), R.uniform(v0+4, v1-4); C, S = math.cos(t), math.sin(t)
        if all(ic_mi(p, *( (u+a)*C-(v+b)*S, (u+a)*S+(v+b)*C)) for a in (-4, 4) for b in (-4, 4)): yerlestir(m, t, u, v, z); m.klima(0, 0, 0, w*R.uniform(.7, 1.4), w*R.uniform(.6, 1), R.uniform(1.2, 2.2), c); k += 1
        if k >= n: break
    m.mat = Matrix()
def simge(m, ad, P):
    p, ic = P[0], P[1:]; t, u0, u1, v0, v1 = eksen(p); um, vm = (u0+u1)/2, (v0+v1)/2; W, D = u1-u0, v1-v0
    if ad.startswith('AVM'):
        park = ad == 'AVM_Park23'; kh = 5.; kat = 3 if park else 4; H = .4+kh*kat; c, vur = ('beyaz', 'tabkirmizi') if park else ('bej', 'koyugri'); poli(m, p, ic, -12, H, c, 'teras2', kat, kh, 'mavigri' if park else 'gri', 1.4, serit=(3.2, 4.4) if park else (1.2, 3.8))
        for s, vk in ((-1, v0), (1, v1)):           # iki uzun cepheye cam giriş kütlesi + tabelalar
            yerlestir(m, t+(math.pi if s > 0 else 0), -um if s > 0 else um, -vk if s > 0 else vk); g = W*.13; m.kutu(-g, -2.6, -2, g, 1, H+3, 'camacik', ust=vur); m.kutu(-g-1, -3.4, H+1.5, g+1, 1, H+3.6, vur, alt=True); m.kutu(-g-1.5, -6, 4.2, g+1.5, -2.6, 4.7, vur, alt=True)
            if m.lod < 2: [m.kutu(-g+2*g*i/6-.12, -2.75, 0, -g+2*g*i/6+.12, -2.6, H+1.5, 'cerceve') for i in range(7)]; [m.kutu(x, -.5, H-3.4, x+W*.1, -.1, H-.8, cc) for x, cc in ((-W*.42, 'tabsari'), (-W*.29, 'tabmavi'), (W*.17, 'tabkirmizi'), (W*.31, 'tabyesil'))]; m.kutu(-g*.6, -3.7, H+1.8, g*.6, -3.4, H+3.3, 'cerceve')
        yerlestir(m, t, um, vm); m.kutu(-W*.2, -D*.12, H, W*.2, D*.12, H+2.2, 'metal', ust=0); m.besik(-W*.2, -D*.12, W*.2, D*.12, H+2.2, 2.4, 'camacik', 'metal', .3); m.mat = Matrix(); cati_kit(m, p, H, 14, 4, 3)
    elif ad.startswith('Belediye'):
        poli(m, p, ic, -12, 9, 'kesme', 'teras2', 2, 4, 'cam', aks=3.6); yerlestir(m, t, um, vm); w, d = W*.27, D*.27; m.kutu(-w, -d, 9, w, d, 30, 'beyaz', ust=0); F = m.cepheler(-w, -d, w, d); [m.cephe(F[k], 9.4, 6, 3.4, 3.2, 1.9, 1.8, 'camacik') for k in 'yYxX']; m.teras(-w, -d, w, d, 30, 'beyaz', 'teras2', 1.2); m.klima(0, 0, 30, 7, 6, 3, 'gri'); m.mat = Matrix(); cati_kit(m, p, 9, 5, 3, 1)
    elif ad.startswith('Valilik'):
        poli(m, p, ic, -12, 17, 'kesme', 'teras', 5, 3.4, 'cam', .6, 3.4); yerlestir(m, t, um, vm); m.kirma(-W*.36, -D*.3, W*.36, D*.3, 17, 3.4, 'kiremit2', .4); m.mat = Matrix(); yerlestir(m, t, um, v0); m.kutu(-5, -3.2, 3.8, 5, .5, 4.4, 'tas', alt=True); [m.silindir(i*2.8, -2.8, -1, 3.8, .35, .35, 'beyaz', 8, False) for i in (-1.5, -.5, .5, 1.5)]; bayrak(m, 9, -4, 12)
    elif ad.startswith('Stadyum'):
        q = [x for x in ic if len(x) > 3] or [[(x*.55, y*.62) for x, y in p]]; _, a0, a1, b0, b1 = (lambda P: eksen(P))(q[0]); C = (um, vm); yerlestir(m, t, um, vm); X, Y = W/2-1, D/2-1; x, y = (a1-a0)/2, (b1-b0)/2
        if (W > D) != (a1-a0 > b1-b0) and abs(W-D) > 8: x, y = y, x
        if (x > y) != (X > Y): x, y = y, x
        n = 2; HZ = ((x, y, 1.2), (x+(X-x)*.46, y+(Y-y)*.46, 7.), (x+(X-x)*.52, y+(Y-y)*.52, 9.5), (X-1, Y-1, 19.)); say_ = 18 if m.lod == 0 else 8 if m.lod == 1 else 1
        def halka(x0, y0, z0, x1, y1, z1, renk, ters=1):
            for (a, b), (c_, d_), nn in (((-1, -1), (1, -1), (0, 1)), ((1, -1), (1, 1), (-1, 0)), ((1, 1), (-1, 1), (0, -1)), ((-1, 1), (-1, -1), (1, 0))):
                for i in range(say_):
                    f0, f1 = i/say_, (i+1)/say_; L = lambda xx, yy, f: (xx*(a+(c_-a)*f), yy*(b+(d_-b)*f)); m.yuz([(*L(x0, y0, f0), z0), (*L(x0, y0, f1), z0), (*L(x1, y1, f1), z1), (*L(x1, y1, f0), z1)], renk(i), (nn[0]*ters, nn[1]*ters, 1.), (.4, .4, .9, .9))
        halka(*HZ[0], *HZ[1], lambda i: 'beyaz' if i % 6 == 0 else 'bordo'); halka(*HZ[1], *HZ[2], lambda i: 'beton'); halka(*HZ[2], *HZ[3], lambda i: 'beyaz' if i % 6 == 3 else 'bordo')
        m.kutu(-X, -Y, -12, X, Y, 19.6, 'beyaz', ust=0); F = m.cepheler(-X, -Y, X, Y)
        for k in 'yYxX':
            L = F[k][3]; N = int(L/9) if m.lod < 2 else 1; [m.pano(F[k], L*i/N+.8, 1, L*(i+1)/N-.8, 5, 'camkoyu', .1) for i in range(N)]; [m.pano(F[k], L*i/N+.8, 7, L*(i+1)/N-.8, 17.5, 'bordo' if i % 2 else 'mavigri', .1) for i in range(N)]
        o = 13; zc = 24   # tribün çatısı: halka saçak
        for z, nn, cc in ((zc, 1, 'metal'), (zc-.6, -1, 'gri')):
            for (a, b, c_, d_) in ((-X-1, -Y-1, X+1, -Y+o), (-X-1, Y-o, X+1, Y+1), (-X-1, -Y+o, -X+o, Y-o), (X-o, -Y+o, X+1, Y-o)): m.yuz([(a, b, z), (c_, b, z), (c_, d_, z), (a, d_, z)], cc, (0, 0, nn))
        m.kutu(-X-1, -Y-1, zc-.6, X+1, Y+1, zc, 'bordo', ust=0)
        for (a, b, n2) in ((X-o, Y-o, 0),): [m.yuz(qq, 'beyaz', nv) for qq, nv in (([(-a, -b, zc-.6), (a, -b, zc-.6), (a, -b, zc), (-a, -b, zc)], (0, 1, 0)), ([(-a, b, zc-.6), (a, b, zc-.6), (a, b, zc), (-a, b, zc)], (0, -1, 0)), ([(-a, -b, zc-.6), (-a, b, zc-.6), (-a, b, zc), (-a, -b, zc)], (1, 0, 0)), ([(a, -b, zc-.6), (a, b, zc-.6), (a, b, zc), (a, -b, zc)], (-1, 0, 0)))]
        if m.lod < 2: [m.kutu(i*(X-.8)*fx-.3, j*(Y-.8)*fy-.3, 19, i*(X-.8)*fx+.3, j*(Y-.8)*fy+.3, zc, 'metal') for i, j, fx, fy in [(a, b, 1, 1) for a in (-1, 1) for b in (-1, 1)]+[(a, b, .5, 1) for a in (-1, 0, 1) for b in (-1, 1)]+[(a, b, 1, .5) for a in (-1, 1) for b in (-1, 0, 1)]]
        w, d = 2*max(x, y)-1, 2*min(x, y)-1; mm = m.mat; m.mat = mm@Matrix.Translation((0, 0, .6))@(Matrix.Rotation(math.pi/2, 4, 'Z') if y > x else Matrix()); saha(m, w, d, 'F'); m.mat = Matrix()
    elif ad.startswith('Gar'):
        poli(m, p, ic, -12, 8, 'kesme', 'teras', 2, 3.7, 'cam', .4, 3.4); yerlestir(m, t, um, vm); m.kirma(-W/2, -D/2, W/2, D/2, 8.4, 3, 'kiremit', .8); m.kutu(-7, -D/2-1.2, -2, 7, D/2+1.2, 11.5, 'beyaz', ust=0); m.kirma(-7, -D/2-1.2, 7, D/2+1.2, 11.5, 3, 'kiremit', .7); F = m.cepheler(-7, -D/2-1.2, 7, D/2+1.2); [(m.pano(F[k], 3, .3, 11, 4.2, 'camkoyu', .08), m.pano(F[k], 6, 8.4, 8, 10.4, 'cerceve', .1)) for k in 'yY']
        for s in (-1, 1): m.kutu(-W*.46, s*(D/2+3.4)-1.8, 4.2, W*.46, s*(D/2+3.4)+1.8, 4.5, 'metal', alt=True) if s < 0 else None
    elif ad.startswith('Otogar'):
        poli(m, p, ic, -12, 9, 'beyaz', 'teras2', 2, 4.2, 'camacik', 1); yerlestir(m, t, um, vm); m.kutu(-W*.1, -D*.52, -2, W*.1, D*.52, 13, 'gri', ust='tabmavi'); m.kutu(-W*.47, -D/2-9, 5.4, W*.47, -D/2, 5.9, 'metal', alt=True); [m.kutu(-W*.45+W*.9*i/9-.25, -D/2-8.6, -2, -W*.45+W*.9*i/9+.25, -D/2-8.1, 5.4, 'metalkoyu') for i in range(10)]
        if m.lod < 2: [(m.__setattr__('mat', Matrix.Rotation(t, 4, 'Z')@Matrix.Translation((um-W*.4+W*.8*i/8, vm-D/2-9, 0))@Matrix.Rotation(math.pi/2, 4, 'Z')), buyukarac(m, 12, 2.5, 3.2, ('arabeyaz', 'aramavi', 'arakirmizi')[i % 3])) for i in (0, 1, 3, 4, 6, 8)]
        m.mat = Matrix(); cati_kit(m, p, 9, 5, 3, 2)
    else:                                                       # hastaneler
        kat = SIMGE[ad][3]; H = .4+3.9*2; poli(m, p, ic, -12, H, 'beyaz', 'teras2', 2, 3.9, 'camacik', 1.1); C, S = math.cos(t), math.sin(t); n = max(2, round(W/42)); uz = 3.8*(kat-2)
        for i in range(n):
            u = u0+W*(i+.5)/n; w, d = min(W/n*.34, 11), D*.32
            for ds in (.32, .24, .16):
                d = D*ds
                if all(ic_mi(p, (u+a)*C-(vm+b)*S, (u+a)*S+(vm+b)*C) for a in (-w, w) for b in (-d, d)): break
            yerlestir(m, t, u, vm); m.kutu(-w, -d, H, w, d, H+uz, 'beyaz' if i % 2 == 0 else 'mavigri', ust=0); F = m.cepheler(-w, -d, w, d); [m.pano(F[k], .7, H+q*3.8+1.1, F[k][3]-.7, H+q*3.8+2.9, 'cam', .08) for k in 'yYxX' for q in range(kat-2)]; m.teras(-w, -d, w, d, H+uz, 'beyaz', 'teras2', 1.1); m.klima(0, 0, H+uz, 5, 5, 2.4, 'gri')
            if i == 0: [m.pano(F['y'], w-a, H+uz-2.4-b, w+a, H+uz-2.4+b, 'tabkirmizi', .16+.02*(a > 1)) for a, b in ((.5, 1.8), (1.8, .5))]
            if i == n-1 and ad == 'SehirHastanesi_AnaBlok': m.silindir(0, 0, H+uz+2.4, H+uz+2.8, 8, 8, 'beton', 20, alt=True)
        m.mat = Matrix(); cati_kit(m, p, H, 8, 3, 4)
def kale(m, W, zf):
    """Harput Kalesi: gerçek sur çizgileri; tepe kotu yerel zemine göre, burçlu."""
    cx, cy, z0 = zf['o']; YK = 11
    for k, w in enumerate(W):
        P = w['xy']; Z = w['z']; n = len(P); kal = 1.5
        zt = [max(Z[max(0, i-3):i+4])+YK*.62 for i in range(n)]
        for i in range(n-1):
            a, b = V(P[i]), V(P[i+1]); L = (b-a).length
            if L < .3: continue
            d = (b-a)/L; q = V((-d.y, d.x))*kal; a2, b2 = a-d*.6, b+d*.6; za, zb = zt[i]-z0, zt[i+1]-z0; ba, bb = min(Z[i], Z[i+1])-z0-7, min(Z[i], Z[i+1])-z0-7; o = V((cx, cy)); A, B = a2-o, b2-o
            for s in (1, -1): m.yuz([(*(A+q*s), ba), (*(B+q*s), bb), (*(B+q*s), zb), (*(A+q*s), za)], 'tas' if (i//3) % 2 else 'taskoyu', (q.x*s, q.y*s, 0), (0, 0, 1, 1))
            m.yuz([(*(A+q), za), (*(B+q), zb), (*(B-q), zb), (*(A-q), za)], 'kesme', (0, 0, 1))
            if m.lod == 0:
                N = max(1, int(L/2.4))
                for j in range(N): c = A+(B-A)*((j+.5)/N); zz = za+(zb-za)*((j+.5)/N); mm = m.mat; m.mat = Matrix.Translation((c.x, c.y, zz))@Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'); m.kutu(-.6, kal-.6, -.1, .6, kal, 1.1, 'tas'); m.mat = mm
        u = 0; son = -99
        for i in range(n):
            if i: u += math.dist(P[i], P[i-1])
            if u-son > 48: son = u; mm = m.mat; m.mat = Matrix.Translation((P[i][0]-cx, P[i][1]-cy, 0)); zz = zt[i]-z0; m.silindir(0, 0, Z[i]-z0-8, zz+3, 5.2, 4.5, 'taskoyu', 10, sm=False); [m.kutu(4.4*math.cos(g)-.5, 4.4*math.sin(g)-.5, zz+2.9, 4.4*math.cos(g)+.5, 4.4*math.sin(g)+.5, zz+4, 'tas') for g in [j*math.pi/4 for j in range(8)]] if m.lod == 0 else None; m.mat = mm
def simge_uret(mat):
    S = json.load(open(ISL+'simgeler.json'))['simge']; out = []
    for ad, (kt, _, _, kat) in SIMGE.items():
        P = [[(x-S[ad]['cx'], y-S[ad]['cy']) for x, y in h] for h in S[ad]['poly']]; me = []
        for l in (0, 1, 2): m = Yapi(l); simge(m, ad, P); me.append(m.bitir(f'{ad}_LOD{l}', mat))
        X = [q[0] for q in P[0]]; Y = [q[1] for q in P[0]]; out.append((ad, dict(kategori=kt, w=max(X)-min(X), d=max(Y)-min(Y), kat=kat), me))
    K = json.load(open(ISL+'kale3d.json')); me = []
    for l in (0, 1, 2): m = Yapi(l); kale(m, K['sur'], K); me.append(m.bitir(f'HarputKalesi_LOD{l}', mat))
    out.append(('HarputKalesi', dict(kategori=TAR, w=260, d=240, kat=1), me)); return out
