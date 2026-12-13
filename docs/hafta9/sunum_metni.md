# Hafta 09: Sunum metni

**İlk işlevsel sched_ext prototipi**

Özgün P0 politikasının izole Linux konuğunda yüklenmesi, kapsamı ve normal geri dönüşü

[Sunum](Kernel_CPU_Hafta_09_Guncel_Sunum.pdf) · [Akademik Rapor](Kernel_CPU_Hafta_09_Akademik_Rapor.pdf)

## Slayt 02: Bu kez yüklenen politika projeye ait

Hafta 4’te Linux’un değiştirilmemiş scx_simple örneği kullanılmıştı. Hafta 9’da kernel_cpu_p0 ilk kez çalıştırıldı.

- **Soru:** Özel politika bağlanabiliyor mu ve yalnız açıkça katılan işler üzerinde mi etkili?
- **Normal ayrılma:** Yaşayan katılımcının aynı PID ile varsayılan yürütmede ilerlemesi bekleniyor.

İP3’ün ilk işlevsel prototipi; performans karşılaştırması değil.

[Slaytın kaynağı](../../docs/hafta9/README.md)

## Slayt 03: Deney ana sistemden ayrıldı

QEMU 10.0.13, Q35, tek vCPU, 4096 MiB ve tek iş parçacıklı TCG kullanıldı.

- **Çekirdek:** Ubuntu 7.0.0-14-generic; BTF ve sched_ext desteği kaydedildi. Konuk geçici BusyBox initramfs ile açıldı.
- **Sınırlar:** Konukta ağ, kalıcı disk veya ana sistem dizini paylaşımı yoktu. Yükleyici beklenen misafir koşulları yoksa başlamadı.

Ana sisteme özel zamanlayıcı bağlanmadı.

[Slaytın kaynağı](../../experiments/hafta9/2026-12-06-guest/inputs.json)

## Slayt 04: Katılım ve sınıflandırma iki ayrı adımdır

Kısmi geçiş etkin; yalnız SCHED_EXT isteyen işler özel politikaya girer.

- **İki sıra:** Katılanlarda nice ≤ 0 etkileşimli, nice > 0 arka plan. İki FIFO sevk kuyruğu kullanılır.
- **Zaman bilgisi:** Görev başı BPF depolaması kuyruğa giriş ve çalışmaya başlama zamanını tutar. Nice değerinden otomatik iş türü keşfi yapılmaz.

SCHED_OTHER işinin kapsam dışı kalması deneyde ayrıca gözlendi.

[Slaytın kaynağı](../../src/hafta9/kcpu_p0.bpf.c)

## Slayt 05: Yaşlandırma tercih bütçesinden önce gelir

Dilim 4 ms, pencere 20 ms, tercih bütçesi 8 ms, yaş eşiği 20 ms.

- **Tek ve çift sıra:** Tek sıra varsa o sıra ilerler. İki sıra varken yaş eşiğine ulaşılmışsa en uzun bekleyen sıra başı seçilir.
- **Bütçe kararı:** Yaşlandırma yoksa bütçe kaldığında etkileşimli, tükendiğinde arka plan seçilir; eşit yaştaki bağ etkileşimli lehine çözülür.

Kararlar yalnız sevk noktasında verilir; sert bekleme garantisi yoktur.

[Slaytın kaynağı](../../src/hafta9/p0_contract.h)

## Slayt 06: Çekirdek zamanlaması modelin birebir kopyası değil

Monoton saat, 20 ms pencereyi ve gözlenen çalışma aralığını tanımlıyor.

- **Muhasebe:** Etkileşimli işin çalışma aralığından yalnız son noktanın bulunduğu pencereyle kesişim yazılır. Pencere değişince sayaç sıfırlanır.
- **Uygulama farkı:** 4 ms istenen dilimdir. Modelin bütçe tükendiği anda dilimi kesmesi çekirdek prototipinde uygulanmadı.

charged_ns, gerçek süreç CPU muhasebesi veya hız kazanımı olarak okunmamalıdır.

[Slaytın kaynağı](../../docs/hafta9/teknik_rapor.md)

## Slayt 07: Bir döngüde üç farklı kanıt toplandı

İki temiz açılışta aynı girdi karmaları kullanıldı. Her açılış üç döngü içerdi.

- **Özel kapsam:** Politika kimliği ve etkinleşme sırası kaydedildi; üç kısa katılımcının ve sıradan işin sonucu doğrulandı.
- **Geri dönüş:** Bir gözlemci ilk parçayı özel sınıfta bitirdi. Normal ayrılmadan sonra aynı PID ikinci parçayı tamamladı.

Talep edilen policy değeri farklı, fiilî ext.enabled durumu farklı kanıtlardır.

[Slaytın kaynağı](../../docs/hafta9/teknik_rapor.md)

## Slayt 08: İki açılışta altı normal geri dönüş doğrulandı

A ve B açılışlarının her birinde 3/3 döngü geçti.

- **İş tamamlanması:** Her döngüde üç kısa katılımcı 16 milyon adım tamamladı: toplam 18 iş.
- **Fiilî geri dönüş:** Altı gözlemcide ext.enabled 1’den 0’a geçti; aynı PID ve bağımsız hesaplanan kontrol toplamları doğrulandı.

18 kısa işin tamamlanması, gecikme veya throughput avantajı değildir.

[Slaytın kaynağı](../../experiments/hafta9/2026-12-06-guest/summary.json)

## Slayt 09: Karar sayaçları mekanizmayı görünür kıldı

A1’de etkileşimli tercih 6, bütçeyle arka plan 1, yaşlandırmayla arka plan 1 kez kaydedildi.

- **Gözlenen sınır:** Bazı döngülerde iki sıra arasında bu kararlar görünmedi; iki sınıfın eşzamanlı hazır kalması garanti edilmedi.
- **Yorum:** Sayaç bir karar nedenini gösterir. Bir nedenin görülmemesi, kodun onu desteklemediği veya kabul kapsamının tamamlandığı anlamına gelmez.

Canlı çekirdek kapsamı ile saf C sözleşme kapsamı ayrı tutuldu.

[Slaytın kaynağı](../../docs/hafta9/teknik_rapor.md)

## Slayt 10: Girdi kimliği doğrulamanın ilk halkasıdır

Derleme günlüğü taşınacak BPF nesnesi ve yükleyici ile hedef ortamı birbirine bağlar.

- **Başlıklar:** Misafirin gerçek BTF'si ve Linux v7.0 başlıkları, BPF nesnesinin hedefini tanımlar.
- **Araç ayrımı:** Yükleyici libbpf 1.7.0 ile bağlandı; bpftool kendi libbpf sürümünü 1.5 bildirir. Bunlar çelişen sürüm kayıtları değildir.

Derlenmiş nesnenin varlığı özel politikanın misafirde etkin olduğunu tek başına kanıtlamaz.

[Slaytın kaynağı](../../experiments/hafta9/2026-12-06-guest/build.txt)

## Slayt 11: Kesişimin sıfır olduğu sınır örneği

Duruşun pencere sınırına denk gelmesi, eski penceredeki işi yeni bütçeye yazmamalıdır.

- **Örnek:** W=20 ms, çalışma [19,20) ms ve duruş t=20 ms. Yeni pencerenin alt sınırı 20 ms olduğundan kesişim 0'dır.
- **Karşı örnek:** [19,21) ms aralığında duruş penceresine 1 ms düşer; tam 2 ms'yi yeni pencereye yazmak sözleşmeye aykırıdır.

Hesap, tek duruşun aktif pencereye katkısıdır; toplam gerçek CPU süresi değildir.

[Slaytın kaynağı](../../src/hafta9/p0_contract.h)

## Slayt 12: Çıktı doğruysa süreç sırf görünür kalmamıştır

Deneme işi bilinen bir modüler yineleme çalıştırır; bağımsız kod beklenen değeri hesaplar.

- **Doğrudan kanıt:** Üç katılımcı 16.000.000 adım tamamlar. Gözlemcinin iki ardışık parçası PID ve kontrol toplamıyla bağlanır.
- **Sınır:** PID eşitliği farklı açılışlar arasında anlamsızdır; eşleşme yalnız aynı döngünün yükleme ve ayrılma bölümleri arasında yapılır.

İş çıktısının doğruluğu, çalışma hızının ölçüldüğü anlamına gelmez.

[Slaytın kaynağı](../../scripts/verify_week9_guest.py)

## Slayt 13: Yürütmeye ek olarak arşiv de denetlendi

Birleşik Hafta 9 arşivinde 70 otomatik test geçti.

- **Saf C sözleşmesi:** 13 assertion, iki sınıflı seçimi ve pencere kesişimini sınadı.
- **Arşiv denetimi:** Bozuk PID, kontrol toplamı, sınıf, etkinlik ve hash kayıtlarını reddeden kontroller var. make week9-verify politika yüklemez.

70 yazılım testi, 25 canlı çekirdek senaryosu hedefiyle aynı şey değildir.

[Slaytın kaynağı](../../experiments/hafta9/2026-12-06-guest/tests.txt)

## Slayt 14: Normal ayrılma hazır, arıza kapsamı açık

Kanıt tek Ubuntu çekirdeği ve tek vCPU’lu TCG konuğuyla sınırlı.

- **Ölçülmeyenler:** Çok çekirdek, göç, I/O, arıza kurtarma ve gecikme farkı doğrulanmadı.
- **Sonraki adım:** Normal kapanmanın dışına çıkıp yükleyicinin zorunlu kaybından sonra süreç ilerlemesini ve yeniden bağlamayı sınamak.

İşlevsel pilot tamamlandı; 25 senaryoluk İP3 hedefi kapanmadı.

[Slaytın kaynağı](../../docs/hafta9/README.md)

## Slayt 15: Kanıt, kapsam ve yeniden üretim

İzole tek vCPU’lu Linux konuğu

- **Doğrulanan:** Özgün P0 bağlandı; altı normal ayrılma ve aynı PID ile ilerleme doğrulandı.
- **Sınır:** Zorunlu kapanma, hız üstünlüğü ve çok çekirdek bu haftada ölçülmedi.

Sonuçlar yalnız bu haftanın belirtilen koşulları ve kaynakları için geçerlidir.

[Slaytın kaynağı](../../docs/hafta9/README.md)
