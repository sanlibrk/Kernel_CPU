# Hafta 06: Sunum metni

**Zamanlama modelinin sınır denetimi**

2.592 temel olgu, 9.216 C çağrısı ve yanlış genellemeleri çürüten dört küçük yürütüm izi

[Sunum](Kernel_CPU_Hafta_06_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_06_Akademik_Rapor.pdf)

## Slayt 02: Örnek seçmek yerine sonlu uzayı taradık

Beşinci haftanın karar doğrulaması bu hafta sınır denetimiyle tamamlandı.

- **Soru:** Kısa iki-görev olgularında iş muhasebesi ve bekleme ilişkileri tutarlı mı? Bütçe, yaş eşiği ve yeniden seçime dair hangi kesin ifadeler yanlış?
- **Kapsam:** Tek CPU, tam sayı model adımları, iki görev sınıfı ve dört profil. Ev sahibi Linux yalnız yürütme ortamıdır.

Sonuçlar tanımlı model evrenine aittir; gerçek Linux gecikmesi değildir.

[Slaytın kaynağı](../../docs/hafta6/README.md)

## Slayt 03: 18 görev tanımı, 324 sıralı çift

Bir görev; geliş, CPU talebi ve sınıftan oluşur. Kimlikler 1 ve 2 olarak sabittir.

- **Girdi alanı:** Geliş 0–2, CPU talebi 1–3 model ms, sınıf etkileşimli veya arka plan. İki kimliğe aynı kayıt atanabilir.
- **Çarpım:** 18² çift × 4 profil × 2 politika = 2.592 temel olgu. Dört profil tüm olası ayarların çarpımı değildir.

Eşzamanlı geliş ve aynı sınıf koşulları taramaya dahildir.

[Slaytın kaynağı](../../experiments/hafta6/2026-12-06-model/manifest.json)

## Slayt 04: Hazır iş varsa model CPU'su boş kalmaz

İz doğrulayıcısı her adımda kalan toplam işi ve görev kredilerini yeniden kurar.

- **İş zarfı:** Ara ana kadar gelen CPU talebinden işlenen slotlar çıkarılır. Sonuç pozitifse slot dolu; sıfırsa boş olmalıdır.
- **Görev kredisi:** Seçilen görev gelmiş ve kalan CPU talebi pozitif olmalıdır. İlk slot ve son slotun sağ sınırı, görev ölçülerini yeniden üretir.

Özet gecikme değerleri tek başına doğruluk kanıtı kabul edilmedi.

[Slaytın kaynağı](../../scripts/run_week6_model.py)

## Slayt 05: Girdi dönüşümleri sonucu denetler

İki koşunun birebir tekil sonucu değil, aralarında beklenen ilişki sınanır.

- **Satırları ters çevir:** İş tanımları ve kimlikleri aynı kalır; karar izi ve görev özetleri değişmemelidir. Eşit gelişte kimlik kuralı korunur.
- **Tam pencere kadar kaydır:** Başa W boş slot eklenir. Eski iz W kadar ötelenir, ilk yanıt ve bekleme değişmez. Rastgele faz kayması bu kuralın dışında.

İlişkisel test aynı kusurun iki koşuda birden görünmesini tek başına yakalayamaz.

[Slaytın kaynağı](../../docs/hafta6/teknik_rapor.md)

## Slayt 06: 9.216 çağrı, 2.592 temel olgu

Temel koşularla dönüşüm ve analitik denetimlerin paydaları ayrıdır.

- **Dağılım:** 2.592 temel, 5.184 sıra ve öteleme dönüşümü, 1.296 RR bağımsızlığı ve 144 tek-görev çağrısı.
- **RR ve tek görev:** Sabit dilimli RR, pencere/bütçe/yaş parametrelerinden bağımsız seçim üretir. Tek iş geldiğinde kesintisiz çalışır ve beklemesi sıfırdır.

Bu sayılar ayrı C yürütümleri; birbirinden bağımsız gerçek ölçüm tekrarı değil.

[Slaytın kaynağı](../../experiments/hafta6/2026-12-06-model/manifest.json)

## Slayt 07: Sıfır bütçe yürütmeyi yasaklamaz

İki kısa etkileşimli görev t=0'da gelir; P1 alışılmış pencere hesabını kullanır.

- **İz:** İlk görev t=0'da bir slot çalışıp bütçeyi tüketir. Görev 2, sayaç sıfırken t=1'de yaşlandırma nedeniyle yine seçilir.
- **Kapsam:** Bu tanıkta hazır arka plan da yoktur. Bütçe kullanım alanı olan bir tercih muhasebesidir, mutlak CPU kotası değildir.

Bir olgudaki davranış tüm işlere sınırsız hizmet verilmesi anlamına gelmez.

[Slaytın kaynağı](../../experiments/hafta6/2026-12-06-model/witnesses.json)

## Slayt 08: Yaş eşiği ilk yanıtın üst sınırı değildir

P3'te yaşlandırma eşiği 2, zaman dilimi 3 model ms'dir.

- **İz:** Aynı anda gelen iki arka plan işinden ilki 3 slot çalışır. İkinci iş t=2'de eşiğe ulaşır, ama ilk kez t=3'te seçilir.
- **Neden:** Eşik yalnız yeni seçim anında değerlendirilir. Yürüyen dilim eşik aşıldığı anda kesilmez.

İlk yanıt 3 model ms > 2 model ms; iddia doğrudan çürütüldü.

[Slaytın kaynağı](../../experiments/hafta6/2026-12-06-model/witnesses.json)

## Slayt 09: Geliş ve pencere yenilemesi kesmeyi zorlamaz

İki ayrı P2 tanığı, olay ile yeniden seçimin aynı şey olmadığını gösterir.

- **Yeni geliş:** İlk iş t=0'da başlar. İkinci iş t=1'de gelir; ilk işin dilimi bitmediği için karar continue olur.
- **Pencere yenilemesi:** Görev 2 t=2'de seçilir. t=3'te reset=1 görülür, fakat dispatched=0; mevcut çalışma sürer.

Başka koşullarda bu olaylar yeniden seçime denk gelebilir; reddedilen ifade “her zaman”dır.

[Slaytın kaynağı](../../experiments/hafta6/2026-12-06-model/witnesses.json)

## Slayt 10: Dört genelleme için karşı örnek bulundu

Her sütunun paydası aynı 1.296 etkileşimli politika temel olgusudur.

- **Sayaçlar:** Katı kota iddiası 388; yaş üst sınırı 30; anında geliş kesmesi 300; her yenilemede seçim 440 olguda çürütüldü.
- **Yorum:** Aynı olgu birden fazla iddiayı çürütebilir. Sayılar birbirine eklenerek toplam hata veya olasılık elde edilemez.

Tanıklar modelin kusurları değil, model hakkında yanlış çıkarımların sınırlarıdır.

[Slaytın kaynağı](../../experiments/hafta6/2026-12-06-model/cases.csv)

## Slayt 11: Toplam süre tek başına yeterli bir kontrol değildir

Aynı bitiş saati, yanlış görevin seçildiğini veya hazır iş varken oluşan boşluğu gizleyebilir.

- **İş zarfı:** Her adımda gelen talebi ekle, dolu slotu çıkar ve hazır talep varken boşluk bulunmadığını denetle.
- **Görev hesabı:** Her görev için yürütülen slotları, ilk yanıtı, bitişi ve beklemeyi izden yeniden türet; özetle karşılaştır.

Toplam CPU talebi ile görev başına geçerli ilerleme farklı kontrollerdir.

[Slaytın kaynağı](../../scripts/run_week6_model.py)

## Slayt 12: RR için hangi alan eşit olmalı?

Kuantum sabitken pencere, bütçe ve yaş parametreleri RR'nin seçimini değiştirmemelidir.

- **Davranış alanı:** Seçilen görev, neden, seçim bayrağı, kalan iş ve hazır bekleme eşitlik kapsamındadır.
- **Gözlem alanı:** Bütçe ve pencere sütunları farklı ayarların sayaçlarını taşıyabilir; bunların eşitliği istenmez.

Tüm CSV'yi koşulsuz eşitlemek, geçerli araç çıktısını hata diye reddedebilir.

[Slaytın kaynağı](../../scripts/run_week6_model.py)

## Slayt 13: Tanıkları yeniden kurmak arşive bakmaktan fazlasıdır

Arşiv 9.216 tam izi tutmaz; olgu özeti ve dört tam tanığı tutar.

- **Arşiv kontrolü:** Dosya karması yayımlanan öğelerin değişmediğini sınar. Yeni deneyde kod ve tanımlar aynı tutulur.
- **Yeniden üretim:** Olgu CSV'si ve tanık JSON'u içerik olarak eşleşir; zamanı içeren manifestin birebir eşleşmesi beklenmez.

Kaydı okumak, deneyin yeniden yürütülmesi değildir.

[Slaytın kaynağı](../../experiments/hafta6/2026-12-06-model/replay.txt)

## Slayt 14: Yanlış izlerin reddi de sınandı

Yedi yeni Hafta 6 kontrolü, denetleyicinin geçersiz girdileri kabul etmemesini sınar.

- **Kontrollü bozulmalar:** Hazır iş varken boş slot, yanlış bütçe, uydurulmuş gecikme ve yanlış pencere numarası ayrı ayrı reddedilir.
- **Tekrar:** Arşivde 56 test geçti. Doğrulamalı yeniden koşuda olgu CSV'si ve tanıklar bayt düzeyinde eşleşti; zamanlı manifestin eşitliği aranmadı.

Arşiv 9.216 tam izi saklamaz; özet, dört tam tanık ve yeniden koşma yolu bulunur.

[Slaytın kaynağı](../../tests/test_week6_model.py)

## Slayt 15: Çekirdeğe aktarılacak sözleşme netleşti

Seçim noktasındaki davranış, ispatlanmamış mutlak garantilerden ayrıldı.

- **Referans:** İş muhasebesi, dolu CPU kuralı, yeniden seçim tetikleri ve istisnalar sonraki aşamada karşılaştırılabilir.
- **Sınır ve devam:** I/O uyanması, CPU göçü, sonsuz geliş ve gerçek çekirdek zamanlaması modelde yoktur. Sonraki hafta genelleme farklı yük ailelerinde sınanır.

Küçük model evreninde doğrulama, Linux performansı veya evrensel açlık garantisi değildir.

[Slaytın kaynağı](../../docs/hafta6/README.md)

## Slayt 16: Kanıt, kapsam ve yeniden üretim

Sonlu C model evreni

- **Doğrulanan:** 9.216 çağrılık sınır araştırması ve dört varsayım için karşı örnek.
- **Sınır:** Gerçek çekirdek gecikmesi, üretim yükü, SMP ve sınırsız garantiler dışarıda.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta6/README.md)
