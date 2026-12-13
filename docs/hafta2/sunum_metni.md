# Hafta 02: Sunum metni

**C prototipi ve Linux başlangıç ölçümü**

Kullanıcı alanındaki zamanlama kararları ile gerçek Linux ölçümünün kanıtları ayrı değerlendirildi

[Sunum](Kernel_CPU_Hafta_02_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_02_Akademik_Rapor.pdf)

## Slayt 02: İki deney katmanı farklı soruları yanıtlıyor

Hafta 2’de zamanlama fikri çalışan C modeline ve gerçek süreç ölçüm düzeneğine dönüştü.

- **Model:** Aynı görev kümesinde Round Robin ve sınırlı tercih yaklaşımı karşılaştırıldı.
- **Linux ölçümü:** Yalnızca varsayılan SCHED_OTHER ile işçisiz ve iki işçili koşullar ölçüldü. Özel politika yüklenmedi.

Modeldeki RR, Linux’un varsayılan adil zamanlayıcısının taklidi değildir.

[Slaytın kaynağı](../../docs/hafta2/README.md)

## Slayt 03: C modeli seçim kararlarını yürütüyor

Tek CPU ve 1 ms model adımı, görevlerin CPU ihtiyacını ve beklemesini izlenebilir kılar.

- **Veri girişi:** CSV, görev kimliğini, geliş anını, CPU talebini ve verilen sınıfı belirtir.
- **Çıktılar:** Görev başına ilk çalışma ve tamamlanma zamanı; sonuçta bekleme ve son bitiş hesaplanır.

I/O, uyku/uyanma, CPU göçü ve bağlam değiştirme maliyeti model dışında tutuldu.

[Slaytın kaynağı](../../docs/hafta2/uygulama.md)

## Slayt 04: Bütçe bir seçim kuralıdır

İlk ayar: 4 ms zaman dilimi, 20 ms pencere, 8 ms tercih bütçesi ve 20 ms yaşlandırma eşiği.

- **Yaşlandırma:** Seçim anında yeterince beklemiş bir görev, iki sınıftan da olsa öne alınabilir.
- **Bütçe ve sıra:** Yaşlandırma devrede değilken bütçeye göre sınıf, ardından kuyruk sırası değerlendirilir. Yalnız kısa işler hazır olduğunda sıfır bütçeyle de ilerleyebilirler.

Tercih bütçesi kesin bir CPU kotası değildir.

[Slaytın kaynağı](../../docs/hafta2/uygulama.md)

## Slayt 05: Üç iş yükü farklı davranışları yokluyor

Her yük iki politikayla çalıştırıldı: toplam altı deterministik model koşusu.

- **Yalnız arka plan:** Üç adet 120 ms iş; sınıf tercihi olmayan kontrol koşulu.
- **Karma ve yoğun:** Karma yük kısa 2 ms işler içerir; yoğun yükte etkileşimli görevlerin CPU talebi 20 ms’ye çıkar ve varışlar sıklaşır.

Görev sayısı, talep ve varış sıklığı değişince aynı politika farklı sonuç verebilir.

[Slaytın kaynağı](../../docs/hafta2/README.md)

## Slayt 06: İlk yanıt ve toplam bekleme ayrılmalı

İlk yanıt, görevin gelişinden ilk kez CPU almasına kadar geçen süredir.

- **Toplam hazır bekleme:** Tek patlamalı I/O’suz modelde dönüş süresinden CPU ihtiyacı çıkarılır. İlk seçimden sonraki beklemeler dahildir.
- **Son bitiş:** Son görevin tamamlanmasına kadar geçen süredir. Aynı son bitiş, görevlerin aynı sırada ya da aynı gecikmeyle tamamlandığını göstermez.

Ölçütleri birlikte göstermek, bir görev grubu için elde edilen iyileşmenin maliyetini görünür kılar.

[Slaytın kaynağı](../../docs/hafta2/deney_sonuclari.md)

## Slayt 07: Karma yükte kısa işler daha erken başladı

Karma model yükünde etkileşimli ilk yanıtın ortalaması 11’den 3 model ms’ye indi.

- **Yükün niteliği:** Kısa işlerin 2 ms CPU talebi tek çalışmada tamamlandığı için bu yükte ilk yanıt ve toplam hazır bekleme ortalaması aynı değerdedir.
- **Bitiş:** Her iki politikada arka plan dönüş ortalaması 372 ve iş kümesinin son bitişi 376 model ms’dir.

Bu kazanç, yalnız incelenen karma model örneği için geçerlidir.

[Slaytın kaynağı](../../experiments/hafta2/2026-11-05/summary.json)

## Slayt 08: Yoğun yükte erken başlangıç beklemeyi çözmedi

Yoğun etkileşimli modelde ortalama ilk yanıt 31,33’ten 19,33 model ms’ye düştü.

- **Karşı maliyet:** Etkileşimli işler ilk kez CPU’ya daha erken erişse de parçalı yürütme sırasında yeniden bekledi. Ortalama toplam bekleme 252,67’den 303,83’e çıktı.
- **Arka plan:** Bu kontrollü görev kümesinde arka plan ortalama dönüşü 476, son bitiş 480 model ms olarak kaldı.

İlk yanıtı iyileştirip toplam beklemeyi kötüleştirmek mümkün.

[Slaytın kaynağı](../../experiments/hafta2/2026-11-05/summary.json)

## Slayt 09: Varsayılan Linux’ta yük farkı ölçüldü

Aynı CPU’ya sabitlenen ana süreç ve işçilerle üç kez iki koşul denendi. Her koşuda 40 kısa iş ölçüldü.

- **Ölçüm:** Planlanan uyanma ile sürecin gerçekten çalışıp zamanı okuması arasındaki gecikme kaydedildi. Altı koşuda toplam 240 gözlem vardır.
- **Bulgular:** İşçisiz koşulda P95 0,129–0,289 ms, iki işçiyle 2,772–2,969 ms aralığındaydı. Her değer kendi 40 örneğine aittir.

Sabit koşul sırası ve ortak makine etkileri nedeniyle bu karşılaştırma, özel politikanın kazancı değildir.

[Slaytın kaynağı](../../experiments/hafta2/2026-11-05/summary.json)

## Slayt 10: Linux ölçümünün zaman bütçeleri

Bulut ölçümünde bir kısa iş periyodu 20 ms; kısa işin hedefi 500 µs süreç CPU zamanıdır.

- **Ayırma:** Her arka plan işçisi kendi 800 ms CPU hedefine kadar çalışır; ölçülen duvar zamanı aynı kavram değildir.
- **Analiz birimi:** Her biri 40 gözlemli altı koşu, toplam 240 iş kaydı üretir. Altı yüzdelik ayrı ayrı hesaplanır.

Zaman hedefi, uyanma gecikmesi ve işçinin duvar saati ayrı alanlardır.

[Slaytın kaynağı](../../docs/hafta2/deney_sonuclari.md)

## Slayt 11: P95 yük farkı üç tekrarda görünür

Aşağıdaki altı değer stok Linux koşularının ayrı ayrı P95’idir; ilk yanıt modeli değildir.

- **İşçisiz:** Üç koşuda 0,289; 0,129 ve 0,166 ms. Koşu içindeki 40 gözleme dayanır.
- **İki işçi:** Üç koşuda 2,821; 2,969 ve 2,772 ms. Sıra her çiftte 0 sonra 2 işçidir.

Tekrarlanan ayrım düzeneği gerekçelendirir; sabit sıra nedeniyle nedensellik ölçüsü değildir.

[Slaytın kaynağı](../../experiments/hafta2/2026-11-05/summary.json)

## Slayt 12: Model ve ölçüm dosyaları aynı şekilde tekrarlanmaz

Aynı deterministik model girdisinde karşılaştırılabilir çıktı beklenir; sistem zamanlamasında doğal oynaklık vardır.

- **Model denetimi:** Görev sayısı, CPU muhasebesi, başlangıç ve bitiş tutarlılığı kontrol edilir.
- **Linux denetimi:** Ortam ve koşu parametreleri kayıtla karşılaştırılır. Başka makinenin aynı gecikmeyi vermesi beklenmez.

Yeniden koşmak ile arşivdeki dosya bütünlüğünü sınamak farklı işlemlerdir.

[Slaytın kaynağı](../../experiments/hafta2/2026-11-05/README.md)

## Slayt 13: İkinci haftanın 13 testi geçti

Testler bilinen RR takvimini, tercih ve yaşlandırmayı, geçersiz girdileri ve Linux süreç ölçümünü kapsadı.

- **Muhasebe:** 20 sabit tohumlu iş yükü iki politikayla yürütüldü; bütün işlerin tamamlandığı ve CPU sürelerinin girdiyle tutarlı olduğu kontrol edildi.
- **Kanıt zinciri:** Altı model CSV’si, altı Linux JSON’u, test günlüğü, ortam ve SHA-256 listesi saklandı. Yerel WSL kaydı bulut arşivinden ayrıdır.

Test geçişi kural ve ölçüm düzeneğini destekler; özel çekirdek politikası henüz denenmemişti.

[Slaytın kaynağı](../../experiments/hafta2/2026-11-05/tests.txt)

## Slayt 14: Sonraki adım karar izini açmak

Kural prototipi çalışıyor, ancak görev sonuçları tek başına her seçim anını açıklamıyor.

- **İzlenebilirlik:** Bir sonraki aşamada görev, karar gerekçesi ve bütçe hareketi ayrı zaman çizelgesinde tutulacak.
- **Açık iş:** Destekli çekirdek, izole konuk, yükleme–geri dönüş ve kontrollü Linux karşılaştırması henüz yapılan işler değil.

Hafta 2 çıktısı: ölçülebilen C prototipi ve gerçek Linux için başlangıç çizgisi.

[Slaytın kaynağı](../../docs/hafta2/README.md)

## Slayt 15: Kanıt, kapsam ve yeniden üretim

C modeli ve ayrı stok Linux ölçümü

- **Doğrulanan:** C prototipi, Round Robin referansı, kısa iş gözlemleri ve 13 tarihsel test.
- **Sınır:** Stok Linux verisi özel zamanlayıcı performansı değildir.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta2/README.md)
