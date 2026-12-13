# Hafta 3 — Sunum metni

**Gecikme Odaklı CPU Zamanlama · Burak Şanlı · 16 Kasım 2026**

[14 slaytlık PDF](Kernel_CPU_Hafta_03_Guncel_Sunum.pdf#page=14) · [Teknik rapor ve komutlar](README.md)

## Slayt 1 — Gecikme Odaklı CPU Zamanlama

Hocam, üçüncü haftada zamanlama modelinin nasıl karar verdiğini görünür hâle
getirdim. Önceki hafta kısa görevlerle uzun CPU işlerini birlikte çalıştıran
bir C prototipi hazırlamıştım. Bu hafta görev seçimini ve bütçeyi adım adım
kaydedip farklı parametrelerle karşılaştırdım. Sonuçları testler ve ham verilerle
birlikte GitHub'da haftalık olarak arşivledim.

## Slayt 2 — İkinci haftadan üçüncü haftaya

İkinci hafta sonunda hangi görevin ne zaman başlayıp bittiğini görebiliyordum.
Şimdi aradaki her 1 milisaniyelik model adımını da inceleyebiliyorum. Buna ek
olarak yedi parametre ayarını üç iş yükünde çalıştırdım. Zaman dilimi eşleşen
Round Robin referanslarıyla birlikte toplam 30 model koşusu var. Test takımının
tamamında 31 test yöntemi başarılı oldu.

## Slayt 3 — Kodun sorumlulukları

Zamanlama kurallarını C dilindeki `src/scheduler_sim.c` yürütüyor. Python ile
deneyleri otomatik çalıştırıyor, izlerden süre muhasebesini doğruluyor ve özet
tablolarını çıkarıyorum. Ayrı bir Python programı da çekirdek ve araç durumunu
inceliyor. Grafikler ve PDF aynı arşiv verisinden üretiliyor; sayıları rapora
elle üretip eklemiyorum.

## Slayt 4 — Zaman çizelgesinde ne kaydediliyor?

İz dosyasının her satırı modelde bir milisaniyelik aralığı gösteriyor. Görev
kimliği, sınıfı, seçim gerekçesi, çalışma öncesi ve sonrası bütçe, kalan CPU
ihtiyacı ve pencere numarası kaydediliyor. `aging` yaşlandırma kararı,
`interactive` etkileşimli tercih, `continue` ise mevcut dilimin sürmesi demek.
Bu süreler model zamanı; bilgisayarda gerçekten geçen bir milisaniyeyi ölçmüyor.

## Slayt 5 — Kararı görünür kılan iz

Bu grafik karışık iş yükünün ilk 40 milisaniyesini gösteriyor. Örneğin 5'inci
milisaniyede gelen kısa görev 8'inci milisaniyede seçiliyor; ilk yanıtı 3
milisaniye oluyor. Alt bölümde bütçe tüketimini ve 20 milisaniyedeki yenilemeyi
görüyoruz. Bütçeyi yalnız etkileşimli çalışmanın tükettiğini izden kontrol
edebiliyorum. Yaşlandırma ve yalnız bir sınıfın hazır olması gibi istisnalar
nedeniyle bu bütçe katı bir CPU kotası değil.

## Slayt 6 — Doğrulama ve sınır durumları

Eski 13 teste 12 zaman çizelgesi testi ve 6 analiz testi ekledim. Her görevin
iz boyunca tükettiği CPU süresi, girdide istediği süreye eşit olmalı. Görev
gelmeden çalışmamalı, hazır iş varken CPU gereksiz boş kalmamalı. Ayrıca bütçenin
dilim ortasında bitmesini, pencerenin dilim sürerken yenilenmesini, yaşlandırma
eşiklerini ve bozulmuş kayıtların reddedilmesini sınadım. İzleme açık ve
kapalıyken görev sonuçlarının aynı kaldığını da kontrol ettim.

## Slayt 7 — Sınırlı parametre pilotu

Başlangıç ayarım 4 milisaniye dilim, 8 milisaniye tercih bütçesi ve 20
milisaniye yaşlandırma. Pencereyi 20 milisaniyede sabit tuttum; her ayarda yalnız
bir parametreyi değiştirdim. Yedi ayar üç iş yükünde 21 koşu oluşturuyor.
Dilim 2 veya 8 milisaniyeye değiştiğinde RR referansını da aynı dilimle
çalıştırdım. Böylece farklı dilimlerin etkisini politika kazancı diye sunmadım.

## Slayt 8 — Karışık yük: gecikme ve bekleme

Başlangıç ayarında kısa görevlerin ortalama ilk yanıtı RR'de 11, politikada 3
milisaniye. Ancak yaşlandırma eşiğini 10 milisaniyeye indirdiğim P5 ayarında
bu değer 9,5 milisaniyeye çıkıyor. Çünkü yaşlandırma arka plan görevlerini de
öne alabiliyor. Dolayısıyla eşiği azaltmak her zaman kısa görevlere daha hızlı
yanıt vermek anlamına gelmiyor. Bu iş yükünde bütün işlerin bitişi 376
milisaniyede kalıyor.

## Slayt 9 — Yoğun etkileşimli yükte ödünleşim

Yoğun yükte başlangıç politikası ilk yanıtı yaklaşık 31,333'ten 19,333
milisaniyeye indiriyor; toplam bekleme ise 252,667'den 303,833'e yükseliyor.
P4'te bütçeyi artırınca ilk yanıt P0'a göre kötüleşiyor ama toplam bekleme
azalıyor. P6 ayarı ise RR'den hem ilk yanıtta hem toplam beklemede daha kötü.
Bu yüzden yalnız ilk çalışmaya bakarak sistemin her durumda iyileştiğini
söylemiyorum; işin tamamlanmasına kadar geçen süreci birlikte değerlendiriyorum.

## Slayt 10 — Yalnız arka plan iş yükü

Bu senaryoda etkileşimli görev bulunmuyor. İncelenen bütün politika ayarları,
kendi zaman dilimiyle eşleşen RR ile aynı görev sonuçlarını verdi; son bitiş
360 milisaniye. Etkileşimli görev olmadığı için etkileşimli yanıt ölçütünü boş
bırakıyorum. Sıfır yazmak, sanki etkileşimli görevler varmış ve anında yanıt
almış gibi yanlış anlaşılabilir.

## Slayt 11 — Çekirdek ortamının ön kontrolü

Bulut ortamında Linux 6.18.57 çalışıyor. Yazdığım kontrol programı çekirdek
ayarlarına, BTF ve sched_ext arayüzlerine, araçlara ve süreç yetkilerine baktı.
Gerekli arayüzler bu süreçte görünmüyor; Clang, bpftool ve QEMU da PATH'te
bulunamadı. Bu kayıt özel politikanın yüklendiği anlamına gelmiyor. Gerçek
yükleme ve güvenli geri dönüşü ayrı, uygun bir test konuğunda doğrulamam gerekiyor.

## Slayt 12 — Bulgular ve geçerlilik sınırları

Bu haftanın somut kazanımı, kararlarını izleyebildiğim ve muhasebesini kontrol
edebildiğim model ile parametrelerin olumlu ve olumsuz etkilerini gösteren
pilot. Model tek CPU kullanıyor; I/O ve bağlam değiştirme maliyeti yok. Aynı
girdinin tekrarı bağımsız istatistiksel örnek sayılmıyor. Bu sonuçlar Linux'ta
ölçülmüş politika kazancı veya en iyi parametrelerin kanıtı değil.

## Slayt 13 — Terminalden yeniden üretim

Proje kökünde `make` ile C programlarını derliyorum, `make test` ile 31 test
yöntemini çalıştırıyorum. `make week3` bütün pilotu yeniden üretip yeni sonuç
klasörünün yolunu yazıyor. `make kernel-check` ortam bilgisini gösteriyor.
Tek iş yükünü `--trace` seçeneğiyle çalıştırarak görev sonuçlarının yanında
milisaniyelik kararları da açabiliyorum. Mevcut iz dosyasının üzerine yazmaya
izin verilmiyor; her gösterimde yeni bir yol kullanıyorum.

## Slayt 14 — Sonraki geliştirme aşaması

Sonraki aşamada uygun çekirdeği ve araç zincirini ayrı test ortamında
sabitleyip örnek politikanın yüklenmesini, kaldırılmasını ve varsayılan
zamanlamaya dönüşü doğrulayacağım. Ardından modelin kurallarını bu altyapıya
taşıyarak gerçek gecikme ve arka plan ilerlemesini aynı koşullarda
karşılaştıracağım. GitHub'daki kod, test, ham veri ve haftalık belgeler bu
ilerlemenin hangi aşamada olduğunu açıkça takip etmeyi sağlıyor.
