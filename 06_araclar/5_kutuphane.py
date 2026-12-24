"""blender -b --python 5_kutuphane.py  ->  02_blender/Yapi_Kutuphanesi.blend (kategorili, 3 LOD'lu yapı kütüphanesi)"""
import sys, os, math, random, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, uuid
from mathutils import Matrix, Vector as V
from mathutils.geometry import tessellate_polygon
from mk import *; from tipler import *
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ISL = KOK+'/01_veri/islenmis/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0; MAT = malzeme(KOK+'/02_blender/dokular'); KH = 3.0
DUV = dict(A=('krem', 'kiremit', 'kahve'), B=('somon', 'kiremit2', 'beyaz'), C=('beyaz', 'teras2', 'mavigri'), D=('sari', 'teras', 'kahve'))
def ev(m, w, d, kat, v):
    c, cat, vur = DUV[v]; x, y = w/2-.4, d/2-.4; H = .35+KH*kat; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, H, c, ust=0); F = m.cepheler(-x, -y, x, y)
    kap = 1; us = m.cephe(F['y'], .35, 1, KH, 2.6, 1.2, 1.25, atla=(kap,)); [m.cephe(F[k], .35, kat, KH, 3.2, 1.1, 1.25) for k in 'YxX']
    if kat > 1: m.cephe(F['y'], .35+KH, kat-1, KH, 2.6, 1.2, 1.25, atla=(1, 2) if m.lod < 2 else ()); m.balkon(F['y'], w*.45, .35+KH, 4.2, 1.2, 'beyaz', vur if v != 'C' else 'mavigri')
    if m.lod < 2 and us: m.pano(F['y'], us[kap]-.55, .35, us[kap]+.55, 2.5, 'kapi', .08); m.cikma(F['y'], us[kap]-1.1, 0, us[kap]+1.1, .3, 1.3, 'beton', alt=False)
    if m.lod == 0 and us and kat == 1: m.cikma(F['y'], us[kap]-1.3, 2.65, us[kap]+1.3, 2.8, 1.5, cat if v in 'AB' else 'beton')
    if v in 'AB': m.kirma(-x, -y, x, y, H, 2.1, cat); m.baca(x*.5, y*.4, H+1.0, 1.4); m.gunisi(-x*.35, -y*.55, H+.85)
    elif v == 'C': m.besik(-x, -y, x, y, H, 1.7, 'sackirmizi' if kat == 1 else 'kiremit2', c); m.baca(x*.5, y*.3, H+1., 1.2)
    else: m.teras(-x, -y, x, y, H, c); m.gunisi(-x*.4, 0, H+.05); m.klima(x*.5, y*.4, H+.05, 2.2, 2.2, 2.1, c)
def kulube(m, w, d, v):
    x, y = w/2, d/2; m.kutu(-x, -y, -12, x, y, 2.5, 'bej' if v == 'A' else 'tugla', ust=0); F = m.cepheler(-x, -y, x, y)
    if m.lod < 2: m.pano(F['y'], w*.3, 0, w*.3+1.2, 2, 'kapi')
    if v == 'A': m.besik(-x, -y, x, y, 2.5, .9, 'sacmavi', 'bej', .25)
    else: m.yuz([(-x-.2, -y-.2, 2.5), (x+.2, -y-.2, 2.5), (x+.2, y+.2, 3), (-x-.2, y+.2, 3)], 'metal', (0, 0, 1)); m.kutu(-x, -y, 2.5, x, y, 2.55, 'tugla', ust=0)
def villa(m, w, d, v):
    c, cat, vur = DUV['A' if v == 'A' else 'C']; cat = 'kiremit2' if v == 'B' else cat; x, y = w/2-.6, d/2-.6; H = .35+KH*2; xa = x*.25
    m.temel(-x, -y, x, y); m.kutu(-x, -y+2.2, .35, x, y, H, c, ust=0); m.kutu(xa, -y, .35, x, -y+2.2, H, 'beyaz', ust=0, yan='xXy'); F = m.cepheler(-x, -y+2.2, x, y); G = m.cepheler(xa, -y, x, -y+2.2)
    if m.lod < 2: m.pencere(F['y'], 1.8, 1.1, 2.2, 1.5); m.pano(F['y'], 4.3, .35, 5.5, 2.6, 'kapi'); [m.pencere(G['y'], (x-xa)/2, .35+KH*k+.8, 2.2, 1.6) for k in (0, 1)]
    m.balkon(F['y'], 3.1, .35+KH, 5., 1.8, 'beyaz', vur); [m.cephe(F[k], .35, 2, KH, 3.4, 1.3, 1.4) for k in 'YxX']
    m.kirma(-x, -y+2.2, x, y, H, 2.4, cat); m.besik2 = None
    if m.lod < 2: mm = m.mat; m.mat = mm@Matrix.Translation(((xa+x)/2, 0, 0))@Matrix.Rotation(math.pi/2, 4, 'Z'); m.besik(-y, -(x-xa)/2, .5, (x-xa)/2, H, 1.7, cat, 'beyaz', .45); m.mat = mm
    m.baca(-x*.5, y*.5, H+1.2, 1.5); m.gunisi(-x*.3, -y*.05+1, H+1.1)
def apartman(m, w, d, kat, v, dukkan=False, kh=KH):
    c, cat, vur = DUV[v]
    if dukkan: c = dict(A='bej', B='sari', C='gri')[v]; vur = dict(A='kahve', B='tugla', C='koyugri')[v]
    x, y = w/2-.3, d/2-1.3; z0 = .35; zk = 3.9 if dukkan else 0; H = z0+zk+kh*(kat-(1 if dukkan else 0)); n = kat-(1 if dukkan else 0); zb = z0+zk; m.temel(-x, -y, x, y); F = m.cepheler(-x, -y, x, y); L = w-.6
    m.kutu(-x, -y, z0+(zk if dukkan else 0), x, y, H, c, ust=0)
    nb = max(2, round(L/6.6)); ax = L/(nb*2)                    # her modül: 1 balkon + 1 pencere
    if m.lod < 2:                                              # düşey renk bantları (cepheyi böler)
        for i in range(nb): u = ax*(2*i+(.5 if i < nb/2 else 1.5)); [m.pano(F[k], u-ax*.46, zb, u+ax*.46, H, vur, .03, (0, 0, 1, 1)) for k in 'yY']
    for k in 'yY':
        if m.lod == 2: m.cephe(F[k], zb, n, kh); continue
        for i in range(nb):
            ub, up = ax*(2*i+(.5 if i < nb/2 else 1.5)), ax*(2*i+(1.5 if i < nb/2 else .5))
            if k == 'Y': ub, up = L-ub, L-up
            for q in range(n):
                z = zb+q*kh; m.pencere(F[k], up, z+.95, min(1.7, ax*.55), 1.45)
                if q == 0 and not dukkan: m.pencere(F[k], ub, z+.95, min(1.7, ax*.55), 1.45)
                elif k == 'y' or i % 2 == 0: m.balkon(F[k], ub, z+.05, min(ax*.88, 3.4), 1.2, 'beyaz', 'cerceve' if v != 'C' else 'mavigri')
                else: m.pencere(F[k], ub, z+.95, min(1.7, ax*.55), 1.45)
    for k in 'xX': m.cephe(F[k], zb, n, kh, 3.6, 1.2, 1.35)
    if dukkan:
        g = 'beyaz' if v == 'C' else 'kesme'; m.kutu(-x, -y+.6, z0, x, y, z0+zk, g, ust=0); G = m.cepheler(-x, -y+.6, x, y); m.yuz([(-x, -y, zb), (x, -y, zb), (x, -y+.6, zb), (-x, -y+.6, zb)], g, (0, 0, -1)); ns = max(2, round(L/5)); a = L/ns; tb = ['tabkirmizi', 'tabmavi', 'tabsari', 'tabyesil', 'koyugri', 'bordo']; o = ('ABC'.index(v)*2+kat+int(w)) % 6
        for i in range(ns):
            if m.lod < 2: m.pano(G['y'], a*i+.3, z0+.1, a*(i+1)-.3, z0+2.7, 'camkoyu', .06)
            m.pano(F['y'], a*i+.15, z0+2.95, a*(i+1)-.15, z0+3.75, tb[(o+i*(1 if i % 2 else 2)) % 6], .12)
            if m.lod == 0 and (i+o) % 3 == 0: (ox, oy), _, _, _ = F['y']; q = [(ox+a*i+.25, oy, z0+2.95), (ox+a*(i+1)-.25, oy, z0+2.95), (ox+a*(i+1)-.25, oy-1.4, z0+2.5), (ox+a*i+.25, oy-1.4, z0+2.5)]; m.yuz(q, 'tente', (0, -1, 2)); m.yuz(q, 'tente', (0, 1, -2))
        m.pano(G['Y'], L*.4, z0, L*.4+1.6, z0+2.4, 'kapi', .06) if m.lod < 2 else None
    elif m.lod < 2: u = L/2; m.pano(F['y'], u-.9, z0, u+.9, z0+2.4, 'camkoyu', .08); m.cikma(F['y'], u-1.5, z0+2.55, u+1.5, z0+2.75, 1.5, 'beton'); m.cikma(F['y'], u-1.4, 0, u+1.4, z0, 1.3, 'beton', alt=False)
    r = random.Random(ord(v)+kat*7+int(w))
    if v in 'AB': 
        m.kirma(-x, -y, x, y, H, min(3., d*.2), cat, .75)
        for i in range(max(1, int(w/8))): xx = (i+.5)/max(1, int(w/8))*(2*x*.7)-x*.7; m.baca(xx+1.2, y*.45, H+1., 1.7); m.gunisi(xx-1, -y*.55, H+1.05)
    else:
        m.teras(-x, -y, x, y, H, c, cat); m.klima(0, y*.35, H+.05, 3.4, 3.2, 2.5, c)
        for i in range(max(2, int(w/5))): m.gunisi(-x+1.8+i*((2*x-3.6)/max(1, int(w/5)-1)), -y+2, H+.05)
        for i in range(2): m.klima(x*.6*(1 if i else -1), y*.6, H+.05, 1.4, .8, .9)
def blok(m, w, d, kat, v, toki=False):
    c, vur = (('beyaz', 'mavigri') if v == 'A' else ('krem', 'tugla')) if not toki else (('krem', 'somon') if v == 'A' else ('beyaz', 'sari')); x, y = w/2-.3, d/2-1.3; H = .5+KH*kat; g = w*.16; e = 1.6; m.temel(-x, -y, x, y)
    # H planlı kütle: iki kanat + geri çekilmiş çekirdek
    m.kutu(-x, -y, .35, -g, y, H, c, ust=0); m.kutu(g, -y, .35, x, y, H, c, ust=0); m.kutu(-g, -y+e+1, .35, g, y-e-1, H+.6, vur, ust=0, yan='yY'); L = x-g
    for X0, X1, dis in ((-x, -g, 'x'), (g, x, 'X')):
        F = m.cepheler(X0, -y, X1, y)
        for k in 'yY':
            if m.lod == 2: m.cephe(F[k], .5, kat, KH); continue
            bal = L*.27 if (dis == 'x') == (k == 'y') else L*.73; pen = L-bal; m.pano(F[k], pen-L*.22, .5, pen+L*.22, H, vur, .03, (0, 0, 1, 1))
            for q in range(kat): z = .5+q*KH; m.pencere(F[k], pen, z+.9, 1.9, 1.5); (m.balkon(F[k], bal, z+.05, L*.46, 1.2, 'beyaz', 'cerceve') if q else m.pencere(F[k], bal, z+.9, 1.9, 1.5))
        m.cephe(F[dis], .5, kat, KH, 3.8, 1.3, 1.4)
    C = m.cepheler(-g, -y+e+1, g, y-e-1)
    if m.lod < 2:
        for k in 'yY': [m.pano(C[k], .5, .5+q*KH+.6, 2*g-.5, .5+q*KH+2.4, 'camacik', .06) for q in range(1, kat)]
        m.pano(C['y'], g-1.2, .4, g+1.2, 2.9, 'camkoyu', .08); m.cikma(C['y'], g-2, 3, g+2, 3.25, 2.4, 'beton')
    if toki:
        for X0, X1 in ((-x, -g), (g, x)): m.kirma(X0, -y, X1, y, H, 2.4, 'kiremit' if v == 'A' else 'kiremit2', .6)
        m.yuz([(-g, -y+e+1, H+.6), (g, -y+e+1, H+.6), (g, y-e-1, H+.6), (-g, y-e-1, H+.6)], 'teras', (0, 0, 1))
    else:
        for X0, X1 in ((-x, -g), (g, x)): m.teras(X0, -y, X1, y, H, c, 'teras2'); [m.gunisi(X0+1.7+i*2.6, -y+2.2, H+.05) for i in range(int((X1-X0)/2.7))]; m.klima((X0+X1)/2, y*.5, H+.05, 2, 1.4, 1.1)
        m.kutu(-g, -y+e+1, H, g, y-e-1, H+3, vur, ust='teras2')
def ishani(m, w, d, kat, v):
    c, cm = ('gri', 'camacik') if v == 'A' else ('antrasit', 'cam'); x, y = w/2-.3, d/2-.4; H = .35+3.6*kat+.4; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, H, c, ust=0); F = m.cepheler(-x, -y, x, y)
    for k in 'yYxX':
        for q in range(kat): m.pano(F[k], .8, .35+q*3.6+(.2 if q == 0 else .9), F[k][3]-.8, .35+q*3.6+3.1, cm if q else 'camkoyu', .06)
        if m.lod == 0: n = int(F[k][3]/3); [m.pano(F[k], F[k][3]*i/n-.12, .35, F[k][3]*i/n+.12, H, c, .11, (0, 0, 1, 1)) for i in range(1, n)]
    m.pano(F['y'], 1, 3.5, w*.55, 4.6, 'tabmavi' if v == 'A' else 'tabkirmizi', .2); m.teras(-x, -y, x, y, H, c, 'teras2', 1.1); m.klima(-x*.4, 0, H+.05, 4, 3, 2.4, c); [m.klima(x*.3+i*2.2, y*.3, H+.05) for i in range(3)]
def dukkansira(m, w, d, v, sanayi=False):
    c = ('bej' if v == 'A' else 'gri') if not sanayi else 'beton'; x, y = w/2-.2, d/2-.2; h = 5.2 if sanayi else 4.2; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, h, c, ust=0); F = m.cepheler(-x, -y, x, y); n = 5; a = 2*x/n; tb = ['tabkirmizi', 'tabsari', 'tabmavi', 'tabyesil', 'tabkirmizi']
    for i in range(n):
        if sanayi: m.pano(F['y'], a*i+.6, .35, a*(i+1)-.6, 4.1, ['sacmavi', 'metal', 'sackirmizi', 'metal', 'sacmavi'][i], .06); m.pano(F['y'], a*i+.5, 4.3, a*(i+1)-.5, 5, 'cerceve', .08) if m.lod < 2 else None
        else: m.pano(F['y'], a*i+.3, .45, a*(i+1)-.3, 2.8, 'camkoyu', .06); m.pano(F['y'], a*i+.15, 3, a*(i+1)-.15, 3.9, tb[(i+(v == 'B')*2) % 5], .1)
    if sanayi: m.besik(-x, -y, x, y, h, 1.8, 'metal', c, .3)
    else: m.teras(-x, -y, x, y, h, c, 'teras', .6); [m.klima(-x+a*(i+.5), y*.3, h+.05) for i in range(n)]
def kutle(m, w, d, kat, c, kh=3.4, pen='cam', aks=3.4, cati=None, serit=False, pay=.25):
    """Kamu yapıları için ortak temiz kütle."""
    x, y = w/2-pay, d/2-pay; H = .5+kh*kat; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, H, c, ust=0); F = m.cepheler(-x, -y, x, y)
    for k in 'yYxX':
        if serit or m.lod == 2: [m.pano(F[k], F[k][3]*.05, .5+q*kh+1, F[k][3]*.95, .5+q*kh+2.6, pen, .07) for q in range(kat)]
        else: m.cephe(F[k], .5, kat, kh, aks, 1.9, 1.7, pen)
    if cati: m.kirma(-x, -y, x, y, H, min(d*.2, 3.4), cati, .8)
    else: m.teras(-x, -y, x, y, H, c, 'teras2', 1.)
    return x, y, H, F
def giris(m, F, w, h, d=3, c='beton', cam='camkoyu'):
    if m.lod == 2: return
    u = F['y'][3]/2; m.pano(F['y'], u-w/2, .4, u+w/2, h-.3, cam, .12); m.cikma(F['y'], u-w/2-.8, h, u+w/2+.8, h+.45, d, c); [m.cikma(F['y'], u+s*(w/2+.3)-.25, 0, u+s*(w/2+.3)+.25, h, d-.3, c, d0=d-.8) for s in (-1, 1)]; m.cikma(F['y'], u-w/2-1, 0, u+w/2+1, .3, d+1, 'beton', alt=False)
def bayrak(m, x, y, h=9):
    if m.lod == 0: m.kutu(x-.06, y-.06, 0, x+.06, y+.06, h, 'metal'); [m.yuz([(x+.06, y, h-1.7), (x+2.5, y, h-1.7), (x+2.5, y, h-.1), (x+.06, y, h-.1)], 'tabkirmizi', (0, n, 0)) for n in (-1, 1)]
def okul(m, w, d, kat, v):
    x, y, H, F = kutle(m, w, d, kat, 'sari' if v == 'A' else 'krem', cati='kiremit'); giris(m, F, 5, 3.6, 2.6, 'bordo'); bayrak(m, w*.22, -d/2-4.5)
    if m.lod < 2: u = F['y'][3]/2; m.pano(F['y'], u-3.4, 4.1, u+3.4, H, 'tugla', .04, (0, 0, 1, 1)); [m.pencere(F['y'], u, .5+3.4*k+1, 4.4, 1.7) for k in range(1, kat)]
def fakulte(m, w, d, kat, v): x, y, H, F = kutle(m, w, d, kat, 'gri' if v == 'A' else 'bej', serit=True); giris(m, F, 6, 4, 3.4, 'koyugri'); m.klima(0, 0, H+.05, 8, 5, 2.6, 'koyugri'); [m.klima(x*.55+i*2.6, 0, H+.05) for i in range(2)]
def hastane(m, w, d, kat, v):
    x, y, H, F = kutle(m, w, d, kat, 'beyaz', serit=True, pen='camacik'); giris(m, F, 9, 4.2, 5, 'beyaz'); m.klima(-x*.3, 0, H+.05, 9, 6, 2.8, 'gri'); [m.klima(x*.4+i*3, y*.3*(-1)**i, H+.05, 2.2, 1.8, 1.4) for i in range(3)]
    for a, b in ((.5, 2.1), (2.1, .5)): m.pano(F['y'], F['y'][3]*.12-a, H-2.6-b, F['y'][3]*.12+a, H-2.6+b, 'tabkirmizi', .16 if a < 1 else .18)
def resmi(m, w, d, kat, v): x, y, H, F = kutle(m, w, d, kat, 'kesme' if v == 'A' else 'bej', cati='kiremit2'); giris(m, F, 5, 3.8, 3, 'tas'); bayrak(m, w*.3, -d/2-4)
def karakol(m, w, d, kat): x, y, H, F = kutle(m, w, d, kat, 'beyaz', 3.2); m.pano(F['y'], 0, 3.2, F['y'][3], 3.8, 'tabmavi', .13); giris(m, F, 3, 2.9, 2, 'tabmavi'); bayrak(m, w*.35, -d/2-2)
def itfaiye(m, w, d): 
    x, y, H, F = kutle(m, w, d, 2, 'beyaz', 3.6); m.pano(F['y'], 0, 5.0, F['y'][3], 5.7, 'tabkirmizi', .15); [m.pano(F['y'], 2+i*5.2, .35, 6.4+i*5.2, 4.6, 'tabkirmizi', .13) for i in range(4)]
    m.kutu(x-4, y-4, H, x, y, H+8, 'beyaz', ust='tabkirmizi'); bayrak(m, w*.42, -d/2-3)
def otel(m, w, d, kat, v): x, y, H, F = kutle(m, w, d, kat, 'krem' if v == 'A' else 'beyaz', 3.2, serit=False, aks=3.2); giris(m, F, 7, 3.8, 4, 'altin'); m.pano(F['y'], w*.3, H-.3, w*.7, H+1.5, 'bordo', .2); m.klima(0, 0, H+.05, 6, 5, 2.6, 'krem')
def market(m, w, d):
    x, y = w/2-.2, d/2-.2; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, 6, 'beyaz', ust=0); F = m.cepheler(-x, -y, x, y); m.pano(F['y'], 1.5, .45, w-2, 3.4, 'camacik', .07); m.pano(F['y'], 0, 4, F['y'][3], 5.8, 'tabkirmizi', .12); m.pano(F['y'], w*.36, 4.3, w*.62, 5.5, 'cerceve', .2); m.teras(-x, -y, x, y, 6, 'beyaz', 'teras2', .5); [m.klima(-x*.5+i*4, y*.4, 6.05, 2.2, 1.8, 1.3) for i in range(3)]
def akaryakit(m, w, d):
    m.kutu(-w/2, -d/2, -12, w/2, d/2, .12, 'beton'); m.kutu(-w/2+1, d/2-6, .1, w/2-9, d/2-.6, 4, 'beyaz', ust='teras2'); F = m.cepheler(-w/2+1, d/2-6, w/2-9, d/2-.6); m.pano(F['y'], .6, .3, F['y'][3]-.6, 2.9, 'camkoyu'); m.pano(F['y'], 0, 3.1, F['y'][3], 3.9, 'tabkirmizi', .1)
    m.kutu(-w/2+1.5, -d/2+1, 5, w/2-1.5, d/2-7.5, 5.9, 'tabkirmizi', ust='beyaz', alt=True)
    for i in (-1, 0, 1): xx = i*7.; m.kutu(xx-.25, -3.2, 0, xx+.25, -2.7, 5, 'metal', ust=0); m.kutu(xx-1.6, -3.5, .1, xx+1.6, -2.4, .3, 'cizgi') if m.lod < 2 else None; [m.kutu(xx+q-.35, -3.2, .3, xx+q+.35, -2.7, 2, 'tabsari') for q in (-1, 1)] if m.lod < 2 else None
    m.kutu(w/2-3, -d/2+.4, 0, w/2-1, -d/2+.8, 7.5, 'tabkirmizi', ust='beyaz')
def avmgenel(m, w, d, kat=3): x, y, H, F = kutle(m, w, d, kat, 'bej', 4.6, serit=True, pen='gri'); giris(m, F, 16, 8, 5, 'koyugri', 'camacik'); [m.pano(F['y'], a, H-3, a+8, H-.6, c, .2) for a, c in ((5, 'tabkirmizi'), (w-15, 'tabmavi'), (w-25, 'tabsari'))]; [m.klima(-x*.7+i*7, y*.2*(-1)**i, H+.05, 3.5, 2.6, 2) for i in range(7)]; m.kutu(-9, -7, H, 9, 7, H+2.4, 'metal', ust='camacik')
def minare(m, x, y, h, r=.95, c='kesme'):
    m.kutu(x-r*1.35, y-r*1.35, -10, x+r*1.35, y+r*1.35, h*.2, c); m.silindir(x, y, h*.2, h*.7, r, r*.86, c, 12, False); m.silindir(x, y, h*.68, h*.70, r*.9, r*1.65, c, 12, False); m.silindir(x, y, h*.70, h*.73, r*1.65, r*1.65, 'beyaz', 12); m.silindir(x, y, h*.73, h*.85, r*.74, r*.7, c, 12, False); m.silindir(x, y, h*.85, h, r*.95, 0, 'kursun', 12); m.silindir(x, y, h, h*1.03, .12, 0, 'altin', 5) if m.lod == 0 else None
def cami(m, b):
    if b == 'S':   # 12x12
        x = 5.2; m.temel(-x, -x+1.6, x, x); m.kutu(-x, -x+1.6, .35, x, x, 5.6, 'kesme', 'kursun'); F = m.cepheler(-x, -x+1.6, x, x); [m.cephe(F[k], .6, 1, 4, 3, 1.1, 2.3, 'camkoyu', 'beyaz') for k in 'Yx X'.replace(' ', '')]; m.silindir(0, .8, 5.6, 6.9, 4.1, 4.1, 'kesme', 12, False); m.kubbe(0, .8, 6.9, 4.2, yh=.85); m.silindir(0, .8, 10.4, 11.4, .14, 0, 'altin', 5) if m.lod == 0 else None
        m.kutu(-x, -x-.4, 3.4, x, -x+1.6, 3.8, 'kursun', alt=True); [m.silindir(i*3.2, -x, 0, 3.4, .22, .22, 'beyaz', 6, False) for i in (-1.5, -.5, .5, 1.5)] if m.lod < 2 else None; m.pano(F['y'], x-1, .4, x+1, 3, 'kapi'); minare(m, x+.2, -x+1.2, 20, .75); return
    s = 1 if b == 'M' else 1.5; x = 8.2*s; y0, y1 = -5.2*s, 9*s; cy = (y0+y1)/2; q = (y1-y0)/2; h = 7*s; m.temel(-x, y0, x, y1); m.kutu(-x, y0, .35, x, y1, h, 'kesme', 'kursun'); F = m.cepheler(-x, y0, x, y1)
    for k in 'YxX': m.cephe(F[k], .4, 2 if b == 'L' else 1, 4.4, 3.4, 1.3, 2.8, 'camkoyu', 'beyaz')
    r = 5.6*s; m.kutu(-r-.6, cy-r-.6, h, r+.6, cy+r+.6, h+1.7*s, 'kesme', 'kursun'); m.silindir(0, cy, h+1.7*s, h+3*s, r, r, 'kesme', 16, False); m.kubbe(0, cy, h+3*s, r*1.03, yh=.85, n=20, m=5)
    if m.lod < 2:
        A = [2*math.pi*i/12 for i in range(12)]; [m.yuz([(math.cos(a+e)*(r+.06), cy+math.sin(a+e)*(r+.06), h+z) for e, z in ((-.09, 1.95*s), (.09, 1.95*s), (.09, 2.8*s), (-.09, 2.8*s))], 'camkoyu', (math.cos(a), math.sin(a), 0)) for a in A]
        for a, (px, py) in ((-math.pi/2, (0, cy-r-.5)), (math.pi/2, (0, cy+r+.5)), (0, (r+.5, cy)), (math.pi, (-r-.5, cy))): m.kubbe(px, py, h, r*.62 if b == 'L' else r*.5, yari=a, yh=.75, n=14, m=3)
        for i in (-1, 1): [m.kubbe(i*(x-1.7*s), cy+j*(q-1.7*s), h, 1.5*s, n=10, m=3) for j in (-1, 1)]
    else: pass
    m.silindir(0, cy, h+3*s+r*.87, h+3*s+r*.87+1.4, .18, 0, 'altin', 5) if m.lod == 0 else None
    yp = y0-3.6*s; m.kutu(-x, yp, 4.6*s-.5, x, y0, 4.6*s, 'kesme', 'kursun', alt=True); n = 5
    for i in range(n): cx = -x+2*x*(i+.5)/n; m.kubbe(cx, (yp+y0)/2, 4.6*s, 1.35*s, n=10, m=3) if m.lod < 2 else None
    if m.lod < 2: [m.silindir(-x+.4+(2*x-.8)*i/n, yp+.4, 0, 4.6*s-.5, .26*s, .26*s, 'beyaz', 6, False) for i in range(n+1)]; m.kutu(-x-.4, yp-.8, -10, x+.4, y0, .3, 'beton')
    m.pano(F['y'], x-1.3*s, .35, x+1.3*s, 3.6*s, 'kapi'); minare(m, x+.3, y0-.4, 30 if b == 'M' else 46, .95 if b == 'M' else 1.25)
    if b == 'L': minare(m, -x-.3, y0-.4, 46, 1.25)
def kilise(m, w, d):
    x, y = w/2-.4, d/2-.4; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, 7, 'taskoyu', ust=0); F = m.cepheler(-x, -y, x, y); [m.cephe(F[k], 1, 1, 5, 4, .8, 3, 'camkoyu', 'tas') for k in 'xX']; m.pano(F['y'], x-1, .35, x+1, 3.4, 'kapi'); mm = m.mat; m.mat = mm@Matrix.Rotation(math.pi/2, 4, 'Z'); m.besik(-y, -x, y, x, 7, 3, 'taskoyu', 'taskoyu', .3); m.mat = mm; m.kutu(-1.2, -y-.1, 8.5, 1.2, -y+2.3, 12.5, 'tas'); m.kirma(-1.2, -y-.1, 1.2, -y+2.3, 12.5, 1.8, 'taskoyu', .2)
def sanayi(m, w, d, tur, v):
    c, cat = dict(Atolye=(('gri', 'sacmavi'), ('bej', 'sackirmizi')), Depo=(('metal', 'sacmavi'), ('beyaz', 'metal')), Fabrika=(('beyaz', 'metal'), ('gri', 'sacyesil')))[tur]['AB'.index(v)]; x, y = w/2-.3, d/2-.3; h = dict(Atolye=5, Depo=7.5, Fabrika=9)[tur]; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, h, c, ust=0); F = m.cepheler(-x, -y, x, y); n = max(2, int(w/11))
    for k in 'yYxX': m.pano(F[k], 0, .35, F[k][3], 1.5, 'beton', .04) if m.lod < 2 else None; m.pano(F[k], 1, h-1.7, F[k][3]-1, h-.7, 'camacik', .06)
    for i in range(n): u = 2*x*(i+.5)/n; m.pano(F['y'], u-2.1, .35, u+2.1, min(h-2.1, 4.6), 'metalkoyu' if i % 2 else 'sacmavi', .09)
    if tur == 'Fabrika' and v == 'B':
        n = 6; a = 2*x/n
        for i in range(n):
            q0, q1 = -x+a*i, -x+a*(i+1); m.yuz([(q0, -y, h), (q1, -y, h+0), (q1, y, h), (q0, y, h)], cat, (0, 0, 1)) if 0 else None
            m.yuz([(q0, -y, h+3), (q1, -y, h), (q1, y, h), (q0, y, h+3)], cat, (1, 0, 2), (1, .3, .3, 1)); m.yuz([(q0, -y, h), (q0, y, h), (q0, y, h+3), (q0, -y, h+3)], 'camacik', (-1, 0, 0)); [m.yuz([(q0, s*y, h), (q1, s*y, h), (q0, s*y, h+3)], c, (0, s, 0)) for s in (-1, 1)]
        m.silindir(x*.8, y*.7, 0, h+13, 1.1, .8, 'tugla', 10)
    elif tur == 'Fabrika':
        g = 2
        for i in range(g): a = 2*y/g; m.besik(-x, -y+a*i, x, -y+a*(i+1), h, 2.2, cat, c, .2)
        [m.silindir(-x*.5+i*4, 0, h, h+3, .7, .7, 'metal', 8) for i in range(3)] if m.lod < 2 else None; m.kutu(-x*.98, -y-.25-5, 0, -x*.55, -y, 6.6, 'krem', ust='teras2'); G = m.cepheler(-x*.98, -y-5.25, -x*.55, -y); m.cephe(G['y'], .4, 2, 3.1, 3.2)
    else:
        m.besik(-x, -y, x, y, h, d*.11, cat, c, .35)
        if m.lod == 0: [m.yuz([(xx-1, sg*y*.75, h+d*.11*.25+.08), (xx+1, sg*y*.75, h+d*.11*.25+.08), (xx+1, sg*y*.2, h+d*.11*.8+.08), (xx-1, sg*y*.2, h+d*.11*.8+.08)], 'camacik', (0, sg*.3, 1)) for sg in (-1, 1) for xx in [-x+w*(i+.5)/n for i in range(n)]]
def silo(m, w, d): m.kutu(-w/2, -d/2, -12, w/2, d/2, .3, 'beton'); [(m.silindir(i*3.3, j*3.3, .3, 13, 3, 3, 'metal', 14, False), m.silindir(i*3.3, j*3.3, 13, 15, 3.1, .4, 'metalkoyu', 14)) for i in (-1, 1) for j in (-1, 1)]
def harputevi(m, w, d, v):
    c = 'tas' if v == 'A' else 'kesme'; x, y = w/2-.8, d/2-.8; m.temel(-x, -y, x, y); m.kutu(-x, -y, -3.5, x, y, 3.2, 'taskoyu', ust=0); m.kutu(-x-.0, -y, 3.2, x, y, 6.3, c, ust=0); F = m.cepheler(-x, -y, x, y); xa, xb = (-x*.5, x*.5) if v == 'A' else (-x*.1, x*.95); m.kutu(xa, -y-.9, 3.1, xb, -y, 6.3, 'beyaz' if v == 'A' else 'krem', ust=0, alt=True, yan='xXy'); G = m.cepheler(xa, -y-.9, xb, -y)
    m.cephe(G['y'], 3.0, 1, 3, 1.5, .8, 1.6, 'camkoyu', 'ahsap', pay=.3); [m.cephe(F[k], 3.0, 1, 3, 2.4, .85, 1.6, 'camkoyu', 'ahsap') for k in 'YxX']; m.pano(F['y'], w*.3, .2, w*.3+1.5, 2.6, 'ahsap')
    if m.lod == 0: [m.cikma(F['y'], x+q-.12, 2.5, x+q+.12, 3.15, .8, 'ahsap') for q in (xa+.3, xb-.3)]
    if v == 'A': m.kirma(-x, -y-.5, x, y, 6.3, 1.7, 'kiremit2', .7, 'ahsap')
    else: m.teras(-x, -y, x, y, 6.3, 'taskoyu', 'toprak' if 0 else 'teras', .4)
    m.baca(x*.4, y*.4, 6.8, 1.3, 'taskoyu')
def kumbet(m): m.kutu(-4, -4, -8, 4, 4, .8, 'taskoyu'); m.silindir(0, 0, .8, 6.4, 3.2, 3.2, 'tas', 8, False, False, .5); m.silindir(0, 0, 6.4, 6.9, 3.5, 3.5, 'kesme', 8, True, False, .5); m.silindir(0, 0, 6.9, 11, 3.3, 0, 'taskoyu', 8, True, False, .5); m.yuz([(-.8, -3.02, .8), (.8, -3.02, .8), (.8, -3.02, 3.4), (-.8, -3.02, 3.4)], 'camkoyu', (0, -1, 0)); m.kutu(-1.2, -5, -2, 1.2, -4, .4, 'taskoyu')
def ulucami(m, w, d):   # Harput Ulu Cami: avlulu sade taş yapı, eğri tuğla minare
    x, y = w/2-1, d/2-1; m.temel(-x, -y, x, y); m.kutu(-x, -y, -2, x, y, 6, 'tas', ust=0); a, b, c, e = -6, 1, 6, 9; F = m.cepheler(-x, -y, x, y)
    for q in ((-x, -y, a, y), (c, -y, x, y), (a, -y, c, b), (a, e, c, y)): m.yuz([(q[0], q[1], 6), (q[2], q[1], 6), (q[2], q[3], 6), (q[0], q[3], 6)], 'taskoyu', (0, 0, 1))
    for p, q, n in (((a, b), (c, b), (0, 1)), ((a, e), (c, e), (0, -1)), ((a, b), (a, e), (1, 0)), ((c, b), (c, e), (-1, 0))): m.yuz([(*p, .4), (*q, .4), (*q, 6), (*p, 6)], 'kesme', (*n, 0), (0, 0, 1, 1))
    m.yuz([(a, b, .4), (c, b, .4), (c, e, .4), (a, e, .4)], 'parke', (0, 0, 1)); m.kubbe(0, -6, 6.6, 4.2, 'taskoyu', yh=.7); m.silindir(0, -6, 6, 6.7, 4.3, 4.3, 'tas', 14, False); m.pano(F['x'], y-1.5, .3, y+1.5, 4.2, 'camkoyu')
    if m.lod < 2: [m.pano(F[k], F[k][3]*i/6-.35, 3, F[k][3]*i/6+.35, 4.6, 'camkoyu') for k in 'yY' for i in range(1, 6)]
    mm = m.mat; m.mat = mm@Matrix.Translation((x-4, y-4, 5.5))@Matrix.Rotation(math.radians(7), 4, 'Y'); m.kutu(-2.1, -2.1, -1, 2.1, 2.1, 5, 'tas'); m.silindir(0, 0, 5, 21, 1.75, 1.45, 'tugla', 14, False); [m.silindir(0, 0, z, z+.5, 1.78, 1.78, 'taskoyu', 14) for z in (9, 13, 17)] if m.lod < 2 else None; m.silindir(0, 0, 21, 21.6, 1.5, 2.1, 'tugla', 14); m.silindir(0, 0, 21.6, 24, 1.1, 1, 'tugla', 10); m.silindir(0, 0, 24, 26, 1.15, 0, 'taskoyu', 10); m.mat = mm
def sporsalonu(m, w, d):
    x, y = w/2-.4, d/2-.4; m.temel(-x, -y, x, y); m.kutu(-x, -y, .35, x, y, 9, 'beyaz', ust=0); F = m.cepheler(-x, -y, x, y); [m.pano(F[k], 1, 5.4, F[k][3]-1, 7.8, 'camacik') for k in 'yYxX']; [m.pano(F[k], 0, .4, F[k][3], 2, 'bordo', .06) for k in 'yYxX']; n = 8 if m.lod < 2 else 4
    P = [(-y-.6+(2*y+1.2)*i/n, 9+3.6*math.sin(math.pi*i/n)) for i in range(n+1)]
    for (a, za), (b, zb) in zip(P[:-1], P[1:]): m.yuz([(-x-.5, a, za), (x+.5, a, za), (x+.5, b, zb), (-x-.5, b, zb)], 'metal', (0, (a+b)/2/y, 1), sm=True)
    for s in (-1, 1): m.yuz([(s*x, a, z) for a, z in P], 'beyaz', (s, 0, 0))
    giris(m, F, 8, 4, 3, 'bordo')
def saha(m, w, d, tur):
    c = dict(F=('cim', 'cimkoyu'), H=('cim', 'cimkoyu'), B=('kosu', 'tabmavi'))[tur]; x, y = w/2, d/2; z = .35; m.kutu(-x, -y, -12, x, y, z, 'beton', ust=c[0]); n = 10 if tur != 'B' else 0
    for i in range(0, n, 2): a = (w-6)/n; m.yuz([(-x+3+a*i, -y+2, z+.05), (-x+3+a*(i+1), -y+2, z+.05), (-x+3+a*(i+1), y-2, z+.05), (-x+3+a*i, y-2, z+.05)], c[1], (0, 0, 1))
    if tur == 'B': m.yuz([(-x+1.5, -y+1, z+.05), (x-1.5, -y+1, z+.05), (x-1.5, y-1, z+.05), (-x+1.5, y-1, z+.05)], c[1], (0, 0, 1))
    k = .12 if tur == 'F' else .08; X, Y = x-(3 if tur != 'B' else 1.6), y-(2 if tur != 'B' else 1.1); L = lambda a, b, e, f: m.yuz([(a, b, z+.1), (e, b, z+.1), (e, f, z+.1), (a, f, z+.1)], 'cizgi', (0, 0, 1))
    L(-X, -Y, X, -Y+k*2); L(-X, Y-k*2, X, Y); L(-X, -Y, -X+k*2, Y); L(X-k*2, -Y, X, Y); L(-k, -Y, k, Y); R = Y*.27
    if m.lod < 2: [m.yuz([(r*math.cos(t), r*math.sin(t), z+.1) for r, t in ((R, a), (R, a+.3927), (R-2*k, a+.3927), (R-2*k, a))], 'cizgi', (0, 0, 1)) for a in [i*.3927 for i in range(16)]]
    for s in (-1, 1):
        if tur != 'B': g = Y*(.14 if tur == 'F' else .18); [m.kutu(s*X-.08, q-.08, z, s*X+.08, q+.08, z+2.4, 'cerceve') for q in (-g, g)]; m.kutu(s*X-.08, -g, z+2.3, s*X+.08, g, z+2.45, 'cerceve'); b = Y*.42; [L(*sorted((s*X, s*(X-X*.3)))[:1], q-k, sorted((s*X, s*(X-X*.3)))[1], q+k) for q in (-b, b)]; t = s*(X-X*.3); L(t-k, -b, t+k, b)
        else: m.kutu(s*(x-.6)-.1, -.1, 0, s*(x-.6)+.1, .1, 3.4, 'metal'); m.kutu(s*(x-.9)-.05, -.9, 2.8, s*(x-.9)+.05, .9, 4, 'beyaz')
    if tur == 'H' and m.lod == 0:
        for i in range(9): [m.kutu(-x+w*i/8-.06, s*y-.06, 0, -x+w*i/8+.06, s*y+.06, 5, 'metalkoyu') for s in (-1, 1)]
        for s in (-1, 1): m.kutu(-x, s*y-.05, 4.9, x, s*y+.05, 5, 'metalkoyu')
def oyunparki(m, w, d):
    m.kutu(-w/2, -d/2, -8, w/2, d/2, .15, 'kosu'); m.kutu(-5, -2, 1.6, -2, 1, 1.8, 'tabsari', alt=True); [m.kutu(a-.1, b-.1, 0, a+.1, b+.1, 3.4, 'tabmavi') for a in (-5, -2) for b in (-2, 1)]; m.kirma(-5, -2, -2, 1, 3.4, 1.2, 'tabkirmizi', .3); q = [(-2, -1.2, 1.7), (-2, -.2, 1.7), (1.4, -.2, .3), (1.4, -1.2, .3)]; m.yuz(q, 'tabkirmizi', (0, 0, 1)); m.yuz(q, 'tabkirmizi', (0, 0, -1))
    [m.kutu(3+a, b-.08, 0, 3.15+a, b+.08, 2.6, 'tabyesil') for a in (0, 3.4) for b in (-1, 2)]; [m.kutu(3, b-.08, 2.5, 6.5, b+.08, 2.65, 'tabyesil') for b in (-1, 2)]; m.kutu(3.9, 1.7, .6, 4.7, 2.2, .7, 'ahsap'); m.kutu(5.1, -1.2, .6, 5.9, -.8, .7, 'ahsap')
def direk(m):
    n = 4; H = 32; z = 0; 
    for s in ((1, 1), (1, -1), (-1, 1), (-1, -1)): m.yuz([(s[0]*3, s[1]*3, -2), (s[0]*2.7, s[1]*3, -2), (s[0]*.45, s[1]*.6, H), (s[0]*.6, s[1]*.6, H)], 'metal', (0, s[1], 0)); m.yuz([(s[0]*3, s[1]*3, -2), (s[0]*3, s[1]*2.7, -2), (s[0]*.6, s[1]*.45, H), (s[0]*.6, s[1]*.6, H)], 'metal', (s[0], 0, 0)); m.yuz([(s[0]*2.9, s[1]*2.9, -2), (s[0]*2.6, s[1]*2.9, -2), (s[0]*.4, s[1]*.5, H), (s[0]*.5, s[1]*.5, H)], 'metalkoyu', (0, -s[1], 0))
    for k in range(n if m.lod < 2 else 0):
        a, b = 3-2.4*k/n, 3-2.4*(k+1)/n; z0, z1 = H*k/n, H*(k+1)/n
        for s in (-1, 1): [m.yuz([(-a*o, s*a, z0), (-a*o+.18, s*a, z0), (b*o+.18, s*b, z1), (b*o, s*b, z1)], 'metal', (0, n_, 0)) for o in (1, -1) for n_ in (1, -1)]; [m.yuz([(s*a, -a*o, z0), (s*a, -a*o+.18, z0), (s*b, b*o+.18, z1), (s*b, b*o, z1)], 'metal', (n_, 0, 0)) for o in (1, -1) for n_ in (1, -1)]
    for zz, L in ((21, 5.5), (25.5, 6.5), (30, 5)): m.kutu(-L, -.25, zz, L, .25, zz+.35, 'metal', alt=True); [m.silindir(s*(L-.3), 0, zz-1.6, zz, .14, .14, 'tugla', 5, False) for s in (-1, 1)] if m.lod == 0 else None
def panel(m, w, d): [(m.yuz([(a, -1.7, .7), (a+w/4-.3, -1.7, .7), (a+w/4-.3, 1.5, 2.4), (a, 1.5, 2.4)], 'panel', (0, -1, 2)), m.yuz([(a, -1.7, .7), (a+w/4-.3, -1.7, .7), (a+w/4-.3, 1.5, 2.4), (a, 1.5, 2.4)], 'metal', (0, 1, -2)), m.kutu(a+2.6, -.1, -2, a+2.8, .1, 1.5, 'metal')) for a in [-w/2+w/4*i for i in range(4)]]
def kule(m): m.silindir(0, 0, -2, 34, 1.1, .35, 'tabkirmizi', 6); [m.silindir(0, 0, z, z+4, 1.12-z*.0215, 1.12-(z+4)*.0215, 'beyaz', 6, False) for z in (4, 12, 20, 28)]; [m.silindir(.9, 0, z, z+1.6, .7, .7, 'beyaz', 8, alt=True) for z in (22, 26)]; m.kutu(-3, -3, -1, -1, 0, 2.5, 'beton')
def icoblob(m, x, y, z, r, c, h=1., n=6, tohum=0):
    """Hafif bozulmuş düşük poligonlu taç."""
    R = random.Random(tohum); n = n if m.lod == 0 else 5 if m.lod == 1 else 4; K = ((-.72, .62), (.0, 1.), (.62, .72)) if m.lod < 2 else ((0., 1.),); J = [[(x+r*q*math.cos(2*math.pi*(i+.5*j)/n)*(1+R.uniform(-.13, .13)), y+r*q*math.sin(2*math.pi*(i+.5*j)/n)*(1+R.uniform(-.13, .13)), z+r*h*t+R.uniform(-.08, .08)*r) for i in range(n)] for j, (t, q) in enumerate(K)]; ust, alt_ = (x, y, z+r*h), (x, y, z-r*h*.95); O = V((x, y, z))
    def u(p, g): c_ = sum((V(q) for q in p), V())/len(p); m.yuz(p, c, c_-O, g, True)
    g = [.2+.7*j/max(1, len(K)-1) for j in range(len(K))]
    for i in range(n):
        k = (i+1) % n; u([J[0][k], J[0][i], alt_], (g[0], g[0], 0)); u([J[-1][i], J[-1][k], ust], (g[-1], g[-1], 1))
        for j in range(len(K)-1): u([J[j][i], J[j][k], J[j+1][i]], (g[j], g[j], g[j+1])); u([J[j][k], J[j+1][k], J[j+1][i]], (g[j], g[j+1], g[j+1])) if 1 else None
def agac(m, t, v):
    a = v == 'A'
    if t == 'Cinar': m.silindir(0, 0, -.5, 3.2, .28, .18, 'govde', 5, False); icoblob(m, 0, 0, 5.2, 2.7 if a else 2.4, 'yaprak1' if a else 'yaprak2', .95, 7, 1); icoblob(m, 1.2, .7, 4.2, 1.7, 'yaprak2' if a else 'yaprak1', .85, 6, 2) if m.lod == 0 else None
    elif t == 'Kavak': m.silindir(0, 0, -.5, 2, .22, .18, 'govde', 5, False); icoblob(m, 0, 0, 7.2, 1.25 if a else 1.5, 'yaprak3' if a else 'yaprak1', 4.6 if a else 3.7, 6, 3)
    elif t == 'Cam':
        m.silindir(0, 0, -.5, 1.8, .24, .2, 'govde', 5, False); r = 2. if a else 2.4; H = 8.5 if a else 7
        for i, (z0, z1, k) in enumerate(((1.4, .55, 1.), (.38*H, .8, .76), (.6*H, 1., .5))[:3 if m.lod < 2 else 1]): m.silindir(0, 0, z0, H*(z1 if m.lod < 2 else 1), r*k, 0, 'igne' if a else 'igne2', 7 if m.lod == 0 else 14, sm=True, faz=i*.4, alt=m.lod == 0 and i == 0)
    elif t == 'Meyve': m.silindir(0, 0, -.5, 1.5, .16, .12, 'govde', 5, False); icoblob(m, 0, 0, 2.7, 1.7 if a else 1.45, 'yaprak2' if a else 'yaprak3', .85, 6, 5)
    else: icoblob(m, 0, 0, .5, 1.0 if a else .8, 'yaprak2' if a else 'yaprak3', .7, 5, 7)
def kaya(m, v): icoblob(m, 0, 0, .3, 1.6 if v == 'A' else 2.3, 'kaya' if v == 'A' else 'kaya2', .62 if v == 'A' else .5, 6, 11 if v == 'A' else 13); m.sm = [False]*len(m.sm)
def araba(m, c, L=4.3, W=1.8):
    x, y = L/2, W/2; m.kutu(-x, -y, .3, x, y, .92, c, alt=False); a, b, h = -x*.62, x*.42, 1.45; q = .16
    B = [(a, -y+.05, .92), (b, -y+.05, .92), (b, y-.05, .92), (a, y-.05, .92)]; T = [(a+.35, -y+q, h), (b-.6, -y+q, h), (b-.6, y-q, h), (a+.35, y-q, h)]; [m.yuz([B[i], B[(i+1) % 4], T[(i+1) % 4], T[i]], 'camkoyu', n) for i, n in enumerate(((0, -1, .2), (1, 0, .4), (0, 1, .2), (-1, 0, .4)))]; m.yuz(T, c, (0, 0, 1))
    if m.lod == 0: [m.kutu(i*x*.62-.32, s*y-.12*(s > 0)-.02, 0, i*x*.62+.32, s*y+.12*(s < 0)+.02, .62, 'lastik') for i in (-1, 1) for s in (-1, 1)]
def buyukarac(m, L, W, h, c, kamyon=False):
    x, y = L/2, W/2
    if kamyon: m.kutu(x-2, -y, .45, x, y, 2.6, c); m.kutu(-x, -y, .7, x-2.2, y, h, 'cerceve'); m.kutu(x-.02, -y+.15, 1.5, x+.03, y-.15, 2.4, 'camkoyu')
    else: m.kutu(-x, -y, .4, x, y, h, c, ust='cerceve'); F = m.cepheler(-x, -y, x, y); [m.pano(F[k], .3, 1.35, F[k][3]-.3, h-.45, 'camkoyu', .03) for k in 'yYxX']
    if m.lod == 0: [m.kutu(i*x*.66-.45, s*y-.15*(s > 0)-.02, 0, i*x*.66+.45, s*y+.15*(s < 0)+.02, .9, 'lastik') for i in (-1, 1) for s in (-1, 1)]
def lamba(m): m.silindir(0, 0, -.5, 8, .11, .07, 'metalkoyu', 5, False); m.kutu(-.05, -2., 7.9, .05, .05, 8.02, 'metalkoyu', alt=True); m.kutu(-.14, -2.5, 7.86, .14, -1.7, 8., 'cerceve', alt=True)
def durak(m): m.kutu(-2.2, .7, 0, 2.2, .8, 2.4, 'camacik', alt=True); m.kutu(-2.4, -.9, 2.4, 2.4, .9, 2.6, 'tabmavi', alt=True); [m.kutu(i*2.2-.05, -.8, 0, i*2.2+.05, -.7, 2.4, 'metal') for i in (-1, 1)]; m.kutu(-1.6, .2, .4, 1.6, .6, .5, 'ahsap', alt=True)
def bank(m): m.kutu(-.9, -.25, .4, .9, .2, .48, 'ahsap', alt=True); m.kutu(-.9, .2, .48, .9, .27, .95, 'ahsap'); [m.kutu(i*.7-.05, -.2, 0, i*.7+.05, .2, .4, 'metalkoyu') for i in (-1, 1)]
def trafikl(m): m.silindir(0, 0, -.5, 3.6, .08, .06, 'metalkoyu', 5, False); m.kutu(-.18, -.22, 2.7, .18, .05, 3.6, 'antrasit', alt=True); [m.kutu(-.1, -.27, z, .1, -.2, z+.2, c) for z, c in ((3.3, 'tabkirmizi'), (3.05, 'tabsari'), (2.8, 'tabyesil'))]
def trafo(m): m.kutu(-2.2, -1.8, -2, 2.2, 1.8, 3, 'beyaz', ust=0); m.kirma(-2.2, -1.8, 2.2, 1.8, 3, .8, 'kiremit', .3); m.pano(m.cepheler(-2.2, -1.8, 2.2, 1.8)['y'], 1.2, 0, 3.2, 2.3, 'metalkoyu')
def sudepo(m): m.silindir(0, 0, -3, 5, 5.6, 5.6, 'beton', 20, False); m.kubbe(0, 0, 5, 5.7, 'beyaz', yh=.2, n=20, m=3); m.kutu(-1.5, -7, -2, 1.5, -5, 3, 'beyaz', ust='teras2')
ARA = dict(A='arabeyaz', B='aragri', C='arasiyah', D='arakirmizi')
def uret(ad, m):
    T = TIP[ad]; w, d, k = T['w'], T['d'], T['kat']; p = ad.split('_'); v = p[-1]; b = p[0]
    {'Ev': lambda: ev(m, w, d, k, v), 'Kulube': lambda: kulube(m, w, d, v), 'Villa': lambda: villa(m, w, d, v), 'Apartman': lambda: apartman(m, w, d, k, v), 'DukkanliApt': lambda: apartman(m, w, d, k, v, True), 'Blok': lambda: blok(m, w, d, k, v), 'TOKI': lambda: blok(m, w, d, k, v, True),
     'IsHani': lambda: ishani(m, w, d, k, v), 'DukkanSirasi': lambda: dukkansira(m, w, d, v), 'SanayiDukkan': lambda: dukkansira(m, w, d, v, True), 'Market': lambda: market(m, w, d), 'Otel': lambda: otel(m, w, d, k, v), 'Akaryakit': lambda: akaryakit(m, w, d), 'AVM': lambda: avmgenel(m, w, d),
     'Okul': lambda: okul(m, w, d, k, v), 'Fakulte': lambda: fakulte(m, w, d, k, v), 'Hastane': lambda: hastane(m, w, d, k, v), 'SaglikOcagi': lambda: hastane(m, w, d, k, v), 'ResmiDaire': lambda: resmi(m, w, d, k, v), 'Karakol': lambda: karakol(m, w, d, k), 'Itfaiye': lambda: itfaiye(m, w, d),
     'Cami': lambda: cami(m, v), 'Kilise': lambda: kilise(m, w, d), 'Atolye': lambda: sanayi(m, w, d, b, v), 'Depo': lambda: sanayi(m, w, d, b, v), 'Fabrika': lambda: sanayi(m, w, d, b, v), 'Silo': lambda: silo(m, w, d), 'HarputEvi': lambda: harputevi(m, w, d, v), 'Kumbet': lambda: kumbet(m), 'UluCami': lambda: ulucami(m, w, d),
     'SporSalonu': lambda: sporsalonu(m, w, d), 'FutbolSahasi': lambda: saha(m, w, d, 'F'), 'HaliSaha': lambda: saha(m, w, d, 'H'), 'BasketSahasi': lambda: saha(m, w, d, 'B'), 'OyunParki': lambda: oyunparki(m, w, d), 'OtobusDuragi': lambda: durak(m), 'EnerjiDiregi': lambda: direk(m), 'GunesPaneli': lambda: panel(m, w, d),
     'Trafo': lambda: trafo(m), 'RadyoKulesi': lambda: kule(m), 'SuDeposu': lambda: sudepo(m), 'Kaya': lambda: kaya(m, v), 'SokakLambasi': lambda: lamba(m), 'TrafikLambasi': lambda: trafikl(m), 'Bank': lambda: bank(m), 'Araba': lambda: araba(m, ARA[v]), 'Minibus': lambda: buyukarac(m, 6, 2.1, 2.5, 'arabeyaz'), 'Otobus': lambda: buyukarac(m, 12, 2.5, 3.1, 'aramavi'),
     'Kamyon': lambda: buyukarac(m, 8.5, 2.5, 3.3, 'arakirmizi', True), 'Cinar': lambda: agac(m, b, v), 'Kavak': lambda: agac(m, b, v), 'Cam': lambda: agac(m, b, v), 'Meyve': lambda: agac(m, b, v), 'Cali': lambda: agac(m, b, v)}[b]()
exec(open(os.path.dirname(os.path.abspath(__file__))+'/simgeler.py').read())
# ---- sahne: kategori koleksiyonları, LOD'lar, varlık (asset) katalogları
t('UluCami_Harput', TAR, 36, 30); kats = {}; cats = ['# Blender varlık katalogları', 'VERSION 1', '']
sc = bpy.context.scene; sc.name = 'Kutuphane'; istat = {}
for k in sorted({T['kategori'] for T in TIP.values()}):
    c = bpy.data.collections.new(k); sc.collection.children.link(c); uid = str(uuid.uuid5(uuid.NAMESPACE_DNS, 'sehircilik.'+k)); kats[k] = (c, uid); cats.append(f'{uid}:Sehircilik/{k}:{k}')
lodc = bpy.data.collections.new('LOD_dusuk_detay'); sc.collection.children.link(lodc); lodc.hide_render = True
open(KOK+'/02_blender/blender_assets.cats.txt', 'w').write('\n'.join(cats)+'\n')
Y0 = 0; satir = {}
def ekle(ad, T, meler, x, y):
    global istat
    c, uid = kats[T['kategori']]
    for l, me in enumerate(meler):
        o = bpy.data.objects.new(ad if l == 0 else f'{ad}_LOD{l}', me); (c if l == 0 else lodc).objects.link(o); o.location = (x, y, 0); me.use_fake_user = True
        me['kategori'] = T['kategori']; me['kat'] = T['kat']; o['kategori'] = T['kategori']; o['kat_sayisi'] = T['kat']
        if l == 0: o.asset_mark(); o.asset_data.catalog_id = uid; o.asset_data.description = f"{T['kategori']} | {T['w']:.0f}x{T['d']:.0f} m | {T['kat']} kat"; [o.asset_data.tags.new(q) for q in (T['kategori'], ad.split('_')[0])]
    istat[ad] = dict(kategori=T['kategori'], en=T['w'], boy=T['d'], kat=T['kat'], yukseklik=round(max(v.co.z for v in meler[0].vertices), 1), ucgen=[sum(len(p.vertices)-2 for p in me.polygons) for me in meler])
yy = 0
for k in kats:
    xx = 0; hs = 0
    for ad, T in [(a, T) for a, T in TIP.items() if T['kategori'] == k]:
        me = []
        for l in (0, 1, 2): m = Yapi(l); uret(ad, m); me.append(m.bitir(f'{ad}_LOD{l}', MAT))
        if xx > 420: xx = 0; yy -= hs+14; hs = 0
        ekle(ad, T, me, xx+T['w']/2, yy); xx += T['w']+max(3, T['w']*.3); hs = max(hs, T['d'])
    yy -= hs+30
for ad, T, me in simge_uret(MAT): xx = getattr(sys, '_sx', 0); ekle(ad, T, me, xx+T['w']/2, yy-T['d']/2-40); sys._sx = xx+T['w']+30
json.dump(istat, open(ISL+'kutuphane.json', 'w'), ensure_ascii=False, indent=1)
bpy.context.view_layer.layer_collection.children['LOD_dusuk_detay'].hide_viewport = True
bpy.ops.file.make_paths_relative() if bpy.data.filepath else None
bpy.ops.wm.save_as_mainfile(filepath=KOK+'/02_blender/Yapi_Kutuphanesi.blend', relative_remap=True); print('TIP', len(istat), 'LOD0 ort', sum(i['ucgen'][0] for i in istat.values())/len(istat)); print({a: i['ucgen'] for a, i in list(istat.items())[::9]})
