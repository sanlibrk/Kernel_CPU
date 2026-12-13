# Hafta 01: Sunum metni

**Konu seçimi ve araştırma tasarımı**

Kısa görevlerin CPU’ya erişimini hızlandırırken arka plan işlerinin ilerlemesini korumak

[Sunum](Kernel_CPU_Hafta_01_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_01_Akademik_Rapor.pdf)

## Slayt 02: Kısa işler neden gecikir?

Derleme sürerken gelen kısa bir kullanıcı isteği, çalışmaya hazır olsa bile CPU bekleyebilir.

- **Kısa iş:** Az işlem süresi ister; geç başlaması kullanıcı tarafından gecikme olarak hissedilebilir.
- **Arka plan işi:** Uzun CPU talebi vardır; düzenli çalışmadığında toplam tamamlanma süresi uzayabilir.

CPU zamanlama politikası, aynı kaynak için yarışan hazır görevlerden sıradakini seçer.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 03: Gecikme ve ilerleme birlikte ölçülmeli

Araştırma sorusu: Arka plan işleri ilerlemeyi sürdürürken kısa işlerin CPU beklemesi azaltılabilir mi?

- **Varsayım:** Kısa işlere sınırlı seçim tercihi vermek, ilk CPU erişimini öne çekebilir.
- **Karşı risk:** Sınırsız öncelik uzun işleri sürekli geriye atabilir. Arka plan ilerlemesi ayrı izlenmelidir.

Başarı, kısa görevin hızlanması kadar uzun görev üzerindeki maliyeti açıklamayı gerektirir.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 04: Politika Linux altyapısı üzerinde geliştirilecek

Projenin bireysel katkısı, CPU’ya hazır görevler arasındaki seçim kuralıdır.

- **Ubuntu ve Linux:** Ubuntu geliştirme ortamı; Linux ise görev, bellek, aygıt ve işlemci altyapısını sağlayan çekirdektir.
- **Özgün katkı:** Mevcut altyapıya, hedef yükte neyin ve neden seçildiğini açıklayan kural eklenmesi planlanır.

Projenin kapsamı Linux çekirdeğinin tamamını yeniden yazmak değildir.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 05: Görev durumu politika kapsamını belirler

Zamanlayıcı CPU’ya hazır olan görevleri değerlendirir.

- **Hazır ve çalışan:** Hazır görev işlemciye erişebilir durumdadır; çalışan görev şu anda işlemciyi kullanır.
- **Bekleyen:** I/O gibi bir olayı bekleyen görev CPU’ya hazır değildir. Her yavaşlama zamanlayıcıdan kaynaklanmaz.

Gözlenen gecikmeyi yorumlamak için CPU beklemesi ile diğer bekleme nedenlerini ayırmak gerekir.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 06: Sınırlı tercih ve yaşlandırma öneriliyor

İlk tasarımda iş sınıfları açıkça verilir; otomatik sınıflandırma şart değildir.

- **Tercih bütçesi:** Kısa işlere belirli koşullarda seçim avantajı vermek ve bu avantajı sınırlamak amaçlanır.
- **Yaşlandırma:** Uzun süre hazır bekleyen göreve ilerleme fırsatı verilmesi amaçlanır.

Bu hafta kural yönü belirlendi; sayısal pencere, bütçe ve eşik henüz sabitlenmedi.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 07: Hazır mekanizmalar farklı roller üstleniyor

CFS tarihsel adil zamanlama yaklaşımı, EEVDF uygunluk ve sanal son tarih yaklaşımı olarak incelenecek.

- **Mevcut ayarlar:** nice, CPU affinity ve cgroup süreç ağırlığı, CPU yerleşimi veya kaynak paylaşımını etkileyebilir; yeni bir politika yazıldığını göstermez.
- **Uygulama yolu:** sched_ext desteklenirse BPF ile politika geliştirme aday yoldur. Çekirdek kaynak kodunu doğrudan değiştirmek daha ağır alternatiftir.

İlk teknik karar, hedef çekirdek ve araç desteğini doğrulamadan yöntem seçmemektir.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 08: Karşılaştırmada koşullar eşit tutulmalı

Aynı iş yükü, karşılaştırılan iki zamanlama yaklaşımı altında aynı koşullarla yürütülecek.

- **Düzenek:** İş yükü, kullanılan CPU ve ölçüm penceresi eşleştirilir. Tek koşuyla genelleme yapılmaz.
- **Performans ödünleşimi:** İlk yanıt, uzun iş tamamlanması, ilerleme ve ek işlem maliyeti birlikte yorumlanır.

Bu slayt deney planını gösterir; ilk haftada herhangi bir koşu veya ölçüm yapılmadı.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 09: Hipotez ile başarı ölçütü ayrıdır

Beklenen mekanizma, gözlenebilir sonuç ve başarısızlık ölçütü ayrı yazılır.

- **Hipotez:** Sınırlı kısa iş tercihi ilk CPU erişimini öne çekebilir. Bu mekanizma henüz prototip değildir.
- **Karar kuralı:** Arka plan ilerlemesi bozuluyor veya üst gecikme dilimi artıyorsa tek bir ortalama kazanç genel başarı sayılmaz.

Bir bulgunun araştırma beklentisini desteklemediği koşul da sonuçtur.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 10: İlk hizmet ile son yanıt farklı olaylardır

Hazır olma, CPU’ya erişim ve tamamlanma farklı saat damgalarıdır.

- **Başlangıç farkı:** İlk çalışma s, geliş a ve bitiş f ise ilk yanıt s−a, dönüş f−a olarak ayrıştırılabilir.
- **Toplam bekleme:** Tek işlemci, tek CPU patlaması ve I/O’suz örnekte f−a−b toplam hazır beklemedir; b CPU talebidir.

Bu eşitlik ilk haftaya ait veri değil, sonraki model için ölçüm sözleşmesidir.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 11: Teknik uygunluk için üç ayrı kapı

Linux üzerinde özelliğin bulunması, yükleme yetkisi ve güvenli geri dönüş aynı kontrol değildir.

- **Ön kontrol:** Çekirdek yapılandırması, uygun arayüzler ve derleme araçları incelenebilir; görünmeyen arayüz kesin yokluk kanıtı değildir.
- **İşlevsel kontrol:** Aday yol ancak yalıtılmış ortamda örnek yükleme, gözlenebilir üyelik ve varsayılan politikaya dönüşle sınanır.

Bu üç kapı Hafta 1’de tanımlanabilecek plan kapılarıdır, tamamlanmış testler değildir.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 12: CPU etkisini diğer nedenlerden ayırmak gerekiyor

Bellek baskısı, swap, I/O ve sıcaklık işin gözlenen hızını etkileyebilir.

- **Kapsam dışı:** Bellek yönetimi, fan kontrolü, enerji optimizasyonu ve ayrıntılı çok çekirdek yerleşimi ilk sürümün hedefi değildir.
- **Uygulama riski:** Çekirdek ve araç uyumu, gerekli yetkiler, hata ayıklama ve güvenli geri dönüş ayrı doğrulamalar gerektirir.

Hedef, küçük ve ölçülebilir bir problemle başlayarak nedensel yorum riskini azaltmaktır.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 13: İlk hafta konu ve ölçme planı tamamlandı

Tamamlanan çıktı bir araştırma çerçevesi ve özgün konu seçimi sunumudur.

- **Teslim edilen:** Araştırma sorusu, açık görev sınıfları, kural fikri, uygulama seçenekleri ve risk sınırları belgelendi.
- **Sonraki aşama:** C referans modeli, karşılaştırma yükleri ve ilk otomatik doğrulama geliştirilecek.

Çalışan kod veya performans sonucu ilk haftanın çıktısı olarak gösterilmez.

[Slaytın kaynağı](../../docs/hafta1/README.md)

## Slayt 14: Kanıt, kapsam ve yeniden üretim

Araştırma tasarımı

- **Doğrulanan:** Konu seçimi, problem, hipotez ve değerlendirme tasarımı belgelendi.
- **Sınır:** Kod çalıştırma, ölçüm, çekirdeğe politika yükleme ve sonuç iddiası yok.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta1/README.md)
