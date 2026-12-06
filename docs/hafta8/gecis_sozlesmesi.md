# Hafta 9'a geçiş sözleşmesi · İP2 → İP3

Bu belge bir gerçekleştirim planı ve kabul kontrolüdür. Maddeler Hafta 8'de çekirdeğe taşınıp doğrulanmış sayılmaz. Sayısal **referans** P0: q=4 ms, pencere 20 ms, tercih bütçesi 8 ms, yaş eşiği 20 ms. Tek CPU sınırı korunur. P0 kazanan veya nihai Linux ayarı değildir.

| Kod | İP2 referans kuralı | İP3'te gözlenebilir kabul kontrolü |
|---|---|---|
| G1 · Sınıf ve kapsam | Sınıf verilen girdinin parçası. Prototip yalnız deney için seçilen işleri kapsamalı. | Açıkça belirlenen test görevleri ile kapsam dışı görevleri ayrı izle. Kapsam dışı süreç için özel seçim veya bütçe kaydı bulunmamalı. İzin ve tanıyıcı yoksa politika etkinleşmemeli. |
| G2 · Hazır sırası | Yeni işler geliş zamanına göre alınır; eşit model zamanında kimlik, eşit yaşta bilet. Eski iş yeniden girince yaşı sıfırlanır. | Eşzamanlı olaylar için çekirdekte ölçülebilir bağlayıcı sıra kaydet. Kuyruğa giren görevin tek üyeliği, yeniden girişte yeni zaman/bilet ve deterministik eşitlik kontrol edilmeli. Gerçek olaylar mutlak 1 ms model adımları gibi yorumlanmamalı. |
| G3 · Pencere | Monoton zaman referansında 20 ms sabit pencere, bütçe sonraki pencereye devretmez. | Pencere sınırı ve sıçrayan pencere için yeni sayaç, pencere dizini ve önce/sonra değerleri kaydedilmeli. Bölünen bir CPU diliminin hangi pencereye ne kadar yazıldığı sınanmalı. |
| G4 · Bütçe | Yalnız etkileşimli işin CPU süresi sayacı azaltır. Bekleme ve arka plan süreleri sayılmaz. | Olay kayıtlarında ölçülen çalışmayı monoton CPU süresiyle hesapla, saturasyonla sıfırda durdur. Ölçümde CPU ve duvar zamanını iki ayrı alan olarak tut. |
| G5 · Öncelik / istisnalar | Seçimde yaşlandırma, sonra bütçeye bağlı sınıf, sonra FIFO. Hazır arka plan yokken etkileşimli iş sıfır bütçede ilerler. | Sıfır sayaçta yalnız etkileşimli iş; sıfır sayaçta karma hazır sıra; yaşlı işin bütçeyi geçersiz kılması için üç ayrı durum kaydı oluştur. |
| G6 · Yeniden seçim | Bitiş ve dilim sonu yeni seçim doğurur. Etkileşimli iş, hazır arka plan varken bütçe bitince yeniden değerlendirilir. Yaş eşiği ve yenileme tek başına kesmez. | Gerçek kesme kabiliyeti ve olay sırasını belgeleyip modelden sapmaları açık yaz. Bir nedenin görülmesi fiziksel kesme zamanının modelle birebir tuttuğunu göstermez. |
| G7 · Yaşam döngüsü | Sonlu modelde bitişte iş kuyruktan çıkar; çalıştırılan süre girdideki CPU talebiyle tutarlı. | Sonlanmış/ayrılmış test görevine tekrar seçim yapılmadığını, sayaç taşması olmadığını, ayrılma/hata durumunun kayıt verdiğini doğrula. |
| G8 · Yükleme ve geri dönüş | Model bu davranışı sağlayamaz. | Yalnız geri yüklenebilir izole konukta sürüm, araç, izin, kapsam ve politika kimliğini önce kanıtla. Yükleme başarısızsa performans deneyi başlatma. Kaldırma sonrası varsayılanı ve kalan kayıtları yeniden denetle. |

### Kanıt zinciri ve olumsuz durumlar

1. Önce modelde sabitlenen girdi ve izin koşulları not edilir; prototip ile model kararları aynı kavramları taşıyan alanlarla eşlenir (görev kimliği, sınıf, olay, pencere, neden, CPU zamanı, hazır zamanı).
2. Kısa görev, uzun görev, erken çıkış ve kapsam dışı görev denetimleri ayrı yürütülür. Eksik yetki/BTF/araç, uygun olmayan çekirdek veya sayaç tutarsızlığı duvar saati performans verisi toplamadan **blokaj** olarak kaydedilir.
3. Yüklenme, kontrollü görev yürütme ve geri dönüş kanıtları birbirinden bağımsız tutulur. Tek başına derleme, yükleme veya model yeniden oynatımı bir Linux A/B sonucu değildir.
4. Net bir uçtan uca olay eşlemesi ve kurtarma kanıtı olmadan gerçek gecikme karşılaştırmasına geçilmez. P4 veya P10 olumlu tekil sonuç nedeniyle P0 yerine geçirilmez; ayar seçimi sonraki kontrollü pilotun konusudur.
