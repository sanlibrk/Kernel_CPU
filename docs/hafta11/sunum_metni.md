# Hafta 11 · Sunum notları

**Yükleyici duraklatıldığında çekirdek ilerlemesi**

Özel politika, bağlantıyı açan kullanıcı alanı süreci geçici olarak durduğunda ne yapıyor?

[Teknik rapor](Burak_Sanli_Hafta11_Teknik_Rapor.pdf) · [Sunum PDF](Kernel_CPU_Hafta_11_Guncel_Sunum.pdf) · [Hafta sayfası](README.md)

## Slayt 02 · Duraklatma ile kapanma farklı olaylar

Hafta 10 sonlandırmayı sınadı; bu hafta süreç canlı fakat askıda tutuldu.

- **Beklenti:** Bağlantıyı tutan yükleyici ölmediği için çekirdek politikası etkin kalabilir.
- **Ölçüt:** Gözlem yalnız sysfs durumuyla değil, gerçek sınıfa üye işlerin bitişi ve doğrulanmış çıktılarıyla yapılır.

Süreç yaşam döngüsü ve çekirdek davranışı ayrı doğrulanır.

[Slaytın dayanağı](../../docs/hafta11/README.md)

## Slayt 03 · Konuk ana makineden yalıtıldı

Aynı P0 politikası, Ubuntu 7.0.0-14-generic ve QEMU/TCG.

- **Sınır:** Q35, tek vCPU, 4096 MiB; konuğa ağ, disk veya host dizini bağlanmadı.
- **Temiz başlangıç:** Her açılışta `enable_seq=0` ve kapalı politika beklenir. Her deneme baştan doğrulanır.

Ana sistemin zamanlayıcısına müdahale edilmedi.

[Slaytın dayanağı](../../docs/hafta11/README.md)

## Slayt 04 · Kontrol ve duraklatma aynı konukta

Her başlangıçta önce CONTROL, ardından PAUSE çalıştırıldı.

- **Kontrol:** İşler, aktif ve duraklatılmamış yükleyiciyle ilerler.
- **Duraklatma:** PAUSE kolunda SIGSTOP gönderildi; işlerin öncesinde ve sonrasında görev durumu T okundu.

Sıra sabit: çalışma performansı için rastgeleleştirilmiş A/B değildir.

[Slaytın dayanağı](../../docs/hafta11/README.md)

## Slayt 05 · İş bitişi sınıf üyeliğiyle birlikte okundu

Aynı yük altında sıradan iş ile açıkça katılan işler ayrı sınandı.

- **Sıradan iş:** SCHED_OTHER isteyen, özel sınıf dışında kalır; çıktısı ayrıca denetlenir.
- **Özel iş:** Üç katılımcının istenen ve fiilî sınıfı ile deterministik iş kontrol toplamı doğrulanır.

Bir işin bitmesi tek başına özel zamanlama üyesi olduğunu göstermez.

[Slaytın dayanağı](../../docs/hafta11/README.md)

## Slayt 06 · Her iki duraklatma denemesinde işler bitti

İki temiz konuk açılışında toplam dört döngü tamamlandı.

- **Katılımcı işler:** Toplam 12 kısa özel iş; bunların altısı yükleyici T durumundayken tamamlandı.
- **Kontrol kolları:** İki sinyalsiz kontrol aynı görev ilerlemesini gösterdi.

Kısa, sonlu deney yükünde duraklatma iş ilerlemesini durdurmadı.

[Slaytın dayanağı](../../experiments/hafta11/2026-12-13-pause/summary.json)

## Slayt 07 · SIGCONT yeni bir bağlantı açmadı

İki PAUSE kolunda yükleyicinin PID’si ve enable_seq değeri korundu.

- **Süreç kanıtı:** SIGCONT sonrası yükleyicinin T durumunda olmaması, aynı sürecin devamını gösterir.
- **Çekirdek kanıtı:** Aynı politika adı ve değişmeyen sıra, yeni bir BPF bağlanması olmadığını gösterir.

Bu gözlem, SIGKILL sonrasındaki yeniden bağlanmadan farklıdır.

[Slaytın dayanağı](../../experiments/hafta11/2026-12-13-pause/summary.json)

## Slayt 08 · Dört gözlemci aynı PID ile devam etti

Temiz kapanma, kısa duraklatma deneyinden sonra ayrı adım olarak tetiklendi.

- **Kayıt:** SIGTERM, politikanın ayrılması ve sysfs disabled durumu birlikte görüldü.
- **İlerleme:** Gözlemci PID’si özel üyelik olmadan ikinci işi doğru tamamladı.

Geri dönüş var; kesinti süresi ölçülmedi.

[Slaytın dayanağı](../../experiments/hafta11/2026-12-13-pause/summary.json)

## Slayt 09 · Ham seri iz komutla doğrulanabilir

Canlı koşu ayrı bir laboratuvarla, arşiv denetimi normal Python ile yürütülür.

- **Çalıştırma:** make week11-live LAB=… OUT=… yeni bir çıktı dizininde iki temiz açılış üretir.
- **Açık sınır:** Watchdog, host çökmesi, pinlenmiş bağlantı, çok çekirdek ve toparlanma gecikmesi bu deneye dâhil değil.

Hafta 11 işlevsel kapsama katkıdır; performans sonucu değildir.

[Slaytın dayanağı](../../docs/hafta11/README.md)
