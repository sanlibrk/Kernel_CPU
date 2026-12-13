# Hafta 1 — Konu seçimi ve problem tanımı

[Ana sayfa](../../README.md) · [Haftalık belgeler](../README.md) · [Hafta 2 →](../hafta2/README.md)

**[Güncellenen sunum (PDF)](Kernel_CPU_Hafta_01_Guncel_Sunum.pdf)** · Yeni şema ve grafikler; özgün sunumun tüm sayfaları PDF’nin sonunda.

**Gecikme Odaklı CPU Zamanlama**

| Proje bilgisi | Açıklama |
|---|---|
| Öğrenci | Burak Şanlı — 210504018 |
| Kurum | Harran Üniversitesi · Bilgisayar Mühendisliği |
| Danışman | Prof. Dr. Dursun Akaslan |
| Çalışma alanı | CPU yönetimi içinde süreç zamanlama |
| Bu haftanın aşaması | Konu seçimi, problem tanımı ve geliştirme yönünün belirlenmesi |

İlk hafta, yoğun hesaplama işleri ile kısa ve etkileşimli görevlerin aynı
işlemciyi paylaşması üzerinden bir araştırma problemi tanımlanmıştır. Amaç,
Linux altyapısı üzerinde geliştirilebilecek sınırlı bir zamanlama politikasının
kapsamını, gerekçesini ve ileride nasıl değerlendirileceğini ortaya koymaktır.

**Haftanın sonucu:** Geliştirilecek bileşen ve değerlendirilecek ödünleşim
belirlendi. Bu hafta henüz kod, koşu veya ölçüm yok; PDF, aşağıda açıklanan
kararların özgün sunum kaydıdır.

**Sayfa içi rehber:** [Tasarım kararı](#4-önerilen-politika-ve-uygulama-yolu) ·
[Değerlendirme planı](#5-planlanan-değerlendirme-yaklaşımı) ·
[Kapsam ve riskler](#6-kapsam-sınırları-ve-teknik-riskler) ·
[Haftanın çıktıları](#7-birinci-haftanın-tamamlanan-çıktıları)

**[Özgün konu seçimi PDF'sini aç — 18 sayfa](Burak_Sanli_210504018_BitirmeProjesi_1_KonuSecimi.pdf)**

## 1. Ele alınan problem

Derleme, hesaplama ve benzeri CPU yoğun işler uzun süre işlemci kullanabilir.
Aynı sırada kısa bir kullanıcı etkileşimini işleyen görev de çalışmaya hazır
olabilir. Zamanlayıcı, bu hazır görevler arasında CPU zamanının nasıl
paylaştırılacağını belirler. Kısa görevin çalışmaya başlamadan önce beklemesi,
uygulamanın kullanıcıya geç yanıt vermesine katkıda bulunabilir.

Araştırma sorusu şöyledir:

> Kısa ve etkileşimli görevlerin beklemesi, uzun hesaplama işlerinin ilerlemesi
> korunarak azaltılabilir mi?

Örneğin arka planda büyük bir derleme sürerken kısa bir kullanıcı işleminin de
CPU beklediği bir senaryo düşünülebilir. İncelenen konu, yalnız bu kısa işi
öne almak değildir; uzun işin sürekli geriye atılmadan tamamlanabilmesi de
aynı değerlendirmeye dahildir. Gecikme, adalet ve işlerin ilerlemesi birlikte
incelenecektir. Her yavaşlama CPU zamanlamasından kaynaklanmaz: disk erişimi,
bellek baskısı ve swap gibi farklı nedenler de bekleme yaratabilir.

## 2. Konu seçiminin gerekçesi ve hedefler

CPU zamanlama; görev durumları, eşzamanlılık, öncelik, kaynak paylaşımında
adalet ve performans değerlendirmesini aynı geliştirme hedefinde birleştirir.
İlk hafta belirlenen hedefler şunlardır:

- Belirli bir kullanım senaryosunu ve teknik sorumluluk alanını sınırlandırmak.
- Mevcut Linux mekanizmalarıyla geliştirilecek politika kurallarını ayırmak.
- C ve Linux araçlarıyla uygulamaya geçilebilecek bir yol belirlemek.
- Katkıyı karşılaştırmalı deneylerle değerlendirilebilir hâle getirmek.
- Politikanın yararlı, yetersiz veya maliyetli olduğu koşulları açıklamak.

Başarı, her iş yükünde genel hızlanma elde etmek olarak tanımlanmamıştır.
Araştırılan denge, kısa görevlerin beklemesi ile uzun işlerin ilerlemesidir.

Bu kapsam ekip çalışmasına da sınır çizer: bellek, aygıtlar ve diğer çekirdek
bileşenleri sistemin parçasıdır; bu bireysel katkının odağı CPU'ya hazır
görevlerin seçim kuralıdır. Üç yetkinlik hedefi doğrudan bu işe bağlanır:
çekirdek/kullanıcı alanı ve görev durumlarını anlamak; C/Linux ve seçilen yol
gerektirirse BPF ile uygulama geliştirmek; açık kaynak kodunu okuyup karşılaştırmalı
ölçümlerin nasıl yapıldığını ve sınırlarını açıklamak.

## 3. Ubuntu, Linux ve geliştirilecek bileşen

| Katman | Projedeki rolü |
|---|---|
| Ubuntu | Geliştirme araçları ve kullanıcı ortamını sağlayabilecek Linux dağıtımı. |
| Linux çekirdeği | Görev, bellek, aygıt ve işlemci yönetimi için mevcut altyapı. |
| Mevcut zamanlama mekanizmaları | Görevlerin takibi, CPU paylaşımı, öncelikler ve yük dağıtımı için başlangıç noktası. |
| Geliştirilecek politika | Hedef iş yükünde bütçe, görev seçimi ve uzun bekleyen görevleri koruma kuralları. |
| Değerlendirme düzeni | İş yükleri, karşılaştırma koşulları ve sonuçların teknik yorumlanması. |

İlk fikir, Linux çekirdeğinin tamamını yeniden yazmayı kapsamamaktadır.
Hangi açık kaynak bileşenlerin kullanılacağı ve bu altyapının üzerine hangi
politika kurallarının ekleneceği açık tutulmuştur.

Sunumda CFS, adil zamanlama tasarımının tarihsel yaklaşımlarından biri olarak;
EEVDF ise uygunluk ve sanal son teslim zamanı kavramlarıyla ele alınmıştır.
`sched_ext`, desteklenen çekirdeklerde BPF ile politika geliştirmeye imkân veren
altyapı seçeneğidir. Bunlar ilk haftada uygulanan yeni algoritmalar değil,
incelenmesi planlanan mevcut teknik yaklaşımlardır.

## 4. Önerilen politika ve uygulama yolu

İlk tasarım iki açık görev sınıfıyla başlamaktadır: kısa ve etkileşimli görevler
ile CPU yoğun arka plan işleri. Otomatik sınıflandırma ilk sürümün ön koşulu değildir.

| Tasarım öğesi | İncelenmesi planlanan işlev |
|---|---|
| Açık görev sınıfları | Hedef davranışları ve başlangıç senaryosunu belirgin kılmak. |
| Sınırlı tercih veya CPU bütçesi | Etkileşimli görevlere destek verirken sınırsız öncelik vermemek. |
| Yaşlandırma benzeri kural | Uzun süre bekleyen görevlere yeniden ilerleme fırsatı sağlamak. |
| Az sayıda başlangıç kuralı | Politikanın davranışını ve maliyetini açıklanabilir tutmak. |

Bu haftada zaman dilimi, pencere, bütçe ve yaşlandırma için kesin sayısal
parametrelere sahip bir uygulama sunulmamıştır. Kurallar, geliştirme ve
değerlendirme sırasında somutlaştırılacak tasarım yönünü ifade etmektedir.

Teknik yol için öncelikle `sched_ext` desteğinin ve seçilecek çekirdek sürümünün
uygunluğunun incelenmesi önerilmiştir. Doğrudan Linux zamanlayıcı kodunda
değişiklik yapmak, daha fazla geliştirme ve hata ayıklama gerektiren alternatiftir.
`nice` ve cgroup ayarları karşılaştırmaya yardımcı mevcut seçeneklerdir;
tek başına yeni bir zamanlayıcı gerçekleştirilmesi olarak değerlendirilmemiştir.

| Yaklaşım | Tasarım kararındaki yeri |
|---|---|
| Varsayılan Linux davranışı | Gerçek sistemde anlamlı bir başlangıç karşılaştırması sağlar; değiştirilmiş politika ayrıca değerlendirilmelidir. |
| CPU affinity, `nice` ve cgroup | Yerleşimi veya kaynak paylaşımını yönlendirebilir; problemin ne kadarının ayarlarla çözülebildiğini anlamaya yardımcı olur. |
| `sched_ext` üzerinden özel politika | Çekirdek ve araç desteği doğrulanırsa hedef kuralları mevcut altyapı üzerinde denemek için aday yoldur. |
| Çekirdek kaynak kodunu doğrudan değiştirmek | Alternatif uygulama yoludur; bakım, hata ayıklama ve güvenli test gereksinimi daha geniştir. |

## 5. Planlanan değerlendirme yaklaşımı

Aynı iş yükünün mevcut Linux davranışı ve önerilen politika altında
karşılaştırılması hedeflenmiştir. Koşulların mümkün olduğunca aynı tutulması,
tekrarların yapılması ve tek gözlemden genelleme yapılmaması yaklaşımın temelidir.

| Değerlendirme konusu | Yanıtlanması planlanan soru |
|---|---|
| Kısa görevlerin beklemesi ve yanıtı | Görevler CPU'ya daha erken ulaşabiliyor ve uygulama daha erken yanıt verebiliyor mu? |
| Uzun işlerin tamamlanması | Kısa görevleri desteklemek, arka plan işlerinin tamamlanmasını nasıl etkiliyor? |
| Görevlerin ilerlemesi | Bazı görevler sürekli geriye atılıyor mu; bütün görevler ilerleyebiliyor mu? |
| Politikanın işlem maliyeti | Ek kuralların karmaşıklığı ve çalışma maliyeti elde edilen davranışla birlikte nasıl değerlendirilebilir? |
| Tekrarlanabilirlik | Aynı koşullar yeniden kurulduğunda sonuçlar ne ölçüde korunuyor? |

Bunlar ilk haftada **planlanan değerlendirme başlıklarıdır**. Doğrulanmış kazanç,
test sonucu veya performans verisi bu aşamanın çıktısı değildir.

Örnek değerlendirme mantığı: Arka planda CPU yoğun bir derleme sürerken hazır
duruma gelen kısa görev CPU'yu erken alıyorsa bu ilk yanıt için olumlu bir
işarettir. Ancak aynı deneyde uzun işin tamamlanması gecikiyor ya da düzenli
ilerlemesi bozuluyorsa sonuç bir ödünleşim olarak raporlanır. Disk veya bellek
baskısının baskın olduğu bir koşu, CPU seçim kuralının etkisini tek başına
göstermez. Bu örnek bir deney sonucu değil, sonraki haftaların ölçüm tasarımını
yönlendiren okuma kuralıdır.

## 6. Kapsam sınırları ve teknik riskler

İlk hedef, CPU yoğun arka plan işleriyle kısa etkileşimli görevlerin birlikte
çalıştığı tek bir kullanım senaryosudur. Otomatik sınıflandırma, ayrıntılı çok
çekirdek yerleşimi ve enerji optimizasyonu sonraki genişletme seçenekleridir.
Bellek yönetimi ve doğrudan fan kontrolü başlangıç kapsamına alınmamıştır.

RAM baskısı ve swap deney koşullarını etkileyebilir. Güç, sıcaklık ve fan
davranışı da CPU kullanımıyla ilişkilidir; ancak bunların aynı anda yeniden
tasarlanması ilk hedefi gereksiz biçimde genişletebilir.

Teknik riskler; çekirdek ve araç uyumluluğu, gerekli yetkiler, zamanlayıcı
hataları ve güvenli test ortamıdır. Uygulamaya geçişte uygun test ortamının ve
geri dönüş yolunun doğrulanması gerektiği ilk sunumda belirtilmiştir. Her
Ubuntu kurulumunun aynı çekirdek özelliklerini desteklediği varsayılmamıştır.

## 7. Birinci haftanın tamamlanan çıktıları

| Çıktı | Bu haftadaki durum |
|---|---|
| Konu ve kullanım senaryosu | CPU yönetimi içinde süreç zamanlama; kısa görevlerle uzun CPU işlerinin birlikte çalışması. |
| Araştırma sorusu | Kısa görev beklemesini azaltırken uzun iş ilerlemesini koruma dengesi. |
| İlk tasarım yönü | Açık sınıflar, sınırlı tercih/bütçe ve yaşlandırma benzeri kural. |
| Uygulama seçenekleri | Teknik uygunluğu incelenecek `sched_ext`/BPF ve çekirdek zamanlayıcısı değişikliği. |
| Değerlendirme ve kapsam | Karşılaştırma başlıkları, ilk sınırlar ve teknik riskler. |
| Sunum belgesi | 18 sayfalık özgün konu seçimi PDF'si. |

İlk haftada politika kodu geliştirilmemiş ve performans deneyi yürütülmemiştir.
Bu kayıt, sonraki haftalardaki uygulama ve sonuçların başlangıç gerekçesidir.

## 8. Özgün PDF için okuma rehberi

| Sayfalar | İçerik |
|---|---|
| 1–5 | Kimlik bilgileri, seçilen konu, problem, gerekçe ve hedeflenen yetkinlikler. |
| 6–8 | Ubuntu/Linux ayrımı, hazır altyapı ve zamanlama yaklaşımları. |
| 9–12 | Geliştirme alanı, önerilen politika, katkı ve uygulama yolu. |
| 13–15 | Bellek/termal ilişkiler, planlanan değerlendirme ve kapsam yönetimi. |
| 16–18 | Bitirme projesi değeri, teknik başlangıç kaynakları ve konu seçiminin sonucu. |

PDF'nin 17. sayfasında [sched_ext](https://docs.kernel.org/scheduler/sched-ext.html),
[EEVDF](https://docs.kernel.org/scheduler/sched-eevdf.html),
[CFS](https://docs.kernel.org/scheduler/sched-design-CFS.html),
[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) ve
[PSI](https://docs.kernel.org/accounting/psi.html) belgeleri başlangıç kaynakları
olarak verilmiştir. Bunlar tamamlanmış bir literatür taraması olarak sunulmamış;
seçilecek çekirdek sürümünün belgelerinin esas alınması planlanmıştır.

## 9. Sonraki haftalarla bağlantı

[İkinci haftada](../hafta2/README.md) bu tasarım yönü C referans modeline, gerçek
Linux başlangıç ölçüm programına ve otomatik testlere dönüştürülmüştür.
[Üçüncü haftada](../hafta3/README.md) modele görev/bütçe zaman çizelgesi eklenmiş
ve sınırlı parametre pilotu yürütülmüştür. Bu uygulama ve sonuçlar kendi
haftalarında kayıtlıdır; birinci haftanın tamamlanan çalışmaları olarak gösterilmez.

Özgün PDF, konu seçimi aşamasının tarihsel belgesi olarak içerik ve biçim
değişikliği yapılmadan korunmaktadır.
