# Hafta 6 | Sunum ve konuşmacı notları

**Harran Üniversitesi, Bilgisayar Mühendisliği • Burak Şanlı, 210504018 • Danışman: Prof. Dr. Dursun Akaslan**

## 01. Zamanlama modelinin sınır denetimi
> İP 2: Sonlu model doğrulaması
> CPU zamanlama modeli | 6 Aralık 2026 UTC
> Burak Şanlı (210504018)
> Harran Üniversitesi • Bilgisayar Mühendisliği
> Danışman: Prof. Dr. Dursun Akaslan

**Anlatım:** Mevcut C modelini değiştirmeden, küçük bir iş uzayında kuralları ve kuralların kapsamadığı durumları yürütülebilir gözlemlerle inceleyeceğim.

## 02. İki tamamlayıcı araştırma sorusu
> İş paketi ve yöntem
> Hangi model sözleşmeleri girdi dönüşümlerinden etkilenmiyor?
> Hangi daha güçlü yorumların karşı örneği var?
> Hafta 5 kararları ayrı kuyruk yürütümüyle kontrol etmişti.
> Hafta 6 ilişkisel denetim ve analitik iş zarfına odaklandı.

**Anlatım:** İP 2'nin katkısı kural ve istisnaları kesin ifade etmek. İkinci bir zamanlayıcı yazmak yerine aynı programda değişmemesi gereken ilişkileri denedim. Ayrı analitik iş zarfı, iki yanlış sonucun birbirine eşit çıkması riskini azaltır.

## 03. Sonlu girdi uzayında 324 görev çifti
> Tam taramanın sınırları
> Görev başına 3 geliş × 3 işlem talebi × 2 sınıf = 18 ayar
> İki ayrı kimlik için 18² = 324 sıralı çift
> Dört geçerli profil × iki politika = 2.592 temel yürütüm
> Eşzamanlı geliş ve eş sınıf da kapsama dahil.

**Anlatım:** Gelişler 0, 1 ve 2; işlem talepleri 1, 2 ve 3 model adımıdır. Dört seçili profil kullandım; “tam” ifadesi bu sınırların içindeki görevlere aittir. Tüm zamanlayıcı parametrelerine veya daha büyük yük uzayına kapsama atfedilemez.

## 04. İş zarfı karar sırasından bağımsız
> İş korunumu ve ölçütlerin yeniden hesabı
> Hazır iş varsa slot dolu olmalı.
> Yürüyen görev zamanında gelmiş olmalı ve kalan işi pozitif olmalı.
> İlk slot ile son slot +1, başlangıç ve bitişi verir.
> Yanıt = başlangıç − geliş; bekleme = bitiş − geliş − CPU talebi.

**Anlatım:** Denetleyici sırada hangi görevin öncelikli olması gerektiğini yeniden hesaplamaz. O adımda herhangi bir iş var mı ve yürütülen iş gerçekten geçerli mi diye kontrol eder. Böylece görev bazlı ölçütler modelin özetine güvenmeden izden çıkarılır.

## 05. CSV sırası ve hizalı öteleme korunuyor
> Dönüşümsel testler
> Görev satırlarını ters çevir: normalleştirilmiş görev çıktısı ve iz eşit.
> Tüm gelişlere pencere uzunluğu W ekle: başa W boş adım gelir.
> Sonraki iz W kadar geç, pencere indeksi bir artmış halde aynıdır.
> Pencereye hizalanmayan kaymalar için eşitlik ileri sürülmedi.

**Anlatım:** CSV konumu hazır kuyruk önceliği gibi davranmamalı. Bu nedenle aynı iki satırı yer değiştirdim. Zaman ötelemesinde global bütçe yenilenme fazını korumak önemlidir; yalnız tam pencere kadar kaydırma denendi.

## 06. RR için quantum sabit, gözlem alanları farklı
> Aynı politika altında parametre bağımsızlığı
> Pencere, bütçe ve yaşlandırma parametre grubunu değiştir.
> Quantum'u sabit tut; görev sırası ve seçim gerekçeleri eşit olmalı.
> Bütçe ve yenileme alanları gözlem katmanında değişebilir.
> Analitik tek görev: yanıt ve bekleme sıfır.

**Anlatım:** RR bu sayaçları izleyebilir ama seçime dahil etmez. Bu nedenle ham izleri tümden eşit istemedim; yalnız seçim semantiğini karşılaştırdım. Tek görev kontrolü ayrı bir kapalı-form örnek verir: görev gelişinden bitişine kadar kesintisiz çalışır.

## 07. 9.216 C yürütümü
> Temel, dönüşümsel ve analitik çağrılar
> 2.592 temel ikili olgu ve 5.184 ters sıra/öteleme çağrısı
> 1.296 ek RR parametre çağrısı ve 144 tek görev çağrısı
> Model doğrulama kontrollerinin tamamı geçti.
> Bu sayılar Linux ölçüm penceresi veya bağımsız istatistik örneği değildir.

**Anlatım:** Toplam, C programının çağrı sayısıdır. Temel iki görevli olgular profil ve politika ile birlikte sayılır. Bu çağrılar bir Linux gecikme deneyi veya 9.216 bağımsız istatistik gözlemi değildir.

## 08. Dört güçlü genellemenin karşı örneği var
> Her önerme için 1.296 etkileşimli temel olgu
> @karsi_ornekler.png
> Olgu türleri birbirinden ayrık değildir; sütunlar toplanmaz.

**Anlatım:** Bütçe için 388, yaşlandırma için 30, gelişte kesme için 300, pencere başında kesme için 440 olgu. Dört hipotez burada sınanan daha güçlü, yanlış yorumlardır. Sütunların toplamını model başarısızlığı diye okumuyoruz.

## 09. Yaşlandırma eşiği sert yanıt sınırı değil
> Küçük tanık: iki arka plan görevi, P3
> t=0: görev 1 seçilir; işlem ihtiyacı ve quantum 3.
> t=2: görev 2 için yaşlandırma eşiği 2'ye ulaşır.
> t=3: seçim sınırı, görev 2 aging nedeniyle çalışır.
> Görev 2'nin ilk yanıtı 3 model ms.

**Anlatım:** Yürüyen görevin dilimi t=2'de devam ediyor. Yaşlandırma hazır kuyruğa seçim yapılırken etkili. Eşik 2 olmasına rağmen ilk yanıt 3; bu tek örnek mutlak üst sınır iddiasını çürütür.

## 10. Sıfır bütçede etkileşimli görev çalışabiliyor
> Küçük tanık: iki etkileşimli görev, P1
> Pencere 2, bütçe 1, her görev 1 model ms.
> t=0: görev 1 tercih bütçesinin son birimini tüketir.
> t=1: görev 2 sıfır bütçeyle aging üzerinden seçilir.
> Bu iki slot aynı pencere içindedir.

**Anlatım:** Aynı pencerede 2 etkileşimli slot, 1 tercih bütçesini aşar. Tanıkta yaşlandırma ve hazır arka plan olmaması birlikte mevcuttur. Bütçe öncelik tercihine aittir, sonlu CPU kullanım kotası değildir.

## 11. Geliş ve pencere sıfırı tek başına kesmez
> Dört küçük tanığın tam slot sırası
> @tanik_izleri.png
> Geliş t=1 ve pencere sıfırı t=3 örneklerinde görev devam eder.

**Anlatım:** Üçüncü tanıkta t=1'de bir görev gelmesine rağmen mevcut dilim devam eder. Dördüncü tanıkta t=3'te global pencere yenilenmesine rağmen dispatched sıfırdır. Bir olay başka bir kesinti koşuluyla çakışabilir; örnekler zorunlu kesintiyi reddeder.

## 12. 56 test ve bayt düzeyinde yeniden üretim
> Denetleyiciye yanlış veri verildi
> Yedi yeni test, geçerli yürütüm ve kontrollü bozulmaları sınar.
> Sahte boş slot, hatalı bütçe ve uydurma gecikme reddedildi.
> Olgu tablosu ve dört tam tanık ikinci yürütümle bayt düzeyinde eşleşti.
> Tarihli arşiv SHA-256 ile kontrol edilebilir.

**Anlatım:** C modelinin izine bilerek yanlış alan ekleyerek denetleyicinin kontrolünü de doğruladım. Tekrar arşiv tablosu ve örnek izleri aynen üretti. Tarih ve ortam kaydı ayrı manifesttedir.

## 13. Bulguların genellenemediği koşullar
> İç ve dış geçerlilik
> İki kısa görev, tek CPU ve seçili dört profil.
> I/O, CPU göçü, gerçek bağlam değiştirme maliyeti modellenmedi.
> Bir dönüşümün iki tarafında bulunan aynı yanlışlık fark edilmeyebilir.
> Açlık, kazanç veya çekirdek davranışı garantisi yok.

**Anlatım:** Küçük örneklerin tam taranması büyük olası yüklerin ispatı değildir. Aynı yanlış sonucun iki tarafta da tekrarlanması olasıdır; iş korunumu, bağımsız metrik hesabı ve elde izlenebilen örnekler bu sınıra karşı birlikte kullanıldı.

## 14. Çekirdeğe taşınacak sözleşme netleşti
> Sonuç ve sonraki karar
> Muhasebe kuralları ile seçim koşullarını ayrı tut.
> Dört yanlış genellemenin tanıklarını regresyon referansı olarak koru.
> Daha geniş model yüklerine geçerken gecikme ve arka planı birlikte değerlendir.
> Projeye özgü çekirdek politikası bu hafta uygulanmadı.

**Anlatım:** Çekirdeğe taşıma kararı daha sonraki iş paketinde. Burada tanımlanan davranışı performans iddiasına dönüştürmeden, daha büyük model yükleri ve karar sınırları için referans olarak kullanabiliriz.
