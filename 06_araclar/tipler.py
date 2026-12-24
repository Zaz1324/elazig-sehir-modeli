"""Yapı kütüphanesinin tanımı: tip adı -> (kategori, en, boy, kat). Blender ve yerleştirme aynı listeyi kullanır."""
TIP = {}
def t(ad, kat_, w, d, k=1): TIP[ad] = dict(kategori=kat_, w=w, d=d, kat=k)
KON, TIC, KAM, DIN, SAN, TAR, SPO, ULA, ALT, DOG, SOK = ('01_Konut', '02_Ticaret', '03_Kamu', '04_Dini', '05_Sanayi', '06_Tarihi',
    '07_Spor_Park', '08_Ulasim', '09_Altyapi', '10_Doga', '11_Sokak')
BOY = dict(S=(14, 11), M=(20, 14), L=(28, 15))
for v in 'ABCD': t(f'Ev_1K_{v}', KON, 11, 8.5, 1); t(f'Ev_2K_{v}', KON, 11, 9, 2)
for v in 'AB': t(f'Kulube_{v}', KON, 6, 4.5, 1); t(f'Villa_{v}', KON, 14, 11, 2)
for b, (w, d) in BOY.items():
    for k in (3, 4, 5, 6, 7):
        for v in 'ABCD': t(f'Apartman_{b}_{k}K_{v}', KON, w, d, k)          # A,B kiremit çatı; C,D teras çatı
        for v in 'ABC': t(f'DukkanliApt_{b}_{k}K_{v}', TIC, w, d, k)        # zemin kat dükkan
for b, (w, d) in dict(S=(22, 20), L=(32, 18)).items():
    for k in (8, 10, 12):
        for v in 'AB': t(f'Blok_{b}_{k}K_{v}', KON, w, d, k)
for k in (5, 9):
    for v in 'AB': t(f'TOKI_{k}K_{v}', KON, 26, 20, k)
for v in 'AB': t(f'IsHani_4K_{v}', TIC, 26, 18, 4); t(f'IsHani_6K_{v}', TIC, 26, 18, 6)
t('DukkanSirasi_A', TIC, 24, 10); t('DukkanSirasi_B', TIC, 24, 10); t('Market_A', TIC, 32, 22); t('Otel_A', TIC, 28, 17, 8); t('Otel_B', TIC, 28, 17, 6)
t('Akaryakit_A', TIC, 26, 18); t('AVM_Genel', TIC, 70, 45, 3)
t('Okul_A', KAM, 50, 17, 3); t('Okul_B', KAM, 36, 17, 3); t('Fakulte_A', KAM, 56, 18, 4); t('Fakulte_B', KAM, 34, 18, 3)
t('Hastane_A', KAM, 54, 24, 6); t('Hastane_B', KAM, 34, 20, 4); t('SaglikOcagi_A', KAM, 22, 14, 2)
t('ResmiDaire_A', KAM, 38, 16, 4); t('ResmiDaire_B', KAM, 24, 15, 3); t('Karakol_A', KAM, 22, 14, 2); t('Itfaiye_A', KAM, 34, 16, 2)
t('Cami_S', DIN, 12, 12); t('Cami_M', DIN, 20, 20); t('Cami_L', DIN, 30, 30); t('Kilise_A', DIN, 12, 20)
for v in 'AB': t(f'Atolye_{v}', SAN, 20, 14); t(f'Depo_{v}', SAN, 40, 24); t(f'Fabrika_{v}', SAN, 60, 36, 2)
t('SanayiDukkan_A', SAN, 30, 14); t('Silo_A', SAN, 14, 14)
for v in 'AB': t(f'HarputEvi_{v}', TAR, 11, 9, 2)
t('Kumbet_A', TAR, 9, 9)
t('SporSalonu_A', SPO, 46, 30, 2); t('HaliSaha_A', SPO, 40, 22); t('FutbolSahasi_A', SPO, 100, 64); t('BasketSahasi_A', SPO, 28, 15); t('OyunParki_A', SPO, 16, 12)
t('OtobusDuragi_A', ULA, 4.5, 1.8)
t('EnerjiDiregi_A', ALT, 8, 8); t('GunesPaneli_A', ALT, 24, 4); t('Trafo_A', ALT, 5, 4); t('RadyoKulesi_A', ALT, 6, 6); t('SuDeposu_A', ALT, 12, 12)
for a in ('Cinar', 'Kavak', 'Cam', 'Meyve', 'Cali'):
    for v in 'AB': t(f'{a}_{v}', DOG, 6, 6)
t('Kaya_A', DOG, 4, 4); t('Kaya_B', DOG, 6, 5)
t('SokakLambasi_A', SOK, 2, .4); t('TrafikLambasi_A', SOK, 1, 1); t('Bank_A', SOK, 1.8, .6)
for v in 'ABCD': t(f'Araba_{v}', SOK, 4.3, 1.8)
t('Minibus_A', SOK, 6, 2.1); t('Otobus_A', SOK, 12, 2.5); t('Kamyon_A', SOK, 8.5, 2.5)
# Gerçek planından tek tek modellenen simge yapılar: ad -> (kategori, E, N, kat)
SIMGE = {
 'AVM_Park23': (TIC, 515213, 4279700, 4), 'AVM_Elysium': (TIC, 516243, 4280260, 4), 'Belediye_Elazig': (KAM, 515735, 4279972, 7),
 'Valilik_Elazig': (KAM, 519455, 4280677, 5), 'Stadyum_Elazig': (SPO, 517145, 4280294, 3), 'Gar_Elazig': (ULA, 519345, 4279636, 2),
 'Otogar_Elazig': (ULA, 521300, 4279726, 2), 'SehirHastanesi_AnaBlok': (KAM, 523525, 4282560, 8), 'SehirHastanesi_YGAP': (KAM, 523825, 4282490, 6),
 'SehirHastanesi_BlokC': (KAM, 523485, 4282405, 6), 'FiratUni_Hastanesi': (KAM, 517880, 4281500, 7)}
