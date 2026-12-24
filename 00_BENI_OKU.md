# Elazığ şehir modeli

13 × 8 km. Kuzeyde Harput, batıda Hilalkent ve Ataşehir, doğuda Şehir Hastanesi, güneyde ova. 1 birim = 1 metre.

## Nereden başlamalı

1. `02_blender/Elazig_Sehir.blend` dosyasını aç.
2. Blender "Allow Execution" sorarsa onayla. Sormazsa ve panel görünmezse: Scripting sekmesi > `sehircilik_panel.py` > Çalıştır.
3. 3B görünümde **N** tuşu > **Şehircilik** sekmesi.

İki .blend dosyasını birbirinden ayırma: şehir, modelleri `Yapi_Kutuphanesi.blend` dosyasından okur. Kütüphanede bir modeli değiştirirsen şehirdeki tüm kopyaları değişir.

## Klasörler

| Klasör | İçinde ne var |
|---|---|
| `01_veri` | Ham uydu, yükseklik ve harita verisi; işlenmiş ara dosyalar |
| `02_blender` | Çalışma dosyaları: şehir ve yapı kütüphanesi |
| `03_kutuphane` | Her yapı tipi ayrı GLB, kategori klasörlerinde; `katalog.json` |
| `04_oyun` | Oyun motoruna verilecekler: zemin parçaları, yollar, yerleşim listesi |
| `05_gorseller` | Önizleme görüntüleri |
| `06_araclar` | Üretim betikleri. Hepsini baştan üretmek: `PY=python ./uret.sh` (sahnede elle yaptıklarının üzerine yazar) |

## Sahne katmanları

- **ZEMIN**: tek parça arazi. Üzerinde hiçbir yapı yok.
- **YAPILAR**: kategori koleksiyonları. Her yapı ayrı nesne.
- **YOLLAR**: sokak, cadde, ana yol, kaldırım, demiryolu ayrı ayrı.
- **BITKI_ve_SOKAK**: ağaç, araç, lamba. Silmek için nesneyi seç, Tab, noktayı seç, X.
- **KALDIRILANLAR**: panelden kaldırdığın yapılar burada bekler.

## Panel

- **Yükselt / Alçalt / Düzleştir / Yumuşat**: seçili yapının, seçim yoksa 3B imlecin çevresindeki zemini değiştirir. Yapı, yol ve ağaçlar birlikte gelir.
- **Yapıları zemine oturt**: Sculpt ile elle oynadıktan sonra bas.
- **Dikey çarpan**: tüm araziyi abartır. 1 = gerçek ölçek.
- **Gerçek araziye dön**: ilk hale döner.
- **Kaldır / geri getir / tipini değiştir / imlece yapı ekle**.
- **Oyuna aktar**: `04_oyun` klasörünü sahnenin son haliyle yeniler.

## Kategoriler

| Kategori | İçerik | Tip | Haritada |
|---|---|---|---|
| 01_Konut | Ev, villa, apartman, yüksek blok, TOKİ, kulübe | 88 | 30327 |
| 02_Ticaret | AVM (Park 23, Elysium), dükkanlı apartman, iş hanı, otel, market, akaryakıt | 58 | 2366 |
| 03_Kamu | Valilik, Belediye, hastaneler, okul, fakülte, karakol, itfaiye | 17 | 426 |
| 04_Dini | Üç boy cami, kilise | 4 | 101 |
| 05_Sanayi | Fabrika, depo, atölye, sanayi dükkanı, silo | 8 | 1961 |
| 06_Tarihi | Harput Kalesi, Ulu Cami (eğri minare), Harput evi, kümbet | 5 | 405 |
| 07_Spor_Park | Stadyum, sahalar, spor salonu, oyun parkı | 6 | 49 |
| 08_Ulasim | Gar, otogar, durak, üst geçitler | 3 | 110 |
| 09_Altyapi | Enerji direği, güneş paneli, trafo, su deposu, verici | 5 | 56 |
| 10_Doga | Çınar, kavak, çam, meyve, çalı, kaya | 12 | nokta katmanı |
| 11_Sokak | Araç, otobüs, sokak lambası, bank, trafik ışığı | 10 | nokta katmanı |

## Oyun motoruna alma

- `zemin/zemin_XX_YY.glb`: 1 km'lik parçalar, içinde LOD0 (10 m), LOD1 (20 m), LOD2 (50 m).
- `zemin/yukseklik_16bit.png`: aynı arazi yükseklik haritası olarak. Ölçek bilgisi yanındaki JSON'da.
- `yerlesim/yapilar.json`: her yapının tipi, konumu, açısı, ölçeği. Bina kaldırmak = listeden o kaydı çizmemek.
- `yerlesim/bitki_arac_lamba.json`: `[x, y, z, açı, ölçek]`.
- Tüm yapılar tek malzeme ve tek palet dokusu kullanır; aynı tipler tek seferde (instancing) çizilebilir.
- JSON'da Z yukarıdır. Y'nin yukarı olduğu motorlarda konum `(x, z, -y)` olur.
- Z = 0, deniz seviyesinden 1000 m'dir.

## Ne gerçek, ne tahmin

- **Gerçek veri:** arazi yüksekliği, yolların yeri, bina izleri, simge yapıların yeri ve plan şekli, orman ve arazi renkleri.
- **Uydudan tamamlanan:** 5.608 bina. Haritada çizili değildi, çatı izi göründüğü için eklendi (`kaynak = uydu`).
- **Tahmin:** kat sayılarının çoğu, yapı kategorilerinin bir kısmı, cephe tasarımları, araçların yeri. Simge yapıların cepheleri fotoğraftan birebir değildir.
- Yükseklik verisi 30 m aralıklıdır; küçük şevler ve istinat duvarları görünmez. Yol, köprü ve bina altları oyun için tesviye edildi.
- Zemin yüzeyin şeklini ve rengini taşır; yeraltı kaya katmanları haritalanmadı. Harita kenarındaki tabaka çizgileri süstür.

## Kaynaklar (oyunda belirtilmesi gerekir)

- Yükseklik: Copernicus DEM GLO-30, © DLR e.V. 2010-2014 ve © Airbus Defence and Space GmbH 2014-2018, Avrupa Birliği ve ESA tarafından sağlanmıştır.
- Uydu görüntüsü: Copernicus Sentinel-2, 10 Temmuz 2026 (değiştirilmiş veri).
- Arazi örtüsü: ESA WorldCover 2021, CC BY 4.0.
- Bina yüksekliği: World Settlement Footprint 3D (WSF3D), © DLR, CC BY 4.0.
- İşletme verisindeki telefon, e-posta, web ve sosyal medya alanları silinmiştir.
- Bina ve yollar: © OpenStreetMap katkıcıları, Microsoft ML Buildings, Overture Maps (ODbL). Türetilmiş harita veritabanını dağıtırken ODbL'nin aynı lisansla paylaşım koşulu geçerlidir.
