# Hafta 04: Sunum metni

**Sabit pencereli Linux ölçümü**

Bir 500 ms ölçüm pilotu ve ayrı bir QEMU yükleme, kaldırma ve geri dönüş deneyi

[Sunum](Kernel_CPU_Hafta_04_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_04_Akademik_Rapor.pdf)

## Slayt 02: İki deney, iki ayrı kanıt

İP1 kapanışında ölçüm düzeneği ve örnek zamanlayıcı geçişi birbirinden ayrı sınandı.

- **Paylaşımlı Linux:** SCHED_OTHER sınıfındaki sentetik karma yük, sabit bir duvar saati penceresinde ölçüldü.
- **Yalıtılmış konuk:** Aynı Linux kaynak ağacındaki değişmemiş scx_simple örneği QEMU içinde yüklendi ve normal biçimde kaldırıldı.

Özel proje politikasının Linux gecikmesine etkisi dördüncü haftada sınanmadı.

[Slaytın kaynağı](../../docs/hafta4/README.md)

## Slayt 03: Pencere 500 ms, geliş aralığı 20 ms

Ön plan istekleriyle iki arka plan işçisi aynı izinli mantıksal CPU'da çalıştı.

- **Hazırlık:** Ana süreç işçilerin hazır işaretini bekler. Ortak başlangıç, monoton saatin 100 ms ilerisine konur; hazırlık ölçüme girmez.
- **Sentetik iş:** Ön plan 2.000, her arka plan iş birimi 4.000 döngü adımıdır. İş birimi CPU-ms değildir ve CPU 0'a sabitleme fiziksel yalıtım sağlamaz.

0, 20, …, 480 ms çizelgesi tam 25 planlı geliş içerir.

[Slaytın kaynağı](../../experiments/hafta4/2026-12-06-cloud/mixed.json)

## Slayt 04: Bir planlı geliş üç durumdan birini alır

Payda ilk sırada belirlenir; çalışmayan istekler ölçütlerden sessizce atılmaz.

- **Tamamlanan ve bitmemiş:** İş geçerli başlatma aralığında başlayıp pencereyi aşmadan biterse tamamlanır; pencereyi aşarsa bitmemiştir.
- **Kaçan:** İlk gözlem, bir sonraki gelişe ya da pencere sonuna ulaşmışsa eski istek çalıştırılmaz. Kaçan işin uyanma ve yanıt süresi yoktur.

Sunulan iş sayısı tamamlanan, kaçan ve bitmemiş iş sayılarının toplamıdır.

[Slaytın kaynağı](../../scripts/run_week4.py)

## Slayt 05: Uyanma ve yanıt farklı anlarda biter

Her iki gecikme de planlı geliş anından başlar ve kullanıcı alanındaki monoton saatle ölçülür.

- **Uyanma:** Planlı gelişten işin başlangıcına kadar geçen süredir. Çekirdekte runnable → running aralığının doğrudan izi değildir.
- **Yanıt:** Planlı gelişten tamamlanmaya kadardır. İki ölçünün farkı, işlemle birlikte araya giren duvar saati kesintilerini de içerir.

Yakın sıra hesabında 25 gözlem için p95 ikinci en büyük değerdir.

[Slaytın kaynağı](../../docs/hafta4/rapor.md)

## Slayt 06: Tipik süre kısa, üst yüzde dilimi daha yüksek

Arşiv koşusunda 25 isteğin tamamı bitti; kaçan veya bitmemiş istek yoktu.

- **Yanıt:** Medyan 0,217 ms; p95 3,940 ms. Uyanmada sırasıyla 0,073 ve 3,770 ms gözlendi.
- **Uç örnek:** 60 ms'de planlanan istekte 7,754 ms uyanma ve 7,907 ms yanıt görüldü. Gecikmenin çoğu iş başlamadan önce yaşandı; nedeni kayıtta belirlenmedi.

Tek penceredeki 25 iş, 25 bağımsız deney tekrarı değildir.

[Slaytın kaynağı](../../experiments/hafta4/2026-12-06-cloud/mixed.json)

## Slayt 07: Arka plan toplamı, hizmet aralığını gizler

İşçi 0 830, işçi 1 806 döngü parçası tamamladı.

- **İlerleme ölçütü:** Pencere başı ve sonu da hesaba katılarak tamamlanmalar arasındaki en uzun boşluk hesaplandı.
- **Fark:** İşçi 0 için en uzun aralık 6,273 ms, işçi 1 için 8,331 ms oldu. Benzer toplamlar benzer en kötü aralık anlamına gelmiyor.

İşçi özetinde bütün ham bitiş damgaları bulunmadığı için boşluklar arşivden yeniden türetilemez.

[Slaytın kaynağı](../../docs/hafta4/rapor.md)

## Slayt 08: Olumsuz ön kontrol ayrı konuk gerektirdi

Paylaşımlı ortamda yükleme için gerekli zincirin tamamı doğrulanamadı.

- **Gözlem:** Süreçten sched_ext durum dosyası ve BTF görünmedi; BPF ile ilgili etkin yetkiler yoktu. Bu görünmezlik özelliğin kesin olarak kapalı olduğunu kanıtlamaz.
- **Karar:** Bulut ortamı stok ölçümle sınırlı tutuldu. İşlevsel deney için çekirdeği ve BTF'si kayıtlı, ayrı bir yeniden başlatılabilir QEMU konuğu kullanıldı.

Stok pilotun süresi QEMU konuğuna veya örnek zamanlayıcıya atfedilemez.

[Slaytın kaynağı](../../experiments/hafta4/2026-12-06-cloud/preflight.json)

## Slayt 09: Örnek politika üç kez ayrılıp döndü

Ubuntu 7.0.0-14 konuğunda ağ ve kalıcı disk olmadan değişmemiş scx_simple çalıştı.

- **Geçiş kanıtı:** disabled → enabled / ops=simple → disabled. Her yüklemede enable_seq bir arttı, ayrılmada aynı kaldı.
- **İş kanıtı:** Örnek etkinken ve ayrıldıktan sonra deneme işi 100.000 birim ilerledi; kontrol toplamı iki durumda da 694140833 oldu.

Temiz soğuk açılışta üç geçiş daha tekrarlandı; bu disk snapshot dönüşü değildi.

[Slaytın kaynağı](../../experiments/hafta4/2026-12-06-vm/guest-trials.log)

## Slayt 10: En yavaş gözlemde gecikme başlangıçta toplandı

60 ms planlı gelişte en büyük uyanma ve yanıt aynı işe aittir.

- **Eşleşen değerler:** Uyanma 7,753514 ms, yanıt 7,906751 ms. Aradaki 0,153237 ms, başlangıçtan sonuca gözlenen duvar zamanı farkıdır.
- **Yorum sınırı:** Tek gözlem, hangi çekirdek seçiminin veya paylaşımlı host olayının gecikmeyi oluşturduğunu belirlemez.

Yanıt eksi uyanma, kısa işin saf CPU süresi değildir.

[Slaytın kaynağı](../../experiments/hafta4/2026-12-06-cloud/mixed.json)

## Slayt 11: Eksik yükler sıfır gecikme sayılmaz

Başlamış fakat pencereyi aşmış bir iş ile hiç başlamamış bir iş farklı bilgi bırakır.

- **Yanıt paydası:** Yalnız tamamlananlar. Kaçan ve bitmemiş işler için yanıt yoktur.
- **Uyanma paydası:** Pencere içinde başlayanlar. Bitmemiş bir iş uyanma örneği sağlayabilir; kaçan sağlamaz.

Tamamlanma düşerken P95 düşebilir; kayıp sayacı olmadan avantaj yorumu yapılmaz.

[Slaytın kaynağı](../../docs/hafta4/rapor.md)

## Slayt 12: Bir üyenin fiili durumu politika etiketinden okunmaz

Örnek politika genel geçişte yüklenirken deneme görevi SCHED_OTHER etiketiyle gözlendi.

- **Bağlı:** sysfs enabled ve ops=simple görülür; örnekte süreç ext.enabled=1 olarak çalışır.
- **Ayrılmış:** sysfs disabled, sequence bir önceki bağlanma değerinde; süreç ext.enabled=0 iken deterministik işi bitirir.

Kimlik, etkin üyelik ve doğru çıktı birlikte kullanıldığında geri dönüş kanıtı güçlenir.

[Slaytın kaynağı](../../experiments/hafta4/2026-12-06-vm/guest-trials.log)

## Slayt 13: Ölçüyü ve ham kaydı ayrı doğrulama

Ölçüm komutları ile mevcut seri logların denetimi farklı işlerdir.

- **Paylaşımlı koşu:** make kernel-check ön kontrolü; make week4 yeni pilotu üretir. Gecikme sayılarının yeni ortamda birebir eşleşmesi beklenmez.
- **Arşiv:** SHA-256 dosya bütünlüğünü; verify_traces.py QEMU geçiş sırasını denetler. Tarihsel make test çıktısı 36/36 geçti.

Arşiv denetimi yeni bir konuk önyüklemesi veya yeni bir gecikme ölçümü değildir.

[Slaytın kaynağı](../../docs/hafta4/README.md)

## Slayt 14: İP1 çalıştı; karşılaştırma henüz açılmadı

Pilot, ölçüm düzeneğini; QEMU, örnek politikadan normal geri dönüşü destekledi.

- **Ölçek farkı:** Planlanan ana deneyde en az 1.000 kısa iş ve kalibre edilmiş yük gerekir. Tek profil ve 25 iş bu kabulü karşılamaz.
- **Sonraki aşama:** Modelde karar mantığı ve sınır örnekleri genişletilmeli; özel çekirdek politikası ancak sonraki pakette canlı sınanmalı.

Bu haftanın savunulabilir sonucu hazırlık ve çalışırlık; performans üstünlüğü değil.

[Slaytın kaynağı](../../experiments/hafta4/2026-12-06-vm/README.md)

## Slayt 15: Kanıt, kapsam ve yeniden üretim

Stok Linux ve yalıtılmış konuk

- **Doğrulanan:** Sabit pencere ölçümü ve Linux upstream örnek politikasının işlevsel kabulü ayrı yürütüldü.
- **Sınır:** scx_simple, özel P0 politikası değildir; politika hız üstünlüğü ölçülmedi.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta4/README.md)
