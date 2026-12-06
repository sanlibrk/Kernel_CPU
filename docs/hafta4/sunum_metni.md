# Hafta 4 | Sunum ve konuşmacı notları

**Harran Üniversitesi, Bilgisayar Mühendisliği • Burak Şanlı, 210504018 • Danışman: Prof. Dr. Dursun Akaslan**

## 01. Sabit pencereli Linux ölçümü
> CPU zamanlaması | Hafta 4
> Paylaşımlı Linux'ta tek pencerelik işlevsel pilot
> Harran Üniversitesi, Bilgisayar Mühendisliği
> Burak Şanlı (210504018)
> Danışman: Prof. Dr. Dursun Akaslan
> Ölçüm: 6 Aralık 2026 UTC

**Anlatım:** Üçüncü haftanın modelinden sonra, gerçek Linux üzerinde ön plan gecikmesini ve arka plan ilerlemesini ortak pencerede gözledim. İlk kanıt tek pencerelik ölçüm pilotu; ikinci kanıt ayrı QEMU misafirinde Linux'un hazır scx_simple örneğiyle üç geçiş. Projeye özgü politika çalıştırılmadı.

## 02. Bir koşuda 25 işin tamamı kayda geçti
> Çalışırlık sorusu ve sonuç
> 25 sunulan • 25 tamamlanan • 0 kaçan • 0 bitmemiş
> Ön plan yanıt p95'i: 3,940 ms
> Arka plan: 830 + 806 sabit döngü birimi
> Bu bulgular tek 500 ms pencereye aittir.

**Anlatım:** İlk soru, her planlı gelişi kaydedebilmek ve aynı pencere için işçi bazında ilerlemeyi ölçmekti. Dört durum sayacı birlikte okunmalı. Pilot görevlerin başarıyla kayda geçtiğini gösteriyor. Sıfır kayıp, daha uzun koşulara yönelik garanti veya istatistiksel üstünlük değildir.

## 03. İP 1 için iki ayrı kayıt
> Özgün 2209/A takvimi: hafta 1–4
> Paylaşımlı pilot: özellik görünürlüğü kısmi, yükleme yok.
> Ayrı QEMU misafiri: BTF ve sched_ext doğrulandı.
> Linux'un örnek politikası: 3 yükleme ve 3 varsayılana dönüş.
> Projeye özgü politika ve performans karşılaştırması kapsam dışı.

**Anlatım:** Araştırma önerisi 1–4. haftalar için geri yüklenebilir misafir ve üç başarılı yükleme-kaldırma ile dönüş ister. Paylaşımlı sistem bunu sağlamadı. Ayrı disksiz misafir ve Linux'un hazır scx_simple örneğine ait seri kaydı, işlevsel kabul kanıtını daha sonra aynı UTC gününde sağladı.

## 04. Model adımı ile Linux milisaniyesi ayrı
> Hafta 3 ve Hafta 4'ün ölçüleri
> Hafta 3: ayrık zamanlı C modeli, ilk yanıt ve hazır-kuyruk beklemesi
> Hafta 4: kullanıcı alanı, monoton gerçek geçen süre
> Uyanma ölçüsü kernel sched_switch izi değildir.
> Model ve pilot değerleri hız karşılaştırmasında birleştirilmez.

**Anlatım:** C modelindeki zaman adımına milisaniye atamak için dayanak yok. Burada planlı geliş ile Python sürecinin ölçtüğü ilk çalışma anı ve bitişi arasına bakıyorum. Bu iki deney aynı soruya farklı düzeyde katkı veriyor ama sayıları doğrudan kıyaslanamaz.

## 05. Üç süreç bir mantıksal CPU'yu paylaştı
> Yük ve değişkenler
> 500 ms pencere, 20 ms periyot: 25 geliş
> Bir ön plan akışı: iş başına 2.000 iterasyon
> İki arka plan işçisi: birim başına 4.000 iterasyon
> CPU 0, Linux 6.18.64, x86_64, Python 3.12.16, SCHED_OTHER

**Anlatım:** İş birimi n=1 ile başlayan ve her iterasyonda 32 bit modüler dönüşüm uygulayan aynı sentetik döngüdür. İşçi birimi bir CPU-ms ölçüsü değildir. Her süreç CPU 0'a sabitlendi; sabitleme bu CPU üzerinde yalnız bizim koştuğumuzu garanti etmez.

## 06. Sayaçlar ortak pencerenin sınırlarını kullanır
> Ölçüm akışı
> İşçileri başlat ve hazır işaretlerini bekle.
> Ortak başlangıcı monoton saate 100 ms ekleyerek belirle.
> Yalnız pencere içindeki gelişleri ve tamamlanan işçi birimlerini say.
> Sonuçları topla ve eski CPU maskesini geri yükle.

**Anlatım:** Başlatma giderini deney penceresine katmamak için önce süreçlerin hazır olduğu doğrulanıyor. İşçiler ile ana süreç S ve E sınırlarını paylaşıyor. Sonuç boruları ve temizlik, ölçümün tekrarlanabilmesi için önemlidir. CPU maskesini geri almak bir çekirdek politika geri dönüş provası değildir.

## 07. Uyanma ve yanıt farklı iş kümelerinden
> Ön plan sözleşmesi
> Uyanma = kullanıcı alanı başlangıcı − planlı geliş
> Yanıt = iş bitişi − planlı geliş
> Uyanma: başlayan işler. Yanıt: yalnız tamamlananlar.
> Başlama aralığını kaçıran: missed. Pencereyi aşarak biten: unfinished.

**Anlatım:** İlk gözlem bir sonraki planlı zamana veya pencere sonuna ulaştıysa iş kaçmıştır. Başlayan iş pencere sonunda bitmemişse uyanması vardır, yanıtı yoktur. Kaçanda iki alan da boştur. P95'i yorumlarken paydalar ve sayaçlar bu yüzden vazgeçilmezdir. Tamamlanan iş kendi sonraki gelişini aşmış olabilir; bu tanım klasik son-tarih ihlali değildir.

## 08. Dört gelişte yanıt 1 ms'yi aştı
> Ön plan | 25 gözlem
> @on_plan_zaman.png
> En büyük yanıt 7,907 ms, planlanan geliş 60 ms.

**Anlatım:** Eşleşen iki seri ham kaydın 25 gelişini gösteriyor. 0, 20, 60 ve 340 ms gelişlerinde yanıt 1 ms'yi aştı. 60 ms gelişinde 7,906751 ms yanıtın 7,753514 ms'si başlamadan önce geçti. Grafikten host, çekirdek veya kota gibi gecikme nedeni çıkarılamaz.

## 09. P95 bu örnekte ikinci en büyük değerdir
> Nearest rank: 25 örnekte p50 sırası 13, p95 sırası 24
> Yanıt: p50 0,216583 ms • p95 3,940184 ms • max 7,906751 ms
> Uyanma: p50 0,073294 ms • p95 3,769842 ms • max 7,753514 ms
> Yüzdelik, yanında durum sayacı ve örnek sayısıyla anlam kazanır.

**Anlatım:** Nearest-rank yüzde p için tavan(n×p/100) sırasını seçiyor. Kuyruk medyandan ayrılıyor ve p95 maksimumu göstermiyor. Daha fazla kayıp olursa yavaş olan işler yanıt dağılımından dışarıda kalabilir; p95 tek başına başarı ölçüsü değildir.

## 10. Benzer toplamlar, farklı ilerleme aralıkları
> Arka plan | iki işçi
> @arka_plan.png
> İşçi 1'in en uzun ilerlemesiz aralığı 2,059 ms daha uzun.

**Anlatım:** İşçi 0 830, işçi 1 806 sabit döngü birimi tamamladı. İlk aralığı pencere açılışından, son aralığı pencere kapanışına kadar alıyoruz. 6,272543 ve 8,331485 ms değerleri işçi özetinden gelir; ham bitiş damgaları arşivde yok. İki yakın toplamdan adalet sonucu çıkarılamaz.

## 11. Bulut ön kontrolü, misafirden ayrı
> Paylaşımlı Linux 6.18.64 | süreç kapsamındaki gözlemler
> sched_ext ve BTF yolları süreçten görünmedi.
> CONFIG_SCHED_CLASS_EXT kayıtta yok. CONFIG_DEBUG_INFO_BTF=n.
> clang ve bpftool bulunmadı. Etkin yetki maskesi sıfırdı.
> Yükleme ve varsayılana dönüş denenmedi.

**Anlatım:** Erişilebilir /proc/config.gz, BPF ve BPF_SYSCALL için y, JIT için n gösterdi. Bir özelliğin bu süreçten görünmemesi, host üzerinde kesin yokluk veya devre dışı kalma kanıtı değil. Libbpf sürümünü de doğrulamadım. Bu eksiği slayt 14'te gösterilen ayrı misafirde kurduğum deney karşılıyor.

## 12. 36 test ölçüm sözleşmesini denetledi
> Arşiv ve yeniden üretim
> Durum sınıfları ve eksik değerler
> Pencere kenarları, geçersiz damga ve nearest rank
> Açık sched_ext görünürse affinity ayarlanmadan ret
> make test • make kernel-check • make week4 • arşiv SHA-256

**Anlatım:** Testlerin beşi doğrudan Hafta 4'e ait. Arşivde bütün paket 36 test olarak 0,306 saniyede geçti. Ham kayıt, ön kontrol ve test günlüğü SHA-256 ile karşılaştırılabilir. Bu testler fonksiyon davranışını kontrol eder, çekirdekte örnek politika kurulumunu veya performans kararlılığını değil.

## 13. Bir pencere, 25 bağımsız koşu sayılmaz
> Geçerlilik sınırları
> Ortak host, CPU kotası ve frekans kontrol edilmedi.
> Python ve kullanıcı alanı ölçüm maliyeti sonuca dahildir.
> 25 iş, ana deneyin koşu başına 1.000 gözlem hedefini karşılamaz.
> Sabit iterasyonlar 500 µs süreç CPU süresine kalibre edilmedi.

**Anlatım:** Değişkenlik ve nedensellik için bağımsız pencereler gerekir. Tek pencere içindeki gelişler ortak çalışma koşullarını paylaşır. Aynı profilden bile yeni süreler farklı çıkabilir. Önerideki ana deney, daha uzun koşular, ayrı misafir ve kalibre süreç CPU zamanı ister.

## 14. İzole misafirde üç dönüş doğrulandı
> QEMU 10.0.13 TCG | Ubuntu 7.0.0-14-generic
> 2 vCPU ve 4.096 MiB RAM; ağ kartı ve kalıcı disk yok.
> simple: disabled → enabled → disabled; üç yüklemede sıra 0'dan 3'e çıktı.
> ext.enabled: 1 → 0. İşlev kontrolü: 100.000 adım, kontrol toplamı 694140833.
> Sıradaki iş: projeye özgü politikayı aynı altyapıda geliştirmek.

**Anlatım:** BTF dosyası ile gerekli yapılandırma okundu. Linux v7.0 kaynak ağacındaki değişmemiş scx_simple örneği yalnız misafirde çalıştırıldı. Her döngüde hazır örnek yüklenince ext.enabled 1, ayırınca 0 oldu; sabit işin 100.000 adımı ve 694140833 kontrol toplamı değişmedi. Aynı initramfs ile ikinci soğuk açılışta sıra sayacı 0'a döndü ve üç döngü yeniden geçti. Bu, özel politika veya gecikme ölçümü değildir. Projeye özgü politika doğrulandıktan sonra eşlenmiş performans karşılaştırması yapılabilir.
