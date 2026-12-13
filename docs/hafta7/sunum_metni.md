# Hafta 7 — Sunum metni

**Gecikme Odaklı CPU Zamanlama · Burak Şanlı · 6 Aralık 2026 UTC**

[14 slaytlık sunum](Kernel_CPU_Hafta_07_Guncel_Sunum.pdf#page=13) · [Teknik rapor](teknik_rapor.md)

## Slayt 1 — Gecikme Odaklı CPU Zamanlama

Hocam, bu hafta parametre seçiminde tek bir iyi sonuca bakmak yerine, farklı yüklerde bir ayarın neyi iyileştirip neyi bozduğunu ölçtüm. Üç yeni ailenin kalibrasyon ve sınama girdilerini ayırdım. Sonuç olumsuz: belirlediğim üç sınırı birlikte sağlayan yeni bir ayar çıkmadı. Denetim için ham model izleri ve karar hesaplaması depoda.

## Slayt 2 — İyi görünen bir parametre yeni yükte de çalışır mı?

İkinci iş paketinin amacı model kurallarının geçerli olduğu koşulları ve sınırları belirlemekti. Buradaki araştırma sorusu, ilk yanıt düşerken arka plan beklemesinin ve kısa işlerin sonraki beklemelerinin korunup korunmadığı. Önceki haftaları yeniden saymıyorum. Bu çalışma, modeldeki çağrıların gerçek Linux gecikmesine dönüşeceğini ileri sürmüyor.

## Slayt 3 — Altı girdi kullanım amaçlarına göre ayrıldı

Bir ailede gelişler düzenli bir periyot çevresinde oynuyor. Bir ailede kısa işler dalgalar hâlinde. Son ailede uzun işlerin gelişleri ve boyutları değişiyor. Her ailenin kalibrasyon ve sınama dosyası farklı. Örneğin dalga ailesinde kalibrasyonda 24 kısa iş, ayrılmış sınamada 30 kısa iş var ve dalgaların zamanı değişiyor. Bunlar altı deterministik, sentetik girdi; geniş bir rastgele saha örneği değil.

## Slayt 4 — 84 model koşusu aynı kuantumla eşleştirildi

Önerideki P0–P6 taramasını aynen korudum. Dört yeni ayarda iki parametrenin belirli birleşimlerini sınadım. Özel politika q=2 ise kıyas RR2, q=4 ise RR4, q=8 ise RR8. Altı girdi ve her girdide on dört ayar toplam seksen dört koşu. Yeni aday seçimini yalnız q=4 ayarlarıyla sınırladım; diğer dilimler ayrı hassasiyet verisi olarak duruyor.

## Slayt 5 — Hız, yeniden kuyruklanma ve arka plan ayrı eksenler

İlk yanıt P95'i, kısa işin ilk CPU adımını ne zaman aldığına bakıyor. Toplam bekleme, ilk adımdan sonra tekrar kuyruğa dönmeyi de içeriyor. Arka planı, tek bir işin en uzun kesintisiz hazır beklemesiyle denetliyorum. Bu ölçüt gerçek bir Linux işçisinin çıktı üretemediği aralıkla aynı şey değil. Üç değer de aynı zaman dilimli RR'den çıkarılmış farklar; negatif, daha kısa süre demek.

## Slayt 6 — Kalibrasyon kuralı sonuçlara bakılmadan sabitlendi

İlk yanıt ve toplam beklemeyi hiçbir kalibrasyon yükünde artırmama şartı koydum. Arka planın en uzun hazır beklemesinde en çok iki model milisaniyesi ek süreye izin verdim. En kötü hücre kuralı, iyi bir yük ortalamasının başka yükteki zararı saklamasını önlüyor. Pareto listesi ayarlar arası ödünleşimi gösteriyor, fakat tek başına kabul kararı değil. Aynı kuralın sınama verisi değiştiğinde başka aday üretmediğini test ettim.

## Slayt 7 — Arşiv her kararı yeniden hesaplayabiliyor

84 görev listesi ile 84 karar izi ayrı dosyalar. Önce CPU talebinin izde gerçekten çalışıldığı kadar olup olmadığını denetledim. Ayrı Python hesabı açık hazır kuyruktan seçim nedenini ve bekleme süresini yeniden üretiyor. Sonra aynı dilimdeki RR farklarını ve aday kararını arşivden tekrar hesaplatıyorum. Beş ek test ile depo toplamı 54.

## Slayt 8 — Kalibrasyonda hiçbir ayar üç koşulu da sağlamadı

Her sütun, aynı ayar için üç yükteki en kötü değeri gösteriyor. Sütunların tepe değerleri farklı girdilerden gelebilir. P4 arka plan sınırında kalıyor ama toplam beklemeyi artırıyor. P9 en uzun arka plan beklemesini azaltıyor, kısa işlerin toplam beklemesini ise belirgin uzatıyor. P10 iki kısa iş sütununda da iyi, ancak üçüncü sütunda kırmızı. Bir eksene ağırlık verip sonucu zorlamadım.

## Slayt 9 — P10 kısa işleri hızlandırdı, arka plan sınırını aştı

P10 için en kötü ilk yanıt farkı eksi yedi, toplam bekleme farkı eksi 2,458 model milisaniyesi. Ancak düzensiz periyot girdisinde arka planın en uzun beklemesi 24'ten 31'e çıkıyor. Yedi milisaniye ek süre, önceden koyduğum iki milisaniye sınırını aşıyor. Bu nedenle P10'un belirli bir eksende güçlü olduğunu yazdım, yeni aday olarak seçmedim.

## Slayt 10 — 31 ms bekleme tek bir model işinde izlenebiliyor

Düzensiz periyottaki P10 izinde arka plan görevi 4, t=111'de yeniden hazır. t=136'da sayaç sıfır olduğu için görev 1 çalışıyor. t=140'taki yenilemeyle kısa görev 117 seçiliyor. t=142'de 4 numaralı görev seçim alıyor, gerekçe FIFO. 31 milisaniye, 40 milisaniye yaş eşiğinden küçük. RR4'te aynı görevin en uzun beklemesi farklı zaman aralığında 24 milisaniye. Bu, kontrolle aynı zaman damgasında karşılaştırma değil; aynı girdide görev beklemeleri karşılaştırması.

## Slayt 11 — Ayrılmış sınamada P0 yalnız referans olarak kaldı

Aday çıkmadığından ayrılmış sınamada başlangıç ayarı P0'ı gösteriyorum. Bu grafik bir kazananın performans grafiği değil. Düzensiz yükte toplam bekleme düşüyor; dalga yükünde aynı metrik yaklaşık on beş milisaniye artıyor. İlk yanıt P95 ise her üç örnekte aşağıda. Sınama gözlemlerini kalibrasyon kararına geri uygulamadım.

## Slayt 12 — İlk yanıt kazancı toplam beklemeyi garanti etmiyor

Dalga yükü ayrılmış sınamasında RR4 ilk yanıt P95'i 53; P0 44. Toplam bekleme ortalaması ise 43,800'den 58,567'ye çıkıyor. Aynı politikada ilk CPU erişimi erkene çekilebilir ve iş daha sonra yeniden kuyruğa girebilir. Dolayısıyla biri diğerinin yerine raporlanamaz.

## Slayt 13 — Bir sonraki adım girdileri genişletmek

Buradaki altı girdi doygun olduğundan bir sonraki adım daha seyrek ve saf arka plan yüklerini ayrı çalıştırmak. Geliş fazlarını artırarak bir ayarın tek bir zaman çizelgesine bağımlı olup olmadığını incelemek gerekiyor. Linux karşılaştırması ise ayrı: uygun çekirdek, güvenli kapsam ve gerçek A/B tasarımı olmadan modeldeki değerleri Linux'a atfetmiyorum.

## Slayt 14 — Sonuç: yeni aday yok, nedenleri arşivde

84 koşuda kodun öngörülen kurallarla nasıl çalıştığını ve nerede iyi, nerede yetersiz kaldığını belgeledim. Yeni aday çıkmadı ve bu seçim kuralı için geçerli bir sonuç. Canlı gösterimde arşiv doğrulamasını çalıştırıp önce karar tablosunu, sonra P10'un 31 milisaniyelik beklemesine giden izi açabilirim.
